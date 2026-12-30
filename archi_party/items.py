from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

if TYPE_CHECKING:
    from .world import ArchiPartyWorld

# The one item that matters: every Challenge Card received unlocks the next challenge in line. All cards are
# identical on purpose. Because challenges are lined up easy -> medium -> hard, the Nth card always unlocks the Nth
# step up in difficulty, no matter which game it was found in.
CARD_NAME = "Challenge Card"

# Harmless junk that comes back to the Archi-Party player to balance the item pool.
FILLER_NAMES: list[str] = ["High Five", "Party Snack", "Handful of Confetti"]

# Item IDs only need to be unique *within this game*.
_ITEM_BASE_ID = 8_370_000

ITEM_NAME_TO_ID: dict[str, int] = {CARD_NAME: _ITEM_BASE_ID}
ITEM_NAME_TO_ID.update({name: _ITEM_BASE_ID + 100 + i for i, name in enumerate(FILLER_NAMES)})


class ArchiPartyItem(Item):
    """An item belonging to Archi-Party."""

    game = "Archi-Party"


def create_item(world: ArchiPartyWorld, name: str) -> ArchiPartyItem:
    """Create a single item by name with its correct classification."""
    classification = ItemClassification.progression if name == CARD_NAME else ItemClassification.filler
    return ArchiPartyItem(name, classification, ITEM_NAME_TO_ID[name], world.player)


def create_all_items(world: ArchiPartyWorld) -> None:
    """One card per challenge that does not start unlocked, and filler for the ones that do."""
    cards = max(challenge.cards_required for challenge in world.challenges)
    itempool: list[Item] = [world.create_item(CARD_NAME) for _ in range(cards)]
    itempool += [world.create_filler() for _ in range(len(world.challenges) - cards)]
    world.multiworld.itempool += itempool
