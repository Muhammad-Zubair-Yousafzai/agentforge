from agent_framework.agents.base import BaseAgent
from agent_framework.config import Settings
from agent_framework.llm.client import OllamaClient
from agent_framework.memory.memory_manager import MemoryManager
from agent_framework.models.agent import AgentConfig, AgentRole
from agent_framework.observability.tracer import Tracer
from agent_framework.tools.registry import ToolRegistry
from agent_framework.tools.search import DuckDuckGoSearchTool


class ResearcherAgent(BaseAgent):
    """
    Specialist in finding information via web search.
    Tools: search
    """

    def __init__(
        self,
        llm: OllamaClient,
        memory: MemoryManager,
        tracer: Tracer,
        settings: Settings,
    ):
        tool_registry = ToolRegistry()
        tool_registry.register(DuckDuckGoSearchTool(settings))

        config = AgentConfig(
            role=AgentRole.RESEARCHER,
            model=settings.worker_model,
            max_iterations=8,
            tools=["search"],
        )

        super().__init__(
            config=config,
            llm=llm,
            tools=tool_registry,
            memory=memory,
            tracer=tracer,
            settings=settings,
        )
