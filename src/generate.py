import sys

import ollama

from src.retrieve import retrieve

MODEL = "gemma3"


def build_prompt(question, hits):
    context = ""
    for i, h in enumerate(hits, start=1):
        context += f"[{i}] ({h['source']}, page {h['page']})\n{h['text']}\n\n"

    return f"""You answer questions about post-quantum cryptography using ONLY the context below.
If the answer is not in the context, say: "I couldn't find that in the documents."
After each fact, cite the source number in brackets, like [1] or [2].

Context:
{context}
Question: {question}
Answer:"""


def answer(question, top_k=3):
    hits = retrieve(question, top_k)
    prompt = build_prompt(question, hits)

    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"], hits


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What are the three parameter sets of ML-KEM?"
    text, hits = answer(question)

    print(f"Question: {question}\n")
    print(text)
    print("\nSources:")
    for i, h in enumerate(hits, start=1):
        print(f"  [{i}] {h['source']}, page {h['page']}")