"""Stock levels and single-line order reservations."""


class InventoryError(Exception):
    pass


class Inventory:
    def __init__(self):
        self._on_hand = {}
        self._reserved = {}

    def add_stock(self, sku, qty):
        self._on_hand[sku] = self._on_hand.get(sku, 0) + qty

    def available(self, sku):
        held = sum(q for s, q in self._reserved.values() if s == sku)
        return self._on_hand.get(sku, 0) - held

    def reserve(self, order_id, sku, qty):
        if order_id in self._reserved:
            raise InventoryError(f"duplicate order {order_id}")
        if self.available(sku) < qty:
            raise InventoryError(f"insufficient stock for {sku}")
        self._reserved[order_id] = (sku, qty)

    def release(self, order_id):
        self._reserved.pop(order_id, None)

    def commit(self, order_id):
        sku, qty = self._reserved.pop(order_id)
        self._on_hand[sku] -= qty
