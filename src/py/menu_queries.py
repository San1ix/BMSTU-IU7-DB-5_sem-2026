from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from itertools import combinations


@dataclass
class menu_item_row_t:
    menu_item_id: int
    category: str | None
    name: str | None
    unit: str | None
    portion_size: int | None
    price: Decimal | None
    is_available: bool | None

#supplier_id SERIAL,
# company_name VARCHAR(100),
# contact_phone VARCHAR(20),
# delivery_days INT,
# min_order_price NUMERIC(10, 2),
# rating NUMERIC(3, 2
@dataclass
class suppliers_row_t:
    supplier_id: int
    company_name: str | None
    contact_phone: str | None
    delivery_days: int | None
    min_order_price: Decimal | None
    rating: Decimal | None

#delivery_id SERIAL,
# shop_id INT,
# supplier_id INT,
# ingredient_id INT,
# delivery_day DATE,
# quantity NUMERIC(10, 2),
# total_cost NUMERIC(10, 2)
@dataclass
class deliveries_row_t:
    delivery_id: int
    shop_id: int | None
    supplier_id: int | None
    ingredient_id: int | None
    delivery_day: date | None
    quantity: Decimal | None
    total_cost: Decimal | None

def menu_item_to_dict(item: menu_item_row_t) -> dict[str, int | str | bool | None]:
    return {
        "menu_item_id": item.menu_item_id,
        "category": item.category,
        "name": item.name,
        "unit": item.unit,
        "portion_size": item.portion_size,
        "price": str(item.price) if item.price is not None else None,
        "is_available": item.is_available,
    }

def supplier_to_dict(item: suppliers_row_t) -> dict[str, int | str | bool | None]:
    return {
        "supplier_id": item.supplier_id,
        "company_name": item.company_name,
        "contact_phone": item.contact_phone,
        "delivery_days": item.delivery_days,
        "min_order_price": str(item.min_order_price) if item.min_order_price is not None else None,
        "rating": str(item.rating) if item.rating is not None else None,
    }

def delivery_to_dict(item: deliveries_row_t) -> dict[str, int | str | bool | None]:
    return {
        "delivery_id": item.delivery_id,
        "shop_id": item.shop_id,
        "supplier_id": item.supplier_id,
        "ingredient_id": item.ingredient_id,
        "delivery_day": str(item.delivery_day) if item.delivery_day is not None else None,
        "quantity": str(item.quantity) if item.quantity is not None else None,
        "total_cost": str(item.total_cost) if item.total_cost is not None else None,
    }

def find_affordable_items(menu: list[menu_item_row_t], max_price: Decimal | None = None, is_available: bool | None = None,) -> list[tuple[int, str | None, Decimal | None, bool | None]]:
    filtered_menu = []

    for item in menu:
        if is_available is not None and item.is_available != is_available:
            continue

        if max_price is not None and (item.price is None or item.price > max_price):
            continue

        filtered_menu.append((item.menu_item_id, item.name, item.price, item.is_available))

    filtered_menu.sort(key=lambda row: (row[2] is None, row[2] or Decimal(0), row[0]))

    return filtered_menu


def sort_menu_by_price(menu: list[menu_item_row_t], sort_order: int = 1, is_available: bool | None = None,) -> list[tuple[int, str | None, Decimal, bool | None]]:
    priced_irems = []

    for item in menu:
        if is_available is not None and item.is_available != is_available:
            continue

        if item.price is None:
            continue

        priced_irems.append((item.menu_item_id, item.name, item.price, item.is_available))

    priced_irems.sort(key=lambda row: (row[2] * sort_order, row[0]))
    return priced_irems


def group_menu_by_category(menu: list[menu_item_row_t],) -> list[tuple[str | None, int, list[menu_item_row_t]]]:
    groups: dict[str | None, list[menu_item_row_t]] = {}

    for item in menu:
        if item.category not in groups:
            groups[item.category] = []
        groups[item.category].append(item)

    result = []
    for category, items in groups.items():
        result.append((category, len(items), items))

    return result


def calculate_prices_per_100_ml(menu: list[menu_item_row_t],) -> list[tuple[int, str | None, int, Decimal, Decimal]]:
    prices = []

    for item in menu:
        if item.unit != "мл" or item.price is None:
            continue
        if item.portion_size is None or item.portion_size <= 0:
            continue

        price_per_100_ml = item.price * 100 / item.portion_size
        price_per_100_ml = round(price_per_100_ml, 2)
        prices.append((item.menu_item_id, item.name, item.portion_size, item.price, price_per_100_ml))

    return prices


def find_menu_size_variants(menu: list[menu_item_row_t],) -> list[tuple[str, str, str | None, list[menu_item_row_t]]]:
    groups: dict[tuple[str, str, str | None], dict[int, menu_item_row_t]] = {}

    for first, second in combinations(menu, 2):
        if first.name is None or first.unit is None:
            continue
        if first.name != second.name or first.unit != second.unit:
            continue
        if first.category != second.category:
            continue
        if first.portion_size is None or second.portion_size is None:
            continue
        if first.portion_size == second.portion_size:
            continue

        key = (first.name, first.unit, first.category)
        if key not in groups:
            groups[key] = {}

        groups[key][first.menu_item_id] = first
        groups[key][second.menu_item_id] = second

    result = []
    for (name, unit, category), items in groups.items():
        result.append((name, unit, category, list(items.values())))

    return result
