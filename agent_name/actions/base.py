"""
Base Action Implementation.

This module defines the base action class that all actions inherit from.
Actions are atomic operations that perform specific work.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
import uuid


class BaseAction(ABC):
    """
    Base action class for agent operations.

    Actions are atomic operations that perform specific work.
    They are the smallest unit of functionality in the agent.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the action.

        Args:
            config: Action configuration
        """
        self.config = config or {}
        self.action_id = str(uuid.uuid4())
        self.name = self.__class__.__name__.replace("Action", "").lower()
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the action with the given parameters.

        Args:
            parameters: Parameters for the action execution

        Returns:
            Dict[str, Any]: Action execution result
        """
        pass

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """
        Validate the parameters before execution.

        Args:
            parameters: Parameters to validate

        Returns:
            bool: True if parameters are valid
        """
        return True

    def get_metadata(self) -> Dict[str, Any]:
        """
        Get action metadata.

        Returns:
            Dict[str, Any]: Action metadata
        """
        return {
            "id": self.action_id,
            "name": self.name,
            "class": self.__class__.__name__,
            "config": self.config
        }
