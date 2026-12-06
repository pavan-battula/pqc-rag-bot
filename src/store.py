import chromadb

from src.ingest import load_pdf, chunk_pages

DB_PATH = "chroma_db"
COLLECTION_NAME = "pqc_docs"


def build_store(chunks):
    client = chromadb.PersistentClient(path=DB_PATH)
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks],
    )
    return collection


if __name__ == "__main__":
    pages = load_pdf("data/raw/NIST.FIPS.203.pdf")
    chunks = chunk_pages(pages, source="FIPS 203")

    collection = build_store(chunks)
    print(f"Stored {collection.count()} chunks in ChromaDB")

    # Quick sanity check: ask one question, get the best match
    results = collection.query(
        query_texts=["What is a key-encapsulation mechanism?"],
        n_results=1,
    )
    print("--- Best match ---")
    print(results["metadatas"][0][0])
    print(results["documents"][0][0][:300])