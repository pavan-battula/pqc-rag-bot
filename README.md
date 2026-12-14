# PQC RAG Bot 🔐

A question-answering bot for **post-quantum cryptography (PQC)**. It answers questions using official NIST documents, cites the page each fact comes from, and says so when the answer isn't in its documents instead of making something up.

It uses **hybrid retrieval**, combining keyword search (BM25) with meaning-based search (embeddings), so it finds both exact technical terms and related concepts.

Everything runs **locally**: no API keys, no cloud costs.

🚧 Work in progress

## Example

```
You: What is ML-KEM?

Bot: ML-KEM is a key-encapsulation mechanism based on CRYSTALS-KYBER. (FIPS 203, p. 22)
It consists of algorithms KeyGen, Encaps, and Decaps, along with a collection of
parameter sets. (FIPS 203, p. 23) There are three possible parameter sets: ML-KEM-512,
ML-KEM-768, and ML-KEM-1024. (FIPS 203, p. 44)

You: How large is the encapsulation key for ML-KEM-768 in bytes?

Bot: The encapsulation key for ML-KEM-768 is 1184 bytes. (FIPS 203, p. 48)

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
    E --> K[BM25 keyword index]
    Q[User question] --> S[Semantic search<br/>top 10]
    Q --> W[BM25 search<br/>top 10]
    E --> S
    K --> W
    S --> R[Reciprocal Rank Fusion<br/>top 3]
    W --> R
    R --> H[gemma3 via Ollama]
    H --> I[Answer with page citations]
```

| Stage | What I used | Details |
|---|---|---|
| **Loading** | `pypdf` | Reads the PDF page by page and keeps each page number (56 pages) |
| **Cleaning** | Custom Python | Removes the repeated page header and joins lines broken by the PDF layout |
| **Chunking** | Custom word-based splitter | 200 words per chunk, 40-word overlap, chunks stay within one page so each has an exact page to cite. FIPS 203 becomes **140 chunks** |
| **Metadata** | Stored with each chunk | `id`, `source` (document name), `page` |
| **Embedding** | `all-MiniLM-L6-v2` (ChromaDB's built-in model, runs locally via ONNX) | Turns each chunk into a 384-number vector that captures its meaning. The same model embeds the user's question |
| **Vector store** | `ChromaDB` (persistent, on disk) | Collection `pqc_docs`; `upsert` so re-running doesn't create duplicates |
| **Semantic search** | ChromaDB similarity search | Finds the **top 10** chunks closest in meaning to the question |
| **Keyword search** | BM25 (`rank-bm25`) | Finds the **top 10** chunks sharing exact words with the question. A custom tokenizer keeps names like `ML-KEM-768` in one piece |
| **Fusion** | Reciprocal Rank Fusion (RRF) | Each chunk earns `1 / (60 + rank)` from each list, and the points are added up. Chunks that **both** methods rank highly rise to the top. Keeps the **top 3** |
| **Generation** | `gemma3` (4B) via `Ollama`, running locally | A grounded prompt: answer **only** from the retrieved chunks, cite pages, refuse if the answer isn't there |
| **Interface** | Command-line chat (`app.py`) | Ask questions in a loop; sources are shown only when an answer was found |

## Why hybrid retrieval?

Embeddings understand **meaning** but can miss **exact terms**. BM25 is the opposite. For the question *"encapsulation key size of ML-KEM-768"*:

| Chunk | Semantic only | BM25 only | **Hybrid** |
|---|---|---|---|
| Page 44 (ML-KEM overview) | #1 | #3 | **#1** (both agreed) |
| Page 48 (*"The sizes of the ML-KEM keys…"*) | #6, missed ❌ | #2 | **#2** ✅ |
| Page 41 (key generation) | #3 | #6 | #3 |

Semantic search found chunks *about* encapsulation keys, but ranked the one about their **sizes** only 6th, outside the top 3. BM25 caught the word "sizes", and with hybrid retrieval the bot answered correctly: **1184 bytes (p. 48)**.

You can switch modes in `src/generate.py` to compare:
```python
RETRIEVAL_MODE = "hybrid"   # or "semantic"
```

## Project structure

```
pqc-rag-bot/
├── app.py              # Chat loop: ask questions until "exit"
├── src/
│   ├── ingest.py       # Load PDF → clean text → chunks with page numbers
│   ├── store.py        # Embed chunks → save to ChromaDB
│   ├── retrieve.py     # Semantic search: question → closest chunks
│   ├── bm25.py         # Keyword search with BM25
│   ├── hybrid.py       # Combine both with Reciprocal Rank Fusion
│   └── generate.py     # Chunks + question → gemma3 → cited answer
├── eval/
│   └── test_questions.json   # 15 test questions (12 answerable, 3 should be refused)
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

To look at retrieval on its own, without the LLM:
```bash
python -m src.retrieve "your question"   # semantic only
python -m src.bm25 "your question"       # keywords only
python -m src.hybrid "your question"     # combined, shows which method found each chunk
```

## What I learned

- **Hybrid retrieval fixes real misses.** Semantic search ranked the chunk with the key sizes 6th. Adding BM25 pulled it into the top 3, and the bot answered correctly.
- **RRF rewards agreement.** A chunk that only one method ranks highly can still drop out. BM25's #1 result was left out because semantic search didn't rank it in its top 10.
- **Check the full chunk before judging retrieval.** I first thought retrieval had missed an answer, but I had only looked at a 300-character preview. The full chunk did contain the answer.
- **Citation format clashes.** NIST documents use their own bracketed reference numbers, like `[4]`. My first citation style (`[1]`, `[2]`, `[3]`) clashed with them, and the model cited a source that didn't exist. I switched to page-based citations, `(FIPS 203, p. 44)`, which fixed it.
- **Small models follow rules too literally.** gemma3 sometimes added the refusal sentence even after a correct answer. Making the rule explicit ("only if there is NO relevant information… and nothing else") fixed it.
- **Grounding works.** Asked about FIPS 204, which isn't loaded, the bot refused, even though the model probably knows the answer from training.

## Known issues

- NIST's own reference numbers (like `[4]`) sometimes appear inside answers, copied from the document text.
- The Sources list can show the same page twice when two chunks from one page are retrieved.
- Header cleaning is specific to FIPS 203.

## Progress

- [x] Project setup
- [x] Load NIST FIPS 203 PDF, clean the text, and split it into 140 chunks with page numbers
- [x] Store chunks as embeddings in ChromaDB
- [x] Retrieve the most relevant chunks for a question
- [x] Generate answers with a local LLM (Ollama), with page citations
- [x] Interactive chat interface
- [x] Hybrid retrieval: BM25 + embeddings with Reciprocal Rank Fusion
- [ ] Automated evaluation with the test questions
- [ ] Add FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA)
- [ ] Try reranking and a stronger embedding model

## Tech

Python · pypdf · ChromaDB · all-MiniLM-L6-v2 · rank-bm25 · Ollama · gemma3