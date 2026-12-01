from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Query

from db_queries import load_menu
from menu_queries import (
    calculate_prices_per_100_ml,
    find_affordable_items,
    find_menu_size_variants,
    group_menu_by_category,
    menu_item_to_dict,
    sort_menu_by_price,
)

router = APIRouter(prefix="/api/menu", tags=["Коллекция объектов"])


@router.get("/items")
def read_menu_items(max_price: Decimal | None = Query(default=None, ge=0), is_available: bool | None = None,):
    menu = load_menu()

    items = find_affordable_items(menu, max_price, is_available,)

    return [{
        "menu_item_id": item_id
        , "name": name
        , "price": str(price) if price is not None else None
        , "is_available": is_available}
        for item_id, name, price, is_available in items]


@router.get("/items/by-price")
def read_menu_items_by_price(sort_order: Literal["1", "-1"] = "1", is_available: bool | None = None,):
    menu = load_menu()

    items = sort_menu_by_price(menu, int(sort_order), is_available)

    return [{
        "menu_item_id": item_id
        , "name": name
        , "price": str(price)
        , "is_available": is_available}
        for item_id, name, price, is_available in items]


@router.get("/categories")
def read_menu_categories():
    menu = load_menu()

    groups = group_menu_by_category(menu)
    result = []

    for category, count, items in groups:
        category_items = []
        for item in items:
            category_items.append(menu_item_to_dict(item))

        result.append({
            "category": category
            , "count": count
            , "items": category_items})

    return result


@router.get("/items/price-per-100-ml")
def read_menu_prices_per_100_ml():
    menu = load_menu()

    items = calculate_prices_per_100_ml(menu)
    result = []

    for item_id, name, portion_size, price, price_per_100_ml in items:
        result.append({
            "menu_item_id": item_id
            , "name": name
            , "portion_size": portion_size
            , "price": str(price)
            , "price_per_100_ml": str(price_per_100_ml)
        })

    return result


@router.get("/items/size-variants")
def read_menu_size_variants():
    menu = load_menu()
    groups = find_menu_size_variants(menu)
    result = []

    for name, unit, category, items in groups:
        portion_variants = []
        for item in items:
            portion_variants.append({
                "menu_item_id": item.menu_item_id
                , "portion_size": item.portion_size
                , "price": str(item.price) if item.price is not None else None
                , "is_available": item.is_available
            })

        result.append({
            "name": name
            , "unit": unit
            , "category": category
            , "portion_variants": portion_variants
        })

    return result
