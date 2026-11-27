"""
1. фикстура для создлания стандартного товара
2. фикстура с разными вариантами названий
3. фикстура, которая будет создавать несколько объектов, добавлять в инвентори и возвращать на заполненный инвентарь

"""

import pytest
from .inventory_manager import Item, Inventory
from datetime import datetime, timedelta

@pytest.fixture
def sample_item():
    return Item(name="Apple", quantity=10, expiration_date="2025-01-01")

@pytest.fixture
def valid_names():
    return ["Apple", "Banana", "MILK 1L", "MU"]

@pytest.fixture
def inventory_with_items():
    items = [
        Item("Apple", 10),
        Item("APPLE JUICE", 3), # для задания 1
        Item("Banana", 5),
        Item("Milk", 2, "2025-12-31"),
    ]
    inv = Inventory(items)
    return inv

def test_item_init_valid():
    item = Item("Orange", 3, '2025-05-01')
    assert item.name == "Orange"
    assert item.quantity == 3
    assert item.expiration_date == "2025-05-01"

def test_item_init_no_expiration():
    item = Item("Orange", 3)
    assert item.expiration_date is None


@pytest.mark.parametrize("name", ["Apple", "Banana", "MILK 1L", "MU"])
def test_name_value_strip(name):
    item = Item(name, 1)
    assert item.name == name.strip()


@pytest.mark.parametrize("name", ["", "   ", 123, None, []])
def test_name_invalid(name):
    with pytest.raises(ValueError):
        Item(name, 1)


@pytest.mark.parametrize("qty", [0, 5, 100])
def test_quality_valid(qty):
    item = Item("Test", qty)
    assert item.quantity == qty


@pytest.mark.parametrize("qty", [-1, -123, 3.4, "10", None])
def test_quantity_invalid(qty):
    with pytest.raises(ValueError):
        Item("Test", qty)

def test_expiration_data_valid():
    item=Item("Test", 1, "2025-01-01")
    assert item.expiration_date == "2025-01-01"


@pytest.mark.parametrize("exp", ["01-01-2025", "сегодня","10", 123])
def test_expiration_data_invalid(exp):
    with pytest.raises(ValueError):
        Item("Test", 1, exp)


@pytest.mark.parametrize('exp_data, expected', [
    ((datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), True),
    (datetime.now().strftime('%Y-%m-%d'), False),
    ((datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'), False),
    (None, False),
])

def test_is_expired(exp_data, expected):
    item = Item("Tese", 1, exp_data)
    assert item.is_expired() == expected


@pytest.mark.parametrize("amount", [1, 5, 10])
def test_add_stock(sample_item, amount):
    old_qty = sample_item.quantity
    sample_item.add_stock(amount)
    assert sample_item.quantity == old_qty + amount


@pytest.mark.parametrize("amount", [0, -1, -5, 3.5, "10", None])
def test_add_stock_invalid(sample_item, amount):
    with pytest.raises((ValueError, TypeError)):
        sample_item.add_stock(amount)


@pytest.mark.parametrize("initial_qty, amount, expected_success, expected_final",
                         [
                             (10, 5, True, 5),
                             (10, 10, True, 0),
                             (10, 15, False, 10),
                         ])
def test_remove_stock(sample_item, initial_qty, amount,
                      expected_success, expected_final):
    sample_item.quantity = initial_qty
    result = sample_item.remove_stock(amount)
    assert result == expected_success
    assert sample_item.quantity == expected_final

def test_inventory_add_item():
    inv = Inventory()
    item = Item("Orange", 1)
    inv.add_item(item)
    assert len(inv.items) == 1
    assert inv.items[0] is item

def test_inventory_add_item_invalid():
    inv = Inventory()
    with pytest.raises(TypeError):
        inv.add_item("NotAnItem")


# для задания 1
@pytest.mark.parametrize("query, expected_count", [
    ("apple", 2),
    ("APPLE", 2),
    ("ApPlE jUiCe", 1),
    ("an", 1),
    ("ilk", 1),
    ("xyz", 0),
    ("", 0),
])

def test_inventory_search(inventory_with_items, query, expected_count):
    res = inventory_with_items.search(query)
    assert len(res) == expected_count

def test_inventory_total_quantity(inventory_with_items):
    total = inventory_with_items.total_quantity()
    assert total == 10 + 3 + 5 + 2

# для задания 1
def test_inventory_search_empty_inventory():
    inv = Inventory()
    assert inv.search("apple") == []
    assert inv.search("") == []

def test_inventory_total_quantity_empty():
    inv = Inventory()
    assert inv.total_quantity() == 0



# 2 задание
@pytest.fixture
def item_factory():
    def _make_item(name, quantity, expiration_date=None):
        return Item(name, quantity, expiration_date)
    return _make_item

# проверка корректности атрибутов
@pytest.mark.parametrize("name, quantity, expiration_date", [
    ("Apple", 10, "2025-12-31"),
    ("Milk", 2, None),
    ("Bread", 5, "2026-01-15"),
])
def test_item_factory_attributes(item_factory, name, quantity, expiration_date):
    item = item_factory(name, quantity, expiration_date)
    assert item.name == name
    assert item.quantity == quantity
    assert item.expiration_date == expiration_date

# создание новых объектов
def test_item_factory_creates_new_objects(item_factory):
    item1 = item_factory("Apple", 10, "2025-12-31")
    item2 = item_factory("Apple", 10, "2025-12-31")
    
    assert item1 is not item2

# использование фабрики для теста класса Item
def test_item_factory_add_stock(item_factory):
    item = item_factory("Orange", 5)
    item.add_stock(3)
    assert item.quantity == 8

def test_item_factory_is_expired(item_factory):
    item = item_factory("Old Milk", 1, "2020-01-01")
    assert item.is_expired() is True

    item2 = item_factory("Fresh Milk", 1, "2099-12-31")
    assert item2.is_expired() is False