"""Memory system for agents to store and retrieve context."""

import json
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class MemoryEntry(BaseModel):
    """A single entry in the memory system."""

    id: str
    timestamp: datetime
    agent: str
    type: str  # decision, conversation, result, observation
    content: Dict[str, Any]
    tags: List[str] = []


class BaseMemory(ABC):
    """Base class for memory implementations."""

    @abstractmethod
    async def store(self, entry: MemoryEntry) -> bool:
        """Store a memory entry."""
        pass

    @abstractmethod
    async def retrieve(
        self, agent: Optional[str] = None, type: Optional[str] = None, limit: int = 10
    ) -> List[MemoryEntry]:
        """Retrieve memory entries with optional filters."""
        pass

    @abstractmethod
    async def search(self, query: str, limit: int = 5) -> List[MemoryEntry]:
        """Search memory entries by content."""
        pass


class LocalFileMemory(BaseMemory):
    """Simple file-based memory implementation."""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.index_file = self.storage_path / "index.json"
        self._load_index()

    def _load_index(self):
        """Load the memory index from disk."""
        if self.index_file.exists():
            with open(self.index_file, "r") as f:
                self.index = json.load(f)
        else:
            self.index = {"entries": []}

    def _save_index(self):
        """Save the memory index to disk."""
        with open(self.index_file, "w") as f:
            json.dump(self.index, f, indent=2, default=str)

    async def store(self, entry: MemoryEntry) -> bool:
        """Store a memory entry."""
        try:
            # Save entry to individual file
            entry_file = self.storage_path / f"{entry.id}.json"
            with open(entry_file, "w") as f:
                json.dump(entry.model_dump(), f, indent=2, default=str)

            # Update index
            self.index["entries"].append(
                {
                    "id": entry.id,
                    "timestamp": entry.timestamp.isoformat(),
                    "agent": entry.agent,
                    "type": entry.type,
                    "tags": entry.tags,
                }
            )
            self._save_index()

            return True

        except Exception as e:
            print(f"Error storing memory: {e}")
            return False

    async def retrieve(
        self, agent: Optional[str] = None, type: Optional[str] = None, limit: int = 10
    ) -> List[MemoryEntry]:
        """Retrieve memory entries with optional filters."""
        entries = []

        for entry_info in reversed(self.index["entries"]):
            if agent and entry_info["agent"] != agent:
                continue
            if type and entry_info["type"] != type:
                continue

            # Load full entry
            entry_file = self.storage_path / f"{entry_info['id']}.json"
            if entry_file.exists():
                with open(entry_file, "r") as f:
                    data = json.load(f)
                    entries.append(MemoryEntry(**data))

            if len(entries) >= limit:
                break

        return entries

    async def search(self, query: str, limit: int = 5) -> List[MemoryEntry]:
        """Simple text search in memory entries."""
        results = []
        query_lower = query.lower()

        for entry_info in reversed(self.index["entries"]):
            entry_file = self.storage_path / f"{entry_info['id']}.json"
            if entry_file.exists():
                with open(entry_file, "r") as f:
                    data = json.load(f)
                    # Simple string matching in content
                    if query_lower in json.dumps(data).lower():
                        results.append(MemoryEntry(**data))

            if len(results) >= limit:
                break

        return results
