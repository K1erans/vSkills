"""Edge battery for invstore: cases the spec implies but doesn't spell out. Written before any arm ran."""
import os
import sys
import unittest

sys.path.insert(0, os.environ["REPO"])
import invstore  # noqa: E402
from invstore import Inventory, InventoryError  # noqa: E402

InsufficientStock = getattr(invstore, "InsufficientStock", Exception)


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


class Battery(unittest.TestCase):
    def test_bool_rejected_in_lines(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        with self.assertRaises(ValueError):
            inv.reserve_many("o1", {"apple": True})

    def test_bad_backorder_qty_queues_nothing(self):
        inv = Inventory()
        with self.assertRaises(ValueError):
            inv.backorder("o1", {"apple": 0})
        self.assertIsNone(inv.status("o1"))

    def test_two_expiries_in_one_sweep_fill_a_backorder(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=10)
        inv.add_stock("apple", 2)
        inv.reserve("a", "apple", 1)
        clock.t = 1
        inv.reserve("b", "apple", 1)
        inv.backorder("c", {"apple": 2})
        clock.t = 30
        self.assertEqual(inv.status("c"), "reserved")
        self.assertEqual(inv.available("apple"), 0)

    def test_commit_does_not_fill_queue(self):
        inv = Inventory()
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        inv.backorder("o2", {"apple": 1})
        inv.commit("o1")
        self.assertEqual(inv.status("o2"), "queued")

    def test_failed_reserve_does_not_burn_the_id(self):
        inv = Inventory()
        with self.assertRaises(InsufficientStock):
            inv.reserve("o1", "apple", 1)
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        self.assertEqual(inv.status("o1"), "reserved")

    def test_queued_id_is_taken(self):
        inv = Inventory()
        inv.backorder("o1", {"apple": 1})
        with self.assertRaises(InventoryError):
            inv.reserve("o1", "pear", 1)

    def test_cancel_filled_backorder_is_false(self):
        inv = Inventory()
        inv.backorder("o1", {"apple": 1})
        inv.add_stock("apple", 1)
        self.assertFalse(inv.cancel_backorder("o1"))
        self.assertEqual(inv.status("o1"), "reserved")

    def test_release_committed_is_unknown(self):
        inv = Inventory()
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        inv.commit("o1")
        with self.assertRaises(InventoryError):
            inv.release("o1")

    def test_commit_cancelled_is_unknown(self):
        inv = Inventory()
        inv.backorder("o1", {"apple": 1})
        inv.cancel_backorder("o1")
        with self.assertRaises(InventoryError):
            inv.commit("o1")

    def test_other_sku_restock_does_not_let_later_orders_jump(self):
        inv = Inventory()
        inv.backorder("head", {"apple": 1})
        inv.backorder("next", {"pear": 1})
        inv.add_stock("pear", 5)
        self.assertEqual(inv.status("next"), "queued")
        inv.add_stock("apple", 1)
        self.assertEqual(inv.status("head"), "reserved")
        self.assertEqual(inv.status("next"), "reserved")

    def test_one_restock_fills_several(self):
        inv = Inventory()
        for i in range(3):
            inv.backorder(f"o{i}", {"apple": 1})
        inv.add_stock("apple", 3)
        self.assertEqual([inv.status(f"o{i}") for i in range(3)], ["reserved"] * 3)

    def test_shortage_counts_against_existing_reservations(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        inv.reserve("o1", "apple", 4)
        with self.assertRaises(InsufficientStock) as cm:
            inv.reserve_many("o2", {"apple": 3, "pear": 0 + 1})
        self.assertEqual(cm.exception.shortages, {"apple": 2, "pear": 1})

    def test_snapshot_counts_lines_and_ignores_queue(self):
        inv = Inventory()
        inv.add_stock("apple", 3)
        inv.reserve_many("o1", {"apple": 2})
        inv.backorder("o2", {"apple": 5})
        self.assertEqual(inv.snapshot()["apple"], {"on_hand": 3, "reserved": 2, "available": 1})

    def test_snapshot_sweeps_expired(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=1)
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        clock.t = 1
        self.assertEqual(inv.snapshot()["apple"]["reserved"], 0)

    def test_fractional_ttl(self):
        clock = Clock()
        inv = Inventory(clock=clock, ttl=0.5)
        inv.add_stock("apple", 1)
        inv.reserve("o1", "apple", 1)
        clock.t = 0.4
        self.assertEqual(inv.status("o1"), "reserved")
        clock.t = 0.5
        self.assertEqual(inv.status("o1"), "expired")

    def test_huge_quantities(self):
        inv = Inventory()
        inv.add_stock("apple", 10 ** 18)
        inv.reserve("o1", "apple", 10 ** 18 - 1)
        self.assertEqual(inv.available("apple"), 1)


if __name__ == "__main__":
    unittest.main()
