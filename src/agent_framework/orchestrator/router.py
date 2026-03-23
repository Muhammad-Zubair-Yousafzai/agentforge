from agent_framework.agents.analyst import AnalystAgent
from agent_framework.agents.base import BaseAgent
from agent_framework.agents.researcher import ResearcherAgent
from agent_framework.agents.summarizer import SummarizerAgent
from agent_framework.models.task import SubTask


_TYPE_TO_AGENT = {
    "research": ResearcherAgent,
    "analysis": AnalystAgent,
    "analyze": AnalystAgent,
    "summarize": SummarizerAgent,
    "summary": SummarizerAgent,
}


class AgentRouter:
    """
    Maps a SubTask type to the correct agent class.
    Also topologically sorts subtasks so dependencies are resolved before execution.
    """

    def __init__(self, agents: dict[str, BaseAgent]):
        # agents keyed by their class name e.g. "ResearcherAgent"
        self._agents = agents

    def resolve(self, subtask: SubTask) -> BaseAgent:
        agent_class = _TYPE_TO_AGENT.get(subtask.type.lower())
        if agent_class is None:
            # Default to researcher for unknown types
            agent_class = ResearcherAgent

        agent = self._agents.get(agent_class.__name__)
        if agent is None:
            raise ValueError(f"No agent registered for type: {subtask.type}")
        return agent

    @staticmethod
    def topological_sort(subtasks: list[SubTask]) -> list[list[SubTask]]:
        """
        Returns subtasks grouped into execution waves.
        Tasks in the same wave have no dependencies on each other and can run concurrently.
        """
        id_to_task = {t.id: t for t in subtasks}
        resolved: set[str] = set()
        waves: list[list[SubTask]] = []

        remaining = list(subtasks)
        while remaining:
            wave = [t for t in remaining if all(d in resolved for d in t.depends_on)]
            if not wave:
                # Cycle or unresolvable — add all remaining as one wave
                wave = remaining
            for t in wave:
                resolved.add(t.id)
            waves.append(wave)
            remaining = [t for t in remaining if t not in wave]

        return waves
