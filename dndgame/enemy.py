"""
Enemy classes for the D&D game.

Provides Enemy class and specific enemy types like Goblin
with predefined stats and AI behaviors.
"""

from __future__ import annotations
from typing import Dict, Optional
from dndgame.entity import Entity
from dndgame.dice import roll


class Enemy(Entity):
    """
    Base class for all enemy creatures.
    
    Extends Entity with enemy-specific behavior like AI decision making
    and predefined stat blocks for common monsters.
    
    Attributes:
        enemy_type (str): Type of enemy (e.g., "Goblin", "Orc")
        challenge_rating (float): Difficulty rating for the enemy
    """
    
    def __init__(
        self, 
        name: str, 
        enemy_type: str, 
        hp: int, 
        armor_class: int = 10, 
        level: int = 1,
        challenge_rating: float = 0.25
    ) -> None:
        """
        Initialize a new enemy.
        
        Args:
            name: The enemy's name (e.g., "Goblin Warrior")
            enemy_type: Type of enemy for identification
            hp: Hit points
            armor_class: Armor class for defense
            level: Enemy level
            challenge_rating: CR for difficulty assessment
        """
        super().__init__(name, hp, armor_class, level)
        self.enemy_type: str = enemy_type
        self.challenge_rating: float = challenge_rating
        
        # Initialize default stats if not set by subclass
        if not hasattr(self, 'stats') or not self.stats:
            self.stats = {
                'STR': 10,
                'DEX': 10,
                'CON': 10,
                'INT': 10,
                'WIS': 10,
                'CHA': 10
            }
    
    def get_attack_damage(self) -> int:
        """
        Calculate damage for enemy attack.
        
        Base implementation rolls 1d6 + STR modifier.
        Subclasses can override for specific weapons.
        
        Returns:
            Damage value for a successful attack
        """
        base_damage = roll(6, 1)  # 1d6
        str_bonus = max(0, self.get_modifier('STR'))  # Don't go negative
        return base_damage + str_bonus
    
    def choose_action(self, target: Entity) -> str:
        """
        AI decision making for enemy actions.
        
        Simple AI that always attacks if target is alive.
        Subclasses can override for more complex behavior.
        
        Args:
            target: The target entity to consider
            
        Returns:
            Action to take ("attack", "defend", "flee", etc.)
        """
        if target.is_alive():
            return "attack"
        return "idle"


class Goblin(Enemy):
    """
    A small, cunning humanoid enemy.
    
    Standard D&D goblin with typical stats:
    - Low HP but decent DEX
    - Uses simple weapons
    - Cowardly behavior when heavily damaged
    """
    
    def __init__(self, name: Optional[str] = None) -> None:
        """
        Create a new goblin with standard stats.
        
        Args:
            name: Custom name, defaults to "Goblin"
        """
        if name is None:
            name = "Goblin"
        
        super().__init__(
            name=name,
            enemy_type="Goblin",
            hp=7,  # Typical goblin HP
            armor_class=15,  # Leather armor + DEX
            level=1,
            challenge_rating=0.25
        )
        
        # Set goblin ability scores
        self.stats = {
            'STR': 8,   # Weak
            'DEX': 14,  # Agile
            'CON': 10,  # Average
            'INT': 10,  # Average
            'WIS': 8,   # Poor awareness
            'CHA': 8    # Unpleasant
        }
    
    def get_attack_damage(self) -> int:
        """
        Goblin scimitar attack: 1d6 + DEX modifier.
        
        Returns:
            Damage for successful goblin attack
        """
        base_damage = roll(6, 1)  # 1d6 scimitar
        dex_bonus = self.get_modifier('DEX')
        return base_damage + dex_bonus
    
    def get_attack_bonus(self) -> int:
        """
        Goblin uses DEX for finesse weapons.
        
        Returns:
            Attack bonus for goblin attacks
        """
        return self.get_modifier('DEX')
    
    def choose_action(self, target: Entity) -> str:
        """
        Goblin AI with cowardly behavior.
        
        Flees if at low health, otherwise attacks.
        
        Args:
            target: The target to consider
            
        Returns:
            Action to take
        """
        if not target.is_alive():
            return "idle"
        
        # Flee if at 25% health or less
        if self.hp <= self.max_hp * 0.25:
            return "flee"
        
        return "attack"


# Factory function for easy enemy creation
def create_enemy(enemy_type: str, name: Optional[str] = None) -> Enemy:
    """
    Factory function to create enemies by type.
    
    Args:
        enemy_type: Type of enemy to create ("goblin", etc.)
        name: Optional custom name
        
    Returns:
        New enemy instance
        
    Raises:
        ValueError: If enemy_type is not recognized
        
    Example:
        >>> goblin = create_enemy("goblin", "Grunk")
        >>> orc = create_enemy("goblin")  # Default name
    """
    enemy_type_lower = enemy_type.lower()
    
    if enemy_type_lower == "goblin":
        return Goblin(name)
    else:
        raise ValueError(f"Unknown enemy type: {enemy_type}")


# Predefined enemy encounters
ENEMY_ENCOUNTERS = {
    "goblin": {
        "name": "Goblin",
        "description": "A small, green-skinned humanoid with yellow eyes",
        "factory": lambda: create_enemy("goblin")
    }
}