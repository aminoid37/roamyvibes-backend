import asyncio
from io import BytesIO
from types import SimpleNamespace

from sqlalchemy import Column, Integer, JSON, MetaData, String, Table, create_engine, select
from sqlalchemy.orm import Session
from starlette.datastructures import Headers, UploadFile

from scripts import sync_images as images


def test_sync_twice(monkeypatch):
    engine = create_engine("sqlite://")
    schema = MetaData()
    pages = Table("group_tour_page_settings", schema, Column("id", Integer, primary_key=True),
                  Column("content", JSON))
    destinations = Table("destinations", schema, Column("id", Integer, primary_key=True),
                         Column("slug", String), Column("image_url", String))
    schema.create_all(engine)
    working = images.CDN + "original"
    uncertain = images.CDN + "timeout"
    broken = images.CDN + "missing"
    monkeypatch.setattr(images, "probe", lambda url: {uncertain: None, broken: False}.get(url, True))
    with engine.begin() as conn:
        conn.execute(pages.insert().values(content={"gallery": [working, broken], "title": "Keep"}))
        for url in [working, uncertain, broken, "", "/uploads/gone.jpg"]:
            conn.execute(destinations.insert().values(slug="madurai", image_url=url))
    assert images.sync(engine) == 4
    assert images.sync(engine, True) == 4
    assert images.sync(engine, True) == 0
    with engine.connect() as conn:
        assert conn.scalar(select(pages.c.content)) == {
            "gallery": [working, images.CATALOG["default"]], "title": "Keep"}
        assert list(conn.scalars(select(destinations.c.image_url).order_by(destinations.c.id))) == [
            working, uncertain, *([images.CATALOG["destination"]["madurai"]] * 3)]


def test_upload_persists_secure_url(monkeypatch):
    from app.api.v1 import uploads
    from app.services import cloudinary_service

    engine = create_engine("sqlite://")
    uploads.MediaAsset.__table__.create(engine)
    settings = SimpleNamespace(has_cloudinary_config=True)
    monkeypatch.setattr(uploads, "get_settings", lambda: settings)
    monkeypatch.setattr(cloudinary_service, "_configure_cloudinary", lambda cfg: settings)
    url = images.CDN + "test/image/upload/test.png"
    monkeypatch.setattr(cloudinary_service.cloudinary.uploader, "upload",
                        lambda *args, **kwargs: {"secure_url": url, "public_id": "test"})
    file = UploadFile(BytesIO(b"\x89PNG\r\n\x1a\n1234"), filename="test.png",
                      headers=Headers({"content-type": "image/png"}))
    with Session(engine) as db:
        result = asyncio.run(uploads.upload_image(file, "packages", "package", 1, db, None))
        assert result["url"] == url
    with Session(engine) as db:
        asset = db.scalar(select(uploads.MediaAsset))
        assert asset.secure_url == url
        assert asset.storage == "cloudinary"


def test_legacy_photo_maps_to_permanent_upload():
    key, url = next(iter(images.CATALOG["legacy_photos"].items()))
    assert images.original_photo(f"https://images.unsplash.com/{key}?w=640") == url
    assert "/image/upload/" in url
    assert images.original_photo(f"https://untrusted.example/{key}") is None
