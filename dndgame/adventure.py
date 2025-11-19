"""
Adventure module for the D&D-style game.

This module provides adventure scenarios that showcase the weapons, magic,
and leveling systems. Adventures progress the player through encounters
that demonstrate all game mechanics.
"""

from __future__ import annotations
from typing import Dict, List, Optional
from dndgame.character import Character
from dndgame.enemy import Goblin
from dndgame.combat import Combat
from dndgame.weapons import get_weapon, WEAPON_CATALOG
from dndgame.leveling import ExperienceManager
from dndgame.input_validation import get_valid_choice
from dndgame.dungeon_master import DungeonMaster, NarrativeStyle, create_dungeon_master


class Adventure:
    """
    Manages a complete adventure campaign with multiple encounters.
    
    Provides a structured progression through combat encounters that
    showcase weapons, spellcasting, and character progression.
    """
    
    def __init__(self, character: Character, dungeon_master: Optional[DungeonMaster] = None) -> None:
        """
        Initialize a new adventure.
        
        Args:
            character: The player character for this adventure
            dungeon_master: Optional AI narrator for enhanced storytelling
        """
        self.character = character
        self.current_encounter = 0
        self.encounters_completed = 0
        self.xp_manager = ExperienceManager()
        self.dungeon_master = dungeon_master
        self.use_narration = dungeon_master is not None
    
    def start_adventure(self) -> None:
        """
        Begin the adventure campaign.
        """
        print("\n" + "="*50)
        print("🗡️  WELCOME TO THE REALM OF ADVENTURE! ⚔️")
        print("="*50)
        
        print(f"\nWelcome, {self.character.name} the {self.character.race}!")
        print("You are about to embark on a dangerous quest...")
        print("Prepare yourself for battle, magic, and glory!")
        
        # Show character sheet
        print("\n" + self.character.get_character_sheet())
        
        input("\nPress Enter to begin your adventure...")
        
        # Run through encounters
        self.run_encounters()
        
        # Adventure complete
        self.adventure_complete()
    
    def run_encounters(self) -> None:
        """
        Run through a series of encounters.
        """
        encounters = [
            {
                "name": "Goblin Ambush", 
                "enemy_class": Goblin,
                "description": "A small goblin jumps out from behind a tree!",
                "level": 1
            },
            {
                "name": "Weapon Master", 
                "enemy_class": Goblin,
                "description": "A well-armed goblin warrior blocks your path!",
                "level": 2,
                "special": "weapon_upgrade"
            },
            {
                "name": "Goblin Champion", 
                "enemy_class": Goblin,
                "description": "A fierce goblin champion challenges you to single combat!",
                "level": 3,
                "special": "spellcasting_unlock"
            },
            {
                "name": "Goblin King", 
                "enemy_class": Goblin,
                "description": "The mighty Goblin King awaits in his treasure-filled throne room!",
                "level": 5,
                "special": "final_boss"
            }
        ]
        
        for i, encounter in enumerate(encounters):
            if not self.run_encounter(encounter, i + 1):
                print("\nYour adventure ends here...")
                return
            
            self.encounters_completed += 1
            
            # Handle special events
            if encounter.get("special"):
                self.handle_special_event(encounter["special"])
    
    def run_encounter(self, encounter: Dict, encounter_num: int) -> bool:
        """
        Run a single encounter.
        
        Args:
            encounter: Encounter configuration
            encounter_num: Encounter number
            
        Returns:
            True if player survives, False if defeated
        """
        print(f"\n{'='*60}")
        print(f"📜 ENCOUNTER {encounter_num}: {encounter['name']} 📜")
        print(f"{'='*60}")
        
        print(f"\n{encounter['description']}")
        
        # Create enemy at appropriate level
        enemy = encounter["enemy_class"]()
        if hasattr(enemy, 'level'):
            enemy.level = encounter.get("level", 1)
        
        # Show pre-combat status
        print(f"\n{self.character.name} (Level {self.character.level}) vs {enemy.name}!")
        
        # Option to check character sheet or proceed
        print("\nBefore battle:")
        print("1. View Character Sheet")
        print("2. Begin Combat")
        
        choice = get_valid_choice("What would you like to do? ", ["1", "2"])
        
        if choice == "1":
            print("\n" + self.character.get_character_sheet())
            input("\nPress Enter to continue...")
        
        # Start combat with DungeonMaster if available
        combat = Combat(self.character, enemy, self.dungeon_master)
        
        # Generate adventure narration for the encounter
        if self.use_narration and self.dungeon_master:
            encounter_narration = self.dungeon_master.narrate_player_action(
                self.character.name,
                f"enters the encounter '{encounter['name']}'",
                encounter['description']
            )
            print(f"\n🎭 {encounter_narration}")
        
        result = combat.run_combat()
        
        if result == "victory":
            print(f"\n🎉 Victory! {encounter['name']} completed! 🎉")
            return True
        elif result == "defeat":
            print(f"\n💀 Defeat! You have fallen in battle... 💀")
            return False
        else:  # fled
            print(f"\n🏃 You escaped, but the encounter remains incomplete...")
            return True
    
    def handle_special_event(self, event_type: str) -> None:
        """
        Handle special events after encounters.
        
        Args:
            event_type: Type of special event
        """
        if event_type == "weapon_upgrade":
            self.weapon_upgrade_event()
        elif event_type == "spellcasting_unlock":
            self.spellcasting_unlock_event()
        elif event_type == "final_boss":
            self.final_boss_event()
    
    def weapon_upgrade_event(self) -> None:
        """
        Handle weapon upgrade after defeating weapon master.
        """
        print(f"\n⚔️ WEAPON UPGRADE OPPORTUNITY! ⚔️")
        print("The defeated goblin drops several weapons!")
        print("Choose a new weapon to equip:")
        
        # Offer level-appropriate weapons
        available_weapons = ["shortsword", "handaxe", "light_crossbow", "rapier"]
        
        print("\nAvailable weapons:")
        for i, weapon_name in enumerate(available_weapons, 1):
            weapon = get_weapon(weapon_name)
            print(f"{i}. {weapon}")
        
        print(f"{len(available_weapons) + 1}. Keep current weapon ({self.character.get_equipped_weapon_name()})")
        
        options = [str(i) for i in range(1, len(available_weapons) + 2)]
        choice = get_valid_choice("Choose your weapon: ", options)
        
        if choice != str(len(available_weapons) + 1):
            weapon_index = int(choice) - 1
            new_weapon = get_weapon(available_weapons[weapon_index])
            old_weapon = self.character.get_equipped_weapon_name()
            self.character.equip_weapon(new_weapon)
            print(f"\n{self.character.name} equips {new_weapon.name}!")
            print(f"(Replaced {old_weapon})")
        else:
            print(f"\n{self.character.name} keeps their trusty {self.character.get_equipped_weapon_name()}.")
    
    def spellcasting_unlock_event(self) -> None:
        """
        Handle spellcasting unlock at level 3+.
        """
        if self.character.level >= 3 and not self.character.spellbook:
            print(f"\n✨ MAGIC AWAKENS! ✨")
            print("Your victory has awakened magical power within you!")
            self.character.unlock_spellcasting()
            
            print("\\nYou can now cast spells in combat!")
            print("Your spells will recharge after each adventure.")
        elif self.character.spellbook:
            print(f"\\n🔮 MAGICAL KNOWLEDGE GROWS! 🔮")
            print("Your magical understanding deepens with each victory.")
            
            # Restore spell slots
            if hasattr(self.character.spellbook, 'restore_all_spell_slots'):
                self.character.spellbook.restore_all_spell_slots()
                print("All spell slots have been restored!")
    
    def final_boss_event(self) -> None:
        """
        Handle final boss victory.
        """
        print(f"\n🐉 DRAGON SLAYER! 🐉")
        print("You have defeated the ancient dragon!")
        print("Legends will be told of your heroic deeds!")
        
        # Massive XP reward
        bonus_xp = 1000
        old_level = self.character.level
        level_up = self.xp_manager.award_experience(self.character, bonus_xp)
        print(f"\nBonus XP awarded: {bonus_xp}")
        
        if level_up:
            print(f"*** ULTIMATE LEVEL UP! ***")
            print(f"{self.character.name} is now level {self.character.level}!")
    
    def adventure_complete(self) -> None:
        """
        Handle adventure completion.
        """
        print(f"\n{'='*60}")
        print("🏆 ADVENTURE COMPLETE! 🏆")
        print(f"{'='*60}")
        
        print(f"\nCongratulations, {self.character.name}!")
        print(f"You have completed {self.encounters_completed} encounters.")
        print(f"You reached level {self.character.level}.")
        
        # Final character sheet
        print("\n" + "="*40)
        print("FINAL CHARACTER SHEET")
        print("="*40)
        print(self.character.get_character_sheet())
        
        print("\\nThank you for playing!")
        print("Your legend will live on forever...")


def create_quick_adventure() -> Adventure:
    """
    Create a quick adventure with a pre-made character.
    
    Returns:
        A ready-to-run adventure
    """
    print("Creating a quick adventure character...")
    
    # Create a balanced character
    character = Character("Hero", "Human", 12)
    character.roll_stats()
    character.apply_racial_bonuses()
    
    return Adventure(character)


def create_custom_adventure() -> Adventure:
    """
    Create an adventure with a custom character.
    
    Returns:
        A ready-to-run adventure with custom character
    """
    from dndgame.races import AVAILABLE_RACES
    
    print("\\n=== CHARACTER CREATION ===")
    
    # Get character name
    name = input("Enter your character's name: ").strip()
    if not name:
        name = "Adventurer"
    
    # Choose race
    print("\\nAvailable races:")
    for i, race in enumerate(AVAILABLE_RACES, 1):
        print(f"{i}. {race}")
    
    race_options = [str(i) for i in range(1, len(AVAILABLE_RACES) + 1)]
    race_choice = get_valid_choice("Choose your race: ", race_options)
    race = AVAILABLE_RACES[int(race_choice) - 1]
    
    # Create character
    character = Character(name, race, 10)
    character.roll_stats()
    character.apply_racial_bonuses()
    
    print(f"\\n{character.name} the {character.race} has been created!")
    
    return Adventure(character)


if __name__ == "__main__":
    print("Adventure module - import this to create adventures!")
