
from app.llm import ask_llm


def main():
    question = (
        "Explain why a company should validate "
        "an employee's commission before payment."
    )

    print("\nConnecting to local Qwen AI...\n")

    answer = ask_llm(question)

    print("AI RESPONSE:")
    print("=" * 50)
    print(answer)


if __name__ == "__main__":
    main()
