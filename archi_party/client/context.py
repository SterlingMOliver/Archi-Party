from __future__ import annotations

import asyncio
from argparse import Namespace
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Any

from CommonClient import ClientCommandProcessor, CommonContext, gui_enabled, logger, server_loop
from NetUtils import ClientStatus, NetworkItem, SlotType
from Utils import async_start

from ..items import CARD_NAME, ITEM_NAME_TO_ID

if TYPE_CHECKING:
    import kvui


MAX_NAME_LENGTH = 30


class Status(Enum):
    LOCKED = "locked"
    READY = "ready"
    DONE = "done"


@dataclass(frozen=True)
class PartyChallenge:
    """One challenge as sent by the server. ``number`` is its 1-based place in the running order."""

    number: int
    tier: str
    text: str
    location: int
    cards_required: int
    assignee: str | None


class ArchiPartyCommandProcessor(ClientCommandProcessor):
    ctx: ArchiPartyContext

    def _cmd_challenges(self) -> bool:
        """List the challenges you can do right now."""
        ready = [c for c in self.ctx.challenges if self.ctx.status_of(c) is Status.READY]
        descriptions = self.ctx.descriptions()
        for challenge in ready:
            self.output(f"{challenge.number}. [{challenge.tier}] {descriptions[challenge.number]}")
        if not ready:
            self.output("No challenges are unlocked right now.")
        return True

    def _cmd_complete(self, number: str = "") -> bool:
        """Complete a challenge by its number and release its check. On your honor!"""
        if not number.isdecimal() or not 1 <= int(number) <= len(self.ctx.challenges):
            self.output("Usage: /complete <number>. See /challenges for the numbers.")
            return False
        async_start(self.ctx.complete(self.ctx.challenges[int(number) - 1]), name="complete challenge")
        return True


class ArchiPartyContext(CommonContext):
    game = "Archi-Party"
    items_handling = 0b111  # receive all items, including our own placements
    want_slot_data = True
    command_processor = ArchiPartyCommandProcessor

    def __init__(self, server_address: str | None = None, password: str | None = None) -> None:
        super().__init__(server_address, password)
        self.challenges: list[PartyChallenge] = []
        self.assignment = "team_picks"
        # Challenges already announced as unlocked, so each is only announced once per connection.
        self.announced: set[int] = set()
        self.goal_sent = False

    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect(game=self.game)

    def make_gui(self) -> type[kvui.GameManager]:
        # Imported lazily so this module stays importable without Kivy.
        from .game_manager import ArchiPartyManager

        return ArchiPartyManager

    @property
    def connected(self) -> bool:
        return self.slot is not None and self.server is not None and self.server.socket.open

    def cards(self) -> list[NetworkItem]:
        """The Challenge Cards received so far, oldest first."""
        return [item for item in self.items_received if item.item == ITEM_NAME_TO_ID[CARD_NAME]]

    def card_count(self) -> int:
        return len(self.cards())

    @property
    def people_key(self) -> str:
        """Where this room keeps its names. Data storage belongs to a room, so racing teams never share it."""
        return f"archi_party_people_{self.team}_{self.slot}"

    def people(self) -> dict[str, str]:
        """The names this team filled in, by the name they replace."""
        return self.stored_data.get(self.people_key) or {}

    def replaceable_names(self) -> list[str]:
        """Every name from the seed that can end up on a challenge."""
        if self.assignment == "take_turns":
            return list(dict.fromkeys(c.assignee for c in self.challenges if c.assignee))
        if self.assignment == "finder":
            return [
                info.name
                for slot, info in sorted(self.slot_info.items())
                if slot not in (0, self.slot) and info.type == SlotType.player
            ]
        return []

    async def set_person(self, name: str, person: str) -> None:
        """Say who is behind a name, for everyone in this room. A blank person goes back to the original name."""
        person = " ".join(person.split())[:MAX_NAME_LENGTH]
        # Only this one name is sent, so teammates filling in names at the same time don't undo each other.
        await self.send_msgs([{
            "cmd": "Set",
            "key": self.people_key,
            "default": {},
            "want_reply": True,
            "operations": [{"operation": "update", "value": {name: person}}],
        }])

    def descriptions(self) -> dict[int, str]:
        """Every challenge's text by number, starting with who has to do it (unless the team picks)."""
        if self.assignment == "team_picks":
            return {challenge.number: challenge.text for challenge in self.challenges}

        people = self.people()
        assignees = {c.location: people.get(c.assignee) or c.assignee for c in self.challenges}
        if self.assignment == "finder":
            cards = self.cards()
            for challenge in self.challenges:
                if not 0 < challenge.cards_required <= len(cards):
                    continue  # unlocked from the start, or not unlocked yet: nobody found it
                card = cards[challenge.cards_required - 1]
                if card.player == self.slot:
                    # Found by completing one of our own challenges, so it stays with whoever had to do that one.
                    assignees[challenge.location] = assignees.get(card.location)
                elif card.player:  # 0 is the server itself, e.g. a card handed out by the host
                    finder = people.get(self.slot_info[card.player].name)
                    assignees[challenge.location] = finder or self.player_names[card.player]
        return {c.number: f"{assignees[c.location] or 'Anyone'}: {c.text}" for c in self.challenges}

    def status_of(self, challenge: PartyChallenge) -> Status:
        if challenge.location in self.checked_locations:
            return Status.DONE
        return Status.READY if self.card_count() >= challenge.cards_required else Status.LOCKED

    async def complete(self, challenge: PartyChallenge) -> None:
        """Release a challenge's check, provided it is unlocked."""
        # Deliberately not remembered for later when offline: CommonClient would replay it on the next connection,
        # even if that is a different slot. The challenge simply stays ready to be completed again.
        if not self.connected:
            logger.info("Not connected to a multiworld. Connect, then complete the challenge again.")
            return
        status = self.status_of(challenge)
        if status is Status.READY:
            await self.check_locations([challenge.location])
            logger.info(f"Challenge complete! {self.descriptions()[challenge.number]}")
        elif status is Status.LOCKED:
            logger.info(f"Challenge {challenge.number} is still locked.")
        else:
            logger.info(f"Challenge {challenge.number} is already complete.")

    def on_package(self, cmd: str, args: dict[str, Any]) -> None:
        super().on_package(cmd, args)
        if cmd == "Connected":
            slot_data = args["slot_data"]
            # Seeds generated before version 0.2.0 have no assignments.
            self.assignment = slot_data.get("assignment", "team_picks")
            self.challenges = [
                PartyChallenge(
                    number,
                    entry["tier"],
                    entry["text"],
                    entry["location"],
                    entry["cards_required"],
                    entry.get("assignee"),
                )
                for number, entry in enumerate(slot_data["challenges"], start=1)
            ]
            self.announced.clear()
            self.set_notify(self.people_key)
            self.goal_sent = False
        if cmd in ("Connected", "ReceivedItems"):
            self._announce_unlocks()
        if cmd in ("Connected", "RoomUpdate"):
            self._check_goal()

    def _announce_unlocks(self) -> None:
        new = [c for c in self.challenges if c.number not in self.announced and self.status_of(c) is Status.READY]
        self.announced.update(c.number for c in new)
        descriptions = self.descriptions()
        for challenge in new[:5]:
            logger.info(
                f"Challenge unlocked! {challenge.number}. [{challenge.tier}] {descriptions[challenge.number]}"
            )
        if len(new) > 5:
            logger.info(f"...and {len(new) - 5} more. See them all on the Challenges tab or with /challenges.")

    def _check_goal(self) -> None:
        # ctx.finished_game is left alone: it is never reset, so it would also finish the next slot connected to.
        # Re-checking on every connection covers a goal message lost to a dropped connection.
        if self.goal_sent or not self.challenges:
            return
        if all(self.status_of(c) is Status.DONE for c in self.challenges):
            self.goal_sent = True
            async_start(
                self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}]), name="send goal"
            )
            logger.info("Every challenge is complete. What a party!")


async def main(args: Namespace) -> None:
    ctx = ArchiPartyContext(args.connect, args.password)
    ctx.auth = args.name
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")

    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()

    await ctx.exit_event.wait()
    await ctx.shutdown()
