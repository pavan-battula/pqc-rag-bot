# PQC RAG Bot 🔐

A question-answering bot for **post-quantum cryptography (PQC)**. It answers questions using official NIST documents, cites the page each fact comes from, and says so when the answer isn't in its documents instead of making something up.

Everything runs **locally**: no API keys, no cloud costs.

🚧 Work in progress

## Example

```
You: What is ML-KEM?

Bot: ML-KEM is a key-encapsulation mechanism based on CRYSTALS-KYBER. (FIPS 203, p. 22)
It consists of algorithms KeyGen, Encaps, and Decaps, along with a collection of
parameter sets. (FIPS 203, p. 23) There are three possible parameter sets: ML-KEM-512,
ML-KEM-768, and ML-KEM-1024. (FIPS 203, p. 44)

Sources:
  - FIPS 203, page 44
  - FIPS 203, page 22
  - FIPS 203, page 23

You: Who won the World Cup?

Bot: I couldn't find that in the documents.
```

## How it works

```mermaid
flowchart LR
    A[NIST FIPS 203 PDF] --> B[Load and clean<br/>pypdf]
    B --> C[Chunk<br/>200 words, 40 overlap]
    C --> D[Embed<br/>all-MiniLM-L6-v2]
    D --> E[(ChromaDB)]
    Q[User question] --> F[Embed question]
    F --> E
    E --> G[Top 3 chunks]
    G --> H[gemma3 via Ollama]
    H --> I[Answer with page citations]
```

| Stage | What I used | Details |
|---|---|---|
| **Loading** | `pypdf` | Reads the PDF page by page and keeps each page number (56 pages) |
| **Cleaning** | Custom Python | Removes the repeated page header and joins lines broken by the PDF layout |
| **Chunking** | Custom word-based splitter | 200 words per chunk, 40-word overlap, chunks stay within one page so each has an exact page to cite. FIPS 203 becomes **140 chunks** |
| **Metadata** | Stored with each chunk | `id`, `source` (document name), `page` |
| **Embedding** | `all-MiniLM-L6-v2` (ChromaDB's built-in model, runs locally via ONNX) | Turns each chunk into a 384-number vector that captures its meaning |
| **Vector store** | `ChromaDB` (persistent, on disk) | Collection `pqc_docs`; `upsert` so re-running doesn't create duplicates |
| **Retrieval** | Semantic similarity search | The question is embedded with the same model; the **top 3** closest chunks are returned (lower distance = more similar) |
| **Generation** | `gemma3` (4B) via `Ollama`, running locally | A grounded prompt: answer **only** from the retrieved chunks, cite pages, refuse if the answer isn't there |
| **Interface** | Command-line chat (`app.py`) | Ask questions in a loop; sources are shown only when an answer was found |

## Project structure

```
pqc-rag-bot/
├── app.py              # Chat loop: ask questions until "exit"
├── src/
│   ├── ingest.py       # Load PDF → clean text → chunks with page numbers
│   ├── store.py        # Embed chunks → save to ChromaDB
│   ├── retrieve.py     # Question → top 3 most relevant chunks
│   └── generate.py     # Chunks + question → gemma3 → cited answer
├── data/raw/           # NIST PDFs (not committed)
└── requirements.txt
```

## How to run

1. **Clone the repo and set up Python**
   ```bash
   git clone https://github.com/<your-username>/pqc-rag-bot.git
   cd pqc-rag-bot
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Download the document.** Get [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) and save it as `data/raw/NIST.FIPS.203.pdf`.
3. **Install [Ollama](https://ollama.com) and the model**
   ```bash
   ollama pull gemma3
   ```
4. **Build the database** (one time)
   ```bash
   python -m src.store
   ```
5. **Start chatting**
   ```bash
   python app.py
   ```

## What I learned

- **Check the full chunk before judging retrieval.** I first thought retrieval had missed an answer, but I had only looked at a 300-character preview. The full chunk did contain the answer.
- **Citation format clashes.** NIST documents use their own bracketed reference numbers, like `[4]`. My first citation style (`[1]`, `[2]`, `[3]`) clashed with them, and the model cited a source that didn't exist. I switched to page-based citations, `(FIPS 203, p. 44)`, which fixed it.
- **Small models follow rules too literally.** gemma3 sometimes added the refusal sentence even after a correct answer. Making the rule explicit ("only if there is NO relevant information… and nothing else") fixed it.
- **Grounding works.** Asked about FIPS 204, which isn't loaded, the bot refused, even though the model probably knows the answer from training.

## Progress

- [x] Project setup
- [x] Load NIST FIPS 203 PDF, clean the text, and split it into 140 chunks with page numbers
- [x] Store chunks as embeddings in ChromaDB
- [x] Retrieve the most relevant chunks for a question
- [x] Generate answers with a local LLM (Ollama), with page citations
- [x] Interactive chat interface
- [ ] Evaluate with 10–20 known-answer test questions
- [ ] Add FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA)
- [ ] Try improvements: reranking, hybrid search (BM25 + embeddings), a stronger embedding model

## Tech

Python · pypdf · ChromaDB · all-MiniLM-L6-v2 · Ollama · gemma3