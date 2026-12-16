# Agentic RAG with Qwen 3 and CrewAI

Serve a two-agent retrieval pipeline through **LitServe**. A **CrewAI**
research agent checks a local knowledge base and can request **Firecrawl**
web search when needed. A writer agent uses the retrieved information to
compose the response. **Ollama** runs Qwen 3 locally.

The optional search tool sends queries to Firecrawl when
`FIRECRAWL_API_KEY` is set. Leave it unset to disable that external search.

## Upstream projects

- [CrewAI](https://github.com/crewAIInc/crewAI) — agent orchestration
- [LitServe](https://github.com/Lightning-AI/LitServe) — model/agent serving
- [Firecrawl](https://github.com/mendableai/firecrawl) — web search & scraping API
- [Ollama](https://github.com/ollama/ollama) — local LLM runtime
- [Qwen 3](https://github.com/QwenLM/Qwen3) — the LLM

## Code map

| File | Responsibility |
|------|----------------|
| `server.py` | LitServe `AgenticRAGAPI`: `setup` builds the LLM, both agents, tasks, and the Crew; `decode_request` → `predict` (crew kickoff) → `encode_response` |
| `tools.py` | The two retrieval tools: `local_knowledge_search` (keyword scoring over the corpus, a stand-in for a vector DB tool) and `web_search` (Firecrawl REST API) |
| `knowledge/docs.md` | Small sample corpus (fictional product docs) the local tool searches |
| `client.py` | Minimal `requests` client that POSTs a query to the endpoint |
| `requirements.txt` | crewai, litserve, requests |

## Architecture

![Agentic RAG with Qwen 3 and CrewAI · Architecture and data flow](docs/architecture.svg)

## Run it

1. Install and start [Ollama](https://ollama.com), then pull the model:

   ```bash
   ollama pull qwen3
   ```

2. Install dependencies and start the server:

   ```bash
   pip install -r requirements.txt
   python server.py          # serves http://localhost:8000
   ```

3. Query it from another terminal:

   ```bash
   python client.py "How long are raw events retained on the standard plan?"
   ```

### Configuration (env vars, all optional)

| Variable | Default | Purpose |
|----------|---------|---------|
| `OLLAMA_MODEL` | `ollama/qwen3` | Any Ollama-served model CrewAI supports |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama endpoint |
| `FIRECRAWL_API_KEY` | *(unset)* | Enables live web search; get one at firecrawl.dev. Placeholder only — never commit real keys |

Without `FIRECRAWL_API_KEY` the service still works: the web-search tool
reports it is unavailable and the research agent answers from the local
knowledge base.
