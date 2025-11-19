"""
Main game loop for a D&D-style text adventure game.

Provides character creation, character display, and simple combat mechanics.
Players can create characters with racial bonuses and engage in turn-based combat.
"""

from dndgame.character import Character
from dndgame.dice import roll
from dndgame.races import get_race_names, get_race
from dndgame.input_validation import get_valid_string, get_valid_menu_choice, get_valid_choice
from dndgame.combat import Combat
from dndgame.enemy import Goblin
from dndgame.adventure import create_quick_adventure, create_custom_adventure
from dndgame.weapons import WEAPON_CATALOG
from dndgame.magic import SPELL_CATALOG
from dndgame.dungeon_master import create_dungeon_master, NarrativeStyle
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def create_character() -> Character:
    """
    Interactive character creation process.
    
    Prompts the user for character name and race selection, then creates
    a Character with rolled stats and applied racial bonuses.
    
    Returns:
        A fully created Character with rolled stats and racial bonuses applied
        
    Example:
        >>> char = create_character()
        Welcome to D&D Adventure!
        Enter your character's name: Gandalf
        Choose your race:
        1. Human (+1 to all stats)
        2. Elf (+2 DEX)
        3. Dwarf (+2 CON)
        4. Halfling (+2 DEX, +1 CHA)
        Enter choice (1-4): 1
    """
    print("Welcome to D&D Adventure!")
    name: str = get_valid_string(
        "Enter your character's name: ",
        min_length=1,
        max_length=50
    )

    print("\\nChoose your race:")
    
    # Dynamically generate race options from configuration using functional approach
    race_names = get_race_names()
    # Use enumerate and list comprehension for displaying race options
    race_options = [f"{i}. {race_name} ({get_race(race_name).description})" 
                   for i, race_name in enumerate(race_names, 1)]
    print('\\n'.join(race_options))
    
    race_choice_index = get_valid_menu_choice(
        f"\nEnter choice (1-{len(race_names)}): ",
        len(race_names),
        [f"{name} ({get_race(name).description})" for name in race_names]
    )
    race: str = race_names[race_choice_index - 1]
    
    print("\n")

    character: Character = Character(name, race, 10)
    character.roll_stats()
    character.apply_racial_bonuses()
    return character


def display_character(character: Character) -> None:
    """
    Display character information in a formatted layout.
    
    Shows character name, race, all ability scores with modifiers,
    and current hit points in an easy-to-read format.
    
    Args:
        character: The character to display information for
        
    Example:
        >>> display_character(hero)
        
        Gandalf the Human
        
        Stats:
        STR: 15 (+2)
        DEX: 12 (+1)
        CON: 14 (+2)
        INT: 16 (+3)
        WIS: 13 (+1)
        CHA: 11 (+0)
        
        HP: 12
    """
    print(f"\n{character.name} the {character.race}")
    print("\nStats:")
    for stat, value in character.stats.items():
        modifier: int = character.get_modifier(stat)
        print(f"{stat}: {value} ({'+' if modifier >= 0 else ''}{modifier})")
    print(f"\nHP: {character.hp}")


def goblin_encounter(player: Character) -> str:
    """
    Run a combat encounter against a goblin using the Combat system.
    
    Creates a goblin enemy and runs a full combat encounter with
    proper turn-based mechanics, initiative, and AI behavior.
    
    Args:
        player: The player character in combat
        
    Returns:
        Combat result: "victory", "defeat", or "fled"
        
    Example:
        >>> result = goblin_encounter(hero)
        A goblin appears!
        === COMBAT BEGINS ===
        Hero vs Goblin
        ...
    """
    print("\nA goblin appears!")
    
    # Create the goblin enemy
    goblin = Goblin()
    
    # Initialize combat
    combat = Combat(player, goblin)
    
    # Run the combat encounter
    result = combat.run_combat()
    
    return result


def display_weapons_catalog() -> None:
    """
    Display available weapons and their properties.
    """
    print("\n" + "="*50)
    print("⚔️  WEAPONS CATALOG ⚔️")
    print("="*50)
    
    for weapon_name, weapon_data in WEAPON_CATALOG.items():
        print(f"\n{weapon_name.replace('_', ' ').title()}:")
        print(f"  Damage: {weapon_data['damage_die']}")
        print(f"  Damage Type: {weapon_data['damage_type']}")
        
        if weapon_data['properties']:
            props = [prop.replace('_', ' ').title() for prop in weapon_data['properties']]
            print(f"  Properties: {', '.join(props)}")
        
        print(f"  Attack Bonus: +{weapon_data['attack_bonus']}")
        print(f"  Damage Bonus: +{weapon_data['damage_bonus']}")
    
    input("\nPress Enter to continue...")


def display_spells_catalog() -> None:
    """
    Display available spells and their effects.
    """
    print("\n" + "="*50)
    print("✨ SPELLS CATALOG ✨")
    print("="*50)
    
    for spell_name, spell_data in SPELL_CATALOG.items():
        print(f"\n{spell_name.replace('_', ' ').title()} (Level {spell_data['level']}):")
        print(f"  School: {spell_data['school'].replace('_', ' ').title()}")
        print(f"  Description: {spell_data['description']}")
        
        if spell_data['components']:
            comps = [comp.replace('_', ' ').upper() for comp in spell_data['components']]
            print(f"  Components: {', '.join(comps)}")
    
    input("\nPress Enter to continue...")


def display_weapons_catalog() -> None:
    """
    Display available weapons and their properties.
    """
    print("\n" + "="*50)
    print("⚔️  WEAPONS CATALOG ⚔️")
    print("="*50)
    
    for weapon_name, weapon_data in WEAPON_CATALOG.items():
        print(f"\n{weapon_name.replace('_', ' ').title()}:")
        print(f"  Damage: {weapon_data['damage_die']}")
        print(f"  Damage Type: {weapon_data['damage_type']}")
        
        if weapon_data['properties']:
            props = [prop.replace('_', ' ').title() for prop in weapon_data['properties']]
            print(f"  Properties: {', '.join(props)}")
        
        print(f"  Attack Bonus: +{weapon_data['attack_bonus']}")
        print(f"  Damage Bonus: +{weapon_data['damage_bonus']}")
    
    input("\nPress Enter to continue...")


def display_spells_catalog() -> None:
    """
    Display available spells and their effects.
    """
    print("\n" + "="*50)
    print("✨ SPELLS CATALOG ✨")
    print("="*50)
    
    for spell_name, spell_data in SPELL_CATALOG.items():
        print(f"\n{spell_name.replace('_', ' ').title()} (Level {spell_data['level']}):")
        print(f"  School: {spell_data['school'].replace('_', ' ').title()}")
        print(f"  Description: {spell_data['description']}")
        
        if spell_data['components']:
            comps = [comp.replace('_', ' ').upper() for comp in spell_data['components']]
            print(f"  Components: {', '.join(comps)}")
    
    input("\nPress Enter to continue...")


def setup_dungeon_master() -> None:
    """
    Set up AI-powered narration for the game.
    
    Returns:
        Configured DungeonMaster or None if setup fails/skipped
    """
    print("\n" + "="*60)
    print("🎭 AI DUNGEON MASTER SETUP 🎭")
    print("="*60)
    
    print("The AI Dungeon Master provides immersive narration for your adventure!")
    print("It uses OpenAI's GPT to describe combat, spells, and story events.")
    print("\nNote: This requires a valid OpenAI API key in the .env file.")
    
    # Check if API key is available
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ No OPENAI_API_KEY found in .env file!")
        print("Please add your OpenAI API key to the .env file:")
        print("OPENAI_API_KEY=your_api_key_here")
        input("\nPress Enter to continue without AI narration...")
        return None
    
    use_dm = get_valid_choice("\nWould you like to enable AI narration? (y/n): ", ["y", "n", "yes", "no"])
    
    if use_dm.lower() in ["n", "no"]:
        print("Continuing without AI narration.")
        return None
    
    # Choose narrative style
    print("\nChoose your preferred narrative style:")
    styles = ["classic", "epic", "dark", "humorous", "detailed"]
    for i, style in enumerate(styles, 1):
        print(f"{i}. {style.title()}")
    
    style_choice = get_valid_choice("Enter choice (1-5): ", ["1", "2", "3", "4", "5"])
    style_name = styles[int(style_choice) - 1]
    
    # Create DungeonMaster using .env API key
    dm = create_dungeon_master(api_key, style_name)
    
    if dm:
        print(f"\n🎉 AI Dungeon Master configured with {style_name} style!")
        print("Your adventure will now include immersive AI narration!")
        return dm
    else:
        print("❌ Failed to set up AI Dungeon Master. Continuing without narration.")
        return None


def main() -> None:
    """
    Main game loop with comprehensive menu options.
    
    Provides options for:
    - Full adventures with progression
    - Single combat encounters  
    - Viewing game content (weapons, spells)
    - Character creation and viewing
    
    Example:
        >>> main()
        What would you like to do?
        1. Quick Adventure (Auto-generated character)
        2. Custom Adventure (Create your character)
        ...
    """
    # Player might be created later depending on choice
    player: Character | None = None
    dungeon_master = None  # AI narrator
    
    # Welcome message
    print("\n" + "="*60)
    print("🗡️  WELCOME TO D&D ADVENTURE ENHANCED! ⚔️")
    print("="*60)
    print("Features:")
    print("• Weapon system with 12+ weapon types")
    print("• Spellcasting system with 8+ spells")
    print("• Experience and leveling (1-10)")
    print("• Full adventure campaigns")
    print("• Turn-based combat with strategy")
    print("• 🆕 AI-powered narration with OpenAI!")
    print("="*60)

    while True:
        ai_status = "🎭 Enabled" if dungeon_master else "❌ Not setup"
        print("\nWhat would you like to do?")
        print("1. Quick Adventure (Auto-generated character)")
        print("2. Custom Adventure (Create your character)")
        print("3. Single Goblin Fight (Classic mode)")
        print(f"4. Setup AI Dungeon Master ({ai_status})")
        print("5. View Sample Weapons")
        print("6. View Sample Spells")
        print("7. View Character (if created)")
        print("8. Quit")

        choice_num: int = get_valid_menu_choice(
            "Enter choice (1-8): ",
            8,
            ["Quick Adventure", "Custom Adventure", "Single Fight", "Setup AI", "View Weapons", "View Spells", "View Character", "Quit"]
        )

        if choice_num == 1:
            # Quick Adventure
            adventure = create_quick_adventure()
            if dungeon_master:
                adventure.dungeon_master = dungeon_master
                adventure.use_narration = True
            adventure.start_adventure()
            
        elif choice_num == 2:
            # Custom Adventure
            adventure = create_custom_adventure()
            if dungeon_master:
                adventure.dungeon_master = dungeon_master
                adventure.use_narration = True
            adventure.start_adventure()
            
        elif choice_num == 3:
            # Single goblin fight (classic mode)
            if not player:
                print("\nCreating a character for single combat...")
                player = create_character()
            
            # Use DungeonMaster for single combat too
            combat = Combat(player, Goblin(), dungeon_master)
            result = combat.run_combat()
            
            if result == "victory":
                print("\nYou emerged victorious!")
            elif result == "defeat":
                print("\nYou have been defeated...")
                print("Game Over!")
                break
            elif result == "fled":
                print("\nYou managed to escape!")
                
        elif choice_num == 4:
            # Setup AI Dungeon Master
            dm = setup_dungeon_master()
            if dm:
                dungeon_master = dm
                
        elif choice_num == 5:
            # View sample weapons
            display_weapons_catalog()
            
        elif choice_num == 6:
            # View sample spells
            display_spells_catalog()
            
        elif choice_num == 7:
            # View character
            if player:
                display_character(player)
            else:
                print("\nNo character created yet! Try option 2 or 3.")
                
        elif choice_num == 8:
            # Quit
            break


if __name__ == "__main__":
    main()
