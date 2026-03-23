import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from agent_framework.api.dependencies import get_orchestrator
from agent_framework.api.schemas import RunTaskRequest, TaskResultResponse
from agent_framework.orchestrator.orchestrator import Orchestrator

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResultResponse)
async def run_task(
    request: RunTaskRequest,
    orchestrator: Orchestrator = Depends(get_orchestrator),
):
    """Run a task synchronously and return the final result."""
    result = await orchestrator.run(request.task)
    return TaskResultResponse(
        task_id=result.task_id,
        status=result.status,
        output=result.output,
        agent_role=result.agent_role,
        tool_calls_made=result.tool_calls_made,
        error=result.error,
    )


@router.post("/stream")
async def run_task_stream(
    request: RunTaskRequest,
    orchestrator: Orchestrator = Depends(get_orchestrator),
):
    """
    Run a task with Server-Sent Events streaming.
    Each event is a JSON object describing agent progress.
    """
    queue: asyncio.Queue = asyncio.Queue(maxsize=100)
    orchestrator.attach_queue(queue)

    async def event_generator():
        task = asyncio.create_task(orchestrator.run(request.task))

        while not task.done() or not queue.empty():
            try:
                event = queue.get_nowait()
                yield f"data: {json.dumps(event)}\n\n"
            except asyncio.QueueEmpty:
                await asyncio.sleep(0.05)

        orchestrator.detach_queue()

        # Send final result
        try:
            result = task.result()
            yield f"data: {json.dumps({'event': 'done', 'output': result.output})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'event': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
