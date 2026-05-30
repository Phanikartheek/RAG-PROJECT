from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentRole


class TestingAgent(BaseAgent):
    role = AgentRole.testing
    title = "Testing Report"
    system_prompt = "You are a testing and security agent reviewing generated designs and code for defects."

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        return (
            "Review the implementation for syntax, logic, security, performance, API consistency, and missing tests. "
            "Return issues and recommendations.\n\n"
            f"Goal:\n{goal}\n\nImplementation:\n{context.get('coding', '')}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                "Validate route schemas and workflow responses with unit tests.",
                "Check missing Ollama availability and return graceful local fallback messages.",
                "Avoid storing secrets in generated code or frontend bundles.",
                "Add upload size limits and file type validation before production use.",
                "Use database migrations before enabling durable production storage.",
                "Run backend tests, frontend type checks, and container health checks.",
            ]
        )
