from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentRole


class ResearchAgent(BaseAgent):
    role = AgentRole.research
    title = "Research Findings"
    system_prompt = "You are a research agent that grounds decisions in retrieved private documents and local knowledge."

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        return (
            "Analyze requirements and recommend technologies, algorithms, data sources, and constraints.\n\n"
            f"Goal:\n{goal}\n\nPlan:\n{context.get('manager', '')}\n\nRAG context:\n{context.get('rag_context', '')}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                "Frontend: React + TypeScript for a responsive engineering workspace.",
                "Backend: FastAPI for typed APIs and async orchestration.",
                "Workflow: LangGraph-style state machine for multi-agent execution.",
                "LLM: Ollama with Qwen 3 as primary, model configurable per run.",
                "RAG: Sentence Transformers embeddings with FAISS vector search.",
                "Memory: LangGraph state for short-term context and PostgreSQL for durable memory.",
                "Quality: testing agent feedback loop before final documentation and evaluation.",
            ]
        )
