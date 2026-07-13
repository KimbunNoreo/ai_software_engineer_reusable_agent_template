"""
Pytest Configuration.

This module provides test fixtures and configuration for pytest.
"""

import pytest
import tempfile
import json
from pathlib import Path
from typing import Dict, Any

from agent_name import Agent, AgentConfig
from agent_name.constants import AgentState


@pytest.fixture
def temp_config_file():
    """Create a temporary configuration file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        config = {
            "agent": {
                "name": "TestAgent",
                "version": "1.0.0",
                "description": "Test agent"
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
            "skills": {
                "enabled": ["analysis", "reasoning"],
                "disabled": []
            },
            "actions": {
                "enabled": ["validate_input", "validate_output", "execute_skill"],
                "disabled": []
            },
            "validators": {
                "enabled": ["input_validator", "output_validator"],
                "strict_mode": True
            },
            "prompts": {
                "system_prompt": "prompts/system_prompt.txt",
                "task_prompt": "prompts/task_prompt.txt"
            },
            "memory": {
                "enabled": True,
                "max_entries": 100,
                "ttl_seconds": 60
            },
            "state": {
                "persistent": False
            },
            "hooks": {
                "enabled": []
            },
            "events": {
                "enabled": False
            },
            "metrics": {
                "enabled": True,
                "collect_interval": 60
            },
            "logging": {
                "level": "DEBUG",
                "console": True
            },
            "resources": {
                "limits": {},
                "paths": {}
            },
            "runtime": {
                "environment": "test",
                "debug": True
            }
        }
        json.dump(config, f)
        f.flush()
        yield Path(f.name)


@pytest.fixture
def agent_config(temp_config_file):
    """Create an agent configuration from the temporary file."""
    return AgentConfig.from_yaml(temp_config_file)


@pytest.fixture
def agent(agent_config):
    """Create a test agent instance."""
    return Agent(agent_config)


@pytest.fixture
def mock_agent_state():
    """Provide a mock agent state."""
    return {
        "state": AgentState.IDLE.value,
        "agent_id": "test-agent-001",
        "config": {
            "name": "TestAgent",
            "version": "1.0.0"
        }
    }


@pytest.fixture
def mock_task():
    """Provide a mock task."""
    return {
        "task": "Test task description",
        "requirements": ["Requirement 1", "Requirement 2"],
        "context": {"key": "value"}
    }


@pytest.fixture
def mock_skill_result():
    """Provide a mock skill result."""
    return {
        "status": "success",
        "result": {
            "analysis": "Test analysis result",
            "findings": ["Finding 1", "Finding 2"]
        }
    }


@pytest.fixture
def mock_action_result():
    """Provide a mock action result."""
    return {
        "status": "success",
        "action": "test_action",
        "result": {"data": "Test data"}
    }


@pytest.fixture
def sample_code():
    """Provide sample code for testing."""
    return """
def hello_world():
    '''Print hello world.'''
    print("Hello, World!")
    return True

def add_numbers(a, b):
    '''Add two numbers.'''
    return a + b
"""
