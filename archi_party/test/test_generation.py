from ..items import CARD_NAME
from ..locations import TIERS
from . import ArchiPartyTestBase

# On top of these, WorldTestBase automatically checks that the world generates and fills, that every location is
# reachable with all items, and that something is reachable with none.


class TestDefault(ArchiPartyTestBase):
    def test_difficulty_never_goes_down(self) -> None:
        order = [TIERS.index(challenge.tier) for challenge in self.world.challenges]
        self.assertEqual(order, sorted(order))
        self.assertEqual([order.count(tier) for tier in range(3)], [8, 6, 4])

    def test_each_card_unlocks_exactly_the_next_challenge(self) -> None:
        names = [challenge.location for challenge in self.world.challenges]
        cards = self.get_items_by_name(CARD_NAME)
        self.assertEqual(len(cards), len(names) - 3)
        for received in range(len(cards) + 1):
            reachable = [self.can_reach_location(name) for name in names]
            self.assertEqual(reachable, [i < 3 + received for i in range(len(names))])
            self.assertBeatable(received == len(cards))
            if received < len(cards):
                self.collect(cards[received])

    def test_item_and_location_counts_match(self) -> None:
        self.assertEqual(len(self.multiworld.itempool), len(self.multiworld.get_unfilled_locations(self.player)))

    def test_slot_data_matches_the_seed(self) -> None:
        sent = self.world.fill_slot_data()["challenges"]
        self.assertEqual([c["text"] for c in sent], [c.text for c in self.world.challenges])
        self.assertEqual(
            [c["location"] for c in sent], [self.world.get_location(c.location).address for c in self.world.challenges]
        )


class TestLongestChain(ArchiPartyTestBase):
    options = {"easy_challenges": 50, "medium_challenges": 50, "hard_challenges": 50, "starting_challenges": 1}


class TestSingleChallenge(ArchiPartyTestBase):
    options = {"easy_challenges": 0, "medium_challenges": 0, "hard_challenges": 1, "starting_challenges": 10}

    def test_no_cards_needed(self) -> None:
        self.assertEqual(self.get_items_by_name(CARD_NAME), [])
        self.assertBeatable(True)


class TestCustomChallengesComeFirst(ArchiPartyTestBase):
    options = {"easy_challenges": 5, "custom_easy_challenges": ["Pet a dog", "Karaoke, with feeling"]}

    def test_all_custom_used_and_topped_up(self) -> None:
        texts = [c.text for c in self.world.challenges if c.tier == "Easy"]
        self.assertEqual(len(set(texts)), 5)
        self.assertLessEqual({"Pet a dog", "Karaoke, with feeling"}, set(texts))


class TestTeamPicks(ArchiPartyTestBase):
    options = {"party_members": ["Ann", "Bo"]}

    def test_nobody_is_named(self) -> None:
        self.assertEqual({c.assignee for c in self.world.challenges}, {None})


class TestTakeTurns(ArchiPartyTestBase):
    options = {"challenge_assignment": "take_turns", "party_members": ["Ann", "Bo", "Cy", "Di"]}

    def test_even_overall_and_at_every_difficulty(self) -> None:
        everyone = self.world.options.party_members.value
        for tiers in (TIERS, *((tier,) for tier in TIERS)):
            turns = [c.assignee for c in self.world.challenges if c.tier in tiers]
            counts = [turns.count(name) for name in everyone]
            self.assertEqual(sum(counts), len(turns))
            self.assertLessEqual(max(counts) - min(counts), 1, tiers)


class TestTakeTurnsAlone(ArchiPartyTestBase):
    options = {"challenge_assignment": "take_turns"}

    def test_falls_back_to_own_name(self) -> None:
        self.assertEqual({c.assignee for c in self.world.challenges}, {self.world.player_name})
