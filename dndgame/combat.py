from __future__ import annotations
from typing import List
from dndgame.dice import roll
from dndgame.character import Character


class Combat:
    def __init__(self, player: Character, enemy: Character) -> None:
        self.player: Character = player
        self.enemy: Character = enemy
        self.round: int = 0
        self.initiative_order: List[Character] = []

    def roll_initiative(self) -> List[Character]:
        """Roll initiative for combat order."""
        player_init = roll(20, 1) + self.player.get_modifier("DEX")
        enemy_init = roll(20, 1) + self.enemy.get_modifier("DEX")

        if player_init >= enemy_init:
            self.initiative_order = [self.player, self.enemy]
        else:
            self.initiative_order = [self.enemy, self.player]

        return self.initiative_order

    def attack(self, attacker: Character, defender: Character) -> int:
        attack_roll = roll(20, 1) + attacker.get_modifier("STR")
        weapon_max_damage = 6
        if attack_roll >= defender.armor_class:
            damage = roll(weapon_max_damage, 1)
            defender.hp -= damage
            return damage
        return 0
