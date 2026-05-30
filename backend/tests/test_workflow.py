import asyncio

from app.schemas.messages import WorkflowRequest
from app.services.ollama import DeterministicLLM
from app.workflow.engine import WorkflowEngine


def test_workflow_returns_all_core_agent_outputs():
    engine = WorkflowEngine(llm=DeterministicLLM())
    response = asyncio.run(engine.run(WorkflowRequest(goal="Build a crop recommendation system")))

    roles = [output.role.value for output in response.outputs]

    assert response.metrics["agent_count"] == 7
    assert "manager" in roles
    assert "research" in roles
    assert "architecture" in roles
    assert "coding" in roles
    assert "testing" in roles
    assert "documentation" in roles
    assert "evaluation" in roles
    assert response.final_response.startswith("# Final Delivery")
