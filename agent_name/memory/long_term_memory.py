"""Long-term memory implementation for durable agent knowledge.

The default template keeps long-term memory in process so future agents can
replace the storage adapter without changing the manager contract.
"""

from typing import Any, Dict, Optional

from .base import BaseMemory


class LongTermMemory(BaseMemory):
    """In-memory long-term storage with the same contract as other memories."""

    def store(self, key: str, value: Any, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Store a value and optional metadata under ``key``."""
        self._data[key] = {"value": value, "metadata": metadata or {}}
        self._logger.debug("Stored in long-term memory: %s", key)
        return True

    def retrieve(self, key: str) -> Optional[Any]:
        """Retrieve a value by key, returning ``None`` when absent."""
        item = self._data.get(key)
        return None if item is None else item["value"]

    def delete(self, key: str) -> bool:
        """Delete a key from long-term memory."""
        if key not in self._data:
            return False
        del self._data[key]
        self._logger.debug("Deleted from long-term memory: %s", key)
        return True

    def clear(self) -> None:
        """Clear all long-term memory entries."""
        self._data.clear()
        self._logger.debug("Cleared long-term memory")

    def get_size(self) -> int:
        """Return the number of stored entries."""
        return len(self._data)
