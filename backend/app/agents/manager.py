from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentRole


class ManagerAgent(BaseAgent):
    role = AgentRole.manager
    title = "Execution Plan"
    system_prompt = "You are a senior engineering manager coordinating a local multi-agent AI team."

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        return (
            "Break the user goal into specialist tasks for research, architecture, coding, "
            "testing, documentation, and evaluation. Keep the plan concrete.\n\n"
            f"Goal:\n{goal}\n\nRetrieved context:\n{context.get('rag_context', 'No retrieved context')}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                f"Clarify objective: {goal}",
                "Research domain requirements and useful libraries.",
                "Design backend, frontend, database, RAG, memory, and agent workflow boundaries.",
                "Generate implementation modules and integration contracts.",
                "Run testing and security checks.",
                "Generate user and deployment documentation.",
                "Evaluate completeness, quality, and remaining risks.",
            ]
        )
