"""
Experience and leveling system for the D&D game.

Provides experience point tracking, level progression, and automatic
stat improvements as characters gain levels.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, TYPE_CHECKING
from dndgame.weapons import get_weapon

if TYPE_CHECKING:
    from dndgame.character import Character


@dataclass
class LevelBenefit:
    """Benefits gained when reaching a specific level."""
    level: int
    hit_points: int
    new_abilities: List[str]
    spell_slots: Dict[int, int]
    weapon_unlocks: List[str]
    description: str


# Experience point thresholds for each level
LEVEL_THRESHOLDS = {
    1: 0,
    2: 300,
    3: 900,
    4: 2700,
    5: 6500,
    6: 14000,
    7: 23000,
    8: 34000,
    9: 48000,
    10: 64000,
}

# Level benefits for each level
LEVEL_BENEFITS: Dict[int, LevelBenefit] = {
    2: LevelBenefit(
        level=2,
        hit_points=6,
        new_abilities=["Action Surge"],
        spell_slots={1: 3, 2: 0, 3: 0},
        weapon_unlocks=["longsword", "shortbow"],
        description="Gain Action Surge ability and access to martial weapons."
    ),
    3: LevelBenefit(
        level=3,
        hit_points=6,
        new_abilities=["Spellcasting"],
        spell_slots={1: 4, 2: 2, 3: 0},
        weapon_unlocks=["rapier", "crossbow"],
        description="Unlock spellcasting abilities and 2nd level spell slots."
    ),
    4: LevelBenefit(
        level=4,
        hit_points=6,
        new_abilities=["Ability Score Improvement"],
        spell_slots={1: 4, 2: 3, 3: 0},
        weapon_unlocks=["greatsword"],
        description="Improve one ability score by 2 points or two scores by 1 point each."
    ),
    5: LevelBenefit(
        level=5,
        hit_points=6,
        new_abilities=["Extra Attack"],
        spell_slots={1: 4, 2: 3, 3: 2},
        weapon_unlocks=["greataxe", "longbow"],
        description="Gain extra attack and access to 3rd level spells."
    ),
}

# Experience rewards for different activities
XP_REWARDS = {
    "goblin_defeat": 50,
    "orc_defeat": 100,
    "dragon_defeat": 1000,
    "quest_complete_easy": 100,
    "quest_complete_medium": 250,
    "quest_complete_hard": 500,
    "puzzle_solved": 75,
    "trap_disarmed": 25,
    "social_encounter": 50,
}


class ExperienceManager:
    """
    Manages experience points and level progression for characters.
    """
    
    @staticmethod
    def calculate_level_from_xp(xp: int) -> int:
        """
        Calculate character level based on experience points.
        
        Args:
            xp: Current experience points
            
        Returns:
            Character level (1-10)
        """
        for level in range(10, 0, -1):
            if xp >= LEVEL_THRESHOLDS[level]:
                return level
        return 1
    
    @staticmethod
    def xp_needed_for_next_level(current_xp: int) -> Optional[int]:
        """
        Calculate XP needed to reach the next level.
        
        Args:
            current_xp: Current experience points
            
        Returns:
            XP needed for next level, or None if at max level
        """
        current_level = ExperienceManager.calculate_level_from_xp(current_xp)
        next_level = current_level + 1
        
        if next_level in LEVEL_THRESHOLDS:
            return LEVEL_THRESHOLDS[next_level] - current_xp
        return None  # At max level
    
    @staticmethod
    def award_experience(character: 'Character', xp_amount: int, reason: str = "") -> bool:
        """
        Award experience points to a character and check for level up.
        
        Args:
            character: The character to award XP to
            xp_amount: Amount of XP to award
            reason: Reason for the XP award
            
        Returns:
            True if character leveled up, False otherwise
        """
        old_level = character.level
        character.experience_points += xp_amount
        new_level = ExperienceManager.calculate_level_from_xp(character.experience_points)
        
        print(f"{character.name} gains {xp_amount} XP{' for ' + reason if reason else ''}!")
        print(f"Total XP: {character.experience_points}")
        
        if new_level > old_level:
            ExperienceManager._level_up_character(character, old_level, new_level)
            return True
        
        # Show progress toward next level
        xp_needed = ExperienceManager.xp_needed_for_next_level(character.experience_points)
        if xp_needed:
            print(f"XP needed for level {new_level + 1}: {xp_needed}")
        
        return False
    
    @staticmethod
    def _level_up_character(character: 'Character', old_level: int, new_level: int) -> None:
        """
        Handle character level up mechanics.
        
        Args:
            character: Character that leveled up
            old_level: Previous level
            new_level: New level
        """
        print(f"\n🎉 {character.name} LEVEL UP! 🎉")
        print(f"Level {old_level} → Level {new_level}")
        
        # Update character level
        character.level = new_level
        
        # Apply benefits for each level gained
        for level in range(old_level + 1, new_level + 1):
            if level in LEVEL_BENEFITS:
                ExperienceManager._apply_level_benefits(character, LEVEL_BENEFITS[level])
    
    @staticmethod
    def _apply_level_benefits(character: 'Character', benefits: LevelBenefit) -> None:
        """
        Apply the benefits of reaching a specific level.
        
        Args:
            character: Character receiving benefits
            benefits: Benefits to apply
        """
        print(f"\n--- Level {benefits.level} Benefits ---")
        print(benefits.description)
        
        # Increase hit points
        old_hp = character.max_hp
        character.max_hp += benefits.hit_points
        character.hp += benefits.hit_points  # Also heal to new max
        print(f"Hit Points: {old_hp} → {character.max_hp}")
        
        # Update spell slots if character has spellcasting
        if hasattr(character, 'spellbook') and character.spellbook:
            for slot_level, slots in benefits.spell_slots.items():
                if slots > 0:
                    character.spellbook.spell_slots[slot_level] = slots
                    print(f"Spell Slots Level {slot_level}: {slots}")
        
        # Unlock new weapons
        if benefits.weapon_unlocks:
            print("New weapons available:")
            for weapon_name in benefits.weapon_unlocks:
                weapon = get_weapon(weapon_name)
                if weapon:
                    print(f"  • {weapon.name}: {weapon}")
        
        # Show new abilities
        if benefits.new_abilities:
            print("New abilities gained:")
            for ability in benefits.new_abilities:
                print(f"  • {ability}")
        
        # Special level 4 ability score improvement
        if benefits.level == 4:
            ExperienceManager._ability_score_improvement(character)
    
    @staticmethod
    def _ability_score_improvement(character: 'Character') -> None:
        """
        Handle ability score improvement at level 4.
        
        Args:
            character: Character receiving the improvement
        """
        print("\nAbility Score Improvement!")
        print("Choose how to improve your stats:")
        print("1. Increase one ability by 2 points")
        print("2. Increase two abilities by 1 point each")
        
        # For simplicity, automatically improve the character's best stats
        # In a real game, this would be player choice
        stats = character.stats.copy()
        highest_stat = max(stats, key=stats.get)
        second_highest = max(stat for stat in stats if stat != highest_stat)
        
        # Improve the two highest stats by 1 each
        character.stats[highest_stat] += 1
        character.stats[second_highest] += 1
        
        print(f"Improved {highest_stat} and {second_highest} by 1 each!")
        print(f"New {highest_stat}: {character.stats[highest_stat]}")
        print(f"New {second_highest}: {character.stats[second_highest]}")
        
        # Recalculate HP if CON was improved
        if second_highest == "CON" or highest_stat == "CON":
            old_max = character.max_hp
            con_modifier = character.get_modifier("CON")
            character.max_hp = character.base_hp + (con_modifier * character.level)
            character.hp += (character.max_hp - old_max)  # Heal for the difference
            print(f"Constitution bonus increased HP: {old_max} → {character.max_hp}")


def get_xp_reward(activity: str) -> int:
    """
    Get the XP reward for a specific activity.
    
    Args:
        activity: The activity name (e.g., "goblin_defeat")
        
    Returns:
        XP reward amount
    """
    return XP_REWARDS.get(activity, 0)


def award_combat_xp(character: 'Character', enemy_name: str, enemy_level: int) -> bool:
    """
    Award XP for defeating an enemy in combat.
    
    Args:
        character: Character to award XP to
        enemy_name: Name of defeated enemy
        enemy_level: Level of defeated enemy
        
    Returns:
        True if character leveled up
    """
    # Base XP reward varies by enemy type and level
    base_xp = XP_REWARDS.get(f"{enemy_name.lower()}_defeat", 50)
    level_multiplier = max(1, enemy_level)
    total_xp = base_xp * level_multiplier
    
    return ExperienceManager.award_experience(
        character, 
        total_xp, 
        f"defeating {enemy_name}"
    )


def create_level_progress_display(character: 'Character') -> str:
    """
    Create a visual display of character level progress.
    
    Args:
        character: Character to display progress for
        
    Returns:
        Formatted progress string
    """
    current_xp = character.experience_points
    current_level = character.level
    
    if current_level >= 10:
        return f"Level {current_level} (MAX LEVEL) - {current_xp} XP"
    
    next_level_xp = LEVEL_THRESHOLDS[current_level + 1]
    current_level_xp = LEVEL_THRESHOLDS[current_level]
    
    progress = current_xp - current_level_xp
    needed = next_level_xp - current_level_xp
    percentage = (progress / needed) * 100
    
    # Create a simple progress bar
    bar_length = 20
    filled = int((progress / needed) * bar_length)
    bar = "█" * filled + "░" * (bar_length - filled)
    
    return f"Level {current_level} [{bar}] {percentage:.1f}% ({progress}/{needed} XP)"