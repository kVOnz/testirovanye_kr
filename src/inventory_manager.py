from datetime import datetime


class Item:
    def __init__(self, name, quantity=0, expiration_date=None):
        self.name = name
        self.quantity = quantity
        self.expiration_date = expiration_date

    # --- name ---
    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Invalid item name")
        self._name = value.strip()

    # --- quantity ---
    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Quantity must be a non-negative integer")
        self._quantity = value

    # --- expiration_date ---
    @property
    def expiration_date(self):
        return self._expiration_date

    @expiration_date.setter
    def expiration_date(self, value):
        if value is None:
            self._expiration_date = None
            return

        if not isinstance(value, str):
            raise ValueError("Invalid expiration date format")

        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Invalid expiration date format")

        self._expiration_date = value

    # --- поведение ---
    def is_expired(self):
        if not self.expiration_date:
            return False

        today = datetime.now().date()
        exp = datetime.strptime(self.expiration_date, "%Y-%m-%d").date()
        return exp < today

    def add_stock(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self.quantity += amount

    def remove_stock(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self.quantity:
            return False
        self.quantity -= amount
        return True


class Inventory:
    """Коллекция товаров и операции над ней."""

    def __init__(self, items=None):
        self._items = list(items) if items else []

    @property
    def items(self):
        return list(self._items)

    def add_item(self, item):
        if not isinstance(item, Item):
            raise TypeError("Can only add Item objects")
        self._items.append(item)

    def search(self, query):
        if not query:
            return []
        query = query.lower()
        return [it for it in self._items if query in it.name.lower()]

    def total_quantity(self):
        return sum(item.quantity for item in self._items)
