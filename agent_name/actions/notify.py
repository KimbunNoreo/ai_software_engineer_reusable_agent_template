"""
Notify Action Implementation.

This action sends notifications for important events.
"""

from typing import Dict, Any, List
import logging
import time

from .base import BaseAction


class NotifyAction(BaseAction):
    """
    Notify action.

    This action sends notifications to various channels.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.notification_channels = config.get("channels", ["log"])
        self.default_priority = config.get("default_priority", "normal")
        self.logger.info(f"NotifyAction initialized: channels={self.notification_channels}")

    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the notify action.

        Args:
            parameters: Parameters containing:
                - message: The notification message
                - priority: Priority level (low, normal, high, critical)
                - channels: List of channels to notify
                - subject: Optional subject/title

        Returns:
            Dict[str, Any]: Notification result
        """
        self.logger.info(f"Executing notify action with parameters: {parameters}")

        message = parameters.get("message", "")
        priority = parameters.get("priority", self.default_priority)
        channels = parameters.get("channels", self.notification_channels)
        subject = parameters.get("subject", "Notification")

        if not message:
            return {
                "status": "error",
                "action": self.name,
                "error": "message is required"
            }

        # Send notifications
        sent_to = []
        errors = []

        for channel in channels:
            try:
                self._send_notification(channel, message, priority, subject)
                sent_to.append(channel)
            except Exception as e:
                errors.append({channel: str(e)})
                self.logger.error(f"Failed to send notification to {channel}: {e}")

        return {
            "status": "success" if not errors else "partial",
            "action": self.name,
            "message": message,
            "priority": priority,
            "subject": subject,
            "sent_to": sent_to,
            "errors": errors
        }

    def _send_notification(self, channel: str, message: str, priority: str, subject: str) -> None:
        """
        Send notification to a specific channel.

        Args:
            channel: Notification channel
            message: Notification message
            priority: Notification priority
            subject: Notification subject
        """
        timestamp = time.time()

        if channel == "log":
            # Log the notification
            log_message = f"[{priority.upper()}] {subject}: {message}"
            if priority in ["high", "critical"]:
                self.logger.warning(log_message)
            else:
                self.logger.info(log_message)
        elif channel == "console":
            # Print to console
            print(f"[{priority.upper()}] {subject}: {message}")
        elif channel == "file":
            # Write to file
            with open("notifications.log", "a") as f:
                f.write(f"{timestamp} | {priority.upper()} | {subject} | {message}\n")
        else:
            # Placeholder for other channels
            self.logger.info(f"Notification sent to {channel}: {message}")

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate action parameters."""
        return "message" in parameters
