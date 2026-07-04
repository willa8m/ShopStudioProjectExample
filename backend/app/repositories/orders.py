from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.enums import UserRole
from app.models.order import Order, OrderItem
from app.models.user import User


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, order: Order) -> Order:
        self.db.add(order)
        return order

    def list_for_user(self, user: User) -> list[Order]:
        query = select(Order).options(selectinload(Order.items)).order_by(Order.created_at.desc())
        if user.role != UserRole.ADMIN:
            query = query.where(Order.user_id == user.id)
        return list(self.db.scalars(query))

    def get_for_user(self, order_id: str, user: User) -> Order | None:
        query = select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
        if user.role != UserRole.ADMIN:
            query = query.where(Order.user_id == user.id)
        return self.db.scalar(query)
