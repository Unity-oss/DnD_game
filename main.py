from dndgame.character import Character
from dndgame.dice import roll


def create_character() -> Character:
    print("Welcome to D&D Adventure!")
    name: str = input("Enter your character's name: ")

    print("\nChoose your race:")
    print("1. Human (+1 to all stats)")
    print("2. Elf (+2 DEX)")
    print("3. Dwarf (+2 CON)")
    race_choice: str = input("Enter choice (1-3): ")
    print("\n")
    race: str = ["Human", "Elf", "Dwarf"][int(race_choice) - 1]

    character: Character = Character(name, race, 10)
    character.roll_stats()
    character.apply_racial_bonuses()
    return character


def display_character(character: Character) -> None:
    print(f"\n{character.name} the {character.race}")
    print("\nStats:")
    for stat, value in character.stats.items():
        modifier: int = character.get_modifier(stat)
        print(f"{stat}: {value} ({'+' if modifier >= 0 else ''}{modifier})")
    print(f"\nHP: {character.hp}")


def simple_combat(player: Character) -> bool:
    print("\nA goblin appears!")
    goblin_hp: int = 5

    while goblin_hp > 0:
        print(f"\nGoblin HP: {goblin_hp}")
        print("\nYour turn!")
        print("1. Attack")
        print("2. Run away")
        print()

        choice: str = input("What do you do? ")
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
    player: Character = create_character()

    while True:
        print("\nWhat would you like to do?")
        print("1. Fight a goblin")
        print("2. View character")
        print("3. Quit")

        choice: str = input("Enter choice (1-3): ")

        if choice == "1":
            victory: bool = simple_combat(player)
            if victory:
                print("You defeated the goblin!")
            else:
                print("You ran away!")
        elif choice == "2":
            display_character(player)
        elif choice == "3":
            break


if __name__ == "__main__":
    main()
