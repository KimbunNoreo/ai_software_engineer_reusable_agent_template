"""
Agent Registry.

This module provides registry functionality for discovering and tracking agents.
"""

from typing import Dict, Any, Optional, List, Set
import logging
import uuid
import time
from datetime import datetime

from .constants import RegistryKey, AgentState


class RegistryClient:
    """
    Registry client for agent registration and discovery.

    This client handles registering the agent with a central registry
    and discovering other agents.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the registry client.

        Args:
            config: Registry configuration
        """
        self.config = config or {}
        config = self.config
        self.registry_url = config.get("url", "http://localhost:8080/registry")
        self.heartbeat_interval = config.get("heartbeat_interval", 30)
        self.timeout = config.get("timeout", 10)
        self._registered = False
        self._agent_id = str(uuid.uuid4())
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._discovered_agents: Dict[str, Dict[str, Any]] = {}

    def register(self, agent_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Register the agent with the registry.

        Args:
            agent_info: Agent information to register

        Returns:
            Dict[str, Any]: Registration response
        """
        self._logger.info(f"Registering agent: {agent_info}")

        # Build registration data
        registration_data = {
            RegistryKey.AGENT_ID.value: self._agent_id,
            RegistryKey.AGENT_TYPE.value: agent_info.get("type", "base"),
            RegistryKey.CAPABILITIES.value: agent_info.get("capabilities", []),
            RegistryKey.STATUS.value: AgentState.IDLE.value,
            RegistryKey.HEALTH.value: "healthy",
            RegistryKey.METRICS.value: {},
            "timestamp": datetime.now().isoformat()
        }

        # Placeholder - actual registration would make HTTP call
        self._registered = True
        self._logger.info(f"Agent registered: {self._agent_id}")

        return {
            "status": "success",
            "agent_id": self._agent_id,
            "message": "Registered successfully"
        }

    def deregister(self) -> Dict[str, Any]:
        """
        Deregister the agent from the registry.

        Returns:
            Dict[str, Any]: Deregistration response
        """
        self._logger.info("Deregistering agent")

        self._registered = False
        self._logger.info("Agent deregistered")

        return {
            "status": "success",
            "agent_id": self._agent_id,
            "message": "Deregistered successfully"
        }

    def heartbeat(self) -> Dict[str, Any]:
        """
        Send a heartbeat to the registry.

        Returns:
            Dict[str, Any]: Heartbeat response
        """
        if not self._registered:
            return {"status": "error", "message": "Agent not registered"}

        self._logger.debug("Sending heartbeat")

        return {
            "status": "success",
            "agent_id": self._agent_id,
            "timestamp": time.time()
        }

    def discover_agents(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Discover other agents.

        Args:
            filters: Optional filters for discovery

        Returns:
            List[Dict[str, Any]]: List of discovered agents
        """
        self._logger.info(f"Discovering agents with filters: {filters}")

        # Placeholder - actual discovery would make HTTP call
        discovered = [
            {
                "agent_id": "agent-001",
                "type": "backend",
                "capabilities": ["code_generation", "code_review"],
                "status": "running"
            },
            {
                "agent_id": "agent-002",
                "type": "frontend",
                "capabilities": ["ui_generation", "design"],
                "status": "idle"
            }
        ]

        # Apply filters
        if filters:
            filtered = []
            for agent in discovered:
                match = True
                for key, value in filters.items():
                    if key in agent and agent[key] != value:
                        match = False
                        break
                if match:
                    filtered.append(agent)
            discovered = filtered

        # Cache discovered agents
        for agent in discovered:
            self._discovered_agents[agent["agent_id"]] = agent

        return discovered

    def get_agent_info(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific agent.

        Args:
            agent_id: The agent ID

        Returns:
            Optional[Dict[str, Any]]: Agent information
        """
        return self._discovered_agents.get(agent_id)

    def get_agent_status(self, agent_id: str) -> Optional[str]:
        """
        Get the status of a specific agent.

        Args:
            agent_id: The agent ID

        Returns:
            Optional[str]: Agent status
        """
        agent = self._discovered_agents.get(agent_id)
        return agent.get("status") if agent else None

    def get_agent_capabilities(self, agent_id: str) -> Optional[List[str]]:
        """
        Get the capabilities of a specific agent.

        Args:
            agent_id: The agent ID

        Returns:
            Optional[List[str]]: Agent capabilities
        """
        agent = self._discovered_agents.get(agent_id)
        return agent.get("capabilities") if agent else None

    def update_status(self, status: str) -> Dict[str, Any]:
        """
        Update the agent's status.

        Args:
            status: New status

        Returns:
            Dict[str, Any]: Update response
        """
        if not self._registered:
            return {"status": "error", "message": "Agent not registered"}

        self._logger.info(f"Updating status to: {status}")

        return {
            "status": "success",
            "agent_id": self._agent_id,
            "new_status": status
        }

    def update_metrics(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update the agent's metrics.

        Args:
            metrics: Metrics to update

        Returns:
            Dict[str, Any]: Update response
        """
        if not self._registered:
            return {"status": "error", "message": "Agent not registered"}

        self._logger.info(f"Updating metrics: {metrics}")

        return {
            "status": "success",
            "agent_id": self._agent_id,
            "metrics_updated": True
        }

    def is_registered(self) -> bool:
        """
        Check if the agent is registered.

        Returns:
            bool: True if registered
        """
        return self._registered

    def get_agent_id(self) -> str:
        """
        Get the agent's ID.

        Returns:
            str: Agent ID
        """
        return self._agent_id
