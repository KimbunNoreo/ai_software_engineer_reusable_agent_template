"""
Centralized constants for the agent.

This module contains all constant values used throughout the agent.
Avoid magic strings and magic numbers by using these constants.
"""

from enum import Enum, auto
from typing import Dict, List, Any

# ============================================================================
# Agent Identity Constants
# ============================================================================

AGENT_TYPE = "base_agent"
AGENT_NAMESPACE = "ai_agent"

# ============================================================================
# Lifecycle States
# ============================================================================

class AgentState(Enum):
    """Agent lifecycle states."""
    UNINITIALIZED = "uninitialized"
    INITIALIZING = "initializing"
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"
    SHUTTING_DOWN = "shutting_down"
    TERMINATED = "terminated"


class ExecutionMode(Enum):
    """Agent execution modes."""
    INTERACTIVE = "interactive"
    BATCH = "batch"
    STREAMING = "streaming"
    DAEMON = "daemon"
    ONESHOT = "oneshot"


# ============================================================================
# Event Constants
# ============================================================================

class EventType(Enum):
    """Event types published by the agent."""
    AGENT_STARTED = "agent.started"
    AGENT_STOPPED = "agent.stopped"
    AGENT_ERROR = "agent.error"
    TASK_STARTED = "task.started"
    TASK_COMPLETED = "task.completed"
    TASK_FAILED = "task.failed"
    SKILL_EXECUTED = "skill.executed"
    ACTION_PERFORMED = "action.performed"
    STATE_CHANGED = "state.changed"
    MEMORY_UPDATED = "memory.updated"
    HOOK_EXECUTED = "hook.executed"


# ============================================================================
# Configuration Constants
# ============================================================================

DEFAULT_CONFIG_PATH = "agent.yaml"
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_TIMEOUT_SECONDS = 30
DEFAULT_RETRY_COUNT = 3
DEFAULT_RETRY_DELAY_SECONDS = 1
MAX_RETRY_COUNT = 10
MAX_TIMEOUT_SECONDS = 3600

# ============================================================================
# Reasoning Constants
# ============================================================================

class ReasoningStrategy(Enum):
    """Reasoning strategies available to the agent."""
    REACT = "react"  # Reason + Act
    COT = "cot"      # Chain of Thought
    TOT = "tot"      # Tree of Thoughts
    REFLECTION = "reflection"
    PLAN_AND_SOLVE = "plan_and_solve"
    SELF_ASK = "self_ask"


# ============================================================================
# Skill Constants
# ============================================================================

class SkillCategory(Enum):
    """Categories of skills."""
    ANALYSIS = "analysis"
    GENERATION = "generation"
    MODIFICATION = "modification"
    VALIDATION = "validation"
    OPTIMIZATION = "optimization"
    COMMUNICATION = "communication"
    MONITORING = "monitoring"
    MAINTENANCE = "maintenance"


# ============================================================================
# Error Constants
# ============================================================================

class ErrorCode(Enum):
    """Standardized error codes."""
    UNKNOWN = "E0000"
    CONFIGURATION = "E1000"
    INITIALIZATION = "E1001"
    VALIDATION = "E2000"
    INPUT_VALIDATION = "E2001"
    OUTPUT_VALIDATION = "E2002"
    EXECUTION = "E3000"
    SKILL_FAILURE = "E3001"
    ACTION_FAILURE = "E3002"
    REASONING_FAILURE = "E3003"
    TIMEOUT = "E4000"
    RESOURCE_UNAVAILABLE = "E5000"
    PERMISSION_DENIED = "E5001"
    STATE_ERROR = "E6000"
    MEMORY_ERROR = "E6001"
    DEPENDENCY_ERROR = "E7000"


# ============================================================================
# Resource Limits
# ============================================================================

MAX_SKILLS = 100
MAX_ACTIONS = 500
MAX_MEMORY_ENTRIES = 10000
MAX_STATE_SIZE_BYTES = 1024 * 1024 * 10  # 10MB
MAX_CONCURRENT_TASKS = 10
MAX_QUEUE_SIZE = 1000
MAX_LOG_SIZE_BYTES = 1024 * 1024 * 100  # 100MB


# ============================================================================
# Registry Constants
# ============================================================================

class RegistryKey(Enum):
    """Registry keys for agent registration."""
    AGENT_ID = "agent_id"
    AGENT_TYPE = "agent_type"
    CAPABILITIES = "capabilities"
    STATUS = "status"
    HEALTH = "health"
    METRICS = "metrics"


# ============================================================================
# Health Check Constants
# ============================================================================

class HealthStatus(Enum):
    """Health check statuses."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


# ============================================================================
# Prompt Constants
# ============================================================================

PROMPT_DIR = "prompts"
SYSTEM_PROMPT_FILE = "system_prompt.txt"
DEFAULT_PROMPT_ENCODING = "utf-8"
MAX_PROMPT_LENGTH = 4096
MIN_PROMPT_LENGTH = 10

# ============================================================================
# Interface Constants
# ============================================================================

class InterfaceType(Enum):
    """Types of interfaces the agent supports."""
    REST = "rest"
    GRPC = "grpc"
    WEBSOCKET = "websocket"
    MESSAGE_QUEUE = "message_queue"
    CLI = "cli"
    FILE = "file"
