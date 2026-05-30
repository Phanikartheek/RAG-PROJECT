from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentRole


class CodingAgent(BaseAgent):
    role = AgentRole.coding
    title = "Implementation Plan"
    system_prompt = "You are a coding agent producing maintainable full-stack implementation plans and code outlines."

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        feedback = context.get("testing_feedback", "No prior testing feedback.")
        return (
            "Generate implementation details, module structure, APIs, schemas, and integration points. "
            "If testing feedback is present, correct the design.\n\n"
            f"Goal:\n{goal}\n\nArchitecture:\n{context.get('architecture', '')}\n\nTesting feedback:\n{feedback}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                "Create FastAPI routers for workflows, documents, memory, analytics, auth, and health.",
                "Define typed message contracts for task requests, task responses, status events, and shared context.",
                "Implement agent classes behind a shared BaseAgent interface.",
                "Use an OllamaClient adapter so models can switch between qwen3, llama3, deepseek-r1, and mistral.",
                "Build RAG ingestion with extraction, cleaning, chunking, metadata, embeddings, and vector search.",
                "Add React pages for dashboard, chat workspace, agent monitor, document upload, memory explorer, analytics, and settings.",
                "Containerize services with Docker Compose for local deployment.",
            ]
        )
