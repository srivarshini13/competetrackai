"""
demo_data.py — Seed demo products with realistic 6-month price history.
Run once: python demo_data.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import db
from datetime import datetime, timedelta

def seed():
    db.init_db()

    PRODUCTS = [
        {
            "name": "Apple iPhone 16 Pro 256GB",
            "brand": "Apple",
            "url": "https://www.amazon.com/dp/demo-iphone16pro",
            "image_url": "https://store.storeimages.cdn-apple.com/4982/as-images.apple.com/is/iphone-16-pro-finish-select-202409-6-3inch-deserttitanium?wid=200",
            "description": "A18 Pro chip, 48MP camera, titanium design, iOS 18.",
            "prices": [999,999,989,979,969,959,949,939,929,919,909,899,889,879,869,859],
        },
        {
            "name": "Samsung Galaxy S25 Ultra",
            "brand": "Samsung",
            "url": "https://www.amazon.com/dp/demo-s25ultra",
            "image_url": None,
            "description": "Snapdragon 8 Elite, 200MP camera, built-in S Pen, 6.9-inch display.",
            "prices": [1299,1299,1289,1279,1269,1259,1249,1239,1229,1219,1209,1199,1189,1179,1169,1159],
        },
        {
            "name": "Sony WH-1000XM5 Headphones",
            "brand": "Sony",
            "url": "https://www.amazon.com/dp/demo-sonyxm5",
            "image_url": None,
            "description": "Industry-leading noise cancellation, 30-hr battery, multipoint connection.",
            "prices": [349,349,329,319,299,289,279,289,299,279,269,259,269,279,269,259],
        },
        {
            "name": "Dell XPS 15 Laptop i7",
            "brand": "Dell",
            "url": "https://www.amazon.com/dp/demo-dellxps15",
            "image_url": None,
            "description": "Intel Core i7-13700H, NVIDIA RTX 4060, 16GB RAM, 512GB SSD.",
            "prices": [1599,1579,1549,1519,1499,1479,1449,1419,1399,1379,1349,1329,1309,1289,1269,1249],
        },
        {
            "name": "Apple MacBook Air 15 M3",
            "brand": "Apple",
            "url": "https://www.amazon.com/dp/demo-macbookairm3",
            "image_url": None,
            "description": "Apple M3 chip, 15.3-inch Liquid Retina display, 18-hr battery, 8GB RAM.",
            "prices": [1299,1299,1299,1289,1289,1279,1279,1269,1269,1259,1259,1249,1249,1249,1239,1239],
        },
        {
            "name": "ASUS ROG Zephyrus G14",
            "brand": "ASUS",
            "url": "https://www.amazon.com/dp/demo-asusrogg14",
            "image_url": None,
            "description": "AMD Ryzen 9, RTX 4070, 14-inch OLED 120Hz, 32GB RAM.",
            "prices": [1599,1599,1599,1499,1499,1499,1599,1599,1399,1399,1399,1599,1599,1499,1499,1499],
        },
        {
            "name": "Samsung Odyssey G9 Monitor",
            "brand": "Samsung",
            "url": "https://www.amazon.com/dp/demo-odysseyg9",
            "image_url": None,
            "description": "49-inch Dual QHD, 240Hz, 1ms, Curved Gaming Monitor.",
            "prices": [1199,1149,1099,1049,999,1099,1199,1099,999,899,949,999,1099,999,899,799],
        },
        {
            "name": "Google Pixel Watch 3",
            "brand": "Google",
            "url": "https://www.amazon.com/dp/demo-pixelwatch3",
            "image_url": None,
            "description": "Advanced health tracking, Wear OS 5, 24-hr battery, 45mm.",
            "prices": [349,349,349,329,329,329,299,299,299,349,349,349,319,319,319,299],
        },
        {
            "name": "Nintendo Switch OLED",
            "brand": "Nintendo",
            "url": "https://www.amazon.com/dp/demo-nintendoswitcholed",
            "image_url": None,
            "description": "7-inch OLED screen, 64GB storage, enhanced audio.",
            "prices": [349,349,349,349,349,339,339,339,329,329,329,349,349,349,349,349],
        },
    ]

    # 16 price points over ~6 months (bi-weekly)
    now = datetime.now()
    interval_days = 12  # ~6 months spread

    added = 0
    skipped = 0
    for p in PRODUCTS:
        existing = db.get_product_by_url(p["url"])
        if existing:
            skipped += 1
            continue

        pid = db.add_product(
            url=p["url"],
            name=p["name"],
            brand=p["brand"],
            image_url=p.get("image_url"),
        )

        for i, price in enumerate(p["prices"]):
            days_ago = (len(p["prices"]) - 1 - i) * interval_days
            ts = (now - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")

            # Write snapshot
            conn = db.get_connection()
            conn.execute(
                "INSERT INTO snapshots (product_id, price, description, scraped_at) VALUES (?,?,?,?)",
                (pid, price, p["description"], ts),
            )
            # Write price_history
            conn.execute(
                "INSERT INTO price_history (product_id, price, source, recorded_at) VALUES (?,?,?,?)",
                (pid, price, "demo", ts),
            )
            conn.commit()
            conn.close()

        db.update_product(pid, name=p["name"], brand=p["brand"],
                          image_url=p.get("image_url"))
        added += 1
        print(f"  [OK] Added: {p['name']}")

    print(f"\nDone! {added} products added, {skipped} already existed.")

if __name__ == "__main__":
    seed()
