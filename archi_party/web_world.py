from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld

from .options import option_groups, option_presets


class ArchiPartyWebWorld(WebWorld):
    """Website configuration for Archi-Party."""

    game = "Archi-Party"
    theme = "partyTime"

    setup_en = Tutorial(
        "Multiworld Setup Guide",
        "A guide to playing Archi-Party in Archipelago.",
        "English",
        "setup_en.md",
        "setup/en",
        ["SterlingMOliver"],
    )

    tutorials = [setup_en]

    option_groups = option_groups
    options_presets = option_presets
