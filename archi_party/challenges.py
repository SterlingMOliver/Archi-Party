"""The built-in challenges, and choosing which challenges a seed uses."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from random import Random
from typing import TYPE_CHECKING

from Options import OptionError

from .locations import TIERS, location_name
from .options import ChallengeAssignment

if TYPE_CHECKING:
    from .world import ArchiPartyWorld

# Add, remove or reword these freely: they are plain text, not Archipelago item or location names.
BUILT_IN_CHALLENGES: dict[str, list[str]] = {
    # A minute or two, without leaving the house.
    "Easy": [
        "Do a little dance",
        "Go eat a vegetable",
        "Drink a glass of water",
        "Stretch for one full minute",
        "Give someone a genuine compliment",
        "Tell a joke out loud",
        "Eat a piece of fruit",
        "Balance on one foot for 30 seconds",
        "Do five jumping jacks",
        "Do your best animal impression",
        "Hum a video game theme until somebody recognizes it",
        "Throw away or recycle one thing near you",
        "Take three slow, deep breaths",
        "Say the alphabet backwards from G",
        "High-five someone (yourself counts)",
        "Name five Pokemon in ten seconds",
        "Strike a superhero pose for 20 seconds",
        "Send a friend a picture of an animal",
        "Talk like a pirate until your next check",
        "Put on a hat, or the closest thing you have to one",
        "Play one round of rock-paper-scissors with someone",
        "Draw a self-portrait in 30 seconds",
        "Look out a window and describe what you see like a nature documentary",
        "Say a tongue twister three times fast",
        "Make a paper airplane and fly it",
        "Put away three things that are out of place",
        "Give a dramatic reading of the last text you received",
        "Moonwalk across the room",
        "Refill your drink",
        "Put on a song you loved as a kid",
    ],
    # Some effort, some time, or a little embarrassment.
    "Medium": [
        "Go run around the block",
        "Make phone calls until somebody answers",
        "Ten push-ups",
        "Hold a plank for 45 seconds",
        "Do 20 squats",
        "Wash all the dishes in the sink",
        "Sing one full song out loud",
        "Take out the trash",
        "Play the next 15 minutes standing up",
        "Build a card house at least three levels tall",
        "Make yourself a real snack, no wrappers allowed",
        "Go outside and stay there for ten minutes",
        "Write a haiku about your Archipelago game and read it out loud",
        "Learn to say 'I need a progression item' in another language",
        "Keep a balloon or balled-up sock in the air for one minute",
        "Make your bed",
        "Name 25 US states in two minutes",
        "Solve a sudoku or a crossword",
        "Speak only in questions for five minutes",
        "Wear your shirt inside out until your next challenge",
        "Clean your keyboard, mouse or controller",
        "Draw another random player's game from memory and have them guess what it is",
        "Text someone you haven't talked to in six months",
        "Fold a paper crane",
        "Win a game of tic-tac-toe, checkers or chess against a person",
        "Do a wall sit for one minute",
        "Start a load of laundry",
        "Go three minutes without talking while everyone tries to make you laugh",
        "Do your best impression of another player until they guess who it is",
        "Memorize and recite ten digits of pi after the decimal point",
    ],
    # An outing, a project, or a real test.
    "Hard": [
        "Go to Burger King, or another burger joint",
        "Go fishing in any game but your Archipelago game",
        "Name ten women, and they can't be your mom",
        "Walk or run two miles",
        "Cook a full meal from scratch",
        "Do 50 push-ups, in as many sets as you need",
        "Beat a boss in a game you have never finished",
        "Clean an entire room",
        "Bake something and share it",
        "Name every player's game and its final boss without looking anything up",
        "Go one full hour without checking your phone",
        "Learn a magic trick and perform it for someone",
        "Solve a Rubik's Cube (tutorials allowed)",
        "Do 100 jumping jacks",
        "Visit a park you have never been to",
        "Learn the chorus of a song in a language you don't speak, and sing it",
        "Take a completely cold shower for one minute",
        "Finish a 100-piece (or bigger) jigsaw puzzle",
        "Write and perform a one-minute song about this multiworld",
        "Donate or give away five things you no longer use",
        "Get a stranger to recommend you a video game",
        "Beat a level of any game using only one hand",
        "Learn a 30-second dance routine and perform it",
        "Write someone a handwritten letter and mail it",
        "Win a board game or card game against at least two people",
        "Build a blanket fort and play from inside it for 30 minutes",
        "Do that one chore you have been putting off",
        "Go buy a snack you have never tried, and eat it",
        "Go bowling, mini golfing or to an arcade",
        "Name all 50 US states",
    ],
}


@dataclass(frozen=True)
class Challenge:
    tier: str
    text: str
    location: str
    cards_required: int
    assignee: str | None  # only known up front when the party takes turns


def pick_texts(random: Random, count: int, custom: list[str], built_in: list[str]) -> list[str]:
    """Pick ``count`` challenges: custom ones first, topped up from the built-ins, repeating only if both run out."""
    if len(custom) >= count:
        return random.sample(custom, count)

    seen = {text.casefold() for text in custom}
    extras = [text for text in built_in if text.casefold() not in seen]
    picked = custom + random.sample(extras, min(count - len(custom), len(extras)))
    pool = list(picked)
    while len(picked) < count:
        picked += random.sample(pool, min(count - len(picked), len(pool)))
    random.shuffle(picked)
    return picked


def turn_order(world: ArchiPartyWorld) -> list[str]:
    """The people taking turns, in a random order. Empty when challenges are not dealt out in advance."""
    if world.options.challenge_assignment != ChallengeAssignment.option_take_turns:
        return []
    names = list(world.options.party_members.value)
    if not names:
        multiworld = world.multiworld
        others = [player for player in multiworld.player_ids if multiworld.game[player] != world.game]
        names = [multiworld.player_name[player] for player in others or [world.player]]
    world.random.shuffle(names)
    return names


def choose_challenges(world: ArchiPartyWorld) -> list[Challenge]:
    """Build the seed's running order: all easy challenges, then medium, then hard."""
    options = world.options
    settings = {
        "Easy": (options.easy_challenges.value, options.custom_easy_challenges.value),
        "Medium": (options.medium_challenges.value, options.custom_medium_challenges.value),
        "Hard": (options.hard_challenges.value, options.custom_hard_challenges.value),
    }

    names = turn_order(world)
    challenges: list[Challenge] = []
    for tier in TIERS:
        count, custom = settings[tier]
        if not count:
            continue
        built_in = [] if options.custom_challenges_only else BUILT_IN_CHALLENGES[tier]
        available = custom or built_in
        if not available:
            raise OptionError(
                f"Archi-Party ({world.player_name}): custom_challenges_only is on, but there are no "
                f"custom_{tier.lower()}_challenges. Write at least one, or set {tier.lower()}_challenges to 0."
            )
        texts = pick_texts(world.random, count, custom, built_in)
        if len(set(texts)) < count:
            logging.warning(
                f"Archi-Party ({world.player_name}): not enough different {tier.lower()} challenges for {count}, "
                f"so some will repeat."
            )
        for number, text in enumerate(texts, start=1):
            cards_required = max(0, len(challenges) + 1 - options.starting_challenges.value)
            # Going around in a fixed order keeps both the total and each difficulty even, to within one challenge.
            assignee = names[len(challenges) % len(names)] if names else None
            challenges.append(Challenge(tier, text, location_name(tier, number), cards_required, assignee))

    if not challenges:
        raise OptionError(f"Archi-Party ({world.player_name}): you need at least one challenge of any difficulty.")
    return challenges
