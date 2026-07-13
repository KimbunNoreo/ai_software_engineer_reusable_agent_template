"""
Tests for Validators.

This module contains unit tests for all validator implementations.
"""

import pytest
import json
from pathlib import Path
from unittest.mock import patch, Mock

from agent_name.validators import (
    BaseValidator,
    InputValidator,
    OutputValidator,
    SchemaValidator,
    TypeValidator
)


class TestBaseValidator:
    """Test suite for BaseValidator."""

    def test_base_validator_initialization(self):
        """Test base validator initialization."""
        validator = BaseValidator({"test": "value"})
        assert validator.config == {"test": "value"}

    def test_base_validator_abstract_methods(self):
        """Test base validator abstract methods."""
        validator = BaseValidator()

        with pytest.raises(NotImplementedError):
            validator.validate({})

    def test_base_validator_get_metadata(self):
        """Test base validator get_metadata method."""
        validator = BaseValidator({"test": "value"})
        metadata = validator.get_metadata()
        assert "name" in metadata
        assert "config" in metadata


class TestInputValidator:
    """Test suite for InputValidator."""

    def test_input_validator_initialization(self):
        """Test input validator initialization."""
        validator = InputValidator({
            "strict_mode": False,
            "schema_path": "schemas/input.json"
        })
        assert validator.strict_mode is False
        assert validator.schema_path == "schemas/input.json"

    def test_input_validator_validate_valid(self):
        """Test input validator with valid data."""
        validator = InputValidator()
        data = {"task": "test task"}
        result = validator.validate(data)

        assert result["valid"] is True
        assert len(result["errors"]) == 0

    def test_input_validator_validate_invalid_type(self):
        """Test input validator with invalid type."""
        validator = InputValidator()
        result = validator.validate("not a dict")

        assert result["valid"] is False
        assert len(result["errors"]) > 0

    def test_input_validator_validate_missing_field(self):
        """Test input validator with missing field."""
        validator = InputValidator()
        data = {"other": "value"}
        result = validator.validate(data)

        assert result["valid"] is False
        assert "Required field missing: task" in result["errors"]

    def test_input_validator_validate_invalid_task_type(self):
        """Test input validator with invalid task type."""
        validator = InputValidator()
        data = {"task": 123}  # Should be string
        result = validator.validate(data)

        assert result["valid"] is False
        assert "Task must be a string" in result["errors"]


class TestOutputValidator:
    """Test suite for OutputValidator."""

    def test_output_validator_initialization(self):
        """Test output validator initialization."""
        validator = OutputValidator({
            "strict_mode": False,
            "required_fields": ["status", "data"]
        })
        assert validator.strict_mode is False
        assert validator.required_fields == ["status", "data"]

    def test_output_validator_validate_valid(self):
        """Test output validator with valid data."""
        validator = OutputValidator()
        data = {"status": "success", "data": "test"}
        result = validator.validate(data)

        assert result["valid"] is True
        assert len(result["errors"]) == 0

    def test_output_validator_validate_invalid_type(self):
        """Test output validator with invalid type."""
        validator = OutputValidator()
        result = validator.validate("not a dict")

        assert result["valid"] is False
        assert len(result["errors"]) > 0

    def test_output_validator_validate_missing_field(self):
        """Test output validator with missing field."""
        validator = OutputValidator()
        data = {"status": "success"}
        result = validator.validate(data)

        assert result["valid"] is False
        assert "Required field missing: result" in result["errors"]  # result is required

    def test_output_validator_validate_invalid_status(self):
        """Test output validator with invalid status."""
        validator = OutputValidator()
        data = {"status": "invalid", "result": "test"}
        result = validator.validate(data)

        assert result["valid"] is False
        assert "Invalid status: invalid" in result["errors"]

    def test_output_validator_validate_warnings(self):
        """Test output validator with warnings."""
        validator = OutputValidator()

        # Status is error but no error message
        data = {"status": "error"}
        result = validator.validate(data)

        assert result["valid"] is False
        assert len(result["warnings"]) > 0


class TestSchemaValidator:
    """Test suite for SchemaValidator."""

    def test_schema_validator_initialization(self):
        """Test schema validator initialization."""
        validator = SchemaValidator({
            "schema_path": "schemas/test.json",
            "strict_mode": True
        })
        assert validator.schema_path == "schemas/test.json"
        assert validator.strict_mode is True

    def test_schema_validator_no_schema(self):
        """Test schema validator with no schema."""
        validator = SchemaValidator()
        data = {"test": "value"}
        result = validator.validate(data)

        assert result["valid"] is True
        assert "No schema defined" in result["warnings"]

    def test_schema_validator_with_schema(self):
        """Test schema validator with schema."""
        schema = {
            "type": "object",
            "required": ["field1"],
            "properties": {
                "field1": {"type": "string"},
                "field2": {"type": "integer"}
            }
        }
        validator = SchemaValidator({"schema": schema})

        # Valid data
        data = {"field1": "value1", "field2": 123}
        result = validator.validate(data)
        assert result["valid"] is True

        # Invalid data
        data = {"field2": "not_an_integer"}
        result = validator.validate(data)
        assert result["valid"] is False

    def test_schema_validator_load_schema_file(self, tmp_path):
        """Test schema validator loading schema from file."""
        # Create a temporary schema file
        schema_file = tmp_path / "schema.json"
        schema = {"type": "object", "required": ["test"]}
        with open(schema_file, "w") as f:
            json.dump(schema, f)

        validator = SchemaValidator({"schema_path": str(schema_file)})
        data = {"test": "value"}
        result = validator.validate(data)

        assert result["valid"] is True

    def test_schema_validator_array_validation(self):
        """Test schema validator with array validation."""
        schema = {
            "type": "array",
            "minItems": 1,
            "maxItems": 3,
            "items": {"type": "string"}
        }
        validator = SchemaValidator({"schema": schema})

        # Valid array
        data = ["item1", "item2"]
        result = validator.validate(data)
        assert result["valid"] is True

        # Too many items
        data = ["item1", "item2", "item3", "item4"]
        result = validator.validate(data)
        assert result["valid"] is False

        # Invalid items
        data = ["item1", 123]
        result = validator.validate(data)
        assert result["valid"] is False


class TestTypeValidator:
    """Test suite for TypeValidator."""

    def test_type_validator_initialization(self):
        """Test type validator initialization."""
        validator = TypeValidator({
            "type_map": {"field1": "string", "field2": "integer"},
            "strict_mode": True,
            "allowed_none": False
        })
        assert validator.type_map == {"field1": "string", "field2": "integer"}
        assert validator.strict_mode is True
        assert validator.allowed_none is False

    def test_type_validator_validate_valid(self):
        """Test type validator with valid data."""
        validator = TypeValidator({
            "type_map": {"name": "string", "age": "integer"}
        })
        data = {"name": "John", "age": 30}
        result = validator.validate(data)

        assert result["valid"] is True
        assert len(result["errors"]) == 0

    def test_type_validator_validate_invalid_types(self):
        """Test type validator with invalid types."""
        validator = TypeValidator({
            "type_map": {"name": "string", "age": "integer"}
        })
        data = {"name": 123, "age": "thirty"}  # Wrong types
        result = validator.validate(data)

        assert result["valid"] is False
        assert len(result["errors"]) == 2

    def test_type_validator_missing_fields(self):
        """Test type validator with missing fields."""
        validator = TypeValidator({
            "type_map": {"name": "string", "age": "integer"},
            "allowed_none": False
        })
        data = {"name": "John"}  # Missing age
        result = validator.validate(data)

        assert result["valid"] is False
        assert "Required field missing: age" in result["errors"]

    def test_type_validator_allowed_none(self):
        """Test type validator with allowed none."""
        validator = TypeValidator({
            "type_map": {"name": "string_or_none", "age": "integer_or_none"},
            "allowed_none": True
        })
        data = {"name": None, "age": None}
        result = validator.validate(data)

        assert result["valid"] is True

    def test_type_validator_default_type(self):
        """Test type validator with default type."""
        validator = TypeValidator({
            "type_map": {"_default": "string"}
        })

        # Valid
        data = "test_string"
        result = validator.validate(data)
        assert result["valid"] is True

        # Invalid
        data = 123
        result = validator.validate(data)
        assert result["valid"] is False

    def test_type_validator_any_type(self):
        """Test type validator with any type."""
        validator = TypeValidator({
            "type_map": {"_default": "any"}
        })

        data = {"anything": "works"}
        result = validator.validate(data)
        assert result["valid"] is True

        data = 123
        result = validator.validate(data)
        assert result["valid"] is True

    def test_type_validator_type_list(self):
        """Test type validator with list type."""
        validator = TypeValidator({
            "type_map": {"items": "list"}
        })
        data = {"items": ["item1", "item2"]}
        result = validator.validate(data)
        assert result["valid"] is True

        data = {"items": "not_a_list"}
        result = validator.validate(data)
        assert result["valid"] is False
