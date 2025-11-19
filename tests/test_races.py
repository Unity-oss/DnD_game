"""
Tests for the character races system.

Tests race configuration, bonus application, and race retrieval functionality.
"""

import pytest
from dndgame.races import Race, RacialBonus, get_race, get_race_names, AVAILABLE_RACES


def test_racial_bonus_creation() -> None:
    """Test RacialBonus creation."""
    bonus = RacialBonus("STR", 2)
    assert bonus.stat == "STR"
    assert bonus.bonus == 2


def test_race_creation() -> None:
    """Test Race creation with bonuses."""
    bonuses = [RacialBonus("DEX", 2)]
    race = Race("Test Race", "+2 DEX", bonuses)
    assert race.name == "Test Race"
    assert race.description == "+2 DEX"
    assert len(race.bonuses) == 1
    assert race.bonuses[0].stat == "DEX"
    assert race.bonuses[0].bonus == 2


def test_race_apply_single_bonus() -> None:
    """Test applying a single ability score bonus."""
    bonuses = [RacialBonus("DEX", 2)]
    race = Race("Elf", "+2 DEX", bonuses)
    
    stats = {"STR": 10, "DEX": 12, "CON": 14}
    race.apply_bonuses(stats)
    
    assert stats["STR"] == 10  # Unchanged
    assert stats["DEX"] == 14  # 12 + 2
    assert stats["CON"] == 14  # Unchanged


def test_race_apply_multiple_bonuses() -> None:
    """Test applying multiple ability score bonuses."""
    bonuses = [RacialBonus("DEX", 2), RacialBonus("CHA", 1)]
    race = Race("Halfling", "+2 DEX, +1 CHA", bonuses)
    
    stats = {"STR": 10, "DEX": 12, "CON": 14, "INT": 13, "WIS": 15, "CHA": 8}
    race.apply_bonuses(stats)
    
    assert stats["STR"] == 10  # Unchanged
    assert stats["DEX"] == 14  # 12 + 2
    assert stats["CON"] == 14  # Unchanged
    assert stats["INT"] == 13  # Unchanged
    assert stats["WIS"] == 15  # Unchanged
    assert stats["CHA"] == 9   # 8 + 1


def test_race_apply_all_stats_bonus() -> None:
    """Test applying bonus to all stats (like Human)."""
    bonuses = [RacialBonus("ALL", 1)]
    race = Race("Human", "+1 to all stats", bonuses)
    
    stats = {"STR": 10, "DEX": 12, "CON": 14, "INT": 13, "WIS": 15, "CHA": 8}
    race.apply_bonuses(stats)
    
    # All stats should be increased by 1
    assert stats["STR"] == 11
    assert stats["DEX"] == 13
    assert stats["CON"] == 15
    assert stats["INT"] == 14
    assert stats["WIS"] == 16
    assert stats["CHA"] == 9


def test_get_race() -> None:
    """Test retrieving race by name."""
    human = get_race("Human")
    assert human.name == "Human"
    assert human.description == "+1 to all stats"
    
    elf = get_race("Elf")
    assert elf.name == "Elf"
    assert elf.description == "+2 DEX"
    
    dwarf = get_race("Dwarf")
    assert dwarf.name == "Dwarf"
    assert dwarf.description == "+2 CON"
    
    halfling = get_race("Halfling")
    assert halfling.name == "Halfling"
    assert halfling.description == "+2 DEX, +1 CHA"


def test_get_race_invalid() -> None:
    """Test retrieving non-existent race raises KeyError."""
    with pytest.raises(KeyError):
        get_race("InvalidRace")


def test_get_race_names() -> None:
    """Test getting list of all race names."""
    race_names = get_race_names()
    expected_races = ["Human", "Elf", "Dwarf", "Halfling"]
    
    assert len(race_names) == 4
    for race in expected_races:
        assert race in race_names


def test_available_races_completeness() -> None:
    """Test that all expected races are available."""
    assert "Human" in AVAILABLE_RACES
    assert "Elf" in AVAILABLE_RACES
    assert "Dwarf" in AVAILABLE_RACES
    assert "Halfling" in AVAILABLE_RACES
    assert len(AVAILABLE_RACES) == 4


def test_halfling_race_bonuses() -> None:
    """Test that the new Halfling race has correct bonuses."""
    halfling = get_race("Halfling")
    
    # Test the bonuses are correctly defined
    assert len(halfling.bonuses) == 2
    bonus_stats = {bonus.stat: bonus.bonus for bonus in halfling.bonuses}
    assert bonus_stats["DEX"] == 2
    assert bonus_stats["CHA"] == 1
    
    # Test applying bonuses
    stats = {"STR": 10, "DEX": 12, "CON": 14, "INT": 13, "WIS": 15, "CHA": 8}
    halfling.apply_bonuses(stats)
    
    assert stats["DEX"] == 14  # 12 + 2
    assert stats["CHA"] == 9   # 8 + 1
    # Other stats unchanged
    assert stats["STR"] == 10
    assert stats["CON"] == 14
    assert stats["INT"] == 13
    assert stats["WIS"] == 15