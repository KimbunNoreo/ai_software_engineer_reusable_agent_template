"""
Execute Skill Action Implementation.

This action executes a skill with given parameters.
"""

from typing import Dict, Any
import logging

from .base import BaseAction


class ExecuteSkillAction(BaseAction):
    """
    Execute skill action.

    This action executes a named skill with the provided parameters.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.timeout = config.get("timeout", 30)
        self.retry_on_failure = config.get("retry_on_failure", True)
        self.logger.info(f"ExecuteSkillAction initialized: timeout={self.timeout}")

    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the skill.

        Args:
            parameters: Parameters containing:
                - skill_name: Name of the skill to execute
                - skill_params: Parameters for the skill
                - agent: Agent instance (injected)

        Returns:
            Dict[str, Any]: Skill execution result
        """
        self.logger.info(f"Executing skill action with parameters: {parameters}")

        skill_name = parameters.get("skill_name")
        skill_params = parameters.get("skill_params", {})
        agent = parameters.get("agent")

        if not skill_name:
            return {
                "status": "error",
                "action": self.name,
                "error": "skill_name is required"
            }

        if not agent:
            return {
                "status": "error",
                "action": self.name,
                "error": "agent instance is required"
            }

        # Get the skill from the agent
        skills = getattr(agent, "_components", {}).get("skills", {})
        skill = skills.get(skill_name)

        if not skill:
            return {
                "status": "error",
                "action": self.name,
                "error": f"Skill not found: {skill_name}"
            }

        # Execute the skill
        try:
            result = skill.execute(skill_params)
            return {
                "status": "success",
                "action": self.name,
                "skill": skill_name,
                "result": result
            }
        except Exception as e:
            self.logger.error(f"Skill execution failed: {e}")
            return {
                "status": "error",
                "action": self.name,
                "skill": skill_name,
                "error": str(e)
            }

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate action parameters."""
        return "skill_name" in parameters and "agent" in parameters
