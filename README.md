# qwen-agentic-rag

A fully private agentic-RAG API: a locally-served **Qwen 3** model (via
Ollama) drives a two-agent **CrewAI** pipeline — a research agent that
picks between a local knowledge-base tool and **Firecrawl** web search,
and a writer agent that composes the final answer — all deployed as an
HTTP endpoint with **LitServe**.

Why agentic RAG instead of a fixed pipeline? The retrieval step is a
*decision*, not a constant: the research agent inspects the query and
chooses which source to consult (local corpus first, live web only when
needed), then a second agent turns the retrieved insights into prose.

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

```mermaid
flowchart LR
    C[client.py] -- "POST /predict {query}" --> S[LitServe server]
    S --> D[decode_request]
    D --> P["predict: crew.kickoff"]
    subgraph Crew [CrewAI - sequential]
        RA[Research Analyst agent] --> WR[Technical Writer agent]
    end
    P --> RA
    RA -- "tool call" --> KB[(knowledge/docs.md)]
    RA -- "tool call" --> FC[Firecrawl web search]
    RA -. "LLM calls" .-> OL[Ollama: qwen3]
    WR -. "LLM calls" .-> OL
    WR --> E[encode_response]
    E -- "{answer}" --> C
```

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
