from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.cart import Cart, CartItem


class CartRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_user(self, user_id: str) -> Cart | None:
        return self.db.scalar(
            select(Cart)
            .options(selectinload(Cart.items).selectinload(CartItem.product))
            .where(Cart.user_id == user_id)
        )

    def get_or_create(self, user_id: str) -> Cart:
        cart = self.get_by_user(user_id)
        if cart:
            return cart
        cart = Cart(user_id=user_id)
        self.db.add(cart)
        self.db.flush()
        return cart
