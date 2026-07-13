"""
One-Shot Controller Implementation.

This controller handles one-shot execution mode where the agent
processes a single task and then terminates.
"""

from typing import Dict, Any, Optional
import logging

from .base import BaseController


class OneShotController(BaseController):
    """
    One-shot controller for single task execution.

    This controller processes exactly one task and then terminates,
    suitable for command-line or script usage.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.executed = False
        self.logger.info("OneShotController initialized")

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the task in one-shot mode.

        Args:
            task: Task to execute

        Returns:
            Dict[str, Any]: Execution result
        """
        self.logger.info(f"Executing task in one-shot mode: {task}")

        if self.executed:
            return {
                "status": "error",
                "message": "One-shot controller can only execute once",
                "mode": "oneshot"
            }

        # Validate task
        if not self.validate_task(task):
            raise ValueError("Invalid task for one-shot execution")

        # Process task
        result = self._process_oneshot(task)
        self.executed = True

        return {
            "status": "success",
            "mode": "oneshot",
            "result": result
        }

    def _process_oneshot(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the task in one-shot mode.

        Args:
            task: Task to process

        Returns:
            Dict[str, Any]: Processed result
        """
        # Placeholder implementation
        # Specialized agents should override this with their logic
        return {
            "task": task,
            "processed": True,
            "status": "completed"
        }

    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate task for one-shot execution."""
        return bool(task) and not self.executed

    def reset(self) -> None:
        """Reset the controller for another execution."""
        self.executed = False
        self.logger.info("OneShotController reset")
