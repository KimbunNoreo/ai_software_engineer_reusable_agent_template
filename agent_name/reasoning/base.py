"""
Base Reasoning Implementation.

This module defines the base reasoning class that all reasoning engines inherit from.
Reasoning engines implement different strategies for decision making.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import logging
import json


class BaseReasoning(ABC):
    """
    Base reasoning class for agent decision making.

    Reasoning engines analyze the task and context to determine
    what actions the agent should take.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the reasoning engine.

        Args:
            config: Reasoning configuration
        """
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.max_iterations = config.get("max_iterations", 10)
        self.max_tokens = config.get("max_tokens", 4096)
        self.temperature = config.get("temperature", 0.7)

    @abstractmethod
    def reason(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reason about the task and produce a plan.

        Args:
            task: Task description

        Returns:
            Dict[str, Any]: Plan containing steps to execute
        """
        pass

    def format_prompt(self, task: Dict[str, Any]) -> str:
        """
        Format the task for the reasoning engine.

        Args:
            task: Task to format

        Returns:
            str: Formatted prompt
        """
        return json.dumps(task, indent=2)

    def parse_response(self, response: str) -> Dict[str, Any]:
        """
        Parse the reasoning engine's response.

        Args:
            response: Raw response string

        Returns:
            Dict[str, Any]: Parsed response
        """
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"raw_response": response}
