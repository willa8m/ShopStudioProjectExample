from fastapi import APIRouter, Query, status

from app.api.deps import AdminUser, DbSession
from app.core.responses import envelope
from app.schemas.product import CategoryRead, ProductCreate, ProductRead, ProductUpdate
from app.services.catalog import CatalogService

router = APIRouter()


@router.get("/categories")
def list_categories(db: DbSession) -> dict:
    categories = CatalogService(db).repo.categories()
    return envelope([CategoryRead.model_validate(category) for category in categories])


@router.get("/products")
def list_products(
    db: DbSession,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=12, ge=1, le=100),
    q: str | None = None,
    category: str | None = None,
    minPrice: int | None = Query(default=None, ge=0),
    maxPrice: int | None = Query(default=None, ge=0),
    inStock: bool = False,
    sort: str = "newest",
) -> dict:
    products, meta = CatalogService(db).list_products(
        page=page,
        limit=limit,
        q=q,
        category=category,
        min_price=minPrice,
        max_price=maxPrice,
        in_stock=inStock,
        sort=sort,
    )
    return envelope([ProductRead.model_validate(product) for product in products], meta)


@router.get("/products/{product_id}")
def get_product(product_id: str, db: DbSession) -> dict:
    return envelope(ProductRead.model_validate(CatalogService(db).get_public_product(product_id)))


@router.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: DbSession, user: AdminUser) -> dict:
    return envelope(ProductRead.model_validate(CatalogService(db).create_product(payload, user)))


@router.patch("/products/{product_id}")
def update_product(product_id: str, payload: ProductUpdate, db: DbSession, _: AdminUser) -> dict:
    return envelope(ProductRead.model_validate(CatalogService(db).update_product(product_id, payload)))


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: str, db: DbSession, _: AdminUser) -> None:
    CatalogService(db).archive_product(product_id)
