"""Tiny client for the agentic RAG endpoint.

Usage:
    python client.py "How long are raw events retained on the standard plan?"
"""

import sys

import requests


def main() -> None:
    query = " ".join(sys.argv[1:]) or \
        "How long are raw events retained on the standard plan?"
    resp = requests.post(
        "http://localhost:8000/predict",
        json={"query": query},
        timeout=300,
    )
    resp.raise_for_status()
    print(resp.json()["answer"])


if __name__ == "__main__":
    main()
