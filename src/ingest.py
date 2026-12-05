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


if __name__ == "__main__":
    pages = load_pdf("data/raw/NIST.FIPS.203.pdf")

    total_chars = sum(len(p["text"]) for p in pages)
    print(f"Loaded {len(pages)} pages, {total_chars} characters total")

    print("--- Page 10 (first 800 characters) ---")
    print(pages[9]["text"][:800])