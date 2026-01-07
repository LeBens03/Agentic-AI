"""Tests for tool implementations."""

import pytest
from pathlib import Path

from src.tools import ReadFileTool, WriteFileTool, ListDirectoryTool


@pytest.fixture
def temp_dir(tmp_path):
    """Create a temporary directory for tests."""
    return tmp_path


@pytest.mark.asyncio
async def test_write_file_tool(temp_dir):
    """Test WriteFileTool can create files."""
    tool = WriteFileTool()
    file_path = str(temp_dir / "test.txt")
    content = "Hello, World!"

    result = await tool.execute(file_path=file_path, content=content)

    assert result.success is True
    assert Path(file_path).exists()
    assert Path(file_path).read_text() == content


@pytest.mark.asyncio
async def test_read_file_tool(temp_dir):
    """Test ReadFileTool can read files."""
    # Create a test file
    test_file = temp_dir / "test.txt"
    test_content = "Test content"
    test_file.write_text(test_content)

    tool = ReadFileTool()
    result = await tool.execute(file_path=str(test_file))

    assert result.success is True
    assert result.output == test_content


@pytest.mark.asyncio
async def test_read_file_tool_not_found():
    """Test ReadFileTool handles missing files."""
    tool = ReadFileTool()
    result = await tool.execute(file_path="/nonexistent/file.txt")

    assert result.success is False
    assert "not found" in result.error.lower()


@pytest.mark.asyncio
async def test_list_directory_tool(temp_dir):
    """Test ListDirectoryTool can list directory contents."""
    # Create some test files
    (temp_dir / "file1.txt").write_text("test")
    (temp_dir / "file2.txt").write_text("test")
    (temp_dir / "file3.py").write_text("test")

    tool = ListDirectoryTool()
    result = await tool.execute(dir_path=str(temp_dir))

    assert result.success is True
    assert "file1.txt" in result.output
    assert "file2.txt" in result.output
    assert "file3.py" in result.output


def test_tool_schema():
    """Test tool schema generation."""
    tool = ReadFileTool()
    schema = tool.get_schema()

    assert "name" in schema
    assert schema["name"] == "read_file"
    assert "description" in schema
    assert "parameters" in schema
