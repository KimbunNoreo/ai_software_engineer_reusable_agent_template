"""
Validate Input Action Implementation.

This action validates input data before processing.
"""

from typing import Dict, Any
import logging

from .base import BaseAction


class ValidateInputAction(BaseAction):
    """
    Validate input action.

    This action validates input data against a schema or rules.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.strict_mode = config.get("strict_mode", True)
        self.schema_path = config.get("schema_path")
        self.logger.info(f"ValidateInputAction initialized: strict={self.strict_mode}")

    def execute(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the input validation action.

        Args:
            parameters: Parameters containing:
                - input: The input data to validate
                - schema: Optional schema to validate against

        Returns:
            Dict[str, Any]: Validation result
        """
        self.logger.info(f"Executing validate input action with parameters: {parameters}")

        input_data = parameters.get("input", {})
        schema = parameters.get("schema", {})

        # Validate input
        errors = self._validate(input_data, schema)

        if errors and self.strict_mode:
            return {
                "status": "error",
                "action": self.name,
                "valid": False,
                "errors": errors,
                "input": input_data
            }

        return {
            "status": "success",
            "action": self.name,
            "valid": len(errors) == 0,
            "errors": errors,
            "input": input_data
        }

    def _validate(self, input_data: Dict[str, Any], schema: Dict[str, Any]) -> list:
        """Validate input data."""
        errors = []

        # Check required fields
        required = schema.get("required", [])
        for field in required:
            if field not in input_data:
                errors.append(f"Required field missing: {field}")

        # Check field types
        properties = schema.get("properties", {})
        for field, field_schema in properties.items():
            if field in input_data:
                value = input_data[field]
                field_type = field_schema.get("type")

                if field_type == "string" and not isinstance(value, str):
                    errors.append(f"Field {field} should be string, got {type(value)}")
                elif field_type == "integer" and not isinstance(value, int):
                    errors.append(f"Field {field} should be integer, got {type(value)}")
                elif field_type == "number" and not isinstance(value, (int, float)):
                    errors.append(f"Field {field} should be number, got {type(value)}")
                elif field_type == "boolean" and not isinstance(value, bool):
                    errors.append(f"Field {field} should be boolean, got {type(value)}")
                elif field_type == "array" and not isinstance(value, list):
                    errors.append(f"Field {field} should be array, got {type(value)}")
                elif field_type == "object" and not isinstance(value, dict):
                    errors.append(f"Field {field} should be object, got {type(value)}")

        return errors

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate action parameters."""
        return "input" in parameters
