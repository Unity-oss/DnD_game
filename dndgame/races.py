"""
Character race definitions and configuration for the D&D game.

Provides a centralized system for defining character races with their
ability score bonuses, descriptions, and other racial traits.
"""

from __future__ import annotations
from typing import Dict, List, NamedTuple


class RacialBonus(NamedTuple):
    """
    Represents a racial bonus to an ability score.
    
    Attributes:
        stat: The ability score to modify (STR, DEX, CON, INT, WIS, CHA)
        bonus: The bonus amount to add to the stat
    """
    stat: str
    bonus: int


class Race:
    """
    Represents a character race with its bonuses and description.
    
    Attributes:
        name: The race's name (e.g., "Human", "Elf")
        description: Brief description of the race's bonuses
        bonuses: List of ability score bonuses for this race
        
    Example:
        >>> human = Race("Human", "+1 to all stats", [
        ...     RacialBonus("STR", 1), RacialBonus("DEX", 1), ...
        ... ])
    """
    
    def __init__(self, name: str, description: str, bonuses: List[RacialBonus]) -> None:
        """
        Initialize a new race.
        
        Args:
            name: The race's name
            description: Short description of racial bonuses for display
            bonuses: List of RacialBonus objects defining stat bonuses
        """
        self.name: str = name
        self.description: str = description
        self.bonuses: List[RacialBonus] = bonuses
    
    def apply_bonuses(self, stats: Dict[str, int]) -> None:
        """
        Apply this race's bonuses to a character's ability scores.
        
        Args:
            stats: Dictionary of ability scores to modify
            
        Example:
            >>> stats = {"STR": 12, "DEX": 14, "CON": 13}
            >>> elf_race.apply_bonuses(stats)
            >>> print(stats["DEX"])  # Now 16 (14 + 2)
        """
        # Apply bonuses using functional approach
        for bonus in self.bonuses:
            if bonus.stat == "ALL":
                # Use map to apply bonus to all stats
                for stat in stats:
                    stats[stat] += bonus.bonus
            else:
                stats[bonus.stat] += bonus.bonus


# Define all available character races
AVAILABLE_RACES: Dict[str, Race] = {
    "Human": Race(
        name="Human",
        description="+1 to all stats",
        bonuses=[RacialBonus("ALL", 1)]
    ),
    "Elf": Race(
        name="Elf", 
        description="+2 DEX",
        bonuses=[RacialBonus("DEX", 2)]
    ),
    "Dwarf": Race(
        name="Dwarf",
        description="+2 CON", 
        bonuses=[RacialBonus("CON", 2)]
    ),
    "Halfling": Race(
        name="Halfling",
        description="+2 DEX, +1 CHA",
        bonuses=[RacialBonus("DEX", 2), RacialBonus("CHA", 1)]
    )
}


def get_race(race_name: str) -> Race:
    """
    Get a race object by name.
    
    Args:
        race_name: The name of the race to retrieve
        
    Returns:
        The Race object for the given name
        
    Raises:
        KeyError: If the race name is not found
        
    Example:
        >>> elf = get_race("Elf")
        >>> print(elf.description)
        +2 DEX
    """
    return AVAILABLE_RACES[race_name]


def get_race_names() -> List[str]:
    """
    Get a list of all available race names.
    
    Returns:
        List of race names that can be selected
        
    Example:
        >>> races = get_race_names()
        >>> print(races)
        ['Human', 'Elf', 'Dwarf', 'Halfling']
    """
    return list(AVAILABLE_RACES.keys())