"""
Agent Health Checks.

This module provides health checking functionality for monitoring agent status.
"""

from typing import Dict, Any, Optional, List, Callable
import logging
import time
from datetime import datetime

from .constants import HealthStatus


class HealthChecker:
    """
    Health checker for monitoring agent health.

    This class provides health check functionality for the agent,
    including component status, resource usage, and custom checks.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the health checker.

        Args:
            config: Health checker configuration
        """
        self.config = config or {}
        config = self.config
        self._status = HealthStatus.UNKNOWN
        self._checks: Dict[str, Callable] = {}
        self._last_check: Optional[datetime] = None
        self._check_results: Dict[str, Dict[str, Any]] = {}
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")

        # Register default checks
        self.register_check("basic", self._check_basic)
        self.register_check("resources", self._check_resources)

    def register_check(self, name: str, check_func: Callable) -> None:
        """
        Register a health check function.

        Args:
            name: The check name
            check_func: The check function
        """
        self._checks[name] = check_func
        self._logger.info(f"Registered health check: {name}")

    def unregister_check(self, name: str) -> None:
        """
        Unregister a health check function.

        Args:
            name: The check name
        """
        if name in self._checks:
            del self._checks[name]
            self._logger.info(f"Unregistered health check: {name}")

    def check_health(self) -> Dict[str, Any]:
        """
        Run all health checks.

        Returns:
            Dict[str, Any]: Health status
        """
        self._logger.debug("Running health checks")

        self._last_check = datetime.now()
        overall_status = HealthStatus.HEALTHY
        results = {}

        for name, check_func in self._checks.items():
            try:
                result = check_func()
                results[name] = result

                # Update overall status
                if result.get("status") == HealthStatus.UNHEALTHY.value:
                    overall_status = HealthStatus.UNHEALTHY
                elif result.get("status") == HealthStatus.DEGRADED.value and overall_status == HealthStatus.HEALTHY:
                    overall_status = HealthStatus.DEGRADED

            except Exception as e:
                self._logger.error(f"Health check '{name}' failed: {e}")
                results[name] = {
                    "status": HealthStatus.UNHEALTHY.value,
                    "error": str(e)
                }
                overall_status = HealthStatus.UNHEALTHY

        self._status = overall_status
        self._check_results = results

        return {
            "status": overall_status.value,
            "timestamp": self._last_check.isoformat(),
            "checks": results
        }

    def get_status(self) -> Dict[str, Any]:
        """
        Get the current health status without running checks.

        Returns:
            Dict[str, Any]: Current health status
        """
        return {
            "status": self._status.value,
            "last_check": self._last_check.isoformat() if self._last_check else None,
            "checks": self._check_results
        }

    def is_healthy(self) -> bool:
        """
        Check if the agent is healthy.

        Returns:
            bool: True if healthy
        """
        return self._status == HealthStatus.HEALTHY

    def _check_basic(self) -> Dict[str, Any]:
        """
        Basic health check.

        Returns:
            Dict[str, Any]: Health status
        """
        return {
            "status": HealthStatus.HEALTHY.value,
            "message": "Basic health check passed"
        }

    def _check_resources(self) -> Dict[str, Any]:
        """
        Resource health check.

        Returns:
            Dict[str, Any]: Health status
        """
        import psutil

        try:
            # Check CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            status = HealthStatus.HEALTHY
            issues = []

            if cpu_percent > 90:
                status = HealthStatus.DEGRADED
                issues.append(f"High CPU usage: {cpu_percent}%")
            elif cpu_percent > 80:
                status = HealthStatus.DEGRADED
                issues.append(f"Elevated CPU usage: {cpu_percent}%")

            if memory.percent > 90:
                status = HealthStatus.DEGRADED
                issues.append(f"High memory usage: {memory.percent}%")
            elif memory.percent > 80:
                status = HealthStatus.DEGRADED
                issues.append(f"Elevated memory usage: {memory.percent}%")

            if disk.percent > 90:
                status = HealthStatus.DEGRADED
                issues.append(f"Low disk space: {disk.percent}% used")

            return {
                "status": status.value,
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available": memory.available,
                "disk_percent": disk.percent,
                "issues": issues,
                "message": "Resource check passed" if not issues else f"Resource issues: {', '.join(issues)}"
            }

        except Exception as e:
            return {
                "status": HealthStatus.UNHEALTHY.value,
                "error": str(e),
                "message": "Resource check failed"
            }

    def _check_components(self) -> Dict[str, Any]:
        """
        Component health check.

        Returns:
            Dict[str, Any]: Health status
        """
        # Placeholder - should check actual components
        return {
            "status": HealthStatus.HEALTHY.value,
            "components": {
                "controllers": "healthy",
                "reasoning": "healthy",
                "skills": "healthy",
                "actions": "healthy",
                "validators": "healthy"
            }
        }

    def reset(self) -> None:
        """Reset health status."""
        self._status = HealthStatus.UNKNOWN
        self._last_check = None
        self._check_results = {}
        self._logger.info("Health checker reset")
