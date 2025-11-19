"""
Dice rolling utilities for D&D-style tabletop gaming.

Provides basic dice rolling functionality with advantage/disadvantage mechanics
commonly used in D&D 5th edition and similar systems.
"""

import random
from typing import List


def roll(dice_type: int, number_of_dice: int) -> int:
    """
    Roll multiple dice and return the sum.
    
    Simulates rolling physical dice by generating random numbers between
    1 and dice_type for each die, then summing the results.
    Prints the individual rolls and total for transparency.
    
    Args:
        dice_type: The maximum value of each die (e.g., 6 for d6, 20 for d20)
        number_of_dice: How many dice to roll
        
    Returns:
        The sum of all dice rolled
        
    Examples:
        >>> roll(6, 2)  # Roll 2d6
        Rolling 2d6: [3, 5] = 8
        8
        
        >>> roll(20, 1)  # Roll 1d20
        Rolling 1d20: [15] = 15
        15
    """
    rolls: List[int] = []
    total: int = 0
    for _ in range(number_of_dice):
        roll_result: int = random.randint(1, dice_type)
        rolls.append(roll_result)
        total += roll_result
    print(f"Rolling {number_of_dice}d{dice_type}: {rolls} = {total}")
    return total


def roll_with_advantage(dice_type: int) -> int:
    """
    Roll with advantage (roll twice, take the highest result).
    
    Advantage is a D&D 5e mechanic where you roll twice and take the better
    result. This represents favorable circumstances or special abilities.
    
    Args:
        dice_type: The type of die to roll (typically d20 for D&D)
        
    Returns:
        The higher of the two rolls
        
    Example:
        >>> roll_with_advantage(20)  # Roll 2d20, take higher
        Rolling 1d20: [8] = 8
        Rolling 1d20: [15] = 15
        15
    """
    roll1: int = roll(dice_type, 1)
    roll2: int = roll(dice_type, 1)
    return max(roll1, roll2)


def roll_with_disadvantage(dice_type: int) -> int:
    """
    Roll with disadvantage (roll twice, take the lowest result).
    
    Disadvantage is a D&D 5e mechanic where you roll twice and take the worse
    result. This represents unfavorable circumstances or penalties.
    
    Args:
        dice_type: The type of die to roll (typically d20 for D&D)
        
    Returns:
        The lower of the two rolls
        
    Example:
        >>> roll_with_disadvantage(20)  # Roll 2d20, take lower
        Rolling 1d20: [18] = 18
        Rolling 1d20: [7] = 7
        7
    """
    roll1: int = roll(dice_type, 1)
    roll2: int = roll(dice_type, 1)
    return min(roll1, roll2)
