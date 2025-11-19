from __future__ import annotations
from typing import Dict
from dndgame.dice import roll
from dndgame.races import get_race


class Character:
    """
    Represents a playable character in a D&D-style game.
    
    A Character has core D&D attributes including the six ability scores
    (STR, DEX, CON, INT, WIS, CHA), hit points, armor class, and racial traits.
    
    Attributes:
        name (str): The character's name
        race (str): The character's race (Human, Elf, Dwarf)
        stats (Dict[str, int]): Ability scores dictionary with keys STR, DEX, CON, INT, WIS, CHA
        base_hp (int): Base hit points before CON modifier
        hp (int): Current hit points
        max_hp (int): Maximum hit points (base_hp + CON modifier)
        level (int): Character level (starts at 1)
        armor_class (int): Armor class for combat (starts at 10)
    
    Example:
        >>> char = Character("Gandalf", "Human", 10)
        >>> char.roll_stats()
        >>> char.apply_racial_bonuses()
        >>> print(f"{char.name} has {char.hp} HP")
    """
    
    def __init__(self, name: str, race: str, base_hp: int) -> None:
        """
        Initialize a new character.
        
        Args:
            name: The character's name
            race: The character's race (Human, Elf, or Dwarf)
            base_hp: Base hit points before racial/ability modifiers
            
        Example:
            >>> char = Character("Aragorn", "Human", 12)
        """
        self.name: str = name
        self.race: str = race
        self.stats: Dict[str, int] = {}
        self.base_hp: int = base_hp
        self.hp: int = 0
        self.max_hp: int = 0
        self.level: int = 1
        self.armor_class: int = 10

    def get_modifier(self, stat: str) -> int:
        """
        Calculate ability modifier from an ability score.
        
        D&D ability modifiers are calculated as (score - 10) // 2.
        This converts ability scores (8-20 range) to modifiers (-1 to +5).
        
        Args:
            stat: The ability score name (STR, DEX, CON, INT, WIS, CHA)
            
        Returns:
            The modifier value for the given ability score
            
        Example:
            >>> char.stats['STR'] = 16
            >>> char.get_modifier('STR')  # Returns 3
        """
        return (self.stats[stat] - 10) // 2

    def roll_stats(self) -> None:
        """
        Roll all six ability scores using 3d6 for each.
        
        Rolls STR, DEX, CON, INT, WIS, and CHA using dice.roll(6, 3).
        Also calculates max_hp and current hp based on CON modifier.
        Prints rolling progress to console.
        
        Example:
            >>> char.roll_stats()
            Rolling stats...
            Rolling STR...
            Rolling 3d6: [4, 2, 6] = 12
            ... (continues for all stats)
        """
        print("Rolling stats...\n")
        stats = ["STR", "DEX", "CON", "INT", "WIS", "CHA"]
        for stat in stats:
            print(f"Rolling {stat}...")
            self.stats[stat] = roll(6, 3)

        self.max_hp = self.base_hp + self.get_modifier("CON")
        self.hp = self.max_hp

    def apply_racial_bonuses(self) -> None:
        """
        Apply racial ability score bonuses based on character race.
        
        Uses the race configuration system to apply bonuses dynamically.
        This allows for easy addition of new races without code changes.
        
        Should be called after roll_stats() to apply bonuses to rolled scores.
        
        Example:
            >>> char = Character("Gimli", "Dwarf", 10)
            >>> char.roll_stats()
            >>> char.apply_racial_bonuses()  # CON gets +2 bonus
        """
        race_config = get_race(self.race)
        race_config.apply_bonuses(self.stats)
