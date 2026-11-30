# RAG From Scratch

A complete Retrieval-Augmented Generation (RAG) pipeline built in plain Python, without LangChain or LlamaIndex. It answers questions about your own PDF documents and cites the file and page each answer came from.

This project explores what every step of a RAG system does before using a framework that hides those details.

## How it works

```text
PDFs -> load -> chunk -> embed -> store (pgvector)
                                         |
question -> embed -> retrieve top chunks -> LLM -> answer with sources
```

| Step | File | What it does |
|------|------|--------------|
| 1. Load | `src/load.py` | Extracts text from each PDF page and keeps the file name and page number |
| 2. Chunk | `src/chunk.py` | Splits each page into pieces of about 250 words with a 40-word overlap |
| 3. Embed | `src/embed.py` | Turns each chunk into a 384-number vector that represents its meaning |
| 4. Store | `src/store.py` | Saves chunks and vectors in PostgreSQL using the pgvector extension |
| 5. Retrieve | `src/retrieve.py` | Embeds the question and finds the closest chunks by cosine distance |
| 6. Generate | `src/ask.py` | Sends the chunks and the question to an LLM that answers only from them |

## Tech stack

- **Python 3.12**
- **PostgreSQL 17 + pgvector** for vector storage and similarity search
- **sentence-transformers** with `BAAI/bge-small-en-v1.5` for embeddings
- **Hugging Face transformers** with `Qwen/Qwen2.5-1.5B-Instruct` for answer generation
- **Docker** to run the database

Everything runs locally. No API keys are needed.

## Getting started

### Requirements

- Python 3.10 or newer
- Docker Desktop
- About 5 GB of free disk space for the models

### Setup

```bash
git clone https://github.com/darshan-0206/rag-from-scratch.git
cd rag-from-scratch

python -m venv .venv
```

Activate the environment:

```bash
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the packages and start the database:

```bash
pip install -r requirements.txt
docker compose up -d
```

Create your settings file by copying the example:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

### Add your documents

Put one or more PDF files in the `data` folder. They must contain real text, not scanned images.

### Run

```bash
python src/store.py      # load, chunk, embed and save the documents
python src/retrieve.py   # optional: see which chunks match a question
python src/ask.py        # ask questions and get answers with sources
```

Run `store.py` again whenever you add or change documents. The first run of each script downloads a model, so it takes longer.

## Example

Tested with a 20-page software requirements specification. Retrieval for a broad question returned the conclusion and the introduction first, which are the best sources for an overview:

```text
Question: tell me about Project getacher

[1] Software_Requirements_Specification_for_Project_getacher_Autonomous.pdf page 20 (similarity 0.666)
[2] Software_Requirements_Specification_for_Project_getacher_Autonomous.pdf page 1 (similarity 0.660)
[3] Software_Requirements_Specification_for_getacher_Autonomous.pdf page 5 (similarity 0.654)
```

Example answer from `ask.py`:

```text
TODO: paste one real question and answer from ask.py here
```

## Design decisions

- **No framework.** Every step is a small function, so nothing is hidden.
- **pgvector instead of a dedicated vector database.** PostgreSQL is already used in most real systems, and one database for both data and vectors keeps things simple.
- **Page-level metadata on every chunk.** The source file and page travel with the text through the whole pipeline, which makes citations possible.
- **Strict system prompt.** The model is told to answer only from the retrieved context and to say so when the answer is not there. This reduces invented answers.
- **Sources printed by code, not by the model.** The source list is always accurate, even if the model cites badly.

## Limitations

- **Fixed-size chunking** cuts through sentences and paragraphs. Splitting on headings and paragraphs would give cleaner chunks.
- **Vector search only.** Exact terms such as codes and names are better found with keyword search. Hybrid search would combine both.
- **Small local model.** It is slow on a CPU and less accurate than larger models.
- **Full rebuild on every ingest.** The table is emptied and refilled each time. A real system would update only changed documents.
- **English only.** The embedding model is trained on English text.
- **No evaluation set.** Quality was checked by hand with a few questions, not measured.

## Next steps

These are planned for the follow-up project:

- FastAPI backend and React chat UI with streaming answers
- Hybrid search and reranking
- An evaluation set to measure answer quality

## Author

**Darshan Reddy**  
[@darshan-0206](https://github.com/darshan-0206)