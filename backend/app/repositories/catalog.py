from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.enums import ProductStatus
from app.models.product import Product


class CatalogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def categories(self) -> list[Category]:
        return list(self.db.scalars(select(Category).order_by(Category.name)))

    def get_product(self, product_id: str, active_only: bool = False) -> Product | None:
        query = select(Product).where(Product.id == product_id)
        if active_only:
            query = query.where(Product.status == ProductStatus.ACTIVE)
        return self.db.scalar(query)

    def get_by_slug(self, slug: str) -> Product | None:
        return self.db.scalar(select(Product).where(Product.slug == slug))

    def list_products(
        self,
        *,
        page: int,
        limit: int,
        q: str | None,
        category: str | None,
        min_price: int | None,
        max_price: int | None,
        in_stock: bool,
        sort: str,
    ) -> tuple[list[Product], int]:
        query: Select[tuple[Product]] = select(Product).where(Product.status == ProductStatus.ACTIVE)

        if q:
            like = f"%{q.strip()}%"
            query = query.where(
                or_(
                    Product.title.ilike(like),
                    Product.description.ilike(like),
                    Product.category.ilike(like),
                )
            )
        if category:
            query = query.where(Product.category == category)
        if min_price is not None:
            query = query.where(Product.price >= min_price)
        if max_price is not None:
            query = query.where(Product.price <= max_price)
        if in_stock:
            query = query.where(Product.stock > 0)

        total = self.db.scalar(select(func.count()).select_from(query.subquery())) or 0

        order_by = Product.created_at.desc()
        if sort == "price_asc":
            order_by = Product.price.asc()
        elif sort == "price_desc":
            order_by = Product.price.desc()
        elif sort == "title_asc":
            order_by = Product.title.asc()

        products = list(
            self.db.scalars(query.order_by(order_by).offset((page - 1) * limit).limit(limit))
        )
        return products, total

    def add_product(self, product: Product) -> Product:
        self.db.add(product)
        return product

    def add_category_if_missing(self, name: str, slug: str) -> None:
        exists = self.db.scalar(select(Category).where(Category.name == name))
        if not exists:
            self.db.add(Category(id=f"cat_{slug}", name=name, slug=slug))
