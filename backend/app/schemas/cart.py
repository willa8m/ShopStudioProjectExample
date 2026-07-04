from datetime import datetime

from pydantic import Field

from app.schemas.common import ApiModel


class CartItemRead(ApiModel):
    product_id: str
    quantity: int
    price: int
    subtotal: int
    title: str | None = None
    image: str | None = None


class CartRead(ApiModel):
    id: str
    user_id: str
    items: list[CartItemRead]
    total_items: int
    total_price: int
    updated_at: datetime


class CartItemRequest(ApiModel):
    product_id: str
    quantity: int = Field(ge=1)


class CartQuantityRequest(ApiModel):
    quantity: int = Field(ge=1)


class CartMergeRequest(ApiModel):
    items: list[CartItemRequest] = Field(default_factory=list, max_length=100)
