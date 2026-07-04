from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.services.serialization import cart_to_dict


def test_cart_totals_are_derived_from_items() -> None:
    cart = Cart(id="cart_01", user_id="usr_01")
    product = Product(
        id="prd_01",
        title="Apollo Torso",
        slug="apollo-torso",
        description="Museum sculpture",
        category="Sculptures",
        price=100,
        stock=5,
        created_by="usr_01",
    )
    cart.items = [CartItem(product_id="prd_01", quantity=2, price=100, product=product)]

    data = cart_to_dict(cart)

    assert data["totalItems"] == 2
    assert data["totalPrice"] == 200
    assert data["items"][0]["title"] == "Apollo Torso"
