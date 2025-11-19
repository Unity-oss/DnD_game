from __future__ import annotations
from typing import List
from dndgame.dice import roll
from dndgame.character import Character


class Combat:
    """
    Manages turn-based combat between characters in a D&D-style system.
    
    Handles initiative order, attack rolls, damage calculation, and combat flow.
    Uses d20 system mechanics for attack rolls and damage.
    
    Attributes:
        player (Character): The player character in combat
        enemy (Character): The enemy character in combat  
        round (int): Current combat round number
        initiative_order (List[Character]): Turn order based on initiative rolls
        
    Example:
        >>> player = Character("Hero", "Human", 10)
        >>> goblin = Character("Goblin", "Goblin", 5)
        >>> combat = Combat(player, goblin)
        >>> combat.roll_initiative()
        >>> damage = combat.attack(player, goblin)
    """
    
    def __init__(self, player: Character, enemy: Character) -> None:
        """
        Initialize a new combat encounter.
        
        Args:
            player: The player character participating in combat
            enemy: The enemy character to fight against
            
        Example:
            >>> hero = Character("Aragorn", "Human", 12)
            >>> orc = Character("Orc", "Orc", 8)
            >>> battle = Combat(hero, orc)
        """
        self.player: Character = player
        self.enemy: Character = enemy
        self.round: int = 0
        self.initiative_order: List[Character] = []

    def roll_initiative(self) -> List[Character]:
        """
        Roll initiative to determine turn order for combat.
        
        Each participant rolls 1d20 + DEX modifier. Higher total goes first.
        In case of ties, player wins initiative.
        
        Returns:
            List of characters in turn order (first to act -> last to act)
            
        Example:
            >>> combat.roll_initiative()
            [<Character: Hero>, <Character: Goblin>]  # Hero goes first
        """
        player_init = roll(20, 1) + self.player.get_modifier("DEX")
        enemy_init = roll(20, 1) + self.enemy.get_modifier("DEX")

        if player_init >= enemy_init:
            self.initiative_order = [self.player, self.enemy]
        else:
            self.initiative_order = [self.enemy, self.player]

        return self.initiative_order

    def attack(self, attacker: Character, defender: Character) -> int:
        """
        Execute an attack from one character to another.
        
        Rolls 1d20 + STR modifier vs target's armor class. On hit,
        rolls 1d6 for weapon damage and applies it to defender's HP.
        
        Args:
            attacker: Character making the attack
            defender: Character being targeted
            
        Returns:
            Damage dealt (0 if attack missed)
            
        Example:
            >>> damage = combat.attack(hero, goblin)
            >>> if damage > 0:
            ...     print(f"Hit for {damage} damage!")
            ... else:
            ...     print("Attack missed!")
        """
        attack_roll = roll(20, 1) + attacker.get_modifier("STR")
        weapon_max_damage = 6
        if attack_roll >= defender.armor_class:
            damage = roll(weapon_max_damage, 1)
            defender.hp -= damage
            return damage
        return 0
