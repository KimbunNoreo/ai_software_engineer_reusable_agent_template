"""
Validation Skill Implementation.

This skill provides validation capabilities for the agent.
"""

from typing import Dict, Any, List
import logging

from .base import BaseSkill


class ValidationSkill(BaseSkill):
    """
    Validation skill for checking correctness and quality.

    This skill validates inputs, outputs, and intermediate results.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.strict_mode = config.get("strict_mode", True)
        self.check_types = config.get("check_types", True)
        self.check_values = config.get("check_values", True)
        self.logger.info(f"ValidationSkill initialized: strict={self.strict_mode}")

    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the validation skill.

        Args:
            parameters: Validation parameters containing:
                - data: The data to validate
                - schema: Validation schema
                - rules: Validation rules

        Returns:
            Dict[str, Any]: Validation results
        """
        self.logger.info(f"Executing validation skill with parameters: {parameters}")

        # Validate parameters
        if not self.validate_parameters(parameters):
            raise ValueError("Invalid parameters for validation skill")

        data = parameters.get("data", {})
        schema = parameters.get("schema", {})
        rules = parameters.get("rules", [])

        # Perform validation
        result = self._validate(data, schema, rules)

        return {
            "status": "success",
            "skill": self.name,
            "valid": result.get("valid", False),
            "result": result,
            "metadata": {
                "strict_mode": self.strict_mode,
                "rules_checked": len(rules)
            }
        }

    def _validate(self, data: Dict[str, Any], schema: Dict[str, Any], rules: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform the validation.

        Args:
            data: Data to validate
            schema: Validation schema
            rules: Validation rules

        Returns:
            Dict[str, Any]: Validation results
        """
        errors = []
        warnings = []

        # Check against schema
        if schema:
            schema_errors = self._validate_schema(data, schema)
            errors.extend(schema_errors)

        # Check against rules
        for rule in rules:
            rule_errors = self._validate_rule(data, rule)
            errors.extend(rule_errors)

        # Type checking
        if self.check_types:
            type_errors = self._check_types(data)
            errors.extend(type_errors)

        # Value checking
        if self.check_values:
            value_errors = self._check_values(data)
            errors.extend(value_errors)

        valid = len(errors) == 0

        return {
            "valid": valid,
            "errors": errors,
            "warnings": warnings,
            "summary": "Validation passed" if valid else f"Validation failed: {len(errors)} errors"
        }

    def _validate_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
        """Validate against a schema."""
        errors = []
        required_fields = schema.get("required", [])

        for field in required_fields:
            if field not in data:
                errors.append(f"Required field missing: {field}")

        return errors

    def _validate_rule(self, data: Dict[str, Any], rule: Dict[str, Any]) -> List[str]:
        """Validate against a specific rule."""
        errors = []
        field = rule.get("field")
        condition = rule.get("condition")
        message = rule.get("message", f"Validation failed for {field}")

        if field and field in data:
            value = data[field]
            if not self._check_condition(value, condition):
                errors.append(message)

        return errors

    def _check_condition(self, value: Any, condition: Dict[str, Any]) -> bool:
        """Check a condition against a value."""
        if not condition:
            return True

        op = condition.get("op")
        expected = condition.get("value")

        if op == "eq":
            return value == expected
        elif op == "ne":
            return value != expected
        elif op == "gt":
            return value > expected
        elif op == "lt":
            return value < expected
        elif op == "gte":
            return value >= expected
        elif op == "lte":
            return value <= expected
        elif op == "in":
            return value in expected
        elif op == "not_in":
            return value not in expected
        else:
            return True

    def _check_types(self, data: Dict[str, Any]) -> List[str]:
        """Check types of values."""
        errors = []
        for key, value in data.items():
            if value is not None and not isinstance(value, (str, int, float, bool, dict, list)):
                errors.append(f"Unexpected type for {key}: {type(value)}")
        return errors

    def _check_values(self, data: Dict[str, Any]) -> List[str]:
        """Check values for consistency."""
        errors = []
        for key, value in data.items():
            if isinstance(value, str) and not value.strip():
                errors.append(f"Empty string for {key}")
        return errors

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate the validation parameters."""
        return "data" in parameters
