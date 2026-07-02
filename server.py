"""Agentic RAG service: Qwen 3 (via Ollama) + CrewAI + LitServe.

Flow per request:
  1. ``decode_request`` extracts the user query from the JSON body.
  2. ``predict`` kicks off a two-agent Crew:
       - a Research Analyst that decides which tool to call
         (local knowledge search and/or Firecrawl web search) and
         distills insights, and
       - a Technical Writer that turns those insights into the final answer.
  3. ``encode_response`` wraps the answer for the client.

Prerequisites:
  * Ollama running locally with the model pulled:  ``ollama pull qwen3``
  * Optional: ``FIRECRAWL_API_KEY`` env var for live web search.

Start the server:  python server.py   (listens on http://localhost:8000)
"""

import os

import litserve as ls
from crewai import LLM, Agent, Crew, Process, Task

from tools import local_knowledge_search, web_search


class AgenticRAGAPI(ls.LitAPI):
    def setup(self, device):
        # Local, private LLM served by Ollama. CrewAI routes to it through
        # the "ollama/" model prefix.
        llm = LLM(
            model=os.getenv("OLLAMA_MODEL", "ollama/qwen3"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        )

        retriever = Agent(
            role="Research Analyst",
            goal="Gather the context needed to answer the user's question, "
                 "choosing the right retrieval tool for the job.",
            backstory="You are a meticulous researcher. You first check the "
                      "local knowledge base; you only reach for web search "
                      "when the local corpus cannot answer the question.",
            tools=[local_knowledge_search, web_search],
            llm=llm,
            verbose=True,
        )

        writer = Agent(
            role="Technical Writer",
            goal="Turn research insights into a clear, direct answer.",
            backstory="You write concise, well-structured answers grounded "
                      "strictly in the research notes you are given.",
            llm=llm,
            verbose=True,
        )

        research_task = Task(
            description="Research the following user question and produce "
                        "bullet-point insights with any relevant facts you "
                        "retrieved: {query}",
            expected_output="A short list of factual insights that answer "
                            "or inform the question.",
            agent=retriever,
        )

        write_task = Task(
            description="Using the research insights, write the final "
                        "answer to the user's question: {query}",
            expected_output="A clear, complete answer in plain prose.",
            agent=writer,
            context=[research_task],
        )

        self.crew = Crew(
            agents=[retriever, writer],
            tasks=[research_task, write_task],
            process=Process.sequential,
        )

    def decode_request(self, request):
        return request["query"]

    def predict(self, query):
        result = self.crew.kickoff(inputs={"query": query})
        return result.raw

    def encode_response(self, output):
        return {"answer": output}


if __name__ == "__main__":
    api = AgenticRAGAPI()
    server = ls.LitServer(api, accelerator="cpu")
    server.run(port=8000)
