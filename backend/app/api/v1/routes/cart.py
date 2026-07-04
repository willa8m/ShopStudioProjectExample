from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession
from app.core.responses import envelope
from app.schemas.cart import CartItemRequest, CartMergeRequest, CartQuantityRequest
from app.services.cart import CartService
from app.services.serialization import cart_to_dict

router = APIRouter()


@router.get("")
def get_cart(db: DbSession, user: CurrentUser) -> dict:
    return envelope(cart_to_dict(CartService(db).get_cart(user.id)))


@router.post("/items")
def add_item(payload: CartItemRequest, db: DbSession, user: CurrentUser) -> dict:
    return envelope(cart_to_dict(CartService(db).add_item(user.id, payload)))


@router.patch("/items/{product_id}")
def update_item(
    product_id: str,
    payload: CartQuantityRequest,
    db: DbSession,
    user: CurrentUser,
) -> dict:
    return envelope(cart_to_dict(CartService(db).update_item(user.id, product_id, payload.quantity)))


@router.delete("/items/{product_id}")
def delete_item(product_id: str, db: DbSession, user: CurrentUser) -> dict:
    return envelope(cart_to_dict(CartService(db).delete_item(user.id, product_id)))


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(db: DbSession, user: CurrentUser) -> None:
    CartService(db).clear(user.id)


@router.post("/merge")
def merge_cart(payload: CartMergeRequest, db: DbSession, user: CurrentUser) -> dict:
    return envelope(cart_to_dict(CartService(db).merge(user.id, payload)))
