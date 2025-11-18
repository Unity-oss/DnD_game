from __future__ import annotations
from typing import List, Any


class Spell:
    def __init__(self, name: str, level: int, school: str, spell_power: int) -> None:
        self.name: str = name
        self.level: int = level
        self.school: str = school
        self.spell_power: int = spell_power

    def cast(self, caster: Any, target: Any) -> None:
        pass


class SpellBook:
    def __init__(self) -> None:
        self.spells: List[Spell] = []

    def add_spell(self, spell: Spell) -> None:
        self.spells.append(spell)

    def get_available_spells(self, spell_level: int) -> List[Spell]:
        available: List[Spell] = []
        for spell in self.spells:
            if spell.level <= spell_level:
                available.append(spell)
        return available
