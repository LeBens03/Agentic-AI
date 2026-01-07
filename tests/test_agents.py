"""Tests for individual agents."""

import pytest

from src.agents import (
    DesignAgent,
    DevelopmentAgent,
    QualityAgent,
    RequirementsAgent,
    TestsAgent,
)


@pytest.fixture
def requirements_agent():
    """Create a RequirementsAgent instance."""
    return RequirementsAgent()


@pytest.fixture
def design_agent():
    """Create a DesignAgent instance."""
    return DesignAgent()


@pytest.fixture
def development_agent():
    """Create a DevelopmentAgent instance."""
    return DevelopmentAgent()


def test_requirements_agent_initialization(requirements_agent):
    """Test that RequirementsAgent initializes correctly."""
    assert requirements_agent.name == "Requirements Agent"
    assert requirements_agent.role == "Requirements Analysis"
    assert len(requirements_agent.capabilities) > 0


def test_design_agent_initialization(design_agent):
    """Test that DesignAgent initializes correctly."""
    assert design_agent.name == "Design Agent"
    assert design_agent.role == "Architecture & Design"
    assert len(design_agent.capabilities) > 0


def test_development_agent_initialization(development_agent):
    """Test that DevelopmentAgent initializes correctly."""
    assert development_agent.name == "Development Agent"
    assert development_agent.role == "Code Development"
    assert len(development_agent.capabilities) > 0


def test_agent_system_prompt(requirements_agent):
    """Test that agents have system prompts."""
    prompt = requirements_agent.get_system_prompt()
    assert isinstance(prompt, str)
    assert len(prompt) > 0
    assert "Requirements" in prompt


def test_agent_capabilities_description(requirements_agent):
    """Test agent capabilities description."""
    desc = requirements_agent.get_capabilities_description()
    assert isinstance(desc, str)
    assert requirements_agent.name in desc
    assert "Capabilities:" in desc


@pytest.mark.asyncio
async def test_requirements_agent_execution(requirements_agent):
    """Test RequirementsAgent can execute a task."""
    task = "Create a simple calculator"
    context = {"additional_info": "Support basic operations"}

    result = await requirements_agent.execute(task, context)

    assert result["agent"] == "Requirements Agent"
    assert result["task"] == task
    assert "specifications" in result
    assert result["status"] in ["success", "error"]


def test_agent_state_updates(requirements_agent):
    """Test agent state management."""
    requirements_agent.update_state(status="working", current_task="Test task")

    assert requirements_agent.state.status == "working"
    assert requirements_agent.state.current_task == "Test task"

    requirements_agent.update_state(status="completed", test_key="test_value")
    assert requirements_agent.state.status == "completed"
    assert requirements_agent.state.context["test_key"] == "test_value"
