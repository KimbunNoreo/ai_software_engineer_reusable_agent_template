"""
State Manager Implementation.

This module provides centralized state management for the agent.
"""

from typing import Dict, Any, Optional
from dataclasses import asdict, is_dataclass
import logging
import json
from pathlib import Path
from datetime import datetime

from .session import SessionState
from .execution_state import ExecutionState


class StateManager:
    """
    State manager for the agent.

    This class manages agent state including session and execution state.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the state manager.

        Args:
            config: State configuration
        """
        if config is not None and is_dataclass(config):
            config = asdict(config)
        self.config = config or {}
        config = self.config
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

        self.session_state = SessionState()
        self.execution_state = ExecutionState()

        # Persistent storage
        self.persistent = config.get("persistent", False)
        self.storage_path = config.get("storage_path", "runtime/state/")

        if self.persistent:
            self._load_state()

        self._logger.info("StateManager initialized")

    def update(self, key: str, value: Any, state_type: str = "session") -> None:
        """
        Update state.

        Args:
            key: State key
            value: State value
            state_type: Type of state (session, execution)
        """
        if state_type == "session":
            self.session_state.update(key, value)
        elif state_type == "execution":
            self.execution_state.update(key, value)

        if self.persistent:
            self._save_state()

    def get(self, key: str, default: Any = None, state_type: str = "session") -> Any:
        """
        Get state value.

        Args:
            key: State key
            default: Default value if key doesn't exist
            state_type: Type of state

        Returns:
            Any: State value or default
        """
        if state_type == "session":
            return self.session_state.get(key, default)
        elif state_type == "execution":
            return self.execution_state.get(key, default)
        return default

    def delete(self, key: str, state_type: str = "session") -> bool:
        """
        Delete state.

        Args:
            key: State key
            state_type: Type of state

        Returns:
            bool: True if deleted successfully
        """
        if state_type == "session":
            result = self.session_state.delete(key)
        elif state_type == "execution":
            result = self.execution_state.delete(key)
        else:
            return False

        if result and self.persistent:
            self._save_state()

        return result

    def clear(self, state_type: Optional[str] = None) -> None:
        """
        Clear state.

        Args:
            state_type: Type of state to clear (or all if None)
        """
        if state_type == "session" or not state_type:
            self.session_state.clear()
        if state_type == "execution" or not state_type:
            self.execution_state.clear()

        if self.persistent:
            self._save_state()

    def snapshot(self) -> Dict[str, Any]:
        """
        Create a state snapshot.

        Returns:
            Dict[str, Any]: State snapshot
        """
        return {
            "timestamp": datetime.now().isoformat(),
            "session": self.session_state.get_all(),
            "execution": self.execution_state.get_all()
        }

    def restore(self, snapshot: Dict[str, Any]) -> bool:
        """
        Restore from a snapshot.

        Args:
            snapshot: State snapshot

        Returns:
            bool: True if restored successfully
        """
        try:
            if "session" in snapshot:
                for key, value in snapshot["session"].items():
                    self.session_state.update(key, value)
            if "execution" in snapshot:
                for key, value in snapshot["execution"].items():
                    self.execution_state.update(key, value)
            return True
        except Exception as e:
            self._logger.error(f"Failed to restore state: {e}")
            return False

    def _save_state(self) -> None:
        """Save state to persistent storage."""
        if not self.persistent:
            return

        try:
            path = Path(self.storage_path)
            path.mkdir(parents=True, exist_ok=True)

            snapshot = self.snapshot()
            with open(path / "state.json", "w") as f:
                json.dump(snapshot, f, indent=2)

            self._logger.debug("State saved")
        except Exception as e:
            self._logger.error(f"Failed to save state: {e}")

    def _load_state(self) -> None:
        """Load state from persistent storage."""
        if not self.persistent:
            return

        try:
            path = Path(self.storage_path) / "state.json"
            if not path.exists():
                return

            with open(path, "r") as f:
                snapshot = json.load(f)

            self.restore(snapshot)
            self._logger.info("State loaded")
        except Exception as e:
            self._logger.error(f"Failed to load state: {e}")
