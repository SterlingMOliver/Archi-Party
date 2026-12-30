# Archi-Party

A real-life challenge party game for [Archipelago](https://archipelago.gg). Checks in everyone's games send you
Challenge Cards, each card unlocks a challenge, and completing one (on your honor!) releases a check. Challenges start
easy and get harder as the multiworld goes on.

- **Play:** install `dist/archi_party.apworld`, edit [Archi-Party.yaml](Archi-Party.yaml), and follow the
  [setup guide](archi_party/docs/setup_en.md).
- **Change the built-in challenges:** edit [archi_party/challenges.py](archi_party/challenges.py), then rebuild.
- **Build:** `python build_apworld.py` writes `dist/archi_party.apworld`.
- **Test:** copy `archi_party/` into the `worlds/` folder of an Archipelago source checkout, then run
  `python -m unittest discover -t . -s worlds/archi_party/test` from its root.
