"""
Agent-specific exceptions.

This module defines the exception hierarchy for the agent.
All agent errors are subclasses of AgentException for consistent error handling.
"""

from typing import Optional, Any, Dict
from .constants import ErrorCode


class AgentException(Exception):
    """
    Base exception for all agent errors.

    All agent-specific exceptions should inherit from this class.
    """

    def __init__(
        self,
        message: str,
        error_code: Optional[ErrorCode] = None,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        """
        Initialize the exception.

        Args:
            message: Human-readable error message
            error_code: Standardized error code
            details: Additional error details
            cause: Original exception that caused this error
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code or ErrorCode.UNKNOWN
        self.details = details or {}
        self.cause = cause

    def __str__(self) -> str:
        """String representation of the exception."""
        result = f"[{self.error_code.value}] {self.message}"
        if self.details:
            result += f"\nDetails: {self.details}"
        if self.cause:
            result += f"\nCaused by: {self.cause}"
        return result


# ============================================================================
# Configuration Errors
# ============================================================================

class ConfigurationError(AgentException):
    """Exception raised for configuration errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.CONFIGURATION,
            details=details,
            cause=cause
        )


class ConfigurationNotFoundError(ConfigurationError):
    """Exception raised when a configuration file is not found."""

    def __init__(self, path: str, cause: Optional[Exception] = None):
        super().__init__(
            f"Configuration file not found: {path}",
            details={"path": path},
            cause=cause
        )


class ConfigurationInvalidError(ConfigurationError):
    """Exception raised when configuration is invalid."""

    def __init__(self, field: str, value: Any, reason: str):
        super().__init__(
            f"Invalid configuration: {field} = {value}",
            details={"field": field, "value": value, "reason": reason}
        )


# ============================================================================
# Initialization Errors
# ============================================================================

class InitializationError(AgentException):
    """Exception raised during agent initialization."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.INITIALIZATION,
            details=details,
            cause=cause
        )


class ComponentNotFoundError(InitializationError):
    """Exception raised when a required component is not found."""

    def __init__(self, component: str):
        super().__init__(
            f"Required component not found: {component}",
            details={"component": component}
        )


class DependencyError(InitializationError):
    """Exception raised when dependencies are missing or incompatible."""

    def __init__(self, dependency: str, required_version: str, found_version: str):
        super().__init__(
            f"Dependency version mismatch: {dependency}",
            details={
                "dependency": dependency,
                "required_version": required_version,
                "found_version": found_version
            }
        )


# ============================================================================
# Validation Errors
# ============================================================================

class ValidationError(AgentException):
    """Exception raised for validation errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.VALIDATION,
            details=details,
            cause=cause
        )


class InputValidationError(ValidationError):
    """Exception raised for input validation errors."""

    def __init__(
        self,
        field: str,
        value: Any,
        reason: str,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            f"Invalid input for {field}: {reason}",
            details={"field": field, "value": value, "reason": reason, **(details or {})}
        )


class OutputValidationError(ValidationError):
    """Exception raised for output validation errors."""

    def __init__(
        self,
        field: str,
        value: Any,
        reason: str,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            f"Invalid output for {field}: {reason}",
            details={"field": field, "value": value, "reason": reason, **(details or {})}
        )


# ============================================================================
# Execution Errors
# ============================================================================

class ExecutionError(AgentException):
    """Exception raised for execution errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.EXECUTION,
            details=details,
            cause=cause
        )


class SkillExecutionError(ExecutionError):
    """Exception raised for skill execution errors."""

    def __init__(
        self,
        skill_name: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            f"Skill execution failed: {skill_name} - {message}",
            details={"skill_name": skill_name, **(details or {})},
            cause=cause
        )


class ActionExecutionError(ExecutionError):
    """Exception raised for action execution errors."""

    def __init__(
        self,
        action_name: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            f"Action execution failed: {action_name} - {message}",
            details={"action_name": action_name, **(details or {})},
            cause=cause
        )


class ReasoningError(ExecutionError):
    """Exception raised for reasoning errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            f"Reasoning failed: {message}",
            details=details,
            cause=cause
        )


# ============================================================================
# Timeout Errors
# ============================================================================

class TimeoutError(AgentException):
    """Exception raised for timeout errors."""

    def __init__(
        self,
        operation: str,
        timeout_seconds: int,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            f"Operation timed out: {operation} after {timeout_seconds}s",
            error_code=ErrorCode.TIMEOUT,
            details={"operation": operation, "timeout_seconds": timeout_seconds, **(details or {})}
        )


# ============================================================================
# Resource Errors
# ============================================================================

class ResourceError(AgentException):
    """Exception raised for resource-related errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.RESOURCE_UNAVAILABLE,
            details=details,
            cause=cause
        )


class ResourceUnavailableError(ResourceError):
    """Exception raised when a resource is unavailable."""

    def __init__(self, resource: str, reason: str = "Unavailable"):
        super().__init__(
            f"Resource unavailable: {resource}",
            details={"resource": resource, "reason": reason}
        )


class PermissionDeniedError(ResourceError):
    """Exception raised when permissions are denied."""

    def __init__(self, action: str, resource: str, reason: str = "Permission denied"):
        super().__init__(
            f"Permission denied: {action} on {resource}",
            details={"action": action, "resource": resource, "reason": reason}
        )


# ============================================================================
# State Errors
# ============================================================================

class StateError(AgentException):
    """Exception raised for state-related errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.STATE_ERROR,
            details=details,
            cause=cause
        )


class InvalidStateError(StateError):
    """Exception raised when an operation is attempted in an invalid state."""

    def __init__(self, current_state: str, expected_states: list, operation: str):
        super().__init__(
            f"Invalid state for operation '{operation}': {current_state}",
            details={
                "current_state": current_state,
                "expected_states": expected_states,
                "operation": operation
            }
        )


class MemoryError(StateError):
    """Exception raised for memory-related errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            f"Memory error: {message}",
            details=details,
            cause=cause
        )


# ============================================================================
# Registry Errors
# ============================================================================

class RegistryError(AgentException):
    """Exception raised for registry-related errors."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        super().__init__(
            message,
            error_code=ErrorCode.DEPENDENCY_ERROR,
            details=details,
            cause=cause
        )


class AgentNotFoundError(RegistryError):
    """Exception raised when an agent is not found in the registry."""

    def __init__(self, agent_id: str):
        super().__init__(
            f"Agent not found: {agent_id}",
            details={"agent_id": agent_id}
        )
