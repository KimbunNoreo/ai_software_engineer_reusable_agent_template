"""
Type Validator Implementation.

This validator checks data types and ensures they match expectations.
"""

from typing import Dict, Any, List, Type
import logging

from .base import BaseValidator


class TypeValidator(BaseValidator):
    """
    Type validator.

    This validator ensures data has the correct types.
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.type_map = config.get("type_map", {})
        self.strict_mode = config.get("strict_mode", True)
        self.allowed_none = config.get("allowed_none", False)
        self.logger.info("TypeValidator initialized")

    def validate(self, data: Any) -> Dict[str, Any]:
        """
        Validate data types.

        Args:
            data: Data to validate

        Returns:
            Dict[str, Any]: Validation result
        """
        self.logger.info("Validating data types")

        errors = []

        if isinstance(data, dict):
            # Validate dictionary fields
            for field, expected_type in self.type_map.items():
                if field in data:
                    if not self._check_type(data[field], expected_type):
                        errors.append(
                            f"Field {field} expected type {expected_type}, got {type(data[field])}"
                        )
                elif not self.allowed_none:
                    errors.append(f"Required field missing: {field}")
        elif not self._check_type(data, self.type_map.get("_default", "any")):
            errors.append(f"Expected type {self.type_map.get('_default', 'any')}, got {type(data)}")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": [],
            "summary": "Type validation passed" if not errors else f"Type validation failed: {len(errors)} errors"
        }

    def _check_type(self, value: Any, expected_type: str) -> bool:
        """
        Check if a value matches an expected type.

        Args:
            value: Value to check
            expected_type: Expected type name

        Returns:
            bool: True if types match
        """
        if expected_type == "any":
            return True
        elif expected_type == "string":
            return isinstance(value, str)
        elif expected_type == "integer":
            return isinstance(value, int)
        elif expected_type == "number":
            return isinstance(value, (int, float))
        elif expected_type == "boolean":
            return isinstance(value, bool)
        elif expected_type == "list":
            return isinstance(value, list)
        elif expected_type == "dict":
            return isinstance(value, dict)
        elif expected_type == "none":
            return value is None
        elif expected_type == "string_or_none":
            return value is None or isinstance(value, str)
        elif expected_type == "integer_or_none":
            return value is None or isinstance(value, int)
        elif expected_type == "number_or_none":
            return value is None or isinstance(value, (int, float))
        else:
            return True
