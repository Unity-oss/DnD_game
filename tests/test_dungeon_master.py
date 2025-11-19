"""
Tests for the DungeonMaster class.

This module tests the AI-powered narration functionality, including
proper OpenAI API integration and fallback behavior.
"""

from unittest.mock import Mock, patch
import pytest
from dndgame.dungeon_master import (
    DungeonMaster, 
    NarrativeStyle, 
    CombatEvent,
    create_dungeon_master,
    OPENAI_AVAILABLE
)
from dndgame.character import Character


class TestDungeonMaster:
    """Test the DungeonMaster class functionality."""
    
    def test_dungeon_master_initialization_without_openai(self):
        """Test DungeonMaster initialization when OpenAI is not available."""
        with patch('dndgame.dungeon_master.OPENAI_AVAILABLE', False):
            with pytest.raises(ImportError):
                DungeonMaster("sk-test-key")
    
    def test_dungeon_master_invalid_api_key(self):
        """Test DungeonMaster initialization with invalid API key."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
            
        with pytest.raises(ValueError):
            DungeonMaster("invalid-key")
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_dungeon_master_initialization(self, mock_openai):
        """Test successful DungeonMaster initialization."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
            
        dm = DungeonMaster("sk-test-key")
        
        assert dm.api_key == "sk-test-key"
        assert dm.narrative_style == NarrativeStyle.CLASSIC
        assert dm.model == "gpt-4o-mini"
        assert dm.max_tokens == 150
        assert len(dm.combat_history) == 0
        assert len(dm.character_context) == 0
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_set_narrative_style(self, mock_openai):
        """Test setting different narrative styles."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
            
        dm = DungeonMaster("sk-test-key")
        
        dm.set_narrative_style(NarrativeStyle.EPIC)
        assert dm.narrative_style == NarrativeStyle.EPIC
        
        dm.set_narrative_style(NarrativeStyle.HUMOROUS)
        assert dm.narrative_style == NarrativeStyle.HUMOROUS
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_add_character_context(self, mock_openai):
        """Test adding character context."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
            
        dm = DungeonMaster("sk-test-key")
        character = Character("Test Hero", "Human", 10)
        character.roll_stats()
        character.apply_racial_bonuses()
        
        dm.add_character_context(character)
        
        assert "Test Hero" in dm.character_context
        context = dm.character_context["Test Hero"]
        assert context["race"] == "Human"
        assert context["level"] == 1
        assert "weapon" in context
        assert "hp" in context
        assert "max_hp" in context
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_get_style_prompt(self, mock_openai):
        """Test style prompt generation."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
            
        dm = DungeonMaster("sk-test-key")
        
        # Test classic style
        dm.set_narrative_style(NarrativeStyle.CLASSIC)
        prompt = dm._get_style_prompt()
        assert "classic D&D Dungeon Master" in prompt
        
        # Test epic style
        dm.set_narrative_style(NarrativeStyle.EPIC)
        prompt = dm._get_style_prompt()
        assert "epic storyteller" in prompt
        
        # Test humor style
        dm.set_narrative_style(NarrativeStyle.HUMOROUS)
        prompt = dm._get_style_prompt()
        assert "light-hearted" in prompt
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_call_openai_with_mock_response(self, mock_openai):
        """Test OpenAI API call with mocked response."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        # Mock the OpenAI response with proper structure
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "The warrior strikes with mighty force!"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        dm = DungeonMaster("sk-test-key")
        dm.client = mock_client
        
        result = dm._call_openai("Test prompt")
        
        assert result == "The warrior strikes with mighty force!"
        mock_client.chat.completions.create.assert_called_once()
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_call_openai_api_error(self, mock_openai):
        """Test OpenAI API call error handling."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        # Mock an API error
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        mock_openai.return_value = mock_client
        
        dm = DungeonMaster("sk-test-key")
        dm.client = mock_client
        
        result = dm._call_openai("Test prompt")
        
        assert "API Error" in result
        assert "The action occurs as described" in result
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_narrate_attack(self, mock_openai):
        """Test attack narration."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        # Mock successful response with proper structure
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "The hero's sword finds its mark!"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        dm = DungeonMaster("sk-test-key")
        dm.client = mock_client
        
        # Test successful attack
        result = dm.narrate_attack("Hero", "Goblin", "sword", 8, True)
        assert result == "The hero's sword finds its mark!"
        
        # Check combat history was recorded
        assert len(dm.combat_history) == 1
        event = dm.combat_history[0]
        assert event.attacker == "Hero"
        assert event.target == "Goblin"
        assert event.weapon == "sword"
        assert event.damage == 8
        assert event.hit == True
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_narrate_spell_cast(self, mock_openai):
        """Test spell casting narration."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        # Mock successful response with proper structure
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "Magical energy crackles through the air!"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        dm = DungeonMaster("sk-test-key")
        dm.client = mock_client
        
        result = dm.narrate_spell_cast("Wizard", "Goblin", "Magic Missile", "strikes unerringly", damage=6)
        assert result == "Magical energy crackles through the air!"
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_combat_events(self, mock_openai):
        """Test combat start and end narration."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        # Mock successful response with proper structure
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "Epic battle narration!"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        dm = DungeonMaster("sk-test-key")
        dm.client = mock_client
        
        # Test combat start
        start_result = dm.narrate_combat_start("Hero", "Dragon")
        assert start_result == "Epic battle narration!"
        
        # Test combat end
        end_result = dm.narrate_combat_end("Hero", "Dragon", "defeat")
        assert end_result == "Epic battle narration!"
    
    @patch('dndgame.dungeon_master.openai.OpenAI')
    def test_clear_combat_history(self, mock_openai):
        """Test clearing combat history."""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        dm = DungeonMaster("sk-test-key")
        
        # Add some events
        dm.combat_history.append(CombatEvent("attack", "Hero", "Goblin", hit=True))
        dm.combat_history.append(CombatEvent("attack", "Goblin", "Hero", hit=False))
        
        assert len(dm.combat_history) == 2
        
        dm.clear_combat_history()
        
        assert len(dm.combat_history) == 0


class TestCreateDungeonMaster:
    """Test the DungeonMaster factory function."""
    
    @patch('dndgame.dungeon_master.DungeonMaster')
    def test_create_dungeon_master_success(self, mock_dm_class):
        """Test successful DungeonMaster creation."""
        mock_dm = Mock()
        mock_dm_class.return_value = mock_dm
        
        result = create_dungeon_master("sk-test-key", "epic")
        
        assert result == mock_dm
        mock_dm_class.assert_called_once_with("sk-test-key", NarrativeStyle.EPIC)
    
    def test_create_dungeon_master_invalid_style(self):
        """Test DungeonMaster creation with invalid style."""
        result = create_dungeon_master("sk-test-key", "invalid-style")
        
        assert result is None
    
    @patch('dndgame.dungeon_master.DungeonMaster')
    def test_create_dungeon_master_with_error(self, mock_dm_class):
        """Test DungeonMaster creation with initialization error."""
        mock_dm_class.side_effect = ValueError("Invalid API key")
        
        result = create_dungeon_master("invalid-key")
        
        assert result is None


class TestCombatEvent:
    """Test the CombatEvent dataclass."""
    
    def test_combat_event_creation(self):
        """Test creating a CombatEvent."""
        event = CombatEvent(
            event_type="attack",
            attacker="Hero",
            target="Goblin",
            weapon="sword",
            damage=8,
            hit=True,
            critical=False
        )
        
        assert event.event_type == "attack"
        assert event.attacker == "Hero"
        assert event.target == "Goblin"
        assert event.weapon == "sword"
        assert event.damage == 8
        assert event.hit == True
        assert event.critical == False
    
    def test_combat_event_optional_fields(self):
        """Test CombatEvent with only required fields."""
        event = CombatEvent("spell", "Wizard", "Dragon")
        
        assert event.event_type == "spell"
        assert event.attacker == "Wizard"
        assert event.target == "Dragon"
        assert event.weapon is None
        assert event.damage is None
        assert event.hit is None
        assert event.critical is None


class TestNarrativeStyle:
    """Test the NarrativeStyle enum."""
    
    def test_narrative_styles(self):
        """Test all narrative style values."""
        assert NarrativeStyle.CLASSIC.value == "classic"
        assert NarrativeStyle.EPIC.value == "epic"
        assert NarrativeStyle.DARK.value == "dark"
        assert NarrativeStyle.HUMOROUS.value == "humorous"
        assert NarrativeStyle.DETAILED.value == "detailed"
    
    def test_narrative_style_from_string(self):
        """Test creating NarrativeStyle from string."""
        style = NarrativeStyle("epic")
        assert style == NarrativeStyle.EPIC
        
        with pytest.raises(ValueError):
            NarrativeStyle("invalid")