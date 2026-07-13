"""
Agent Communication Contracts.

This module defines the communication contracts between agents.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class MessageType(Enum):
    """Types of messages between agents."""
    REQUEST = "request"
    RESPONSE = "response"
    EVENT = "event"
    COMMAND = "command"
    QUERY = "query"
    NOTIFICATION = "notification"


class MessagePriority(Enum):
    """Priority levels for messages."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class MessageHeader:
    """Message header containing metadata."""
    message_id: str
    message_type: MessageType
    timestamp: datetime = field(default_factory=datetime.now)
    sender_id: str = ""
    recipient_id: str = ""
    correlation_id: Optional[str] = None
    priority: MessagePriority = MessagePriority.NORMAL
    ttl_seconds: int = 300


@dataclass
class MessageBody:
    """Message body containing the actual content."""
    payload: Dict[str, Any] = field(default_factory=dict)
    schema_version: str = "1.0.0"
    content_type: str = "application/json"


@dataclass
class AgentMessage:
    """Complete agent message."""
    header: MessageHeader
    body: MessageBody
    signature: Optional[str] = None


@dataclass
class AgentCapability:
    """Agent capability definition."""
    name: str
    description: str
    version: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    returns: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentRegistration:
    """Agent registration information."""
    agent_id: str
    agent_type: str
    capabilities: List[AgentCapability]
    metadata: Dict[str, Any] = field(default_factory=dict)
    registered_at: datetime = field(default_factory=datetime.now)
    last_heartbeat: datetime = field(default_factory=datetime.now)


@dataclass
class AgentContract:
    """Agent communication contract."""
    contract_id: str
    version: str = "1.0.0"
    supported_message_types: List[MessageType] = field(default_factory=list)
    required_capabilities: List[str] = field(default_factory=list)
    provided_capabilities: List[str] = field(default_factory=list)
    endpoints: Dict[str, str] = field(default_factory=dict)
    authentication: Dict[str, Any] = field(default_factory=dict)


class ContractValidator:
    """Validator for agent contracts."""

    @staticmethod
    def validate_message(message: AgentMessage) -> bool:
        """
        Validate an agent message.

        Args:
            message: The message to validate

        Returns:
            bool: True if valid
        """
        # Check required fields
        if not message.header:
            return False
        if not message.header.message_id:
            return False
        if not message.header.message_type:
            return False
        if message.body is None:
            return False

        # Validate TTL
        if message.header.ttl_seconds <= 0:
            return False

        return True

    @staticmethod
    def validate_capability(capability: AgentCapability) -> bool:
        """
        Validate an agent capability.

        Args:
            capability: The capability to validate

        Returns:
            bool: True if valid
        """
        if not capability.name:
            return False
        if not capability.version:
            return False
        return True
