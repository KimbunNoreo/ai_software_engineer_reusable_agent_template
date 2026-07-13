"""
Agent configuration management.

This module handles loading, validating, and accessing agent configuration.
Configuration is loaded from agent.yaml as the single source of truth.
"""

import os
import json
try:
    import yaml  # type: ignore[import-untyped]
except ModuleNotFoundError:  # pragma: no cover - exercised when PyYAML is absent
    yaml = None
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field
from pathlib import Path
import logging

from .constants import ExecutionMode, ReasoningStrategy
from .version import __version__

logger = logging.getLogger(__name__)


@dataclass
class AgentMetadata:
    """Agent metadata configuration."""
    name: str
    version: str = __version__
    description: str = ""
    author: str = ""
    email: str = ""
    repository: str = ""
    license: str = ""


@dataclass
class AgentCapabilities:
    """Agent capabilities configuration."""
    capabilities: List[str] = field(default_factory=list)
    max_tasks: int = 100
    max_concurrent: int = 10
    timeout_seconds: int = 30
    retry_count: int = 3


@dataclass
class AgentPermissions:
    """Agent permissions configuration."""
    allowed_actions: List[str] = field(default_factory=list)
    allowed_skills: List[str] = field(default_factory=list)
    allowed_resources: List[str] = field(default_factory=list)
    require_confirmation: bool = False
    restricted_actions: List[str] = field(default_factory=list)


@dataclass
class AgentControllers:
    """Agent controllers configuration."""
    enabled: List[str] = field(default_factory=lambda: ["interactive"])
    default: str = "interactive"
    configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class AgentReasoning:
    """Agent reasoning configuration."""
    strategy: ReasoningStrategy = ReasoningStrategy.REACT
    max_iterations: int = 10
    max_tokens: int = 4096
    temperature: float = 0.7
    model: str = "gpt-4"
    provider: str = "openai"
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentSkills:
    """Agent skills configuration."""
    enabled: List[str] = field(default_factory=list)
    disabled: List[str] = field(default_factory=list)
    configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class AgentActions:
    """Agent actions configuration."""
    enabled: List[str] = field(default_factory=list)
    disabled: List[str] = field(default_factory=list)
    configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class AgentValidators:
    """Agent validators configuration."""
    enabled: List[str] = field(default_factory=list)
    strict_mode: bool = True
    configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class AgentPrompts:
    """Agent prompts configuration."""
    system_prompt: str = "prompts/system_prompt.txt"
    task_prompt: str = "prompts/task_prompt.txt"
    templates: Dict[str, str] = field(default_factory=dict)
    variables: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentMemory:
    """Agent memory configuration."""
    enabled: bool = True
    max_entries: int = 10000
    ttl_seconds: int = 3600
    persistent: bool = False
    storage_path: Optional[str] = None


@dataclass
class AgentState:
    """Agent state configuration."""
    persistent: bool = False
    storage_path: Optional[str] = None
    snapshot_interval: int = 10


@dataclass
class AgentHooks:
    """Agent hooks configuration."""
    enabled: List[str] = field(default_factory=list)
    configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class AgentEvents:
    """Agent events configuration."""
    enabled: bool = True
    publish_to: List[str] = field(default_factory=list)
    subscribe_to: List[str] = field(default_factory=list)


@dataclass
class AgentMetrics:
    """Agent metrics configuration."""
    enabled: bool = True
    collect_interval: int = 60
    export_to: Optional[str] = None
    configs: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class AgentLogging:
    """Agent logging configuration."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: Optional[str] = None
    console: bool = True


@dataclass
class AgentResources:
    """Agent resources configuration."""
    limits: Dict[str, int] = field(default_factory=dict)
    paths: Dict[str, str] = field(default_factory=dict)


@dataclass
class AgentRuntime:
    """Agent runtime configuration."""
    environment: str = "development"
    debug: bool = False
    profiling: bool = False
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentConfig:
    """
    Complete agent configuration.

    This is the main configuration class that holds all configuration sections.
    Loaded from agent.yaml with environment variable overrides.
    """

    agent: AgentMetadata
    capabilities: AgentCapabilities
    permissions: AgentPermissions
    controllers: AgentControllers
    reasoning: AgentReasoning
    skills: AgentSkills
    actions: AgentActions
    validators: AgentValidators
    prompts: AgentPrompts
    memory: AgentMemory
    state: AgentState
    hooks: AgentHooks
    events: AgentEvents
    metrics: AgentMetrics
    logging: AgentLogging
    resources: AgentResources
    runtime: AgentRuntime

    # Additional arbitrary configuration
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_yaml(cls, path: Union[str, Path]) -> "AgentConfig":
        """
        Load configuration from a YAML file.

        Args:
            path: Path to the YAML configuration file

        Returns:
            AgentConfig: Loaded configuration

        Raises:
            FileNotFoundError: If the configuration file doesn't exist
            yaml.YAMLError: If the YAML is malformed
            ValueError: If the configuration is invalid
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")

        with open(path, 'r', encoding='utf-8') as f:
             if yaml is not None:
                data = yaml.safe_load(f)
             else:
                data = json.load(f)

        if not data:
            raise ValueError(f"Empty configuration file: {path}")

        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentConfig":
        """
        Create configuration from a dictionary.

        Args:
            data: Configuration dictionary

        Returns:
            AgentConfig: Configuration object

        Raises:
            ValueError: If the configuration is invalid
        """
        try:
            return cls(
                agent=AgentMetadata(**data.get("agent", {})),
                capabilities=AgentCapabilities(**data.get("capabilities", {})),
                permissions=AgentPermissions(**data.get("permissions", {})),
                controllers=AgentControllers(**data.get("controllers", {})),
                reasoning=AgentReasoning(**{**data.get("reasoning", {}), "strategy": ReasoningStrategy(data.get("reasoning", {}).get("strategy", ReasoningStrategy.REACT))}),
                skills=AgentSkills(**data.get("skills", {})),
                actions=AgentActions(**data.get("actions", {})),
                validators=AgentValidators(**data.get("validators", {})),
                prompts=AgentPrompts(**data.get("prompts", {})),
                memory=AgentMemory(**data.get("memory", {})),
                state=AgentState(**data.get("state", {})),
                hooks=AgentHooks(**data.get("hooks", {})),
                events=AgentEvents(**data.get("events", {})),
                metrics=AgentMetrics(**data.get("metrics", {})),
                logging=AgentLogging(**data.get("logging", {})),
                resources=AgentResources(**data.get("resources", {})),
                runtime=AgentRuntime(**data.get("runtime", {})),
                extra=data.get("extra", {})
            )
        except TypeError as e:
            raise ValueError(f"Invalid configuration structure: {e}")

    @classmethod
    def from_env(cls) -> "AgentConfig":
        """
        Load configuration from environment variables.

        Environment variables should be prefixed with "AGENT_" and use
        underscore syntax. Example: AGENT_AGENT_NAME=MyAgent

        Returns:
            AgentConfig: Configuration from environment
        """
        data = {}
        for key, value in os.environ.items():
            if key.startswith("AGENT_"):
                # Parse nested keys
                parts = key[6:].lower().split("_")
                current = data
                for part in parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                current[parts[-1]] = value
        return cls.from_dict(data)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary.

        Returns:
            Dict[str, Any]: Configuration as dictionary
        """
        return {
            "agent": self.agent.__dict__,
            "capabilities": self.capabilities.__dict__,
            "permissions": self.permissions.__dict__,
            "controllers": self.controllers.__dict__,
            "reasoning": self.reasoning.__dict__,
            "skills": self.skills.__dict__,
            "actions": self.actions.__dict__,
            "validators": self.validators.__dict__,
            "prompts": self.prompts.__dict__,
            "memory": self.memory.__dict__,
            "state": self.state.__dict__,
            "hooks": self.hooks.__dict__,
            "events": self.events.__dict__,
            "metrics": self.metrics.__dict__,
            "logging": self.logging.__dict__,
            "resources": self.resources.__dict__,
            "runtime": self.runtime.__dict__,
            "extra": self.extra
        }

    def save_yaml(self, path: Union[str, Path]) -> None:
        """
        Save configuration to a YAML file.

        Args:
            path: Path to save the configuration file
        """
        path = Path(path)
        with open(path, 'w', encoding='utf-8') as f:
            if yaml is not None:
                yaml.dump(self.to_dict(), f, default_flow_style=False)
            else:
                json.dump(self.to_dict(), f, indent=2)

    def merge(self, other: "AgentConfig") -> "AgentConfig":
        """
        Merge this configuration with another.

        Later configuration takes precedence for overlapping keys.

        Args:
            other: Other configuration to merge

        Returns:
            AgentConfig: Merged configuration
        """
        merged = self.to_dict()
        other_dict = other.to_dict()

        def deep_merge(a: Dict, b: Dict) -> Dict:
            """Recursively merge two dictionaries."""
            result = a.copy()
            for key, value in b.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result

        return AgentConfig.from_dict(deep_merge(merged, other_dict))

    def validate(self) -> bool:
        """
        Validate the configuration.

        Returns:
            bool: True if configuration is valid

        Raises:
            ValueError: If configuration is invalid
        """
        # Validate agent metadata
        if not self.agent.name:
            raise ValueError("Agent name is required")
        if not self.agent.version:
            raise ValueError("Agent version is required")

        # Validate capabilities
        if self.capabilities.max_tasks < 1:
            raise ValueError("max_tasks must be at least 1")
        if self.capabilities.max_concurrent < 1:
            raise ValueError("max_concurrent must be at least 1")
        if self.capabilities.timeout_seconds < 1:
            raise ValueError("timeout_seconds must be at least 1")
        if self.capabilities.retry_count < 0:
            raise ValueError("retry_count cannot be negative")

        # Validate reasoning
        if self.reasoning.max_iterations < 1:
            raise ValueError("max_iterations must be at least 1")
        if self.reasoning.max_tokens < 1:
            raise ValueError("max_tokens must be at least 1")
        if not 0 <= self.reasoning.temperature <= 2:
            raise ValueError("temperature must be between 0 and 2")

        # Validate memory
        if self.memory.max_entries < 1:
            raise ValueError("max_entries must be at least 1")
        if self.memory.ttl_seconds < 1:
            raise ValueError("ttl_seconds must be at least 1")

        # Validate state
        if self.state.snapshot_interval < 1:
            raise ValueError("snapshot_interval must be at least 1")

        return True

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by dot-separated path.

        Args:
            key: Dot-separated path to the configuration value
            default: Default value if key doesn't exist

        Returns:
            Any: Configuration value or default
        """
        data = self.to_dict()
        parts = key.split(".")
        for part in parts:
            if isinstance(data, dict) and part in data:
                data = data[part]
            else:
                return default
        return data
