"""
Base Controller Implementation.

This module defines the base controller class that all controllers inherit from.
Controllers determine the execution mode of the agent.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging


class BaseController(ABC):
    """
    Base controller class for agent execution modes.

    Controllers determine how the agent processes tasks (interactive, batch, etc.).
    Each controller implements the execute method for its specific mode.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the controller.

        Args:
            config: Controller configuration
        """
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the task using the controller's execution mode.

        Args:
            task: Task to execute

        Returns:
            Dict[str, Any]: Execution result
        """
        pass

    def validate_task(self, task: Dict[str, Any]) -> bool:
        """
        Validate that the task is appropriate for this controller.

        Args:
            task: Task to validate

        Returns:
            bool: True if task is valid
        """
        return True

    def get_mode(self) -> str:
        """Get the controller's execution mode."""
        return self.__class__.__name__.replace("Controller", "").lower()
