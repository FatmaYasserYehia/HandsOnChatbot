# Hands-On Chatbot

A question-answering service over a folder of PDF documents. It uses retrieval-augmented generation (RAG): it finds the
most relevant passages, passes them to a local Gemma 2 9B model, and returns an answer with citations (file, page and
snippet). The sample documents are three Stanford CS229 machine learning lecture transcripts.

## Quick start (Docker)

Requirements: Docker with Compose, about 10 GB of free memory for the model, and about 25 GB of free disk space.

```bash
docker compose up --build
```

The first run downloads the sample PDFs and about 7 GB of models, so it can take a while. Later runs reuse them.
When startup finishes:

- API: http://localhost:8000 (interactive docs at http://localhost:8000/docs)
- Chat UI: http://localhost:8501

## Using the API

| Endpoint | Purpose |
|---|---|
| `GET /health` | The web process is running. Returns 200 even while models load. |
| `GET /ready` | Returns 200 when the models and index are loaded, 503 before that. |
| `POST /ingest` | Re-reads the PDFs in `data/docs` and rebuilds the index. |
| `POST /ask` | Answers a question, with citations. |

```bash
curl http://localhost:8000/health
curl http://localhost:8000/ready

curl -X POST http://localhost:8000/ingest
# {"chunks":213}

curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Who is the instructor of this class?"}'
```

Example response (shortened):

```json
{
  "answer": "The instructor of this class is Andrew Ng.",
  "citations": [
    {"source": "MachineLearning-Lecture02.pdf", "page": 1, "snippet": "MachineLearning-Lecture02 ..."}
  ]
}
```

For follow-up questions, send the earlier turns in `history`:

```json
{
  "question": "Who defined it that way?",
  "history": [
    {"role": "user", "content": "What is machine learning?"},
    {"role": "assistant", "content": "Arthur Samuel defined it as ..."}
  ]
}
```

To use your own documents, put PDF files in `data/docs` and call `/ingest`. The sample files are indexed automatically
at startup.

## Tests

```bash
docker compose run --rm --no-deps api pytest -q
```

In a local environment, run `pytest -q`. The tests cover the API contract (health, readiness, citations and input
validation) with a fake handler. They do not load the models or check answer quality.

## Evaluation

[eval/report.md](eval/report.md) compares retrieving 2, 4 and 8 passages. The score is how many questions return at least
one passage containing an expected phrase.

| Passages (k) | Easy questions | Hard questions |
|---|---|---|
| 2 | 4/4 | 11/20 |
| 4 (current setting) | 4/4 | 15/20 |
| 8 | 4/4 | 17/20 |

The hard questions ask for specific facts, mostly in different words from the lectures. With the
current setting, retrieval misses about a quarter of them, so the chatbot will sometimes say it doesn't know the answer
to a question like these. The matching is strict: a passage that answers the question in other words counts as a miss.
The evaluation does not measure the quality of generated answers.

Embeddings are normalized before indexing. Without normalization, the current setting found only 9 of the 20 hard
questions.

To regenerate it after the models have been downloaded:

```bash
docker compose run --rm --no-deps api python eval/run_eval.py
```

## System boundaries

```
Browser -> Streamlit UI (8501) -> FastAPI (8000) -> ChatHandler -> FAISS index (in memory)
                                                               -> Gemma 2 9B (llama.cpp, CPU)
```

| Part | Responsibility |
|---|---|
| `misc/ui.py` | Chat page. Keeps the conversation and calls the API. |
| `api/main.py` | HTTP endpoints, input validation, readiness. |
| `core/chat_handler.py` | PDF loading, splitting, retrieval, prompting, citations. |
| `config/config.yaml` | Model paths, chunk size, number of passages, prompts. |
| `setup` service | One-time download of documents and models. |

What the system does not do:

- **No external AI service.** Embeddings and answers are computed locally. Internet access is needed only to build the
  images and download the models and sample documents.
- **No stored state.** The index is rebuilt at each startup, and the API does not remember conversations. Clients
  send `history` with each request.
- **PDF text only.** Other file types are ignored, and scanned pages are not read (no OCR). There is no upload endpoint.
- **One question at a time.** Requests queue behind a lock. On CPU an answer can take around a minute.
- **No authentication or rate limiting.** Do not expose it to an untrusted network.
- **Answers can be wrong.** Citations are the passages given to the model, not proof that each one supports the answer.


## Local development (without Docker)

Requires Python 3.12 and a C++ build toolchain.

```bash
bash scripts/data.sh ./data
bash scripts/models.sh ./models     # choose 2 (9B), which config.yaml expects
bash scripts/setup_venv.sh
source venv/bin/activate
uvicorn api.main:app                # terminal 1
bash scripts/start.sh               # terminal 2: chat UI
```

## Acknowledgements

Thanks to LangChain and the open-source community for their contributions to the tools and frameworks used in this
project.
