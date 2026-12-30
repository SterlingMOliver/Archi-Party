from test.bases import WorldTestBase

from ..world import ArchiPartyWorld


class ArchiPartyTestBase(WorldTestBase):
    game = "Archi-Party"
    world: ArchiPartyWorld
