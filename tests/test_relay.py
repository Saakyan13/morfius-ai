import sqlite3
import unittest
from relay import latest, save


class Journal(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        save(self.db, 0, "Шаг 1")

    def test_resume(self):
        self.assertEqual(latest(self.db)["body"], "Шаг 1")

    def test_retry(self):
        self.assertEqual(save(self.db, 0, "Шаг 1"), 1)

    def test_stale(self):
        save(self.db, 1, "review")
        with self.assertRaisesRegex(ValueError, "Conflict"):
            save(self.db, 1, "publish")
        self.assertEqual(latest(self.db)["body"], "review")

    def test_blank(self):
        with self.assertRaises(ValueError):
            save(self.db, 1, " ")

    def test_old_damage(self):
        save(self.db, 1, "review")
        self.db.execute("UPDATE entries SET body='oops' WHERE rev=1")
        with self.assertRaisesRegex(ValueError, "Damaged"):
            latest(self.db)

    def test_gap(self):
        self.db.execute("UPDATE entries SET rev=2")
        with self.assertRaisesRegex(ValueError, "Damaged"):
            latest(self.db)
