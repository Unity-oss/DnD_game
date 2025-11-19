"""
Tests for the Combat system.

Tests the turn-based combat mechanics, initiative system,
and combat flow between players and enemies.
"""

import pytest
from unittest.mock import patch, MagicMock
from dndgame.combat import Combat
from dndgame.character import Character
from dndgame.enemy import Goblin
from dndgame.entity import Entity


def test_combat_initialization() -> None:
    """Test Combat class initialization."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    
    combat = Combat(player, enemy)
    
    assert combat.player is player
    assert combat.enemy is enemy
    assert not combat.is_combat_over
    assert combat.round == 0


def test_combat_roll_initiative() -> None:
    """Test initiative rolling for combat order."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    with patch('dndgame.combat.roll') as mock_roll:
        mock_roll.side_effect = [15, 10]  # Player 15, Enemy 10
        
        initiative_order = combat.roll_initiative()
        
        assert initiative_order[0] == player  # Player goes first
        assert initiative_order[1] == enemy
        assert mock_roll.call_count == 2


def test_combat_attack() -> None:
    """Test attack mechanics."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    with patch('dndgame.combat.roll') as mock_roll:
        # Mock hit roll and damage
        mock_roll.side_effect = [15, 6]  # Hit roll, damage roll
        
        hit, damage = combat.attack(player, enemy)
        
        assert hit is True
        assert damage > 0


@patch('builtins.input')
@patch('builtins.print')
def test_player_turn_attack(mock_print: MagicMock, mock_input: MagicMock) -> None:
    """Test player turn with attack action."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    mock_input.return_value = "1"  # Choose attack
    
    with patch('dndgame.combat.roll') as mock_roll:
        # Mock attack roll (hit) and damage
        mock_roll.side_effect = [15, 5]  # Hit roll, damage roll
        
        result = combat.player_turn()
        
        # Should continue combat
        assert result is True


@patch('builtins.input')
@patch('builtins.print')  
def test_player_turn_flee(mock_print: MagicMock, mock_input: MagicMock) -> None:
    """Test player turn with flee action."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    mock_input.return_value = "2"  # Choose flee
    
    result = combat.player_turn()
    
    # Should end combat
    assert result is False
    assert combat.is_combat_over is True


@patch('builtins.print')
def test_enemy_turn_attack(mock_print: MagicMock) -> None:
    """Test enemy turn with attack action."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    with patch.object(enemy, 'choose_action', return_value='attack'):
        with patch('dndgame.combat.roll') as mock_roll:
            # Mock attack roll (hit) and damage
            mock_roll.side_effect = [18, 4]  # High attack roll, damage
            
            original_hp = player.hp
            combat.enemy_turn()
            
            # Player should have taken damage
            assert player.hp < original_hp


@patch('builtins.print')
def test_enemy_turn_flee(mock_print: MagicMock) -> None:
    """Test enemy turn with flee action."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    with patch.object(enemy, 'choose_action', return_value='flee'):
        with patch('dndgame.combat.roll', return_value=15):  # Successful flee
            combat.enemy_turn()
            
            # Combat should end
            assert combat.is_combat_over


@patch('builtins.print')
def test_enemy_turn_idle(mock_print: MagicMock) -> None:
    """Test enemy turn with idle action."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    with patch.object(enemy, 'choose_action', return_value='idle'):
        original_hp = player.hp
        combat.enemy_turn()
        
        # Nothing should change
        assert player.hp == original_hp
        assert not combat.is_combat_over


@patch('builtins.input')
@patch('builtins.print')
def test_run_combat_victory(mock_print: MagicMock, mock_input: MagicMock) -> None:
    """Test full combat where player wins."""
    player = Character("Hero", "Human", 20)  # Strong player
    enemy = Goblin("Weak Goblin")
    combat = Combat(player, enemy)
    
    # Mock inputs for attack every turn
    mock_input.return_value = "1"
    
    with patch('dndgame.combat.roll') as mock_roll:
        # Mock initiative: player goes first
        # Mock attacks: always hit and do good damage
        mock_roll.side_effect = [20, 10] + [18, 8] * 10  # Init + many attacks
        
        result = combat.run_combat()
        
        assert result == "victory"
        assert combat.is_combat_over
        assert not enemy.is_alive()


@patch('builtins.input')
@patch('builtins.print')
def test_run_combat_defeat(mock_print: MagicMock, mock_input: MagicMock) -> None:
    """Test full combat where enemy wins."""
    player = Character("Hero", "Human", 1)  # Very weak player
    player.hp = 1
    enemy = Goblin("Strong Goblin")
    combat = Combat(player, enemy)
    
    # Mock player always tries to attack
    mock_input.return_value = "1"
    
    with patch('dndgame.combat.roll') as mock_roll:
        # Enemy wins initiative, then lands a hit
        mock_roll.side_effect = [5, 15, 18, 5]  # Init rolls, enemy attack
        
        with patch.object(enemy, 'choose_action', return_value='attack'):
            result = combat.run_combat()
            
            assert result == "defeat"
            assert combat.is_combat_over
            assert not player.is_alive()


@patch('builtins.input')  
@patch('builtins.print')
def test_run_combat_fled(mock_print: MagicMock, mock_input: MagicMock) -> None:
    """Test full combat where player flees."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    # Player chooses to flee immediately
    mock_input.return_value = "2"
    
    with patch('dndgame.combat.roll') as mock_roll:
        mock_roll.side_effect = [10, 5]  # Initiative rolls
        
        result = combat.run_combat()
        
        assert result == "fled"
        assert combat.is_combat_over


def test_combat_attack_hit_miss() -> None:
    """Test attack hit/miss mechanics."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Test Goblin")
    combat = Combat(player, enemy)
    
    # Test miss
    with patch('dndgame.combat.roll', return_value=1):  # Low roll
        hit, damage = combat.attack(player, enemy)
        assert hit is False
        assert damage == 0
    
    # Test hit
    with patch('dndgame.combat.roll', side_effect=[20, 6]):  # Hit roll + damage
        hit, damage = combat.attack(player, enemy)
        assert hit is True
        assert damage > 0


@patch('builtins.print')
def test_combat_with_invalid_enemy_action(mock_print: MagicMock) -> None:
    """Test combat handles invalid enemy actions gracefully."""
    player = Character("Hero", "Human", 10)
    enemy = Goblin("Glitchy Goblin")
    combat = Combat(player, enemy)
    
    with patch.object(enemy, 'choose_action', return_value='invalid_action'):
        original_hp = player.hp
        combat.enemy_turn()
        
        # Should default to doing nothing (hesitate)
        assert player.hp == original_hp