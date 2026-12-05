from pypdf import PdfReader

HEADER = "FIPS 203 MODULE-LATTICE-BASED KEY-ENCAPSULATION MECHANISM"


def clean_text(text):
    text = text.replace(HEADER, "")     # remove the repeated page header
    text = " ".join(text.split())       # join broken lines, remove extra spaces
    return text


def load_pdf(path):
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages):
        text = clean_text(page.extract_text() or "")   # <-- changed line
        pages.append({"page": i + 1, "text": text})
    return pages

def chunk_pages(pages, source, chunk_size=200, overlap=40):
    chunks = []
    for p in pages:
        words = p["text"].split()
        start = 0
        while start < len(words):
            piece = words[start:start + chunk_size]
            chunks.append({
                "id": f"{source}-p{p['page']}-c{len(chunks)}",
                "text": " ".join(piece),
                "source": source,
                "page": p["page"],
            })
            if start + chunk_size >= len(words):
                break                          # reached the end of this page
            start += chunk_size - overlap      # move forward, keep 40 words overlap
    return chunks


if __name__ == "__main__":
    pages = load_pdf("data/raw/NIST.FIPS.203.pdf")
    chunks = chunk_pages(pages, source="FIPS 203")

    print(f"Pages: {len(pages)}")
    print(f"Chunks: {len(chunks)}")

    example = chunks[20]
    print("--- Example chunk ---")
    print(f"ID: {example['id']}")
    print(f"Source: {example['source']}, page {example['page']}")
    print(f"Words: {len(example['text'].split())}")
    print(example["text"])