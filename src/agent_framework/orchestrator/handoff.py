from agent_framework.models.agent import HandoffRequest
from agent_framework.models.task import TaskResult


class HandoffManager:
    """
    Packages completed TaskResults as structured context for the next agent.
    """

    @staticmethod
    def build_context(results: list[TaskResult]) -> str:
        """
        Format prior task results as a structured context block
        to inject into the next agent's prompt.
        """
        if not results:
            return ""

        blocks = []
        for r in results:
            header = f"[{r.agent_role.upper()} RESULT]"
            blocks.append(f"{header}\n{r.output}")

        return "\n\n".join(blocks)

    @staticmethod
    def merge_results(results: list[TaskResult]) -> str:
        """Combine all results into a single string for the final summarizer."""
        return HandoffManager.build_context(results)
