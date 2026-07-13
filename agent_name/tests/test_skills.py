"""
Tests for Skills.

This module contains unit tests for all skill implementations.
"""

import pytest
from unittest.mock import Mock, patch

from agent_name.skills import (
    BaseSkill,
    AnalysisSkill,
    ReasoningSkill,
    ValidationSkill
)


class TestBaseSkill:
    """Test suite for BaseSkill."""

    def test_base_skill_initialization(self):
        """Test base skill initialization."""
        skill = BaseSkill({"test": "value"})
        assert skill.config == {"test": "value"}
        assert skill.skill_id is not None
        assert skill.name == "baseskill"

    def test_base_skill_abstract_methods(self):
        """Test base skill abstract methods."""
        skill = BaseSkill()

        with pytest.raises(NotImplementedError):
            skill.execute({})

    def test_base_skill_validate_parameters(self):
        """Test base skill validate_parameters method."""
        skill = BaseSkill()
        assert skill.validate_parameters({}) is True

    def test_base_skill_get_metadata(self):
        """Test base skill get_metadata method."""
        skill = BaseSkill({"test": "value"})
        metadata = skill.get_metadata()
        assert "id" in metadata
        assert "name" in metadata
        assert "class" in metadata
        assert "config" in metadata


class TestAnalysisSkill:
    """Test suite for AnalysisSkill."""

    def test_analysis_skill_initialization(self):
        """Test analysis skill initialization."""
        skill = AnalysisSkill({"timeout": 5, "model": "gpt-3.5"})
        assert skill.analysis_timeout == 5
        assert skill.model == "gpt-3.5"

    def test_analysis_skill_execute(self):
        """Test analysis skill execute method."""
        skill = AnalysisSkill()
        parameters = {
            "input": {"data": "test data"},
            "type": "general",
            "options": {"detail": "high"}
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert result["skill"] == "analysis"
        assert "result" in result
        assert "metadata" in result

    def test_analysis_skill_code_analysis(self):
        """Test analysis skill code analysis."""
        skill = AnalysisSkill()
        parameters = {
            "input": {"code": "def test(): pass"},
            "type": "code",
            "options": {}
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert "code_analysis" in result["result"]

    def test_analysis_skill_task_analysis(self):
        """Test analysis skill task analysis."""
        skill = AnalysisSkill()
        parameters = {
            "input": {"task": "Build a web app"},
            "type": "task",
            "options": {}
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert "task_analysis" in result["result"]

    def test_analysis_skill_data_analysis(self):
        """Test analysis skill data analysis."""
        skill = AnalysisSkill()
        parameters = {
            "input": {"values": [1, 2, 3, 4, 5]},
            "type": "data",
            "options": {}
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert "data_analysis" in result["result"]

    def test_analysis_skill_validation(self):
        """Test analysis skill validation."""
        skill = AnalysisSkill()

        # Valid parameters
        assert skill.validate_parameters({"input": "test"}) is True

        # Invalid parameters (missing input)
        assert skill.validate_parameters({}) is False


class TestReasoningSkill:
    """Test suite for ReasoningSkill."""

    def test_reasoning_skill_initialization(self):
        """Test reasoning skill initialization."""
        skill = ReasoningSkill({
            "max_steps": 10,
            "strategy": "deductive"
        })
        assert skill.max_steps == 10
        assert skill.strategy == "deductive"

    def test_reasoning_skill_execute(self):
        """Test reasoning skill execute method."""
        skill = ReasoningSkill()
        parameters = {
            "problem": {"description": "Solve this problem"},
            "context": {"info": "context info"},
            "strategy": "step_by_step"
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert result["skill"] == "reasoning"
        assert "result" in result

    def test_reasoning_skill_step_by_step(self):
        """Test reasoning skill step-by-step strategy."""
        skill = ReasoningSkill({"max_steps": 3})
        parameters = {
            "problem": {"description": "Test problem"},
            "context": {},
            "strategy": "step_by_step"
        }
        result = skill.execute(parameters)

        assert result["result"]["approach"] == "step_by_step"
        assert len(result["result"]["steps"]) == 3

    def test_reasoning_skill_deductive(self):
        """Test reasoning skill deductive strategy."""
        skill = ReasoningSkill()
        parameters = {
            "problem": {"description": "Test problem"},
            "context": {},
            "strategy": "deductive"
        }
        result = skill.execute(parameters)

        assert result["result"]["approach"] == "deductive"
        assert "premises" in result["result"]

    def test_reasoning_skill_inductive(self):
        """Test reasoning skill inductive strategy."""
        skill = ReasoningSkill()
        parameters = {
            "problem": {"description": "Test problem"},
            "context": {},
            "strategy": "inductive"
        }
        result = skill.execute(parameters)

        assert result["result"]["approach"] == "inductive"
        assert "observations" in result["result"]

    def test_reasoning_skill_validation(self):
        """Test reasoning skill validation."""
        skill = ReasoningSkill()

        # Valid parameters
        assert skill.validate_parameters({"problem": "test"}) is True

        # Invalid parameters (missing problem)
        assert skill.validate_parameters({}) is False


class TestValidationSkill:
    """Test suite for ValidationSkill."""

    def test_validation_skill_initialization(self):
        """Test validation skill initialization."""
        skill = ValidationSkill({
            "strict_mode": False,
            "check_types": False,
            "check_values": True
        })
        assert skill.strict_mode is False
        assert skill.check_types is False
        assert skill.check_values is True

    def test_validation_skill_execute(self):
        """Test validation skill execute method."""
        skill = ValidationSkill()
        parameters = {
            "data": {"field1": "value1", "field2": 123},
            "rules": [
                {"field": "field1", "condition": {"op": "eq", "value": "value1"}}
            ]
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert result["skill"] == "validation"
        assert result["valid"] is True

    def test_validation_skill_with_schema(self):
        """Test validation skill with schema."""
        skill = ValidationSkill()
        parameters = {
            "data": {"field1": "value1"},
            "schema": {"required": ["field1", "field2"]}
        }
        result = skill.execute(parameters)

        assert result["status"] == "success"
        assert result["valid"] is False  # Missing field2
        assert len(result["result"]["errors"]) > 0

    def test_validation_skill_type_checking(self):
        """Test validation skill type checking."""
        skill = ValidationSkill({"check_types": True})
        parameters = {
            "data": {"string_field": 123}  # Should be string
        }
        result = skill.execute(parameters)

        assert "Unexpected type" in str(result["result"]["errors"])

    def test_validation_skill_value_checking(self):
        """Test validation skill value checking."""
        skill = ValidationSkill({"check_values": True})
        parameters = {
            "data": {"empty_field": ""}  # Empty string
        }
        result = skill.execute(parameters)

        assert "Empty string" in str(result["result"]["errors"])

    def test_validation_skill_validation(self):
        """Test validation skill validation."""
        skill = ValidationSkill()

        # Valid parameters
        assert skill.validate_parameters({"data": "test"}) is True

        # Invalid parameters (missing data)
        assert skill.validate_parameters({}) is False
