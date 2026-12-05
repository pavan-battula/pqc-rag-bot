# PQC RAG Bot

A Q&A bot that answers questions about post-quantum cryptography (PQC) using official NIST documents, with citations to the source document and page.

🚧 Work in progress

## Progress
- [x] Project setup
- [x] Load NIST FIPS 203 PDF, clean the text, and split it into 140 chunks with page numbers
- [ ] Store chunks as embeddings in ChromaDB
- [ ] Retrieve the most relevant chunks for a question
- [ ] Generate answers with a local LLM (Ollama), with citations
- [ ] Evaluate with known-answer test questions

## Tech
Python · pypdf · ChromaDB · Ollama