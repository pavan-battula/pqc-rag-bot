import sys

from src.bm25 import bm25_search, load_chunks
from src.retrieve import retrieve


def rrf(result_lists, k=60):
    scores, chunks, found_by = {}, {}, {}

    for method, results in result_lists.items():
        for rank, hit in enumerate(results, start=1):
            cid = hit["id"]
            scores[cid] = scores.get(cid, 0) + 1 / (k + rank)
            chunks[cid] = hit
            found_by.setdefault(cid, []).append(f"{method} #{rank}")

    ranked_ids = sorted(scores, key=scores.get, reverse=True)
    return [
        {**chunks[cid], "rrf": scores[cid], "found_by": found_by[cid]}
        for cid in ranked_ids
    ]


def hybrid_search(question, top_k=3, candidates=10):
    semantic = retrieve(question, top_k=candidates)
    keyword = bm25_search(question, load_chunks(), top_k=candidates)
    fused = rrf({"semantic": semantic, "bm25": keyword})
    return fused[:top_k]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "encapsulation key size of ML-KEM-768"
    hits = hybrid_search(question)

    print(f"Question: {question}\n")
    for i, h in enumerate(hits, start=1):
        print(f"[{i}] {h['source']}, page {h['page']}  (RRF: {h['rrf']:.4f})")
        print(f"    found by: {', '.join(h['found_by'])}")
        print(h["text"][:300])
        print()