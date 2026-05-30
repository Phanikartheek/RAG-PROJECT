import time
from uuid import uuid4

from app.agents import (
    ArchitectureAgent,
    CodingAgent,
    DocumentationAgent,
    EvaluationAgent,
    ManagerAgent,
    ResearchAgent,
    TestingAgent,
)
from app.agents.base import AgentContext, BaseAgent
from app.memory.store import memory_store
from app.rag.service import rag_service
from app.schemas.messages import AgentMessage, AgentOutput, MessageType, WorkflowRequest, WorkflowResponse
from app.services.analytics import analytics_service
from app.services.ollama import LLMClient, OllamaClient
from app.services.persistence import persistence_service


class WorkflowEngine:
    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or OllamaClient()
        self.agents: list[BaseAgent] = [
            ManagerAgent(self.llm),
            ResearchAgent(self.llm),
            ArchitectureAgent(self.llm),
            CodingAgent(self.llm),
            TestingAgent(self.llm),
            DocumentationAgent(self.llm),
            EvaluationAgent(self.llm),
        ]

    async def run(self, request: WorkflowRequest) -> WorkflowResponse:
        started = time.perf_counter()
        project_id = request.project_id or str(uuid4())
        rag_results = rag_service.retrieve(request.goal, top_k=request.top_k)
        context = AgentContext(
            project_id=project_id,
            rag_context=rag_service.assemble_context(request.goal, top_k=request.top_k),
        )
        outputs: list[AgentOutput] = []
        messages: list[AgentMessage] = []

        for agent in self.agents:
            messages.append(
                AgentMessage(
                    type=MessageType.task_request,
                    sender=self.agents[0].role,
                    recipient=agent.role,
                    content=f"Run {agent.role.value} agent for goal: {request.goal}",
                    metadata={"project_id": project_id},
                )
            )
            output = await agent.run(request.goal, context, model=request.model)
            outputs.append(output)
            context[agent.role.value] = output.content
            messages.append(
                AgentMessage(
                    type=MessageType.task_response,
                    sender=agent.role,
                    recipient=None,
                    content=output.content,
                    metadata={"project_id": project_id, "title": output.title, "score": output.score},
                )
            )

            if agent.role.value == "testing" and self._needs_self_correction(output.content):
                context["testing_feedback"] = output.content
                corrected = await CodingAgent(self.llm).run(request.goal, context, model=request.model)
                outputs.append(corrected)
                context["coding"] = corrected.content

        final_response = self._compose_final_response(request.goal, outputs)
        memory_store.add_messages(project_id, messages)
        memory_record = memory_store.remember(final_response, project_id=project_id, tags=["workflow", "final_response"])
        persistence_service.save_memory(
            key=memory_record.key,
            value=memory_record.value,
            project_id=memory_record.project_id,
            tags=memory_record.tags,
            created_at=memory_record.created_at.isoformat(),
        )

        elapsed = time.perf_counter() - started
        analytics_service.record_workflow(elapsed, retrieval_count=len(rag_results))
        metrics = {
            "project_id": project_id,
            "agent_count": len(self.agents),
            "retrieved_chunks": len(rag_results),
            "elapsed_seconds": round(elapsed, 3),
            "evaluation_score": next((output.score for output in outputs if output.role.value == "evaluation"), None),
        }
        response = WorkflowResponse(
            goal=request.goal,
            final_response=final_response,
            outputs=outputs,
            messages=messages,
            metrics=metrics,
        )
        persistence_service.save_workflow(response, model=request.model, top_k=request.top_k)
        return response

    def _needs_self_correction(self, testing_output: str) -> bool:
        markers = ["critical", "syntax error", "security vulnerability", "regenerate"]
        text = testing_output.lower()
        return any(marker in text for marker in markers)

    def _compose_final_response(self, goal: str, outputs: list[AgentOutput]) -> str:
        sections = [f"# Final Delivery\n\nGoal: {goal}"]
        for output in outputs:
            sections.append(f"## {output.title}\n{output.content}")
        return "\n\n".join(sections)


workflow_engine = WorkflowEngine()
