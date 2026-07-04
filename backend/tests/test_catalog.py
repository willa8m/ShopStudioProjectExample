from app.services.catalog import slugify


def test_slugify_keeps_meaningful_words() -> None:
    assert slugify("Afterglow Cap") == "afterglow-cap"
