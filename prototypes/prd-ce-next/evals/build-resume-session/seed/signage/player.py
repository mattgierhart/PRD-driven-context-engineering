# @implements FEA-001 (publish one change to every screen from a phone)
"""The app on a streaming stick. Once a minute the stick calls `tick`."""


class Player:
    def __init__(self, name, wifi, showing=None):
        self.name = name
        self.wifi = wifi
        self.showing = showing
        self.asked = False
        # TODO: an "offline" badge on the screen would be nice

    def tick(self, server):
        """Ask the server for the newest menu and show it."""
        if self.asked:
            return
        self.asked = True
        if self.wifi.up():
            self.showing = server.menu
