from datetime import datetime

from pydantic import Field

from app.models.enums import ProductStatus
from app.schemas.common import ApiModel


class CategoryRead(ApiModel):
    id: str
    name: str
    slug: str


class ProductRead(ApiModel):
    id: str
    title: str
    slug: str
    description: str
    category: str
    price: int
    currency: str
    stock: int
    status: ProductStatus
    cover_image_url: str
    gallery: list[str]
    created_by: str
    created_at: datetime
    updated_at: datetime


class ProductCreate(ApiModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=10, max_length=5000)
    category: str = Field(min_length=2, max_length=80)
    price: int = Field(ge=0)
    currency: str = Field(default="RUB", pattern="^RUB$")
    stock: int = Field(ge=0)
    status: ProductStatus = ProductStatus.ACTIVE
    cover_image_url: str = Field(default="", max_length=1000)
    gallery: list[str] = Field(default_factory=list)


class ProductUpdate(ApiModel):
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    price: int | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, pattern="^RUB$")
    stock: int | None = Field(default=None, ge=0)
    status: ProductStatus | None = None
    cover_image_url: str | None = Field(default=None, max_length=1000)
    gallery: list[str] | None = None
