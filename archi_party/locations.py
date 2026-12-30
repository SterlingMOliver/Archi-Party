from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Location, Region
from worlds.generic.Rules import set_rule

from .items import CARD_NAME

if TYPE_CHECKING:
    from .world import ArchiPartyWorld

# Difficulty tiers, in the order they are played.
TIERS: tuple[str, ...] = ("Easy", "Medium", "Hard")

# location_name_to_id must contain *every* location that could ever exist, so this caps each tier's option range.
MAX_PER_TIER = 50

# Location IDs only need to be unique *within this game*.
_LOCATION_BASE_ID = 8_380_000


def location_name(tier: str, number: int) -> str:
    """The check for the 1-based ``number``th challenge of a tier.

    Names are fixed up front by Archipelago, so they cannot contain the challenge text (which is chosen per seed).
    """
    return f"{tier} Challenge {number}"


LOCATION_NAME_TO_ID: dict[str, int] = {
    location_name(tier, number): _LOCATION_BASE_ID + tier_index * 100 + number
    for tier_index, tier in enumerate(TIERS)
    for number in range(1, MAX_PER_TIER + 1)
}

# Usable anywhere a yaml takes location names, e.g. ``exclude_locations: ["Hard Challenges"]``.
LOCATION_NAME_GROUPS: dict[str, set[str]] = {
    f"{tier} Challenges": {location_name(tier, number) for number in range(1, MAX_PER_TIER + 1)} for tier in TIERS
}


class ArchiPartyLocation(Location):
    """A location ("check") belonging to Archi-Party."""

    game = "Archi-Party"


def create_all_locations(world: ArchiPartyWorld) -> None:
    """Create one check per challenge, each gated behind the cards it needs, then set the goal."""
    player = world.player
    party = Region(world.origin_region_name, player, world.multiworld)
    world.multiworld.regions.append(party)
    party.add_locations(
        {challenge.location: LOCATION_NAME_TO_ID[challenge.location] for challenge in world.challenges},
        ArchiPartyLocation,
    )

    for challenge in world.challenges:
        if challenge.cards_required:
            set_rule(
                world.get_location(challenge.location),
                lambda state, count=challenge.cards_required: state.has(CARD_NAME, player, count),
            )

    # The goal is completing every challenge, which is possible exactly when the last one is unlocked.
    cards = max(challenge.cards_required for challenge in world.challenges)
    world.multiworld.completion_condition[player] = lambda state: state.has(CARD_NAME, player, cards)
