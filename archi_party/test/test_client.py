import unittest

from NetUtils import NetworkItem, NetworkSlot, SlotType

from ..client.context import ArchiPartyContext, PartyChallenge
from ..items import CARD_NAME, FILLER_NAMES, ITEM_NAME_TO_ID


class TestDescriptions(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.ctx = ArchiPartyContext()
        self.ctx.slot = 1
        self.ctx.player_names = {0: "Archipelago", 1: "Party", 2: "Ann", 3: "Bo"}
        self.ctx.slot_info = {
            1: NetworkSlot("Party", "Archi-Party", SlotType.player),
            2: NetworkSlot("Ann", "APQuest", SlotType.player),
            3: NetworkSlot("Bo", "APQuest", SlotType.player),
            4: NetworkSlot("Linked", "APQuest", SlotType.group),
        }
        # Challenges 1-5 at locations 101-105, with the first one unlocked from the start.
        self.ctx.challenges = [PartyChallenge(n, "Easy", f"Task {n}", 100 + n, n - 1, None) for n in range(1, 6)]

    async def asyncTearDown(self) -> None:
        await self.ctx.shutdown()

    @staticmethod
    def card(player: int, location: int = 999) -> NetworkItem:
        return NetworkItem(ITEM_NAME_TO_ID[CARD_NAME], location, player)

    async def test_team_picks(self) -> None:
        self.assertEqual(self.ctx.descriptions()[1], "Task 1")

    async def test_take_turns(self) -> None:
        self.ctx.assignment = "take_turns"
        self.ctx.challenges = [PartyChallenge(1, "Easy", "Task 1", 101, 0, "Cy")]
        self.assertEqual(self.ctx.descriptions(), {1: "Cy: Task 1"})

    async def test_finder(self) -> None:
        self.ctx.assignment = "finder"
        self.ctx.items_received = [
            self.card(2),
            NetworkItem(ITEM_NAME_TO_ID[FILLER_NAMES[0]], 999, 3),  # not a card, so it must not shift the order
            self.card(1, 102),  # found by doing challenge 2, which was Ann's
            self.card(3),
            self.card(0, -1),  # handed out by the server
        ]
        self.assertEqual(
            list(self.ctx.descriptions().values()),
            ["Anyone: Task 1", "Ann: Task 2", "Ann: Task 3", "Bo: Task 4", "Anyone: Task 5"],
        )

    async def test_team_names_replace_finders(self) -> None:
        self.ctx.assignment = "finder"
        self.ctx.items_received = [self.card(2), self.card(1, 102), self.card(3)]
        self.ctx.stored_data[self.ctx.people_key] = {"Ann": "Zoe", "Bo": ""}
        self.assertEqual(
            list(self.ctx.descriptions().values())[1:4], ["Zoe: Task 2", "Zoe: Task 3", "Bo: Task 4"]
        )

    async def test_team_names_replace_turns(self) -> None:
        self.ctx.assignment = "take_turns"
        self.ctx.challenges = [PartyChallenge(1, "Easy", "Task 1", 101, 0, "Cy")]
        self.ctx.stored_data[self.ctx.people_key] = {"Cy": "Zoe"}
        self.assertEqual(self.ctx.descriptions(), {1: "Zoe: Task 1"})

    async def test_replaceable_names(self) -> None:
        self.assertEqual(self.ctx.replaceable_names(), [])
        self.ctx.assignment = "finder"
        self.assertEqual(self.ctx.replaceable_names(), ["Ann", "Bo"])
        self.ctx.assignment = "take_turns"
        self.ctx.challenges = [PartyChallenge(n, "Easy", "x", n, 0, "AB"[n % 2]) for n in range(4)]
        self.assertEqual(self.ctx.replaceable_names(), ["A", "B"])
