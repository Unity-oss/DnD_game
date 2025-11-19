"""
Base Entity class for all combatants in the D&D game.

Provides common attributes and methods shared by both player characters
and enemies, including combat stats, health management, and ability calculations.
"""

from __future__ import annotations
from typing import Dict, Optional, TYPE_CHECKING
from abc import ABC, abstractmethod

if TYPE_CHECKING:
    from dndgame.weapons import Weapon


class Entity(ABC):
    """
    Abstract base class for all entities that can participate in combat.
    
    Defines the common interface and shared functionality for both
    player characters and enemies, including basic stats, health,
    and combat capabilities.
    
    Attributes:
        name (str): The entity's name
        stats (Dict[str, int]): Ability scores (STR, DEX, CON, INT, WIS, CHA)
        hp (int): Current hit points
        max_hp (int): Maximum hit points
        armor_class (int): Armor class for defense
        level (int): Entity level (affects various calculations)
    """
    
    def __init__(self, name: str, hp: int, armor_class: int = 10, level: int = 1) -> None:
        """
        Initialize a new entity.
        
        Args:
            name: The entity's name
            hp: Starting hit points (also sets max_hp)
            armor_class: Armor class for defense (default: 10)
            level: Entity level (default: 1)
        """
        self.name: str = name
        self.stats: Dict[str, int] = {}
        self.hp: int = hp
        self.max_hp: int = hp
        self.armor_class: int = armor_class
        self.level: int = level
        self.weapon: Optional['Weapon'] = None  # Equipped weapon
    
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
            >>> entity.stats['STR'] = 16
            >>> entity.get_modifier('STR')  # Returns 3
        """
        return self.stats.get(stat, 10) // 2 - 5
    
    def is_alive(self) -> bool:
        """
        Check if the entity is still alive (has > 0 HP).
        
        Returns:
            True if entity has positive HP, False otherwise
        """
        return self.hp > 0
    
    def is_dead(self) -> bool:
        """
        Check if the entity is dead (has <= 0 HP).
        
        Returns:
            True if entity has 0 or negative HP, False otherwise
        """
        return self.hp <= 0
    
    def take_damage(self, damage: int) -> int:
        """
        Apply damage to the entity, reducing HP.
        
        Args:
            damage: Amount of damage to apply
            
        Returns:
            Actual damage taken (may be less than requested if overkill)
        """
        if damage <= 0:
            return 0
        
        actual_damage = min(damage, self.hp)
        self.hp -= actual_damage
        return actual_damage
    
    def heal(self, amount: int) -> int:
        """
        Restore hit points to the entity.
        
        Args:
            amount: Amount of healing to apply
            
        Returns:
            Actual healing done (may be less if already at max HP)
        """
        if amount <= 0:
            return 0
        
        actual_healing = min(amount, self.max_hp - self.hp)
        self.hp += actual_healing
        return actual_healing
    
    def get_attack_bonus(self) -> int:
        """
        Calculate attack bonus for this entity.
        
        Uses weapon modifiers if a weapon is equipped, otherwise uses STR modifier.
        Subclasses can override for specific weapon handling.
        
        Returns:
            Attack bonus to add to attack rolls
        """
        if self.weapon:
            return self.weapon.get_attack_modifier(
                self.get_modifier('STR'), 
                self.get_modifier('DEX')
            )
        return self.get_modifier('STR')
    
    def get_initiative_bonus(self) -> int:
        """
        Calculate the entity's initiative bonus.
        
        Uses DEX modifier for determining turn order in combat.
        
        Returns:
            Initiative bonus to add to initiative rolls
        """
        return self.get_modifier('DEX')
    
    @abstractmethod
    def get_attack_damage(self) -> int:
        """
        Calculate damage for this entity's attack.
        
        Must be implemented by subclasses to define their attack patterns.
        
        Returns:
            Damage value for a successful attack
        """
        pass
    
    def __str__(self) -> str:
        """String representation showing name and HP status."""
        status = "alive" if self.is_alive() else "dead"
        return f"{self.name} ({self.hp}/{self.max_hp} HP, {status})"
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return f"{self.__class__.__name__}(name='{self.name}', hp={self.hp}/{self.max_hp}, ac={self.armor_class})"
    
    def equip_weapon(self, weapon: Optional['Weapon']) -> None:
        """
        Equip a weapon for this entity.
        
        Args:
            weapon: Weapon to equip, or None to unequip
        """
        self.weapon = weapon
    
    def get_equipped_weapon_name(self) -> str:
        """
        Get the name of the currently equipped weapon.
        
        Returns:
            Weapon name or "Unarmed" if no weapon equipped
        """
        return self.weapon.name if self.weapon else "Unarmed"