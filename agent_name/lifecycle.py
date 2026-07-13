"""
Agent Lifecycle Management.

This module provides lifecycle management for the agent,
handling state transitions and lifecycle events.
"""

from typing import Dict, Any, Optional, Callable, List
from enum import Enum
import logging
import time
from datetime import datetime

from .constants import AgentState
from .exceptions import InvalidStateError, StateError


class LifecycleEvent(Enum):
    """Lifecycle events."""
    BEFORE_INIT = "before_init"
    AFTER_INIT = "after_init"
    BEFORE_START = "before_start"
    AFTER_START = "after_start"
    BEFORE_PAUSE = "before_pause"
    AFTER_PAUSE = "after_pause"
    BEFORE_RESUME = "before_resume"
    AFTER_RESUME = "after_resume"
    BEFORE_STOP = "before_stop"
    AFTER_STOP = "after_stop"
    BEFORE_SHUTDOWN = "before_shutdown"
    AFTER_SHUTDOWN = "after_shutdown"
    BEFORE_ERROR = "before_error"
    AFTER_ERROR = "after_error"


class LifecycleManager:
    """
    Manages agent lifecycle states and transitions.

    This class handles state transitions, lifecycle hooks,
    and ensures valid state changes.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the lifecycle manager.

        Args:
            config: Lifecycle configuration
        """
        self.config = config or {}
        self._state = AgentState.UNINITIALIZED
        self._start_time: Optional[datetime] = None
        self._end_time: Optional[datetime] = None
        self._event_handlers: Dict[LifecycleEvent, List[Callable]] = {}
        self._state_history: List[Dict[str, Any]] = []
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

        # Define valid transitions
        self._valid_transitions = {
            AgentState.UNINITIALIZED: [AgentState.INITIALIZING],
            AgentState.INITIALIZING: [AgentState.IDLE, AgentState.ERROR],
            AgentState.IDLE: [AgentState.RUNNING, AgentState.SHUTTING_DOWN, AgentState.TERMINATED],
            AgentState.RUNNING: [AgentState.PAUSED, AgentState.COMPLETED, AgentState.ERROR, AgentState.SHUTTING_DOWN],
            AgentState.PAUSED: [AgentState.RUNNING, AgentState.SHUTTING_DOWN, AgentState.TERMINATED],
            AgentState.COMPLETED: [AgentState.IDLE, AgentState.SHUTTING_DOWN, AgentState.TERMINATED],
            AgentState.ERROR: [AgentState.IDLE, AgentState.SHUTTING_DOWN, AgentState.TERMINATED],
            AgentState.SHUTTING_DOWN: [AgentState.TERMINATED],
            AgentState.TERMINATED: []
        }

    def initialize(self) -> None:
        """Initialize the lifecycle manager."""
        self._transition_to(AgentState.INITIALIZING)
        self._trigger_event(LifecycleEvent.BEFORE_INIT)
        self._state = AgentState.IDLE
        self._start_time = datetime.now()
        self._trigger_event(LifecycleEvent.AFTER_INIT)
        self._log_state_change("Initialized")

    def start(self) -> None:
        """Start the agent lifecycle."""
        self._validate_state([AgentState.IDLE, AgentState.PAUSED])
        self._trigger_event(LifecycleEvent.BEFORE_START)
        self._transition_to(AgentState.RUNNING)
        self._trigger_event(LifecycleEvent.AFTER_START)
        self._log_state_change("Started")

    def pause(self) -> None:
        """Pause the agent lifecycle."""
        self._validate_state([AgentState.RUNNING])
        self._trigger_event(LifecycleEvent.BEFORE_PAUSE)
        self._transition_to(AgentState.PAUSED)
        self._trigger_event(LifecycleEvent.AFTER_PAUSE)
        self._log_state_change("Paused")

    def resume(self) -> None:
        """Resume the agent lifecycle."""
        self._validate_state([AgentState.PAUSED])
        self._trigger_event(LifecycleEvent.BEFORE_RESUME)
        self._transition_to(AgentState.RUNNING)
        self._trigger_event(LifecycleEvent.AFTER_RESUME)
        self._log_state_change("Resumed")

    def complete(self) -> None:
        """Mark the agent as completed."""
        self._validate_state([AgentState.RUNNING])
        self._transition_to(AgentState.COMPLETED)
        self._end_time = datetime.now()
        self._log_state_change("Completed")

    def stop(self) -> None:
        """Stop the agent lifecycle."""
        self._validate_state([AgentState.RUNNING, AgentState.PAUSED, AgentState.IDLE])
        self._trigger_event(LifecycleEvent.BEFORE_STOP)
        self._transition_to(AgentState.COMPLETED)
        self._trigger_event(LifecycleEvent.AFTER_STOP)
        self._end_time = datetime.now()
        self._log_state_change("Stopped")

    def error(self, error: Exception) -> None:
        """
        Handle an error in the lifecycle.

        Args:
            error: The error that occurred
        """
        self._trigger_event(LifecycleEvent.BEFORE_ERROR, {"error": error})
        self._transition_to(AgentState.ERROR)
        self._trigger_event(LifecycleEvent.AFTER_ERROR, {"error": error})
        self._logger.error(f"Lifecycle error: {error}")
        self._log_state_change("Error", {"error": str(error)})

    def shutdown(self) -> None:
        """Shutdown the lifecycle."""
        self._trigger_event(LifecycleEvent.BEFORE_SHUTDOWN)
        self._transition_to(AgentState.SHUTTING_DOWN)
        self._transition_to(AgentState.TERMINATED)
        self._trigger_event(LifecycleEvent.AFTER_SHUTDOWN)
        self._end_time = datetime.now()
        self._log_state_change("Shutdown")

    def register_event_handler(self, event: LifecycleEvent, handler: Callable) -> None:
        """
        Register a handler for a lifecycle event.

        Args:
            event: The lifecycle event
            handler: The handler function
        """
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)

    def unregister_event_handler(self, event: LifecycleEvent, handler: Callable) -> None:
        """
        Unregister a handler for a lifecycle event.

        Args:
            event: The lifecycle event
            handler: The handler function to remove
        """
        if event in self._event_handlers:
            self._event_handlers[event] = [
                h for h in self._event_handlers[event] if h != handler
            ]

    def get_state(self) -> AgentState:
        """
        Get the current state.

        Returns:
            AgentState: Current state
        """
        return self._state

    def get_state_history(self) -> List[Dict[str, Any]]:
        """
        Get the state history.

        Returns:
            List[Dict[str, Any]]: State history
        """
        return self._state_history

    def get_uptime(self) -> float:
        """
        Get the uptime in seconds.

        Returns:
            float: Uptime in seconds
        """
        if self._start_time:
            return (datetime.now() - self._start_time).total_seconds()
        return 0.0

    def _transition_to(self, new_state: AgentState) -> None:
        """
        Transition to a new state.

        Args:
            new_state: The new state

        Raises:
            InvalidStateError: If transition is invalid
        """
        if self._state == new_state:
            return

        if self._state not in self._valid_transitions:
            raise InvalidStateError(
                self._state.value,
                list(self._valid_transitions.keys()),
                "state_transition"
            )

        if new_state not in self._valid_transitions.get(self._state, []):
            raise InvalidStateError(
                self._state.value,
                [s.value for s in self._valid_transitions.get(self._state, [])],
                f"transition_to_{new_state.value}"
            )

        old_state = self._state
        self._state = new_state
        self._state_history.append({
            "from": old_state.value,
            "to": new_state.value,
            "timestamp": datetime.now().isoformat()
        })

    def _validate_state(self, allowed_states: List[AgentState]) -> None:
        """
        Validate that the current state is in the allowed list.

        Args:
            allowed_states: List of allowed states

        Raises:
            InvalidStateError: If current state is not allowed
        """
        if self._state not in allowed_states:
            raise InvalidStateError(
                self._state.value,
                [s.value for s in allowed_states],
                "validate_state"
            )

    def _trigger_event(self, event: LifecycleEvent, data: Optional[Dict[str, Any]] = None) -> None:
        """
        Trigger a lifecycle event.

        Args:
            event: The event to trigger
            data: Additional event data
        """
        if event in self._event_handlers:
            for handler in self._event_handlers[event]:
                try:
                    handler(data or {})
                except Exception as e:
                    self._logger.error(f"Error in lifecycle event handler: {e}")

    def _log_state_change(self, action: str, details: Optional[Dict[str, Any]] = None) -> None:
        """
        Log a state change.

        Args:
            action: The action that caused the change
            details: Additional details
        """
        log_data = {
            "action": action,
            "state": self._state.value,
            "timestamp": datetime.now().isoformat()
        }
        if details:
            log_data.update(details)

        self._logger.info(f"Lifecycle state change: {log_data}")


class LifecycleAware:
    """
    Mixin for classes that need lifecycle awareness.

    This mixin provides lifecycle management capabilities to any class.
    """

    def __init__(self, *args, **kwargs):
        self._lifecycle_manager = LifecycleManager()
        super().__init__(*args, **kwargs)

    @property
    def lifecycle(self) -> LifecycleManager:
        """Get the lifecycle manager."""
        return self._lifecycle_manager

    def initialize(self) -> None:
        """Initialize the lifecycle."""
        self._lifecycle_manager.initialize()

    def start(self) -> None:
        """Start the lifecycle."""
        self._lifecycle_manager.start()

    def pause(self) -> None:
        """Pause the lifecycle."""
        self._lifecycle_manager.pause()

    def resume(self) -> None:
        """Resume the lifecycle."""
        self._lifecycle_manager.resume()

    def complete(self) -> None:
        """Complete the lifecycle."""
        self._lifecycle_manager.complete()

    def stop(self) -> None:
        """Stop the lifecycle."""
        self._lifecycle_manager.stop()

    def error(self, error: Exception) -> None:
        """Handle an error in the lifecycle."""
        self._lifecycle_manager.error(error)

    def shutdown(self) -> None:
        """Shutdown the lifecycle."""
        self._lifecycle_manager.shutdown()

    def get_state(self) -> AgentState:
        """Get the current lifecycle state."""
        return self._lifecycle_manager.get_state()
