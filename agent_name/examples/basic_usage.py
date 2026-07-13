#!/usr/bin/env python3
"""
Basic Usage Example for the Agent Template.

This example demonstrates how to create and run a basic agent.
"""

import sys
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_name import Agent, AgentConfig
from agent_name.skills import AnalysisSkill, ReasoningSkill


def setup_logging():
    """Set up logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def main():
    """Run the basic agent example."""
    print("=" * 60)
    print("Agent Template - Basic Usage Example")
    print("=" * 60)

    # Setup logging
    setup_logging()

    # Create configuration
    config = AgentConfig.from_dict({
        "agent": {
            "name": "ExampleAgent",
            "version": "1.0.0",
            "description": "Example agent for demonstration"
        },
        "capabilities": {
            "capabilities": ["analysis", "reasoning"],
            "max_tasks": 5,
            "max_concurrent": 2,
            "timeout_seconds": 30,
            "retry_count": 1
        },
        "controllers": {
            "enabled": ["interactive"],
            "default": "interactive"
        },
        "reasoning": {
            "strategy": "react",
            "max_iterations": 5,
            "max_tokens": 1000,
            "temperature": 0.7
        },
        "skills": {
            "enabled": ["analysis", "reasoning"],
            "disabled": []
        },
        "actions": {
            "enabled": ["validate_input", "validate_output"],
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
            "ttl_seconds": 300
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
            "level": "INFO",
            "console": True
        },
        "resources": {
            "limits": {},
            "paths": {}
        },
        "runtime": {
            "environment": "development",
            "debug": True
        }
    })

    # Create the agent
    print("\nCreating agent...")
    agent = Agent(config)
    print(f"Agent created: {agent.agent_id}")
    print(f"Agent state: {agent.state}")

    # Register custom skills
    print("\nRegistering skills...")
    analysis_skill = AnalysisSkill({"model": "gpt-4"})
    reasoning_skill = ReasoningSkill({"max_steps": 3})

    agent.register_skill(analysis_skill)
    agent.register_skill(reasoning_skill)

    print(f"Registered {len(agent._components['skills'])} skills")

    # Run some tasks
    tasks = [
        {
            "task": "Analyze the following code for improvements",
            "code": """
def calculate_average(numbers):
    total = 0
    for n in numbers:
        total += n
    return total / len(numbers)
"""
        },
        {
            "task": "Reason about how to design a web application",
            "requirements": ["User authentication", "Data storage", "API endpoints"]
        },
        {
            "task": "Validate the following data structure",
            "data": {
                "user": {
                    "name": "John Doe",
                    "email": "john@example.com",
                    "age": 30
                }
            }
        }
    ]

    print("\n" + "=" * 60)
    print("Running tasks...")
    print("=" * 60)

    for i, task in enumerate(tasks, 1):
        print(f"\nTask {i}: {task.get('task', 'Unknown')}")
        print("-" * 40)

        try:
            result = agent.run(task)
            print(f"Status: {result.get('status', 'unknown')}")

            if result.get('status') == 'success':
                print(f"Result: {result.get('result', 'No result')}")
            else:
                print(f"Error: {result.get('error', 'Unknown error')}")

        except Exception as e:
            print(f"Error executing task: {e}")

    # Get metrics
    print("\n" + "=" * 60)
    print("Agent Metrics")
    print("=" * 60)

    metrics = agent.get_metrics()
    print(f"Agent ID: {metrics.get('agent_id')}")
    print(f"Name: {metrics.get('name')}")
    print(f"Version: {metrics.get('version')}")
    print(f"State: {metrics.get('state')}")
    print(f"Uptime: {metrics.get('uptime_seconds', 0):.2f} seconds")

    # Get health status
    health = agent.get_health()
    print(f"Health: {health.get('status', 'unknown')}")

    # Shutdown
    print("\n" + "=" * 60)
    print("Shutting down agent...")
    print("=" * 60)

    agent.shutdown()
    print(f"Agent state: {agent.state}")

    print("\nExample completed successfully!")


if __name__ == "__main__":
    main()
