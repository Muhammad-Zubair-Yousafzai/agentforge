from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from agent_framework.config import Settings, settings
from agent_framework.memory.memory_manager import MemoryManager
from agent_framework.orchestrator.orchestrator import Orchestrator


@lru_cache()
def get_settings() -> Settings:
    return settings


@lru_cache()
def get_orchestrator_instance() -> Orchestrator:
    return Orchestrator(settings)


@lru_cache()
def get_memory_manager_instance() -> MemoryManager:
    return get_orchestrator_instance().memory


async def get_orchestrator() -> Orchestrator:
    return get_orchestrator_instance()


async def get_memory_manager() -> MemoryManager:
    return get_memory_manager_instance()
