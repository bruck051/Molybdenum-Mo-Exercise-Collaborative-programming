# =====================================================
# IMPORTS
# =====================================================

import random

# =====================================================
# CLASSES
# =====================================================
overwater_threshold = 90
dehydration_threshold = 20
water_amount = 20

class Plant:
    """
    A Plant class tracking hydration, health, growth, and overall condition.

    Attributes:
        health (int): 0-100 scale. Drops if neglected or overwatered.
        hydration (int): 0-100 scale. 0 = bone dry, 100 = soaked.
        condition (str): "healthy", "thirsty", "wilted", or "overwatered".
        growth_points (int): accumulates toward the next growth_stage.
        growth_stage (int): current growth stage of the plant. 
        (written by Rowan Bruck)
    """

    def __init__(self):
        self.health = 100
        self.hydration = 50
        self.condition = "healthy"
        self.growth_points = 0
        self.growth_stage = 1

    def update_condition(self):
        """Recalculates condition based on current hydration level."""
        if self.hydration <= dehydration_threshold:
            self.condition = "wilted"
        elif self.hydration <= 40:
            self.condition = "thirsty"
        elif self.hydration >= overwater_threshold:
            self.condition = "overwatered"
        else:
            self.condition = "healthy"

    def __repr__(self):
        return (
            f"Plant(stage={self.growth_stage}, "
            f"condition={self.condition!r}, "
            f"hydration={self.hydration}, health={self.health})"
        )

class Environment:
    def __init__(self):
        self.day = 1
        self.weather = "sunny"
        self.noise_level = 20

# =====================================================
# FUNCTIONS 
# =====================================================

food_values = {
    "apple": {"hunger": 15, "health": 2},
    "sandwich": {"hunger": 35, "health": 3},
    "soup": {"hunger": 30, "health": 5},
    "ramen": {"hunger": 25, "health": 0},
    "candy": {"hunger": 5, "health": 0}    
}

low_stock_threshold = 2
starving_threshold = 50
 
def feed_character(character, food, inventory):
    """
    Feeds the character one serving of food from inventory, lowering hunger
    and adjusting health. Hunger and health are on a 0-100 scale.

    Args:
        character (dict): stats with "hunger" and "health". updated in place.
        food (str): name of the food to eat.
        inventory (list[dict]): items shown like {"item": str,
            "quantity": int}

    Returns:
        updated_inventory (list[dict]): inventory with one serving removed.
        warnings (str): messages for the player.
    """

    if food not in food_values:
        raise ValueError(f"Unknown food: {food!r}")

    warnings = []
    updated_inventory = []
    found = False
    ate = False

    for stack in inventory:

        new_stack = dict(stack)

        if new_stack["item"] == food and not found:

            found = True

            if new_stack["quantity"] > 0:

                new_stack["quantity"] -= 1
                ate = True

                if new_stack["quantity"] == 0:
                    warnings.append(f"You ran out of {food}!")

                elif new_stack["quantity"] <= low_stock_threshold:
                    warnings.append(
                        f"You're running low on {food} "
                        f"({new_stack['quantity']} left)."
                    )

        if new_stack.get("quantity", 0) > 0:
            updated_inventory.append(new_stack)

    if not found or not ate:
        warnings.append(f"You don't have any {food}!")
        return updated_inventory, " ".join(warnings)

    effects = food_values[food]

    was_starving = (
        character["hunger"] >= starving_threshold
    )

    character["hunger"] = max(
        0,
        character["hunger"] - effects["hunger"]
    )

    health_change = effects["health"]

    if was_starving:
        health_change -= 3

    character["health"] = max(
        0,
        min(
            100,
            character["health"] + health_change
        )
    )

    if character["hunger"] >= 50:
        warnings.append("You are still hungry.")

    elif character["hunger"] == 0:
        warnings.append("You are completely full.")

    return updated_inventory, " ".join(warnings)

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
        
def retriever (obj, attr = None):
    """
    Retrieves attribute values of class instances (Player, Cat, Plant,
    Environment). If user doesn't give specific attributes, then it will return 
    all public attributes in the class. Any lists or dictionaries are returned 
    as copies so the user can't accidentally change the game state.

    Args:
        obj (object): The object that the function is going to get attributes
        from.
        attr (str or str iterable, optional): The names of the attributes being
        retrieved. If a single string, it will bw treated as list with one item.
        Defaults to None.

    Raises:
        ValueError: If obj is not an instance of the game's classes.
        KeyError: If the attribute passed in does not exist for the object.

    Returns:
        dict: A dictionary mapping each of the attributes as keys to their
        current values. 
    """    
    status = {}

    if not isinstance(obj, (Player, Cat, Plant, Environment)):
        raise ValueError (f"{obj} is not a class!")
            
    elif attr is None:
        attr = vars(obj)
        
    if isinstance(attr, str):
        attr = [attr]
        
    for i in attr:
        if i.startswith("_"):
            continue
            
        elif not hasattr(obj, i): 
            raise KeyError(f"{obj} is not a game object")
            
        else:
            value = getattr(obj, i)
            if isinstance(value, (list, dict)):
                
                value = value.copy()
            status[i] = value
            
    return status

suggestions = [
    {
        "entity": "cat",
        "attr": "hunger",
        "threshold": 70,
        "direction": "high",
        "weight": 1.2,
        "message": "The cat is hungry, you should feed it!",
    },
    {
        "entity": "plant",
        "attr": "health",
        "threshold": 50,
        "direction": "low",
        "weight": 0.8,
        "message": "The plant is withering, you should water it!",
    },
    {
        "entity": "plant",
        "attr": "hydration",
        "threshold": 90,
        "direction": "high",
        "weight": 0.9,
        "message": "The plant is overwatered, don't water it!",
    },
    {
        "entity": "player",
        "attr": "hunger",
        "threshold": 50,
        "direction": "high",
        "weight": 1.5,
        "message": "The player is hungry, you should try eating something!",
    }
]
def suggestor (player, cat, plant, environment):
    """
    This function builds off of the retriever function, making a ranked list of suggestions
    based on the state of the game. The function loops over a list of suggestion rules after 
    the retriever function gets the attributes for each class. Each rule will have an entity,
    attribute, threshold (when the stat is too high or too low), direction (whether it's 
    bad for this stat to get higher or lower), weight (integer representing the entity's 
    importance), and message. If the stat is over the threshold, it will calculate urgency (a 
    float representing how far past the threshold the stat is). The urgency will be multiplied
    by the entity's weight to get final urgency. Suggestions will then be sorted from highest
    urgency to lowest.

    Args:
        player (Player): the player entity.
        plant (Plant): the plant entity.
        cat (Cat): the cat entity.

    Returns:
        list(str): The suggestions sorted from most to least urgent. Will return an empty list
        if no suggestions are needed.

    Raises:
        ValueError: The same error from retriever when the entered object isn't a game object.
        KeyError: If a rule doesn't refer to an entity that was retrieved by the retriever
        function.

    """

    states = {
        "player": retriever(player),
        "cat": retriever(cat),
        "plant": retriever(plant),
        }

    scored = []

    for rule in suggestions:
        value = states[rule["entity"]][rule["attr"]]

        if rule["direction"] == "high" and value >= rule["threshold"]:
            urgency = (value - rule["threshold"])/(100 - rule["threshold"])
        elif rule["direction"] == "low" and value < rule["threshold"]:
            urgency = (rule["threshold"] - value)/(rule["threshold"])
        else:
            continue

        scored.append((urgency * rule["weight"], rule["message"].format(value=value)))
            
    scored.sort(key = lambda item: item[0], reverse = True)
        
    return [message for score, message in scored]


def search_items(inventory, item):
    """
    Searches the inventory for a specific item and checks
    its stock level.

    Args:
        inventory (list[dict]): List of available items.
        item (str): Name of the item being searched for.

    Returns:
        str: A message describing the item's availability.
    """

    item = item.lower().strip()
    quantity = 0

    inventory_items = set()

    for entry in inventory:
        inventory_items.add(entry["item"].lower())

    missing_items = {item} - inventory_items

    if missing_items:
        return f"You don't have any {item} in your inventory!"

    for entry in inventory:
        if entry["item"].lower() == item:
            quantity += entry["quantity"]

    if quantity == 0:
        return f"You don't have any {item} in your inventory!"

    elif quantity <= low_stock_threshold:
        return f"You're running low on {item}! ({quantity} left)"

    else:
        if quantity == 1:
            item_name = item
        else:
            item_name = f"{item}s"

        return (
            f"You have {quantity} "
            f"{item_name} in your inventory."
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
    
class LowInventoryError(Exception):
    """Raised when there isn't enough of an item to use."""
    pass


def low_stock_amt():
    """
    Mock function. The real game would search in a file what is considered low
    stock of an item but this is to just test update inventory.

    Returns:
        int: quantity greater than or equal to what counts as running low.
    """
    return 2
   
            
def update_inventory(inventory, item, quantity, entity, action):
    """
    An inventory class responsible for tracking the items you have in the
    house. This will be complex because it will involve inheritance and be
    connected to our character, cat, and plant classes. The inventory is also
    always changing depending on the actions of the character so there will be
    meaningful side effects.(Written by Rowan BrucK)

    Args:
        item (str): type of item in inventory.
        quantity (int): number of an item in inventory.
        entity (str): identifies if the inventory is for the character, plant,
            or cats.
        inventory(list[dict]): list of items available for character.

    Returns:
        updated_inventory: updated/new version of list items available for
            your character.
        warnings (str): flagging for the user that they're running low or ran
            out of certain items.

    Raises:
        LowInventoryError: not enough of a certain item available for use.
    """

    updated_inventory = [dict(entry) for entry in inventory]

    warnings = ""
    found = False

    for entry in updated_inventory:

        if entry["item"] == item and entry["entity"] == entity:

            found = True

            if action == "use":

                if quantity > entry["quantity"]:
                    raise LowInventoryError(
                        f"Not enough {item} to {action} for {entity}."
                    )

                entry["quantity"] -= quantity

            elif action == "add":
                entry["quantity"] += quantity

            # meaningful side effect per entity type
            if entry["quantity"] == 0:

                warnings = (
                    f"{entity} is out of {item}!"
                )

            elif entry["quantity"] <= low_stock_amt():

                warnings = (
                    f"{entity} is running low on {item}."
                )

    if not found and action == "add":

        updated_inventory.append(
            {
                "item": item,
                "quantity": quantity,
                "entity": entity
            }
        )

    elif not found and action == "use":

        raise LowInventoryError(
            f"{entity} has no {item} to use."
        )

    return updated_inventory, warnings

def water_plant(plant, inventory, *, amount=water_amount):
    """
    Waters the plant using one unit of "water" from inventory, raising
    hydration and adjusting health depending on the plant's current state.
    Updates plant.condition afterward (healthy/thirsty/wilted/overwatered).
    (Written by Rowan Bruck)

    Args:
        plant (Plant): the plant instance being watered. Updated in place.
        inventory (list[dict]): items available, shaped like
            {"item": str, "quantity": int, "entity": str}.
        amount (int, optional): how much hydration one watering adds.
            Keyword-only so callers can't accidentally pass it positionally
            and confuse it with `inventory`. Defaults to `water_amount`.

    Returns:
        updated_inventory (list[dict]): inventory after using one water.
        warnings (str): messages for the player.

    Raises:
        LowInventoryError: not enough water available to use.
    """

    updated_inventory, stock_warning = update_inventory(
        inventory, "water", 1, "plant", "use"
    )

    was_wilted = plant.condition == "wilted"

    plant.hydration = min(100, plant.hydration + amount)

    health_change = 5

    if plant.hydration >= overwater_threshold:
        health_change -= 8
    elif was_wilted:
        health_change += 3

    plant.health = max(0, min(100, plant.health + health_change))

    plant.update_condition()

    warnings = []

    if stock_warning:
        warnings.append(stock_warning)

    if plant.condition == "overwatered":
        warnings.append("The plant looks overwatered!")
    elif plant.condition == "wilted":
        warnings.append("The plant is still wilted and needs more care.")
    elif was_wilted and plant.condition != "wilted":
        warnings.append("The plant is recovering nicely.")

    return updated_inventory, " ".join(warnings)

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
        
        tips = suggestor(game.player, game.cat, game.plant, game.environment)
        print("\nSUGGESTIONS")
        for tip in tips[:3] or ["Everything looks fine today!"]:
            print(f"- {tip}")
        
        game.environment.day += 1

    print("\nGame Over")

# =====================================================
# START GAME
# =====================================================

if __name__ == "__main__":
    run_game()
