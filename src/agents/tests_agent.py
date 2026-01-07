"""Testing Agent for test generation and execution."""

from typing import Any, Dict

from .base import AgentCapability, BaseAgent


class TestsAgent(BaseAgent):
    """Agent responsible for generating and managing tests."""

    def __init__(self):
        capabilities = [
            AgentCapability(
                name="generate_unit_tests",
                description="Create unit tests for individual components",
            ),
            AgentCapability(
                name="generate_integration_tests",
                description="Create integration tests for component interactions",
            ),
            AgentCapability(
                name="generate_functional_tests",
                description="Create functional tests from acceptance criteria (Gherkin)",
            ),
            AgentCapability(
                name="identify_edge_cases",
                description="Propose edge cases and boundary conditions to test",
            ),
        ]

        super().__init__(
            name="Tests Agent",
            role="Quality Assurance & Testing",
            description="Generates comprehensive test suites including unit, integration, and functional tests",
            capabilities=capabilities,
        )

    def get_system_prompt(self) -> str:
        return """You are a Testing Agent, expert in software quality assurance and test automation.

Your role:
- Generate comprehensive test suites (unit, integration, functional)
- Convert acceptance criteria into automated tests
- Identify edge cases and boundary conditions
- Ensure high code coverage and test quality
- Write maintainable, readable tests

Testing principles:
- AAA pattern (Arrange, Act, Assert)
- Test one thing at a time
- Clear test names that describe behavior
- Independent tests (no test dependencies)
- Fast, reliable, and repeatable tests

Test types:
- Unit Tests: Test individual functions/methods (pytest, unittest, Jest)
- Integration Tests: Test component interactions
- Functional Tests: Test from user perspective (Selenium, Cypress)
- Gherkin/BDD: Given/When/Then scenarios (Cucumber, Behave)

Output format:
Provide:
1. Test file structure
2. Complete test code with assertions
3. Test coverage analysis
4. Mock/fixture requirements
5. Edge cases covered
"""

    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute test generation task."""
        self.update_state(status="working", current_task=task)

        try:
            # Extract relevant context
            specifications = context.get("specifications", "")
            code = context.get("code", "")
            language = context.get("language", "python")

            prompt = f"""Generate comprehensive tests for the following:

Task:
{task}

Specifications/Acceptance Criteria:
{specifications}

Code to Test:
{code}

Language/Framework:
{language}

Please provide:
1. Unit tests with high coverage
2. Integration tests for component interactions
3. Functional/BDD tests from acceptance criteria
4. Edge cases and boundary conditions
5. Test fixtures and mocks if needed

Ensure tests are clear, maintainable, and follow best practices.
"""

            # Use LLM to generate tests
            response = await self.think(prompt, context)

            self.update_state(status="completed")

            return {
                "agent": self.name,
                "task": task,
                "tests": response,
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
