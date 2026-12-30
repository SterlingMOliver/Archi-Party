import unittest
from random import Random

from Options import OptionError
from test.general import setup_solo_multiworld
from worlds.AutoWorld import AutoWorldRegister

from ..challenges import BUILT_IN_CHALLENGES, pick_texts
from ..locations import TIERS
from ..options import CustomEasyChallenges


class TestPicking(unittest.TestCase):
    def test_built_ins_are_unique(self) -> None:
        texts = [text for tier in TIERS for text in BUILT_IN_CHALLENGES[tier]]
        self.assertEqual(len(texts), len({text.casefold() for text in texts}))

    def test_more_custom_than_needed_uses_only_custom(self) -> None:
        picked = pick_texts(Random(0), 2, ["a", "b", "c"], ["x"])
        self.assertEqual(len(set(picked)), 2)
        self.assertLessEqual(set(picked), {"a", "b", "c"})

    def test_repeats_are_spread_evenly(self) -> None:
        picked = pick_texts(Random(0), 7, ["a", "b", "c"], [])
        self.assertEqual(sorted(picked.count(text) for text in "abc"), [2, 2, 3])

    def test_custom_copy_of_a_built_in_is_not_doubled(self) -> None:
        picked = pick_texts(Random(0), 2, ["ten push-ups"], ["Ten push-ups", "x"])
        self.assertEqual(sorted(picked), ["ten push-ups", "x"])


class TestChallengeListParsing(unittest.TestCase):
    def test_yaml_quirks(self) -> None:
        # What yaml produces for an unquoted colon, a blank bullet, a bare number and a stray duplicate.
        option = CustomEasyChallenges.from_any([{"Karaoke": "one song"}, None, 7, "  Hop  ", "Hop"])
        self.assertEqual(option.value, ["Karaoke: one song", "7", "Hop"])

    def test_plain_text_is_split_by_line_not_comma(self) -> None:
        self.assertEqual(CustomEasyChallenges.from_any("Sing, loudly\nDance").value, ["Sing, loudly", "Dance"])

    def test_nested_list_is_rejected(self) -> None:
        with self.assertRaises(OptionError):
            CustomEasyChallenges.from_any([["a", "b"]])


class TestBadOptions(unittest.TestCase):
    def generate(self, **options: object) -> None:
        world_type = AutoWorldRegister.world_types["Archi-Party"]
        multiworld = setup_solo_multiworld(world_type, ())
        world = multiworld.worlds[1]
        for name, value in options.items():
            setattr(world.options, name, world_type.options_dataclass.type_hints[name].from_any(value))
        world.generate_early()

    def test_no_challenges_at_all(self) -> None:
        with self.assertRaisesRegex(OptionError, "at least one challenge"):
            self.generate(easy_challenges=0, medium_challenges=0, hard_challenges=0)

    def test_custom_only_with_an_empty_tier(self) -> None:
        with self.assertRaisesRegex(OptionError, "custom_medium_challenges"):
            self.generate(custom_challenges_only=True, custom_easy_challenges=["a"])

    def test_custom_only_ignores_tiers_that_are_off(self) -> None:
        self.generate(
            custom_challenges_only=True, custom_easy_challenges=["a"], medium_challenges=0, hard_challenges=0
        )
