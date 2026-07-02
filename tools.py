"""Retrieval tools available to the research agent.

Two tools mirror the classic agentic-RAG split:

* ``local_knowledge_search`` — searches a small on-disk knowledge base
  (stand-in for a vector DB tool; keyword-overlap scoring keeps the demo
  dependency-free).
* ``web_search`` — live web search through Firecrawl's REST API. Requires
  the ``FIRECRAWL_API_KEY`` environment variable; degrades gracefully to a
  clear message when the key is absent.
"""

import os
import re

import requests
from crewai.tools import tool

KNOWLEDGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "knowledge", "docs.md")


def _score(query: str, passage: str) -> int:
    q_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    p_terms = set(re.findall(r"[a-z0-9]+", passage.lower()))
    return len(q_terms & p_terms)


@tool("Local knowledge search")
def local_knowledge_search(query: str) -> str:
    """Search the local knowledge base and return the most relevant passages
    for the given query. Use this first for questions about the Aurora
    Analytics platform."""
    if not os.path.exists(KNOWLEDGE_FILE):
        return "Knowledge base file not found."
    with open(KNOWLEDGE_FILE, encoding="utf-8") as f:
        passages = [p.strip() for p in f.read().split("\n\n") if p.strip()]
    ranked = sorted(passages, key=lambda p: _score(query, p), reverse=True)
    top = [p for p in ranked[:3] if _score(query, p) > 0]
    if not top:
        return "No relevant passages found in the local knowledge base."
    return "\n\n---\n\n".join(top)


@tool("Web search")
def web_search(query: str) -> str:
    """Search the live web for up-to-date information about the query and
    return the top results (title, URL, snippet)."""
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return ("Web search unavailable: set the FIRECRAWL_API_KEY "
                "environment variable. Answer from local knowledge instead.")
    resp = requests.post(
        "https://api.firecrawl.dev/v1/search",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"query": query, "limit": 3},
        timeout=30,
    )
    resp.raise_for_status()
    results = resp.json().get("data", [])
    if not results:
        return "Web search returned no results."
    lines = []
    for r in results:
        lines.append(f"- {r.get('title', 'untitled')} ({r.get('url', '')})\n"
                     f"  {r.get('description', '')}")
    return "\n".join(lines)
