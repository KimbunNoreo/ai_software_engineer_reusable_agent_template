"""
Working Memory Implementation.

Working memory provides short-term memory for the agent.
"""

from typing import Dict, Any, Optional
import time
from datetime import datetime

from .base import BaseMemory


class WorkingMemory(BaseMemory):
    """
    Working memory for short-term storage.

    This memory is used for current session data with TTL.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.ttl_seconds = config.get("ttl_seconds", 300)  # 5 minutes default
        self._metadata: Dict[str, Dict[str, Any]] = {}

    def store(self, key: str, value: Any, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Store a value in working memory.

        Args:
            key: The key to store under
            value: The value to store
            metadata: Optional metadata

        Returns:
            bool: True if stored successfully
        """
        self._data[key] = value
        self._metadata[key] = {
            "stored_at": datetime.now().isoformat(),
            "ttl_seconds": self.ttl_seconds,
            "metadata": metadata or {}
        }
        self._logger.debug(f"Stored in working memory: {key}")
        return True

    def retrieve(self, key: str) -> Optional[Any]:
        """
        Retrieve a value from working memory.

        Args:
            key: The key to retrieve

        Returns:
            Optional[Any]: The stored value or None
        """
        if key not in self._data:
            return None

        # Check TTL
        metadata = self._metadata.get(key, {})
        stored_at = metadata.get("stored_at")
        if stored_at:
            stored_time = datetime.fromisoformat(stored_at)
            elapsed = (datetime.now() - stored_time).total_seconds()
            ttl = metadata.get("ttl_seconds", self.ttl_seconds)
            if elapsed > ttl:
                self.delete(key)
                self._logger.debug(f"Working memory expired: {key}")
                return None

        return self._data.get(key)

    def delete(self, key: str) -> bool:
        """
        Delete a value from working memory.

        Args:
            key: The key to delete

        Returns:
            bool: True if deleted successfully
        """
        if key in self._data:
            del self._data[key]
            if key in self._metadata:
                del self._metadata[key]
            self._logger.debug(f"Deleted from working memory: {key}")
            return True
        return False

    def clear(self) -> None:
        """Clear all working memory."""
        self._data.clear()
        self._metadata.clear()
        self._logger.debug("Cleared working memory")

    def get_size(self) -> int:
        """Get the number of items in working memory."""
        return len(self._data)

    def get_metadata(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for a specific key.

        Args:
            key: The key to get metadata for

        Returns:
            Optional[Dict[str, Any]]: Metadata or None
        """
        return self._metadata.get(key)

    def expire_old_entries(self) -> int:
        """
        Remove expired entries.

        Returns:
            int: Number of entries removed
        """
        removed = 0
        for key in list(self._data.keys()):
            if self.retrieve(key) is None:
                # Entry is expired
                removed += 1
        return removed
