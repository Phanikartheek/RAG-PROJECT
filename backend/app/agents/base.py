from abc import ABC, abstractmethod

from app.schemas.messages import AgentOutput, AgentRole
from app.services.ollama import LLMClient


class AgentContext(dict):
    """Shared context passed through each agent in the workflow."""


class BaseAgent(ABC):
    role: AgentRole
    title: str
    system_prompt: str

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    async def run(self, goal: str, context: AgentContext, model: str | None = None) -> AgentOutput:
        prompt = self.build_prompt(goal, context)
        content = await self.llm.generate(prompt=prompt, model=model, system=self.system_prompt)
        if content.startswith("Local LLM unavailable"):
            content = self.fallback(goal, context, content)
        return AgentOutput(role=self.role, title=self.title, content=content, metadata={"agent": self.role.value})

    @abstractmethod
    def build_prompt(self, goal: str, context: AgentContext) -> str:
        raise NotImplementedError

    @abstractmethod
    def fallback(self, goal: str, context: AgentContext, reason: str) -> str:
        raise NotImplementedError


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)
