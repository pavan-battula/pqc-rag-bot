from src.generate import answer


def main():
    print("PQC RAG Bot: ask me about post-quantum cryptography (NIST FIPS 203).")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in ("exit", "quit"):
            print("Bye!")
            break
        if not question:
            continue

        text, hits = answer(question)
        print(f"\nBot: {text}\n")

        if not text.strip().startswith("I couldn"):
            print("Sources:")
            for h in hits:
                print(f"  - {h['source']}, page {h['page']}")
        print()


if __name__ == "__main__":
    main()