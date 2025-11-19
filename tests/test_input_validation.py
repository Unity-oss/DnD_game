"""
Tests for input validation utilities.

Tests various input validation scenarios including edge cases,
invalid inputs, and proper validation behavior.
"""

import pytest
from unittest.mock import patch
from dndgame.input_validation import (
    get_valid_string,
    get_valid_choice,
    get_valid_integer,
    get_valid_menu_choice,
    confirm_action
)


def test_get_valid_string_basic():
    """Test basic string input validation."""
    with patch('builtins.input', return_value='valid_string'):
        result = get_valid_string("Enter text: ")
        assert result == "valid_string"


def test_get_valid_string_whitespace_trimmed():
    """Test that whitespace is trimmed from input."""
    with patch('builtins.input', return_value='  spaced  '):
        result = get_valid_string("Enter text: ")
        assert result == "spaced"


def test_get_valid_string_min_length():
    """Test minimum length validation."""
    with patch('builtins.input', side_effect=['', 'ab', 'abc']) as mock_input:
        result = get_valid_string("Enter text: ", min_length=3)
        assert result == "abc"
        assert mock_input.call_count == 3


def test_get_valid_string_max_length():
    """Test maximum length validation."""
    with patch('builtins.input', side_effect=['toolong', 'ok']) as mock_input:
        result = get_valid_string("Enter text: ", max_length=5)
        assert result == "ok"
        assert mock_input.call_count == 2


def test_get_valid_string_allow_empty():
    """Test allowing empty strings."""
    with patch('builtins.input', return_value=''):
        result = get_valid_string("Enter text: ", allow_empty=True)
        assert result == ""


def test_get_valid_choice_case_insensitive():
    """Test case-insensitive choice validation."""
    with patch('builtins.input', return_value='Y'):
        result = get_valid_choice("Choose: ", ['y', 'n'])
        assert result == 'y'


def test_get_valid_choice_case_sensitive():
    """Test case-sensitive choice validation."""
    with patch('builtins.input', side_effect=['y', 'Y']) as mock_input:
        result = get_valid_choice("Choose: ", ['Y', 'N'], case_sensitive=True)
        assert result == 'Y'
        assert mock_input.call_count == 2


def test_get_valid_choice_invalid_then_valid():
    """Test invalid choice followed by valid choice."""
    with patch('builtins.input', side_effect=['invalid', 'y']) as mock_input:
        result = get_valid_choice("Choose: ", ['y', 'n'])
        assert result == 'y'
        assert mock_input.call_count == 2


def test_get_valid_integer_basic():
    """Test basic integer input validation."""
    with patch('builtins.input', return_value='42'):
        result = get_valid_integer("Enter number: ")
        assert result == 42


def test_get_valid_integer_invalid_then_valid():
    """Test invalid integer input followed by valid input."""
    with patch('builtins.input', side_effect=['not_a_number', '123']) as mock_input:
        result = get_valid_integer("Enter number: ")
        assert result == 123
        assert mock_input.call_count == 2


def test_get_valid_integer_range_validation():
    """Test integer range validation."""
    with patch('builtins.input', side_effect=['0', '11', '5']) as mock_input:
        result = get_valid_integer("Enter number: ", min_value=1, max_value=10)
        assert result == 5
        assert mock_input.call_count == 3


def test_get_valid_integer_min_only():
    """Test integer minimum value validation."""
    with patch('builtins.input', side_effect=['-1', '5']) as mock_input:
        result = get_valid_integer("Enter number: ", min_value=0)
        assert result == 5
        assert mock_input.call_count == 2


def test_get_valid_integer_max_only():
    """Test integer maximum value validation."""
    with patch('builtins.input', side_effect=['100', '5']) as mock_input:
        result = get_valid_integer("Enter number: ", max_value=10)
        assert result == 5
        assert mock_input.call_count == 2


def test_get_valid_menu_choice_basic():
    """Test basic menu choice validation."""
    with patch('builtins.input', return_value='2'):
        result = get_valid_menu_choice("Choose: ", 3)
        assert result == 2


def test_get_valid_menu_choice_invalid_then_valid():
    """Test invalid menu choice followed by valid choice."""
    with patch('builtins.input', side_effect=['0', '4', '2']) as mock_input:
        result = get_valid_menu_choice("Choose: ", 3)
        assert result == 2
        assert mock_input.call_count == 3


def test_get_valid_menu_choice_with_labels():
    """Test menu choice with option labels."""
    labels = ['Option A', 'Option B', 'Option C']
    with patch('builtins.input', side_effect=['5', '2']) as mock_input:
        result = get_valid_menu_choice("Choose: ", 3, labels)
        assert result == 2
        assert mock_input.call_count == 2


def test_get_valid_menu_choice_non_numeric():
    """Test non-numeric menu choice input."""
    with patch('builtins.input', side_effect=['abc', '2']) as mock_input:
        result = get_valid_menu_choice("Choose: ", 3)
        assert result == 2
        assert mock_input.call_count == 2


def test_confirm_action_yes():
    """Test confirmation with yes response."""
    with patch('builtins.input', return_value='y'):
        result = confirm_action("Confirm? ")
        assert result is True


def test_confirm_action_no():
    """Test confirmation with no response."""
    with patch('builtins.input', return_value='n'):
        result = confirm_action("Confirm? ")
        assert result is False


def test_confirm_action_yes_full():
    """Test confirmation with full 'yes' response."""
    with patch('builtins.input', return_value='yes'):
        result = confirm_action("Confirm? ")
        assert result is True


def test_confirm_action_no_full():
    """Test confirmation with full 'no' response."""
    with patch('builtins.input', return_value='no'):
        result = confirm_action("Confirm? ")
        assert result is False


def test_confirm_action_case_insensitive():
    """Test confirmation is case insensitive."""
    with patch('builtins.input', return_value='Y'):
        result = confirm_action("Confirm? ")
        assert result is True


def test_confirm_action_invalid_then_valid():
    """Test invalid confirmation followed by valid response."""
    with patch('builtins.input', side_effect=['maybe', 'y']) as mock_input:
        result = confirm_action("Confirm? ")
        assert result is True
        assert mock_input.call_count == 2


def test_confirm_action_default_prompt():
    """Test confirmation with default prompt."""
    with patch('builtins.input', return_value='y'):
        result = confirm_action()
        assert result is True


# Integration tests for edge cases
def test_get_valid_string_empty_after_strip():
    """Test string that becomes empty after stripping whitespace."""
    with patch('builtins.input', side_effect=['   ', 'valid']) as mock_input:
        result = get_valid_string("Enter text: ", min_length=1)
        assert result == "valid"
        assert mock_input.call_count == 2


def test_get_valid_integer_whitespace():
    """Test integer input with whitespace."""
    with patch('builtins.input', return_value='  42  '):
        result = get_valid_integer("Enter number: ")
        assert result == 42


def test_get_valid_choice_whitespace():
    """Test choice input with whitespace."""
    with patch('builtins.input', return_value='  y  '):
        result = get_valid_choice("Choose: ", ['y', 'n'])
        assert result == 'y'