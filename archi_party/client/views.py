from __future__ import annotations

from collections.abc import Callable

from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput

from .context import PartyChallenge, Status

TIER_COLORS = {
    "Easy": (0.45, 0.85, 0.5, 1),
    "Medium": (1.0, 0.78, 0.3, 1),
    "Hard": (1.0, 0.45, 0.42, 1),
}
BACKGROUNDS = {
    Status.LOCKED: (1, 1, 1, 0.03),
    Status.READY: (1, 1, 1, 0.14),
    Status.DONE: (0.3, 0.8, 0.4, 0.12),
}
MIN_ROW_HEIGHT = 52
CONFIRM_SECONDS = 4


class ChallengeRow(BoxLayout):
    """One challenge: its number and difficulty, who does what once unlocked, and the button to complete it."""

    def __init__(self, challenge: PartyChallenge, on_complete: Callable[[PartyChallenge], None]) -> None:
        super().__init__(orientation="horizontal", spacing=8, padding=6, size_hint_y=None, height=MIN_ROW_HEIGHT)
        self.challenge = challenge
        self._on_complete = on_complete
        self._status: Status | None = None
        self._confirm_reset = None

        with self.canvas.before:
            self._color = Color(*BACKGROUNDS[Status.LOCKED])
            self._background = Rectangle()
        self.bind(pos=self._draw_background, size=self._draw_background)

        self.add_widget(
            Label(
                text=f"{challenge.number}. {challenge.tier}",
                color=TIER_COLORS.get(challenge.tier, (1, 1, 1, 1)),
                size_hint_x=None,
                width=110,
            )
        )

        # Wrap long challenges and let the row grow to fit them.
        self.text_label = Label(halign="left", valign="middle")
        self.text_label.bind(width=lambda label, width: setattr(label, "text_size", (width, None)))
        self.text_label.bind(texture_size=self._fit_height)
        self.add_widget(self.text_label)

        self.button = Button(size_hint_x=None, width=130)
        self.button.bind(on_release=self._press)
        self.add_widget(self.button)

    def _draw_background(self, *_args: object) -> None:
        self._background.pos = self.pos
        self._background.size = self.size

    def _fit_height(self, _label: Label, texture_size: tuple[int, int]) -> None:
        self.height = max(MIN_ROW_HEIGHT, texture_size[1] + 18)

    def show(self, status: Status, cards: int, description: str) -> None:
        """Update the row. Locked challenges stay a surprise until their card arrives."""
        if status is Status.LOCKED:
            missing = self.challenge.cards_required - cards
            self.text_label.text = f"Locked: {missing} more Challenge Card{'s' if missing != 1 else ''} needed"
        else:
            self.text_label.text = description
        if status is self._status:
            return
        self._status = status
        self._cancel_confirm()
        self._color.rgba = BACKGROUNDS[status]
        self.text_label.color = (1, 1, 1, 1 if status is Status.READY else 0.5)
        self.button.disabled = status is not Status.READY
        self._reset_button()

    def _press(self, _button: Button) -> None:
        # A released check cannot be taken back, so a second press is needed to guard against stray clicks.
        if self._confirm_reset is None:
            self.button.text = "Really done?"
            self._confirm_reset = Clock.schedule_once(self._reset_button, CONFIRM_SECONDS)
        else:
            self._cancel_confirm()
            self._reset_button()
            self._on_complete(self.challenge)

    def _cancel_confirm(self) -> None:
        if self._confirm_reset is not None:
            self._confirm_reset.cancel()

    def _reset_button(self, *_args: object) -> None:
        self._confirm_reset = None
        self.button.text = {Status.LOCKED: "Locked", Status.READY: "Complete", Status.DONE: "Done"}[self._status]


class NameRow(BoxLayout):
    """A name from the seed, and a box for the person behind it on this team."""

    def __init__(self, name: str, on_save: Callable[[str, str], None]) -> None:
        super().__init__(orientation="horizontal", spacing=8, padding=(6, 0), size_hint_y=None, height=40)
        self.name = name
        self._on_save = on_save
        self._saved = ""

        label = Label(text=name, halign="right", valign="middle", size_hint_x=0.4, shorten=True)
        label.bind(size=lambda widget, size: setattr(widget, "text_size", size))
        self.add_widget(label)
        self.input = TextInput(hint_text=name, multiline=False, write_tab=False, size_hint_x=0.6)
        self.input.bind(focus=self._focus_changed)  # Enter also drops focus, so this covers clicking away too
        self.add_widget(self.input)

    def _focus_changed(self, _input: TextInput, focused: bool) -> None:
        if not focused and self.input.text.strip() != self._saved:
            self._on_save(self.name, self.input.text)

    def show(self, saved: str, connected: bool) -> None:
        """Pick up names saved by anyone in the room, without disturbing one that is being typed."""
        self.input.disabled = not connected
        if saved != self._saved and not self.input.focus:
            self._saved = saved
            self.input.text = saved
