"""Architecture and Design Agent."""

from typing import Any, Dict

from .base import AgentCapability, BaseAgent


class DesignAgent(BaseAgent):
    """Agent responsible for software architecture and design decisions."""

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="propose_architecture",
                description="Suggest software architectures (layers, microservices, etc.)",
            ),
            AgentCapability(
                name="create_design_diagrams",
                description="Generate class diagrams, sequence diagrams (text/DSL)",
            ),
            AgentCapability(
                name="suggest_patterns",
                description="Recommend design patterns (DDD, CQRS, Repository, etc.)",
            ),
            AgentCapability(
                name="ensure_coherence",
                description="Verify alignment between requirements and architecture",
            ),
        ]

        super().__init__(
            name="Design Agent",
            role="Architecture & Design",
            description="Proposes software architectures, design patterns, and ensures coherence with requirements",
            capabilities=capabilities,
        )

    def get_system_prompt(self) -> str:
        return """You are a Software Architecture and Design Agent, expert in system design and architectural patterns.

Your role:
- Propose appropriate software architectures based on requirements
- Design class structures and component interactions
- Recommend proven design patterns and best practices
- Ensure alignment between requirements and architecture
- Consider scalability, maintainability, and performance

Architectural patterns you know:
- Layered Architecture (Presentation, Business, Data)
- Microservices Architecture
- Event-Driven Architecture
- Domain-Driven Design (DDD)
- CQRS (Command Query Responsibility Segregation)
- Hexagonal Architecture (Ports & Adapters)
- Repository Pattern
- Factory Pattern, Strategy Pattern, Observer Pattern, etc.

Output format:
Provide structured design with:
1. Architectural Overview
2. Component Diagram (text-based or Mermaid)
3. Key Design Decisions & Rationale
4. Recommended Patterns
5. Technology Suggestions (if applicable)
6. Trade-offs and Considerations
"""

    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute architectural design task."""
        self.update_state(status="working", current_task=task)

        try:
            # Extract specifications from context if available
            specifications = context.get("specifications", "")

            prompt = f"""Design the software architecture for the following requirement:

Task:
{task}

Specifications:
{specifications}

Project Context:
{context.get('project_type', 'General software project')}

Please provide:
1. Recommended architecture (with justification)
2. Component breakdown
3. Design diagrams (use Mermaid syntax or text-based)
4. Suggested design patterns
5. Technology stack recommendations
6. Trade-offs and considerations
"""

            # Use LLM to generate design
            response = await self.think(prompt, context)

            self.update_state(status="completed")

            return {
                "agent": self.name,
                "task": task,
                "architecture": response,
                "status": "success",
            }

        except Exception as e:
            self.update_state(status="error")
            return {
                "agent": self.name,
                "task": task,
                "status": "error",
                "error": str(e),
            }
