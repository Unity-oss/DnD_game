"""
Main game loop for a D&D-style text adventure game.

Provides character creation, character display, and simple combat mechanics.
Players can create characters with racial bonuses and engage in turn-based combat.
"""

from dndgame.character import Character
from dndgame.dice import roll
from dndgame.races import get_race_names, get_race
from dndgame.input_validation import get_valid_string, get_valid_menu_choice, get_valid_choice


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

    print("\nChoose your race:")
    
    # Dynamically generate race options from configuration
    race_names = get_race_names()
    for i, race_name in enumerate(race_names, 1):
        race_config = get_race(race_name)
        print(f"{i}. {race_name} ({race_config.description})")
    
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


def simple_combat(player: Character) -> bool:
    """
    Run a simple combat encounter against a goblin.
    
    Turn-based combat where the player can attack or flee.
    Player attacks with d20 vs AC 10, dealing 1d4 damage on hit.
    Combat continues until goblin is defeated or player flees.
    
    Args:
        player: The player character in combat
        
    Returns:
        True if player wins, False if player flees
        
    Example:
        >>> victory = simple_combat(hero)
        A goblin appears!
        
        Goblin HP: 5
        Your turn!
        1. Attack
        2. Run away
        What do you do? 1
        You hit for 3 damage!
    """
    print("\nA goblin appears!")
    goblin_hp: int = 5

    while goblin_hp > 0:
        print(f"\nGoblin HP: {goblin_hp}")
        print("\nYour turn!")
        print("1. Attack")
        print("2. Run away")
        print()

        choice: str = get_valid_choice(
            "What do you do? ",
            ["1", "2"],
            case_sensitive=False
        )
        if choice == "1":
            attack: int = roll(20, 1)
            if attack >= 10:
                damage: int = roll(4, 1)
                goblin_hp -= damage
                print(f"You hit for {damage} damage!")
            else:
                print("You missed!")
        elif choice == "2":
            return False

    return True


def main() -> None:
    """
    Main game loop handling character creation and game menu.
    
    Creates a character once, then provides a menu loop for:
    - Fighting goblins (simple combat encounters)
    - Viewing character stats
    - Quitting the game
    
    Example:
        >>> main()
        Welcome to D&D Adventure!
        Enter your character's name: Hero
        ...
        What would you like to do?
        1. Fight a goblin
        2. View character  
        3. Quit
        Enter choice (1-3): 1
    """
    player: Character = create_character()

    while True:
        print("\nWhat would you like to do?")
        print("1. Fight a goblin")
        print("2. View character")
        print("3. Quit")

        choice_num: int = get_valid_menu_choice(
            "Enter choice (1-3): ",
            3,
            ["Fight a goblin", "View character", "Quit"]
        )

        if choice_num == 1:
            victory: bool = simple_combat(player)
            if victory:
                print("You defeated the goblin!")
            else:
                print("You ran away!")
        elif choice_num == 2:
            display_character(player)
        elif choice_num == 3:
            break


if __name__ == "__main__":
    main()
