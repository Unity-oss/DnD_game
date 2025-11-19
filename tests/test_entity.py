"""
Tests for the Entity base class and OOP structure.

Tests the Entity base class functionality including health management,
damage calculation, and common combat mechanics.
"""

import pytest
from dndgame.entity import Entity
from dndgame.character import Character
from dndgame.enemy import Enemy, Goblin


# Create a concrete implementation of Entity for testing
class ConcreteTestEntity(Entity):
    """Test implementation of Entity for testing abstract methods."""
    
    def get_attack_damage(self) -> int:
        return 5  # Fixed damage for testing


def test_entity_initialization() -> None:
    """Test Entity initialization with basic parameters."""
    entity = ConcreteTestEntity("Test Entity", 20, 15, 3)
    
    assert entity.name == "Test Entity"
    assert entity.hp == 20
    assert entity.max_hp == 20
    assert entity.armor_class == 15
    assert entity.level == 3


def test_entity_default_parameters() -> None:
    """Test Entity initialization with default parameters."""
    entity = ConcreteTestEntity("Simple", 10)
    
    assert entity.armor_class == 10
    assert entity.level == 1


def test_entity_get_modifier() -> None:
    """Test ability modifier calculations."""
    entity = ConcreteTestEntity("Test", 10)
    
    # Test various ability scores
    entity.stats = {
        'STR': 8,   # Modifier: -1
        'DEX': 10,  # Modifier: 0  
        'CON': 14,  # Modifier: +2
        'INT': 16,  # Modifier: +3
        'WIS': 6,   # Modifier: -2
        'CHA': 20   # Modifier: +5
    }
    
    assert entity.get_modifier('STR') == -1
    assert entity.get_modifier('DEX') == 0
    assert entity.get_modifier('CON') == 2
    assert entity.get_modifier('INT') == 3
    assert entity.get_modifier('WIS') == -2
    assert entity.get_modifier('CHA') == 5


def test_entity_get_modifier_missing_stat() -> None:
    """Test modifier calculation for missing stats (should default to 10)."""
    entity = ConcreteTestEntity("Test", 10)
    
    # No stats set, should default to 10 (modifier 0)
    assert entity.get_modifier('STR') == 0
    assert entity.get_modifier('DEX') == 0


def test_entity_is_alive() -> None:
    """Test alive status checking."""
    entity = ConcreteTestEntity("Test", 10)
    
    assert entity.is_alive() is True
    
    entity.hp = 0
    assert entity.is_alive() is False
    
    entity.hp = -5
    assert entity.is_alive() is False


def test_entity_is_dead() -> None:
    """Test death status checking."""
    entity = ConcreteTestEntity("Test", 10)
    
    assert entity.is_dead() is False
    
    entity.hp = 0
    assert entity.is_dead() is True
    
    entity.hp = -3
    assert entity.is_dead() is True


def test_entity_take_damage() -> None:
    """Test damage application."""
    entity = ConcreteTestEntity("Test", 20)
    
    # Normal damage
    damage_taken = entity.take_damage(5)
    assert damage_taken == 5
    assert entity.hp == 15
    
    # Overkill damage
    damage_taken = entity.take_damage(30)
    assert damage_taken == 15  # Only remaining HP
    assert entity.hp == 0
    
    # Damage when already dead
    damage_taken = entity.take_damage(10)
    assert damage_taken == 0
    assert entity.hp == 0


def test_entity_take_zero_damage() -> None:
    """Test that zero or negative damage is handled correctly."""
    entity = ConcreteTestEntity("Test", 10)
    
    damage_taken = entity.take_damage(0)
    assert damage_taken == 0
    assert entity.hp == 10
    
    damage_taken = entity.take_damage(-5)
    assert damage_taken == 0
    assert entity.hp == 10


def test_entity_heal() -> None:
    """Test healing functionality."""
    entity = ConcreteTestEntity("Test", 20)
    entity.hp = 10  # Start damaged
    
    # Normal healing
    healing_done = entity.heal(5)
    assert healing_done == 5
    assert entity.hp == 15
    
    # Overheal (should cap at max_hp)
    healing_done = entity.heal(10)
    assert healing_done == 5  # Only healed to max
    assert entity.hp == 20
    
    # Heal when at full health
    healing_done = entity.heal(5)
    assert healing_done == 0
    assert entity.hp == 20


def test_entity_heal_zero() -> None:
    """Test that zero or negative healing is handled correctly."""
    entity = ConcreteTestEntity("Test", 20)
    entity.hp = 10
    
    healing_done = entity.heal(0)
    assert healing_done == 0
    assert entity.hp == 10
    
    healing_done = entity.heal(-5)
    assert healing_done == 0
    assert entity.hp == 10


def test_entity_attack_bonus() -> None:
    """Test attack bonus calculation (default STR-based)."""
    entity = ConcreteTestEntity("Test", 10)
    entity.stats = {'STR': 16}  # +3 modifier
    
    assert entity.get_attack_bonus() == 3


def test_entity_initiative_bonus() -> None:
    """Test initiative bonus calculation (DEX-based)."""
    entity = ConcreteTestEntity("Test", 10)
    entity.stats = {'DEX': 14}  # +2 modifier
    
    assert entity.get_initiative_bonus() == 2


def test_entity_string_representation() -> None:
    """Test string representations of entities."""
    entity = ConcreteTestEntity("Hero", 15)
    
    # Alive entity
    assert str(entity) == "Hero (15/15 HP, alive)"
    
    # Damaged entity
    entity.hp = 8
    assert str(entity) == "Hero (8/15 HP, alive)"
    
    # Dead entity
    entity.hp = 0
    assert str(entity) == "Hero (0/15 HP, dead)"


def test_entity_repr() -> None:
    """Test developer representation of entities."""
    entity = ConcreteTestEntity("Test", 20, 16, 3)
    
    expected = "ConcreteTestEntity(name='Test', hp=20/20, ac=16)"
    assert repr(entity) == expected


def test_character_extends_entity() -> None:
    """Test that Character properly extends Entity."""
    char = Character("Hero", "Human", 10)
    
    # Should have Entity methods
    assert hasattr(char, 'is_alive')
    assert hasattr(char, 'take_damage')
    assert hasattr(char, 'heal')
    assert hasattr(char, 'get_attack_damage')
    
    # Should be instance of Entity
    assert isinstance(char, Entity)


def test_enemy_extends_entity() -> None:
    """Test that Enemy properly extends Entity."""
    enemy = Goblin()
    
    # Should have Entity methods
    assert hasattr(enemy, 'is_alive')
    assert hasattr(enemy, 'take_damage')
    assert hasattr(enemy, 'heal')
    assert hasattr(enemy, 'get_attack_damage')
    
    # Should be instance of Entity
    assert isinstance(enemy, Entity)


def test_goblin_specific_behavior() -> None:
    """Test Goblin-specific implementations."""
    goblin = Goblin("Test Goblin")
    
    assert goblin.name == "Test Goblin"
    assert goblin.enemy_type == "Goblin"
    assert goblin.hp == 7
    assert goblin.armor_class == 15
    
    # Test goblin stats
    assert goblin.stats['STR'] == 8
    assert goblin.stats['DEX'] == 14
    assert goblin.get_attack_bonus() == 2  # Uses DEX for finesse


def test_goblin_ai_behavior() -> None:
    """Test Goblin AI decision making."""
    goblin = Goblin()
    target = ConcreteTestEntity("Target", 20)
    
    # Should attack when healthy
    assert goblin.choose_action(target) == "attack"
    
    # Should flee when low on health
    goblin.hp = 1  # Very low health
    assert goblin.choose_action(target) == "flee"
    
    # Should idle when target is dead
    target.hp = 0
    assert goblin.choose_action(target) == "idle"