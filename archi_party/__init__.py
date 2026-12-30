"""Archi-Party: a real-life challenge party game world for Archipelago.

Importing the world class here is what registers it with Archipelago's AutoWorld system.
"""
from . import components as components  # registers the "Archi-Party Client" launcher component
from .world import ArchiPartyWorld as ArchiPartyWorld
