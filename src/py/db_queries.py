from decimal import Decimal

from sqlalchemy import select, text

from database import session as session_factory
from menu_queries import deliveries_row_t, menu_item_row_t, suppliers_row_t
from models import Ingredient, MenuItem, Recipe


def load_menu() -> list[menu_item_row_t]:
    statement = text("SELECT * FROM public.menu_items")

    with session_factory() as db:
        rows = db.execute(statement).mappings()
        return [menu_item_row_t(**row) for row in rows]


def load_suppliers() -> list[suppliers_row_t]:
    statement = text("SELECT * FROM public.suppliers")

    with session_factory() as db:
        rows = db.execute(statement).mappings()
        return [suppliers_row_t(**row) for row in rows]


def load_deliveries() -> list[deliveries_row_t]:
    statement = text("SELECT * FROM public.deliveries")

    with session_factory() as db:
        rows = db.execute(statement).mappings()
        return [deliveries_row_t(**row) for row in rows]


def select_menu_items(max_price: Decimal | None = None, is_available: bool | None = None,) -> list[MenuItem]:
    statement = select(MenuItem)

    if max_price is not None:
        statement = statement.where(MenuItem.price <= max_price)
    if is_available is not None:
        statement = statement.where(MenuItem.is_available.is_(is_available))

    statement = statement.order_by(MenuItem.price.asc().nulls_last(), MenuItem.menu_item_id)

    with session_factory() as db:
        return list(db.scalars(statement))


def select_menu_item_ingredients(menu_item_id: int):
    statement = (
        select(
            MenuItem.name.label("menu_item_name")
            , Ingredient.ingredient_id
            , Ingredient.name.label("ingredient_name")
            , Ingredient.unit
            , Recipe.amount_needed
        )
        .select_from(MenuItem)
        .outerjoin(Recipe, MenuItem.menu_item_id == Recipe.menu_item_id)
        .outerjoin(Ingredient, Recipe.ingredient_id == Ingredient.ingredient_id)
        .where(MenuItem.menu_item_id == menu_item_id)
        .order_by(Ingredient.ingredient_id)
    )

    with session_factory() as db:
        return db.execute(statement).all()


def insert_menu_item(item: MenuItem) -> MenuItem:
    with session_factory() as db:
        db.add(item)
        db.commit()
        db.refresh(item)
        return item


def update_db_menu_item_price(menu_item_id: int, price: Decimal) -> MenuItem | None:
    with session_factory() as db:
        item = db.get(MenuItem, menu_item_id)
        if item is None:
            return None

        item.price = price
        db.commit()
        db.refresh(item)
        return item


def delete_menu_item(menu_item_id: int) -> bool:
    with session_factory() as db:
        item = db.get(MenuItem, menu_item_id)
        if item is None:
            return False

        db.delete(item)
        db.commit()
        return True


def call_delivery_report(shop_id: int):
    with session_factory() as db:
        db.execute(text("CALL public.get_delivery_report(:shop_id)"), {"shop_id": shop_id})
        return db.execute(text("FETCH ALL FROM delivery_report")).mappings().one()
