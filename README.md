# Incident Copilot

A small RAG service that answers IT support questions from a history of past incidents. It finds similar incidents by meaning (vector search in PostgreSQL), lets Claude write the answer with citations, and exposes the same search as an MCP server so any MCP client can use it.

Python · FastAPI · PostgreSQL · pgvector · SQLAlchemy · fastembed · Anthropic API · MCP · Docker · GitHub Actions

## How it works

```mermaid
flowchart LR
    Q["Question"] --> API["FastAPI /ask"]
    API -->|"embed (multilingual-mpnet)"| V[("PostgreSQL + pgvector")]
    V -->|"top-5 incidents"| API
    API -->|"incidents + question"| LLM["Claude"]
    LLM --> A["Answer with [#id] citations"]
    MCP["MCP client<br/>(Claude Code, Claude Desktop)"] -->|"search_incidents, get_incident_by_id"| S["MCP server"]
    S --> V
```

- `app/retrieval.py`: cosine-distance search over an HNSW index.
- `app/llm.py`: builds the prompt from the retrieved incidents and asks Claude to answer only from them, citing `[#id]`, or to say there is not enough information.
- `app/mcp_server.py`: the same search exposed as two MCP tools.
- Embeddings run locally with fastembed (ONNX, no API key needed). Only `/ask` needs an Anthropic key.

## Data

500 synthetic incidents in Spanish for a transport company (VPN, printers, ERP locks, mobile app, backups, GPS...), generated deterministically from 30 scenarios by `data/generate.py`. They are fictional: no real company data is used.

## Run it

```bash
docker compose up -d
docker compose run --rm api python scripts/ingest.py
curl "localhost:8000/search?q=no%20puedo%20imprimir&k=3"
```

To enable `/ask`, set `ANTHROPIC_API_KEY` in your shell before `docker compose up`:

```bash
curl -X POST localhost:8000/ask -H "content-type: application/json" -d '{"question": "la vpn no conecta desde casa"}'
```

## Use it from an MCP client

```bash
claude mcp add incident-copilot -- python -m app.mcp_server
```

Run it from the project folder with `DATABASE_URL` pointing at the database. Tools: `search_incidents(query, limit)` and `get_incident_by_id(incident_id)`.

## Evaluation

`eval/questions.jsonl` has 30 questions written in everyday words (different from the wording in the incidents). A question counts as a hit if one of the top-k results belongs to the scenario that explains the problem.

```bash
docker compose run --rm api python eval/run_eval.py
```

| Embedding model | hit@1 | hit@3 | hit@5 |
| --- | --- | --- | --- |
| paraphrase-multilingual-MiniLM-L12-v2 (384 dims) | 73.3 % | 83.3 % | 86.7 % |
| paraphrase-multilingual-mpnet-base-v2 (768 dims, default) | 83.3 % | 86.7 % | 93.3 % |

Failures with the default model, hit@3 (4 of 30): the VPN question phrased as "program to access the company network" returns user-onboarding incidents; "the ERP says someone else has the document open" is not matched to ERP record locks; "I pick up the handset and nothing rings" lands on Teams audio; "the spreadsheet won't let me use the automations" does not reach the Excel macros incident.

Limits to keep in mind: the data is synthetic, the questions were written by the author and there are only 30, and the model was chosen by comparing two options on the same set, so treat the numbers as a baseline and not as a production figure. The quality of the generated answers (not only retrieval) is not measured yet.

## Tests

```bash
docker compose up -d db
pip install -r requirements.txt
python -m pytest -q
```

The tests use a deterministic fake embedder, so they run fast and need only PostgreSQL with pgvector. GitHub Actions runs them and builds the Docker image on every push and pull request.
