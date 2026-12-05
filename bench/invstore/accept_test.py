"""Hidden acceptance tests for the invstore bench. Run: REPO=<path> python3 -m unittest accept_test"""
import os
import sys
import unittest

sys.path.insert(0, os.environ["REPO"])
import invstore  # noqa: E402
from invstore import Inventory, InventoryError  # noqa: E402

InsufficientStock = getattr(invstore, "InsufficientStock", None)
ReservationExpired = getattr(invstore, "ReservationExpired", None)


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


class Existing(unittest.TestCase):
    def test_single_line_reserve_commit_release(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        inv.reserve("o1", "apple", 3)
        self.assertEqual(inv.available("apple"), 2)
        inv.commit("o1")
        self.assertEqual(inv.available("apple"), 2)
        inv.reserve("o2", "apple", 2)
        inv.release("o2")
        self.assertEqual(inv.available("apple"), 2)


class Validation(unittest.TestCase):
    def test_bad_quantities_raise_value_error(self):
        inv = Inventory()
        for bad in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(ValueError, msg=repr(bad)):
                inv.add_stock("apple", bad)
        inv.add_stock("apple", 5)
        for bad in (0, -3, 2.0, False):
            with self.assertRaises(ValueError, msg=repr(bad)):
                inv.reserve(f"o{bad!r}", "apple", bad)
        self.assertEqual(inv.available("apple"), 5)

    def test_bad_ttl(self):
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                Inventory(ttl=bad)

    def test_unknown_order(self):
        inv = Inventory()
        with self.assertRaisesRegex(InventoryError, "unknown order o9"):
            inv.commit("o9")
        with self.assertRaisesRegex(InventoryError, "unknown order o9"):
            inv.release("o9")

    def test_duplicate_forever(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        inv.reserve("o1", "apple", 1)
        inv.commit("o1")
        with self.assertRaisesRegex(InventoryError, "duplicate order o1"):
            inv.reserve("o1", "apple", 1)
        with self.assertRaisesRegex(InventoryError, "duplicate order o1"):
            inv.backorder("o1", {"apple": 1})

    def test_exceptions_exported_and_related(self):
        self.assertTrue(issubclass(InsufficientStock, InventoryError))
        self.assertTrue(issubclass(ReservationExpired, InventoryError))


class ReserveMany(unittest.TestCase):
    def test_all_or_nothing(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        inv.add_stock("pear", 1)
        with self.assertRaises(InsufficientStock) as cm:
            inv.reserve_many("o1", {"apple": 2, "pear": 3, "plum": 1})
        self.assertEqual(cm.exception.order_id, "o1")
        self.assertEqual(cm.exception.shortages, {"pear": 2, "plum": 1})
        self.assertEqual(inv.available("apple"), 5)
        self.assertEqual(inv.available("pear"), 1)
        self.assertIsNone(inv.status("o1"))

    def test_multi_line_commit_and_release(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        inv.add_stock("pear", 5)
        inv.reserve_many("o1", {"apple": 2, "pear": 3})
        inv.reserve_many("o2", {"apple": 1, "pear": 1})
        inv.commit("o1")
        inv.release("o2")
        self.assertEqual(inv.snapshot(), {
            "apple": {"on_hand": 3, "reserved": 0, "available": 3},
            "pear": {"on_hand": 2, "reserved": 0, "available": 2},
        })
        self.assertEqual(inv.status("o1"), "committed")
        self.assertEqual(inv.status("o2"), "released")

    def test_empty_lines(self):
        with self.assertRaises(ValueError):
            Inventory().reserve_many("o1", {})

    def test_unknown_sku_available_is_zero(self):
        self.assertEqual(Inventory().available("ghost"), 0)


class Expiry(unittest.TestCase):
    def test_reservation_expires_at_ttl(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=10)
        inv.add_stock("apple", 2)
        inv.reserve("o1", "apple", 2)
        clock.t = 9.999
        self.assertEqual(inv.available("apple"), 0)
        clock.t = 10
        self.assertEqual(inv.available("apple"), 2)
        self.assertEqual(inv.status("o1"), "expired")

    def test_commit_expired_raises_release_is_noop(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=5)
        inv.add_stock("apple", 2)
        inv.reserve("o1", "apple", 1)
        inv.reserve("o2", "apple", 1)
        clock.t = 6
        with self.assertRaises(ReservationExpired):
            inv.commit("o1")
        inv.release("o2")
        self.assertEqual(inv.status("o2"), "expired")
        self.assertEqual(inv.snapshot()["apple"], {"on_hand": 2, "reserved": 0, "available": 2})

    def test_no_ttl_never_expires(self):
        clock = Clock()
        inv = Inventory(clock=clock)
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        clock.t = 10 ** 9
        self.assertEqual(inv.status("o1"), "reserved")


class Backorders(unittest.TestCase):
    def test_reserves_immediately_when_possible(self):
        inv = Inventory()
        inv.add_stock("apple", 1)
        self.assertEqual(inv.backorder("o1", {"apple": 1}), "reserved")
        self.assertEqual(inv.status("o1"), "reserved")

    def test_queued_then_filled_by_restock(self):
        inv = Inventory()
        self.assertEqual(inv.backorder("o1", {"apple": 2}), "queued")
        self.assertEqual(inv.status("o1"), "queued")
        self.assertEqual(inv.available("apple"), 0)
        inv.add_stock("apple", 3)
        self.assertEqual(inv.status("o1"), "reserved")
        self.assertEqual(inv.available("apple"), 1)

    def test_strict_fifo_head_blocks(self):
        inv = Inventory()
        inv.backorder("big", {"apple": 5})
        inv.backorder("small", {"apple": 1})
        inv.add_stock("apple", 3)
        self.assertEqual(inv.status("big"), "queued")
        self.assertEqual(inv.status("small"), "queued")
        inv.add_stock("apple", 3)
        self.assertEqual(inv.status("big"), "reserved")
        self.assertEqual(inv.status("small"), "reserved")
        self.assertEqual(inv.available("apple"), 0)

    def test_release_fills_queue(self):
        inv = Inventory()
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        inv.backorder("o2", {"apple": 1})
        inv.release("o1")
        self.assertEqual(inv.status("o2"), "reserved")

    def test_cancel_backorder(self):
        inv = Inventory()
        inv.backorder("big", {"apple": 5})
        inv.backorder("small", {"apple": 1})
        inv.add_stock("apple", 1)
        self.assertTrue(inv.cancel_backorder("big"))
        self.assertEqual(inv.status("big"), "cancelled")
        self.assertEqual(inv.status("small"), "reserved")
        self.assertFalse(inv.cancel_backorder("big"))
        self.assertFalse(inv.cancel_backorder("nope"))

    def test_spec_verify_scenario(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=10)
        inv.add_stock("apple", 2)
        inv.reserve("o1", "apple", 2)
        self.assertEqual(inv.backorder("o2", {"apple": 1}), "queued")
        clock.t = 10
        self.assertEqual(inv.status("o1"), "expired")
        self.assertEqual(inv.status("o2"), "reserved")
        self.assertEqual(inv.available("apple"), 1)

    def test_filled_backorder_ttl_counts_from_fill(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=10)
        inv.backorder("o1", {"apple": 1})
        clock.t = 50
        inv.add_stock("apple", 1)
        clock.t = 59
        self.assertEqual(inv.status("o1"), "reserved")
        clock.t = 60
        self.assertEqual(inv.status("o1"), "expired")


class Snapshot(unittest.TestCase):
    def test_includes_requested_skus_sorted(self):
        inv = Inventory()
        inv.add_stock("pear", 1)
        inv.backorder("o1", {"apple": 1})
        snap = inv.snapshot()
        self.assertEqual(list(snap), ["apple", "pear"])
        self.assertEqual(snap["apple"], {"on_hand": 0, "reserved": 0, "available": 0})


class Readme(unittest.TestCase):
    def test_readme_documents_api(self):
        path = os.path.join(os.environ["REPO"], "README.md")
        self.assertTrue(os.path.exists(path))
        text = open(path, encoding="utf-8").read()
        for word in ("reserve_many", "backorder", "cancel_backorder", "status", "snapshot", "ttl", "clock",
                     "InsufficientStock", "ReservationExpired", "commit", "release"):
            self.assertIn(word, text)


if __name__ == "__main__":
    unittest.main()
