from fastapi import APIRouter, HTTPException

from app.schemas.messages import WorkflowRequest, WorkflowResponse
from app.services.persistence import persistence_service
from app.workflow.engine import workflow_engine

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post("/run", response_model=WorkflowResponse)
async def run_workflow(request: WorkflowRequest) -> WorkflowResponse:
    return await workflow_engine.run(request)


@router.get("")
async def list_workflows(limit: int = 20) -> dict:
    return {"items": persistence_service.list_workflows(limit=limit)}


@router.get("/{run_id}")
async def get_workflow(run_id: str) -> dict:
    workflow = persistence_service.get_workflow(run_id)
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    return workflow
