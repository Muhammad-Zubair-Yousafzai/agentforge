import asyncio
from typing import AsyncIterator, Optional

from agent_framework.agents.analyst import AnalystAgent
from agent_framework.agents.researcher import ResearcherAgent
from agent_framework.agents.summarizer import SummarizerAgent
from agent_framework.config import Settings
from agent_framework.llm.client import OllamaClient
from agent_framework.memory.memory_manager import MemoryManager
from agent_framework.models.task import Task, TaskResult, TaskStatus
from agent_framework.models.trace import EventType
from agent_framework.observability.tracer import Tracer
from agent_framework.orchestrator.handoff import HandoffManager
from agent_framework.orchestrator.planner import TaskPlanner
from agent_framework.orchestrator.router import AgentRouter


class Orchestrator:
    """
    Top-level coordinator.

    Flow:
    1. TaskPlanner decomposes input into SubTasks
    2. AgentRouter topologically sorts them into execution waves
    3. Tasks in each wave run concurrently via asyncio.gather
    4. HandoffManager packages results as context for dependent tasks
    5. Final TaskResult returned
    """

    def __init__(self, settings: Settings):
        self.settings = settings

        # Shared infrastructure
        self.tracer = Tracer(settings)
        self.memory = MemoryManager(settings)
        self.llm = OllamaClient(settings)

        # Agents (shared instances, stateless run())
        researcher = ResearcherAgent(self.llm, self.memory, self.tracer, settings)
        analyst = AnalystAgent(self.llm, self.memory, self.tracer, settings)
        summarizer = SummarizerAgent(self.llm, self.memory, self.tracer, settings)

        agents = {
            ResearcherAgent.__name__: researcher,
            AnalystAgent.__name__: analyst,
            SummarizerAgent.__name__: summarizer,
        }

        self.planner = TaskPlanner(self.llm, settings)
        self.router = AgentRouter(agents)
        self.handoff = HandoffManager()

        # SSE event queue for streaming progress
        self._event_queue: Optional[asyncio.Queue] = None

    async def init(self) -> None:
        """Must be called once before use."""
        await self.memory.init()

    _GREETINGS = {"hi", "hello", "hey", "hiya", "howdy", "sup", "yo", "thanks", "thank you", "ty", "bye", "goodbye"}

    def _greeting_response(self, text: str, task_id: str) -> Optional[TaskResult]:
        normalized = text.strip().lower().rstrip("!.,?")
        if normalized not in self._GREETINGS:
            return None
        reply = (
            "Hello! I'm AgentForge, a multi-agent AI system. I can help you with:\n\n"
            "- **Research** — searching the web for current information\n"
            "- **Analysis** — calculations, comparisons, file analysis\n"
            "- **Summaries** — synthesizing information into clear answers\n\n"
            "Try asking me something like:\n"
            "- \"Research the latest advances in quantum computing\"\n"
            "- \"Compare Python vs Go for backend development\"\n"
            "- \"What are the key trends in AI for 2025?\"\n\n"
            "You can also attach a PDF or text file and ask me to analyze it."
        )
        return TaskResult(task_id=task_id, agent_role="orchestrator", output=reply, status=TaskStatus.COMPLETED)

    async def run(self, task_input: str) -> TaskResult:
        """Execute a task end-to-end."""
        trace_id = self.tracer.new_trace()

        task = Task(input=task_input)

        greeting = self._greeting_response(task_input, task.id)
        if greeting:
            self._emit({"event": "done", "output": greeting.output})
            return greeting
        orch_span = self.tracer.start_span(
            EventType.ORCHESTRATOR_START,
            name=f"orchestrator",
            metadata={"trace_id": trace_id, "task_id": task.id},
        )
        task.status = TaskStatus.IN_PROGRESS
        self._emit({"event": "task_started", "task_id": task.id, "input": task_input})

        # 1. Decompose
        subtasks = await self.planner.decompose(task_input)
        task.subtasks = subtasks
        self._emit({"event": "plan_ready", "subtasks": [s.model_dump() for s in subtasks]})

        # 2. Sort into waves
        waves = AgentRouter.topological_sort(subtasks)

        # 3. Execute wave by wave
        completed_results: list[TaskResult] = []
        final_result = None

        for wave_idx, wave in enumerate(waves):
            self._emit({"event": "wave_start", "wave": wave_idx, "tasks": [t.id for t in wave]})

            # Build handoff context from all prior results
            context = self.handoff.build_context(completed_results)

            # Run all tasks in this wave concurrently
            coros = []
            for subtask in wave:
                agent = self.router.resolve(subtask)
                subtask.status = TaskStatus.IN_PROGRESS
                self._emit({"event": "agent_dispatched", "agent": agent.role.value, "subtask_id": subtask.id})

                coros.append(
                    agent.run(
                        task_input=subtask.input,
                        task_id=task.id,
                        subtask_id=subtask.id,
                        handoff_context=context if subtask.depends_on else None,
                    )
                )

            wave_results = await asyncio.gather(*coros, return_exceptions=False)

            for subtask, result in zip(wave, wave_results):
                subtask.status = result.status
                completed_results.append(result)
                self._emit({
                    "event": "agent_completed",
                    "agent": result.agent_role,
                    "subtask_id": subtask.id,
                    "status": result.status.value,
                })
                final_result = result  # last result is candidate for final

        # 4. Wrap up
        task.status = TaskStatus.COMPLETED
        summary = self.tracer.summary(trace_id)

        self._emit({"event": "task_completed", "task_id": task.id, "summary": summary})
        self.tracer.end_span(orch_span, metadata=summary)
        self.tracer.export_jsonl(trace_id)

        return final_result or TaskResult(
            task_id=task.id,
            agent_role="orchestrator",
            output="No result produced.",
            status=TaskStatus.FAILED,
        )

    def attach_queue(self, queue: asyncio.Queue) -> None:
        """Attach an asyncio.Queue to receive SSE events."""
        self._event_queue = queue

    def detach_queue(self) -> None:
        self._event_queue = None

    def _emit(self, event: dict) -> None:
        if self._event_queue:
            try:
                self._event_queue.put_nowait(event)
            except asyncio.QueueFull:
                pass
