# =====================================================
# IMPORTS
# =====================================================

import random



def weighted_random_event(player, cat, plant, environment):
    """
    Generate a context-dependent random event using a structured selection process.

    The function evaluates the current game state—including player traits, cat
    behavior, plant condition, and environmental factors—to construct a weighted
    set of possible events. It then adjusts event weights, generates a random
    threshold, and selects the first event whose cumulative weight exceeds that
    threshold.

    Selected events may influence player progression, cat friendship,
    plant growth, inventory contents, and health values.

    Args:
        player (Player): Stores player-related information.
        cat (Cat): Stores cat-related information.
        plant (Plant): Stores plant-related information.
        environment (Environment): Stores environmental information.

    Returns:
        str: Description of the event that occurred.
    """

    events = {
        "cat_finds_item": 15,
        "plant_growth_spurt": 15,
        "rainy_day_gloom": 10,
        "sunny_energy_boost": 10,
        "cat_knocks_over_plant": 5,
        "peaceful_day": 20
    }

    # Adjust event weights
    if player.health < 50:
        events["peaceful_day"] += 10

    if cat.happiness > 70:
        events["cat_finds_item"] += 10

    if plant.condition == "healthy":
        events["plant_growth_spurt"] += 10

    if plant.condition == "wilted":
        events["cat_knocks_over_plant"] += 10

    if environment.weather == "sunny":
        events["sunny_energy_boost"] += 15

    elif environment.weather == "rainy":
        events["rainy_day_gloom"] += 15

    # Calculate total weight
    total_weight = 0

    for weight in events.values():
        total_weight += weight

    # Generate random threshold
    threshold = random.randint(1, total_weight)

    # Select weighted event
        # (None of these events are set in stone-
        # theyre moreso just ideas we've had)
    cumulative_weight = 0
    selected_event = None

    for event, weight in events.items():
        cumulative_weight += weight

        if threshold <= cumulative_weight:
            selected_event = event
            break

    # Apply selected event
    if selected_event == "cat_finds_item":

        friendship_gain = random.randint(5, 15)

        cat.friendship_points += friendship_gain

        while cat.friendship_points >= 50:
            cat.trust_level += 1
            cat.friendship_points -= 50

        player.inventory.append(
            {
                "item": "Mysterious Trinket",
                "quantity": 1,
                "entity": "player"
            }
        )

        return (
            f"Cat found a Mysterious Trinket! "
            f"+{friendship_gain} friendship points. "
            f"Trust Level: {cat.trust_level}"
        )

    elif selected_event == "plant_growth_spurt":

        growth_gain = random.randint(5, 15)

        plant.growth_points += growth_gain

        while plant.growth_points >= 30:
            plant.growth_stage += 1
            plant.growth_points -= 30

        return (
            f"Plant gained {growth_gain} growth points. "
            f"Growth Stage: {plant.growth_stage}"
        )

    elif selected_event == "rainy_day_gloom":

        player.energy_points = max(0, player.energy_points - 5)

        return (
            "Rainy weather reduced player energy by 5 points."
        )

    elif selected_event == "sunny_energy_boost":

        energy_gain = random.randint(10, 20)

        player.energy_points += energy_gain

        while player.energy_points >= 100:
            player.level += 1
            player.energy_points -= 100

        return (
            f"Player gained {energy_gain} energy points. "
            f"Level: {player.level}"
        )

    elif selected_event == "cat_knocks_over_plant":
    
        plant.health = max(
            0,
            plant.health - 10
        )
    
        plant.hydration = max(
            0,
            plant.hydration - 20
        )
    
        plant.update_condition()
    
        return (
            f"Cat knocked over the plant. "
            f"Plant health is now {plant.health}. "
            f"Plant hydration is now {plant.hydration}."
        )

    else:

        player.health_points += 5

        while player.health_points >= 50:
            player.health = min(
                100, 
                player.health + 10)
            player.health_points -= 50

        return (
            "Peaceful day. "
            "+5 health points earned."
        )

def display_stats(title, stats):
    """
    Prints a titled statistics section to the console. Dictionary
    keys are converted into title-cased labels with underscores replaced by
    spaces. Inventory data receives special formatting, displaying each item,
    quantity, and associated entity on separate lines. All output is written
    directly to standard output.

    Args:
        title (str):
            The heading displayed above the statistics section.

        stats (dict[str, Any]):
            A dictionary containing statistic names and their corresponding
            values. Keys should be strings. If the dictionary contains an
            ``"inventory"`` key, its value is expected to be a list of
            dictionaries with the following structure:

            - item (str): Name of the inventory item.
            - quantity (int): Quantity of the item.
            - entity (str): Associated entity or category.

    Returns:
        None:
            This function does not return a value.

    Raises:
        KeyError:
            If an inventory entry is missing the required keys
            ``"item"``, ``"quantity"``, or ``"entity"``.

        AttributeError:
            If ``stats`` is not a mapping object that provides an
            ``items()`` method.

        TypeError:
            If inventory entries are not dictionaries or contain values
            incompatible with the formatting operations.

    Side Effects:
        - Writes formatted output to standard output using ``print()``.
        - Produces multiple lines of console output.
        - Does not modify the supplied arguments.
    """

    print(f"\n{'=' * 10} {title} {'=' * 10}")

    for key, value in stats.items():

        label = key.replace("_", " ").title()

        if key == "inventory":

            print(f"{label}:")

            if not value:
                print("  Empty")

            else:
                for item in value:
                    print(
                        f"  - {item['item'].title():15}"
                        f"x{item['quantity']:<3} "
                        f"({item['entity']})"
                    )

        else:
            print(f"{label:<20}: {value}")

# =====================================================
# MAIN GAME LOOP
# =====================================================

class Game:
    """
    A Game class that stores and manages the overall game state.

    Attributes:
        player (Player): The player character and inventory.
        cat (Cat): The player's cat companion.
        plant (Plant): The household plant being cared for.
        environment (Environment): Tracks day count, weather, and
            environmental conditions.
    """
    def __init__(self, cat_name):
        """
        Initializes the game and creates all game entities.
    
        Args:
            cat_name (str): The name chosen by the player for the cat.
        """
        self.player = Player()
        self.cat = Cat(cat_name)
        self.plant = Plant()
        self.environment = Environment()

def run_game():
    """
    Runs the main game loop.

    This function creates a Game object and repeatedly prompts the player
    to perform actions such as feeding the cat, watering the plant,
    eating food, and searching the inventory. At the end of each day,
    autonomous cat behavior is determined, a random event occurs, and
    all game statistics are displayed.

    The loop continues until the player chooses to quit the game.

    Side Effects:
        Updates player health, hunger, inventory, health points,
            energy points, and level.
        Updates cat health, hunger, happiness, cleanliness,
            friendship points, trust level, and behavior history.
        Updates plant health, hydration, condition, growth points,
            and growth stage.
        Updates environmental weather and day count.
        Displays game information to the console.
        Receives user input through the console.

    Returns:
        None
    """
    game = Game(input("Name your cat: "))

    weather_options = [
        "sunny",
        "rainy"
    ]

    while True:

        print("\n========================")
        print(f"DAY {game.environment.day}")
        print("========================")

        # Daily weather
        game.environment.weather = random.choice(
            weather_options
        )

        print(f"Weather: {game.environment.weather}")

        print(
            "\n1. Feed Cat"
            "\n2. Water Plant"
            "\n3. Eat Food"
            "\n4. Search Inventory"
            "\n5. Continue"
            "\n6. Quit"
        )

        choice = input("\nChoice: ")

        if choice == "6":
            break

        elif choice == "5":
            pass

        elif choice == "4":
        
            item_name = input(
                "\nSearch for item: "
            )
        
            print(
                search_items(
                    game.player.inventory,
                    item_name)
            )

        elif choice == "1":
            print(feed_cat(game.cat, game.player))

        elif choice == "2":
        
            try:
                game.player.inventory, warning = water_plant(
                    game.plant,
                    game.player.inventory
                )
        
                print("\nPlant watered!")
        
                if warning:
                    print(warning)
        
            except LowInventoryError as e:
                print(e)

        elif choice == "3":
            food = input(
                "\nWhat would you like to eat? "
                "(apple, sandwich, soup, ramen, candy): "
            ).lower()
        
            player_stats = {
                "hunger": game.player.hunger,
                "health": game.player.health
            }
        
            try:
        
                game.player.inventory, message = feed_character(
                    player_stats,
                    food,
                    game.player.inventory
                )
        
                game.player.hunger = player_stats["hunger"]
                game.player.health = player_stats["health"]
        
                print(message)
        
            except ValueError as e:
                print(e)

        # -------------------------
        # CAT AI
        # -------------------------

        cat_message = determine_cat_behavior(game.cat)

        print(f"\nCat behavior: {cat_message}")

        # -------------------------
        # RANDOM EVENT
        # -------------------------

        event_result = weighted_random_event(
            game.player,
            game.cat,
            game.plant,
            game.environment
        )

        print("\nEVENT")
        print(event_result)

        game.cat.hunger = min(
            100,
            game.cat.hunger + 5
        )
        
        game.cat.update_happiness(0)
        game.cat.update_health(0)
        
        game.plant.hydration = max(
            0,
            game.plant.hydration - 10
        )
        
        game.plant.update_condition()
        
        if game.plant.condition == "wilted":
            game.plant.health = max(
                0,
                game.plant.health - 5
            )
        
        elif game.plant.condition == "overwatered":
            game.plant.health = max(
                0,
                game.plant.health - 3)
        
        # -------------------------
        # GAME STATE
        # -------------------------

        display_stats("PLAYER", retriever(game.player))
        
        display_stats("CAT", game.cat.get_status())

        display_stats("PLANT", retriever(game.plant))
        
        display_stats("ENVIRONMENT", retriever(game.environment))
        
        game.environment.day += 1

    print("\nGame Over")

# =====================================================
# START GAME
# =====================================================

if __name__ == "__main__":
    run_game()
