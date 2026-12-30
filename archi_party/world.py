from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TextIO

from worlds.AutoWorld import World

from . import items, locations
from .challenges import Challenge, choose_challenges
from .options import ArchiPartyOptions
from .web_world import ArchiPartyWebWorld


class ArchiPartyWorld(World):
    """
    Archi-Party is a party game of real-life challenges for Archipelago.

    Checks in the other games send you Challenge Cards. Each card unlocks a challenge to do in real life, starting
    easy and getting harder as the multiworld goes on. Complete one (on your honor!) to release a check.
    """

    game = "Archi-Party"

    web = ArchiPartyWebWorld()

    options_dataclass = ArchiPartyOptions
    options: ArchiPartyOptions  # This must be a colon (:), not an equals sign (=).

    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    location_name_groups = locations.LOCATION_NAME_GROUPS

    origin_region_name = "The Party"

    # This seed's challenges in the order they unlock.
    challenges: list[Challenge]

    def generate_early(self) -> None:
        self.challenges = choose_challenges(self)

    def create_regions(self) -> None:
        locations.create_all_locations(self)

    def create_items(self) -> None:
        items.create_all_items(self)

    def create_item(self, name: str) -> items.ArchiPartyItem:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return self.random.choice(items.FILLER_NAMES)

    def fill_slot_data(self) -> Mapping[str, Any]:
        # Everything the client needs. The text has to travel here because item and location names are fixed.
        return {
            "assignment": self.options.challenge_assignment.current_key,
            "challenges": [
                {
                    "tier": challenge.tier,
                    "text": challenge.text,
                    "location": self.location_name_to_id[challenge.location],
                    "cards_required": challenge.cards_required,
                    "assignee": challenge.assignee,
                }
                for challenge in self.challenges
            ],
        }

    def write_spoiler(self, spoiler_handle: TextIO) -> None:
        spoiler_handle.write(f"\n\nArchi-Party challenges ({self.player_name}):\n\n")
        for challenge in self.challenges:
            who = f"{challenge.assignee}: " if challenge.assignee else ""
            spoiler_handle.write(f"{challenge.location} [{challenge.cards_required} cards]: {who}{challenge.text}\n")
