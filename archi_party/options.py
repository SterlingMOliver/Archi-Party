from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from Options import Choice, OptionError, OptionGroup, OptionList, PerGameCommonOptions, Range, Toggle

from .locations import MAX_PER_TIER


class EasyChallenges(Range):
    """
    How many easy challenges to play. These come first.

    Every challenge is one check. You win by completing all of them.
    """

    display_name = "Easy Challenges"
    range_start = 0
    range_end = MAX_PER_TIER
    default = 8


class MediumChallenges(Range):
    """How many medium challenges to play. These unlock after all the easy ones."""

    display_name = "Medium Challenges"
    range_start = 0
    range_end = MAX_PER_TIER
    default = 6


class HardChallenges(Range):
    """How many hard challenges to play. These unlock last."""

    display_name = "Hard Challenges"
    range_start = 0
    range_end = MAX_PER_TIER
    default = 4


class StartingChallenges(Range):
    """
    How many challenges are unlocked from the very start.

    Every other challenge needs a Challenge Card, found by playing the games in the multiworld.
    """

    display_name = "Starting Challenges"
    range_start = 1
    range_end = 10
    default = 3


class TextList(OptionList):
    # Not a docstring, so the options system does not show it to players.
    # A list of free-form text (challenges or names), forgiving about the ways yaml can mangle a sentence.

    def __init__(self, value: Iterable[Any]) -> None:
        cleaned = [text for text in map(self._clean, value) if text]
        super().__init__(dict.fromkeys(cleaned))  # drop duplicates, keep order

    @classmethod
    def from_text(cls, text: str) -> TextList:
        # One entry per line. The stock OptionList splits on commas, which would chop up ordinary sentences.
        return cls(text.splitlines())

    @classmethod
    def _clean(cls, entry: Any) -> str:
        if entry is None:
            return ""
        if isinstance(entry, dict) and len(entry) == 1:
            # An unquoted "- Karaoke: sing one song" is read by yaml as a dictionary. Put the sentence back together.
            (key, value), = entry.items()
            entry = f"{key}: {value}"
        if isinstance(entry, (dict, list)):
            raise OptionError(f'{cls.__name__}: {entry!r} is not plain text. Try putting it in "quotes".')
        return " ".join(str(entry).split())


class CustomEasyChallenges(TextList):
    """
    Your own easy challenges, one per line. For example:

    custom_easy_challenges:
      - "Pet the nearest animal"
      - "Tell us your best joke"

    Yours are always picked before the built-in ones. If you write more than your Easy Challenges number,
    a random selection of them is used.
    """

    display_name = "Custom Easy Challenges"


class CustomMediumChallenges(TextList):
    """Your own medium challenges, written the same way as Custom Easy Challenges."""

    display_name = "Custom Medium Challenges"


class CustomHardChallenges(TextList):
    """Your own hard challenges, written the same way as Custom Easy Challenges."""

    display_name = "Custom Hard Challenges"


class CustomChallengesOnly(Toggle):
    """
    Never use the built-in challenges.

    Every difficulty you play then needs at least one custom challenge (or set its number to 0).
    If you write fewer challenges than you asked for, some will repeat.
    """

    display_name = "Custom Challenges Only"


class ChallengeAssignment(Choice):
    """
    Who has to do each challenge?

    team_picks: Nobody is named. Decide among yourselves as challenges come up.
    take_turns: Challenges are dealt out evenly to your Party Members, at every difficulty.
    finder: Whoever finds the Challenge Card has to do the challenge it unlocks.
    """

    display_name = "Challenge Assignment"
    option_team_picks = 0
    option_take_turns = 1
    option_finder = 2
    default = 0


class PartyMembers(TextList):
    """
    The people sharing the challenges, one per line. Only used when Challenge Assignment is take_turns.

    If you leave this empty, the slot names of the other players in the multiworld are used. Fill it in if someone is
    playing more than one game, or if you want real names.
    """

    display_name = "Party Members"


@dataclass
class ArchiPartyOptions(PerGameCommonOptions):
    easy_challenges: EasyChallenges
    medium_challenges: MediumChallenges
    hard_challenges: HardChallenges
    starting_challenges: StartingChallenges
    custom_easy_challenges: CustomEasyChallenges
    custom_medium_challenges: CustomMediumChallenges
    custom_hard_challenges: CustomHardChallenges
    custom_challenges_only: CustomChallengesOnly
    challenge_assignment: ChallengeAssignment
    party_members: PartyMembers


option_groups = [
    OptionGroup("Game Length", [EasyChallenges, MediumChallenges, HardChallenges, StartingChallenges]),
    OptionGroup(
        "Custom Challenges",
        [CustomEasyChallenges, CustomMediumChallenges, CustomHardChallenges, CustomChallengesOnly],
    ),
    OptionGroup("Who Does It", [ChallengeAssignment, PartyMembers]),
]

option_presets = {
    "Quick Party": {"easy_challenges": 5, "medium_challenges": 3, "hard_challenges": 1, "starting_challenges": 2},
    "Couch Party": {"easy_challenges": 15, "medium_challenges": 5, "hard_challenges": 0},
    "Party Animal": {
        "easy_challenges": 12,
        "medium_challenges": 15,
        "hard_challenges": 13,
        "starting_challenges": 5,
    },
}
