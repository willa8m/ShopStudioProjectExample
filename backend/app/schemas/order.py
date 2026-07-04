from datetime import datetime

from pydantic import Field

from app.models.enums import OrderStatus
from app.schemas.common import ApiModel


class OrderItemRead(ApiModel):
    product_id: str
    title: str
    price: int
    quantity: int
    subtotal: int


class OrderRead(ApiModel):
    id: str
    user_id: str
    status: OrderStatus
    items: list[OrderItemRead]
    total_price: int
    created_at: datetime


class OrderCreate(ApiModel):
    comment: str = Field(default="", max_length=1000)


class Recipient(ApiModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(min_length=5, max_length=40)


class DeliveryAddress(ApiModel):
    city: str = Field(min_length=2, max_length=120)
    line1: str = Field(min_length=3, max_length=240)
    postal_code: str = Field(min_length=3, max_length=20)


class CheckoutRequest(ApiModel):
    comment: str = Field(default="", max_length=1000)
    delivery_method: str = Field(default="courier", max_length=40)
    recipient: Recipient
    address: DeliveryAddress


class CheckoutResponse(ApiModel):
    order: dict
    jobs: list[str]
