from app.models.cart import Cart
from app.models.order import Order


def cart_to_dict(cart: Cart) -> dict:
    items = [
        {
            "productId": item.product_id,
            "quantity": item.quantity,
            "price": item.price,
            "subtotal": item.price * item.quantity,
            "title": item.product.title if item.product else None,
            "image": item.product.cover_image_url if item.product else None,
        }
        for item in cart.items
    ]
    return {
        "id": cart.id,
        "userId": cart.user_id,
        "items": items,
        "totalItems": sum(item["quantity"] for item in items),
        "totalPrice": sum(item["subtotal"] for item in items),
        "updatedAt": cart.updated_at,
    }


def order_to_dict(order: Order) -> dict:
    items = [
        {
            "productId": item.product_id,
            "title": item.title,
            "price": item.price,
            "quantity": item.quantity,
            "subtotal": item.price * item.quantity,
        }
        for item in order.items
    ]
    return {
        "id": order.id,
        "userId": order.user_id,
        "status": order.status,
        "items": items,
        "totalPrice": order.total_price,
        "createdAt": order.created_at,
    }
