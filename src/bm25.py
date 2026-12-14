import re
import sys

import chromadb
from rank_bm25 import BM25Okapi

from src.store import DB_PATH, COLLECTION_NAME


def tokenize(text):
    return re.findall(r"[a-z0-9-]+", text.lower())


def load_chunks():
    client = chromadb.PersistentClient(path=DB_PATH)
    collection = client.get_collection(name=COLLECTION_NAME)
    data = collection.get()

    chunks = []
    for chunk_id, text, meta in zip(data["ids"], data["documents"], data["metadatas"]):
        chunks.append({
            "id": chunk_id,
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
        })
    return chunks


def bm25_search(question, chunks, top_k=3):
    bm25 = BM25Okapi([tokenize(c["text"]) for c in chunks])
    scores = bm25.get_scores(tokenize(question))

    ranked = sorted(zip(chunks, scores), key=lambda pair: pair[1], reverse=True)
    return [{**chunk, "score": score} for chunk, score in ranked[:top_k]]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "encapsulation key size of ML-KEM-768"
    chunks = load_chunks()
    hits = bm25_search(question, chunks)

    print(f"Question: {question}\n")
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] {h['source']}, page {h['page']}  (BM25 score: {h['score']:.2f})")
        print(h["text"][:300])
        print()