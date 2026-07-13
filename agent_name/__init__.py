"""
Agent Template Package

This package provides the foundational agent template for the multi-agent platform.
All specialized agents are created by extending this base template.

Exports:
    Agent: Main agent class
    BaseAgent: Base agent class for extension
    AgentConfig: Configuration management
    AgentException: Base exception class
    __version__: Version information
"""

from .agent import Agent, BaseAgent
from .config import AgentConfig
from .exceptions import AgentException
from .version import __version__, __version_info__

__all__ = [
    "Agent",
    "BaseAgent",
    "AgentConfig",
    "AgentException",
    "__version__",
    "__version_info__",
]

# Package metadata
__author__ = "AI Systems Team"
__description__ = "Base agent template for the multi-agent platform"
__license__ = "MIT"
__copyright__ = f"Copyright (c) 2026 {__author__}"
