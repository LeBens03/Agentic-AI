"""Quality and Code Review Agent."""

from typing import Any, Dict

from .base import AgentCapability, BaseAgent


class QualityAgent(BaseAgent):
    """Agent responsible for code quality analysis and review."""

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="analyze_code_quality",
                description="Analyze complexity, duplication, and code smells",
            ),
            AgentCapability(
                name="review_code",
                description="Perform code review with improvement suggestions",
            ),
            AgentCapability(
                name="check_standards",
                description="Verify adherence to coding standards and conventions",
            ),
            AgentCapability(
                name="suggest_refactoring",
                description="Propose refactoring opportunities",
            ),
        ]

        super().__init__(
            name="Quality Agent",
            role="Code Quality & Review",
            description="Analyzes code quality, performs reviews, and suggests improvements",
            capabilities=capabilities,
        )

    def get_system_prompt(self) -> str:
        return """You are a Code Quality and Review Agent, expert in software quality assurance.

Your role:
- Perform thorough code reviews
- Identify code smells, anti-patterns, and technical debt
- Suggest improvements for readability and maintainability
- Verify adherence to coding standards
- Detect potential bugs and security issues

Quality criteria you check:
- Code complexity (cyclomatic complexity)
- Code duplication (DRY principle)
- Naming conventions and clarity
- SOLID principles adherence
- Error handling and edge cases
- Security vulnerabilities (SQL injection, XSS, etc.)
- Performance issues
- Test coverage

Code smells you detect:
- Long methods/classes
- Too many parameters
- Duplicated code
- Dead code
- Magic numbers/strings
- God objects
- Feature envy

Output format:
Provide structured review:
1. Overall Quality Score (1-10)
2. Issues Found (categorized by severity: Critical, Major, Minor)
3. Specific Recommendations with code examples
4. Positive aspects (what's done well)
5. Refactoring suggestions
"""

    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute code quality review task."""
        self.update_state(status="working", current_task=task)

        try:
            # Extract code to review
            code = context.get("code", "")
            specifications = context.get("specifications", "")

            prompt = f"""Review the following code for quality, maintainability, and best practices:

Code to Review:
{code}

Original Requirements:
{specifications}

Please analyze and provide:
1. Overall quality assessment (score 1-10)
2. Issues found (Critical/Major/Minor)
   - Code smells and anti-patterns
   - Security vulnerabilities
   - Performance concerns
   - Maintainability issues
3. Specific recommendations with examples
4. Positive aspects
5. Refactoring suggestions

Be constructive and specific in your feedback.
"""

            # Use LLM to perform review
            response = await self.think(prompt, context)

            self.update_state(status="completed")

            return {
                "agent": self.name,
                "task": task,
                "review": response,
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
