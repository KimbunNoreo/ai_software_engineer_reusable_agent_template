"""Event bus primitives for template agents."""

from typing import Any, Callable, Dict, List

EventHandler = Callable[[Dict[str, Any]], None]


class EventManager:
    """Small in-process publish/subscribe event manager."""

    def __init__(self, config: Any = None) -> None:
        """Initialize the event manager."""
        self.config = config
        self._subscribers: Dict[str, List[EventHandler]] = {}

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        """Subscribe a handler to an event."""
        self._subscribers.setdefault(event_name, []).append(handler)

    def publish(self, event_name: str, payload: Dict[str, Any]) -> None:
        """Publish an event payload to subscribers."""
        for handler in self._subscribers.get(event_name, []):
            handler(payload)

    def shutdown(self) -> None:
        """Remove subscribers during shutdown."""
        self._subscribers.clear()

__all__ = ["EventHandler", "EventManager"]
