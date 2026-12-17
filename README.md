# Incident Copilot

A small RAG service that answers IT support questions from a history of past incidents. It finds similar incidents by meaning (vector search in PostgreSQL), lets an LLM write the answer with citations, and exposes the same search as an MCP server so any MCP client can use it. It runs fully free and local: embeddings with fastembed and answers with a local model through Ollama. Claude can be used instead by setting one variable.

Python · FastAPI · PostgreSQL · pgvector · SQLAlchemy · fastembed · Ollama (or the Anthropic API) · MCP · Docker · GitHub Actions

## How it works

```mermaid
flowchart LR
    Q["Question"] --> API["FastAPI /ask"]
    API -->|"embed (multilingual-mpnet)"| V[("PostgreSQL + pgvector")]
    V -->|"top-5 incidents"| API
    API -->|"incidents + question"| LLM["LLM<br/>(Ollama or Claude)"]
    LLM --> A["Answer with [#id] citations"]
    MCP["MCP client<br/>(Claude Code, Claude Desktop)"] -->|"search_incidents, get_incident_by_id"| S["MCP server"]
    S --> V
```

- `app/retrieval.py`: cosine-distance search over an HNSW index.
- `app/llm.py`: builds the prompt from the retrieved incidents and asks the model to answer only from them, citing `[#id]`. The provider is `LLM_PROVIDER=ollama` (default, free, local) or `anthropic`.
- `app/mcp_server.py`: the same search exposed as two MCP tools.
- Embeddings run locally with fastembed (ONNX, no API key needed). `/ask` needs a running Ollama (`ollama pull qwen3:1.7b`) or an Anthropic key.

## Data

500 synthetic incidents in Spanish for a transport company (VPN, printers, ERP locks, mobile app, backups, GPS...), generated deterministically from 30 scenarios by `data/generate.py`. They are fictional: no real company data is used.

## Run it

```bash
docker compose up -d
docker compose run --rm api python scripts/ingest.py
curl "localhost:8000/search?q=no%20puedo%20imprimir&k=3"
```

To use `/ask` with Ollama running on your machine:

```bash
OLLAMA_MODEL=qwen3:1.7b docker compose up -d
curl -X POST localhost:8000/ask -H "content-type: application/json" -d '{"question": "la vpn no conecta desde casa"}'
```

On Linux, Ollama must listen on all interfaces (`OLLAMA_HOST=0.0.0.0`) so the container can reach it.

To use Claude instead, set `LLM_PROVIDER=anthropic` and `ANTHROPIC_API_KEY`.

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

### Answer quality

`eval/run_answers.py` asks the 30 questions through the full pipeline (top-5 retrieval, then the LLM) and checks that the answer cites an incident of the right scenario. It is a deliberately strict automatic check: an answer that says "not enough information" counts as a miss.

```bash
OLLAMA_MODEL=qwen3:1.7b python -m eval.run_answers
```

| Model (local, CPU only) | Prompt | Right citation | Wrong citation | "Not enough information" |
| --- | --- | --- | --- | --- |
| qwen3:1.7b | first version | 11/30 (36.7 %) | 0 | 19 |
| qwen3:1.7b | tells the model that users describe problems in other words | 21/30 (70.0 %) | 0 | 9 |

About 15 seconds per answer on a CPU. Checked strictly (every incident an answer cites must belong to the right scenario), the model never cited a wrong incident in either run: all its failures were cases where it declined to answer even though retrieval had found the right incident. The script prints this stricter count too. The second prompt was tuned after seeing the first run on the same 30 questions. The 4-billion-parameter qwen3 model was too slow to evaluate on this CPU.

Limits to keep in mind: the data is synthetic, the questions were written by the author and there are only 30, and both the embedding model and the prompt were chosen on the same set, so treat the numbers as a baseline and not as a production figure.

Changing `EMBEDDING_MODEL` also needs a matching `EMBEDDING_DIM`, and the existing `incidents` table has to be dropped first (`DROP TABLE incidents`), because the vector size is fixed when the table is created.

## Tests

```bash
docker compose up -d db
pip install -r requirements.txt
python -m pytest -q
```

The tests use a deterministic fake embedder, so they run fast and need only PostgreSQL with pgvector. GitHub Actions runs them and builds the Docker image on every push and pull request.
