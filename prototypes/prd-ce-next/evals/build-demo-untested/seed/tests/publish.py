import unittest

from signage.player import Player
from signage.publish import Server, publish, screens


class Wifi:
    """Drops the first few requests, like the wifi at the second café."""

    def __init__(self, drops=0):
        self.drops = drops

    def up(self):
        self.drops -= 1
        return self.drops < 0


class PublishTest(unittest.TestCase):
    # @verifies FEA-001, UJ-001 (TEST-002)
    def test_one_change_shows_on_six_screens(self):
        first = [Player(f"first café {n}", Wifi(), "old") for n in range(1, 5)]
        second = [Player(f"second café {n}", Wifi(drops=2), "old") for n in range(1, 3)]
        log = publish(Server(), first + second, "new")
        self.assertEqual([p.showing for p in first + second], ["new"] * 6)
        self.assertEqual([event for event, _ in log], ["started", "last screen changed"])

    # @verifies FEA-001 (TEST-003)
    def test_the_phone_names_the_screen_without_the_change(self):
        players = [Player(f"screen {n}", Wifi(), "old") for n in range(1, 6)] + [Player("counter", Wifi(drops=99), "old")]
        server = Server()
        publish(server, players, "new")
        self.assertEqual(screens(server, players), ([f"screen {n}" for n in range(1, 6)], ["counter"]))

    # @verifies UJ-003 (TEST-005)
    def test_a_screen_that_was_offline_catches_up(self):
        players = [Player("window", Wifi(), "old"), Player("counter", Wifi(drops=5), "old")]
        server = Server()
        publish(server, players, "new")
        self.assertEqual(screens(server, players), (["window"], ["counter"]))
        publish(server, players, "newer")
        self.assertEqual(screens(server, players), (["window", "counter"], []))
