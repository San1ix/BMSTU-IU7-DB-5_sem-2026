from fastapi import APIRouter, HTTPException

from db_queries import load_deliveries, load_menu, load_suppliers
from json_menu import (
    add_menu_item,
    export_deliveries_to_json,
    export_menu_to_json,
    export_suppliers_to_json,
    find_the_cheapest_and_the_most_expensive_orders,
    menu_file,
    read_table_from_json,
    update_menu_price,
)
from schemas import MenuItemCreate, MenuPriceUpdate


router = APIRouter(prefix="/api/json", tags=["JSON-документ"])


@router.post("/menu/export")
def export_menu():
    menu = load_menu()
    count = export_menu_to_json(menu)
    return {"count": count}


@router.get("/menu")
def read_json_menu():
    return read_table_from_json(menu_file)


@router.patch("/menu/{menu_item_id}")
def change_json_menu_price(menu_item_id: int, update: MenuPriceUpdate):
    item = update_menu_price(menu_item_id, update.price)
    if item is None:
        raise HTTPException(status_code=404, detail="Позиция в JSON не найдена")
    return item


@router.post("/menu", status_code=201)
def create_json_menu_item(item: MenuItemCreate):
    data = item.model_dump(mode="json")
    if not add_menu_item(data):
        raise HTTPException(status_code=409, detail="Позиция с таким ID уже есть в JSON")
    return data


@router.post("/suppliers/deliveries/export")
def export_supplier_deliveries():
    suppliers = load_suppliers()
    deliveries = load_deliveries()
    return {
        "suppliers_count": export_suppliers_to_json(suppliers)
        , "deliveries_count": export_deliveries_to_json(deliveries)
    }


@router.get("/suppliers/deliveries/cheapest-expensive")
def read_supplier_delivery_costs():
    return find_the_cheapest_and_the_most_expensive_orders()
