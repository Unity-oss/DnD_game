"""
Spell system for D&D-style magic mechanics.

Provides classes for individual spells and spellbooks to manage collections
of spells with level-based filtering for spellcasters.
"""

from __future__ import annotations
from typing import List, Any


class Spell:
    """
    Represents a single magical spell in a D&D-style system.
    
    Each spell has a name, level (1-9), school of magic, and power rating.
    The spell level determines when a character can learn/cast it.
    
    Attributes:
        name (str): The spell's name (e.g., "Fireball", "Magic Missile")
        level (int): Spell level from 1-9 (cantrips are level 0)
        school (str): School of magic (Evocation, Illusion, etc.)
        spell_power (int): Relative power rating for damage/effectiveness
        
    Example:
        >>> fireball = Spell("Fireball", 3, "Evocation", 8)
        >>> print(f"{fireball.name} is a level {fireball.level} spell")
        Fireball is a level 3 spell
    """
    
    def __init__(self, name: str, level: int, school: str, spell_power: int) -> None:
        """
        Initialize a new spell.
        
        Args:
            name: The spell's name
            level: Spell level (1-9, with 0 for cantrips)
            school: School of magic (Evocation, Illusion, Necromancy, etc.)
            spell_power: Power rating for damage or effect strength
            
        Example:
            >>> magic_missile = Spell("Magic Missile", 1, "Evocation", 3)
        """
        self.name: str = name
        self.level: int = level
        self.school: str = school
        self.spell_power: int = spell_power

    def cast(self, caster: Any, target: Any) -> None:
        """
        Cast the spell with a caster and target.
        
        Currently a placeholder for future spell effect implementation.
        Will eventually handle damage, healing, buffs, etc.
        
        Args:
            caster: The character casting the spell
            target: The target of the spell (can be self, enemy, or area)
            
        Example:
            >>> spell.cast(wizard, goblin)
            # Future: Apply spell effects to target
        """
        pass


class SpellBook:
    """
    A collection of spells that a character knows or has access to.
    
    Manages a list of spells and provides filtering by level to determine
    which spells a character can cast based on their caster level.
    
    Attributes:
        spells (List[Spell]): List of all spells in the spellbook
        
    Example:
        >>> spellbook = SpellBook()
        >>> spellbook.add_spell(Spell("Magic Missile", 1, "Evocation", 3))
        >>> available = spellbook.get_available_spells(1)  # Level 1 caster
    """
    
    def __init__(self) -> None:
        """
        Initialize an empty spellbook.
        
        Example:
            >>> wizard_spells = SpellBook()
        """
        self.spells: List[Spell] = []

    def add_spell(self, spell: Spell) -> None:
        """
        Add a spell to the spellbook.
        
        Args:
            spell: The spell to add to the collection
            
        Example:
            >>> spellbook.add_spell(Spell("Shield", 1, "Abjuration", 2))
        """
        self.spells.append(spell)

    def get_available_spells(self, spell_level: int) -> List[Spell]:
        """
        Get all spells that can be cast at the given caster level.
        
        Returns spells with level <= spell_level, allowing lower-level
        spells to be cast by higher-level casters.
        
        Args:
            spell_level: Maximum spell level the caster can use
            
        Returns:
            List of spells the caster can cast
            
        Example:
            >>> # Level 3 caster can cast level 1, 2, and 3 spells
            >>> available = spellbook.get_available_spells(3)
            >>> for spell in available:
            ...     print(f"Can cast: {spell.name} (level {spell.level})")
        """
        available: List[Spell] = []
        for spell in self.spells:
            if spell.level <= spell_level:
                available.append(spell)
        return available
