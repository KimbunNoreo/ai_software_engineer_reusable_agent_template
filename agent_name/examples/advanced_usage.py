#!/usr/bin/env python3
"""
Advanced Usage Example for the Agent Template.

This example demonstrates advanced features including:
- Custom hooks
- Custom reasoning
- Custom skills and actions
- Event handling
- State management
"""

import sys
import logging
from pathlib import Path
from typing import Dict, Any
import time

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_name import Agent, AgentConfig
from agent_name.hooks import BaseHook, before_execute, after_execute, on_error
from agent_name.reasoning import BaseReasoning
from agent_name.skills import BaseSkill
from agent_name.actions import BaseAction
from agent_name.events import EventManager


def setup_logging():
    """Set up logging configuration."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


# ============================================================================
# Custom Hooks
# ============================================================================

class TimingHook(BaseHook):
    """Hook for timing task execution."""

    def __init__(self):
        self.start_time = None
        self.execution_times = []

    @before_execute
    def before_execute(self, context):
        """Record start time before execution."""
        self.start_time = time.time()
        print(f"Starting task: {context.get('task', 'Unknown')}")

    @after_execute
    def after_execute(self, context, result):
        """Record end time after execution."""
        if self.start_time:
            elapsed = time.time() - self.start_time
            self.execution_times.append(elapsed)
            print(f"Task completed in {elapsed:.2f} seconds")

    @on_error
    def on_error(self, context, error):
        """Handle errors."""
        print(f"Task failed with error: {error}")


class LoggingHook(BaseHook):
    """Hook for logging all executions."""

    def __init__(self, logger):
        self.logger = logger

    @before_execute
    def before_execute(self, context):
        self.logger.info(f"Executing: {context.get('task', 'Unknown')}")

    @after_execute
    def after_execute(self, context, result):
        self.logger.info(f"Completed: {result.get('status', 'unknown')}")

    @on_error
    def on_error(self, context, error):
        self.logger.error(f"Error: {error}")


# ============================================================================
# Custom Reasoning
# ============================================================================

class CustomReasoning(BaseReasoning):
    """Custom reasoning engine."""

    def __init__(self, config):
        super().__init__(config)
        self.strategy = config.get("strategy", "custom")

    def reason(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Custom reasoning logic."""
        print(f"Using custom reasoning with strategy: {self.strategy}")

        # Custom reasoning steps
        steps = self._generate_custom_steps(task)

        return {
            "strategy": self.strategy,
            "steps": steps,
            "analysis": self._analyze_task(task),
            "plan": self._create_plan(task)
        }

    def _generate_custom_steps(self, task):
        """Generate custom steps."""
        return [
            {"id": 1, "description": "Step 1: Analyze requirements"},
            {"id": 2, "description": "Step 2: Design solution"},
            {"id": 3, "description": "Step 3: Implement"},
            {"id": 4, "description": "Step 4: Test and validate"}
        ]

    def _analyze_task(self, task):
        """Analyze the task."""
        return {
            "complexity": "medium",
            "estimated_time": "2 hours",
            "dependencies": []
        }

    def _create_plan(self, task):
        """Create an execution plan."""
        return {
            "phases": [
                {"name": "Analysis", "duration": "30min"},
                {"name": "Design", "duration": "45min"},
                {"name": "Implementation", "duration": "30min"},
                {"name": "Testing", "duration": "15min"}
            ]
        }


# ============================================================================
# Custom Skill
# ============================================================================

class CustomAnalysisSkill(BaseSkill):
    """Custom analysis skill."""

    def __init__(self, config=None):
        super().__init__(config)
        self.analysis_type = config.get("analysis_type", "basic")

    def execute(self, parameters):
        """Execute the custom analysis."""
        print(f"Executing custom analysis: {self.analysis_type}")

        data = parameters.get("data", {})
        options = parameters.get("options", {})

        # Perform custom analysis
        result = self._analyze_data(data, options)

        return {
            "status": "success",
            "type": self.analysis_type,
            "result": result,
            "metadata": {
                "analyzed_fields": len(data),
                "options": options
            }
        }

    def _analyze_data(self, data, options):
        """Analyze the data."""
        # Custom analysis logic
        return {
            "summary": "Data analyzed successfully",
            "insights": [
                "Insight 1: Data is valid",
                "Insight 2: Patterns identified",
                "Insight 3: Recommendations available"
            ],
            "metrics": {
                "data_points": len(data),
                "quality_score": 85.5,
                "confidence": 0.92
            }
        }


# ============================================================================
# Custom Action
# ============================================================================

class CustomAction(BaseAction):
    """Custom action."""

    def __init__(self, config=None):
        super().__init__(config)
        self.action_type = config.get("action_type", "default")

    def execute(self, parameters):
        """Execute the custom action."""
        print(f"Executing custom action: {self.action_type}")

        data = parameters.get("data", {})
        action_params = parameters.get("params", {})

        # Perform custom action
        result = self._perform_action(data, action_params)

        return {
            "status": "success",
            "action": self.action_type,
            "result": result,
            "metadata": {
                "action_type": self.action_type,
                "parameters": action_params
            }
        }

    def _perform_action(self, data, params):
        """Perform the custom action."""
        # Custom action logic
        return {
            "processed": True,
            "transformations": 3,
            "output": data
        }


# ============================================================================
# Main Example
# ============================================================================

def main():
    """Run the advanced example."""
    print("=" * 60)
    print("Agent Template - Advanced Usage Example")
    print("=" * 60)

    # Setup logging
    setup_logging()
    logger = logging.getLogger("advanced_example")

    # Create configuration
    config = AgentConfig.from_dict({
        "agent": {
            "name": "AdvancedAgent",
            "version": "1.0.0",
            "description": "Advanced agent with custom components"
        },
        "capabilities": {
            "capabilities": ["custom_analysis", "custom_reasoning"],
            "max_tasks": 10,
            "max_concurrent": 3,
            "timeout_seconds": 60,
            "retry_count": 2
        },
        "controllers": {
            "enabled": ["interactive"],
            "default": "interactive"
        },
        "reasoning": {
            "strategy": "custom",
            "max_iterations": 10,
            "max_tokens": 2000,
            "temperature": 0.5,
            "config": {
                "strategy": "advanced"
            }
        },
        "skills": {
            "enabled": ["custom_analysis", "reasoning"],
            "disabled": []
        },
        "actions": {
            "enabled": ["custom_action", "validate_input", "validate_output"],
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
            "max_entries": 500,
            "ttl_seconds": 600
        },
        "state": {
            "persistent": True,
            "storage_path": "runtime/state/",
            "snapshot_interval": 5
        },
        "hooks": {
            "enabled": ["timing", "logging"],
            "configs": {
                "timing": {},
                "logging": {}
            }
        },
        "events": {
            "enabled": True,
            "publish_to": ["console"],
            "subscribe_to": ["agent_events"]
        },
        "metrics": {
            "enabled": True,
            "collect_interval": 30,
            "export_to": "metrics/advanced.json"
        },
        "logging": {
            "level": "DEBUG",
            "console": True,
            "file": "logs/advanced.log"
        },
        "resources": {
            "limits": {
                "max_memory_mb": 2048,
                "max_cpu_percent": 90
            },
            "paths": {}
        },
        "runtime": {
            "environment": "development",
            "debug": True,
            "profiling": True
        }
    })

    # Create the agent
    print("\nCreating agent...")
    agent = Agent(config)

    # Override reasoning with custom implementation
    agent._components["reasoning"] = CustomReasoning(config.reasoning.config)

    # Register custom skill
    agent.register_skill(CustomAnalysisSkill({"analysis_type": "advanced"}))

    # Register custom action
    custom_action = CustomAction({"action_type": "transform"})
    agent.register_action(custom_action)

    # Add hooks
    timing_hook = TimingHook()
    logging_hook = LoggingHook(logger)

    if "hooks" in agent._components:
        agent._components["hooks"].register(timing_hook)
        agent._components["hooks"].register(logging_hook)

    print(f"Agent created: {agent.agent_id}")

    # Run complex tasks
    tasks = [
        {
            "task": "Perform advanced analysis on the dataset",
            "data": {
                "users": [
                    {"id": 1, "name": "Alice", "active": True},
                    {"id": 2, "name": "Bob", "active": False},
                    {"id": 3, "name": "Charlie", "active": True}
                ],
                "metrics": {
                    "total": 3,
                    "active": 2,
                    "inactive": 1
                }
            },
            "options": {
                "detailed": True,
                "include_recommendations": True
            }
        },
        {
            "task": "Reason about system architecture",
            "requirements": [
                "Scalability",
                "Security",
                "Performance",
                "Maintainability"
            ],
            "constraints": [
                "Budget: $100k",
                "Timeline: 6 months",
                "Team: 5 developers"
            ]
        },
        {
            "task": "Transform data using custom action",
            "data": {
                "raw_data": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
            },
            "params": {
                "transform_type": "normalize",
                "scale": [0, 1]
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

                # Print detailed result for analysis tasks
                if "analysis" in task.get("task", "").lower():
                    if "result" in result and "insights" in result["result"]:
                        print("\nInsights:")
                        for insight in result["result"]["insights"]:
                            print(f"  - {insight}")

            else:
                print(f"Error: {result.get('error', 'Unknown error')}")

        except Exception as e:
            print(f"Error executing task: {e}")

    # Get advanced metrics
    print("\n" + "=" * 60)
    print("Agent Metrics")
    print("=" * 60)

    metrics = agent.get_metrics()
    for key, value in metrics.items():
        if not key.startswith("_"):
            print(f"{key}: {value}")

    # Get execution times from timing hook
    print(f"\nExecution times: {timing_hook.execution_times}")

    # Save state snapshot
    if "state" in agent._components:
        snapshot = agent._components["state"].snapshot()
        print(f"\nState snapshot created at: {snapshot['timestamp']}")

    # Shutdown
    print("\n" + "=" * 60)
    print("Shutting down agent...")
    print("=" * 60)

    agent.shutdown()
    print(f"Agent state: {agent.state}")

    print("\nAdvanced example completed successfully!")


if __name__ == "__main__":
    main()
