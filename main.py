"""
Entry point — run the API server or execute a task from CLI.

Usage:
    # Start API server
    python main.py serve

    # Run a single task from CLI
    python main.py run "Research the latest advances in quantum computing"
"""

import asyncio
import sys

import uvicorn


def serve():
    from agent_framework.api.app import create_app
    from agent_framework.config import settings

    app = create_app()
    uvicorn.run(app, host=settings.api_host, port=settings.api_port, reload=False)


async def run_task(task_input: str):
    from agent_framework.config import settings
    from agent_framework.observability.renderer import RichRenderer
    from agent_framework.orchestrator.orchestrator import Orchestrator

    renderer = RichRenderer()
    orchestrator = Orchestrator(settings)
    orchestrator.tracer.add_listener(renderer.on_span)

    await orchestrator.init()

    result = await orchestrator.run(task_input)

    renderer.print_result(result.output)
    renderer.print_summary(orchestrator.tracer.summary(orchestrator.tracer.current_trace_id() or ""))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "serve":
        serve()
    elif command == "run":
        if len(sys.argv) < 3:
            print("Usage: python main.py run \"<task>\"")
            sys.exit(1)
        task_input = " ".join(sys.argv[2:])
        asyncio.run(run_task(task_input))
    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)
