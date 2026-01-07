"""File system tools for reading and writing code."""

from pathlib import Path
from typing import Any, Dict

from .base import BaseTool, ToolResult


class ReadFileTool(BaseTool):
    """Tool to read file contents."""

    def __init__(self):
        super().__init__(
            name="read_file",
            description="Read the contents of a file",
        )

    async def execute(self, file_path: str) -> ToolResult:
        """Read a file and return its contents."""
        try:
            path = Path(file_path)
            if not path.exists():
                return ToolResult(
                    success=False, output="", error=f"File not found: {file_path}"
                )

            content = path.read_text(encoding="utf-8")
            return ToolResult(
                success=True,
                output=content,
                metadata={"file_path": file_path, "size": len(content)},
            )

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))

    def _get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to read",
                }
            },
            "required": ["file_path"],
        }


class WriteFileTool(BaseTool):
    """Tool to write content to a file."""

    def __init__(self):
        super().__init__(
            name="write_file",
            description="Write content to a file (creates or overwrites)",
        )

    async def execute(self, file_path: str, content: str) -> ToolResult:
        """Write content to a file."""
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

            return ToolResult(
                success=True,
                output=f"Successfully wrote {len(content)} characters to {file_path}",
                metadata={"file_path": file_path, "size": len(content)},
            )

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))

    def _get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to write",
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to the file",
                },
            },
            "required": ["file_path", "content"],
        }


class ListDirectoryTool(BaseTool):
    """Tool to list directory contents."""

    def __init__(self):
        super().__init__(
            name="list_directory",
            description="List files and directories in a path",
        )

    async def execute(self, dir_path: str = ".", pattern: str = "*") -> ToolResult:
        """List directory contents."""
        try:
            path = Path(dir_path)
            if not path.exists():
                return ToolResult(
                    success=False, output="", error=f"Directory not found: {dir_path}"
                )

            if not path.is_dir():
                return ToolResult(
                    success=False, output="", error=f"Not a directory: {dir_path}"
                )

            items = list(path.glob(pattern))
            output = "\n".join(str(item.relative_to(path)) for item in sorted(items))

            return ToolResult(
                success=True,
                output=output,
                metadata={"dir_path": dir_path, "count": len(items)},
            )

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))

    def _get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "dir_path": {
                    "type": "string",
                    "description": "Path to the directory",
                    "default": ".",
                },
                "pattern": {
                    "type": "string",
                    "description": "Glob pattern to filter files",
                    "default": "*",
                },
            },
        }
