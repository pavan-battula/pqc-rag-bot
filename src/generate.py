import sys

import ollama

from src.retrieve import retrieve
from src.hybrid import hybrid_search

MODEL = "gemma3"
RETRIEVAL_MODE = "hybrid"   # "hybrid" or "semantic"

def build_prompt(question, hits):
    context = ""
    for h in hits:
        context += f"--- {h['source']}, page {h['page']} ---\n{h['text']}\n\n"

    return f"""You answer questions about post-quantum cryptography using ONLY the context below.
Only if the context contains NO relevant information, reply with exactly "I couldn't find that in the documents." and nothing else. Otherwise, never write that sentence."
After each fact, cite the page it came from in this format: (FIPS 203, p. 44).
Numbers in square brackets inside the context, like [4], are the document's own references. Never use them as citations.

Context:
{context}
Question: {question}
Answer:"""


def answer(question, top_k=3):
    if RETRIEVAL_MODE == "hybrid":
        hits = hybrid_search(question, top_k)
    else:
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