from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import Category, Size


class SortOption(StrEnum):
    NIEUWSTE = "nieuwste"
    PRIJS_LAAG = "prijs_laag"
    PRIJS_HOOG = "prijs_hoog"
    STAAT = "staat"


class ProductImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    url: str
    position: int


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    material: str | None
    price: Decimal
    size: Size
    condition: int
    category: Category
    created_at: datetime
    is_new: bool
    main_image: str | None
    images: list[ProductImageRead]


class ProductFilter(BaseModel):
    category: Category | None = None
    min_condition: int | None = Field(default=None, ge=1, le=5)
    price_min: Decimal | None = Field(default=None, ge=0)
    price_max: Decimal | None = Field(default=None, ge=0)
    size: Size | None = None
    sort: SortOption = SortOption.NIEUWSTE
    page: int = Field(default=1, ge=1)

    @property
    def is_active(self) -> bool:
        return any(
            value is not None
            for value in (
                self.category,
                self.min_condition,
                self.price_min,
                self.price_max,
                self.size,
            )
        )


class ProductPage(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    pages: int
    page_size: int

class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    category: Category
    size: Size
    condition: int = Field(ge=1, le=5)
    price: Decimal = Field(gt=0, le=10000, decimal_places=2)
    material: str | None = Field(default=None, max_length=120)
    description: str = Field(default="", max_length=2000)

    @field_validator("name", "description", mode="before")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("material", mode="before")
    @classmethod
    def empty_material_is_none(cls, value: str | None) -> str | None:
        if isinstance(value, str):
            value = value.strip()
        return value or None

    @field_validator("price", mode="before")
    @classmethod
    def accept_comma(cls, value):
        if isinstance(value, str):
            return value.strip().replace(",", ".")
        return value
