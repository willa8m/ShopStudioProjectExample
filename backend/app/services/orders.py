from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.order import Order, OrderItem
from app.models.user import User
from app.repositories.cart import CartRepository
from app.repositories.orders import OrderRepository
from app.schemas.order import CheckoutRequest, OrderCreate
from app.services.serialization import order_to_dict
from app.workers.tasks import enqueue_order_jobs


class OrderService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.carts = CartRepository(db)
        self.orders = OrderRepository(db)

    def create_order_from_cart(
        self,
        user: User,
        payload: OrderCreate | CheckoutRequest,
        *,
        checkout: bool = False,
    ) -> tuple[Order, list[str]]:
        cart = self.carts.get_or_create(user.id)
        if not cart.items:
            raise AppError("VALIDATION_ERROR", "Cart is empty", 422)

        order = Order(
            user_id=user.id,
            total_price=0,
            comment=payload.comment,
            delivery_method=getattr(payload, "delivery_method", "courier"),
            recipient=getattr(payload, "recipient", {}).model_dump() if checkout else {},
            address=getattr(payload, "address", {}).model_dump() if checkout else {},
        )

        total_price = 0
        for item in cart.items:
            product = item.product
            if not product or product.stock < item.quantity:
                raise AppError("INSUFFICIENT_STOCK", "Insufficient product stock", 409)
            product.stock -= item.quantity
            total_price += item.price * item.quantity
            order.items.append(
                OrderItem(
                    product_id=item.product_id,
                    title=product.title,
                    price=item.price,
                    quantity=item.quantity,
                )
            )

        order.total_price = total_price
        cart.items.clear()
        self.orders.add(order)
        self.db.commit()
        self.db.refresh(order)
        jobs = enqueue_order_jobs(order_to_dict(order)) if checkout else []
        return order, jobs

    def list_orders(self, user: User) -> list[Order]:
        return self.orders.list_for_user(user)

    def get_order(self, order_id: str, user: User) -> Order:
        order = self.orders.get_for_user(order_id, user)
        if not order:
            raise AppError("ORDER_NOT_FOUND", "Order not found", 404)
        return order
