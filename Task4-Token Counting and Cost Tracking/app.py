
import os
import csv
import json
import tiktoken

from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv


# --------------------------------------------------
# 1. INITIAL SETUP
# --------------------------------------------------

load_dotenv()

app = FastAPI(
    title="Token Counting and Cost Tracking API",
    description="Track tokens, API costs and daily usage",
    version="1.0"
)

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise RuntimeError("OPENAI_API_KEY is missing in .env")

client = OpenAI(api_key=api_key)

# Load configuration
with open("config.json", "r") as file:
    config = json.load(file)

MODEL = config["model"]
CONTEXT_LIMIT = config["context_limit"]
MAX_OUTPUT_TOKENS = config["max_output_tokens"]

INPUT_PRICE = config["pricing"]["input_per_million"]
OUTPUT_PRICE = config["pricing"]["output_per_million"]

LOG_FILE = "usage_log.csv"

TIMEZONE = ZoneInfo("Asia/Kolkata")


# --------------------------------------------------
# 2. CREATE CSV LOG FILE
# --------------------------------------------------

def create_log_file():

    if not os.path.exists(LOG_FILE):

        with open(LOG_FILE, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "model",
                "input_tokens",
                "output_tokens",
                "total_tokens",
                "cost"
            ])


create_log_file()


# --------------------------------------------------
# 3. COUNT INPUT TOKENS USING TIKTOKEN
# --------------------------------------------------

def count_tokens(messages, model):

    try:
        encoding = tiktoken.encoding_for_model(model)

    except KeyError:
        encoding = tiktoken.get_encoding("o200k_base")

    total_tokens = 3

    for message in messages:

        total_tokens += 3

        for key, value in message.items():

            if isinstance(value, str):

                total_tokens += len(
                    encoding.encode(value)
                )

                if key == "name":
                    total_tokens += 1

    return total_tokens


# --------------------------------------------------
# 4. CALCULATE API COST
# --------------------------------------------------

def calculate_cost(input_tokens, output_tokens):

    input_cost = (
        input_tokens * INPUT_PRICE / 1_000_000
    )

    output_cost = (
        output_tokens * OUTPUT_PRICE / 1_000_000
    )

    total_cost = input_cost + output_cost

    return round(total_cost, 8)


# --------------------------------------------------
# 5. SAVE API USAGE TO CSV
# --------------------------------------------------

def save_usage(
    model,
    input_tokens,
    output_tokens,
    total_tokens,
    cost
):

    timestamp = datetime.now(TIMEZONE).isoformat()

    with open(LOG_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            timestamp,
            model,
            input_tokens,
            output_tokens,
            total_tokens,
            cost
        ])


# --------------------------------------------------
# 6. REQUEST MODEL
# --------------------------------------------------

class ChatRequest(BaseModel):

    message: str


# --------------------------------------------------
# 7. CHAT API WITH TOKEN TRACKING
# --------------------------------------------------

@app.post("/chat/track")
def chat_track(request: ChatRequest):

    messages = [
        {
            "role": "user",
            "content": request.message
        }
    ]

    # Estimate input tokens BEFORE API call
    estimated_tokens = count_tokens(
        messages,
        MODEL
    )

    print("Estimated input tokens:", estimated_tokens)

    # Check context limit before making API call
    if estimated_tokens + MAX_OUTPUT_TOKENS > CONTEXT_LIMIT:

        raise HTTPException(
            status_code=413,
            detail="Request exceeds the model context limit"
        )

    # Send request to OpenAI
    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=MAX_OUTPUT_TOKENS
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"OpenAI API error: {str(e)}"
        )

    # Read actual token usage
    actual_input_tokens = response.usage.prompt_tokens

    actual_output_tokens = response.usage.completion_tokens

    actual_total_tokens = response.usage.total_tokens

    # Calculate actual cost
    actual_cost = calculate_cost(
        actual_input_tokens,
        actual_output_tokens
    )

    # Compare estimated and actual input tokens
    token_difference = (
        actual_input_tokens - estimated_tokens
    )

    # Save usage to CSV
    save_usage(
        MODEL,
        actual_input_tokens,
        actual_output_tokens,
        actual_total_tokens,
        actual_cost
    )

    # Get AI response
    answer = response.choices[0].message.content

    return {

        "model": MODEL,

        "answer": answer,

        "estimated_input_tokens": estimated_tokens,

        "actual_input_tokens": actual_input_tokens,

        "actual_output_tokens": actual_output_tokens,

        "actual_total_tokens": actual_total_tokens,

        "token_difference": token_difference,

        "actual_cost_usd": actual_cost,

        "message": "Token usage tracked successfully"

    }


# --------------------------------------------------
# 8. GET TODAY'S USAGE
# --------------------------------------------------

@app.get("/usage")
def get_usage():

    today = datetime.now(TIMEZONE).date()

    total_input_tokens = 0

    total_output_tokens = 0

    total_tokens = 0

    total_cost = 0.0

    with open(LOG_FILE, "r", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            timestamp = datetime.fromisoformat(
                row["timestamp"]
            )

            # Include only today's API calls
            if timestamp.astimezone(TIMEZONE).date() == today:

                total_input_tokens += int(
                    row["input_tokens"]
                )

                total_output_tokens += int(
                    row["output_tokens"]
                )

                total_tokens += int(
                    row["total_tokens"]
                )

                total_cost += float(
                    row["cost"]
                )

    return {

        "date": str(today),

        "total_input_tokens": total_input_tokens,

        "total_output_tokens": total_output_tokens,

        "total_tokens": total_tokens,

        "total_cost_usd": round(total_cost, 8)

    }


# --------------------------------------------------
# 9. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "API is running",
        "model": MODEL
    }
