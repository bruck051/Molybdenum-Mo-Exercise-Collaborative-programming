# =====================================================
# PLANT CLASS (replaces the minimal version in Plant)
# =====================================================

class Plant:
    """
    A Plant class tracking hydration, health, growth, and overall condition.

    Attributes:
        health (int): 0-100 scale. Drops if neglected or overwatered.
        hydration (int): 0-100 scale. 0 = bone dry, 100 = soaked.
        condition (str): "healthy", "thirsty", "wilted", or "overwatered".
        growth_points (int): accumulates toward the next growth_stage.
        growth_stage (int): current growth stage of the plant.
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


# =====================================================
# WATER_PLANT FUNCTION (uses update_inventory under the hood)
# =====================================================

overwater_threshold = 90
dehydration_threshold = 20
water_amount = 25


def water_plant(plant, inventory, *, amount=water_amount):
    """
    Waters the plant using one unit of "water" from inventory, raising
    hydration and adjusting health depending on the plant's current state.
    Updates plant.condition afterward (healthy/thirsty/wilted/overwatered).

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
