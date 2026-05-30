from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentRole


class DocumentationAgent(BaseAgent):
    role = AgentRole.documentation
    title = "Documentation"
    system_prompt = "You are a documentation agent that writes concise engineering docs and deployment notes."

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        return (
            "Generate README, API documentation, architecture notes, deployment instructions, and user guidance.\n\n"
            f"Goal:\n{goal}\n\nArchitecture:\n{context.get('architecture', '')}\n\nTesting:\n{context.get('testing', '')}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                "README: explain local-first purpose, setup, Ollama model selection, and workflow usage.",
                "API docs: describe health, workflow, document, memory, and analytics endpoints.",
                "Architecture docs: show frontend, backend, workflow, memory, RAG, and Ollama layers.",
                "Deployment guide: include Docker Compose, PostgreSQL, Ollama, and Nginx notes.",
                "User manual: upload documents, submit a goal, inspect agent outputs, review evaluation.",
            ]
        )
