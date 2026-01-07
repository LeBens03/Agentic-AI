"""Main CLI entry point for the Agentic AI system."""

import asyncio
import sys

from orchestrator import Orchestrator


async def interactive_mode():
    """Run in interactive mode where user can input objectives."""
    print("\n" + "="*70)
    print("AGENTIC AI - Multi-Agent Software Development System")
    print("="*70 + "\n")
    print("This system uses AI agents to automate software development tasks.")
    print("Agents: Requirements, Design, Development, Tests, Quality\n")
    print("Type 'quit' or 'exit' to stop\n")

    orchestrator = Orchestrator()

    while True:
        print("-" * 70)
        objective = input("\nEnter your objective: ").strip()

        if objective.lower() in ["quit", "exit", "q"]:
            print("\nGoodbye!\n")
            break

        if not objective:
            continue

        try:
            result = await orchestrator.execute(objective)

            print("\n" + "="*70)
            print("SUMMARY")
            print("="*70)
            print(orchestrator.get_workflow_summary(result))

        except KeyboardInterrupt:
            print("\n\nWorkflow interrupted by user.\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


async def run_objective(objective: str):
    """Run a single objective and exit."""
    orchestrator = Orchestrator()
    result = await orchestrator.execute(objective)
    print("\n" + orchestrator.get_workflow_summary(result))


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        # Run with command-line argument
        objective = " ".join(sys.argv[1:])
        asyncio.run(run_objective(objective))
    else:
        # Interactive mode
        asyncio.run(interactive_mode())


if __name__ == "__main__":
    main()
