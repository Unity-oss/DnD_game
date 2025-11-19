"""
Tests for the Enemy class hierarchy.

Tests the Enemy base class and specific enemy types like Goblin,
including their combat behavior and AI decisions.
"""

import pytest
from dndgame.enemy import Enemy, Goblin
from dndgame.entity import Entity
from dndgame.character import Character


def test_enemy_base_class() -> None:
    """Test Enemy base class initialization."""
    enemy = Enemy("Bandit", "Bandit", 15, 12, 1)
    
    assert enemy.name == "Bandit"
    assert enemy.enemy_type == "Bandit"
    assert enemy.hp == 15
    assert enemy.max_hp == 15
    assert enemy.armor_class == 12
    assert enemy.level == 1


def test_enemy_default_stats() -> None:
    """Test that enemies get reasonable default stats."""
    enemy = Enemy("Test", "Test", 10)
    
    # Should have balanced stats around 10-12
    for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']:
        assert stat in enemy.stats
        assert 8 <= enemy.stats[stat] <= 15


def test_enemy_get_attack_damage() -> None:
    """Test enemy attack damage calculation."""
    enemy = Enemy("Warrior", "Warrior", 20)
    enemy.stats = {'STR': 16, 'DEX': 12}  # +3 STR, +1 DEX
    
    # Should use STR modifier + weapon damage
    damage = enemy.get_attack_damage()
    assert damage >= 4  # 1d6 weapon + 3 STR minimum  
    assert damage <= 9  # 1d6 weapon + 3 STR maximum


def test_enemy_choose_action_basic() -> None:
    """Test that Enemy.choose_action has basic behavior."""
    enemy = Enemy("Test", "Test", 10)
    target = Character("Hero", "Human", 10)
    
    # Should attack living target
    assert enemy.choose_action(target) == "attack"
    
    # Should be idle for dead target
    target.hp = 0
    assert enemy.choose_action(target) == "idle"


def test_goblin_creation() -> None:
    """Test Goblin creation with default and custom names."""
    # Default goblin
    goblin = Goblin()
    assert goblin.name == "Goblin"
    assert goblin.enemy_type == "Goblin"
    
    # Named goblin
    named_goblin = Goblin("Sneaky Pete")
    assert named_goblin.name == "Sneaky Pete"
    assert named_goblin.enemy_type == "Goblin"


def test_goblin_stats() -> None:
    """Test Goblin stat distribution."""
    goblin = Goblin()
    
    # Goblins should be agile but weak
    assert goblin.stats['STR'] == 8   # Below average
    assert goblin.stats['DEX'] == 14  # Good agility
    assert goblin.stats['CON'] == 10  # Average
    assert goblin.stats['INT'] == 10  # Average
    assert goblin.stats['WIS'] == 8   # Poor
    assert goblin.stats['CHA'] == 8   # Poor


def test_goblin_combat_stats() -> None:
    """Test Goblin's combat-related stats."""
    goblin = Goblin()
    
    assert goblin.hp == 7
    assert goblin.max_hp == 7
    assert goblin.armor_class == 15  # 10 + 2 (DEX) + 3 (leather armor)
    assert goblin.level == 1


def test_goblin_attack_calculations() -> None:
    """Test Goblin's attack bonuses and damage."""
    goblin = Goblin()
    
    # Uses DEX for finesse weapons
    assert goblin.get_attack_bonus() == 2  # +2 DEX modifier
    
    # Attack damage should include DEX modifier
    damage = goblin.get_attack_damage()
    assert damage >= 3  # 1d6 + 2 DEX (minimum)
    assert damage <= 8  # 1d6 + 2 DEX (maximum)


def test_goblin_ai_attack_healthy() -> None:
    """Test Goblin AI when healthy - should attack."""
    goblin = Goblin()
    target = Character("Hero", "Human", 10)
    
    # Healthy goblin should attack
    assert goblin.hp == 7
    action = goblin.choose_action(target)
    assert action == "attack"


def test_goblin_ai_flee_injured() -> None:
    """Test Goblin AI when injured - should flee."""
    goblin = Goblin()
    target = Character("Hero", "Human", 10)
    
    # Injured goblin (25% or less HP) should flee
    goblin.hp = 1  # 14% of max HP
    action = goblin.choose_action(target)
    assert action == "flee"


def test_goblin_ai_idle_target_dead() -> None:
    """Test Goblin AI when target is dead - should idle."""
    goblin = Goblin()
    target = Character("Hero", "Human", 10)
    target.hp = 0  # Dead target
    
    action = goblin.choose_action(target)
    assert action == "idle"


def test_goblin_ai_thresholds() -> None:
    """Test Goblin AI decision thresholds."""
    goblin = Goblin()
    target = Character("Hero", "Human", 10)
    
    # At exactly 25% health (1.75 HP, rounded to 2)
    goblin.hp = 2
    action = goblin.choose_action(target)
    # Should still attack (> 25%)
    assert action == "attack"
    
    # Just below 25% health
    goblin.hp = 1
    action = goblin.choose_action(target)
    # Should flee (<= 25%)
    assert action == "flee"


def test_goblin_inheritance() -> None:
    """Test that Goblin properly inherits from Enemy and Entity."""
    goblin = Goblin()
    
    assert isinstance(goblin, Enemy)
    assert isinstance(goblin, Entity)
    
    # Should have all Entity methods
    assert hasattr(goblin, 'is_alive')
    assert hasattr(goblin, 'take_damage')
    assert hasattr(goblin, 'heal')
    assert hasattr(goblin, 'get_modifier')


def test_goblin_combat_simulation() -> None:
    """Test a simple combat simulation with Goblin."""
    goblin = Goblin("Test Goblin")
    target = Character("Hero", "Human", 10)
    
    # Goblin should start alive
    assert goblin.is_alive()
    
    # Take some damage
    damage = goblin.take_damage(3)
    assert damage == 3
    assert goblin.hp == 4
    assert goblin.is_alive()
    
    # Take fatal damage
    damage = goblin.take_damage(10)
    assert damage == 4  # Only had 4 HP left
    assert goblin.hp == 0
    assert not goblin.is_alive()
    assert goblin.is_dead()


def test_multiple_goblins() -> None:
    """Test creating multiple goblins with different names."""
    goblin1 = Goblin("Grunk")
    goblin2 = Goblin("Snivel")
    goblin3 = Goblin()
    
    assert goblin1.name == "Grunk"
    assert goblin2.name == "Snivel"
    assert goblin3.name == "Goblin"
    
    # All should be separate instances
    assert goblin1 is not goblin2
    assert goblin1 is not goblin3
    
    # All should have the same stats
    assert goblin1.stats == goblin2.stats == goblin3.stats


def test_goblin_string_representations() -> None:
    """Test string representations of Goblins."""
    goblin = Goblin("Nasty")
    
    # Test str()
    assert str(goblin) == "Nasty (7/7 HP, alive)"
    
    goblin.hp = 3
    assert str(goblin) == "Nasty (3/7 HP, alive)"
    
    goblin.hp = 0
    assert str(goblin) == "Nasty (0/7 HP, dead)"
    
    # Test repr()
    goblin = Goblin("Test")
    assert repr(goblin) == "Goblin(name='Test', hp=7/7, ac=15)"