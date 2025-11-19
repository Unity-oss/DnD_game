"""
Enhanced spellcasting system for the D&D game.

Provides a comprehensive spell system with different schools of magic,
spell levels, components, and casting mechanics. Supports both prepared
and known spellcasting systems.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple, TYPE_CHECKING
from dndgame.dice import roll

if TYPE_CHECKING:
    from dndgame.entity import Entity


class SpellSchool(Enum):
    """Schools of magic in D&D."""
    ABJURATION = "Abjuration"
    CONJURATION = "Conjuration"
    DIVINATION = "Divination"
    ENCHANTMENT = "Enchantment"
    EVOCATION = "Evocation"
    ILLUSION = "Illusion"
    NECROMANCY = "Necromancy"
    TRANSMUTATION = "Transmutation"


class SpellComponent(Enum):
    """Types of spell components required for casting."""
    VERBAL = "V"      # Spoken incantation
    SOMATIC = "S"     # Hand gestures
    MATERIAL = "M"    # Physical components


class DamageType(Enum):
    """Types of damage spells can deal."""
    FIRE = "fire"
    COLD = "cold"
    LIGHTNING = "lightning"
    ACID = "acid"
    POISON = "poison"
    NECROTIC = "necrotic"
    RADIANT = "radiant"
    PSYCHIC = "psychic"
    FORCE = "force"


@dataclass
class SpellEffect:
    """Represents the effect of a spell."""
    damage_dice: int = 0
    damage_die: int = 0
    damage_type: Optional[DamageType] = None
    healing: int = 0
    duration_rounds: int = 0
    save_type: Optional[str] = None  # "DEX", "CON", etc.
    save_dc: int = 0
    
    def roll_damage(self, caster_level: int = 1) -> int:
        """Roll damage for this spell effect."""
        if self.damage_dice > 0:
            base_damage = roll(self.damage_die, self.damage_dice)
            # Some spells scale with caster level
            level_bonus = max(0, (caster_level - 1) // 2)
            return base_damage + level_bonus
        return 0
    
    def roll_healing(self, caster_level: int = 1) -> int:
        """Roll healing for this spell effect."""
        if self.healing > 0:
            # Simple healing scales with level
            return self.healing + (caster_level - 1)
        return 0


@dataclass
class Spell:
    """
    Represents a magical spell with all its properties.
    
    Attributes:
        name: The spell's name
        level: Spell level (0-9, where 0 is a cantrip)
        school: School of magic
        components: Required components for casting
        casting_time: Time required to cast (in actions)
        range_feet: Range in feet (0 for self/touch)
        duration: Duration description
        effect: The spell's mechanical effect
        description: Flavor text description
    """
    name: str
    level: int
    school: SpellSchool
    components: List[SpellComponent]
    casting_time: str
    range_feet: int
    duration: str
    effect: SpellEffect
    description: str
    
    def can_be_cast_by_level(self, caster_level: int) -> bool:
        """Check if a caster of given level can cast this spell."""
        return caster_level >= self.level
    
    def get_spell_slot_level(self) -> int:
        """Get the minimum spell slot level needed to cast this spell."""
        return max(1, self.level)  # Cantrips don't need slots, but for simplicity use level 1
    
    def cast(self, caster: 'Entity', target: Optional['Entity'] = None) -> Dict[str, any]:
        """
        Cast the spell and return its effects.
        
        Args:
            caster: The entity casting the spell
            target: The target entity (if applicable)
            
        Returns:
            Dictionary describing the spell's effects
        """
        result = {
            "spell_name": self.name,
            "caster": caster.name,
            "target": target.name if target else None,
            "damage": 0,
            "healing": 0,
            "success": True
        }
        
        # Roll damage if applicable
        if self.effect.damage_dice > 0:
            damage = self.effect.roll_damage(caster.level)
            result["damage"] = damage
            if target:
                actual_damage = target.take_damage(damage)
                result["actual_damage"] = actual_damage
        
        # Roll healing if applicable
        if self.effect.healing > 0:
            healing = self.effect.roll_healing(caster.level)
            result["healing"] = healing
            if target:
                actual_healing = target.heal(healing)
                result["actual_healing"] = actual_healing
        
        return result
    
    def __str__(self) -> str:
        """String representation of the spell."""
        components_str = "".join(comp.value for comp in self.components)
        return f"{self.name} (Level {self.level} {self.school.value}) [{components_str}]"


class SpellBook:
    """
    Manages a collection of known spells for a spellcaster.
    
    Tracks known spells, spell slots, and provides methods for
    spell preparation and casting.
    """
    
    def __init__(self, owner_name: str) -> None:
        """
        Initialize a new spellbook.
        
        Args:
            owner_name: Name of the spellcaster who owns this spellbook
        """
        self.owner_name: str = owner_name
        self.known_spells: List[Spell] = []
        self.spell_slots: Dict[int, int] = {1: 2, 2: 0, 3: 0}  # Level: slots
        self.used_slots: Dict[int, int] = {1: 0, 2: 0, 3: 0}   # Level: used
    
    def add_spell(self, spell: Spell) -> bool:
        """
        Add a spell to the spellbook.
        
        Args:
            spell: The spell to add
            
        Returns:
            True if spell was added, False if already known
        """
        if spell not in self.known_spells:
            self.known_spells.append(spell)
            return True
        return False
    
    def get_available_spells(self, max_level: int = 9) -> List[Spell]:
        """
        Get spells that can be cast with available spell slots.
        
        Args:
            max_level: Maximum spell level to include
            
        Returns:
            List of spells that can currently be cast
        """
        available = []
        for spell in self.known_spells:
            if spell.level <= max_level:
                slot_level = spell.get_spell_slot_level()
                # Check if we have available slots of the required level or higher
                for level, slots in self.spell_slots.items():
                    if level >= slot_level and self.used_slots[level] < slots:
                        available.append(spell)
                        break
        return available
    
    def can_cast_spell(self, spell: Spell) -> bool:
        """Check if a specific spell can be cast."""
        if spell not in self.known_spells:
            return False
        
        slot_level = spell.get_spell_slot_level()
        for level, slots in self.spell_slots.items():
            if level >= slot_level and self.used_slots[level] < slots:
                return True
        return False
    
    def use_spell_slot(self, spell: Spell) -> bool:
        """
        Use a spell slot to cast a spell.
        
        Args:
            spell: The spell being cast
            
        Returns:
            True if slot was used successfully, False if no slots available
        """
        slot_level = spell.get_spell_slot_level()
        for level, slots in self.spell_slots.items():
            if level >= slot_level and self.used_slots[level] < slots:
                self.used_slots[level] += 1
                return True
        return False
    
    def rest(self, long_rest: bool = True) -> None:
        """
        Restore spell slots after a rest.
        
        Args:
            long_rest: If True, restore all slots. If False, restore some slots.
        """
        if long_rest:
            # Long rest restores all spell slots
            self.used_slots = {level: 0 for level in self.used_slots}
        else:
            # Short rest restores some lower-level slots
            for level in [1, 2]:
                if level in self.used_slots and self.used_slots[level] > 0:
                    self.used_slots[level] = max(0, self.used_slots[level] - 1)
    
    def __str__(self) -> str:
        """String representation showing spell slots and known spells."""
        slot_info = []
        for level, total in self.spell_slots.items():
            used = self.used_slots.get(level, 0)
            if total > 0:
                slot_info.append(f"Level {level}: {total - used}/{total}")
        
        return f"{self.owner_name}'s Spellbook: {len(self.known_spells)} spells, Slots: {', '.join(slot_info)}"


# Spell catalog with predefined spells
SPELL_CATALOG: Dict[str, Spell] = {
    # Cantrips (Level 0)
    "light": Spell(
        name="Light",
        level=0,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL, SpellComponent.MATERIAL],
        casting_time="1 action",
        range_feet=0,
        duration="1 hour",
        effect=SpellEffect(),
        description="Creates a bright light for 1 hour, illuminating dark areas."
    ),
    
    "mage_hand": Spell(
        name="Mage Hand",
        level=0,
        school=SpellSchool.CONJURATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC],
        casting_time="1 action",
        range_feet=30,
        duration="1 minute",
        effect=SpellEffect(),
        description="Creates a spectral hand that can manipulate objects at range."
    ),
    
    # Level 1 Spells
    "magic_missile": Spell(
        name="Magic Missile",
        level=1,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC],
        casting_time="1 action",
        range_feet=120,
        duration="Instantaneous",
        effect=SpellEffect(damage_dice=3, damage_die=4, damage_type=DamageType.FORCE),
        description="Shoots 3 glowing darts that automatically hit their target."
    ),
    
    "cure_wounds": Spell(
        name="Cure Wounds",
        level=1,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC],
        casting_time="1 action",
        range_feet=0,
        duration="Instantaneous",
        effect=SpellEffect(healing=8),
        description="Touch a creature to restore hit points."
    ),
    
    "shield": Spell(
        name="Shield",
        level=1,
        school=SpellSchool.ABJURATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC],
        casting_time="1 reaction",
        range_feet=0,
        duration="1 round",
        effect=SpellEffect(duration_rounds=1),
        description="Grants +5 AC until the start of your next turn."
    ),
    
    # Level 2 Spells
    "scorching_ray": Spell(
        name="Scorching Ray",
        level=2,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC],
        casting_time="1 action",
        range_feet=120,
        duration="Instantaneous",
        effect=SpellEffect(damage_dice=2, damage_die=6, damage_type=DamageType.FIRE),
        description="Create 3 rays of fire that strike targets for fire damage."
    ),
    
    "healing_word": Spell(
        name="Healing Word",
        level=2,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL],
        casting_time="1 bonus action",
        range_feet=60,
        duration="Instantaneous",
        effect=SpellEffect(healing=12),
        description="Speak a word of healing to restore hit points at range."
    ),
    
    # Level 3 Spells
    "fireball": Spell(
        name="Fireball",
        level=3,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC, SpellComponent.MATERIAL],
        casting_time="1 action",
        range_feet=150,
        duration="Instantaneous",
        effect=SpellEffect(damage_dice=8, damage_die=6, damage_type=DamageType.FIRE, save_type="DEX", save_dc=15),
        description="A bright streak flashes to create an explosion of flame."
    ),
    
    "lightning_bolt": Spell(
        name="Lightning Bolt",
        level=3,
        school=SpellSchool.EVOCATION,
        components=[SpellComponent.VERBAL, SpellComponent.SOMATIC, SpellComponent.MATERIAL],
        casting_time="1 action",
        range_feet=100,
        duration="Instantaneous",
        effect=SpellEffect(damage_dice=8, damage_die=6, damage_type=DamageType.LIGHTNING, save_type="DEX", save_dc=15),
        description="A stroke of lightning forming a line 100 feet long and 5 feet wide."
    ),
}


def get_spell(spell_name: str) -> Optional[Spell]:
    """Get a spell by name from the catalog."""
    return SPELL_CATALOG.get(spell_name.lower())


def get_spells_by_level(level: int) -> List[Spell]:
    """Get all spells of a specific level."""
    return [spell for spell in SPELL_CATALOG.values() if spell.level == level]


def get_spells_by_school(school: SpellSchool) -> List[Spell]:
    """Get all spells from a specific school."""
    return [spell for spell in SPELL_CATALOG.values() if spell.school == school]


def create_starter_spellbook(caster_name: str, caster_level: int = 1) -> SpellBook:
    """
    Create a starter spellbook with appropriate spells for a new caster.
    
    Args:
        caster_name: Name of the spellcaster
        caster_level: Level of the caster
        
    Returns:
        SpellBook with starter spells
    """
    spellbook = SpellBook(caster_name)
    
    # Add some basic spells based on level
    basic_spells = ["light", "mage_hand", "magic_missile", "cure_wounds"]
    if caster_level >= 3:
        basic_spells.extend(["scorching_ray", "healing_word"])
    if caster_level >= 5:
        basic_spells.extend(["fireball", "lightning_bolt"])
    
    for spell_name in basic_spells:
        spell = get_spell(spell_name)
        if spell and spell.can_be_cast_by_level(caster_level):
            spellbook.add_spell(spell)
    
    # Set appropriate spell slots based on level
    if caster_level >= 1:
        spellbook.spell_slots[1] = min(4, 2 + (caster_level - 1))
    if caster_level >= 3:
        spellbook.spell_slots[2] = min(3, caster_level - 2)
    if caster_level >= 5:
        spellbook.spell_slots[3] = min(2, caster_level - 4)
    
    return spellbook