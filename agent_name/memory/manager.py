"""
Memory Manager Implementation.

This module provides centralized memory management for the agent.
"""

from typing import Dict, Any, Optional, List
import logging

from .working_memory import WorkingMemory
from .long_term_memory import LongTermMemory
from .cache import CacheMemory


class MemoryManager:
    """
    Memory manager for the agent.

    This class manages different memory types and provides
    a unified interface for memory operations.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the memory manager.

        Args:
            config: Memory configuration
        """
        self.config = config or {}
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

        # Initialize memory types
        self.working_memory = WorkingMemory(config.get("working", {}))
        self.long_term_memory = LongTermMemory(config.get("long_term", {}))
        self.cache_memory = CacheMemory(config.get("cache", {}))

        self._logger.info("MemoryManager initialized")

    def store(self, key: str, value: Any, memory_type: str = "working",
              metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Store a value in memory.

        Args:
            key: The key to store under
            value: The value to store
            memory_type: Type of memory (working, long_term, cache)
            metadata: Optional metadata

        Returns:
            bool: True if stored successfully
        """
        memory = self._get_memory(memory_type)
        if memory:
            return memory.store(key, value, metadata)
        return False

    def retrieve(self, key: str, memory_type: str = "working") -> Optional[Any]:
        """
        Retrieve a value from memory.

        Args:
            key: The key to retrieve
            memory_type: Type of memory

        Returns:
            Optional[Any]: The stored value or None
        """
        memory = self._get_memory(memory_type)
        if memory:
            return memory.retrieve(key)
        return None

    def delete(self, key: str, memory_type: str = "working") -> bool:
        """
        Delete a value from memory.

        Args:
            key: The key to delete
            memory_type: Type of memory

        Returns:
            bool: True if deleted successfully
        """
        memory = self._get_memory(memory_type)
        if memory:
            return memory.delete(key)
        return False

    def clear(self, memory_type: Optional[str] = None) -> None:
        """
        Clear memory.

        Args:
            memory_type: Type of memory to clear (or all if None)
        """
        if memory_type:
            memory = self._get_memory(memory_type)
            if memory:
                memory.clear()
        else:
            self.working_memory.clear()
            self.long_term_memory.clear()
            self.cache_memory.clear()

        self._logger.info(f"Cleared memory: {memory_type or 'all'}")

    def get_size(self, memory_type: str = "working") -> int:
        """
        Get the number of items in memory.

        Args:
            memory_type: Type of memory

        Returns:
            int: Number of items
        """
        memory = self._get_memory(memory_type)
        return memory.get_size() if memory else 0

    def contains(self, key: str, memory_type: str = "working") -> bool:
        """
        Check if a key exists in memory.

        Args:
            key: The key to check
            memory_type: Type of memory

        Returns:
            bool: True if key exists
        """
        memory = self._get_memory(memory_type)
        return memory.contains(key) if memory else False

    def get_memory_info(self) -> Dict[str, Any]:
        """
        Get information about all memories.

        Returns:
            Dict[str, Any]: Memory information
        """
        return {
            "working": self.working_memory.get_metadata(),
            "long_term": self.long_term_memory.get_metadata(),
            "cache": self.cache_memory.get_metadata()
        }

    def _get_memory(self, memory_type: str):
        """
        Get a memory instance by type.

        Args:
            memory_type: Type of memory

        Returns:
            Optional[BaseMemory]: Memory instance or None
        """
        if memory_type == "working":
            return self.working_memory
        elif memory_type == "long_term":
            return self.long_term_memory
        elif memory_type == "cache":
            return self.cache_memory
        else:
            self._logger.warning(f"Unknown memory type: {memory_type}")
            return None
