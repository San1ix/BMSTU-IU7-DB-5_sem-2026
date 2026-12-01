import json
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from menu_queries import menu_item_row_t, menu_item_to_dict, suppliers_row_t, supplier_to_dict, deliveries_row_t, delivery_to_dict


menu_file = Path("data/menu.json")


def read_table_from_json(filename: str | Path) -> list[dict]:
    try:
        with Path(filename).open(encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_table(table: list[dict], filename: str | Path) -> None:
    output_file = Path(filename)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=output_file.parent) as directory:
        temp_file = Path(directory) / "table.tmp"
        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(table, file, ensure_ascii=False, indent=4)
        temp_file.replace(output_file)


def export_table_to_json(table: list, filename: str | Path, to_dict) -> int:
    items = []
    for row in table:
        items.append(to_dict(row))

    save_table(items, filename)
    return len(items)


def export_menu_to_json(menu: list[menu_item_row_t]) -> int:
    return export_table_to_json(menu, menu_file, menu_item_to_dict)


def update_menu_price(menu_item_id: int, price: Decimal) -> dict | None:
    menu = read_table_from_json(menu_file)

    for item in menu:
        if item["menu_item_id"] != menu_item_id:
            continue
        item["price"] = str(price)
        save_table(menu, menu_file)
        return item

    return None


def add_menu_item(item: dict) -> bool:
    menu = read_table_from_json(menu_file)

    for current_item in menu:
        if current_item["menu_item_id"] == item["menu_item_id"]:
            return False

    menu.append(item)
    save_table(menu, menu_file)
    return True


# для всех поставщиков, у которых есть заказы в linq to json инфа о самой дорогой доставке и самой дешевой
def export_suppliers_to_json(supps: list[suppliers_row_t]) -> int:
    return export_table_to_json(supps, "data/suppliers.json", supplier_to_dict)

def export_deliveries_to_json(dels: list[deliveries_row_t]) -> int:
    return export_table_to_json(dels, "data/deliveries.json", delivery_to_dict)


def find_the_cheapest_and_the_most_expensive_orders() -> list[dict]:
    suppliers = read_table_from_json("data/suppliers.json")
    deliveries = read_table_from_json("data/deliveries.json")

    result = []
    for supplier in suppliers:
        costs = [delivery["total_cost"] for delivery in deliveries if delivery["supplier_id"] == supplier["supplier_id"]and delivery["total_cost"] is not None]
        if not costs:
            continue

        cheapest = min(costs)
        most_expensive = max(costs)

        result.append({
            "supplier_id": supplier["supplier_id"]
            , "company_name": supplier["company_name"]
            , "min_delivery_cost": str(cheapest)
            , "max_delivery_cost": str(most_expensive)
        })

    return result

