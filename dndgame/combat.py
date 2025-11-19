from __future__ import annotations
from typing import List, Optional, Tuple
from dndgame.dice import roll
from dndgame.entity import Entity
from dndgame.character import Character
from dndgame.enemy import Enemy
from dndgame.input_validation import get_valid_choice
from dndgame.leveling import ExperienceManager
from dndgame.dungeon_master import DungeonMaster, NarrativeStyle


class Combat:
    """
    Manages turn-based combat between entities in a D&D-style system.
    
    Handles initiative order, attack rolls, damage calculation, combat flow,
    and victory/defeat conditions. Uses d20 system mechanics throughout.
    
    Attributes:
        player (Entity): The player character in combat
        enemy (Entity): The enemy entity in combat  
        round (int): Current combat round number
        initiative_order (List[Entity]): Turn order based on initiative rolls
        is_combat_over (bool): Whether combat has ended
        dungeon_master (Optional[DungeonMaster]): AI narrator for combat events
        use_narration (bool): Whether to use AI narration
        
    Example:
        >>> from dndgame.enemy import Goblin
        >>> player = Character("Hero", "Human", 10)
        >>> goblin = Goblin()
        >>> combat = Combat(player, goblin)
        >>> result = combat.run_combat()
    """
    
    def __init__(self, player: Entity, enemy: Entity, dungeon_master: Optional[DungeonMaster] = None) -> None:
        """
        Initialize a new combat encounter.
        
        Args:
            player: The player entity participating in combat
            enemy: The enemy entity to fight against
            dungeon_master: Optional AI narrator for combat events
            
        Example:
            >>> hero = Character("Aragorn", "Human", 12)
            >>> goblin = Goblin("Grunk")
            >>> battle = Combat(hero, goblin)
        """
        self.player: Entity = player
        self.enemy: Entity = enemy
        self.round: int = 0
        self.initiative_order: List[Entity] = []
        self.is_combat_over: bool = False
        self.xp_manager = ExperienceManager()
        self.dungeon_master = dungeon_master
        self.use_narration = dungeon_master is not None
        
        # Add character context to DungeonMaster if available
        if self.dungeon_master and isinstance(player, Character):
            self.dungeon_master.add_character_context(player)

    def roll_initiative(self) -> List[Entity]:
        """
        Roll initiative to determine turn order for combat.
        
        Each participant rolls 1d20 + initiative bonus. Higher total goes first.
        In case of ties, player wins initiative.
        
        Returns:
            List of entities in turn order (first to act -> last to act)
            
        Example:
            >>> combat.roll_initiative()
            [<Character: Hero>, <Enemy: Goblin>]  # Hero goes first
        """
        player_init = roll(20, 1) + self.player.get_initiative_bonus()
        enemy_init = roll(20, 1) + self.enemy.get_initiative_bonus()
        
        print(f"{self.player.name} initiative: {player_init}")
        print(f"{self.enemy.name} initiative: {enemy_init}")

        if player_init >= enemy_init:
            self.initiative_order = [self.player, self.enemy]
            print(f"{self.player.name} goes first!")
        else:
            self.initiative_order = [self.enemy, self.player]
            print(f"{self.enemy.name} goes first!")

        return self.initiative_order

    def attack(self, attacker: Entity, defender: Entity) -> Tuple[bool, int]:
        """
        Execute an attack from one entity to another.
        
        Rolls 1d20 + attack bonus vs target's armor class. On hit,
        calculates damage using attacker's get_attack_damage() method.
        
        Args:
            attacker: Entity making the attack
            defender: Entity being targeted
            
        Returns:
            Tuple of (hit: bool, damage: int)
            
        Example:
            >>> hit, damage = combat.attack(hero, goblin)
            >>> if hit:
            ...     print(f"Hit for {damage} damage!")
            ... else:
            ...     print("Attack missed!")
        """
        attack_roll = roll(20, 1) + attacker.get_attack_bonus()
        natural_roll = attack_roll - attacker.get_attack_bonus()  # Get the natural d20 roll
        critical = natural_roll == 20  # Critical on natural 20
        
        if attack_roll >= defender.armor_class:
            damage = attacker.get_attack_damage()
            if critical:
                damage = damage * 2  # Critical hit doubles damage
            actual_damage = defender.take_damage(damage)
            
            # Generate AI narration if available
            if self.use_narration and self.dungeon_master:
                weapon_name = "weapon"
                if hasattr(attacker, 'weapon') and attacker.weapon:
                    weapon_name = attacker.weapon.name
                elif hasattr(attacker, 'get_equipped_weapon_name'):
                    weapon_name = attacker.get_equipped_weapon_name()
                
                narration = self.dungeon_master.narrate_attack(
                    attacker.name,
                    defender.name, 
                    weapon_name,
                    actual_damage,
                    True,
                    critical
                )
                print(f"\n🎭 {narration}")
            
            return True, actual_damage
        else:
            # Generate AI narration for miss
            if self.use_narration and self.dungeon_master:
                weapon_name = "weapon"
                if hasattr(attacker, 'weapon') and attacker.weapon:
                    weapon_name = attacker.weapon.name
                elif hasattr(attacker, 'get_equipped_weapon_name'):
                    weapon_name = attacker.get_equipped_weapon_name()
                
                narration = self.dungeon_master.narrate_attack(
                    attacker.name,
                    defender.name,
                    weapon_name,
                    0,
                    False
                )
                print(f"\n🎭 {narration}")

        return False, 0

    def player_turn(self) -> bool:
        """
        Handle the player's turn in combat.
        
        Returns:
            True if combat should continue, False if player flees
        """
        print(f"\n--- {self.player.name}'s Turn ---")
        print(f"Your HP: {self.player.hp}/{self.player.max_hp}")
        print(f"{self.enemy.name} HP: {self.enemy.hp}/{self.enemy.max_hp}")
        print("\nWhat do you want to do?")
        print("1. Attack")
        
        # Check if player can cast spells
        options = ["1", "2"]  # Attack, Flee
        if isinstance(self.player, Character) and self.player.can_cast_spells():
            print("2. Cast Spell")
            print("3. Flee")
            options = ["1", "2", "3"]
        else:
            print("2. Flee")
        
        choice = get_valid_choice("Choose your action: ", options)
        
        if choice == "1":
            hit, damage = self.attack(self.player, self.enemy)
            if hit:
                print(f"\nYou hit {self.enemy.name} for {damage} damage!")
                if self.enemy.is_dead():
                    print(f"{self.enemy.name} has been defeated!")
                    self.is_combat_over = True
            else:
                print(f"\nYour attack against {self.enemy.name} missed!")
        elif choice == "2" and isinstance(self.player, Character) and self.player.can_cast_spells():
            # Spell casting
            self.handle_spell_casting()
        else:
            # Flee (could be option 2 or 3 depending on spell availability)
            print(f"\n{self.player.name} flees from combat!")
            self.is_combat_over = True
            return False
        
        return True

    def enemy_turn(self) -> None:
        """
        Handle the enemy's turn in combat.
        """
        if not isinstance(self.enemy, Enemy):
            # Fallback for non-Enemy entities
            hit, damage = self.attack(self.enemy, self.player)
            if hit:
                print(f"\n{self.enemy.name} hits you for {damage} damage!")
                if self.player.is_dead():
                    print(f"\n{self.player.name} has been defeated!")
                    self.is_combat_over = True
            else:
                print(f"\n{self.enemy.name}'s attack missed!")
            return
        
        print(f"\n--- {self.enemy.name}'s Turn ---")
        
        action = self.enemy.choose_action(self.player)
        
        if action == "attack":
            hit, damage = self.attack(self.enemy, self.player)
            if hit:
                print(f"{self.enemy.name} hits you for {damage} damage!")
                if self.player.is_dead():
                    print(f"\n{self.player.name} has been defeated!")
                    self.is_combat_over = True
            else:
                print(f"{self.enemy.name}'s attack missed!")
        elif action == "flee":
            print(f"{self.enemy.name} tries to flee!")
            # Simple flee check - could be enhanced
            if roll(20, 1) >= 10:
                print(f"{self.enemy.name} escapes!")
                self.is_combat_over = True
            else:
                print(f"{self.enemy.name} failed to escape!")
        else:
                print(f"{self.enemy.name} hesitates...")
    
    def handle_spell_casting(self) -> None:
        """
        Handle spell casting during combat.
        """
        if not isinstance(self.player, Character) or not self.player.can_cast_spells():
            print("No spells available!")
            return
        
        available_spells = self.player.get_available_spells()
        if not available_spells:
            print("No spell slots available!")
            return
        
        print("\nAvailable Spells:")
        for i, spell in enumerate(available_spells, 1):
            print(f"{i}. {spell.name} (Level {spell.level}) - {spell.description}")
        print(f"{len(available_spells) + 1}. Cancel")
        
        spell_options = [str(i) for i in range(1, len(available_spells) + 2)]
        choice = get_valid_choice("Choose a spell: ", spell_options)
        
        if choice == str(len(available_spells) + 1):
            print("Spell casting cancelled.")
            return
        
        spell_index = int(choice) - 1
        selected_spell = available_spells[spell_index]
        
        # Determine target based on spell type
        if "damage" in selected_spell.description.lower() or "attack" in selected_spell.description.lower():
            target = self.enemy
        else:
            target = self.player  # Healing/buff spells target self
        
        # Cast the spell
        result = self.player.cast_spell(selected_spell.name, target)
        
        if result["success"]:
            print(f"\n{self.player.name} casts {selected_spell.name}!")
            
            # Generate AI narration if available
            if self.use_narration and self.dungeon_master:
                target_name = target.name if target != self.player else None
                narration = self.dungeon_master.narrate_spell_cast(
                    self.player.name,
                    target_name,
                    selected_spell.name,
                    selected_spell.description,
                    result.get("healing"),
                    result.get("damage")
                )
                print(f"🎭 {narration}")
            
            if "damage" in result:
                print(f"{target.name} takes {result['damage']} {result.get('damage_type', 'magical')} damage!")
                if self.enemy.is_dead():
                    print(f"{self.enemy.name} has been defeated!")
                    self.is_combat_over = True
            elif "healing" in result:
                print(f"{target.name} heals for {result['healing']} hit points!")
            else:
                print(result.get("message", "The spell takes effect!"))
        else:
            print(f"\nSpell failed: {result['message']}")
    
    def display_combat_status(self) -> None:
        """
        Display current combat status including weapons and spells.
        """
        print(f"\n=== Combat Status ===")
        print(f"Round: {self.round}")
        print(f"\n{self.player.name}:")
        print(f"  HP: {self.player.hp}/{self.player.max_hp}")
        
        if isinstance(self.player, Character):
            print(f"  Weapon: {self.player.get_equipped_weapon_name()}")
            if self.player.can_cast_spells():
                available_spells = self.player.get_available_spells()
                print(f"  Spells Available: {len(available_spells)}")
        
        print(f"\n{self.enemy.name}:")
        print(f"  HP: {self.enemy.hp}/{self.enemy.max_hp}")

    def run_combat(self) -> str:
        """
        Run a complete combat encounter.
        
        Returns:
            Combat result: "victory", "defeat", or "fled"
        """
        print(f"\n=== COMBAT BEGINS ===")
        print(f"{self.player.name} vs {self.enemy.name}")
        
        # Generate AI narration for combat start
        if self.use_narration and self.dungeon_master:
            start_narration = self.dungeon_master.narrate_combat_start(
                self.player.name, 
                self.enemy.name
            )
            print(f"\n🎭 {start_narration}")
        
        self.roll_initiative()
        
        while not self.is_combat_over:
            self.round += 1
            print(f"\n--- Round {self.round} ---")
            
            # Show combat status every few rounds
            if self.round % 3 == 0:
                self.display_combat_status()
            
            for entity in self.initiative_order:
                if self.is_combat_over:
                    break
                
                if entity == self.player:
                    if not self.player_turn():
                        # Generate narration for flee
                        if self.use_narration and self.dungeon_master:
                            flee_narration = self.dungeon_master.narrate_combat_end(
                                self.enemy.name, self.player.name, "fled"
                            )
                            print(f"\n🎭 {flee_narration}")
                        return "fled"
                else:
                    self.enemy_turn()
        
        # Determine result and generate end narration
        if self.player.is_dead():
            if self.use_narration and self.dungeon_master:
                defeat_narration = self.dungeon_master.narrate_combat_end(
                    self.enemy.name, self.player.name, "defeat"
                )
                print(f"\n🎭 {defeat_narration}")
            return "defeat"
        elif self.enemy.is_dead():
            # Generate victory narration first
            if self.use_narration and self.dungeon_master:
                victory_narration = self.dungeon_master.narrate_combat_end(
                    self.player.name, self.enemy.name, "defeat"
                )
                print(f"\n🎭 {victory_narration}")
            
            # Award experience for victory
            if isinstance(self.player, Character):
                xp_gained = 50 * self.enemy.level  # Simple XP calculation
                old_level = self.player.level
                level_up = self.xp_manager.award_experience(self.player, xp_gained, f"Defeating {self.enemy.name}")
                print(f"\n{self.player.name} gains {xp_gained} XP!")
                
                if level_up:
                    print(f"\n*** LEVEL UP! ***")
                    print(f"{self.player.name} is now level {self.player.level}!")
                    
                    # Check for spellcasting unlock at level 3
                    if self.player.level >= 3 and not self.player.spellbook:
                        self.player.unlock_spellcasting()
            
            return "victory"
        else:
            return "fled"
