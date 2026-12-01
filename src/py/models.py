from decimal import Decimal

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class MenuItem(Base):
    __tablename__ = "menu_items"
    __table_args__ = {"schema": "public"}

    menu_item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category: Mapped[str | None] = mapped_column(String(50))
    name: Mapped[str | None] = mapped_column(String(100))
    unit: Mapped[str | None] = mapped_column(String(20))
    portion_size: Mapped[int | None] = mapped_column(Integer)
    price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    is_available: Mapped[bool] = mapped_column(Boolean)


class Ingredient(Base):
    __tablename__ = "ingredients"
    __table_args__ = {"schema": "public"}

    ingredient_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category: Mapped[str | None] = mapped_column(String(50))
    name: Mapped[str | None] = mapped_column(String(100))
    unit: Mapped[str | None] = mapped_column(String(20))
    shelf_life_days: Mapped[int | None] = mapped_column(Integer)
    storage_condition: Mapped[str | None] = mapped_column(String(100))
    min_stock_level: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    cost_per_unit: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))


class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = {"schema": "public"}

    menu_item_id: Mapped[int] = mapped_column(ForeignKey("public.menu_items.menu_item_id"), primary_key=True)
    ingredient_id: Mapped[int] = mapped_column(ForeignKey("public.ingredients.ingredient_id"), primary_key=True)
    amount_needed: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
