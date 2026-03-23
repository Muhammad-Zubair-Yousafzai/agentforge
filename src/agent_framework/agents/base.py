import json
from typing import Optional

from agent_framework.config import Settings
from agent_framework.llm.client import OllamaClient
from agent_framework.llm.parser import parse_tool_call
from agent_framework.llm.prompts import get_system_prompt
from agent_framework.memory.memory_manager import MemoryManager
from agent_framework.memory.short_term import ConversationBuffer
from agent_framework.models.agent import AgentConfig, AgentRole
from agent_framework.models.message import MessageRole
from agent_framework.models.task import TaskResult, TaskStatus
from agent_framework.models.trace import EventType
from agent_framework.observability.tracer import Tracer
from agent_framework.tools.registry import ToolRegistry


class BaseAgent:
    """
    Core ReAct loop agent.

    Each call to run() is stateless — a fresh ConversationBuffer is created,
    long-term memory is injected as context, and the loop runs until the LLM
    produces a plain-text final answer (no tool call).
    """

    def __init__(
        self,
        config: AgentConfig,
        llm: OllamaClient,
        tools: ToolRegistry,
        memory: MemoryManager,
        tracer: Tracer,
        settings: Settings,
    ):
        self.config = config
        self.llm = llm
        self.tools = tools
        self.memory = memory
        self.tracer = tracer
        self.settings = settings

    @property
    def role(self) -> AgentRole:
        return self.config.role

    async def run(
        self,
        task_input: str,
        task_id: str,
        subtask_id: Optional[str] = None,
        handoff_context: Optional[str] = None,
    ) -> TaskResult:
        """Execute the ReAct loop for a given task input."""

        agent_span = self.tracer.start_span(
            EventType.AGENT_START,
            name=f"{self.role.value}",
            metadata={"task_id": task_id, "input": task_input[:200]},
        )

        tool_calls_made = 0
        error = None
        final_output = ""

        try:
            # 1. Fetch relevant long-term memories
            mem_span = self.tracer.start_span(EventType.MEMORY_READ, name="memory_search")
            memory_block = await self.memory.search_relevant(task_input, self.role.value)
            self.tracer.end_span(mem_span, metadata={"found": bool(memory_block)})

            # 2. Build system prompt with memory + handoff context injected
            system_prompt = get_system_prompt(
                self.role,
                memory_block=memory_block,
                handoff_context=handoff_context or "",
            )

            # 3. Initialise short-term buffer
            buffer = self.memory.new_buffer()
            buffer.set_system(system_prompt)
            buffer.add(MessageRole.USER, task_input)

            # 4. ReAct loop
            for iteration in range(self.config.max_iterations):
                llm_span = self.tracer.start_span(
                    EventType.LLM_CALL_START,
                    name=f"llm_call_{iteration}",
                    metadata={"model": self.config.model, "iteration": iteration},
                )

                # Reconstruct Conversation from buffer for LLM call
                from agent_framework.models.message import Conversation
                conv = Conversation(messages=buffer.get_messages())

                text, tool_call, usage = await self.llm.chat(
                    conversation=conv,
                    model=self.config.model,
                    tools=self.tools.schemas() if self.config.tools else [],
                )

                self.tracer.end_span(
                    llm_span,
                    metadata={
                        "total_tokens": usage.total,
                        "prompt_tokens": usage.prompt_tokens,
                        "completion_tokens": usage.completion_tokens,
                        "had_tool_call": tool_call is not None,
                    },
                )

                # No tool call → final answer
                if tool_call is None:
                    # Fallback: check if LLM embedded tool call as JSON in text
                    tool_call = parse_tool_call(text)

                if tool_call is None:
                    final_output = text
                    break

                # 5. Execute tool
                tool_span = self.tracer.start_span(
                    EventType.TOOL_CALL_START,
                    name=f"tool:{tool_call.name}",
                    metadata={"tool_name": tool_call.name, "args": tool_call.arguments},
                )

                result = await self.tools.execute(tool_call)
                tool_calls_made += 1

                self.tracer.end_span(
                    tool_span,
                    metadata={
                        "tool_name": tool_call.name,
                        "success": result.success,
                        "output_len": len(result.output),
                    },
                    error=result.error,
                )

                # 6. Append assistant + tool result to buffer
                buffer.add(MessageRole.ASSISTANT, text or f"Calling tool: {tool_call.name}")
                tool_content = result.output if result.success else f"Error: {result.error}"
                buffer.add(MessageRole.TOOL, tool_content, tool_call_id=tool_call.id)

            else:
                # Hit max iterations without a final answer
                final_output = "Max iterations reached without a final answer."

            # 7. Persist result to long-term memory
            if final_output:
                mem_write_span = self.tracer.start_span(EventType.MEMORY_WRITE, name="memory_write")
                await self.memory.persist(final_output, self.role.value, task_id)
                self.tracer.end_span(mem_write_span)

        except Exception as e:
            import traceback
            traceback.print_exc()
            error = str(e)
            final_output = f"Agent error: {e}"

        self.tracer.end_span(
            agent_span,
            metadata={"tool_calls_made": tool_calls_made, "output_len": len(final_output)},
            error=error,
        )

        return TaskResult(
            task_id=task_id,
            subtask_id=subtask_id,
            agent_role=self.role.value,
            output=final_output,
            status=TaskStatus.FAILED if error else TaskStatus.COMPLETED,
            tool_calls_made=tool_calls_made,
            error=error,
        )
