from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.category import Category
from app.models.enums import UserRole
from app.models.product import Product
from app.models.user import User
from app.services.catalog import slugify

SEED_CATEGORIES = [
    ("cat_paintings", "Paintings", "paintings"),
    ("cat_busts", "Busts", "busts"),
    ("cat_sculptures", "Sculptures", "sculptures"),
]

SEED_PRODUCTS = [
    {
        "title": "Bonaparte Crossing the Alps",
        "description": "Large museum-style reproduction for a cabinet, studio or library.",
        "category": "Paintings",
        "price": 128000,
        "stock": 1,
        "cover_image_url": "/art/bonaparte-crossing-the-alps.jpg",
    },
    {
        "title": "Epicurus Bust",
        "description": "Classical philosopher bust with a calm silhouette and marble texture.",
        "category": "Busts",
        "price": 146000,
        "stock": 2,
        "cover_image_url": "/art/epicurus-bust.jpg",
    },
    {
        "title": "Apollo Torso",
        "description": "Expressive interior sculpture with an antique museum silhouette.",
        "category": "Sculptures",
        "price": 172000,
        "stock": 1,
        "cover_image_url": "/real.jpg",
    },
]


def seed_database(db: Session) -> None:
    admin = db.scalar(select(User).where(User.email == "hello@makedonsky.studio"))
    if not admin:
        admin = User(
            name="Kirill Makedonsky",
            email="hello@makedonsky.studio",
            password_hash=hash_password("StrongPassword123!"),
            role=UserRole.ADMIN,
        )
        db.add(admin)
        db.flush()

    for category_id, name, slug in SEED_CATEGORIES:
        if not db.get(Category, category_id):
            db.add(Category(id=category_id, name=name, slug=slug))

    for item in SEED_PRODUCTS:
        slug = slugify(item["title"])
        exists = db.scalar(select(Product).where(Product.slug == slug))
        if exists:
            continue
        db.add(
            Product(
                title=item["title"],
                slug=slug,
                description=item["description"],
                category=item["category"],
                price=item["price"],
                stock=item["stock"],
                cover_image_url=item["cover_image_url"],
                gallery=[item["cover_image_url"]],
                created_by=admin.id,
            )
        )
    db.commit()
