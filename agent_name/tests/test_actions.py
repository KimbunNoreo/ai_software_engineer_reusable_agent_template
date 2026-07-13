"""
Tests for Actions.

This module contains unit tests for all action implementations.
"""

import pytest
from unittest.mock import Mock, patch

from agent_name.actions import (
    BaseAction,
    ValidateInputAction,
    ValidateOutputAction,
    ExecuteSkillAction,
    LogAction,
    NotifyAction
)


class TestBaseAction:
    """Test suite for BaseAction."""

    def test_base_action_initialization(self):
        """Test base action initialization."""
        action = BaseAction({"test": "value"})
        assert action.config == {"test": "value"}
        assert action.action_id is not None
        assert action.name == "baseaction"

    def test_base_action_abstract_methods(self):
        """Test base action abstract methods."""
        action = BaseAction()

        with pytest.raises(NotImplementedError):
            action.execute({})

    def test_base_action_validate_parameters(self):
        """Test base action validate_parameters method."""
        action = BaseAction()
        assert action.validate_parameters({}) is True

    def test_base_action_get_metadata(self):
        """Test base action get_metadata method."""
        action = BaseAction({"test": "value"})
        metadata = action.get_metadata()
        assert "id" in metadata
        assert "name" in metadata
        assert "class" in metadata
        assert "config" in metadata


class TestValidateInputAction:
    """Test suite for ValidateInputAction."""

    def test_validate_input_action_initialization(self):
        """Test validate input action initialization."""
        action = ValidateInputAction({
            "strict_mode": False,
            "schema_path": "schemas/input.json"
        })
        assert action.strict_mode is False
        assert action.schema_path == "schemas/input.json"

    def test_validate_input_action_execute(self):
        """Test validate input action execute method."""
        action = ValidateInputAction()
        parameters = {
            "input": {"field1": "value1", "field2": "value2"}
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["action"] == "validateinput"
        assert result["valid"] is True

    def test_validate_input_action_with_schema(self):
        """Test validate input action with schema."""
        action = ValidateInputAction()
        parameters = {
            "input": {"field1": "value1"},
            "schema": {
                "required": ["field1", "field2"],
                "properties": {
                    "field1": {"type": "string"},
                    "field2": {"type": "string"}
                }
            }
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["valid"] is False
        assert len(result["errors"]) > 0

    def test_validate_input_action_strict_mode(self):
        """Test validate input action strict mode."""
        action = ValidateInputAction({"strict_mode": True})
        parameters = {
            "input": {"field1": "value1"},
            "schema": {"required": ["field1", "field2"]}
        }
        result = action.execute(parameters)

        assert result["status"] == "error"
        assert result["valid"] is False

    def test_validate_input_action_validation(self):
        """Test validate input action validation."""
        action = ValidateInputAction()

        # Valid parameters
        assert action.validate_parameters({"input": "test"}) is True

        # Invalid parameters (missing input)
        assert action.validate_parameters({}) is False


class TestValidateOutputAction:
    """Test suite for ValidateOutputAction."""

    def test_validate_output_action_initialization(self):
        """Test validate output action initialization."""
        action = ValidateOutputAction({
            "strict_mode": False,
            "schema_path": "schemas/output.json"
        })
        assert action.strict_mode is False
        assert action.schema_path == "schemas/output.json"

    def test_validate_output_action_execute(self):
        """Test validate output action execute method."""
        action = ValidateOutputAction()
        parameters = {
            "output": {"status": "success", "data": "test"}
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["action"] == "validateoutput"
        assert result["valid"] is True

    def test_validate_output_action_with_invalid_status(self):
        """Test validate output action with invalid status."""
        action = ValidateOutputAction()
        parameters = {
            "output": {"status": "invalid_status"}
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["valid"] is False
        assert len(result["errors"]) > 0

    def test_validate_output_action_strict_mode(self):
        """Test validate output action strict mode."""
        action = ValidateOutputAction({"strict_mode": True})
        parameters = {
            "output": {"invalid": "data"}
        }
        result = action.execute(parameters)

        assert result["status"] == "error"
        assert result["valid"] is False

    def test_validate_output_action_validation(self):
        """Test validate output action validation."""
        action = ValidateOutputAction()

        # Valid parameters
        assert action.validate_parameters({"output": "test"}) is True

        # Invalid parameters (missing output)
        assert action.validate_parameters({}) is False


class TestExecuteSkillAction:
    """Test suite for ExecuteSkillAction."""

    def test_execute_skill_action_initialization(self):
        """Test execute skill action initialization."""
        action = ExecuteSkillAction({
            "timeout": 60,
            "retry_on_failure": False
        })
        assert action.timeout == 60
        assert action.retry_on_failure is False

    def test_execute_skill_action_execute(self):
        """Test execute skill action execute method."""
        action = ExecuteSkillAction()

        # Create mock agent with skills
        mock_agent = Mock()
        mock_skill = Mock()
        mock_skill.execute.return_value = {"status": "success"}
        mock_agent._components = {"skills": {"test_skill": mock_skill}}

        parameters = {
            "skill_name": "test_skill",
            "skill_params": {"param1": "value1"},
            "agent": mock_agent
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["action"] == "executeskill"
        assert result["skill"] == "test_skill"

    def test_execute_skill_action_missing_skill(self):
        """Test execute skill action with missing skill."""
        action = ExecuteSkillAction()

        mock_agent = Mock()
        mock_agent._components = {"skills": {}}

        parameters = {
            "skill_name": "nonexistent_skill",
            "agent": mock_agent
        }
        result = action.execute(parameters)

        assert result["status"] == "error"
        assert "Skill not found" in result["error"]

    def test_execute_skill_action_missing_agent(self):
        """Test execute skill action with missing agent."""
        action = ExecuteSkillAction()
        parameters = {
            "skill_name": "test_skill"
        }
        result = action.execute(parameters)

        assert result["status"] == "error"
        assert "agent instance is required" in result["error"]

    def test_execute_skill_action_validation(self):
        """Test execute skill action validation."""
        action = ExecuteSkillAction()

        # Valid parameters
        assert action.validate_parameters({
            "skill_name": "test",
            "agent": Mock()
        }) is True

        # Invalid parameters (missing skill_name)
        assert action.validate_parameters({"agent": Mock()}) is False

        # Invalid parameters (missing agent)
        assert action.validate_parameters({"skill_name": "test"}) is False


class TestLogAction:
    """Test suite for LogAction."""

    def test_log_action_initialization(self):
        """Test log action initialization."""
        action = LogAction({
            "default_level": "error",
            "include_timestamp": False
        })
        assert action.default_level == "error"
        assert action.include_timestamp is False

    def test_log_action_execute(self):
        """Test log action execute method."""
        action = LogAction()
        parameters = {
            "message": "Test log message",
            "level": "info",
            "metadata": {"key": "value"}
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["action"] == "log"
        assert result["logged"] is True

    def test_log_action_missing_message(self):
        """Test log action with missing message."""
        action = LogAction()
        parameters = {}
        result = action.execute(parameters)

        assert result["status"] == "error"
        assert "message is required" in result["error"]

    def test_log_action_different_levels(self):
        """Test log action with different levels."""
        action = LogAction()

        for level in ["debug", "info", "warning", "error"]:
            parameters = {
                "message": f"Test {level} message",
                "level": level
            }
            result = action.execute(parameters)
            assert result["status"] == "success"

    def test_log_action_validation(self):
        """Test log action validation."""
        action = LogAction()

        # Valid parameters
        assert action.validate_parameters({"message": "test"}) is True

        # Invalid parameters (missing message)
        assert action.validate_parameters({}) is False


class TestNotifyAction:
    """Test suite for NotifyAction."""

    def test_notify_action_initialization(self):
        """Test notify action initialization."""
        action = NotifyAction({
            "channels": ["log", "console"],
            "default_priority": "high"
        })
        assert action.notification_channels == ["log", "console"]
        assert action.default_priority == "high"

    def test_notify_action_execute(self):
        """Test notify action execute method."""
        action = NotifyAction({"channels": ["log"]})
        parameters = {
            "message": "Test notification",
            "priority": "normal",
            "subject": "Test Subject"
        }
        result = action.execute(parameters)

        assert result["status"] == "success"
        assert result["action"] == "notify"
        assert result["sent_to"] == ["log"]

    def test_notify_action_multiple_channels(self):
        """Test notify action with multiple channels."""
        action = NotifyAction({"channels": ["log", "console"]})
        parameters = {
            "message": "Test notification",
            "channels": ["log", "console"]
        }
        result = action.execute(parameters)

        assert result["sent_to"] == ["log", "console"]

    def test_notify_action_missing_message(self):
        """Test notify action with missing message."""
        action = NotifyAction()
        parameters = {}
        result = action.execute(parameters)

        assert result["status"] == "error"
        assert "message is required" in result["error"]

    def test_notify_action_validation(self):
        """Test notify action validation."""
        action = NotifyAction()

        # Valid parameters
        assert action.validate_parameters({"message": "test"}) is True

        # Invalid parameters (missing message)
        assert action.validate_parameters({}) is False
