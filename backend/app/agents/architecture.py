from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentRole


class ArchitectureAgent(BaseAgent):
    role = AgentRole.architecture
    title = "Architecture Design"
    system_prompt = "You are a software architect designing modular local-first AI systems."

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        return (
            "Create a production architecture with components, API boundaries, data flow, and failure handling.\n\n"
            f"Goal:\n{goal}\n\nResearch:\n{context.get('research', '')}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                "React workspace sends goals, document uploads, and settings to FastAPI.",
                "FastAPI exposes workflow, document, memory, analytics, and auth services.",
                "Workflow service passes structured messages through manager, research, architecture, coding, testing, documentation, and evaluation agents.",
                "RAG service extracts text, chunks documents, embeds chunks, and retrieves top-k context.",
                "Memory service stores current workflow state and durable user/project memories.",
                "Ollama adapter isolates local model calls from agent logic.",
                "Evaluation service scores task completion, code quality, architecture quality, retrieval use, and documentation quality.",
            ]
        )
