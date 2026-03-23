from agent_framework.agents.base import BaseAgent
from agent_framework.config import Settings
from agent_framework.llm.client import OllamaClient
from agent_framework.memory.memory_manager import MemoryManager
from agent_framework.models.agent import AgentConfig, AgentRole
from agent_framework.observability.tracer import Tracer
from agent_framework.tools.calculator import CalculatorTool
from agent_framework.tools.file_reader import FileReaderTool
from agent_framework.tools.registry import ToolRegistry


class AnalystAgent(BaseAgent):
    """
    Specialist in reasoning over data, finding patterns, and numerical analysis.
    Tools: calculator, file_reader
    """

    def __init__(
        self,
        llm: OllamaClient,
        memory: MemoryManager,
        tracer: Tracer,
        settings: Settings,
    ):
        tool_registry = ToolRegistry()
        tool_registry.register(CalculatorTool())
        tool_registry.register(FileReaderTool(settings))

        config = AgentConfig(
            role=AgentRole.ANALYST,
            model=settings.worker_model,
            max_iterations=6,
            tools=["calculator", "file_reader"],
        )

        super().__init__(
            config=config,
            llm=llm,
            tools=tool_registry,
            memory=memory,
            tracer=tracer,
            settings=settings,
        )
