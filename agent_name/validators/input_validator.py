"""
Input Validator Implementation.

This validator checks input data for correctness before processing.
"""

from typing import Dict, Any, List
import logging

from .base import BaseValidator


class InputValidator(BaseValidator):
    """
    Input validator.

    This validator ensures input data meets requirements before processing.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.schema_path = config.get("schema_path")
        self.strict_mode = config.get("strict_mode", True)
        self.logger.info("InputValidator initialized")

    def validate(self, data: Any) -> Dict[str, Any]:
        """
        Validate input data.

        Args:
            data: Data to validate

        Returns:
            Dict[str, Any]: Validation result
        """
        self.logger.info(f"Validating input data: {data}")

        errors = []
        warnings = []

        # Check if data is a dict
        if not isinstance(data, dict):
            errors.append("Input data must be a dictionary")

        # Check for required fields
        if isinstance(data, dict):
            required_fields = ["task"]
            for field in required_fields:
                if field not in data:
                    errors.append(f"Required field missing: {field}")

            # Check field types
            if "task" in data and not isinstance(data["task"], str):
                errors.append("Task must be a string")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "summary": "Input validation passed" if not errors else f"Input validation failed: {len(errors)} errors"
        }
