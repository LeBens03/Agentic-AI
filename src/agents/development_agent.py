"""Development and Code Generation Agent."""

from typing import Any, Dict, List

from ..tools import ReadFileTool, WriteFileTool
from .base import AgentCapability, BaseAgent


class DevelopmentAgent(BaseAgent):
    """Agent responsible for code generation and modification."""

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="generate_code",
                description="Generate new code from specifications and architecture",
                required_tools=["write_file", "read_file"],
            ),
            AgentCapability(
                name="modify_code",
                description="Refactor or modify existing code",
                required_tools=["read_file", "write_file"],
            ),
            AgentCapability(
                name="apply_patterns",
                description="Implement design patterns in code",
            ),
            AgentCapability(
                name="ensure_quality",
                description="Follow coding standards and best practices",
            ),
        ]

        super().__init__(
            name="Development Agent",
            role="Code Development",
            description="Generates and modifies code based on specifications and architecture",
            capabilities=capabilities,
        )

        # Initialize tools
        self.read_file_tool = ReadFileTool()
        self.write_file_tool = WriteFileTool()

    def get_system_prompt(self) -> str:
        return """You are a Software Development Agent, expert in writing clean, maintainable code.

Your role:
- Generate high-quality code from specifications and architecture
- Implement features following design patterns and best practices
- Refactor existing code for better quality
- Ensure code is readable, maintainable, and efficient

Coding principles:
- SOLID principles
- DRY (Don't Repeat Yourself)
- KISS (Keep It Simple, Stupid)
- Clean Code practices
- Proper error handling
- Clear naming conventions
- Appropriate comments for complex logic

Languages and frameworks:
- Python (FastAPI, Flask, Django)
- JavaScript/TypeScript (Node.js, React, Express)
- Java (Spring Boot)
- And others as needed

Output format:
When generating code:
1. File path and purpose
2. Complete, working code
3. Brief explanation of key decisions
4. Dependencies or requirements
"""

    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute code development task."""
        self.update_state(status="working", current_task=task)

        try:
            # Extract relevant context
            specifications = context.get("specifications", "")
            architecture = context.get("architecture", "")
            existing_code = context.get("existing_code", "")

            prompt = f"""Implement the following feature:

Task:
{task}

Specifications:
{specifications}

Architecture:
{architecture}

Existing Code Context:
{existing_code if existing_code else "New implementation"}

Please provide:
1. Complete, production-ready code
2. File structure and organization
3. Implementation notes
4. Required dependencies

Focus on clean, maintainable code following best practices.
"""

            # Use LLM to generate code
            response = await self.think(prompt, context)

            self.update_state(status="completed")

            return {
                "agent": self.name,
                "task": task,
                "code": response,
                "status": "success",
                "files_modified": context.get("target_files", []),
            }

        except Exception as e:
            self.update_state(status="error")
            return {
                "agent": self.name,
                "task": task,
                "status": "error",
                "error": str(e),
            }

    async def write_code_to_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """Helper method to write generated code to a file."""
        result = await self.write_file_tool.execute(file_path=file_path, content=content)
        return {
            "success": result.success,
            "file_path": file_path,
            "error": result.error,
        }

    async def read_existing_code(self, file_path: str) -> str:
        """Helper method to read existing code."""
        result = await self.read_file_tool.execute(file_path=file_path)
        if result.success:
            return result.output
        return ""
