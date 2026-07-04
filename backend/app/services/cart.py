from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.cart import Cart, CartItem
from app.models.enums import ProductStatus
from app.models.product import Product
from app.repositories.cart import CartRepository
from app.repositories.catalog import CatalogRepository
from app.schemas.cart import CartItemRequest, CartMergeRequest


class CartService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.carts = CartRepository(db)
        self.catalog = CatalogRepository(db)

    def get_cart(self, user_id: str) -> Cart:
        return self.carts.get_or_create(user_id)

    def _get_sellable_product(self, product_id: str) -> Product:
        product = self.catalog.get_product(product_id, active_only=True)
        if not product:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found", 404)
        return product

    @staticmethod
    def _assert_stock(product: Product, quantity: int) -> None:
        if product.status != ProductStatus.ACTIVE or product.stock < quantity:
            raise AppError("INSUFFICIENT_STOCK", "Insufficient product stock", 409)

    def add_item(self, user_id: str, payload: CartItemRequest) -> Cart:
        product = self._get_sellable_product(payload.product_id)
        cart = self.carts.get_or_create(user_id)
        existing = next((item for item in cart.items if item.product_id == product.id), None)
        next_quantity = payload.quantity + (existing.quantity if existing else 0)
        self._assert_stock(product, next_quantity)

        if existing:
            existing.quantity = next_quantity
            existing.price = product.price
        else:
            cart.items.append(CartItem(product_id=product.id, quantity=payload.quantity, price=product.price))

        self.db.commit()
        return self.carts.get_or_create(user_id)

    def update_item(self, user_id: str, product_id: str, quantity: int) -> Cart:
        product = self._get_sellable_product(product_id)
        self._assert_stock(product, quantity)
        cart = self.carts.get_or_create(user_id)
        item = next((entry for entry in cart.items if entry.product_id == product_id), None)
        if not item:
            raise AppError("PRODUCT_NOT_FOUND", "Product is not in cart", 404)
        item.quantity = quantity
        item.price = product.price
        self.db.commit()
        return self.carts.get_or_create(user_id)

    def delete_item(self, user_id: str, product_id: str) -> Cart:
        cart = self.carts.get_or_create(user_id)
        cart.items = [item for item in cart.items if item.product_id != product_id]
        self.db.commit()
        return self.carts.get_or_create(user_id)

    def clear(self, user_id: str) -> None:
        cart = self.carts.get_or_create(user_id)
        cart.items.clear()
        self.db.commit()

    def merge(self, user_id: str, payload: CartMergeRequest) -> Cart:
        cart = self.carts.get_or_create(user_id)
        requested: dict[str, int] = {}
        for item in payload.items:
            requested[item.product_id] = requested.get(item.product_id, 0) + item.quantity

        for product_id, quantity in requested.items():
            product = self._get_sellable_product(product_id)
            existing = next((entry for entry in cart.items if entry.product_id == product_id), None)
            next_quantity = quantity + (existing.quantity if existing else 0)
            self._assert_stock(product, next_quantity)
            if existing:
                existing.quantity = next_quantity
                existing.price = product.price
            else:
                cart.items.append(CartItem(product_id=product.id, quantity=quantity, price=product.price))

        self.db.commit()
        return self.carts.get_or_create(user_id)
