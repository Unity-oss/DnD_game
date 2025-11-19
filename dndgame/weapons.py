"""
Weapon system for the D&D game.

Provides different weapon types with varying damage dice, attack bonuses,
and special properties. Supports both melee and ranged weapons with
different damage profiles and characteristics.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
from dndgame.dice import roll


class DamageType(Enum):
    """Types of damage that weapons can deal."""
    SLASHING = "slashing"
    PIERCING = "piercing"
    BLUDGEONING = "bludgeoning"
    FIRE = "fire"
    COLD = "cold"
    LIGHTNING = "lightning"
    POISON = "poison"


class WeaponProperty(Enum):
    """Special properties that weapons can have."""
    FINESSE = "finesse"       # Can use DEX instead of STR for attacks
    LIGHT = "light"           # Can be used for two-weapon fighting
    HEAVY = "heavy"           # Small creatures have disadvantage
    REACH = "reach"           # Adds 5 feet to attack range
    THROWN = "thrown"         # Can be thrown as ranged weapon
    VERSATILE = "versatile"   # Can be used one or two-handed
    RANGED = "ranged"         # Ranged weapon
    MAGIC = "magic"           # Magical weapon with bonus


@dataclass
class Weapon:
    """
    Represents a weapon with damage dice, properties, and modifiers.
    
    Attributes:
        name: Display name of the weapon
        damage_dice: Number of dice to roll (e.g., 1 for 1d8)
        damage_die: Type of die to roll (e.g., 8 for d8)
        damage_type: Type of damage dealt
        properties: Special weapon properties
        attack_bonus: Magic bonus to attack rolls
        damage_bonus: Magic bonus to damage rolls
        cost_gp: Cost in gold pieces
        weight_lbs: Weight in pounds
        description: Flavor text description
    """
    name: str
    damage_dice: int
    damage_die: int
    damage_type: DamageType
    properties: List[WeaponProperty]
    attack_bonus: int = 0
    damage_bonus: int = 0
    cost_gp: int = 0
    weight_lbs: float = 0.0
    description: str = ""
    
    def roll_damage(self, ability_modifier: int = 0) -> int:
        """
        Roll damage for this weapon.
        
        Args:
            ability_modifier: STR or DEX modifier to add to damage
            
        Returns:
            Total damage dealt
        """
        base_damage = roll(self.damage_die, self.damage_dice)
        return base_damage + ability_modifier + self.damage_bonus
    
    def get_attack_modifier(self, str_mod: int, dex_mod: int) -> int:
        """
        Get the attack modifier for this weapon.
        
        Args:
            str_mod: Strength modifier
            dex_mod: Dexterity modifier
            
        Returns:
            Attack modifier to add to attack rolls
        """
        if WeaponProperty.FINESSE in self.properties:
            # Use better of STR or DEX
            ability_mod = max(str_mod, dex_mod)
        elif WeaponProperty.RANGED in self.properties:
            # Ranged weapons use DEX
            ability_mod = dex_mod
        else:
            # Melee weapons use STR by default
            ability_mod = str_mod
            
        return ability_mod + self.attack_bonus
    
    def get_damage_modifier(self, str_mod: int, dex_mod: int) -> int:
        """
        Get the damage modifier for this weapon.
        
        Args:
            str_mod: Strength modifier
            dex_mod: Dexterity modifier
            
        Returns:
            Damage modifier to add to damage rolls
        """
        if WeaponProperty.FINESSE in self.properties:
            # Use better of STR or DEX
            ability_mod = max(str_mod, dex_mod)
        elif WeaponProperty.RANGED in self.properties:
            # Ranged weapons use DEX
            ability_mod = dex_mod
        else:
            # Melee weapons use STR by default
            ability_mod = str_mod
            
        return ability_mod
    
    def __str__(self) -> str:
        """String representation of the weapon."""
        damage_str = f"{self.damage_dice}d{self.damage_die}"
        if self.damage_bonus > 0:
            damage_str += f"+{self.damage_bonus}"
        
        properties_str = ", ".join(prop.value for prop in self.properties)
        if properties_str:
            properties_str = f" ({properties_str})"
        
        return f"{self.name}: {damage_str} {self.damage_type.value}{properties_str}"


# Predefined weapon catalog
WEAPON_CATALOG: Dict[str, Weapon] = {
    # Simple Melee Weapons
    "dagger": Weapon(
        name="Dagger",
        damage_dice=1,
        damage_die=4,
        damage_type=DamageType.PIERCING,
        properties=[WeaponProperty.FINESSE, WeaponProperty.LIGHT, WeaponProperty.THROWN],
        cost_gp=2,
        weight_lbs=1.0,
        description="A simple, versatile blade good for both melee and throwing."
    ),
    
    "club": Weapon(
        name="Club",
        damage_dice=1,
        damage_die=4,
        damage_type=DamageType.BLUDGEONING,
        properties=[WeaponProperty.LIGHT],
        cost_gp=1,
        weight_lbs=2.0,
        description="A simple wooden club. Crude but effective."
    ),
    
    "quarterstaff": Weapon(
        name="Quarterstaff",
        damage_dice=1,
        damage_die=6,
        damage_type=DamageType.BLUDGEONING,
        properties=[WeaponProperty.VERSATILE],
        cost_gp=2,
        weight_lbs=4.0,
        description="A sturdy wooden staff. Can be wielded with both hands for extra damage."
    ),
    
    # Martial Melee Weapons
    "longsword": Weapon(
        name="Longsword",
        damage_dice=1,
        damage_die=8,
        damage_type=DamageType.SLASHING,
        properties=[WeaponProperty.VERSATILE],
        cost_gp=15,
        weight_lbs=3.0,
        description="A well-balanced sword favored by knights and warriors."
    ),
    
    "rapier": Weapon(
        name="Rapier",
        damage_dice=1,
        damage_die=8,
        damage_type=DamageType.PIERCING,
        properties=[WeaponProperty.FINESSE],
        cost_gp=25,
        weight_lbs=2.0,
        description="An elegant thrusting sword that relies on precision over strength."
    ),
    
    "greataxe": Weapon(
        name="Greataxe",
        damage_dice=1,
        damage_die=12,
        damage_type=DamageType.SLASHING,
        properties=[WeaponProperty.HEAVY],
        cost_gp=30,
        weight_lbs=7.0,
        description="A massive two-handed axe that deals devastating damage."
    ),
    
    "greatsword": Weapon(
        name="Greatsword",
        damage_dice=2,
        damage_die=6,
        damage_type=DamageType.SLASHING,
        properties=[WeaponProperty.HEAVY],
        cost_gp=50,
        weight_lbs=6.0,
        description="A massive two-handed sword wielded by elite warriors."
    ),
    
    # Ranged Weapons
    "shortbow": Weapon(
        name="Shortbow",
        damage_dice=1,
        damage_die=6,
        damage_type=DamageType.PIERCING,
        properties=[WeaponProperty.RANGED],
        cost_gp=25,
        weight_lbs=2.0,
        description="A compact bow suitable for quick shots and mobile combat."
    ),
    
    "longbow": Weapon(
        name="Longbow",
        damage_dice=1,
        damage_die=8,
        damage_type=DamageType.PIERCING,
        properties=[WeaponProperty.RANGED, WeaponProperty.HEAVY],
        cost_gp=50,
        weight_lbs=2.0,
        description="A powerful bow with impressive range and stopping power."
    ),
    
    "crossbow": Weapon(
        name="Light Crossbow",
        damage_dice=1,
        damage_die=8,
        damage_type=DamageType.PIERCING,
        properties=[WeaponProperty.RANGED],
        cost_gp=25,
        weight_lbs=5.0,
        description="A mechanical bow that's easy to use but slow to reload."
    ),
    
    # Magic Weapons
    "flame_sword": Weapon(
        name="Flame Tongue Longsword",
        damage_dice=1,
        damage_die=8,
        damage_type=DamageType.SLASHING,
        properties=[WeaponProperty.VERSATILE, WeaponProperty.MAGIC],
        attack_bonus=1,
        damage_bonus=1,
        cost_gp=500,
        weight_lbs=3.0,
        description="A magical sword wreathed in harmless flames that spring to life in combat."
    ),
    
    "frost_dagger": Weapon(
        name="Frost Dagger",
        damage_dice=1,
        damage_die=4,
        damage_type=DamageType.PIERCING,
        properties=[WeaponProperty.FINESSE, WeaponProperty.LIGHT, WeaponProperty.MAGIC],
        attack_bonus=1,
        damage_bonus=1,
        cost_gp=200,
        weight_lbs=1.0,
        description="A dagger of ice that never melts, dealing cold damage on impact."
    ),
}


def get_weapon(weapon_name: str) -> Optional[Weapon]:
    """
    Get a weapon by name from the catalog.
    
    Args:
        weapon_name: Name of the weapon to retrieve
        
    Returns:
        Weapon object if found, None otherwise
    """
    return WEAPON_CATALOG.get(weapon_name.lower())


def get_weapon_names() -> List[str]:
    """
    Get a list of all available weapon names.
    
    Returns:
        List of weapon names from the catalog
    """
    return list(WEAPON_CATALOG.keys())


def get_weapons_by_type(weapon_type: str) -> List[Weapon]:
    """
    Get weapons filtered by type (simple, martial, ranged, magic).
    
    Args:
        weapon_type: Type filter to apply
        
    Returns:
        List of weapons matching the type
    """
    if weapon_type.lower() == "simple":
        simple_weapons = ["dagger", "club", "quarterstaff"]
        return [WEAPON_CATALOG[name] for name in simple_weapons]
    elif weapon_type.lower() == "martial":
        martial_weapons = ["longsword", "rapier", "greataxe", "greatsword"]
        return [WEAPON_CATALOG[name] for name in martial_weapons]
    elif weapon_type.lower() == "ranged":
        return [weapon for weapon in WEAPON_CATALOG.values() 
                if WeaponProperty.RANGED in weapon.properties]
    elif weapon_type.lower() == "magic":
        return [weapon for weapon in WEAPON_CATALOG.values() 
                if WeaponProperty.MAGIC in weapon.properties]
    else:
        return list(WEAPON_CATALOG.values())