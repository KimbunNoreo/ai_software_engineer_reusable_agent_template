"""Session state container for agent runs."""

from typing import Any, Dict


class SessionState:
    """Mutable key-value state scoped to an agent session."""

    def __init__(self) -> None:
        """Create an empty session state."""
        self._data: Dict[str, Any] = {}

    def update(self, key: str, value: Any) -> None:
        """Set a session state value."""
        self._data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Get a session state value."""
        return self._data.get(key, default)

    def delete(self, key: str) -> bool:
        """Delete a session state value if it exists."""
        return self._data.pop(key, None) is not None

    def clear(self) -> None:
        """Remove all session values."""
        self._data.clear()

    def get_all(self) -> Dict[str, Any]:
        """Return a copy of all session values."""
        return dict(self._data)
