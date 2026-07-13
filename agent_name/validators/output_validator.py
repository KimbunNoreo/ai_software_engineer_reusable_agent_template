"""
Output Validator Implementation.

This validator checks output data for correctness after processing.
"""

from typing import Dict, Any, List
import logging

from .base import BaseValidator


class OutputValidator(BaseValidator):
    """
    Output validator.

    This validator ensures output data meets requirements after processing.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.schema_path = config.get("schema_path")
        self.strict_mode = config.get("strict_mode", True)
        self.required_fields = config.get("required_fields", ["status"])
        self.logger.info("OutputValidator initialized")

    def validate(self, data: Any) -> Dict[str, Any]:
        """
        Validate output data.

        Args:
            data: Data to validate

        Returns:
            Dict[str, Any]: Validation result
        """
        self.logger.info(f"Validating output data: {data}")

        errors = []
        warnings = []

        # Check if data is a dict
        if not isinstance(data, dict):
            errors.append("Output data must be a dictionary")

        # Check for required fields
        if isinstance(data, dict):
            for field in self.required_fields:
                if field not in data:
                    errors.append(f"Required field missing: {field}")

            # Check status field
            if "status" in data:
                valid_statuses = ["success", "error", "failed", "completed", "pending"]
                if data["status"] not in valid_statuses:
                    errors.append(f"Invalid status: {data['status']}")

            # Check for error field if status is error
            if data.get("status") == "error" and "error" not in data:
                warnings.append("Status is 'error' but no error message provided")

            # Check for result field for success
            if data.get("status") == "success" and "result" not in data:
                warnings.append("Status is 'success' but no result provided")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "summary": "Output validation passed" if not errors else f"Output validation failed: {len(errors)} errors"
        }
