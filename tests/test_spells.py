import pytest
from typing import List
from dndgame.spells import Spell, SpellBook


def test_spell_creation() -> None:
    """Test spell initialization with all attributes."""
    spell: Spell = Spell("Fireball", 3, "Evocation", 8)
    assert spell.name == "Fireball"
    assert spell.level == 3
    assert spell.school == "Evocation"
    assert spell.spell_power == 8


def test_spellbook_creation() -> None:
    """Test spellbook initialization."""
    spellbook: SpellBook = SpellBook()
    assert isinstance(spellbook.spells, list)
    assert len(spellbook.spells) == 0


def test_add_spell() -> None:
    """Test adding spells to spellbook."""
    spellbook: SpellBook = SpellBook()
    spell: Spell = Spell("Magic Missile", 1, "Evocation", 3)

    spellbook.add_spell(spell)
    assert len(spellbook.spells) == 1
    assert spellbook.spells[0] == spell


def test_get_available_spells() -> None:
    """Test filtering spells by level."""
    spellbook: SpellBook = SpellBook()

    # Add spells of different levels
    spells: List[Spell] = [
        Spell("Magic Missile", 1, "Evocation", 3),
        Spell("Fireball", 3, "Evocation", 8),
        Spell("Shield", 1, "Abjuration", 2),
        Spell("Wish", 9, "Conjuration", 20),
    ]

    for spell in spells:
        spellbook.add_spell(spell)

    # Test filtering
    level_1_spells: List[Spell] = spellbook.get_available_spells(1)
    assert len(level_1_spells) == 2
    assert all(spell.level <= 1 for spell in level_1_spells)

    level_3_spells: List[Spell] = spellbook.get_available_spells(3)
    assert len(level_3_spells) == 3
    assert all(spell.level <= 3 for spell in level_3_spells)


def test_empty_spellbook_available_spells() -> None:
    """Test getting available spells from empty spellbook."""
    spellbook: SpellBook = SpellBook()
    available: List[Spell] = spellbook.get_available_spells(1)
    assert len(available) == 0


def test_spell_cast() -> None:
    """Test spell cast method (currently a placeholder)."""
    spell: Spell = Spell("Test Spell", 1, "Test", 1)
    # Since cast() is currently a placeholder that does nothing,
    # we just verify it can be called without raising an exception
    spell.cast(None, None)
