# Archi-Party Setup Guide

## Required Software

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases/latest) 0.6.7 or newer
- `archi_party.apworld`

## Installing

1. Double-click `archi_party.apworld`, or use **Install APWorld** in the Archipelago Launcher.
2. Restart the Launcher.

Whoever generates the multiworld needs the apworld too.

## Creating a config (.yaml)

Use **Generate Template Options** in the Launcher, or start from this:

```yaml
name: YourName
game: Archi-Party

Archi-Party:
  easy_challenges: 8
  medium_challenges: 6
  hard_challenges: 4
  starting_challenges: 3
  custom_easy_challenges:
    - "Pet the nearest animal"
  custom_medium_challenges:
    - "Call your grandma"
  custom_hard_challenges: []
  custom_challenges_only: false
  challenge_assignment: take_turns
  party_members:
    - "Alex"
    - "Sam"
```

- **easy / medium / hard_challenges**: how many of each to play, 0 to 50. Each one is a check.
- **starting_challenges**: how many are unlocked before you receive any cards, 1 to 10.
- **custom_..._challenges**: your own challenges. They are always picked before the built-in ones. If you write more than
  you asked for, a random selection is used, so raise the matching number to see them all.
- **custom_challenges_only**: never use the built-in challenges. Each difficulty you play needs at least one custom
  challenge, and they repeat if there are not enough.
- **challenge_assignment**: who does each challenge. See below.
- **party_members**: the people sharing the challenges, for `take_turns`.

Put custom challenges in "quotes" so punctuation can't confuse the yaml.

### Choosing who does each challenge

- **team_picks** (default): nobody is named. Decide among yourselves as challenges come up.
- **take_turns**: challenges are dealt out evenly, overall and at each difficulty, and shown as `Alex: Ten push-ups`.
  List everyone in `party_members`. If you leave it empty, the other players' slot names are used.
- **finder**: whoever finds a Challenge Card in their game does the challenge it unlocks. Players are shown by slot name.
  - Challenges unlocked from the start were not found by anyone, so they say `Anyone`.
  - If completing a challenge turns up a card, the new challenge goes to the same person (or `Anyone`). To have cards
    only turn up in other games, add this to your options. It needs other games in the multiworld:

```yaml
  non_local_items:
    - "Challenge Card"
```

### Racing with two teams

Generate **one** multiworld and host it in **two rooms**, so both teams get the same items and the same challenges.

1. Set `challenge_assignment` to `take_turns` or `finder`, and leave `party_members` empty.
2. Name each slot after its game or role (`Zelda`, `Mario`) instead of a person, since both teams share the slots.
3. Generate once, then open two rooms:
   - **On the website:** upload the multiworld and press **Create New Room** twice.
   - **On your own computer:** put a copy of the file in two different folders and host each on its own port. Servers
     save progress next to the file, so two rooms sharing one copy would overwrite each other.
4. Each team connects to its own room and fills in the client's **Names** tab: `Zelda` is `Alex`, and so on. Everyone
   in the room sees the same names, and the other team's room is not affected. They can be changed at any time.

With `take_turns` both teams' slots get exactly the same challenges. With `finder` it depends on who finds each card.
If one person plays several games, `take_turns` gives them a turn for each one.

### Keep important items out of hard challenges

Hard challenges can hold items other players need. If you would rather nobody waits on your trip to Burger King, add:

```yaml
  exclude_locations:
    - "Hard Challenges"
```

`Easy Challenges` and `Medium Challenges` work too. Excluded checks only hold filler, so this needs other games in the
multiworld with enough filler to go around.

## Playing

1. Open **Archi-Party Client** from the Archipelago Launcher and connect to your slot.
2. If challenges are assigned to people, use the **Names** tab to swap slot names for real names. This is optional.
3. The **Challenges** tab lists everything. Locked challenges stay secret until their card arrives.
4. Do a challenge, press **Complete**, then press again to confirm. A sent check can't be taken back.

Prefer typing? `/challenges` lists what is unlocked, and `/complete 3` completes challenge 3.
