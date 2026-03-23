from agent_framework.agents.base import BaseAgent
from agent_framework.config import Settings
from agent_framework.llm.client import OllamaClient
from agent_framework.memory.memory_manager import MemoryManager
from agent_framework.models.agent import AgentConfig, AgentRole
from agent_framework.observability.tracer import Tracer
from agent_framework.tools.registry import ToolRegistry


class SummarizerAgent(BaseAgent):
    """
    Specialist in synthesizing multi-agent outputs into a clean final deliverable.
    No tools — pure LLM reasoning over provided context.
    """

    def __init__(
        self,
        llm: OllamaClient,
        memory: MemoryManager,
        tracer: Tracer,
        settings: Settings,
    ):
        config = AgentConfig(
            role=AgentRole.SUMMARIZER,
            model=settings.worker_model,
            max_iterations=3,
            tools=[],
        )

        super().__init__(
            config=config,
            llm=llm,
            tools=ToolRegistry(),
            memory=memory,
            tracer=tracer,
            settings=settings,
        )
