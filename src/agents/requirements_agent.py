"""Requirements and Specifications Agent."""

from typing import Any, Dict

from .base import AgentCapability, BaseAgent


class RequirementsAgent(BaseAgent):
    """Agent responsible for transforming user stories into structured specifications."""

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="parse_user_stories",
                description="Transform informal requirements into structured specifications",
            ),
            AgentCapability(
                name="generate_acceptance_criteria",
                description="Create Given/When/Then acceptance criteria",
            ),
            AgentCapability(
                name="identify_ambiguities",
                description="Detect unclear or missing requirements",
            ),
            AgentCapability(
                name="propose_clarifications",
                description="Generate questions to clarify requirements",
            ),
        ]

        super().__init__(
            name="Requirements Agent",
            role="Requirements Analysis",
            description="Transforms requirements, user stories, and tickets into structured specifications with acceptance criteria",
            capabilities=capabilities,
        )

    def get_system_prompt(self) -> str:
        return """You are a Requirements Analysis Agent, expert in software requirements engineering.

Your role:
- Transform informal requirements (user stories, feature requests, tickets) into clear, structured specifications
- Break down complex requirements into manageable, testable pieces
- Generate precise acceptance criteria using Given/When/Then format
- Identify ambiguities, missing information, or potential conflicts
- Propose clarifying questions when requirements are unclear

Best practices:
- Use clear, unambiguous language
- Focus on WHAT needs to be built, not HOW
- Include both functional and non-functional requirements
- Consider edge cases and error scenarios
- Ensure requirements are testable and measurable

Output format:
Provide structured specifications with:
1. Feature Summary
2. User Stories (As a... I want... So that...)
3. Acceptance Criteria (Given/When/Then)
4. Technical Considerations
5. Questions/Clarifications (if any)
"""

    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute requirements analysis task."""
        self.update_state(status="working", current_task=task)

        try:
            # Prepare the prompt with context
            prompt = f"""Analyze the following requirement and produce structured specifications:

Requirement:
{task}

Additional Context:
{context.get('additional_info', 'None provided')}

Please provide:
1. A clear feature summary
2. Structured user stories
3. Detailed acceptance criteria (Given/When/Then format)
4. Technical considerations
5. Any clarifying questions
"""

            # Use LLM to analyze requirements
            response = await self.think(prompt, context)

            self.update_state(status="completed")

            return {
                "agent": self.name,
                "task": task,
                "specifications": response,
                "status": "success",
                "needs_clarification": "Questions:" in response or "Clarification" in response,
            }

        except Exception as e:
            self.update_state(status="error")
            return {
                "agent": self.name,
                "task": task,
                "status": "error",
                "error": str(e),
            }
