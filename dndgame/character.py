from __future__ import annotations
from typing import Dict, Optional
from dndgame.entity import Entity
from dndgame.dice import roll
from dndgame.races import get_race
from dndgame.weapons import get_weapon
from dndgame.magic import SpellBook, create_starter_spellbook


class Character(Entity):
    """
    Represents a playable character in a D&D-style game.
    
    A Character has core D&D attributes including the six ability scores
    (STR, DEX, CON, INT, WIS, CHA), hit points, armor class, and racial traits.
    Extends Entity with character-specific features like race and stat rolling.
    
    Attributes:
        name (str): The character's name
        race (str): The character's race (Human, Elf, Dwarf, Halfling)
        stats (Dict[str, int]): Ability scores dictionary with keys STR, DEX, CON, INT, WIS, CHA
        base_hp (int): Base hit points before CON modifier
        hp (int): Current hit points
        max_hp (int): Maximum hit points (base_hp + CON modifier)
        level (int): Character level (starts at 1)
        armor_class (int): Armor class for combat (starts at 10)
    
    Example:
        >>> char = Character("Gandalf", "Human", 10)
        >>> char.roll_stats()
        >>> char.apply_racial_bonuses()
        >>> print(f"{char.name} has {char.hp} HP")
    """
    
    def __init__(self, name: str, race: str, base_hp: int) -> None:
        """
        Initialize a new character.
        
        Args:
            name: The character's name
            race: The character's race (Human, Elf, Dwarf, or Halfling)
            base_hp: Base hit points before racial/ability modifiers
            
        Example:
            >>> char = Character("Aragorn", "Human", 12)
        """
        # Initialize with placeholder HP, will be set properly in roll_stats
        super().__init__(name, base_hp, armor_class=10, level=1)
        self.race: str = race
        self.base_hp: int = base_hp
        self.experience_points: int = 0
        self.spellbook: Optional[SpellBook] = None  # Will be created at level 3
        
        # Start with basic weapon - everyone gets a dagger
        starting_weapon = get_weapon("dagger")
        self.equip_weapon(starting_weapon)

    def get_attack_damage(self) -> int:
        """
        Calculate damage for character attack.
        
        Uses equipped weapon damage or unarmed damage if no weapon.
        
        Returns:
            Damage value for a successful attack
        """
        if self.weapon:
            damage_modifier = self.weapon.get_damage_modifier(
                self.get_modifier('STR'), 
                self.get_modifier('DEX')
            )
            return self.weapon.roll_damage(damage_modifier)
        else:
            # Unarmed attack: 1 + STR modifier
            return 1 + max(0, self.get_modifier('STR'))
    
    def get_character_sheet(self) -> str:
        """
        Get a formatted character sheet display.
        
        Returns:
            Formatted character information
        """
        lines = []
        lines.append(f"=== {self.name} the {self.race} ===")
        lines.append(f"Level {self.level} | XP: {self.experience_points}")
        lines.append(f"HP: {self.hp}/{self.max_hp} | AC: {self.armor_class}")
        lines.append("")
        
        # Ability Scores
        lines.append("Ability Scores:")
        for stat, value in self.stats.items():
            modifier = self.get_modifier(stat)
            mod_str = f"+{modifier}" if modifier >= 0 else str(modifier)
            lines.append(f"  {stat}: {value} ({mod_str})")
        lines.append("")
        
        # Equipment
        lines.append(f"Weapon: {self.get_equipped_weapon_name()}")
        if self.weapon:
            lines.append(f"  {self.weapon}")
        lines.append("")
        
        # Spellcasting
        if self.spellbook:
            lines.append(f"Spellcasting: {self.spellbook}")
            available_spells = self.get_available_spells()
            if available_spells:
                lines.append("Available Spells:")
                for spell in available_spells:
                    lines.append(f"  • {spell.name} (Level {spell.level})")
            lines.append("")
        
        return "\n".join(lines)

    def roll_stats(self) -> None:
        """
        Roll all six ability scores using 3d6 for each.
        
        Rolls STR, DEX, CON, INT, WIS, and CHA using dice.roll(6, 3).
        Also calculates max_hp and current hp based on CON modifier.
        Prints rolling progress to console.
        
        Example:
            >>> char.roll_stats()
            Rolling stats...
            Rolling STR...
            Rolling 3d6: [4, 2, 6] = 12
            ... (continues for all stats)
        """
        print("Rolling stats...\\n")
        stats = ["STR", "DEX", "CON", "INT", "WIS", "CHA"]
        # Use map for functional approach to rolling stats
        list(map(self._roll_and_assign_stat, stats))

        # Recalculate HP with CON modifier
        con_modifier = self.get_modifier("CON")
        self.max_hp = self.base_hp + con_modifier
        self.hp = self.max_hp

    def _roll_and_assign_stat(self, stat: str) -> None:
        """
        Helper method to roll and assign a single stat with printing.
        
        Args:
            stat: The stat name to roll for (e.g., "STR", "DEX")
        """
        print(f"Rolling {stat}...")
        self.stats[stat] = roll(6, 3)

    def apply_racial_bonuses(self) -> None:
        """
        Apply racial ability score bonuses based on character race.
        
        Uses the race configuration system to apply bonuses dynamically.
        This allows for easy addition of new races without code changes.
        
        Should be called after roll_stats() to apply bonuses to rolled scores.
        
        Example:
            >>> char = Character("Gimli", "Dwarf", 10)
            >>> char.roll_stats()
            >>> char.apply_racial_bonuses()  # CON gets +2 bonus
        """
        race_config = get_race(self.race)
        race_config.apply_bonuses(self.stats)
    
    def unlock_spellcasting(self) -> None:
        """
        Unlock spellcasting for this character (typically at level 3).
        """
        if not self.spellbook:
            self.spellbook = create_starter_spellbook(self.name, self.level)
            print(f"{self.name} has unlocked spellcasting!")
            print(f"Spellbook: {self.spellbook}")
    
    def can_cast_spells(self) -> bool:
        """
        Check if this character can cast spells.
        
        Returns:
            True if character has a spellbook and available spells
        """
        return self.spellbook is not None and len(self.spellbook.known_spells) > 0
    
    def get_available_spells(self) -> list:
        """
        Get spells this character can currently cast.
        
        Returns:
            List of available spells
        """
        if self.spellbook:
            return self.spellbook.get_available_spells()
        return []
    
    def cast_spell(self, spell_name: str, target=None) -> dict:
        """
        Cast a spell by name.
        
        Args:
            spell_name: Name of spell to cast
            target: Target entity (if applicable)
            
        Returns:
            Dictionary with spell results
        """
        if not self.spellbook:
            return {"success": False, "message": "No spellbook available"}
        
        # Find the spell
        spell = None
        for known_spell in self.spellbook.known_spells:
            if known_spell.name.lower() == spell_name.lower():
                spell = known_spell
                break
        
        if not spell:
            return {"success": False, "message": f"Spell '{spell_name}' not known"}
        
        if not self.spellbook.can_cast_spell(spell):
            return {"success": False, "message": "No spell slots available"}
        
        # Use spell slot and cast
        self.spellbook.use_spell_slot(spell)
        result = spell.cast(self, target)
        
        return result
