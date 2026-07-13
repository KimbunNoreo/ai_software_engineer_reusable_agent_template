"""
Daemon Controller Implementation.

This controller handles daemon execution mode where the agent runs
as a background service processing tasks continuously.
"""

from typing import Dict, Any, Optional, Callable
import logging
import time
import threading
from queue import Queue, Empty

from .base import BaseController


class DaemonController(BaseController):
    """
    Daemon controller for background task processing.

    This controller runs the agent as a daemon service that continuously
    processes tasks from a queue.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.task_queue: Queue = Queue()
        self.running = False
        self.worker_thread: Optional[threading.Thread] = None
        self.poll_interval = config.get("poll_interval", 1.0)
        self.max_queue_size = config.get("max_queue_size", 1000)
        self.processor: Optional[Callable] = None
        self.logger.info(f"DaemonController initialized: interval={self.poll_interval}")

    def execute(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Submit a task to the daemon for processing.

        Args:
            task: Task to submit

        Returns:
            Dict[str, Any]: Submission result
        """
        self.logger.info(f"Submitting task to daemon: {task}")

        # Validate task
        if not self.validate_task(task):
            raise ValueError("Invalid task for daemon execution")

        # Check queue size
        if self.task_queue.qsize() >= self.max_queue_size:
            return {
                "status": "error",
                "message": "Task queue is full",
                "queue_size": self.task_queue.qsize()
            }

        # Submit task
        self.task_queue.put(task)

        return {
            "status": "submitted",
            "mode": "daemon",
            "queue_size": self.task_queue.qsize(),
            "task": task
        }

    def start(self, processor: Optional[Callable] = None) -> None:
        """
        Start the daemon worker thread.

        Args:
            processor: Optional task processor function
        """
        if self.running:
            self.logger.warning("Daemon already running")
            return

        self.processor = processor or self._default_processor
        self.running = True
        self.worker_thread = threading.Thread(target=self._run, daemon=True)
        self.worker_thread.start()
        self.logger.info("Daemon started")

    def stop(self) -> None:
        """Stop the daemon worker thread."""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5.0)
            self.logger.info("Daemon stopped")

    def _run(self) -> None:
        """Main daemon worker loop."""
        self.logger.info("Daemon worker running")

        while self.running:
            try:
                # Get task from queue with timeout
                task = self.task_queue.get(timeout=self.poll_interval)
                self._process_task(task)
                self.task_queue.task_done()
            except Empty:
                # No tasks, continue polling
                continue
            except Exception as e:
                self.logger.error(f"Error processing task: {e}")
                continue

        self.logger.info("Daemon worker stopped")

    def _process_task(self, task: Dict[str, Any]) -> None:
        """
        Process a single task.

        Args:
            task: Task to process
        """
        self.logger.info(f"Processing task: {task}")

        try:
            if self.processor:
                result = self.processor(task)
                self.logger.info(f"Task processed: {result}")
            else:
                self.logger.warning("No processor defined")
        except Exception as e:
            self.logger.error(f"Task processing failed: {e}")
            raise

    def _default_processor(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Default task processor."""
        return {
            "status": "processed",
            "task": task,
            "timestamp": time.time()
        }

    def get_queue_size(self) -> int:
        """Get the current queue size."""
        return self.task_queue.qsize()

    def validate_task(self, task: Dict[str, Any]) -> bool:
        """Validate task for daemon execution."""
        return bool(task)
