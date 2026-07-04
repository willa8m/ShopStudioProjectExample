import re

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.enums import ProductStatus
from app.models.product import Product
from app.models.user import User
from app.repositories.catalog import CatalogRepository
from app.schemas.product import ProductCreate, ProductUpdate


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9а-яА-ЯёЁ]+", "-", value.lower()).strip("-")
    return slug or "product"


class CatalogService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CatalogRepository(db)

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
    ) -> tuple[list[Product], dict]:
        safe_page = max(page, 1)
        safe_limit = min(max(limit, 1), 100)
        products, total = self.repo.list_products(
            page=safe_page,
            limit=safe_limit,
            q=q,
            category=category,
            min_price=min_price,
            max_price=max_price,
            in_stock=in_stock,
            sort=sort,
        )
        total_pages = max(1, (total + safe_limit - 1) // safe_limit)
        return products, {
            "page": safe_page,
            "limit": safe_limit,
            "total": total,
            "totalPages": total_pages,
        }

    def get_public_product(self, product_id: str) -> Product:
        product = self.repo.get_product(product_id, active_only=True)
        if not product:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found", 404)
        return product

    def create_product(self, payload: ProductCreate, user: User) -> Product:
        base_slug = slugify(payload.title)
        slug = base_slug
        suffix = 2
        while self.repo.get_by_slug(slug):
            slug = f"{base_slug}-{suffix}"
            suffix += 1

        product = Product(
            title=payload.title,
            slug=slug,
            description=payload.description,
            category=payload.category,
            price=payload.price,
            currency=payload.currency,
            stock=payload.stock,
            status=payload.status,
            cover_image_url=payload.cover_image_url,
            gallery=payload.gallery,
            created_by=user.id,
        )
        self.repo.add_product(product)
        self.repo.add_category_if_missing(payload.category, slugify(payload.category))
        self.db.commit()
        self.db.refresh(product)
        return product

    def update_product(self, product_id: str, payload: ProductUpdate) -> Product:
        product = self.repo.get_product(product_id)
        if not product:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found", 404)

        data = payload.model_dump(exclude_unset=True)
        if "title" in data:
            product.title = data["title"]
            product.slug = slugify(data["title"])
        for field, value in data.items():
            if field == "cover_image_url":
                product.cover_image_url = value
            elif field != "title":
                setattr(product, field, value)
        if product.category:
            self.repo.add_category_if_missing(product.category, slugify(product.category))
        self.db.commit()
        self.db.refresh(product)
        return product

    def archive_product(self, product_id: str) -> None:
        product = self.repo.get_product(product_id)
        if not product:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found", 404)
        product.status = ProductStatus.ARCHIVED
        self.db.commit()
