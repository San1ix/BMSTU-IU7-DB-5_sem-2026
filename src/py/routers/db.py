from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy.exc import IntegrityError

from db_queries import (
    call_delivery_report,
    delete_menu_item,
    insert_menu_item,
    select_menu_item_ingredients,
    select_menu_items,
    update_db_menu_item_price,
)
from models import MenuItem
from schemas import DbMenuItemCreate, MenuPriceUpdate


router = APIRouter(prefix="/api/db", tags=["База данных"])


def db_menu_item_to_dict(item: MenuItem) -> dict[str, int | str | bool | None]:
    return {
        "menu_item_id": item.menu_item_id
        , "name": item.name
        , "price": str(item.price) if item.price is not None else None
        , "is_available": item.is_available
    }


@router.get("/menu/items")
def read_db_menu_items(max_price: Decimal | None = Query(default=None, ge=0), is_available: bool | None = None,):
    items = select_menu_items(max_price, is_available)
    result = []

    for item in items:
        result.append(db_menu_item_to_dict(item))

    return result


@router.get("/menu/items/{menu_item_id}/ingredients")
def read_db_menu_item_ingredients(menu_item_id: int):
    rows = select_menu_item_ingredients(menu_item_id)
    if not rows:
        raise HTTPException(status_code=404, detail="Позиция в меню не найдена")

    ingredients = []
    for row in rows:
        if row.ingredient_id is None:
            continue
        ingredients.append({
            "ingredient_id": row.ingredient_id
            , "name": row.ingredient_name
            , "unit": row.unit
            , "amount_needed": str(row.amount_needed) if row.amount_needed is not None else None
        })

    return {"menu_item_id": menu_item_id, "name": rows[0].menu_item_name, "ingredients": ingredients}


@router.post("/menu/items", status_code=201)
def create_db_menu_item(data: DbMenuItemCreate):
    try:
        item = insert_menu_item(MenuItem(**data.model_dump()))
    except IntegrityError as error:
        raise HTTPException(status_code=409, detail="Позиция нарушает ограничения таблицы меню") from error
    return {"menu_item_id": item.menu_item_id}


@router.patch("/menu/items/{menu_item_id}")
def change_db_menu_item_price(menu_item_id: int, update: MenuPriceUpdate):
    item = update_db_menu_item_price(menu_item_id, update.price)
    if item is None:
        raise HTTPException(status_code=404, detail="Позиция в меню не найдена")
    return db_menu_item_to_dict(item)


@router.delete("/menu/items/{menu_item_id}", status_code=204)
def remove_db_menu_item(menu_item_id: int):
    try:
        deleted = delete_menu_item(menu_item_id)
    except IntegrityError as error:
        raise HTTPException(status_code=409, detail="У позиции есть связанные записи") from error
    if not deleted:
        raise HTTPException(status_code=404, detail="Позиция в меню не найдена")
    return Response(status_code=204)


@router.get("/shops/{shop_id}/delivery-report")
def read_delivery_report(shop_id: int):
    report = call_delivery_report(shop_id)
    return {
        "shop_id": shop_id
        , "delivery_count": report["delivery_count"]
        , "total_cost": str(report["total_cost"])
    }
