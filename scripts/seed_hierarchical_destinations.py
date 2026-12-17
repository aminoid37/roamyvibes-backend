"""
Idempotent Hierarchical Destination Seed & Migration Script.
Builds the hierarchical destination tree:
- India > zones > states > cities
- International > regions > countries
- Cruises

Preserves all existing package associations and points packages to the lowest-level city/country node.
No Honeymoon tags or categories on destinations.
"""
import os
import sys
from sqlalchemy import text

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.session import SessionLocal, engine
from app.models.destination import Destination
from app.models.package import Package

def migrate_schema():
    """Ensure parent_id, type, image_url, sort_order, is_active exist on destinations table in MySQL/SQLite."""
    with engine.begin() as conn:
        dialect = engine.dialect.name
        if dialect == "mysql":
            # Check existing columns
            cols_res = conn.execute(text("SHOW COLUMNS FROM destinations"))
            existing_cols = {row[0] for row in cols_res}
            
            if "parent_id" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN parent_id INT NULL, ADD INDEX (parent_id)"))
            if "type" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN `type` VARCHAR(30) NOT NULL DEFAULT 'city', ADD INDEX (`type`)"))
            if "image_url" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN image_url VARCHAR(500) NOT NULL DEFAULT ''"))
                # Copy from hero_image if existed
                if "hero_image" in existing_cols:
                    conn.execute(text("UPDATE destinations SET image_url = hero_image WHERE (image_url = '' OR image_url IS NULL) AND hero_image IS NOT NULL"))
            if "sort_order" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN sort_order INT NOT NULL DEFAULT 0, ADD INDEX (sort_order)"))
            if "is_active" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN is_active TINYINT(1) NOT NULL DEFAULT 1, ADD INDEX (is_active)"))
            # Make legacy columns nullable or provide defaults so hierarchical models don't fail MySQL strict mode
            if "country" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN country VARCHAR(80) NOT NULL DEFAULT ''"))
            if "hero_image" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN hero_image VARCHAR(500) NOT NULL DEFAULT ''"))
            if "kind" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN kind VARCHAR(20) NOT NULL DEFAULT 'international'"))
            if "best_months" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN best_months VARCHAR(200) NOT NULL DEFAULT ''"))
            if "climate" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN climate VARCHAR(100) NOT NULL DEFAULT ''"))
            if "tags" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN tags VARCHAR(500) NOT NULL DEFAULT ''"))
            if "is_trending" in existing_cols:
                conn.execute(text("ALTER TABLE destinations MODIFY COLUMN is_trending TINYINT(1) NOT NULL DEFAULT 0"))
        else:
            # SQLite fallback
            cols_res = conn.execute(text("PRAGMA table_info(destinations)"))
            existing_cols = {row[1] for row in cols_res}
            if "parent_id" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN parent_id INTEGER"))
            if "type" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN type VARCHAR(30) DEFAULT 'city'"))
            if "image_url" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN image_url VARCHAR(500) DEFAULT ''"))
                if "hero_image" in existing_cols:
                    conn.execute(text("UPDATE destinations SET image_url = hero_image WHERE (image_url = '' OR image_url IS NULL) AND hero_image IS NOT NULL"))
            if "sort_order" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN sort_order INTEGER DEFAULT 0"))
            if "is_active" not in existing_cols:
                conn.execute(text("ALTER TABLE destinations ADD COLUMN is_active BOOLEAN DEFAULT 1"))
    print("Schema check/update completed successfully.")

TREE_DEFINITION = [
    # Top-Level Roots
    {"slug": "india", "name": "India", "type": "country", "parent_slug": None, "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509285/roamy-vibes/destinations/travel-1524492412937-b28074a5d7da.jpg", "description": "Incredible India, diverse cultures and ancient heritage"},
    {"slug": "international", "name": "International", "type": "region", "parent_slug": None, "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Worldwide travel destinations and experiences across the globe"},
    {"slug": "cruises", "name": "Cruises", "type": "region", "parent_slug": None, "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509291/roamy-vibes/destinations/travel-1548574505-5e239809ee19.jpg", "description": "Luxury sea and river cruise vacations"},

    # --- INDIA ZONES ---
    {"slug": "north-india", "name": "North India", "type": "zone", "parent_slug": "india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Himalayan landscapes, heritage cities, and spiritual river valleys"},
    {"slug": "south-india", "name": "South India", "type": "zone", "parent_slug": "india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "Dravidian temples, lush backwaters, and coffee hill estates"},
    {"slug": "west-india", "name": "West India", "type": "zone", "parent_slug": "india", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252956/roamy-vibes/destinations/destination_6_west-india.png", "description": "Sun-kissed beaches, historic forts, and royal desert palaces"},
    {"slug": "east-india", "name": "East India", "type": "zone", "parent_slug": "india", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252875/roamy-vibes/destinations/destination_7_east-india.jpg", "description": "Cultural capitals, tea hills, and rich spiritual landmarks"},
    {"slug": "north-east-india", "name": "North-East India", "type": "zone", "parent_slug": "india", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Untouched living root bridges, monasteries, and pristine mountains"},
    {"slug": "islands-india", "name": "Islands", "type": "zone", "parent_slug": "india", "sort_order": 6, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252879/roamy-vibes/destinations/destination_9_islands-india.jpg", "description": "Tropical coral reefs, azure lagoons, and white sands"},

    # --- INDIA STATES ---
    # North India
    {"slug": "uttar-pradesh", "name": "Uttar Pradesh", "type": "state", "parent_slug": "north-india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Heart of spiritual and cultural heritage on the holy rivers"},
    {"slug": "uttarakhand", "name": "Uttarakhand", "type": "state", "parent_slug": "north-india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Devbhoomi, land of yoga, rafting, and snow-clad Himalayan peaks"},
    {"slug": "himachal-pradesh", "name": "Himachal Pradesh", "type": "state", "parent_slug": "north-india", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Pine forests, apple valleys, and mountain retreats"},
    {"slug": "ladakh-state", "name": "Ladakh", "type": "state", "parent_slug": "north-india", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252894/roamy-vibes/packages/package_3_ladakh-adventure.jpg", "description": "High mountain passes, rugged monasteries, and turquoise lakes"},
    {"slug": "jammu-and-kashmir", "name": "Jammu & Kashmir", "type": "state", "parent_slug": "north-india", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Paradise on earth with houseboats, valleys, and Mughal gardens"},
    {"slug": "punjab", "name": "Punjab", "type": "state", "parent_slug": "north-india", "sort_order": 6, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Land of five rivers, Golden Temple, and vibrant rural hospitality"},
    {"slug": "haryana", "name": "Haryana", "type": "state", "parent_slug": "north-india", "sort_order": 7, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Historic crossroads of Kurukshetra, heritage, and green farmlands"},
    {"slug": "delhi", "name": "Delhi", "type": "state", "parent_slug": "north-india", "sort_order": 8, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "The capital territory of monumental heritage, monuments, and culinary feasts"},
    {"slug": "chandigarh", "name": "Chandigarh", "type": "state", "parent_slug": "north-india", "sort_order": 9, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "The beautiful city planned by Le Corbusier with serene gardens"},

    # South India
    {"slug": "tamil-nadu", "name": "Tamil Nadu", "type": "state", "parent_slug": "south-india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252880/roamy-vibes/destinations/destination_19_tamil-nadu.jpg", "description": "Magnificent temple towers, classical culture, and hill stations"},
    {"slug": "kerala-state", "name": "Kerala", "type": "state", "parent_slug": "south-india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252901/roamy-vibes/packages/package_8_kerala-honeymoon-escape.jpg", "description": "God's Own Country, tranquil backwaters and lush tea plantations"},
    {"slug": "karnataka", "name": "Karnataka", "type": "state", "parent_slug": "south-india", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "Ancient ruins, royal heritage palaces, and coffee-covered hills"},
    {"slug": "andhra-pradesh", "name": "Andhra Pradesh", "type": "state", "parent_slug": "south-india", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "Sacred hilltop shrines and scenic coastal districts"},
    {"slug": "telangana", "name": "Telangana", "type": "state", "parent_slug": "south-india", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "Charminar, Golconda fort, and rich Deccan heritage"},
    {"slug": "pondicherry-state", "name": "Puducherry", "type": "state", "parent_slug": "south-india", "sort_order": 6, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "French colonial quarters and serene bohemian promenade"},

    # West India
    {"slug": "goa-state", "name": "Goa", "type": "state", "parent_slug": "west-india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252897/roamy-vibes/packages/package_5_goa-friends-special.jpg", "description": "Golden beaches, Portuguese churches, and vibrant nightlife"},
    {"slug": "rajasthan-state", "name": "Rajasthan", "type": "state", "parent_slug": "west-india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252904/roamy-vibes/packages/package_10_rajasthan-family-tour.jpg", "description": "Royal palaces, majestic forts, and golden desert dunes"},
    {"slug": "maharashtra", "name": "Maharashtra", "type": "state", "parent_slug": "west-india", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252956/roamy-vibes/destinations/destination_6_west-india.png", "description": "Western Ghats, Ajanta Ellora caves, Konkan coast, and Gateway of India"},
    {"slug": "gujarat", "name": "Gujarat", "type": "state", "parent_slug": "west-india", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252956/roamy-vibes/destinations/destination_6_west-india.png", "description": "Rann of Kutch, Asiatic lions of Gir, and ancient stepwells"},
    {"slug": "dadra-and-nagar-haveli", "name": "Dadra & Nagar Haveli and Daman & Diu", "type": "state", "parent_slug": "west-india", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252956/roamy-vibes/destinations/destination_6_west-india.png", "description": "Peaceful coastal forts, Portuguese churches, and greenery"},

    # East India
    {"slug": "west-bengal", "name": "West Bengal", "type": "state", "parent_slug": "east-india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252875/roamy-vibes/destinations/destination_7_east-india.jpg", "description": "Darjeeling tea hills, Sundarbans mangrove tiger reserve, and Kolkata arts"},
    {"slug": "odisha", "name": "Odisha", "type": "state", "parent_slug": "east-india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252875/roamy-vibes/destinations/destination_7_east-india.jpg", "description": "Sun Temple at Konark, Puri Jagannath beach shrine, and Chilika lake"},
    {"slug": "bihar", "name": "Bihar", "type": "state", "parent_slug": "east-india", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252875/roamy-vibes/destinations/destination_7_east-india.jpg", "description": "Bodh Gaya enlightenment seat, ancient Nalanda University ruins"},
    {"slug": "jharkhand", "name": "Jharkhand", "type": "state", "parent_slug": "east-india", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252875/roamy-vibes/destinations/destination_7_east-india.jpg", "description": "Lush waterfalls, dense tribal forests, and Betla National Park"},
    {"slug": "madhya-pradesh", "name": "Madhya Pradesh", "type": "state", "parent_slug": "east-india", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252882/roamy-vibes/destinations/destination_34_madhya-pradesh.jpg", "description": "Heart of India, tiger reserves of Kanha & Bandhavgarh, and Khajuraho temples"},
    {"slug": "chhattisgarh", "name": "Chhattisgarh", "type": "state", "parent_slug": "east-india", "sort_order": 6, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252875/roamy-vibes/destinations/destination_7_east-india.jpg", "description": "Chitrakote horseshoe falls, tribal arts, and ancient caves"},

    # North-East India
    {"slug": "assam", "name": "Assam", "type": "state", "parent_slug": "north-east-india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Kaziranga one-horned rhinos, Brahmaputra river islands, and rolling tea estates"},
    {"slug": "sikkim", "name": "Sikkim", "type": "state", "parent_slug": "north-east-india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Mt. Kanchenjunga vistas, Buddhist gompas, and high Alpine lakes"},
    {"slug": "meghalaya", "name": "Meghalaya", "type": "state", "parent_slug": "north-east-india", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Abode of Clouds, living root bridges, and clean village pathways"},
    {"slug": "arunachal-pradesh", "name": "Arunachal Pradesh", "type": "state", "parent_slug": "north-east-india", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Land of Dawn-lit Mountains and majestic Tawang Monastery"},
    {"slug": "nagaland", "name": "Nagaland", "type": "state", "parent_slug": "north-east-india", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Land of festivals, Dzukou valley, and rich tribal heritage"},
    {"slug": "manipur", "name": "Manipur", "type": "state", "parent_slug": "north-east-india", "sort_order": 6, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Loktak floating phumdis lake and jewel of natural beauty"},
    {"slug": "mizoram", "name": "Mizoram", "type": "state", "parent_slug": "north-east-india", "sort_order": 7, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Rolling blue hills, bamboo forests, and pleasant climates"},
    {"slug": "tripura", "name": "Tripura", "type": "state", "parent_slug": "north-east-india", "sort_order": 8, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252877/roamy-vibes/destinations/destination_8_north-east-india.jpg", "description": "Neermahal water palace and rock carvings of Unakoti"},

    # Islands
    {"slug": "andaman-and-nicobar", "name": "Andaman & Nicobar", "type": "state", "parent_slug": "islands-india", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252883/roamy-vibes/destinations/destination_44_andaman-and-nicobar.jpg", "description": "Emerald islands, world-class diving, and pristine beaches"},
    {"slug": "lakshadweep", "name": "Lakshadweep", "type": "state", "parent_slug": "islands-india", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252879/roamy-vibes/destinations/destination_9_islands-india.jpg", "description": "Pristine coral atolls, turquoise lagoons, and white sandy shores"},

    # --- INDIA CITIES (Lowest-level destination nodes) ---
    {"slug": "varanasi", "name": "Varanasi", "type": "city", "parent_slug": "uttar-pradesh", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252909/roamy-vibes/packages/package_14_varanasi-divine-experience.jpg", "description": "The spiritual capital of India on the banks of the sacred Ganges"},
    {"slug": "vrindavan", "name": "Vrindavan", "type": "city", "parent_slug": "uttar-pradesh", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252885/roamy-vibes/destinations/destination_47_vrindavan.webp", "description": "Historic holy city of Lord Krishna with grand temples"},
    {"slug": "rishikesh", "name": "Rishikesh", "type": "city", "parent_slug": "uttarakhand", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252892/roamy-vibes/packages/package_2_rishikesh-divine-escape.jpg", "description": "Yoga capital of the world and gateway to the Garhwal Himalayas"},
    {"slug": "manali", "name": "Manali", "type": "city", "parent_slug": "himachal-pradesh", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252895/roamy-vibes/packages/package_4_manali-mountain-escape.jpg", "description": "Picturesque hill station surrounded by pine forests and peaks"},
    {"slug": "ladakh", "name": "Leh Ladakh", "type": "city", "parent_slug": "ladakh-state", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252894/roamy-vibes/packages/package_3_ladakh-adventure.jpg", "description": "Mesmerizing high-altitude desert destination with Tibetan culture"},
    {"slug": "kashmir", "name": "Srinagar & Valley", "type": "city", "parent_slug": "jammu-and-kashmir", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252849/roamy-vibes/destinations/destination_4_north-india.jpg", "description": "Dal Lake houseboats, saffron fields, and snow-filled valleys"},

    # South Cities
    {"slug": "madurai", "name": "Madurai", "type": "city", "parent_slug": "tamil-nadu", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252889/roamy-vibes/destinations/destination_52_madurai.png", "description": "Ancient temple city famous for the Meenakshi Amman Temple"},
    {"slug": "rameswaram", "name": "Rameswaram", "type": "city", "parent_slug": "tamil-nadu", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252912/roamy-vibes/packages/package_16_rameswaram-spiritual-tour.jpg", "description": "Sacred island temple town connecting the Ramanathaswamy shrine"},
    {"slug": "ooty", "name": "Ooty", "type": "city", "parent_slug": "tamil-nadu", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252880/roamy-vibes/destinations/destination_19_tamil-nadu.jpg", "description": "Queen of Nilgiri Hill Stations with heritage mountain toy train"},
    {"slug": "tirupati", "name": "Tirupati", "type": "city", "parent_slug": "andhra-pradesh", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252911/roamy-vibes/packages/package_15_tirupati-temple-tour.jpg", "description": "World-famous abode of Lord Sri Venkateswara on Tirumala hills"},
    {"slug": "coorg", "name": "Coorg", "type": "city", "parent_slug": "karnataka", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "Scotland of India with lush coffee plantations and mist"},
    {"slug": "gokarna", "name": "Gokarna", "type": "city", "parent_slug": "karnataka", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "Temple-fringed beaches and laidback coastal atmosphere"},
    {"slug": "kerala", "name": "Munnar & Alleppey", "type": "city", "parent_slug": "kerala-state", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252901/roamy-vibes/packages/package_8_kerala-honeymoon-escape.jpg", "description": "Tea hills of Munnar and backwater houseboat cruises in Alleppey"},
    {"slug": "pondicherry", "name": "Pondicherry", "type": "city", "parent_slug": "pondicherry-state", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252852/roamy-vibes/destinations/destination_5_south-india.jpg", "description": "French colonial boulevards and tranquil coastal vibes"},

    # West Cities
    {"slug": "goa", "name": "Goa Beaches", "type": "city", "parent_slug": "goa-state", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252897/roamy-vibes/packages/package_5_goa-friends-special.jpg", "description": "North & South Goa beach stays, watersports, and colonial forts"},
    {"slug": "rajasthan", "name": "Jaipur & Udaipur", "type": "city", "parent_slug": "rajasthan-state", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252904/roamy-vibes/packages/package_10_rajasthan-family-tour.jpg", "description": "Pink City architecture, desert camps, and royal lake palaces"},

    # Islands Cities
    {"slug": "andaman", "name": "Port Blair & Havelock", "type": "city", "parent_slug": "andaman-and-nicobar", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252883/roamy-vibes/destinations/destination_44_andaman-and-nicobar.jpg", "description": "Radhanagar beach, scuba diving, and historical cellular jail"},

    # --- INTERNATIONAL REGIONS ---
    {"slug": "asia", "name": "Asia", "type": "region", "parent_slug": "international", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Vibrant megacities, ancient temples, and tropical retreats"},
    {"slug": "europe-region", "name": "Europe", "type": "region", "parent_slug": "international", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Alpine valleys, historic capitals, and romantic coastlines"},
    {"slug": "middle-east", "name": "Middle East", "type": "region", "parent_slug": "international", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509289/roamy-vibes/destinations/travel-1512453979798-5ea266f8880c.jpg", "description": "Futuristic skylines, desert safaris, and luxury lifestyle"},
    {"slug": "island-region", "name": "Island Escapes", "type": "region", "parent_slug": "international", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509283/roamy-vibes/destinations/travel-1507525428034-b723cf961d3e.jpg", "description": "Exotic coral atolls, overwater villas, and turquoise seas"},
    {"slug": "africa", "name": "Africa", "type": "region", "parent_slug": "international", "sort_order": 5, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509291/roamy-vibes/destinations/travel-1516426122078-c23e76319801.jpg", "description": "Wild savannas, safari expeditions, and natural wonders"},
    {"slug": "america", "name": "America", "type": "region", "parent_slug": "international", "sort_order": 6, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509283/roamy-vibes/destinations/travel-1485738422979-f5c462d49f74.jpg", "description": "Iconic cities, national parks, and diverse adventures"},
    {"slug": "pacific", "name": "Pacific", "type": "region", "parent_slug": "international", "sort_order": 7, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509283/roamy-vibes/destinations/travel-1507699622108-4be3abd695ad.jpg", "description": "Oceanic islands, fjords, and Great Barrier Reefs"},

    # --- INTERNATIONAL COUNTRIES (Lowest-level or country destinations) ---
    {"slug": "bali", "name": "Bali (Indonesia)", "type": "country", "parent_slug": "asia", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252898/roamy-vibes/packages/package_6_bali-squad-adventure.jpg", "description": "Tropical paradise with lush rice terraces and surf beaches"},
    {"slug": "thailand", "name": "Thailand", "type": "country", "parent_slug": "asia", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Land of smiles with night markets, islands, and gilded temples"},
    {"slug": "japan", "name": "Japan", "type": "country", "parent_slug": "asia", "sort_order": 3, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Harmonious blend of neon modernity, Mt. Fuji, and ancient shrines"},
    {"slug": "singapore", "name": "Singapore", "type": "country", "parent_slug": "asia", "sort_order": 4, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509284/roamy-vibes/destinations/travel-1522199710521-72d69614c702.jpg", "description": "Lion City with Marina Bay, Sentosa Island, and world-class attractions"},

    {"slug": "switzerland", "name": "Switzerland", "type": "country", "parent_slug": "europe-region", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Pristine Swiss Alps, glacier trains, and crystalline mountain lakes"},
    {"slug": "europe", "name": "Europe Highlights", "type": "country", "parent_slug": "europe-region", "sort_order": 2, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509293/roamy-vibes/destinations/travel-1488646953014-85cb44e25828.jpg", "description": "Grand multi-country European journey across Paris, Rome, and the Alps"},

    {"slug": "dubai", "name": "Dubai (UAE)", "type": "country", "parent_slug": "middle-east", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797252905/roamy-vibes/packages/package_11_dubai-explorer.jpg", "description": "Burj Khalifa, luxury dhow cruises, and thrilling desert safaris"},

    {"slug": "maldives", "name": "Maldives", "type": "country", "parent_slug": "island-region", "sort_order": 1, "image_url": "https://res.cloudinary.com/wmra6iks/image/upload/v1797509283/roamy-vibes/destinations/travel-1507525428034-b723cf961d3e.jpg", "description": "World-class private atoll water villas and coral lagoons"}
]

def seed_and_migrate():
    migrate_schema()
    db = SessionLocal()
    try:
        # 1. Map existing destinations by slug and ID
        existing_dests = db.query(Destination).all()
        dest_by_slug = {d.slug: d for d in existing_dests}
        print(f"Existing destinations in DB: {len(existing_dests)}")

        # 2. Upsert tree nodes in hierarchical order (parents first)
        # Sort nodes so parents with parent_slug=None or already created are processed
        created_count = 0
        updated_count = 0

        # Iteratively insert or update so parents exist
        remaining = list(TREE_DEFINITION)
        resolved_slugs = set(dest_by_slug.keys())

        # Process nodes
        for node in TREE_DEFINITION:
            slug = node["slug"]
            parent_slug = node["parent_slug"]
            parent_id = None
            if parent_slug:
                parent_dest = db.query(Destination).filter_by(slug=parent_slug).first()
                if parent_dest:
                    parent_id = parent_dest.id

            dest = db.query(Destination).filter_by(slug=slug).first()
            if not dest:
                dest = Destination(
                    slug=slug,
                    name=node["name"],
                    type=node["type"],
                    parent_id=parent_id,
                    image_url=node.get("image_url", ""),
                    description=node.get("description", ""),
                    sort_order=node.get("sort_order", 0),
                    is_active=True
                )
                db.add(dest)
                db.flush()
                dest_by_slug[slug] = dest
                created_count += 1
            else:
                dest.name = node["name"]
                dest.type = node["type"]
                dest.parent_id = parent_id
                if node.get("image_url") and not dest.image_url:
                    dest.image_url = node["image_url"]
                if node.get("description"):
                    dest.description = node["description"]
                dest.sort_order = node.get("sort_order", 0)
                dest.is_active = True
                updated_count += 1
                db.flush()

        db.commit()
        print(f"Hierarchical tree seeded: {created_count} created, {updated_count} updated.")

        # 3. Re-link packages to the lowest-level city / country node
        # Ensure Package 10 (Rajasthan Family Tour) has its destination set
        pkgs = db.query(Package).all()
        linked_count = 0
        for p in pkgs:
            # Map by slug or title if destination_id is None
            if not p.destination_id or p.destination_id is None:
                if "rajasthan" in p.slug:
                    target = db.query(Destination).filter_by(slug="rajasthan").first()
                    if target:
                        p.destination_id = target.id
                        linked_count += 1
                elif "kerala" in p.slug:
                    target = db.query(Destination).filter_by(slug="kerala").first()
                    if target:
                        p.destination_id = target.id
                        linked_count += 1
            else:
                # Ensure existing destination_id points to active lowest-level node
                current_dest = db.query(Destination).filter_by(id=p.destination_id).first()
                if current_dest and current_dest.slug in dest_by_slug:
                    # Already linked to valid slug
                    linked_count += 1

        db.commit()
        print(f"Package destination links verified. Total packages: {len(pkgs)}")

    finally:
        db.close()

if __name__ == "__main__":
    seed_and_migrate()
