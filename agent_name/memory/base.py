"""
Base Memory Implementation.

This module defines the base memory class that all memory implementations inherit from.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import logging
import uuid
from datetime import datetime


class BaseMemory(ABC):
    """
    Base memory class for agent memory.

    Memory provides storage and retrieval of information
    for the agent.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the memory.

        Args:
            config: Memory configuration
        """
        self.config = config or {}
        self.memory_id = str(uuid.uuid4())
        self._data: Dict[str, Any] = {}
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    def store(self, key: str, value: Any, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Store a value in memory.

        Args:
            key: The key to store under
            value: The value to store
            metadata: Optional metadata

        Returns:
            bool: True if stored successfully
        """
        pass

    @abstractmethod
    def retrieve(self, key: str) -> Optional[Any]:
        """
        Retrieve a value from memory.

        Args:
            key: The key to retrieve

        Returns:
            Optional[Any]: The stored value or None
        """
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        """
        Delete a value from memory.

        Args:
            key: The key to delete

        Returns:
            bool: True if deleted successfully
        """
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all memory."""
        pass

    @abstractmethod
    def get_size(self) -> int:
        """
        Get the number of items in memory.

        Returns:
            int: Number of items
        """
        pass

    def contains(self, key: str) -> bool:
        """
        Check if a key exists in memory.

        Args:
            key: The key to check

        Returns:
            bool: True if key exists
        """
        return key in self._data

    def get_metadata(self) -> Dict[str, Any]:
        """
        Get memory metadata.

        Returns:
            Dict[str, Any]: Memory metadata
        """
        return {
            "id": self.memory_id,
            "type": self.__class__.__name__,
            "size": self.get_size(),
            "config": self.config
        }

    def get_keys(self) -> List[str]:
        """
        Get all keys in memory.

        Returns:
            List[str]: List of keys
        """
        return list(self._data.keys())

    def get_all(self) -> Dict[str, Any]:
        """
        Get all data in memory.

        Returns:
            Dict[str, Any]: All data
        """
        return self._data.copy()
