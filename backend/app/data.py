"""
Mock ecommerce data: product catalog + a synthetic panel of users with
browsing/purchase history. In a real system this would live in Postgres
and a clickstream store (e.g. Kafka -> warehouse); here it's in-memory so
the whole project runs with zero external infra.
"""
import random

CATEGORIES = ["audio", "wearables", "home", "outdoors", "office", "kitchen"]

PRODUCTS = [
    {"id": 1, "name": "Aureal Wireless Earbuds", "category": "audio", "price": 89.99,
     "tags": ["wireless", "noise-cancelling", "compact"],
     "description": "Compact earbuds with active noise cancellation and 30hr battery life."},
    {"id": 2, "name": "Bassline Studio Headphones", "category": "audio", "price": 149.99,
     "tags": ["over-ear", "studio", "wired"],
     "description": "Reference-grade over-ear headphones tuned for studio monitoring."},
    {"id": 3, "name": "Pulse Fitness Tracker", "category": "wearables", "price": 59.99,
     "tags": ["fitness", "heart-rate", "waterproof"],
     "description": "Slim fitness band with continuous heart-rate and sleep tracking."},
    {"id": 4, "name": "Chrono Smart Watch", "category": "wearables", "price": 219.99,
     "tags": ["smartwatch", "gps", "fitness"],
     "description": "GPS smartwatch with 10-day battery and offline maps."},
    {"id": 5, "name": "Ember Desk Lamp", "category": "home", "price": 44.99,
     "tags": ["lighting", "adjustable", "minimal"],
     "description": "Adjustable LED desk lamp with warm/cool dimming."},
    {"id": 6, "name": "Loft Ceramic Planter Set", "category": "home", "price": 34.99,
     "tags": ["decor", "ceramic", "set-of-3"],
     "description": "Set of 3 minimalist ceramic planters for small indoor plants."},
    {"id": 7, "name": "Trailhead 30L Backpack", "category": "outdoors", "price": 79.99,
     "tags": ["hiking", "durable", "water-resistant"],
     "description": "30L hiking backpack with water-resistant shell and hip belt."},
    {"id": 8, "name": "Summit Insulated Bottle", "category": "outdoors", "price": 24.99,
     "tags": ["insulated", "steel", "24hr-cold"],
     "description": "Double-walled steel bottle, keeps drinks cold for 24 hours."},
    {"id": 9, "name": "Cursive Mechanical Keyboard", "category": "office", "price": 129.99,
     "tags": ["mechanical", "hot-swappable", "quiet"],
     "description": "Hot-swappable mechanical keyboard with quiet tactile switches."},
    {"id": 10, "name": "Anchor Standing Desk Converter", "category": "office", "price": 159.99,
     "tags": ["ergonomic", "adjustable", "desk"],
     "description": "Sit-stand desk converter with gas-spring height adjustment."},
    {"id": 11, "name": "Simmer 6qt Dutch Oven", "category": "kitchen", "price": 94.99,
     "tags": ["cast-iron", "enameled", "oven-safe"],
     "description": "Enameled cast-iron dutch oven, oven-safe to 500F."},
    {"id": 12, "name": "Grind Pro Coffee Burr Mill", "category": "kitchen", "price": 69.99,
     "tags": ["coffee", "burr-grinder", "adjustable"],
     "description": "Conical burr grinder with 15 grind settings for pour-over to espresso."},
    {"id": 13, "name": "Aureal Bluetooth Speaker", "category": "audio", "price": 54.99,
     "tags": ["portable", "waterproof", "bluetooth"],
     "description": "Palm-sized waterproof speaker with 12 hours of playback."},
    {"id": 14, "name": "Flux Ring Light", "category": "home", "price": 39.99,
     "tags": ["lighting", "content", "adjustable"],
     "description": "10-inch ring light with tripod for calls and content creation."},
    {"id": 15, "name": "Ridgeline Trekking Poles", "category": "outdoors", "price": 44.99,
     "tags": ["hiking", "collapsible", "aluminum"],
     "description": "Collapsible aluminum trekking poles with cork grips."},
    {"id": 16, "name": "Keystroke Wrist Rest", "category": "office", "price": 19.99,
     "tags": ["ergonomic", "memory-foam", "desk"],
     "description": "Memory-foam wrist rest for keyboard and mouse."},
]

PRODUCTS_BY_ID = {p["id"]: p for p in PRODUCTS}


def _gen_synthetic_users(n=250, seed=42):
    """
    Build a synthetic panel of users, each with a category affinity and a
    resulting browse/purchase history. This stands in for warehouse tables
    like `events.page_view` and `orders.line_item` in a real deployment.
    """
    rng = random.Random(seed)
    users = []
    for uid in range(1, n + 1):
        primary_cat = rng.choice(CATEGORIES)
        secondary_cat = rng.choice([c for c in CATEGORIES if c != primary_cat])
        pool = [p for p in PRODUCTS if p["category"] in (primary_cat, secondary_cat)]
        if not pool:
            pool = PRODUCTS

        n_viewed = rng.randint(2, 6)
        viewed = rng.sample(pool, min(n_viewed, len(pool)))
        n_purchased = rng.randint(0, min(2, len(viewed)))
        purchased = rng.sample(viewed, n_purchased) if n_purchased else []

        users.append({
            "id": uid,
            "primary_category": primary_cat,
            "secondary_category": secondary_cat,
            "viewed_ids": [p["id"] for p in viewed],
            "purchased_ids": [p["id"] for p in purchased],
        })
    return users


SYNTHETIC_USERS = _gen_synthetic_users()
USERS_BY_ID = {u["id"]: u for u in SYNTHETIC_USERS}

# A handful of "demo" users the frontend can log in as, with human-readable
# framing, so the UI has something concrete to show off.
DEMO_USERS = {
    101: {"id": 101, "name": "Guest — Outdoors shopper", "primary_category": "outdoors",
          "secondary_category": "kitchen",
          "viewed_ids": [7, 8, 15, 11], "purchased_ids": [8]},
    102: {"id": 102, "name": "Guest — Home office upgrader", "primary_category": "office",
          "secondary_category": "home",
          "viewed_ids": [9, 10, 16, 5], "purchased_ids": [16]},
    103: {"id": 103, "name": "Guest — Audio enthusiast", "primary_category": "audio",
          "secondary_category": "wearables",
          "viewed_ids": [1, 2, 13, 4], "purchased_ids": [1]},
}
USERS_BY_ID.update(DEMO_USERS)
