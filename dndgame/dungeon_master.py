"""
DungeonMaster module for AI-powered game narration.

This module provides an AI-powered DungeonMaster class that uses OpenAI's GPT API
to generate dynamic narrative descriptions for combat encounters, player actions,
and game events.
"""

from __future__ import annotations
from typing import Dict, List, Optional, Any
import os
import json
from dataclasses import dataclass
from enum import Enum

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from dndgame.character import Character
from dndgame.entity import Entity


class NarrativeStyle(Enum):
    """Different narrative styles for the DungeonMaster."""
    CLASSIC = "classic"      # Traditional D&D style
    EPIC = "epic"           # Heroic, dramatic descriptions  
    DARK = "dark"           # Darker, grittier tone
    HUMOROUS = "humorous"   # Light-hearted, funny
    DETAILED = "detailed"   # Highly descriptive


@dataclass
class CombatEvent:
    """Represents a combat event to be narrated."""
    event_type: str
    attacker: str
    target: str
    weapon: Optional[str] = None
    damage: Optional[int] = None
    spell: Optional[str] = None
    hit: Optional[bool] = None
    critical: Optional[bool] = None
    description: Optional[str] = None


class DungeonMaster:
    """
    AI-powered DungeonMaster for dynamic game narration.
    
    Uses OpenAI's GPT API to generate immersive narrative descriptions
    for combat encounters, player actions, and game events.
    
    Attributes:
        api_key (str): OpenAI API key for authentication
        narrative_style (NarrativeStyle): Current narrative style
        combat_history (List[CombatEvent]): History of combat events
        character_context (Dict): Information about characters for context
        model (str): OpenAI model to use for generation
        max_tokens (int): Maximum tokens per API call
        
    Example:
        >>> dm = DungeonMaster("your-api-key")
        >>> dm.set_narrative_style(NarrativeStyle.EPIC)
        >>> narration = dm.narrate_attack("Hero", "Goblin", "longsword", 8, True)
    """
    
    def __init__(
        self, 
        api_key: str, 
        narrative_style: NarrativeStyle = NarrativeStyle.CLASSIC,
        model: str = "gpt-4o-mini"
    ) -> None:
        """
        Initialize the DungeonMaster.
        
        Args:
            api_key: OpenAI API key
            narrative_style: Style of narration to use
            model: OpenAI model name to use
            
        Raises:
            ImportError: If openai package is not installed
            ValueError: If API key is invalid
        """
        if not OPENAI_AVAILABLE:
            raise ImportError("openai package is required. Install with: pip install openai")
        
        if not api_key or not api_key.startswith('sk-'):
            raise ValueError("Invalid OpenAI API key provided")
            
        self.api_key = api_key
        self.narrative_style = narrative_style
        self.model = model
        self.max_tokens = 150
        self.combat_history: List[CombatEvent] = []
        self.character_context: Dict[str, Any] = {}
        
        # Initialize OpenAI client
        try:
            self.client = openai.OpenAI(api_key=self.api_key)
        except TypeError:
            # Handle compatibility issues with different OpenAI versions
            openai.api_key = self.api_key
            self.client = openai
    
    def set_narrative_style(self, style: NarrativeStyle) -> None:
        """
        Set the narrative style for future narrations.
        
        Args:
            style: New narrative style to use
        """
        self.narrative_style = style
    
    def add_character_context(self, character: Character) -> None:
        """
        Add character information for better narrative context.
        
        Args:
            character: Character to add context for
        """
        self.character_context[character.name] = {
            "race": character.race,
            "level": character.level,
            "weapon": character.get_equipped_weapon_name(),
            "hp": character.hp,
            "max_hp": character.max_hp,
            "can_cast_spells": character.can_cast_spells() if hasattr(character, 'can_cast_spells') else False
        }
    
    def _get_style_prompt(self) -> str:
        """Get the system prompt based on current narrative style."""
        style_prompts = {
            NarrativeStyle.CLASSIC: "You are a classic D&D Dungeon Master. Provide traditional fantasy narration that captures the spirit of tabletop RPGs. Keep descriptions clear and atmospheric.",
            
            NarrativeStyle.EPIC: "You are an epic storyteller. Create dramatic, heroic narrations with vivid imagery and grand language. Make every action feel legendary and important.",
            
            NarrativeStyle.DARK: "You are a dark fantasy narrator. Use grimmer tones and more serious descriptions. Focus on the danger and stakes of combat.",
            
            NarrativeStyle.HUMOROUS: "You are a light-hearted game narrator. Add wit and humor to descriptions while keeping them engaging. Don't be afraid to be playful.",
            
            NarrativeStyle.DETAILED: "You are a highly descriptive narrator. Provide rich, detailed descriptions of actions, environments, and character movements. Paint vivid pictures with words."
        }
        
        base_prompt = style_prompts.get(self.narrative_style, style_prompts[NarrativeStyle.CLASSIC])
        
        return f"""{base_prompt}

Keep narrations to 1-3 sentences. Focus on the immediate action. Use present tense.
Be concise but evocative. Don't repeat information already provided."""
    
    def _call_openai(self, prompt: str, context: str = "") -> str:
        """
        Make a call to OpenAI API with error handling.
        
        Args:
            prompt: The prompt to send
            context: Additional context information
            
        Returns:
            Generated narrative text
        """
        try:
            messages = [
                {"role": "system", "content": self._get_style_prompt()},
            ]
            
            if context:
                messages.append({"role": "user", "content": f"Context: {context}"})
            
            messages.append({"role": "user", "content": prompt})
            
            # Try new client format first, fall back to legacy if needed
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=0.7,
                    frequency_penalty=0.3,
                    presence_penalty=0.2
                )
                return response.choices[0].message.content.strip()
            except AttributeError:
                # Legacy OpenAI format
                response = openai.ChatCompletion.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=0.7,
                    frequency_penalty=0.3,
                    presence_penalty=0.2
                )
                return response.choices[0].message.content.strip()
            
        except Exception as e:
            # Fallback to basic description if API fails
            return f"[API Error: {str(e)[:50]}...] The action occurs as described."
    
    def narrate_attack(
        self, 
        attacker: str, 
        target: str, 
        weapon: str, 
        damage: int, 
        hit: bool,
        critical: bool = False,
        spell_attack: bool = False
    ) -> str:
        """
        Generate narrative for an attack.
        
        Args:
            attacker: Name of the attacking entity
            target: Name of the target entity  
            weapon: Weapon or spell being used
            damage: Damage dealt (0 if miss)
            hit: Whether the attack hit
            critical: Whether it was a critical hit
            spell_attack: Whether this was a spell attack
            
        Returns:
            Narrative description of the attack
        """
        # Get context about the characters
        attacker_context = self.character_context.get(attacker, {})
        target_context = self.character_context.get(target, {})
        
        context_str = f"Attacker: {attacker} (Race: {attacker_context.get('race', 'unknown')}, Level: {attacker_context.get('level', 1)}). "
        context_str += f"Target: {target} (HP: {target_context.get('hp', '?')}/{target_context.get('max_hp', '?')})"
        
        if hit:
            if critical:
                prompt = f"{attacker} lands a critical hit on {target} with {weapon}, dealing {damage} damage. Describe this devastating blow."
            elif spell_attack:
                prompt = f"{attacker} successfully casts {weapon} at {target}, dealing {damage} magical damage. Describe the spell's effect."
            else:
                prompt = f"{attacker} strikes {target} with {weapon}, dealing {damage} damage. Describe the successful attack."
        else:
            if spell_attack:
                prompt = f"{attacker} casts {weapon} at {target}, but the spell fails to connect. Describe the missed magic."
            else:
                prompt = f"{attacker} attacks {target} with {weapon} but misses. Describe the failed attack."
        
        # Record the combat event
        event = CombatEvent(
            event_type="attack",
            attacker=attacker,
            target=target,
            weapon=weapon,
            damage=damage if hit else 0,
            hit=hit,
            critical=critical
        )
        self.combat_history.append(event)
        
        return self._call_openai(prompt, context_str)
    
    def narrate_spell_cast(
        self,
        caster: str,
        target: Optional[str],
        spell_name: str,
        effect_description: str,
        healing: Optional[int] = None,
        damage: Optional[int] = None
    ) -> str:
        """
        Generate narrative for spell casting.
        
        Args:
            caster: Name of the spell caster
            target: Name of the target (if applicable)
            spell_name: Name of the spell
            effect_description: Description of the spell's effect
            healing: Amount of healing done (if any)
            damage: Amount of damage done (if any)
            
        Returns:
            Narrative description of the spell casting
        """
        caster_context = self.character_context.get(caster, {})
        context_str = f"Caster: {caster} (Level: {caster_context.get('level', 1)})"
        
        if healing:
            prompt = f"{caster} casts {spell_name} on {target or 'themselves'}, healing for {healing} points. The spell {effect_description.lower()}. Describe the magical healing."
        elif damage:
            prompt = f"{caster} casts {spell_name} at {target}, dealing {damage} magical damage. The spell {effect_description.lower()}. Describe the magical attack."
        else:
            prompt = f"{caster} casts {spell_name}. The spell {effect_description.lower()}. Describe the magical effect."
        
        return self._call_openai(prompt, context_str)
    
    def narrate_combat_start(self, player: str, enemy: str, environment: str = "") -> str:
        """
        Generate narrative for combat beginning.
        
        Args:
            player: Player character name
            enemy: Enemy name
            environment: Optional description of the battlefield
            
        Returns:
            Narrative description of combat starting
        """
        player_context = self.character_context.get(player, {})
        context_str = f"Hero: {player} (Race: {player_context.get('race', 'unknown')}, Level: {player_context.get('level', 1)}, Weapon: {player_context.get('weapon', 'unknown')})"
        
        if environment:
            prompt = f"Combat begins between {player} and {enemy} in {environment}. Describe the tense moment as battle is about to commence."
        else:
            prompt = f"Combat begins between {player} and {enemy}. Describe the tense moment as battle is about to commence."
        
        return self._call_openai(prompt, context_str)
    
    def narrate_combat_end(self, winner: str, loser: str, victory_type: str) -> str:
        """
        Generate narrative for combat ending.
        
        Args:
            winner: Name of the victorious entity
            loser: Name of the defeated entity
            victory_type: Type of victory ("defeat", "fled", etc.)
            
        Returns:
            Narrative description of combat ending
        """
        if victory_type == "defeat":
            prompt = f"{winner} emerges victorious over the defeated {loser}. Describe the moment of triumph and the aftermath of battle."
        elif victory_type == "fled":
            prompt = f"{loser} flees from combat against {winner}. Describe their escape and {winner}'s reaction."
        else:
            prompt = f"Combat between {winner} and {loser} ends. Describe the conclusion of the battle."
        
        return self._call_openai(prompt)
    
    def narrate_player_action(self, player: str, action: str, context: str = "") -> str:
        """
        Generate narrative for general player actions.
        
        Args:
            player: Player character name
            action: Description of the action taken
            context: Additional context about the situation
            
        Returns:
            Narrative description of the action
        """
        player_context = self.character_context.get(player, {})
        context_str = f"Player: {player} (Level: {player_context.get('level', 1)})"
        if context:
            context_str += f". Situation: {context}"
        
        prompt = f"{player} {action}. Provide a brief narrative description of this action."
        
        return self._call_openai(prompt, context_str)
    
    def get_combat_summary(self) -> str:
        """
        Generate a summary of the recent combat.
        
        Returns:
            Narrative summary of combat events
        """
        if not self.combat_history:
            return "No combat has occurred yet."
        
        recent_events = self.combat_history[-5:]  # Last 5 events
        events_summary = ". ".join([
            f"{event.attacker} {'hit' if event.hit else 'missed'} {event.target}"
            for event in recent_events
        ])
        
        prompt = f"Provide a brief summary of this recent combat: {events_summary}"
        
        return self._call_openai(prompt)
    
    def clear_combat_history(self) -> None:
        """Clear the combat history for a fresh start."""
        self.combat_history = []


def create_dungeon_master(api_key: str, style: str = "classic") -> Optional[DungeonMaster]:
    """
    Factory function to create a DungeonMaster with error handling.
    
    Args:
        api_key: OpenAI API key
        style: Narrative style name
        
    Returns:
        DungeonMaster instance or None if creation fails
    """
    try:
        style_enum = NarrativeStyle(style.lower())
        return DungeonMaster(api_key, style_enum)
    except (ImportError, ValueError) as e:
        print(f"Failed to create DungeonMaster: {e}")
        return None


if __name__ == "__main__":
    print("DungeonMaster module - import this to create AI-powered narration!")