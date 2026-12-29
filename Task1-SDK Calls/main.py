
from dotenv import load_dotenv
import math

# Load .env file (API keys are not needed in mock mode)
load_dotenv()

# MOCK MODE: No real API calls will be made
MOCK_MODE = True

OPENAI_MODEL = "MOCK - GPT-4o-mini"
CLAUDE_MODEL = "MOCK - Claude Sonnet"


# Estimate tokens for demonstration only
def estimate_tokens(text):
    return max(1, math.ceil(len(text) / 4))


# 1. Mock OpenAI function
def ask_openai(prompt):

    answers = {
        "What is Artificial Intelligence? Explain simply.":
        "Artificial Intelligence (AI) is a technology that allows "
        "computers to perform tasks that normally require human "
        "intelligence, such as learning, problem-solving and understanding.",

        "What is the difference between Python and Java?":
        "Python is a simple and readable programming language. "
        "Java is a strongly structured programming language. "
        "Python is commonly interpreted, while Java runs on the JVM.",

        "Explain Machine Learning with one real-world example.":
        "Machine Learning is a branch of AI where computers learn "
        "from data. For example, email spam filters learn to identify "
        "spam messages from previous examples."
    }

    answer = answers.get(
        prompt,
        "This is a simulated OpenAI response."
    )

    input_tokens = estimate_tokens(prompt)
    output_tokens = estimate_tokens(answer)

    return {
        "model": OPENAI_MODEL,
        "answer": answer,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens
    }


# 2. Mock Anthropic Claude function
def ask_claude(prompt, system):

    answers = {
        "What is Artificial Intelligence? Explain simply.":
        "Artificial Intelligence is a technology that helps machines "
        "think, learn and solve problems. Virtual assistants and "
        "chatbots are examples of AI.",

        "What is the difference between Python and Java?":
        "Python is known for its easy-to-read syntax and quick development. "
        "Java uses a more structured syntax and runs on the Java Virtual "
        "Machine (JVM). Both are popular programming languages.",

        "Explain Machine Learning with one real-world example.":
        "Machine Learning allows computers to learn patterns from data "
        "without explicitly programming every rule. For example, "
        "Netflix uses recommendation systems to suggest movies."
    }

    answer = answers.get(
        prompt,
        "This is a simulated Claude response."
    )

    input_tokens = estimate_tokens(system + prompt)
    output_tokens = estimate_tokens(answer)

    return {
        "model": CLAUDE_MODEL,
        "answer": answer,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }


# 3. Three common questions
questions = [
    "What is Artificial Intelligence? Explain simply.",
    "What is the difference between Python and Java?",
    "Explain Machine Learning with one real-world example."
]

system_prompt = (
    "You are a helpful AI assistant. "
    "Give clear and simple answers."
)


# 4. Run both simulated models
print("=" * 65)
print("WEEK 5 DAY 1 - TASK 1")
print("OPENAI AND ANTHROPIC SDK COMPARISON")
print("MODE: MOCK DATA - NO REAL API CALLS")
print("=" * 65)

for i, question in enumerate(questions, start=1):

    print("\n" + "=" * 65)
    print(f"QUESTION {i}: {question}")
    print("=" * 65)

    # OpenAI simulated response
    print("\n--- OPENAI MOCK RESPONSE ---")

    openai_result = ask_openai(question)

    print("Model:", openai_result["model"])
    print("Answer:", openai_result["answer"])
    print("Input Tokens (simulated):", openai_result["input_tokens"])
    print("Output Tokens (simulated):", openai_result["output_tokens"])
    print("Total Tokens (simulated):", openai_result["total_tokens"])

    # Claude simulated response
    print("\n--- ANTHROPIC CLAUDE MOCK RESPONSE ---")

    claude_result = ask_claude(question, system_prompt)

    print("Model:", claude_result["model"])
    print("Answer:", claude_result["answer"])
    print("Input Tokens (simulated):", claude_result["input_tokens"])
    print("Output Tokens (simulated):", claude_result["output_tokens"])

    total_claude_tokens = (
        claude_result["input_tokens"] +
        claude_result["output_tokens"]
    )

    print("Total Tokens (simulated):", total_claude_tokens)


print("\n" + "=" * 65)
print("ALL 3 QUESTIONS COMPLETED SUCCESSFULLY!")
print("NOTE: All answers and token counts are simulated.")
print("No OpenAI or Anthropic API was contacted.")
print("=" * 65)
