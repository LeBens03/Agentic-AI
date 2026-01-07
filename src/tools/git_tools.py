"""Git-related tools for version control operations."""

import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

from .base import BaseTool, ToolResult


class GitStatusTool(BaseTool):
    """Tool to check git repository status."""

    def __init__(self):
        super().__init__(
            name="git_status",
            description="Get the current status of the git repository",
        )

    async def execute(self, repo_path: str = ".") -> ToolResult:
        """Execute git status command."""
        try:
            result = subprocess.run(
                ["git", "status", "--short"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                return ToolResult(
                    success=True,
                    output=result.stdout,
                    metadata={"repo_path": repo_path},
                )
            else:
                return ToolResult(
                    success=False, output="", error=result.stderr.strip()
                )

        except subprocess.TimeoutExpired:
            return ToolResult(success=False, output="", error="Command timed out")
        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))

    def _get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "repo_path": {
                    "type": "string",
                    "description": "Path to the git repository",
                    "default": ".",
                }
            },
        }


class GitCommitTool(BaseTool):
    """Tool to create a git commit."""

    def __init__(self):
        super().__init__(
            name="git_commit",
            description="Create a git commit with a message",
        )

    async def execute(self, message: str, repo_path: str = ".") -> ToolResult:
        """Execute git commit command."""
        try:
            # First, add all changes
            add_result = subprocess.run(
                ["git", "add", "-A"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if add_result.returncode != 0:
                return ToolResult(
                    success=False, output="", error=f"Git add failed: {add_result.stderr}"
                )

            # Then commit
            commit_result = subprocess.run(
                ["git", "commit", "-m", message],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if commit_result.returncode == 0:
                return ToolResult(
                    success=True,
                    output=commit_result.stdout,
                    metadata={"message": message, "repo_path": repo_path},
                )
            else:
                return ToolResult(
                    success=False, output="", error=commit_result.stderr.strip()
                )

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))

    def _get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "message": {
                    "type": "string",
                    "description": "Commit message",
                },
                "repo_path": {
                    "type": "string",
                    "description": "Path to the git repository",
                    "default": ".",
                },
            },
            "required": ["message"],
        }


class GitDiffTool(BaseTool):
    """Tool to show git differences."""

    def __init__(self):
        super().__init__(
            name="git_diff",
            description="Show changes in the working directory",
        )

    async def execute(self, file_path: Optional[str] = None, repo_path: str = ".") -> ToolResult:
        """Execute git diff command."""
        try:
            cmd = ["git", "diff"]
            if file_path:
                cmd.append(file_path)

            result = subprocess.run(
                cmd, cwd=repo_path, capture_output=True, text=True, timeout=10
            )

            if result.returncode == 0:
                return ToolResult(
                    success=True,
                    output=result.stdout,
                    metadata={"file_path": file_path, "repo_path": repo_path},
                )
            else:
                return ToolResult(
                    success=False, output="", error=result.stderr.strip()
                )

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))

    def _get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Specific file to diff (optional)",
                },
                "repo_path": {
                    "type": "string",
                    "description": "Path to the git repository",
                    "default": ".",
                },
            },
        }
