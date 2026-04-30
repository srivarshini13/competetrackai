"""
utils.py — Shared utilities for CompeteTrack AI.

Provides URL validation, currency formatting, feature parsing,
and environment helpers used across the application.
"""

import os
import re
from urllib.parse import urlparse
from typing import List, Optional
from dotenv import load_dotenv

# Load .env file on import so every module can read environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))


# ──────────────────────  URL Validation  ──────────────────────

def validate_url(url: str) -> bool:
    """
    Check that *url* looks like a valid HTTP(S) web address.
    Returns False for empty strings, missing schemes, or bare domains
    without a TLD.
    """
    if not url or not url.strip():
        return False
    try:
        parsed = urlparse(url.strip())
        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and "." in parsed.netloc          # at least one dot → has TLD
        )
    except Exception:
        return False


def clean_url(url: str) -> str:
    """Trim whitespace and strip trailing slashes for consistency."""
    return url.strip().rstrip("/")


# ──────────────────────  Formatting Helpers  ──────────────────────

def format_currency(amount: Optional[float], currency: str = "$") -> str:
    """Pretty-print a price value. Returns 'N/A' if *amount* is None."""
    if amount is None:
        return "N/A"
    return f"{currency}{amount:,.2f}"


def format_price_change(old_price: Optional[float],
                        new_price: Optional[float]) -> str:
    """
    Return a human-readable string describing a price delta, e.g.
    '↓ $5.00 (−10.0%)' or '↑ $2.50 (+5.3%)'.
    """
    if old_price is None or new_price is None:
        return "N/A"
    delta = new_price - old_price
    if old_price == 0:
        pct = 0.0
    else:
        pct = (delta / old_price) * 100
    arrow = "↑" if delta > 0 else "↓" if delta < 0 else "→"
    sign  = "+" if delta > 0 else ""
    return f"{arrow} ${abs(delta):,.2f} ({sign}{pct:.1f}%)"


# ──────────────────────  Feature Parsing  ──────────────────────

def parse_features(features_str: Optional[str]) -> List[str]:
    """
    Split a pipe-delimited feature string into a clean list.
    Handles None, empty strings, and stray whitespace.

        >>> parse_features("8GB RAM | 256GB SSD | WiFi 6")
        ['8GB RAM', '256GB SSD', 'WiFi 6']
    """
    if not features_str:
        return []
    return [f.strip() for f in features_str.split("|") if f.strip()]


def features_to_str(features: List[str]) -> str:
    """Join a list of features back into a pipe-delimited string."""
    return " | ".join(features)


# ──────────────────────  Text Utilities  ──────────────────────

def truncate(text: str, max_len: int = 200) -> str:
    """Shorten *text* to *max_len* characters, adding '…' if truncated."""
    if not text:
        return ""
    text = text.strip()
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def clean_text(text: Optional[str]) -> str:
    """Collapse whitespace and strip HTML remnants from scraped text."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)       # strip HTML tags
    text = re.sub(r"\s+", " ", text)            # collapse whitespace
    return text.strip()


# ──────────────────────  Environment Helpers  ──────────────────────

def get_env(key: str, default: str = "") -> str:
    """Read an environment variable with a fallback default."""
    return os.getenv(key, default)


def has_api_key(key: str) -> bool:
    """Return True if the env var exists and is not a placeholder."""
    val = os.getenv(key, "")
    return bool(val) and not val.startswith("your_")
