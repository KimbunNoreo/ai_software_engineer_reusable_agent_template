"""
Base Skill Implementation.

This module defines the base skill class that all skills inherit from.
Skills are reusable capabilities that perform specific functions.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
import uuid


class BaseSkill(ABC):
    """
    Base skill class for agent capabilities.

    Skills are reusable units of functionality that can be combined
    to perform complex tasks.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the skill.

        Args:
            config: Skill configuration
        """
        self.config = config or {}
        self.skill_id = str(uuid.uuid4())
        self.name = self.__class__.__name__.replace("Skill", "").lower()
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the skill with the given parameters.

        Args:
            parameters: Parameters for the skill execution

        Returns:
            Dict[str, Any]: Skill execution result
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
        Get skill metadata.

        Returns:
            Dict[str, Any]: Skill metadata
        """
        return {
            "id": self.skill_id,
            "name": self.name,
            "class": self.__class__.__name__,
            "config": self.config
        }
