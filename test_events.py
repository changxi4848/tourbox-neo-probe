import unittest
from events import decode, KEYS, AXES


class Events(unittest.TestCase):
    def test_keys(self):
        for i, key in enumerate(KEYS, 1):
            self.assertEqual(decode(key), f"K{i:02} down")
            self.assertEqual(decode(key | 128), f"K{i:02} up")

    def test_steps(self):
        for i, base in enumerate(AXES, 1):
            self.assertEqual(decode(base), f"axis {i} A")
            self.assertEqual(decode(base | 64), f"axis {i} B")

    def test_unknown(self):
        self.assertEqual(sum(decode(x) == "unknown" for x in range(256)), 222)
