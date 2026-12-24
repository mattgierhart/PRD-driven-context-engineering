import unittest

from signage.player import Player
from signage.publish import Server, publish


class Wifi:
    """Drops the first few requests, like the wifi at the second café."""

    def __init__(self, drops=0):
        self.drops = drops

    def up(self):
        self.drops -= 1
        return self.drops < 0


# @verifies FEA-001 (TEST-002)
class PublishTest(unittest.TestCase):
    def test_one_change_shows_on_six_screens(self):
        first = [Player(f"first café {n}", Wifi(), "old") for n in range(1, 5)]
        second = [Player(f"second café {n}", Wifi(drops=2), "old") for n in range(1, 3)]
        log = publish(Server(), first + second, "new")
        self.assertEqual([p.showing for p in first + second], ["new"] * 6)
        self.assertEqual([event for event, _ in log], ["started", "last screen changed"])
