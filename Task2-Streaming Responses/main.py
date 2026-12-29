
import os
import time
from dotenv import load_dotenv
from openai import OpenAI
from anthropic import Anthropic

# Load API keys
load_dotenv()

# True = free mock testing
# False = actual API streaming
MOCK_MODE = True

OPENAI_MODEL = "gpt-4o-mini"
CLAUDE_MODEL = "claude-sonnet-4-5"

openai_client = None
claude_client = None

if not MOCK_MODE:
    openai_client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY")
    )
    claude_client = Anthropic(
        api_key=os.getenv("ANTHROPIC_API_KEY")
    )


PROMPT = "Explain Artificial Intelligence in simple words."

SYSTEM = "You are a helpful AI assistant. Give a short, simple answer."


# ------------------------------------------------
# 1. NON-STREAMING OPENAI
# ------------------------------------------------

def openai_non_stream(prompt):

    start = time.perf_counter()

    if MOCK_MODE:
        time.sleep(1)
        answer = (
            "Artificial Intelligence is a technology that helps "
            "computers learn, solve problems and perform tasks "
            "that normally require human intelligence."
        )

    else:
        response = openai_client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            max_tokens=200
        )

        answer = response.choices[0].message.content

    total_time = time.perf_counter() - start

    return answer, total_time


# ------------------------------------------------
# 2. STREAMING OPENAI
# ------------------------------------------------

def openai_stream(prompt):

    start = time.perf_counter()
    first_token_time = None
    chunks = []

    try:

        if MOCK_MODE:

            answer = (
                "Artificial Intelligence is a technology that helps "
                "computers learn, solve problems and perform tasks "
                "that normally require human intelligence."
            )

            for word in answer.split(" "):
                time.sleep(0.12)

                if first_token_time is None:
                    first_token_time = time.perf_counter() - start

                print(word, end=" ", flush=True)
                chunks.append(word + " ")

        else:

            stream = openai_client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                max_tokens=200,
                stream=True
            )

            for chunk in stream:

                content = chunk.choices[0].delta.content

                if content:
                    if first_token_time is None:
                        first_token_time = time.perf_counter() - start

                    print(content, end="", flush=True)
                    chunks.append(content)

    except Exception as error:
        print("\nOpenAI stream interrupted:", error)

    total_time = time.perf_counter() - start
    final_text = "".join(chunks)

    return final_text, first_token_time, total_time


# ------------------------------------------------
# 3. NON-STREAMING ANTHROPIC
# ------------------------------------------------

def claude_non_stream(prompt):

    start = time.perf_counter()

    if MOCK_MODE:
        time.sleep(1)

        answer = (
            "AI allows computers to perform intelligent tasks "
            "such as learning, understanding information and "
            "making decisions."
        )

    else:
        response = claude_client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=200,
            temperature=0,
            messages=[
                {"role": "user", "content": prompt}
            ],
            system=SYSTEM
        )

        answer = "".join(
            block.text
            for block in response.content
            if block.type == "text"
        )

    total_time = time.perf_counter() - start

    return answer, total_time


# ------------------------------------------------
# 4. STREAMING ANTHROPIC
# ------------------------------------------------

def claude_stream(prompt):

    start = time.perf_counter()
    first_token_time = None
    chunks = []

    try:

        if MOCK_MODE:

            answer = (
                "AI allows computers to perform intelligent tasks "
                "such as learning, understanding information and "
                "making decisions."
            )

            for word in answer.split(" "):
                time.sleep(0.12)

                if first_token_time is None:
                    first_token_time = time.perf_counter() - start

                print(word, end=" ", flush=True)
                chunks.append(word + " ")

        else:

            with claude_client.messages.stream(
                model=CLAUDE_MODEL,
                max_tokens=200,
                temperature=0,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                system=SYSTEM
            ) as stream:

                for text in stream.text_stream:

                    if first_token_time is None:
                        first_token_time = time.perf_counter() - start

                    print(text, end="", flush=True)
                    chunks.append(text)

    except Exception as error:
        print("\nClaude stream interrupted:", error)

    total_time = time.perf_counter() - start
    final_text = "".join(chunks)

    return final_text, first_token_time, total_time


# ------------------------------------------------
# 5. MAIN PROGRAM
# ------------------------------------------------

print("=" * 60)
print("WEEK 5 DAY 1 - TASK 2")
print("STREAMING RESPONSES")
print("=" * 60)

print("\nPrompt:", PROMPT)

if MOCK_MODE:
    print("\nMODE: MOCK TESTING - NO REAL API CALLS")


# OpenAI tests
print("\n\n========== OPENAI ==========")

print("\n1. Non-streaming response:")

openai_normal, openai_normal_time = openai_non_stream(PROMPT)

print(openai_normal)
print("Total time:", round(openai_normal_time, 2), "seconds")


print("\n2. Streaming response:")

openai_streamed, openai_first, openai_total = openai_stream(PROMPT)

print("\n\nFirst token time:", round(openai_first or 0, 2), "seconds")
print("Total streaming time:", round(openai_total, 2), "seconds")

print(
    "Final text matches:",
    openai_normal.strip() == openai_streamed.strip()
)


# Anthropic tests
print("\n\n========== ANTHROPIC CLAUDE ==========")

print("\n1. Non-streaming response:")

claude_normal, claude_normal_time = claude_non_stream(PROMPT)

print(claude_normal)
print("Total time:", round(claude_normal_time, 2), "seconds")


print("\n2. Streaming response:")

claude_streamed, claude_first, claude_total = claude_stream(PROMPT)

print("\n\nFirst token time:", round(claude_first or 0, 2), "seconds")
print("Total streaming time:", round(claude_total, 2), "seconds")

print(
    "Final text matches:",
    claude_normal.strip() == claude_streamed.strip()
)


# Final summary
print("\n\n========== FINAL SUMMARY ==========")

print("OpenAI non-streaming time:",
      round(openai_normal_time, 2), "seconds")

print("OpenAI streaming first token:",
      round(openai_first or 0, 2), "seconds")

print("OpenAI streaming total time:",
      round(openai_total, 2), "seconds")

print("Claude non-streaming time:",
      round(claude_normal_time, 2), "seconds")

print("Claude streaming first token:",
      round(claude_first or 0, 2), "seconds")

print("Claude streaming total time:",
      round(claude_total, 2), "seconds")

print("\nAll streaming tests completed!")

if MOCK_MODE:
    print("NOTE: Timings and responses are simulated, not real API measurements.")
