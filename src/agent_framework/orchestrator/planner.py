from agent_framework.config import Settings
from agent_framework.llm.client import OllamaClient
from agent_framework.llm.parser import parse_subtask_list
from agent_framework.llm.prompts import PLANNER_SYSTEM
from agent_framework.models.message import Conversation, MessageRole
from agent_framework.models.task import SubTask, TaskStatus


class TaskPlanner:
    """
    Uses the LLM to decompose a high-level task into an ordered list of SubTasks.
    Falls back to a single research+summarize pair if parsing fails.
    """

    def __init__(self, llm: OllamaClient, settings: Settings):
        self.llm = llm
        self.settings = settings

    async def decompose(self, task_input: str) -> list[SubTask]:
        conv = Conversation()
        conv.add(MessageRole.SYSTEM, PLANNER_SYSTEM)
        conv.add(MessageRole.USER, f"Task: {task_input}")

        text, _, _ = await self.llm.chat(
            conversation=conv,
            model=self.settings.orchestrator_model,
        )

        raw_subtasks = parse_subtask_list(text)

        if not raw_subtasks:
            # Fallback decomposition
            return self._fallback(task_input)

        subtasks = []
        for raw in raw_subtasks:
            subtasks.append(SubTask(
                id=raw.get("id", f"t{len(subtasks)+1}"),
                type=raw.get("type", "research"),
                input=raw.get("input", task_input),
                depends_on=raw.get("depends_on", []),
                status=TaskStatus.PENDING,
            ))

        return subtasks

    def _fallback(self, task_input: str) -> list[SubTask]:
        return [
            SubTask(id="t1", type="research", input=task_input, depends_on=[]),
            SubTask(id="t2", type="summarize", input=f"Summarize the findings: {task_input}", depends_on=["t1"]),
        ]
