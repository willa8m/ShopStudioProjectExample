from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession
from app.core.responses import envelope
from app.schemas.order import CheckoutRequest, OrderCreate
from app.services.orders import OrderService
from app.services.serialization import order_to_dict

router = APIRouter()


@router.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: DbSession, user: CurrentUser) -> dict:
    order, _ = OrderService(db).create_order_from_cart(user, payload)
    return envelope(order_to_dict(order))


@router.get("/orders")
def list_orders(db: DbSession, user: CurrentUser) -> dict:
    return envelope([order_to_dict(order) for order in OrderService(db).list_orders(user)])


@router.get("/orders/{order_id}")
def get_order(order_id: str, db: DbSession, user: CurrentUser) -> dict:
    return envelope(order_to_dict(OrderService(db).get_order(order_id, user)))


@router.post("/checkout", status_code=status.HTTP_201_CREATED)
def checkout(payload: CheckoutRequest, db: DbSession, user: CurrentUser) -> dict:
    order, jobs = OrderService(db).create_order_from_cart(user, payload, checkout=True)
    return envelope(
        {
            "order": {
                "id": order.id,
                "status": order.status,
                "totalPrice": order.total_price,
                "createdAt": order.created_at,
            },
            "jobs": jobs,
        }
    )
