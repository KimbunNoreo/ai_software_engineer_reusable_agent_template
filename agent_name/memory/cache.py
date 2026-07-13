"""Cache memory implementation for fast ephemeral lookups."""

from typing import Any, Dict, Optional

from .working_memory import WorkingMemory


class CacheMemory(WorkingMemory):
    """TTL-backed cache memory built on top of working memory semantics."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize cache memory with a shorter default TTL."""
        config = dict(config or {})
        config.setdefault("ttl_seconds", 60)
        super().__init__(config)

    def store(self, key: str, value: Any, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Store a cache value."""
        return super().store(key, value, metadata)
