"""
db.py — Database module for CompeteTrack AI.

Manages all SQLite operations:
  • Product tracking and snapshot storage
  • Price history with per-source timestamps
  • Discovered products cache (from DuckDuckGo / search)

Uses WAL mode for concurrent access and foreign keys for
referential integrity. Safe to call init_db() on every startup.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any

# Database lives alongside the application files
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "competetrack.db")


def get_connection() -> sqlite3.Connection:
    """Create a database connection with row-factory support."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")       # Better concurrent reads
    conn.execute("PRAGMA foreign_keys = ON")       # Enforce FK constraints
    return conn


def init_db():
    """Initialize database schema — safe to call on every app start."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            url             TEXT    UNIQUE NOT NULL,
            name            TEXT,
            brand           TEXT,
            image_url       TEXT,
            created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_scraped_at TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS snapshots (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL,
            price       REAL,
            description TEXT,
            features    TEXT,
            scraped_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    """)

    # Index for fast snapshot lookups by product
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_snapshots_product
        ON snapshots(product_id, scraped_at DESC)
    """)

    # ── Price History table ──
    # Tracks every recorded price for a product with source info.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL,
            price       REAL    NOT NULL,
            source      TEXT    DEFAULT 'scraper',
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_price_history_product
        ON price_history(product_id, recorded_at DESC)
    """)

    # ── Discovered Products table ──
    # Caches results from DuckDuckGo / search for the Discover page.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS discovered_products (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            query        TEXT,
            name         TEXT,
            url          TEXT    UNIQUE,
            image_url    TEXT,
            price        REAL,
            rating       REAL,
            store        TEXT,
            category     TEXT,
            discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ──────────────────────────  Product CRUD  ──────────────────────────

def add_product(url: str, name: str = None, brand: str = None,
                image_url: str = None) -> int:
    """
    Insert a new product. If the URL already exists, return the
    existing product ID instead (idempotent).
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO products (url, name, brand, image_url) "
            "VALUES (?, ?, ?, ?)",
            (url, name, brand, image_url),
        )
        conn.commit()
        product_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        cursor.execute("SELECT id FROM products WHERE url = ?", (url,))
        product_id = cursor.fetchone()["id"]
    finally:
        conn.close()
    return product_id


def update_product(product_id: int, name: str = None, brand: str = None,
                   image_url: str = None):
    """Patch product metadata and touch `last_scraped_at`."""
    conn = get_connection()
    cursor = conn.cursor()

    updates, values = [], []
    if name is not None:
        updates.append("name = ?");        values.append(name)
    if brand is not None:
        updates.append("brand = ?");       values.append(brand)
    if image_url is not None:
        updates.append("image_url = ?");   values.append(image_url)

    updates.append("last_scraped_at = ?")
    values.append(datetime.now().isoformat())
    values.append(product_id)

    cursor.execute(
        f"UPDATE products SET {', '.join(updates)} WHERE id = ?", values
    )
    conn.commit()
    conn.close()


def delete_product(product_id: int):
    """Remove a product and cascade-delete its snapshots."""
    conn = get_connection()
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()


def get_all_products() -> List[Dict[str, Any]]:
    """
    Return every tracked product with its snapshot count and
    most recent price (for the dashboard table).
    """
    conn = get_connection()
    rows = conn.execute("""
        SELECT p.*,
               (SELECT COUNT(*) FROM snapshots WHERE product_id = p.id)
                   AS snapshot_count,
               (SELECT price FROM snapshots
                WHERE product_id = p.id ORDER BY scraped_at DESC LIMIT 1)
                   AS latest_price
        FROM products p
        ORDER BY p.created_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product(product_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single product by ID."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_product_by_url(url: str) -> Optional[Dict[str, Any]]:
    """Fetch a product by its URL."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM products WHERE url = ?", (url,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ──────────────────────────  Snapshot CRUD  ──────────────────────────

def add_snapshot(product_id: int, price: float = None,
                 description: str = None, features: str = None) -> int:
    """
    Record a point-in-time snapshot for the given product.
    Also writes to price_history automatically when a price is present,
    so the Price Analytics page always has data from the very first scrape.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO snapshots (product_id, price, description, features) "
        "VALUES (?, ?, ?, ?)",
        (product_id, price, description, features),
    )
    conn.commit()
    snap_id = cursor.lastrowid
    snap_time = cursor.execute(
        "SELECT scraped_at FROM snapshots WHERE id = ?", (snap_id,)
    ).fetchone()
    conn.close()

    # Auto-record price in price_history so analytics page shows it immediately
    if price is not None:
        recorded_at = snap_time[0] if snap_time else None
        _conn = get_connection()
        try:
            if recorded_at:
                _conn.execute(
                    "INSERT INTO price_history (product_id, price, source, recorded_at) "
                    "VALUES (?, ?, ?, ?)",
                    (product_id, price, "scraper", recorded_at),
                )
            else:
                _conn.execute(
                    "INSERT INTO price_history (product_id, price, source) VALUES (?, ?, ?)",
                    (product_id, price, "scraper"),
                )
            _conn.commit()
        except Exception:
            pass  # Non-fatal — analytics page will backfill via snapshots anyway
        finally:
            _conn.close()

    return snap_id


def get_snapshots(product_id: int) -> List[Dict[str, Any]]:
    """All snapshots for a product, chronologically ascending."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM snapshots WHERE product_id = ? ORDER BY scraped_at ASC",
        (product_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_snapshot(product_id: int) -> Optional[Dict[str, Any]]:
    """Most recent snapshot for a product."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM snapshots WHERE product_id = ? "
        "ORDER BY scraped_at DESC LIMIT 1",
        (product_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_previous_snapshot(product_id: int) -> Optional[Dict[str, Any]]:
    """Second-most-recent snapshot (for comparison)."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM snapshots WHERE product_id = ? "
        "ORDER BY scraped_at DESC LIMIT 1 OFFSET 1",
        (product_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_snapshots_with_products() -> List[Dict[str, Any]]:
    """All snapshots joined with product metadata (for global timeline)."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT s.*, p.name AS product_name, p.brand, p.url
        FROM snapshots s
        JOIN products p ON s.product_id = p.id
        ORDER BY s.scraped_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ──────────────────────────  Price History  ──────────────────────────

def add_price_history(product_id: int, price: float,
                      source: str = "scraper") -> int:
    """Record a price data point in the dedicated price_history table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO price_history (product_id, price, source) VALUES (?, ?, ?)",
        (product_id, price, source),
    )
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def get_price_history(product_id: int,
                      days: int = None) -> List[Dict[str, Any]]:
    """
    Fetch price history for a product, optionally limited to the last N days.
    Returns records ordered chronologically ascending.
    """
    conn = get_connection()
    if days:
        rows = conn.execute("""
            SELECT * FROM price_history
            WHERE product_id = ?
              AND recorded_at >= datetime('now', ? || ' days')
            ORDER BY recorded_at ASC
        """, (product_id, f"-{days}")).fetchall()
    else:
        rows = conn.execute("""
            SELECT * FROM price_history
            WHERE product_id = ?
            ORDER BY recorded_at ASC
        """, (product_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_price_stats(product_id: int) -> Dict[str, Any]:
    """Return min, max, latest price and data point count from price_history."""
    conn = get_connection()
    row = conn.execute("""
        SELECT
            MIN(price)  AS min_price,
            MAX(price)  AS max_price,
            (SELECT price FROM price_history
             WHERE product_id = ? ORDER BY recorded_at DESC LIMIT 1)
                        AS current_price,
            COUNT(*)    AS data_points
        FROM price_history
        WHERE product_id = ?
    """, (product_id, product_id)).fetchone()
    conn.close()
    return dict(row) if row else {}


# ──────────────────────────  Discovered Products  ──────────────────────────

def save_discovered_product(query: str, name: str, url: str,
                            image_url: str = None, price: float = None,
                            rating: float = None, store: str = None,
                            category: str = None) -> Optional[int]:
    """Cache a discovered product. Skips silently if URL already exists."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO discovered_products
                (query, name, url, image_url, price, rating, store, category)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (query, name, url, image_url, price, rating, store, category))
        conn.commit()
        return cursor.lastrowid
    except Exception:
        return None
    finally:
        conn.close()


def get_discovered_products(query: str = None,
                            limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieve discovered products, optionally filtered by query string."""
    conn = get_connection()
    if query:
        rows = conn.execute("""
            SELECT * FROM discovered_products
            WHERE lower(query) LIKE lower(?)
            ORDER BY discovered_at DESC LIMIT ?
        """, (f"%{query}%", limit)).fetchall()
    else:
        rows = conn.execute("""
            SELECT * FROM discovered_products
            ORDER BY discovered_at DESC LIMIT ?
        """, (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
