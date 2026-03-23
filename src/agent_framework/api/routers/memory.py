from fastapi import APIRouter, Depends

from agent_framework.api.dependencies import get_memory_manager
from agent_framework.api.schemas import MemorySearchRequest, MemorySearchResult
from agent_framework.memory.memory_manager import MemoryManager

router = APIRouter(prefix="/memory", tags=["memory"])


@router.post("/search", response_model=list[MemorySearchResult])
async def search_memory(
    request: MemorySearchRequest,
    memory: MemoryManager = Depends(get_memory_manager),
):
    """Search agent long-term memory by semantic similarity."""
    results = await memory.long_term.search(
        query=request.query,
        top_k=request.top_k,
        agent_role=request.agent_role,
    )
    return [
        MemorySearchResult(
            text=r["text"],
            score=r["score"],
            agent_role=r.get("agent_role"),
            task_id=r.get("task_id"),
        )
        for r in results
    ]


@router.delete("/{point_id}")
async def delete_memory(
    point_id: str,
    memory: MemoryManager = Depends(get_memory_manager),
):
    """Delete a specific memory by its Qdrant point ID."""
    await memory.long_term.delete(point_id)
    return {"deleted": point_id}
