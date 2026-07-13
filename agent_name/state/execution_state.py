"""Execution state container for a single task lifecycle."""

from typing import Any, Dict


class ExecutionState:
    """Mutable key-value state scoped to task execution."""

    def __init__(self) -> None:
        """Create an empty execution state."""
        self._data: Dict[str, Any] = {}

    def update(self, key: str, value: Any) -> None:
        """Set an execution state value."""
        self._data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Get an execution state value."""
        return self._data.get(key, default)

    def delete(self, key: str) -> bool:
        """Delete an execution state value if it exists."""
        return self._data.pop(key, None) is not None

    def clear(self) -> None:
        """Remove all execution values."""
        self._data.clear()

    def get_all(self) -> Dict[str, Any]:
        """Return a copy of all execution values."""
        return dict(self._data)
