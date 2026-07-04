from sqladmin import ModelView

from app.models.cart import Cart, CartItem
from app.models.category import Category
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.user import User


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.email, User.role, User.status, User.created_at]
    column_searchable_list = [User.email, User.name]


class ProductAdmin(ModelView, model=Product):
    column_list = [Product.id, Product.title, Product.category, Product.price, Product.stock, Product.status]
    column_searchable_list = [Product.title, Product.category]


class CategoryAdmin(ModelView, model=Category):
    column_list = [Category.id, Category.name, Category.slug]


class CartAdmin(ModelView, model=Cart):
    column_list = [Cart.id, Cart.user_id, Cart.updated_at]


class CartItemAdmin(ModelView, model=CartItem):
    column_list = [CartItem.id, CartItem.cart_id, CartItem.product_id, CartItem.quantity]


class OrderAdmin(ModelView, model=Order):
    column_list = [Order.id, Order.user_id, Order.status, Order.total_price, Order.created_at]


class OrderItemAdmin(ModelView, model=OrderItem):
    column_list = [OrderItem.id, OrderItem.order_id, OrderItem.product_id, OrderItem.quantity]
