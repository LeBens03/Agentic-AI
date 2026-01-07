"""Orchestrator Agent - coordinates all specialized agents."""

import asyncio
from typing import Any, Dict, List

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from .agents import (
    DesignAgent,
    DevelopmentAgent,
    QualityAgent,
    RequirementsAgent,
    TestsAgent,
)
from .config import settings


class WorkflowState:
    """Tracks the state of the overall workflow."""

    def __init__(self, objective: str):
        self.objective = objective
        self.current_step = 0
        self.completed_steps: List[str] = []
        self.context: Dict[str, Any] = {}
        self.status = "initialized"  # initialized, planning, executing, completed, failed


class Orchestrator:
    """Orchestrates the multi-agent workflow for software development."""

    def __init__(self):
        # Initialize all specialized agents
        self.requirements_agent = RequirementsAgent()
        self.design_agent = DesignAgent()
        self.development_agent = DevelopmentAgent()
        self.tests_agent = TestsAgent()
        self.quality_agent = QualityAgent()

        # Map agent names to instances
        self.agents = {
            "requirements": self.requirements_agent,
            "design": self.design_agent,
            "development": self.development_agent,
            "tests": self.tests_agent,
            "quality": self.quality_agent,
        }

        # Initialize orchestrator's own LLM for planning
        self.llm = ChatAnthropic(
            model=settings.anthropic_model,
            anthropic_api_key=settings.anthropic_api_key,
            temperature=0.3,  # Lower temperature for more focused planning
        )

    def get_agent_capabilities(self) -> str:
        """Get a description of all available agents and their capabilities."""
        capabilities = []
        for agent in self.agents.values():
            capabilities.append(agent.get_capabilities_description())
        return "\n\n".join(capabilities)

    async def plan_workflow(self, objective: str) -> List[Dict[str, Any]]:
        """Plan the workflow by deciding which agents to use and in what order.

        Args:
            objective: The high-level goal to achieve

        Returns:
            List of steps, each with agent and task information
        """
        system_prompt = f"""You are a Workflow Orchestrator for an Agentic AI development team.

Your role is to break down software development objectives into a sequence of tasks,
and assign each task to the most appropriate specialized agent.

Available Agents:
{self.get_agent_capabilities()}

For each objective, create a logical workflow that:
1. Starts with requirements analysis (if needed)
2. Proceeds through design, development, testing, and quality review
3. Ensures each step has the context it needs from previous steps
4. Considers dependencies between tasks

Output format - return a JSON array of steps:
[
  {{
    "step": 1,
    "agent": "requirements",
    "task": "Analyze and structure the requirements",
    "depends_on": []
  }},
  {{
    "step": 2,
    "agent": "design",
    "task": "Design the architecture",
    "depends_on": [1]
  }},
  ...
]
"""

        user_prompt = f"""Create a workflow plan for the following objective:

Objective: {objective}

Return ONLY a valid JSON array of steps, no additional text.
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        response = await self.llm.ainvoke(messages)

        # Parse the response (in a real system, use structured output)
        # For now, we'll create a default workflow
        return self._create_default_workflow(objective)

    def _create_default_workflow(self, objective: str) -> List[Dict[str, Any]]:
        """Create a default workflow for a software development task."""
        return [
            {
                "step": 1,
                "agent": "requirements",
                "task": f"Analyze and structure requirements for: {objective}",
                "depends_on": [],
            },
            {
                "step": 2,
                "agent": "design",
                "task": "Design the software architecture based on requirements",
                "depends_on": [1],
            },
            {
                "step": 3,
                "agent": "development",
                "task": "Implement the code according to design and requirements",
                "depends_on": [1, 2],
            },
            {
                "step": 4,
                "agent": "tests",
                "task": "Generate comprehensive test suite for the implementation",
                "depends_on": [1, 3],
            },
            {
                "step": 5,
                "agent": "quality",
                "task": "Review code quality and suggest improvements",
                "depends_on": [3, 4],
            },
        ]

    async def execute_step(
        self, step: Dict[str, Any], workflow_state: WorkflowState
    ) -> Dict[str, Any]:
        """Execute a single workflow step.

        Args:
            step: Step configuration with agent and task
            workflow_state: Current workflow state

        Returns:
            Result from the agent execution
        """
        agent_name = step["agent"]
        task = step["task"]

        print(f"\n{'='*60}")
        print(f"Step {step['step']}: {agent_name.upper()}")
        print(f"Task: {task}")
        print(f"{'='*60}\n")

        # Get the appropriate agent
        agent = self.agents.get(agent_name)
        if not agent:
            return {"status": "error", "error": f"Unknown agent: {agent_name}"}

        # Execute the task
        result = await agent.execute(task, workflow_state.context)

        # Update workflow context with results
        workflow_state.context[f"{agent_name}_result"] = result

        # Store specific outputs for next agents
        if agent_name == "requirements":
            workflow_state.context["specifications"] = result.get("specifications", "")
        elif agent_name == "design":
            workflow_state.context["architecture"] = result.get("architecture", "")
        elif agent_name == "development":
            workflow_state.context["code"] = result.get("code", "")
        elif agent_name == "tests":
            workflow_state.context["tests"] = result.get("tests", "")
        elif agent_name == "quality":
            workflow_state.context["review"] = result.get("review", "")

        return result

    async def execute(self, objective: str) -> Dict[str, Any]:
        """Execute the complete workflow for a given objective.

        Args:
            objective: High-level goal to achieve

        Returns:
            Complete workflow results
        """
        print(f"\n{'*'*60}")
        print(f"ORCHESTRATOR: Starting workflow")
        print(f"Objective: {objective}")
        print(f"{'*'*60}\n")

        # Initialize workflow state
        workflow_state = WorkflowState(objective)
        workflow_state.status = "planning"

        # Plan the workflow
        print("Planning workflow...")
        workflow = await self.plan_workflow(objective)
        print(f"Planned {len(workflow)} steps\n")

        # Execute workflow steps
        workflow_state.status = "executing"
        results = []

        for step in workflow:
            try:
                result = await self.execute_step(step, workflow_state)
                results.append(result)
                workflow_state.completed_steps.append(step["agent"])

                if result.get("status") == "error":
                    print(f"\n❌ Error in step {step['step']}: {result.get('error')}")
                    workflow_state.status = "failed"
                    break
                else:
                    print(f"\n✓ Step {step['step']} completed successfully")

            except Exception as e:
                print(f"\n❌ Exception in step {step['step']}: {str(e)}")
                workflow_state.status = "failed"
                break

        # Finalize
        if workflow_state.status != "failed":
            workflow_state.status = "completed"

        print(f"\n{'*'*60}")
        print(f"WORKFLOW {workflow_state.status.upper()}")
        print(f"Completed steps: {', '.join(workflow_state.completed_steps)}")
        print(f"{'*'*60}\n")

        return {
            "objective": objective,
            "status": workflow_state.status,
            "steps_completed": workflow_state.completed_steps,
            "results": results,
            "context": workflow_state.context,
        }

    def get_workflow_summary(self, workflow_result: Dict[str, Any]) -> str:
        """Generate a human-readable summary of workflow results."""
        summary = []
        summary.append(f"Objective: {workflow_result['objective']}")
        summary.append(f"Status: {workflow_result['status']}")
        summary.append(f"\nCompleted Steps: {', '.join(workflow_result['steps_completed'])}")

        context = workflow_result.get('context', {})

        if 'specifications' in context:
            summary.append("\n--- SPECIFICATIONS ---")
            summary.append(context['specifications'][:500] + "...")

        if 'architecture' in context:
            summary.append("\n--- ARCHITECTURE ---")
            summary.append(context['architecture'][:500] + "...")

        if 'code' in context:
            summary.append("\n--- CODE ---")
            summary.append(context['code'][:500] + "...")

        if 'review' in context:
            summary.append("\n--- QUALITY REVIEW ---")
            summary.append(context['review'][:500] + "...")

        return "\n".join(summary)
