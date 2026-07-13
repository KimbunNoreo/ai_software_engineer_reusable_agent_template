"""
Log Action Implementation.

This action logs messages to the agent's logger.
"""

from typing import Dict, Any
import logging

from .base import BaseAction


class LogAction(BaseAction):
    """
    Log action.

    This action logs messages with specified severity levels.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.default_level = config.get("default_level", "info")
        self.include_timestamp = config.get("include_timestamp", True)
        self.logger.info(f"LogAction initialized: level={self.default_level}")

    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the log action.

        Args:
            parameters: Parameters containing:
                - message: The message to log
                - level: Log level (debug, info, warning, error)
                - metadata: Additional metadata to include

        Returns:
            Dict[str, Any]: Log result
        """
        message = parameters.get("message", "")
        level = parameters.get("level", self.default_level)
        metadata = parameters.get("metadata", {})

        if not message:
            return {
                "status": "error",
                "action": self.name,
                "error": "message is required"
            }

        # Format log message
        log_message = message
        if metadata:
            log_message = f"{message} | metadata: {metadata}"

        # Log with appropriate level
        if level == "debug":
            self.logger.debug(log_message)
        elif level == "info":
            self.logger.info(log_message)
        elif level == "warning":
            self.logger.warning(log_message)
        elif level == "error":
            self.logger.error(log_message)
        else:
            self.logger.info(log_message)

        return {
            "status": "success",
            "action": self.name,
            "level": level,
            "message": message,
            "logged": True
        }

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate action parameters."""
        return "message" in parameters
