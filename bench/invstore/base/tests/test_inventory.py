import unittest

from invstore import Inventory, InventoryError


class InventoryTest(unittest.TestCase):
    def test_reserve_and_commit(self):
        inv = Inventory()
        inv.add_stock("apple", 5)
        inv.reserve("o1", "apple", 3)
        self.assertEqual(inv.available("apple"), 2)
        inv.commit("o1")
        self.assertEqual(inv.available("apple"), 2)

    def test_insufficient_stock(self):
        inv = Inventory()
        inv.add_stock("apple", 1)
        with self.assertRaises(InventoryError):
            inv.reserve("o1", "apple", 2)

    def test_release_returns_stock(self):
        inv = Inventory()
        inv.add_stock("apple", 2)
        inv.reserve("o1", "apple", 2)
        inv.release("o1")
        self.assertEqual(inv.available("apple"), 2)


if __name__ == "__main__":
    unittest.main()
