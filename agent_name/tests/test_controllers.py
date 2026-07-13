"""
Tests for Controllers.

This module contains unit tests for all controller implementations.
"""

import pytest
from unittest.mock import Mock, patch
import time

from agent_name.controllers import (
    BaseController,
    InteractiveController,
    BatchController,
    StreamingController,
    DaemonController,
    OneShotController
)


class TestBaseController:
    """Test suite for BaseController."""

    def test_base_controller_initialization(self):
        """Test base controller initialization."""
        controller = BaseController({"test": "value"})
        assert controller.config == {"test": "value"}
        assert controller.get_mode() == "basecontroller"

    def test_base_controller_abstract_methods(self):
        """Test base controller abstract methods."""
        controller = BaseController()

        # validate_task should return True by default
        assert controller.validate_task({}) is True

        # execute should raise NotImplementedError
        with pytest.raises(NotImplementedError):
            controller.execute({})


class TestInteractiveController:
    """Test suite for InteractiveController."""

    def test_interactive_controller_initialization(self):
        """Test interactive controller initialization."""
        controller = InteractiveController({"require_confirmation": True})
        assert controller.require_confirmation is True

    def test_interactive_controller_execute(self):
        """Test interactive controller execute method."""
        controller = InteractiveController()
        result = controller.execute({"task": "test"})
        assert result["status"] == "success"
        assert result["mode"] == "interactive"

    def test_interactive_controller_validation(self):
        """Test interactive controller validation."""
        controller = InteractiveController()
        assert controller.validate_task({"task": "test"}) is True
        assert controller.validate_task({}) is False
        assert controller.validate_task(None) is False


class TestBatchController:
    """Test suite for BatchController."""

    def test_batch_controller_initialization(self):
        """Test batch controller initialization."""
        controller = BatchController({
            "batch_size": 5,
            "parallel": False
        })
        assert controller.batch_size == 5
        assert controller.parallel is False

    def test_batch_controller_execute(self):
        """Test batch controller execute method."""
        controller = BatchController()
        task = {
            "sub_tasks": [
                {"id": 1, "data": "task1"},
                {"id": 2, "data": "task2"},
                {"id": 3, "data": "task3"}
            ]
        }
        result = controller.execute(task)
        assert result["status"] == "success"
        assert result["mode"] == "batch"
        assert result["total_tasks"] == 3
        assert len(result["results"]) == 3

    def test_batch_controller_empty_tasks(self):
        """Test batch controller with empty tasks."""
        controller = BatchController()
        result = controller.execute({"sub_tasks": []})
        assert result["status"] == "error"

    def test_batch_controller_validation(self):
        """Test batch controller validation."""
        controller = BatchController()
        assert controller.validate_task({"sub_tasks": []}) is True
        assert controller.validate_task({"sub_tasks": "not_a_list"}) is False
        assert controller.validate_task({}) is False


class TestStreamingController:
    """Test suite for StreamingController."""

    def test_streaming_controller_initialization(self):
        """Test streaming controller initialization."""
        controller = StreamingController({
            "chunk_size": 512,
            "stream_delay": 0.05
        })
        assert controller.chunk_size == 512
        assert controller.stream_delay == 0.05

    def test_streaming_controller_execute(self):
        """Test streaming controller execute method."""
        controller = StreamingController()
        results = list(controller.execute({"task": "test"}))
        assert len(results) > 0
        assert results[0]["status"] == "started"
        assert results[-1]["status"] == "completed"

    def test_streaming_controller_validation(self):
        """Test streaming controller validation."""
        controller = StreamingController()
        assert controller.validate_task({"task": "test"}) is True
        assert controller.validate_task({}) is False


class TestDaemonController:
    """Test suite for DaemonController."""

    def test_daemon_controller_initialization(self):
        """Test daemon controller initialization."""
        controller = DaemonController({
            "poll_interval": 0.5,
            "max_queue_size": 100
        })
        assert controller.poll_interval == 0.5
        assert controller.max_queue_size == 100

    def test_daemon_controller_execute(self):
        """Test daemon controller execute method."""
        controller = DaemonController()
        result = controller.execute({"task": "test"})
        assert result["status"] == "submitted"
        assert result["mode"] == "daemon"
        assert controller.get_queue_size() == 1

    def test_daemon_controller_start_stop(self):
        """Test daemon controller start and stop methods."""
        controller = DaemonController()

        # Start with default processor
        controller.start()
        assert controller.running is True

        # Wait a bit for thread to start
        time.sleep(0.1)

        # Stop
        controller.stop()
        assert controller.running is False

    def test_daemon_controller_with_processor(self):
        """Test daemon controller with custom processor."""
        controller = DaemonController()

        def custom_processor(task):
            return {"processed": True, "task": task}

        controller.start(custom_processor)

        # Submit a task
        controller.execute({"task": "test"})

        # Wait for processing
        time.sleep(0.5)

        assert controller.get_queue_size() == 0
        controller.stop()

    def test_daemon_controller_validation(self):
        """Test daemon controller validation."""
        controller = DaemonController()
        assert controller.validate_task({"task": "test"}) is True
        assert controller.validate_task({}) is False


class TestOneShotController:
    """Test suite for OneShotController."""

    def test_oneshot_controller_initialization(self):
        """Test one-shot controller initialization."""
        controller = OneShotController()
        assert controller.executed is False

    def test_oneshot_controller_execute(self):
        """Test one-shot controller execute method."""
        controller = OneShotController()
        result = controller.execute({"task": "test"})
        assert result["status"] == "success"
        assert result["mode"] == "oneshot"
        assert controller.executed is True

    def test_oneshot_controller_second_execution(self):
        """Test one-shot controller second execution."""
        controller = OneShotController()

        # First execution
        result1 = controller.execute({"task": "test1"})
        assert result1["status"] == "success"

        # Second execution should fail
        result2 = controller.execute({"task": "test2"})
        assert result2["status"] == "error"

    def test_oneshot_controller_reset(self):
        """Test one-shot controller reset."""
        controller = OneShotController()

        # Execute once
        controller.execute({"task": "test"})
        assert controller.executed is True

        # Reset
        controller.reset()
        assert controller.executed is False

        # Execute again
        result = controller.execute({"task": "test2"})
        assert result["status"] == "success"

    def test_oneshot_controller_validation(self):
        """Test one-shot controller validation."""
        controller = OneShotController()

        # Valid before execution
        assert controller.validate_task({"task": "test"}) is True

        # Execute
        controller.execute({"task": "test"})

        # Invalid after execution
        assert controller.validate_task({"task": "test2"}) is False
