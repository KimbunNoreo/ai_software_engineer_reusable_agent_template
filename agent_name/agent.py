"""
Main Agent Implementation.

This module contains the core agent class that orchestrates all components.
The agent follows the Single Responsibility Principle by delegating to components.
"""

import logging
import uuid
from dataclasses import asdict
from typing import Optional, Dict, Any, List, Union, Type
from datetime import datetime
from pathlib import Path

from .config import AgentConfig
from .constants import AgentState, ExecutionMode
from .exceptions import (
    AgentException,
    ConfigurationError,
    InitializationError,
    InvalidStateError,
    ExecutionError
)
from .version import __version__

# Import optional components
try:
    from .controllers import BaseController
    from .reasoning import BaseReasoning
    from .skills import BaseSkill
    from .actions import BaseAction
    from .validators import BaseValidator
    from .memory import MemoryManager
    from .state import StateManager
    from .hooks import HookManager
    from .events import EventManager
    from .metrics import MetricsManager
    from .health import HealthChecker
    from .registry import RegistryClient
except ImportError:
    # Components will be loaded dynamically or skipped
    pass

logger = logging.getLogger(__name__)


class BaseAgent:
    """
    Base agent class that provides the foundation for all agents.

    This class implements the core agent functionality and orchestration logic.
    Specialized agents should inherit from this class and override specific methods.
    """

    def __init__(self, config: Union[AgentConfig, Dict[str, Any], str, Path]):
        """
        Initialize the agent.

        Args:
            config: Agent configuration (AgentConfig, dict, YAML path, or str)

        Raises:
            ConfigurationError: If configuration is invalid
            InitializationError: If initialization fails
        """
        self._agent_id = str(uuid.uuid4())
        self._config = self._load_config(config)
        self._state = AgentState.UNINITIALIZED
        self._components: Dict[str, Any] = {}
        self._start_time: Optional[datetime] = None
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

        # Initialize
        self._validate_config()
        self._initialize_components()
        self._state = AgentState.IDLE

        self._logger.info(f"Agent initialized: {self._config.agent.name} v{self._config.agent.version}")

    def _load_config(self, config: Union[AgentConfig, Dict[str, Any], str, Path]) -> AgentConfig:
        """
        Load configuration from various sources.

        Args:
            config: Configuration source

        Returns:
            AgentConfig: Loaded configuration

        Raises:
            ConfigurationError: If configuration loading fails
        """
        try:
            if isinstance(config, AgentConfig):
                return config
            elif isinstance(config, dict):
                return AgentConfig.from_dict(config)
            elif isinstance(config, (str, Path)):
                return AgentConfig.from_yaml(config)
            else:
                raise ConfigurationError(f"Unsupported configuration type: {type(config)}")
        except Exception as e:
            raise ConfigurationError(f"Failed to load configuration: {e}", cause=e)

    def _validate_config(self) -> None:
        """Validate the agent configuration."""
        try:
            self._config.validate()
        except Exception as e:
            raise ConfigurationError(f"Configuration validation failed: {e}", cause=e)

    def _initialize_components(self) -> None:
        """
        Initialize all agent components.

        This method initializes controllers, reasoning, skills, actions,
        validators, memory, state, hooks, events, and metrics.
        """
        try:
            # Initialize core components
            self._initialize_controller()
            self._initialize_reasoning()
            self._initialize_skills()
            self._initialize_actions()
            self._initialize_validators()

            # Initialize optional components
            self._initialize_memory()
            self._initialize_state()
            self._initialize_hooks()
            self._initialize_events()
            self._initialize_metrics()
            self._initialize_health()
            self._initialize_registry()

        except Exception as e:
            raise InitializationError(f"Component initialization failed: {e}", cause=e)

    def _initialize_controller(self) -> None:
        """Initialize the controller."""
        # Placeholder - to be implemented by specialized agents
        self._components["controller"] = None

    def _initialize_reasoning(self) -> None:
        """Initialize the reasoning engine."""
        # Placeholder - to be implemented by specialized agents
        self._components["reasoning"] = None

    def _initialize_skills(self) -> None:
        """Initialize skills."""
        # Placeholder - to be implemented by specialized agents
        self._components["skills"] = {}

    def _initialize_actions(self) -> None:
        """Initialize actions."""
        # Placeholder - to be implemented by specialized agents
        self._components["actions"] = {}

    def _initialize_validators(self) -> None:
        """Initialize validators."""
        # Placeholder - to be implemented by specialized agents
        self._components["validators"] = {}

    def _initialize_memory(self) -> None:
        """Initialize memory manager."""
        if self._config.memory.enabled:
            from .memory import MemoryManager
            self._components["memory"] = MemoryManager(asdict(self._config.memory))

    def _initialize_state(self) -> None:
        """Initialize state manager."""
        if self._config.state.persistent:
            from .state import StateManager
            self._components["state"] = StateManager(asdict(self._config.state))

    def _initialize_hooks(self) -> None:
        """Initialize hook manager."""
        if self._config.hooks.enabled:
            from .hooks import HookManager
            self._components["hooks"] = HookManager(self._config.hooks)

    def _initialize_events(self) -> None:
        """Initialize event manager."""
        if self._config.events.enabled:
            from .events import EventManager
            self._components["events"] = EventManager(self._config.events)

    def _initialize_metrics(self) -> None:
        """Initialize metrics manager."""
        if self._config.metrics.enabled:
            from .metrics import MetricsManager
            self._components["metrics"] = MetricsManager(self._config.metrics)

    def _initialize_health(self) -> None:
        """Initialize health checker."""
        from .health import HealthChecker
        self._components["health"] = HealthChecker()

    def _initialize_registry(self) -> None:
        """Initialize registry client."""
        from .registry import RegistryClient
        self._components["registry"] = RegistryClient()

    def run(self, task: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Run the agent with the given task.

        Args:
            task: Task description or parameters

        Returns:
            Dict[str, Any]: Task execution result

        Raises:
            InvalidStateError: If agent is not in a runnable state
            ExecutionError: If execution fails
        """
        if self._state not in [AgentState.IDLE, AgentState.PAUSED]:
            raise InvalidStateError(
                self._state.value,
                [AgentState.IDLE.value, AgentState.PAUSED.value],
                "run"
            )

        self._state = AgentState.RUNNING
        self._start_time = datetime.now()

        try:
            self._logger.info(f"Starting execution: {task}")

            # Execute before hooks
            self._execute_hooks("before_execute", {"task": task})

            # Process task
            result = self._process_task(task)

            # Execute after hooks
            self._execute_hooks("after_execute", {"task": task, "result": result})

            self._state = AgentState.COMPLETED
            self._logger.info(f"Execution completed: {result}")

            return result

        except Exception as e:
            self._state = AgentState.ERROR
            self._logger.error(f"Execution failed: {e}")

            # Execute error hooks
            self._execute_hooks("on_error", {"task": task, "error": e})

            if isinstance(e, AgentException):
                raise
            raise ExecutionError(f"Execution failed: {e}", cause=e)

        finally:
            self._state = AgentState.IDLE

    def _process_task(self, task: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process the task using the agent's reasoning and capabilities.

        Args:
            task: Task description or parameters

        Returns:
            Dict[str, Any]: Processed result
        """
        # This is the core orchestration method
        # Specialized agents should override this with their logic

        # Step 1: Validate input
        validated_input = self._validate_input(task)

        # Step 2: Reason about the task
        plan = self._reason(validated_input)

        # Step 3: Execute the plan
        result = self._execute_plan(plan)

        # Step 4: Validate output
        validated_output = self._validate_output(result)

        return validated_output

    def _validate_input(self, task: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Validate the task input."""
        # Placeholder - to be implemented by specialized agents
        if isinstance(task, str):
            return {"task": task}
        return task

    def _reason(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Reason about the task and create a plan."""
        # Placeholder - to be implemented by specialized agents
        return {"task": task, "plan": []}

    def _execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the plan."""
        # Placeholder - to be implemented by specialized agents
        return {"status": "success", "result": "Task completed"}

    def _validate_output(self, output: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the output."""
        # Placeholder - to be implemented by specialized agents
        return output

    def _execute_hooks(self, hook_type: str, context: Dict[str, Any]) -> None:
        """Execute hooks of a specific type."""
        if "hooks" in self._components:
            hook_manager = self._components["hooks"]
            if hasattr(hook_manager, "execute"):
                hook_manager.execute(hook_type, context)

    def pause(self) -> None:
        """Pause the agent's execution."""
        if self._state == AgentState.RUNNING:
            self._state = AgentState.PAUSED
            self._logger.info("Agent paused")
        else:
            self._logger.warning(f"Cannot pause agent in state: {self._state}")

    def resume(self) -> None:
        """Resume the agent's execution."""
        if self._state == AgentState.PAUSED:
            self._state = AgentState.RUNNING
            self._logger.info("Agent resumed")
        else:
            self._logger.warning(f"Cannot resume agent in state: {self._state}")

    def shutdown(self) -> None:
        """Shutdown the agent gracefully."""
        self._state = AgentState.SHUTTING_DOWN
        self._logger.info("Shutting down agent...")

        # Cleanup components
        for name, component in self._components.items():
            if hasattr(component, "shutdown"):
                try:
                    component.shutdown()
                except Exception as e:
                    self._logger.error(f"Error shutting down {name}: {e}")

        self._state = AgentState.TERMINATED
        self._logger.info("Agent shutdown complete")

    def get_state(self) -> str:
        """Get the current agent state."""
        return self._state.value

    def get_metrics(self) -> Dict[str, Any]:
        """Get agent metrics."""
        metrics = {
            "agent_id": self._agent_id,
            "name": self._config.agent.name,
            "version": self._config.agent.version,
            "state": self._state.value,
            "start_time": self._start_time.isoformat() if self._start_time else None,
            "uptime_seconds": (
                (datetime.now() - self._start_time).total_seconds()
                if self._start_time else 0
            )
        }

        # Add component metrics
        if "metrics" in self._components:
            metrics["component_metrics"] = self._components["metrics"].get_metrics()

        if "health" in self._components:
            metrics["health"] = self._components["health"].get_status()

        return metrics

    def get_health(self) -> Dict[str, Any]:
        """Get agent health status."""
        if "health" in self._components:
            return self._components["health"].get_status()
        return {"status": "unknown", "timestamp": datetime.now().isoformat()}

    def register_skill(self, skill) -> None:
        """Register a skill with the agent."""
        if "skills" in self._components:
            self._components["skills"][skill.name] = skill

    def register_action(self, action) -> None:
        """Register an action with the agent."""
        if "actions" in self._components:
            self._components["actions"][action.name] = action

    @property
    def agent_id(self) -> str:
        """Get the agent's unique identifier."""
        return self._agent_id

    @property
    def config(self) -> AgentConfig:
        """Get the agent's configuration."""
        return self._config

    @property
    def state(self) -> AgentState:
        """Get the current agent state."""
        return self._state


class Agent(BaseAgent):
    """
    Main agent class for the template.

    This is the primary agent class that should be used by most users.
    It extends BaseAgent with default implementations.
    """

    def __init__(self, config: Union[AgentConfig, Dict[str, Any], str, Path]):
        """
        Initialize the agent.

        Args:
            config: Agent configuration
        """
        super().__init__(config)

    def _initialize_controller(self) -> None:
        """Initialize the controller with default implementation."""
        from .controllers import InteractiveController
        self._components["controller"] = InteractiveController(
            self._config.controllers.configs.get("interactive", {})
        )

    def _initialize_reasoning(self) -> None:
        """Initialize the reasoning engine with default implementation."""
        from .reasoning import ReactReasoning
        self._components["reasoning"] = ReactReasoning(asdict(self._config.reasoning))

    def _initialize_skills(self) -> None:
        """Initialize default skills."""
        from .skills import AnalysisSkill, ReasoningSkill
        self._components["skills"] = {
            "analysis": AnalysisSkill(self._config.skills.configs.get("analysis_skill", {})),
            "reasoning": ReasoningSkill(self._config.skills.configs.get("reasoning_skill", {}))
        }

    def _initialize_actions(self) -> None:
        """Initialize default actions."""
        from .actions import (
            ValidateInputAction,
            ValidateOutputAction,
            ExecuteSkillAction
        )
        self._components["actions"] = {
            "validate_input": ValidateInputAction(
                self._config.actions.configs.get("validate_input", {})
            ),
            "validate_output": ValidateOutputAction(
                self._config.actions.configs.get("validate_output", {})
            ),
            "execute_skill": ExecuteSkillAction(
                self._config.actions.configs.get("execute_skill", {})
            )
        }

    def _initialize_validators(self) -> None:
        """Initialize default validators."""
        from .validators import InputValidator, OutputValidator
        self._components["validators"] = {
            "input": InputValidator(
                self._config.validators.configs.get("input_validator", {})
            ),
            "output": OutputValidator(
                self._config.validators.configs.get("output_validator", {})
            )
        }

    def _process_task(self, task: Union[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process the task using the default implementation.

        This implementation uses the React (Reason + Act) pattern.
        """
        # Step 1: Validate input
        validated_task = self._validate_input(task)
        validated_input = self._components["validators"]["input"].validate(validated_task)

        # Step 2: Reason about the task
        reasoning_result = self._components["reasoning"].reason(validated_input)

        # Step 3: Execute the plan
        result = {}
        for step in reasoning_result.get("steps", []):
            skill_name = step.get("skill")
            if skill_name in self._components["skills"]:
                skill_result = self._components["skills"][skill_name].execute(step.get("parameters", {}))
                result[skill_name] = skill_result

        # Step 4: Validate output
        validated_output = self._components["validators"]["output"].validate(result)

        return {
            "status": "success",
            "result": validated_output,
            "reasoning": reasoning_result
        }
