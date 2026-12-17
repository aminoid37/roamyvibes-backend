import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from sqlalchemy.exc import IntegrityError

# Ensure the backend uses the correct settings (SQLite by default after .env edit)
from app.database.session import init_db, SessionLocal
from app.models import Package, Destination
from app.models.enums import PackageStatus

# Initialize DB (creates tables if missing)
init_db()

session = SessionLocal()

# Helper to get or create destination
def get_or_create_destination(name, country, slug, hero_image=''):
    dest = session.query(Destination).filter_by(slug=slug).first()
    if not dest:
        dest = Destination(name=name, slug=slug, image_url=hero_image)
        session.add(dest)
        session.commit()
    return dest

# Destination data (minimal, images can be empty or placeholder URLs)
Destinations = [
    {"name": "Varanasi", "country": "India", "slug": "varanasi", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252909/roamy-vibes/packages/package_14_varanasi-divine-experience.jpg"},
    {"name": "Rishikesh", "country": "India", "slug": "rishikesh", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252892/roamy-vibes/packages/package_2_rishikesh-divine-escape.jpg"},
    {"name": "Ladakh", "country": "India", "slug": "ladakh", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252894/roamy-vibes/packages/package_3_ladakh-adventure.jpg"},
    {"name": "Manali", "country": "India", "slug": "manali", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252895/roamy-vibes/packages/package_4_manali-mountain-escape.jpg"},
    {"name": "Goa", "country": "India", "slug": "goa", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252897/roamy-vibes/packages/package_5_goa-friends-special.jpg"},
    {"name": "Bali", "country": "Indonesia", "slug": "bali", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252898/roamy-vibes/packages/package_6_bali-squad-adventure.jpg"},
    {"name": "Maldives", "country": "Maldives", "slug": "maldives", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509283/roamy-vibes/destinations/travel-1507525428034-b723cf961d3e.jpg"},
    {"name": "Switzerland", "country": "Switzerland", "slug": "switzerland", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg"},
    {"name": "Japan", "country": "Japan", "slug": "japan", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg"},
    {"name": "Thailand", "country": "Thailand", "slug": "thailand", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg"},
    {"name": "Dubai", "country": "UAE", "slug": "dubai", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252905/roamy-vibes/packages/package_11_dubai-explorer.jpg"},
    {"name": "Rajasthan", "country": "India", "slug": "rajasthan", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252904/roamy-vibes/packages/package_10_rajasthan-family-tour.jpg"},
    {"name": "Rameswaram", "country": "India", "slug": "rameswaram", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252912/roamy-vibes/packages/package_16_rameswaram-spiritual-tour.jpg"},
    {"name": "Madurai", "country": "India", "slug": "madurai", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252889/roamy-vibes/destinations/destination_52_madurai.png"},
    {"name": "Coorg", "country": "India", "slug": "coorg", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg"},
    {"name": "Kashmir", "country": "India", "slug": "kashmir", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg"},
    {"name": "Pondicherry", "country": "India", "slug": "pondicherry", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg"},
    {"name": "Gokarna", "country": "India", "slug": "gokarna", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg"},
    {"name": "Andaman", "country": "India", "slug": "andaman", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252883/roamy-vibes/destinations/destination_44_andaman-and-nicobar.jpg"},
    {"name": "Singapore", "country": "Singapore", "slug": "singapore", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509284/roamy-vibes/destinations/travel-1522199710521-72d69614c702.jpg"},
    {"name": "Ooty", "country": "India", "slug": "ooty", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252880/roamy-vibes/destinations/destination_19_tamil-nadu.jpg"},
    {"name": "Europe", "country": "Various", "slug": "europe", "hero_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg"},
]

# Create destinations
for d in Destinations:
    get_or_create_destination(**d)

# Helper to fetch destination by slug
def get_dest(slug):
    return session.query(Destination).filter_by(slug=slug).first()

# Package data
Packages = [
    # Spiritual
    {"title": "Kashi Spiritual Journey", "slug": "kashi-spiritual-journey", "category": "spiritual", "destination": "varanasi", "duration_days": 5, "duration_nights": 4, "price_inr": 8999, "summary": "Explore the holy city of Varanasi.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252891/roamy-vibes/packages/package_1_kashi-spiritual-journey.webp"},
    {"title": "Rishikesh Divine Escape", "slug": "rishikesh-divine-escape", "category": "spiritual", "destination": "rishikesh", "duration_days": 4, "duration_nights": 3, "price_inr": 11999, "summary": "Yoga and meditation by the Ganges.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252892/roamy-vibes/packages/package_2_rishikesh-divine-escape.jpg"},
    # Domestic
    {"title": "Ladakh Adventure", "slug": "ladakh-adventure", "category": "domestic", "destination": "ladakh", "duration_days": 7, "duration_nights": 6, "price_inr": 24999, "summary": "High‑altitude trekking in the Himalayas.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252894/roamy-vibes/packages/package_3_ladakh-adventure.jpg"},
    {"title": "Manali Mountain Escape", "slug": "manali-mountain-escape", "category": "domestic", "destination": "manali", "duration_days": 5, "duration_nights": 4, "price_inr": 12999, "summary": "Snow‑capped peaks and adventure sports.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252895/roamy-vibes/packages/package_4_manali-mountain-escape.jpg"},
    # Friends
    {"title": "Goa Friends Special", "slug": "goa-friends-special", "category": "friends", "destination": "goa", "duration_days": 4, "duration_nights": 3, "price_inr": 9999, "summary": "Beach parties and nightlife.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252897/roamy-vibes/packages/package_5_goa-friends-special.jpg"},
    {"title": "Bali Squad Adventure", "slug": "bali-squad-adventure", "category": "friends", "destination": "bali", "duration_days": 6, "duration_nights": 5, "price_inr": 39999, "summary": "Surf, temples and nightlife.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252898/roamy-vibes/packages/package_6_bali-squad-adventure.jpg"},
    # Couple & Honeymoon
    {"title": "Maldives Romance", "slug": "maldives-romance", "category": "couple", "destination": "maldives", "duration_days": 5, "duration_nights": 4, "price_inr": 48999, "summary": "Overwater bungalows and sunsets.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252899/roamy-vibes/packages/package_7_maldives-romance.jpg"},
    {"title": "Kerala Honeymoon Escape", "slug": "kerala-honeymoon-escape", "category": "couple", "destination": "kerala", "duration_days": 5, "duration_nights": 4, "price_inr": 19999, "summary": "Backwaters, spice plantations.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252901/roamy-vibes/packages/package_8_kerala-honeymoon-escape.jpg"},
    # Family
    {"title": "Kerala Family Holiday", "slug": "kerala-family-holiday", "category": "family", "destination": "kerala", "duration_days": 6, "duration_nights": 5, "price_inr": 16999, "summary": "Family‑friendly resorts and culture.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252902/roamy-vibes/packages/package_9_kerala-family-holiday.jpg"},
    {"title": "Rajasthan Family Tour", "slug": "rajasthan-family-tour", "category": "family", "destination": "rajasthan", "duration_days": 7, "duration_nights": 6, "price_inr": 14999, "summary": "Palaces, forts and desert safaris.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252904/roamy-vibes/packages/package_10_rajasthan-family-tour.jpg"},
    # International
    {"title": "Dubai Explorer", "slug": "dubai-explorer", "category": "international", "destination": "dubai", "duration_days": 5, "duration_nights": 4, "price_inr": 34999, "summary": "Modern marvels and desert adventure.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252905/roamy-vibes/packages/package_11_dubai-explorer.jpg"},
    {"title": "Swiss Alpine Escape", "slug": "swiss-alpine-escape", "category": "international", "destination": "switzerland", "duration_days": 8, "duration_nights": 7, "price_inr": 88999, "summary": "Alpine scenery and luxury chalets.", "cover_image": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252906/roamy-vibes/packages/package_12_swiss-alpine-escape.jpg"},
]

for pkg in Packages:
    if session.query(Package).filter_by(slug=pkg["slug"]).first():
        continue  # skip existing
    dest = get_dest(pkg["destination"]) if "destination" in pkg else None
    package = Package(
        title=pkg["title"],
        slug=pkg["slug"],
        category=pkg["category"],
        destination_id=dest.id if dest else None,
        duration_days=pkg.get("duration_days", 5),
        duration_nights=pkg.get("duration_nights", 4),
        base_price=int(pkg["price_inr"] * 100),  # convert to paise
        cover_image=pkg.get("cover_image", ""),
        summary=pkg.get("summary", ""),
        status=PackageStatus.PUBLISHED,
    )
    session.add(package)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()

print("Seeding complete. Packages count:", session.query(Package).count())
