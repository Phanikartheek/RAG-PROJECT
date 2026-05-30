from app.agents.base import AgentContext, BaseAgent, bullets
from app.schemas.messages import AgentOutput, AgentRole


class EvaluationAgent(BaseAgent):
    role = AgentRole.evaluation
    title = "Evaluation"
    system_prompt = "You are an evaluation agent scoring multi-agent output quality with practical feedback."

    async def run(self, goal: str, context: AgentContext, model: str | None = None) -> AgentOutput:
        output = await super().run(goal, context, model)
        output.score = self.score_context(context)
        output.metadata["rubric"] = {
            "research": 0.2,
            "architecture": 0.2,
            "implementation": 0.2,
            "testing": 0.2,
            "documentation": 0.2,
        }
        return output

    def build_prompt(self, goal: str, context: AgentContext) -> str:
        return (
            "Score the full workflow for research, architecture, code plan, tests, documentation, and task completion. "
            "Return concise feedback and next steps.\n\n"
            f"Goal:\n{goal}\n\nContext:\n{dict(context)}"
        )

    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        return bullets(
            [
                "Research quality: solid local-first technology selection.",
                "Architecture quality: modular separation of workflow, RAG, memory, LLM, and UI layers.",
                "Implementation quality: good scaffold with clear adapters; persistence and auth need production hardening.",
                "Testing quality: unit tests and frontend type checks should be expanded as features deepen.",
                "Task completion: strong starter platform that demonstrates the requested AI engineering concepts.",
            ]
        )

    def score_context(self, context: AgentContext) -> float:
        expected = ["manager", "research", "architecture", "coding", "testing", "documentation"]
        completed = sum(1 for key in expected if context.get(key))
        return round(completed / len(expected) * 100, 2)
