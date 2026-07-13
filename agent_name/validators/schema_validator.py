"""
Schema Validator Implementation.

This validator checks data against a JSON schema.
"""

from typing import Dict, Any, List
import json
import logging
from pathlib import Path

from .base import BaseValidator


class SchemaValidator(BaseValidator):
    """
    Schema validator.

    This validator ensures data conforms to a specified JSON schema.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.schema_path = config.get("schema_path")
        self.schema = self._load_schema(self.schema_path) if self.schema_path else {}
        self.strict_mode = config.get("strict_mode", True)
        self.logger.info("SchemaValidator initialized")

    def validate(self, data: Any) -> Dict[str, Any]:
        """
        Validate data against the schema.

        Args:
            data: Data to validate

        Returns:
            Dict[str, Any]: Validation result
        """
        self.logger.info("Validating data against schema")

        if not self.schema:
            return {
                "valid": True,
                "errors": [],
                "warnings": ["No schema defined"],
                "summary": "No validation performed (no schema)"
            }

        errors = self._validate_against_schema(data, self.schema)

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": [],
            "summary": "Schema validation passed" if not errors else f"Schema validation failed: {len(errors)} errors"
        }

    def _load_schema(self, path: str) -> Dict[str, Any]:
        """
        Load a schema from a file.

        Args:
            path: Path to the schema file

        Returns:
            Dict[str, Any]: Loaded schema
        """
        if not path:
            return {}

        try:
            with open(Path(path), 'r') as f:
                return json.load(f)
        except Exception as e:
            self.logger.warning(f"Failed to load schema from {path}: {e}")
            return {}

    def _validate_against_schema(self, data: Any, schema: Dict[str, Any]) -> List[str]:
        """
        Validate data against the schema.

        Args:
            data: Data to validate
            schema: Schema to validate against

        Returns:
            List[str]: Validation errors
        """
        errors = []
        schema_type = schema.get("type")

        if not schema_type:
            return errors

        if schema_type == "object":
            errors.extend(self._validate_object(data, schema))
        elif schema_type == "array":
            errors.extend(self._validate_array(data, schema))
        elif schema_type == "string":
            if not isinstance(data, str):
                errors.append("Expected string")
        elif schema_type == "integer":
            if not isinstance(data, int):
                errors.append("Expected integer")
        elif schema_type == "number":
            if not isinstance(data, (int, float)):
                errors.append("Expected number")
        elif schema_type == "boolean":
            if not isinstance(data, bool):
                errors.append("Expected boolean")

        return errors

    def _validate_object(self, data: Any, schema: Dict[str, Any]) -> List[str]:
        """Validate an object against the schema."""
        errors = []

        if not isinstance(data, dict):
            errors.append("Expected object")
            return errors

        # Check required properties
        required = schema.get("required", [])
        for field in required:
            if field not in data:
                errors.append(f"Required property missing: {field}")

        # Validate properties
        properties = schema.get("properties", {})
        for field, field_schema in properties.items():
            if field in data:
                field_errors = self._validate_against_schema(data[field], field_schema)
                errors.extend([f"{field}: {e}" for e in field_errors])

        return errors

    def _validate_array(self, data: Any, schema: Dict[str, Any]) -> List[str]:
        """Validate an array against the schema."""
        errors = []

        if not isinstance(data, list):
            errors.append("Expected array")
            return errors

        # Check min/max items
        min_items = schema.get("minItems", 0)
        max_items = schema.get("maxItems", float('inf'))

        if len(data) < min_items:
            errors.append(f"Array has too few items: {len(data)} < {min_items}")

        if len(data) > max_items:
            errors.append(f"Array has too many items: {len(data)} > {max_items}")

        # Validate items
        item_schema = schema.get("items")
        if item_schema:
            for i, item in enumerate(data):
                item_errors = self._validate_against_schema(item, item_schema)
                errors.extend([f"Item {i}: {e}" for e in item_errors])

        return errors
