# @implements FEA-001 (publish one change to every screen from a phone)
"""One change on a phone, on every screen, with a log of when it started and ended."""


class Server:
    def __init__(self):
        self.menu = None
        self.log = []


def publish(server, players, menu, minutes=5):
    """Put a new menu on the server and give the screens `minutes` to show it."""
    server.menu = menu
    server.log.append(("started", 0))
    for minute in range(minutes):
        for player in players:
            player.tick(server)
        if all(player.showing == menu for player in players):
            server.log.append(("last screen changed", minute))
            break
    return server.log
