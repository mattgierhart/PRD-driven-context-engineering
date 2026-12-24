# @implements FEA-001, FEA-003, UJ-003 (show the newest menu, and keep the last one when offline)
"""The app on a streaming stick. Once a minute the stick calls `tick`."""


class Player:
    def __init__(self, name, wifi, showing=None):
        self.name = name
        self.wifi = wifi
        self.showing = showing

    def tick(self, server):
        """Ask the server for the newest menu and show it. With no wifi, the last one stays up."""
        if self.showing != server.menu and self.wifi.up():
            self.showing = server.menu
