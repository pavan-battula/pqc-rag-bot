import sys

import chromadb

from src.store import DB_PATH, COLLECTION_NAME


def retrieve(question, top_k=3):
    client = chromadb.PersistentClient(path=DB_PATH)
    collection = client.get_collection(name=COLLECTION_NAME)

    results = collection.query(query_texts=[question], n_results=top_k)

    hits = []
    for chunk_id, text, meta, dist in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        hits.append({
            "id": chunk_id,
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "distance": dist,
        })
    return hits


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is a key-encapsulation mechanism?"
    hits = retrieve(question)

    print(f"Question: {question}\n")
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] {h['source']}, page {h['page']}  (distance: {h['distance']:.3f})")
        print(h["text"][:300])
        print()