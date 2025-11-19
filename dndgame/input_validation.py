"""
Input validation utilities for user input in the D&D game.

Provides robust validation functions for different types of user input
to prevent crashes and provide better user experience.
"""

from typing import Optional, List, Callable


def get_valid_string(
    prompt: str, 
    min_length: int = 1, 
    max_length: Optional[int] = None,
    allow_empty: bool = False
) -> str:
    """
    Get a valid string input from the user.
    
    Args:
        prompt: The prompt to display to the user
        min_length: Minimum length required (default: 1)
        max_length: Maximum length allowed (default: None for unlimited)
        allow_empty: Whether to allow empty strings (default: False)
        
    Returns:
        Valid string input from the user
        
    Example:
        >>> name = get_valid_string("Enter your name: ", min_length=1, max_length=20)
        Enter your name: 
        Please enter at least 1 character(s).
        Enter your name: Gandalf
        'Gandalf'
    """
    while True:
        user_input = input(prompt).strip()
        
        if allow_empty and len(user_input) == 0:
            return user_input
        
        if len(user_input) < min_length:
            print(f"Please enter at least {min_length} character(s).")
            continue
            
        if max_length is not None and len(user_input) > max_length:
            print(f"Please enter no more than {max_length} character(s).")
            continue
            
        return user_input


def get_valid_choice(
    prompt: str,
    valid_choices: List[str],
    case_sensitive: bool = False
) -> str:
    """
    Get a valid choice from a list of options.
    
    Args:
        prompt: The prompt to display to the user
        valid_choices: List of valid choices
        case_sensitive: Whether choices are case-sensitive (default: False)
        
    Returns:
        Valid choice from the user (in original case from valid_choices)
        
    Example:
        >>> choice = get_valid_choice("Choose (y/n): ", ["y", "n"])
        Choose (y/n): maybe
        Invalid choice. Please choose from: y, n
        Choose (y/n): Y
        'y'
    """
    if not case_sensitive:
        choice_map = {choice.lower(): choice for choice in valid_choices}
        display_choices = valid_choices
    else:
        choice_map = {choice: choice for choice in valid_choices}
        display_choices = valid_choices
    
    while True:
        user_input = input(prompt).strip()
        
        search_input = user_input.lower() if not case_sensitive else user_input
        
        if search_input in choice_map:
            return choice_map[search_input]
        
        choices_str = ", ".join(display_choices)
        print(f"Invalid choice. Please choose from: {choices_str}")


def get_valid_integer(
    prompt: str,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None
) -> int:
    """
    Get a valid integer input from the user.
    
    Args:
        prompt: The prompt to display to the user
        min_value: Minimum allowed value (default: None for unlimited)
        max_value: Maximum allowed value (default: None for unlimited)
        
    Returns:
        Valid integer input from the user
        
    Example:
        >>> num = get_valid_integer("Enter choice (1-3): ", min_value=1, max_value=3)
        Enter choice (1-3): abc
        Please enter a valid number.
        Enter choice (1-3): 0
        Please enter a number between 1 and 3.
        Enter choice (1-3): 2
        2
    """
    while True:
        user_input = input(prompt).strip()
        
        try:
            value = int(user_input)
        except ValueError:
            print("Please enter a valid number.")
            continue
        
        if min_value is not None and value < min_value:
            if max_value is not None:
                print(f"Please enter a number between {min_value} and {max_value}.")
            else:
                print(f"Please enter a number greater than or equal to {min_value}.")
            continue
            
        if max_value is not None and value > max_value:
            if min_value is not None:
                print(f"Please enter a number between {min_value} and {max_value}.")
            else:
                print(f"Please enter a number less than or equal to {max_value}.")
            continue
            
        return value


def get_valid_menu_choice(
    prompt: str,
    num_options: int,
    option_labels: Optional[List[str]] = None
) -> int:
    """
    Get a valid menu choice from 1 to num_options.
    
    Args:
        prompt: The prompt to display to the user
        num_options: Number of menu options available
        option_labels: Optional list of option descriptions for error messages
        
    Returns:
        Valid menu choice as integer (1-based)
        
    Example:
        >>> choice = get_valid_menu_choice("Choose an option (1-3): ", 3)
        Choose an option (1-3): 0
        Please enter a number between 1 and 3.
        Choose an option (1-3): 2
        2
    """
    while True:
        user_input = input(prompt).strip()
        
        try:
            choice = int(user_input)
            if 1 <= choice <= num_options:
                return choice
            else:
                if option_labels:
                    print(f"Please choose a valid option (1-{num_options}):")
                    # Use enumerate and join for functional approach to printing options
                    options_text = '\\n'.join(f"  {i}. {label}" for i, label in enumerate(option_labels, 1))
                    print(options_text)
                else:
                    print(f"Please enter a number between 1 and {num_options}.")
        except ValueError:
            print("Please enter a valid number.")


def confirm_action(prompt: str = "Are you sure? (y/n): ") -> bool:
    """
    Get a yes/no confirmation from the user.
    
    Args:
        prompt: The confirmation prompt (default: "Are you sure? (y/n): ")
        
    Returns:
        True if user confirms (y/yes), False otherwise (n/no)
        
    Example:
        >>> if confirm_action("Delete character? "):
        ...     print("Character deleted")
        Delete character? maybe
        Invalid choice. Please choose from: y, n, yes, no
        Delete character? y
        Character deleted
    """
    valid_yes = ["y", "yes"]
    valid_no = ["n", "no"]
    all_choices = valid_yes + valid_no
    
    choice = get_valid_choice(prompt, all_choices, case_sensitive=False)
    return choice.lower() in valid_yes