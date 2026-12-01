from decimal import Decimal

from pydantic import BaseModel, Field


class MenuPriceUpdate(BaseModel):
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class MenuItemCreate(BaseModel):
    menu_item_id: int = Field(gt=0)
    category: str | None = None
    name: str
    unit: str | None = None
    portion_size: int | None = Field(default=None, gt=0)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    is_available: bool


class DbMenuItemCreate(BaseModel):
    category: str | None = Field(default=None, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    unit: str | None = Field(default=None, max_length=20)
    portion_size: int | None = Field(default=None, gt=0)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    is_available: bool
