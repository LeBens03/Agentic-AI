"""Base agent class for all specialized agents."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from ..config import settings


class AgentCapability(BaseModel):
    """Describes what an agent can do."""

    name: str
    description: str
    required_tools: List[str] = Field(default_factory=list)


class AgentState(BaseModel):
    """Current state of an agent."""

    agent_name: str
    current_task: Optional[str] = None
    status: str = "idle"  # idle, thinking, working, completed, error
    iterations: int = 0
    context: Dict[str, Any] = Field(default_factory=dict)


class BaseAgent(ABC):
    """Base class for all specialized agents in the system."""

    def __init__(
        self,
        name: str,
        role: str,
        description: str,
        capabilities: List[AgentCapability],
    ):
        self.name = name
        self.role = role
        self.description = description
        self.capabilities = capabilities
        self.state = AgentState(agent_name=name)

        # Initialize LLM
        self.llm = ChatAnthropic(
            model=settings.anthropic_model,
            anthropic_api_key=settings.anthropic_api_key,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
        )

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent.

        This defines the agent's personality, expertise, and behavior.
        """
        pass

    @abstractmethod
    async def execute(self, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task assigned to this agent.

        Args:
            task: Description of the task to perform
            context: Additional context from other agents or orchestrator

        Returns:
            Dict containing the result and any metadata
        """
        pass

    async def think(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Use the LLM to reason about a problem.

        Args:
            prompt: The question or task to think about
            context: Optional context to include

        Returns:
            The LLM's response
        """
        messages: List[BaseMessage] = [
            SystemMessage(content=self.get_system_prompt()),
        ]

        if context:
            context_str = "\n".join(
                f"{k}: {v}" for k, v in context.items() if v is not None
            )
            messages.append(
                SystemMessage(content=f"Additional context:\n{context_str}")
            )

        messages.append(HumanMessage(content=prompt))

        response = await self.llm.ainvoke(messages)
        return response.content

    def update_state(
        self,
        status: Optional[str] = None,
        current_task: Optional[str] = None,
        **context_updates,
    ):
        """Update the agent's state."""
        if status:
            self.state.status = status
        if current_task:
            self.state.current_task = current_task
        if context_updates:
            self.state.context.update(context_updates)

    def get_capabilities_description(self) -> str:
        """Get a human-readable description of agent capabilities."""
        caps = "\n".join(
            f"- {cap.name}: {cap.description}" for cap in self.capabilities
        )
        return f"{self.name} ({self.role})\n{self.description}\n\nCapabilities:\n{caps}"

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', status='{self.state.status}')>"
