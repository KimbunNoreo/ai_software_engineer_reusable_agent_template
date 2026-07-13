"""Metrics collection primitives for template agents."""

from datetime import datetime
from typing import Any, Dict


class MetricsManager:
    """In-memory metrics collector used by the base agent template."""

    def __init__(self, config: Any = None) -> None:
        """Initialize the metrics manager."""
        self.config = config
        self._counters: Dict[str, float] = {}
        self.started_at = datetime.now()

    def increment(self, name: str, amount: float = 1.0) -> None:
        """Increment a named metric."""
        self._counters[name] = self._counters.get(name, 0.0) + amount

    def get_metrics(self) -> Dict[str, Any]:
        """Return collected metrics."""
        return {"started_at": self.started_at.isoformat(), "counters": dict(self._counters)}

    def shutdown(self) -> None:
        """Clear counters during shutdown."""
        self._counters.clear()

__all__ = ["MetricsManager"]
