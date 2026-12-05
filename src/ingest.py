from pypdf import PdfReader

reader = PdfReader("data/raw/NIST.FIPS.203.pdf")

print(f"Number of pages: {len(reader.pages)}")

print("--- Page 1 text ---")
print(reader.pages[0].extract_text())
