from __future__ import annotations

from typing import TYPE_CHECKING

# isort: off
from kvui import GameManager

# isort: on
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.layout import Layout
from kivy.uix.scrollview import ScrollView
from Utils import async_start

from .context import Status
from .views import ChallengeRow, NameRow

if TYPE_CHECKING:
    from .context import ArchiPartyContext, PartyChallenge


class ArchiPartyManager(GameManager):
    base_title = "Archi-Party"
    ctx: ArchiPartyContext

    def build(self) -> Layout:
        container = super().build()

        self.rows: list[ChallengeRow] = []
        # The challenge list the rows were built from, so connecting to a different slot rebuilds them.
        self.rows_built_for: list[PartyChallenge] | None = None

        party = BoxLayout(orientation="vertical", spacing=6, padding=6)
        self.status_label = Label(text="Connect to start the party...", size_hint_y=None, height=40)
        party.add_widget(self.status_label)

        scroll = ScrollView()
        self.challenge_list = GridLayout(cols=1, spacing=6, size_hint_y=None)
        self.challenge_list.bind(minimum_height=self.challenge_list.setter("height"))
        scroll.add_widget(self.challenge_list)
        party.add_widget(scroll)

        self.add_client_tab("Challenges", party)

        self.name_rows: list[NameRow] = []
        self.name_rows_built_for: list[PartyChallenge] | None = None
        names = BoxLayout(orientation="vertical", spacing=6, padding=6)
        self.names_help = Label(text="Connect to fill in names.", halign="center", size_hint_y=None, height=60)
        self.names_help.bind(width=lambda label, width: setattr(label, "text_size", (width, None)))
        names.add_widget(self.names_help)
        names_scroll = ScrollView()
        self.name_list = GridLayout(cols=1, spacing=6, size_hint_y=None)
        self.name_list.bind(minimum_height=self.name_list.setter("height"))
        names_scroll.add_widget(self.name_list)
        names.add_widget(names_scroll)
        self.add_client_tab("Names", names)
        Clock.schedule_interval(self.refresh, 0.25)
        return container

    def _complete(self, challenge: PartyChallenge) -> None:
        async_start(self.ctx.complete(challenge), name="complete challenge")

    def _set_person(self, name: str, person: str) -> None:
        async_start(self.ctx.set_person(name, person), name="set person")

    def _refresh_names(self) -> None:
        ctx = self.ctx
        if self.name_rows_built_for is not ctx.challenges:
            self.name_list.clear_widgets()
            self.name_rows = [NameRow(name, self._set_person) for name in ctx.replaceable_names()]
            for row in self.name_rows:
                self.name_list.add_widget(row)
            self.name_rows_built_for = ctx.challenges
            self.names_help.text = (
                "Who is behind each name on your team? Press Enter to save.\n"
                "Everyone in this room sees the same names. Leave one blank to keep the original."
                if self.name_rows
                else "Your team picks who does each challenge, so there are no names to fill in."
            )
        people = ctx.people()
        for row in self.name_rows:
            row.show(people.get(row.name, ""), ctx.connected)

    def refresh(self, _dt: float) -> None:
        ctx = self.ctx
        if not ctx.challenges:
            return
        self._refresh_names()

        if self.rows_built_for is not ctx.challenges:
            self.challenge_list.clear_widgets()
            self.rows = [ChallengeRow(challenge, self._complete) for challenge in ctx.challenges]
            for row in self.rows:
                self.challenge_list.add_widget(row)
            self.rows_built_for = ctx.challenges

        cards = ctx.card_count()
        descriptions = ctx.descriptions()
        statuses = [ctx.status_of(challenge) for challenge in ctx.challenges]
        for row, status in zip(self.rows, statuses, strict=True):
            row.show(status, cards, descriptions[row.challenge.number])

        done = statuses.count(Status.DONE)
        summary = f"Ready: {statuses.count(Status.READY)}   |   Complete: {done} / {len(statuses)}"
        if done == len(statuses):
            summary = "Every challenge is complete. What a party!"
        if not ctx.connected:
            summary += "   |   Not connected"
        self.status_label.text = summary
