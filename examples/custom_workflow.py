"""Custom workflow example - manually orchestrate specific agents."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents import DesignAgent, DevelopmentAgent, RequirementsAgent


async def main():
    """Run a custom workflow with specific agents."""

    print("\n" + "="*70)
    print("CUSTOM WORKFLOW: Manual Agent Orchestration")
    print("="*70 + "\n")

    # Step 1: Requirements Analysis
    print("Step 1: Requirements Analysis")
    print("-" * 70)

    req_agent = RequirementsAgent()

    objective = "Build a command-line todo list application"
    context = {
        "additional_info": "The app should support adding, listing, completing, and deleting tasks"
    }

    req_result = await req_agent.execute(objective, context)
    print("\n✓ Requirements analyzed\n")
    print(req_result["specifications"][:300] + "...\n")

    # Step 2: Architecture Design
    print("\nStep 2: Architecture & Design")
    print("-" * 70)

    design_agent = DesignAgent()

    design_context = {
        "specifications": req_result["specifications"],
        "project_type": "CLI application in Python"
    }

    design_result = await design_agent.execute(
        "Design the architecture for the todo CLI app",
        design_context
    )
    print("\n✓ Architecture designed\n")
    print(design_result["architecture"][:300] + "...\n")

    # Step 3: Implementation
    print("\nStep 3: Code Implementation")
    print("-" * 70)

    dev_agent = DevelopmentAgent()

    dev_context = {
        "specifications": req_result["specifications"],
        "architecture": design_result["architecture"],
    }

    dev_result = await dev_agent.execute(
        "Implement the todo CLI application",
        dev_context
    )
    print("\n✓ Code implemented\n")
    print(dev_result["code"][:300] + "...\n")

    # Save outputs
    print("\n" + "="*70)
    print("Saving outputs...")
    print("="*70 + "\n")

    output_dir = Path("./output/custom")
    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "requirements.md").write_text(req_result["specifications"])
    (output_dir / "architecture.md").write_text(design_result["architecture"])
    (output_dir / "code.md").write_text(dev_result["code"])

    print("✓ All outputs saved to output/custom/")
    print("\nCustom workflow completed successfully!\n")


if __name__ == "__main__":
    asyncio.run(main())
