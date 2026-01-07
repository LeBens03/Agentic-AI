"""Simple workflow example - demonstrate the Agentic AI system."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.orchestrator import Orchestrator


async def main():
    """Run a simple workflow example."""

    # Initialize orchestrator
    print("Initializing Agentic AI Orchestrator...")
    orchestrator = Orchestrator()

    # Define a simple objective
    objective = """
    Create a simple REST API endpoint for user registration with the following requirements:
    - Accept user email and password
    - Validate email format
    - Hash the password
    - Return success/error response
    - Include basic error handling
    """

    # Execute the workflow
    print(f"\n{'='*70}")
    print("Starting Agentic AI Workflow")
    print(f"{'='*70}\n")

    result = await orchestrator.execute(objective)

    # Print summary
    print("\n" + "="*70)
    print("WORKFLOW SUMMARY")
    print("="*70)
    print(orchestrator.get_workflow_summary(result))

    # Save detailed results
    output_dir = Path("./output")
    output_dir.mkdir(exist_ok=True)

    # Save each agent's output
    context = result.get("context", {})

    if "specifications" in context:
        (output_dir / "specifications.md").write_text(context["specifications"])
        print("\n✓ Specifications saved to output/specifications.md")

    if "architecture" in context:
        (output_dir / "architecture.md").write_text(context["architecture"])
        print("✓ Architecture saved to output/architecture.md")

    if "code" in context:
        (output_dir / "implementation.md").write_text(context["code"])
        print("✓ Implementation saved to output/implementation.md")

    if "tests" in context:
        (output_dir / "tests.md").write_text(context["tests"])
        print("✓ Tests saved to output/tests.md")

    if "review" in context:
        (output_dir / "code_review.md").write_text(context["review"])
        print("✓ Code review saved to output/code_review.md")

    print(f"\n{'='*70}")
    print(f"Workflow Status: {result['status'].upper()}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    asyncio.run(main())
