"""Run python -m scripts.sync_images [--apply]. Never initializes the schema."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re

import httpx
from sqlalchemy import MetaData, Table, inspect, select

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "app/services/image_catalog.json").read_text())
FIELDS = {
    "destinations": ("image_url",),
    "regions": ("cover_image",),
    "packages": ("cover_image", "itinerary", "highlights"),
    "group_tour_page_settings": ("content", "display", "seo"),
    "tour_leaders": ("photo",),
    "media_assets": ("secure_url",),
}
IMAGE_KEYS = {"image", "images", "image_url", "hero_image", "banner_image", "banner",
              "gallery", "gallery_images", "cover_image", "thumbnail", "og_image", "photo"}
CDN = "https://res.cloudinary.com/"


def probe(url):
    # Never request arbitrary database hosts or follow redirects to internal services.
    if not url.startswith(CDN):
        return None
    try:
        with httpx.stream("GET", url, timeout=6) as response:
            if response.status_code == 200:
                return (response.headers.get("content-type", "").lower().startswith("image/")
                        and bool(next(response.iter_bytes(), b"")))
            if response.status_code in (404, 410):
                return False
    except httpx.HTTPError:
        pass
    return None


def walk(value, fn, image=False):
    if isinstance(value, dict):
        return {k: walk(v, fn, k in IMAGE_KEYS or (image and k in {"url", "src"}))
                for k, v in value.items()}
    if isinstance(value, list):
        return [walk(v, fn, image) for v in value]
    return fn(value or "") if image and (value is None or isinstance(value, str)) else value


def original_photo(url):
    match = re.fullmatch(r"https?://images\.unsplash\.com/(photo-[a-f0-9-]+)(?:\?.*)?", url)
    if match:
        return CATALOG["legacy_photos"].get(match[1])


def sync(engine, apply=False):
    tables = set(inspect(engine).get_table_names())
    jobs = []
    urls = set()
    for name, fields in FIELDS.items():
        if name not in tables:
            continue
        table = Table(name, MetaData(), autoload_with=engine)
        columns = [table.c[k] for k in ("id", "slug", *fields) if k in table.c]
        with engine.connect() as conn:
            rows = conn.execute(select(*columns)).mappings().all()
        for row in rows:
            slug = row.get("slug")
            preferred = CATALOG.get(name[:-1], {}).get(slug) or CATALOG["destination"].get(slug)
            for field in fields:
                if field not in row:
                    continue
                scalar = field in {"image_url", "cover_image", "photo", "secure_url"}
                walk(row[field], urls.add, scalar)
                jobs.append((table, row, field, scalar, preferred))
                if preferred:
                    urls.add(preferred)

    urls.update([photo for u in urls if (photo := original_photo(u.strip()))])
    urls.add(CATALOG["default"])
    targets = sorted(u for u in urls if u.startswith(CDN))
    with ThreadPoolExecutor(max_workers=8) as pool:
        verified = dict(zip(targets, pool.map(probe, targets)))

    migrated = {}
    count = 0
    for table, row, field, scalar, preferred in jobs:
        def replace(old):
            value = old.strip()
            photo = original_photo(value)
            if photo and verified.get(photo):
                return photo
            if photo and verified.get(photo) is None:
                return old
            if verified.get(value):
                return value
            if value.startswith(CDN) and verified.get(value) is None:
                return old
            if re.fullmatch(r"/uploads/[a-zA-Z0-9_-]+\.(?:png|webp|jpe?g)", value, re.I):
                path = ROOT / value[1:]
                if path.is_file() and not path.is_symlink():
                    if not apply:
                        print("Pending local upload", table.name, row["id"])
                        return old
                    if value not in migrated:
                        from app.services.cloudinary_service import upload_image_to_cloudinary
                        data = path.read_bytes()
                        meta = upload_image_to_cloudinary(
                            data, folder="general", public_id=hashlib.sha256(data).hexdigest())
                        if not probe(meta["secure_url"]):
                            return old
                        migrated[value] = meta
                    return migrated[value]["secure_url"]
            elif value and not value.startswith((CDN, "/images/vrindavan_temple.jpg",
                                                  "https://images.unsplash.com/", "http://images.unsplash.com/")):
                return old
            # Never assign a stock picture to a person or repoint an asset's identity.
            if field in {"photo", "secure_url"}:
                if value:
                    print("Needs original", table.name, row["id"])
                return old
            if preferred and verified.get(preferred) is None:
                return old
            for candidate in (preferred, CATALOG["default"]):
                if verified.get(candidate):
                    return candidate
            return old

        original = row[field]
        updated = walk(original, replace, scalar)
        if updated == original:
            continue
        changes = {field: updated}
        if field == "secure_url":
            meta = migrated[original.strip()]
            changes.update({k: meta[k] for k in ("public_id", "storage", "folder")})
        if apply:
            with engine.begin() as conn:
                current = conn.scalar(select(table.c[field]).where(table.c.id == row["id"]).with_for_update())
                if current != original:
                    continue
                conn.execute(table.update().where(table.c.id == row["id"]).values(**changes))
        print("Updated" if apply else "Would update", table.name, row["id"], field)
        count += 1
    print("Image fields changed" if apply else "Proposed changes", count)
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    from app.database.session import engine
    sync(engine, args.apply)
