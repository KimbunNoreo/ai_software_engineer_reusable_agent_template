"""
Tests for Reasoning Engines.

This module contains unit tests for all reasoning engine implementations.
"""

import pytest
from unittest.mock import Mock, patch

from agent_name.reasoning import (
    BaseReasoning,
    ReactReasoning,
    ChainOfThoughtReasoning,
    TreeOfThoughtsReasoning
)


class TestBaseReasoning:
    """Test suite for BaseReasoning."""

    def test_base_reasoning_initialization(self):
        """Test base reasoning initialization."""
        reasoning = BaseReasoning({"max_iterations": 5})
        assert reasoning.max_iterations == 5
        assert reasoning.max_tokens == 4096  # default
        assert reasoning.temperature == 0.7  # default

    def test_base_reasoning_abstract_methods(self):
        """Test base reasoning abstract methods."""
        reasoning = BaseReasoning()

        with pytest.raises(NotImplementedError):
            reasoning.reason({})

    def test_base_reasoning_format_prompt(self):
        """Test format_prompt method."""
        reasoning = BaseReasoning()
        task = {"task": "test", "data": "value"}
        prompt = reasoning.format_prompt(task)
        assert "test" in prompt
        assert "value" in prompt

    def test_base_reasoning_parse_response(self):
        """Test parse_response method."""
        reasoning = BaseReasoning()
        response = '{"key": "value"}'
        parsed = reasoning.parse_response(response)
        assert parsed == {"key": "value"}

        # Invalid JSON
        response = "Invalid JSON"
        parsed = reasoning.parse_response(response)
        assert "raw_response" in parsed


class TestReactReasoning:
    """Test suite for ReactReasoning."""

    def test_react_reasoning_initialization(self):
        """Test react reasoning initialization."""
        reasoning = ReactReasoning({"max_iterations": 3})
        assert reasoning.max_iterations == 3

    def test_react_reasoning_reason(self):
        """Test react reasoning reason method."""
        reasoning = ReactReasoning({"max_iterations": 2})
        task = {"task": "test task"}
        result = reasoning.reason(task)

        assert result["strategy"] == "react"
        assert "steps" in result
        assert "final_thought" in result
        assert "final_action" in result
        assert "final_observation" in result

    def test_react_reasoning_observation(self):
        """Test react reasoning observation method."""
        reasoning = ReactReasoning()
        task = {"task": "test"}
        observation = reasoning._observe(task)

        assert observation["task"] == task
        assert observation["completed"] is False

    def test_react_reasoning_think(self):
        """Test react reasoning think method."""
        reasoning = ReactReasoning()
        task = {"task": "test"}
        thought = reasoning._think({}, task)

        assert "Analyzing" in thought

    def test_react_reasoning_act(self):
        """Test react reasoning act method."""
        reasoning = ReactReasoning()
        task = {"task": "test"}
        action = reasoning._act("test thought", task)

        assert action["action"] == "execute_skill"
        assert action["skill"] == "analysis"

    def test_react_reasoning_is_complete(self):
        """Test react reasoning is_complete method."""
        reasoning = ReactReasoning()

        # Not complete by default
        assert reasoning._is_complete("", {}, {}) is False

        # Complete when observation says so
        assert reasoning._is_complete("", {}, {"completed": True}) is True


class TestChainOfThoughtReasoning:
    """Test suite for ChainOfThoughtReasoning."""

    def test_cot_reasoning_initialization(self):
        """Test CoT reasoning initialization."""
        reasoning = ChainOfThoughtReasoning()
        assert reasoning.thought_chain == []
        assert reasoning.step_descriptions == []

    def test_cot_reasoning_reason(self):
        """Test CoT reasoning reason method."""
        reasoning = ChainOfThoughtReasoning()
        task = {"task": "test task"}
        result = reasoning.reason(task)

        assert result["strategy"] == "chain_of_thought"
        assert "steps" in result
        assert "thought_chain" in result
        assert "step_descriptions" in result
        assert "final_solution" in result
        assert "review" in result

    def test_cot_reasoning_understand_problem(self):
        """Test CoT reasoning understand_problem method."""
        reasoning = ChainOfThoughtReasoning()
        task = {"task": "test", "requirements": ["req1"], "constraints": ["c1"]}
        understanding = reasoning._understand_problem(task)

        assert understanding["type"] == "understanding"
        assert understanding["problem_statement"] == "test"

    def test_cot_reasoning_decompose(self):
        """Test CoT reasoning decompose method."""
        reasoning = ChainOfThoughtReasoning()
        task = {"task": "test"}
        decomposition = reasoning._decompose({}, task)

        assert decomposition["type"] == "decomposition"
        assert len(decomposition["sub_problems"]) == 4

    def test_cot_reasoning_solve_sub_problem(self):
        """Test CoT reasoning solve_sub_problem method."""
        reasoning = ChainOfThoughtReasoning()
        sub_problem = {"id": "sub1", "description": "test"}
        solution = reasoning._solve_sub_problem(sub_problem, {})

        assert solution["type"] == "sub_problem_solution"
        assert solution["status"] == "completed"

    def test_cot_reasoning_synthesize(self):
        """Test CoT reasoning synthesize method."""
        reasoning = ChainOfThoughtReasoning()
        solutions = [{"solution": "test1"}, {"solution": "test2"}]
        synthesis = reasoning._synthesize(solutions, {})

        assert synthesis["type"] == "synthesis"
        assert "final_solution" in synthesis

    def test_cot_reasoning_review(self):
        """Test CoT reasoning review method."""
        reasoning = ChainOfThoughtReasoning()
        synthesis = {"test": "value"}
        review = reasoning._review(synthesis, {})

        assert review["type"] == "review"
        assert review["verified"] is True


class TestTreeOfThoughtsReasoning:
    """Test suite for TreeOfThoughtsReasoning."""

    def test_tot_reasoning_initialization(self):
        """Test ToT reasoning initialization."""
        reasoning = TreeOfThoughtsReasoning({
            "breadth": 5,
            "depth": 3
        })
        assert reasoning.breadth == 5
        assert reasoning.depth == 3

    def test_tot_reasoning_reason(self):
        """Test ToT reasoning reason method."""
        reasoning = TreeOfThoughtsReasoning({
            "breadth": 2,
            "depth": 2
        })
        task = {"task": "test task"}
        result = reasoning.reason(task)

        assert result["strategy"] == "tree_of_thoughts"
        assert "breadth" in result
        assert "depth" in result
        assert "explored_paths" in result
        assert "best_path" in result

    def test_tot_reasoning_generate_thoughts(self):
        """Test ToT reasoning generate_thoughts method."""
        reasoning = TreeOfThoughtsReasoning()
        node = {"task": {"task": "test"}}

        # Level 0 thoughts
        thoughts = reasoning._generate_thoughts(node, 0)
        assert len(thoughts) == 3

        # Level 1 thoughts
        thoughts = reasoning._generate_thoughts(node, 1)
        assert len(thoughts) == 3

        # Level 2 thoughts
        thoughts = reasoning._generate_thoughts(node, 2)
        assert len(thoughts) == 3

        # Level 3+ thoughts
        thoughts = reasoning._generate_thoughts(node, 3)
        assert len(thoughts) == 3

    def test_tot_reasoning_evaluate_thought(self):
        """Test ToT reasoning evaluate_thought method."""
        reasoning = TreeOfThoughtsReasoning()
        task = {"task": "test"}

        # Test thought with keywords
        score = reasoning._evaluate_thought("Analyze the problem", task)
        assert score >= 0.5

        # Test short thought
        score = reasoning._evaluate_thought("Test", task)
        assert score < 0.7

    def test_tot_reasoning_explore(self):
        """Test ToT reasoning explore method."""
        reasoning = TreeOfThoughtsReasoning({
            "breadth": 2,
            "depth": 2
        })
        node = {"thought": "Start", "task": {"task": "test"}}
        result = reasoning._explore(node, 0)

        assert result is not None
        assert "thought" in result
