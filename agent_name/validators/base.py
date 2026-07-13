"""
Base Validator Implementation.

This module defines the base validator class that all validators inherit from.
Validators ensure data meets specific requirements.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging


class BaseValidator(ABC):
    """
    Base validator class for data validation.

    Validators ensure that data meets specific requirements
    before or after processing.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the validator.

        Args:
            config: Validator configuration
        """
        self.config = config or {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

    @abstractmethod
    def validate(self, data: Any) -> Dict[str, Any]:
        """
        Validate the data.

        Args:
            data: Data to validate

        Returns:
            Dict[str, Any]: Validation result containing:
                - valid: bool
                - errors: List[str] (if invalid)
                - warnings: List[str] (if applicable)
        """
        pass

    def get_metadata(self) -> Dict[str, Any]:
        """
        Get validator metadata.

        Returns:
            Dict[str, Any]: Validator metadata
        """
        return {
            "name": self.__class__.__name__,
            "config": self.config
        }
