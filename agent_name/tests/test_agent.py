"""
Tests for the Agent class.

This module contains unit tests for the main agent implementation.
"""

import pytest
from unittest.mock import Mock, patch
from typing import Dict, Any

from agent_name import Agent, AgentConfig
from agent_name.exceptions import ConfigurationError, InitializationError, InvalidStateError
from agent_name.constants import AgentState


class TestAgent:
    """Test suite for the Agent class."""

    def test_agent_initialization(self, agent_config):
        """Test agent initialization."""
        agent = Agent(agent_config)
        assert agent is not None
        assert agent.state == AgentState.IDLE
        assert agent.agent_id is not None
        assert agent.config == agent_config

    def test_agent_initialization_with_dict_config(self):
        """Test agent initialization with dict config."""
        config = {
            "agent": {
                "name": "TestAgent",
                "version": "1.0.0"
            },
            "capabilities": {
                "capabilities": ["test"],
                "max_tasks": 10,
                "max_concurrent": 5,
                "timeout_seconds": 10,
                "retry_count": 1
            },
            "controllers": {
                "enabled": ["interactive"],
                "default": "interactive"
            },
            "reasoning": {
                "strategy": "react",
                "max_iterations": 3,
                "max_tokens": 1000,
                "temperature": 0.5
            },
            "skills": {"enabled": []},
            "actions": {"enabled": []},
            "validators": {"enabled": []},
            "prompts": {
                "system_prompt": "prompts/system_prompt.txt",
                "task_prompt": "prompts/task_prompt.txt"
            },
            "memory": {"enabled": False},
            "state": {"persistent": False},
            "hooks": {"enabled": []},
            "events": {"enabled": False},
            "metrics": {"enabled": False},
            "logging": {"level": "INFO"},
            "resources": {"limits": {}, "paths": {}},
            "runtime": {"environment": "test"}
        }
        agent = Agent(config)
        assert agent is not None
        assert agent.state == AgentState.IDLE

    def test_agent_initialization_with_config_path(self, temp_config_file):
        """Test agent initialization with config path."""
        agent = Agent(temp_config_file)
        assert agent is not None
        assert agent.state == AgentState.IDLE

    def test_agent_initialization_invalid_config(self):
        """Test agent initialization with invalid config."""
        with pytest.raises(ConfigurationError):
            Agent({})  # Empty config

    def test_agent_initialization_missing_required_fields(self):
        """Test agent initialization with missing required fields."""
        config = {
            "agent": {
                "name": "TestAgent"
                # Missing version
            }
        }
        with pytest.raises(ConfigurationError):
            Agent(config)

    def test_agent_run(self, agent, mock_task):
        """Test agent run method."""
        result = agent.run(mock_task)
        assert result is not None
        assert result.get("status") == "success"

    def test_agent_run_invalid_state(self, agent):
        """Test agent run in invalid state."""
        agent._state = AgentState.ERROR
        with pytest.raises(InvalidStateError):
            agent.run("test task")

    def test_agent_pause(self, agent):
        """Test agent pause method."""
        # First run to set state to RUNNING
        agent.run("test task")
        agent.pause()
        assert agent.state == AgentState.PAUSED

    def test_agent_pause_not_running(self, agent):
        """Test pause when not running."""
        agent.pause()  # Should not change state
        assert agent.state != AgentState.PAUSED

    def test_agent_resume(self, agent):
        """Test agent resume method."""
        agent.run("test task")
        agent.pause()
        agent.resume()
        assert agent.state == AgentState.COMPLETED  # After run, state is COMPLETED

    def test_agent_shutdown(self, agent):
        """Test agent shutdown method."""
        agent.shutdown()
        assert agent.state == AgentState.TERMINATED

    def test_agent_get_metrics(self, agent):
        """Test agent get_metrics method."""
        metrics = agent.get_metrics()
        assert metrics is not None
        assert "agent_id" in metrics
        assert "name" in metrics
        assert "version" in metrics
        assert "state" in metrics

    def test_agent_get_health(self, agent):
        """Test agent get_health method."""
        health = agent.get_health()
        assert health is not None
        assert "status" in health

    def test_agent_register_skill(self, agent):
        """Test agent register_skill method."""
        from agent_name.skills import AnalysisSkill
        skill = AnalysisSkill()
        agent.register_skill(skill)
        assert "analysis" in agent._components["skills"]

    def test_agent_register_action(self, agent):
        """Test agent register_action method."""
        from agent_name.actions import LogAction
        action = LogAction()
        agent.register_action(action)
        assert "log" in agent._components["actions"]

    @patch('agent_name.agent.datetime')
    def test_agent_uptime(self, mock_datetime, agent):
        """Test agent uptime tracking."""
        from datetime import datetime
        mock_datetime.now.return_value = datetime(2026, 1, 1, 12, 0, 0)
        agent._start_time = datetime(2026, 1, 1, 11, 59, 0)
        metrics = agent.get_metrics()
        assert metrics["uptime_seconds"] == 60.0

    def test_agent_validation_flow(self, agent):
        """Test the validation flow in task processing."""
        task = {"task": "test", "requirements": ["req1"]}
        result = agent.run(task)
        assert result["status"] == "success"
        assert "result" in result

    def test_agent_error_handling(self, agent):
        """Test error handling in agent."""
        # Force an error by passing invalid task
        with pytest.raises(Exception):
            agent.run(None)

        assert agent.state == AgentState.IDLE

    def test_agent_component_initialization(self, agent):
        """Test that all components are initialized."""
        components = agent._components
        assert "controller" in components
        assert "reasoning" in components
        assert "skills" in components
        assert "actions" in components
        assert "validators" in components
        assert "health" in components
        assert "registry" in components

    def test_agent_cleanup_on_shutdown(self, agent):
        """Test cleanup during shutdown."""
        # Add a mock component with shutdown method
        mock_component = Mock()
        mock_component.shutdown = Mock()
        agent._components["test_component"] = mock_component

        agent.shutdown()
        mock_component.shutdown.assert_called_once()

    def test_agent_state_transitions(self, agent):
        """Test state transitions."""
        assert agent.state == AgentState.IDLE

        agent.run("test")
        assert agent.state == AgentState.COMPLETED

        agent.shutdown()
        assert agent.state == AgentState.TERMINATED


class TestBaseAgent:
    """Test suite for the BaseAgent class."""

    def test_base_agent_initialization(self, agent_config):
        """Test base agent initialization."""
        from agent_name.agent import BaseAgent
        agent = BaseAgent(agent_config)
        assert agent is not None
        assert agent.state == AgentState.IDLE

    def test_base_agent_run(self, agent_config):
        """Test base agent run method."""
        from agent_name.agent import BaseAgent
        agent = BaseAgent(agent_config)
        result = agent.run({"task": "test"})
        assert result is not None
        assert result.get("status") == "success"

    def test_base_agent_abstract_methods(self, agent_config):
        """Test base agent abstract methods return appropriate values."""
        from agent_name.agent import BaseAgent
        agent = BaseAgent(agent_config)

        # Test _validate_input
        validated = agent._validate_input("test")
        assert validated == {"task": "test"}

        # Test _reason
        plan = agent._reason({"task": "test"})
        assert "task" in plan
        assert "plan" in plan

        # Test _execute_plan
        result = agent._execute_plan({"task": "test"})
        assert result["status"] == "success"

        # Test _validate_output
        output = agent._validate_output({"data": "test"})
        assert output == {"data": "test"}


class TestAgentIntegration:
    """Integration tests for the agent."""

    def test_full_agent_workflow(self, agent, temp_config_file):
        """Test full agent workflow."""
        # Load config
        config = AgentConfig.from_yaml(temp_config_file)

        # Create agent
        agent = Agent(config)

        # Run task
        result = agent.run({
            "task": "Analyze the following code",
            "code": "def hello(): return 'world'"
        })

        assert result["status"] == "success"
        assert "result" in result

        # Check metrics
        metrics = agent.get_metrics()
        assert metrics["state"] == "completed"

        # Shutdown
        agent.shutdown()
        assert agent.state == AgentState.TERMINATED

    def test_multiple_tasks_sequential(self, agent):
        """Test running multiple tasks sequentially."""
        tasks = [
            {"task": "Task 1"},
            {"task": "Task 2"},
            {"task": "Task 3"}
        ]

        results = []
        for task in tasks:
            result = agent.run(task)
            results.append(result)
            assert result["status"] == "success"

        assert len(results) == 3

    def test_agent_with_custom_hooks(self, agent):
        """Test agent with custom hooks."""
        hook_called = False

        def before_hook(context):
            nonlocal hook_called
            hook_called = True
            return context

        from agent_name.hooks import before_execute
        agent._components["hooks"] = Mock()
        agent._components["hooks"].execute = Mock(side_effect=lambda x, y: before_hook(y))

        result = agent.run({"task": "test with hooks"})
        assert hook_called
        assert result["status"] == "success"
