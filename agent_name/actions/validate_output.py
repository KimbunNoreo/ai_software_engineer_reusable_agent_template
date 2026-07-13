"""
Validate Output Action Implementation.

This action validates output data after processing.
"""

from typing import Dict, Any
import logging

from .base import BaseAction


class ValidateOutputAction(BaseAction):
    """
    Validate output action.

    This action validates output data against a schema or rules.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.strict_mode = config.get("strict_mode", True)
        self.schema_path = config.get("schema_path")
        self.logger.info(f"ValidateOutputAction initialized: strict={self.strict_mode}")

    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the output validation action.

        Args:
            parameters: Parameters containing:
                - output: The output data to validate
                - schema: Optional schema to validate against

        Returns:
            Dict[str, Any]: Validation result
        """
        self.logger.info(f"Executing validate output action with parameters: {parameters}")

        output_data = parameters.get("output", {})
        schema = parameters.get("schema", {})

        # Validate output
        errors = self._validate(output_data, schema)

        if errors and self.strict_mode:
            return {
                "status": "error",
                "action": self.name,
                "valid": False,
                "errors": errors,
                "output": output_data
            }

        return {
            "status": "success",
            "action": self.name,
            "valid": len(errors) == 0,
            "errors": errors,
            "output": output_data
        }

    def _validate(self, output_data: Dict[str, Any], schema: Dict[str, Any]) -> list:
        """Validate output data."""
        errors = []

        # Check required fields
        required = schema.get("required", [])
        for field in required:
            if field not in output_data:
                errors.append(f"Required output field missing: {field}")

        # Check field types
        properties = schema.get("properties", {})
        for field, field_schema in properties.items():
            if field in output_data:
                value = output_data[field]
                field_type = field_schema.get("type")

                if field_type == "string" and not isinstance(value, str):
                    errors.append(f"Output field {field} should be string, got {type(value)}")
                elif field_type == "integer" and not isinstance(value, int):
                    errors.append(f"Output field {field} should be integer, got {type(value)}")
                elif field_type == "number" and not isinstance(value, (int, float)):
                    errors.append(f"Output field {field} should be number, got {type(value)}")
                elif field_type == "boolean" and not isinstance(value, bool):
                    errors.append(f"Output field {field} should be boolean, got {type(value)}")

        # Check status field if present
        if "status" in output_data:
            valid_statuses = ["success", "error", "failed", "completed", "pending"]
            if output_data["status"] not in valid_statuses:
                errors.append(f"Invalid status: {output_data['status']}")

        return errors

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate action parameters."""
        return "output" in parameters
