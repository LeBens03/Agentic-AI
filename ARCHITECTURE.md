# Architecture Documentation

## System Overview

This Agentic AI system implements a multi-agent architecture for automated software development. Unlike traditional LLM assistants, this system features autonomous agents that can:

- Decompose complex objectives into sub-tasks
- Plan and execute actions independently
- Call external tools (Git, file system, tests)
- Coordinate through an orchestrator
- Learn from execution history via memory

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    USER OBJECTIVE                        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              ORCHESTRATOR AGENT                          │
│  • Plans workflow                                        │
│  • Coordinates agent execution                           │
│  • Manages shared context                                │
└──┬────┬────┬────┬────┬────────────────────────────────┬─┘
   │    │    │    │    │                                 │
   ▼    ▼    ▼    ▼    ▼                                 ▼
┌────┐┌────┐┌────┐┌────┐┌────┐                    ┌──────────┐
│Req ││Des ││Dev ││Test││Qual│                    │  Memory  │
│Agt ││Agt ││Agt ││Agt ││Agt │◄──────────────────►│  Layer   │
└─┬──┘└─┬──┘└─┬──┘└─┬──┘└─┬──┘                    └──────────┘
  │     │     │     │     │
  │     │     │     │     │
  ▼     ▼     ▼     ▼     ▼
┌─────────────────────────────────────┐
│          TOOLS LAYER                 │
│  • File Operations (Read/Write)      │
│  • Git Operations (Status/Commit)    │
│  • Build Tools (pytest, npm, etc.)   │
│  • Quality Tools (linters, etc.)     │
└─────────────────────────────────────┘
```

## Core Components

### 1. Orchestrator (`src/orchestrator.py`)

**Responsibilities:**
- Receives high-level objectives from users
- Plans multi-step workflows
- Decides which agents to invoke and in what order
- Manages workflow state and context passing
- Handles error recovery and retries

**Workflow Planning:**
```python
Objective → Plan Workflow → Execute Steps → Aggregate Results
```

**Default Workflow Sequence:**
1. Requirements Agent: Analyze requirements
2. Design Agent: Create architecture
3. Development Agent: Implement code
4. Tests Agent: Generate tests
5. Quality Agent: Review code

### 2. Specialized Agents (`src/agents/`)

Each agent inherits from `BaseAgent` and implements:
- `get_system_prompt()`: Defines agent expertise and behavior
- `execute(task, context)`: Performs the agent's specialized work

#### Requirements Agent
- Transforms user stories into structured specifications
- Generates acceptance criteria (Given/When/Then)
- Identifies ambiguities and missing information
- Proposes clarifying questions

**Example Output:**
```markdown
## Feature Summary
User authentication with email and password

## User Stories
As a user, I want to register with email/password

## Acceptance Criteria
Given a valid email and strong password
When I submit the registration form
Then my account is created and I receive confirmation
```

#### Design Agent
- Proposes software architectures
- Creates component diagrams (Mermaid/text)
- Suggests design patterns (DDD, CQRS, etc.)
- Ensures alignment with requirements

**Example Output:**
```markdown
## Architecture: Layered Architecture

1. Presentation Layer (API endpoints)
2. Business Logic Layer (validation, hashing)
3. Data Access Layer (user repository)

## Patterns:
- Repository Pattern for data access
- Strategy Pattern for password hashing
```

#### Development Agent
- Generates production-ready code
- Follows SOLID principles and best practices
- Implements design patterns
- Handles error cases

**Tools Available:**
- `ReadFileTool`: Read existing code
- `WriteFileTool`: Create/update files
- `ListDirectoryTool`: Explore project structure

#### Tests Agent
- Generates unit tests (pytest, Jest, JUnit)
- Creates integration tests
- Writes functional/BDD tests (Gherkin)
- Identifies edge cases

**Example Output:**
```python
def test_user_registration_success():
    """Test successful user registration."""
    # Arrange
    email = "test@example.com"
    password = "SecurePass123!"

    # Act
    result = register_user(email, password)

    # Assert
    assert result.success is True
    assert result.user_id is not None
```

#### Quality Agent
- Performs code review
- Detects code smells and anti-patterns
- Checks SOLID principles adherence
- Suggests refactoring opportunities
- Identifies security vulnerabilities

**Review Criteria:**
- Code complexity
- Duplication (DRY)
- Naming conventions
- Error handling
- Security issues
- Performance concerns

### 3. Tools Layer (`src/tools/`)

All tools inherit from `BaseTool` and implement:
- `execute(**kwargs)`: Perform the tool's action
- `_get_parameters_schema()`: Define tool parameters
- `get_schema()`: Provide schema for LLM function calling

**Available Tools:**

**File Tools:**
- `ReadFileTool`: Read file contents
- `WriteFileTool`: Create/update files
- `ListDirectoryTool`: List directory contents

**Git Tools:**
- `GitStatusTool`: Check repository status
- `GitCommitTool`: Create commits
- `GitDiffTool`: Show changes

**Extensibility:**
Easy to add new tools by inheriting from `BaseTool`:
```python
class CustomTool(BaseTool):
    def __init__(self):
        super().__init__(name="my_tool", description="...")

    async def execute(self, **kwargs) -> ToolResult:
        # Implementation
        pass
```

### 4. Memory Layer (`src/memory/`)

**Purpose:**
- Store execution history
- Track architectural decisions
- Maintain conversation context
- Enable agents to learn from past executions

**Implementation:**
- `LocalFileMemory`: JSON-based storage (default)
- Extensible to Redis, ChromaDB for production

**Memory Entry Structure:**
```python
{
    "id": "unique-id",
    "timestamp": "2025-01-07T...",
    "agent": "Development Agent",
    "type": "decision",
    "content": {
        "decision": "Use Repository Pattern",
        "rationale": "..."
    },
    "tags": ["architecture", "pattern"]
}
```

### 5. Configuration (`src/config/`)

**Settings Management:**
- Environment variable based (`.env`)
- Pydantic validation
- Type-safe configuration

**Key Settings:**
```python
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-5-20250929
MEMORY_TYPE=local
LOG_LEVEL=INFO
```

## Data Flow

### Typical Workflow Execution

```
1. User provides objective
   ↓
2. Orchestrator plans workflow
   ↓
3. Requirements Agent analyzes objective
   → Outputs: specifications
   ↓
4. Design Agent receives specifications
   → Outputs: architecture
   ↓
5. Development Agent receives specifications + architecture
   → Outputs: code
   ↓
6. Tests Agent receives specifications + code
   → Outputs: test suite
   ↓
7. Quality Agent receives code + tests
   → Outputs: review and recommendations
   ↓
8. Orchestrator aggregates all results
   → Returns to user
```

### Context Passing

Each agent receives context from previous agents:

```python
context = {
    "specifications": "...",     # From Requirements Agent
    "architecture": "...",        # From Design Agent
    "code": "...",               # From Development Agent
    "tests": "...",              # From Tests Agent
    "review": "..."              # From Quality Agent
}
```

## Design Patterns Used

### 1. Strategy Pattern
Agents are interchangeable strategies for different development tasks.

### 2. Template Method Pattern
`BaseAgent` defines the execution template, specialized agents implement specific behavior.

### 3. Factory Pattern
Orchestrator creates and manages agent instances.

### 4. Observer Pattern
Agents update workflow state as they execute.

### 5. Command Pattern
Tools encapsulate operations as executable commands.

## Technology Stack

**Core Framework:**
- LangChain: Agent framework and LLM integration
- LangGraph: Multi-agent orchestration (optional)
- Anthropic Claude: LLM for agent reasoning

**Language & Runtime:**
- Python 3.9+
- asyncio for concurrent execution

**Storage:**
- Local JSON files (memory)
- Extensible to Redis/ChromaDB

**Testing:**
- pytest for unit/integration tests
- pytest-asyncio for async tests

## Scalability Considerations

### Current Implementation
- Single-process execution
- Sequential agent execution
- Local memory storage

### Production Enhancements

**1. Parallel Agent Execution:**
```python
# Execute independent agents in parallel
results = await asyncio.gather(
    design_agent.execute(task, context),
    tests_agent.execute(task, context)
)
```

**2. Distributed Architecture:**
- Convert agents to microservices
- Use message queue (Kafka, RabbitMQ)
- Deploy on Kubernetes

**3. Persistent Memory:**
- Redis for shared memory
- ChromaDB for vector search
- PostgreSQL for structured data

**4. Caching:**
- Cache LLM responses
- Store intermediate results
- Reduce API costs

## Security Considerations

**API Key Management:**
- Store in environment variables
- Never commit to version control
- Use secret management in production

**Code Generation:**
- Sanitize generated code
- Scan for vulnerabilities
- Review before execution

**Tool Access:**
- Limit file system access
- Sandbox execution environment
- Validate tool inputs

## Testing Strategy

**Unit Tests:**
- Test individual agents
- Test tools independently
- Mock LLM responses

**Integration Tests:**
- Test agent coordination
- Test full workflows
- Verify context passing

**End-to-End Tests:**
- Test complete objectives
- Validate outputs
- Check error handling

## Extension Points

### Adding New Agents

```python
from src.agents.base import BaseAgent, AgentCapability

class MyCustomAgent(BaseAgent):
    def __init__(self):
        capabilities = [
            AgentCapability(
                name="custom_capability",
                description="What this agent does"
            )
        ]
        super().__init__(
            name="Custom Agent",
            role="Custom Role",
            description="Agent description",
            capabilities=capabilities
        )

    def get_system_prompt(self) -> str:
        return "You are a custom agent..."

    async def execute(self, task, context):
        # Implementation
        pass
```

### Adding New Tools

```python
from src.tools.base import BaseTool, ToolResult

class MyCustomTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="my_tool",
            description="Tool description"
        )

    async def execute(self, **kwargs) -> ToolResult:
        # Implementation
        return ToolResult(success=True, output=result)
```

### Customizing Workflows

Edit `Orchestrator._create_default_workflow()` to change the agent sequence.

## Performance Metrics

**Tracked Metrics:**
- Workflow completion time
- Individual agent execution time
- LLM token usage
- Memory consumption
- Error rates

**Optimization Opportunities:**
- Parallel agent execution
- LLM response caching
- Prompt optimization
- Batch processing

## Future Enhancements

1. **CI/CD Agent**: Generate and manage deployment pipelines
2. **Ops/Observability Agent**: Monitor production systems
3. **Human-in-the-Loop**: Allow user intervention during workflow
4. **Learning**: Improve agents based on feedback
5. **Multi-Modal**: Support diagram generation, image analysis
6. **Code Execution**: Sandbox and run generated code
7. **Version Control**: Automatic Git operations
8. **Documentation**: Auto-generate project docs

## References

- LangChain Documentation: https://python.langchain.com/
- Anthropic Claude API: https://docs.anthropic.com/
- ReAct Pattern: https://arxiv.org/abs/2210.03629
- Agentic AI Patterns: Multi-agent coordination strategies
