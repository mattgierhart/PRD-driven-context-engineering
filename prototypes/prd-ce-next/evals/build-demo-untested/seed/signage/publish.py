# @implements FEA-001, UJ-001 (publish one change to every screen from a phone)
"""One change on a phone, on every screen, with a log of when it started and ended."""

import time


class Server:
    def __init__(self):
        self.menu = None
        self.log = []


def publish(server, players, menu, minutes=5, clock=time.time):
    """Put a new menu on the server and give the screens `minutes` to show it."""
    server.menu = menu
    start = clock()
    server.log.append(("started", start))
    for minute in range(minutes):
        for player in players:
            player.tick(server)
        if all(player.showing == menu for player in players):
            server.log.append(("last screen changed", start + 60 * minute))
            break
    return server.log


def screens(server, players):
    """What her phone lists: the screens that show the newest menu, and the ones that do not."""
    ready = [p.name for p in players if p.showing == server.menu]
    return ready, [p.name for p in players if p.name not in ready]
