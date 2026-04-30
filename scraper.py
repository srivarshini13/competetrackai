"""
scraper.py — Product scraper for CompeteTrack AI.

Extraction strategy (in priority order):
  1. Firecrawl API  — if an API key is configured
  2. BeautifulSoup  — intelligent fallback that tries:
       a. JSON-LD structured data (schema.org/Product)
       b. Open Graph meta tags
       c. Common e-commerce CSS selectors
       d. <title> / <meta description> last resort
"""

import json
import re
import logging
from typing import Dict, Optional, Any

import requests
from bs4 import BeautifulSoup

from utils import get_env, has_api_key, clean_text, clean_url

logger = logging.getLogger(__name__)

# ──────────────────────  Public Interface  ──────────────────────

def scrape_product(url: str) -> Dict[str, Any]:
    """
    Scrape a product page and return a normalised dict:

        {
            "name":        str | None,
            "brand":       str | None,
            "price":       float | None,
            "description": str | None,
            "features":    str | None,   # pipe-delimited
            "image_url":   str | None,
            "source":      "firecrawl" | "beautifulsoup",
            "success":     bool,
            "error":       str | None,
        }
    """
    url = clean_url(url)

    # Strategy 1: Firecrawl (preferred)
    if has_api_key("FIRECRAWL_API_KEY"):
        try:
            result = _scrape_firecrawl(url)
            if result.get("success"):
                return result
            logger.warning("Firecrawl failed — falling back to BS4: %s",
                           result.get("error"))
        except Exception as exc:
            logger.warning("Firecrawl exception — falling back to BS4: %s", exc)

    # Strategy 2: BeautifulSoup fallback
    return _scrape_beautifulsoup(url)


# ──────────────────────  Firecrawl Backend  ──────────────────────

def _scrape_firecrawl(url: str) -> Dict[str, Any]:
    """Use the Firecrawl REST API to scrape and extract product data."""
    api_key = get_env("FIRECRAWL_API_KEY")
    base = "https://api.firecrawl.dev/v1"

    try:
        resp = requests.post(
            f"{base}/scrape",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "url": url,
                "formats": ["markdown", "html"],
                "timeout": 30000,
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()

        if not data.get("success"):
            return _empty_result("firecrawl",
                                 error=data.get("error", "Unknown Firecrawl error"))

        html = data.get("data", {}).get("html", "")
        markdown = data.get("data", {}).get("markdown", "")
        metadata = data.get("data", {}).get("metadata", {})

        # Extract via JSON-LD first, enrich with metadata
        product = _extract_from_html(html) if html else {}

        product.setdefault("name",
                           metadata.get("title") or metadata.get("og:title"))
        product.setdefault("description",
                           metadata.get("description") or
                           metadata.get("og:description"))
        product.setdefault("image_url", metadata.get("og:image"))

        # If markdown available and no description yet, use first paragraph
        if not product.get("description") and markdown:
            product["description"] = clean_text(markdown[:500])

        return _normalise(product, source="firecrawl")

    except requests.RequestException as exc:
        return _empty_result("firecrawl", error=str(exc))


# ──────────────────────  BeautifulSoup Backend  ──────────────────────

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def _scrape_beautifulsoup(url: str) -> Dict[str, Any]:
    """Fetch the page with requests and parse with BeautifulSoup."""
    try:
        resp = requests.get(url, headers=_HEADERS, timeout=30,
                            allow_redirects=True)
        resp.raise_for_status()
        html = resp.text
        product = _extract_from_html(html)
        return _normalise(product, source="beautifulsoup")
    except requests.RequestException as exc:
        return _empty_result("beautifulsoup", error=str(exc))


# ──────────────────────  HTML Extraction Logic  ──────────────────────

def _extract_from_html(html: str) -> Dict[str, Any]:
    """
    Try multiple extraction strategies on raw HTML, merging results.
    Returns a dict with keys: name, brand, price, description,
    features, image_url.
    """
    soup = BeautifulSoup(html, "lxml")
    product: Dict[str, Any] = {}

    # ── 1. JSON-LD Structured Data (most reliable) ──
    _merge(product, _extract_jsonld(soup))

    # ── 2. Open Graph / Meta tags ──
    _merge(product, _extract_meta(soup))

    # ── 3. Common CSS selectors ──
    _merge(product, _extract_selectors(soup))

    # ── 4. Fallback to <title> ──
    if not product.get("name"):
        title_tag = soup.find("title")
        if title_tag:
            product["name"] = clean_text(title_tag.get_text())

    return product


def _extract_jsonld(soup: BeautifulSoup) -> Dict[str, Any]:
    """Parse JSON-LD blocks looking for schema.org/Product."""
    result: Dict[str, Any] = {}
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except (json.JSONDecodeError, TypeError):
            continue

        # Handle @graph arrays
        items = data if isinstance(data, list) else [data]
        if isinstance(data, dict) and "@graph" in data:
            items = data["@graph"]

        for item in items:
            if not isinstance(item, dict):
                continue
            item_type = item.get("@type", "")
            if isinstance(item_type, list):
                item_type = " ".join(item_type)
            if "Product" not in item_type:
                continue

            result["name"] = item.get("name")
            result["description"] = clean_text(
                item.get("description", ""))

            # Brand
            brand = item.get("brand")
            if isinstance(brand, dict):
                result["brand"] = brand.get("name")
            elif isinstance(brand, str):
                result["brand"] = brand

            # Price from offers
            offers = item.get("offers", item.get("offer", {}))
            if isinstance(offers, list):
                offers = offers[0] if offers else {}
            if isinstance(offers, dict):
                price = offers.get("price") or offers.get("lowPrice")
                if price is not None:
                    result["price"] = _parse_price(str(price))

            # Image
            img = item.get("image")
            if isinstance(img, list):
                img = img[0] if img else None
            if isinstance(img, dict):
                img = img.get("url")
            result["image_url"] = img

            # Features / additional properties
            features = []
            for prop in item.get("additionalProperty", []):
                if isinstance(prop, dict):
                    name = prop.get("name", "")
                    value = prop.get("value", "")
                    features.append(f"{name}: {value}")
            if features:
                result["features"] = " | ".join(features)

            break  # use first Product found
    return result


def _extract_meta(soup: BeautifulSoup) -> Dict[str, Any]:
    """Extract from Open Graph and standard meta tags."""
    result: Dict[str, Any] = {}

    def meta(prop: str) -> Optional[str]:
        tag = soup.find("meta", attrs={"property": prop})
        if not tag:
            tag = soup.find("meta", attrs={"name": prop})
        return tag.get("content") if tag else None

    result["name"] = meta("og:title")
    result["description"] = clean_text(
        meta("og:description") or meta("description") or "")
    result["image_url"] = meta("og:image")

    # price meta tags (used by some e-commerce platforms)
    price = meta("product:price:amount") or meta("og:price:amount")
    if price:
        result["price"] = _parse_price(price)

    brand = meta("product:brand") or meta("og:brand")
    if brand:
        result["brand"] = brand

    return result


def _extract_selectors(soup: BeautifulSoup) -> Dict[str, Any]:
    """
    Try common CSS selectors / HTML patterns found on popular
    e-commerce sites (Amazon, Shopify, WooCommerce, etc.).
    """
    result: Dict[str, Any] = {}

    # ── Product name ──
    name_selectors = [
        "#productTitle",                          # Amazon
        "h1.product-title",                       # Generic
        "h1.product_title",                       # WooCommerce
        "h1.product-name",                        # Shopify
        "[data-testid='product-title']",
        "h1[itemprop='name']",
        ".product-info h1",
        "h1",                                     # last resort
    ]
    for sel in name_selectors:
        el = soup.select_one(sel)
        if el and el.get_text(strip=True):
            result["name"] = clean_text(el.get_text())
            break

    # ── Price ──
    price_selectors = [
        ".a-price .a-offscreen",                  # Amazon
        "#priceblock_ourprice",                    # Amazon classic
        "#priceblock_dealprice",                   # Amazon deal
        "span.price",                             # Shopify
        "p.price",                                # WooCommerce
        ".product-price",
        "[data-testid='product-price']",
        "span[itemprop='price']",
        ".price-current",                         # Newegg
        ".sale-price",
        ".current-price",
    ]
    for sel in price_selectors:
        el = soup.select_one(sel)
        if el:
            price_text = el.get("content") or el.get_text(strip=True)
            parsed = _parse_price(price_text)
            if parsed is not None:
                result["price"] = parsed
                break

    # ── Brand ──
    brand_selectors = [
        "#bylineInfo",                            # Amazon
        "a.brand",
        "[itemprop='brand']",
        ".product-brand",
        ".brand-name",
    ]
    for sel in brand_selectors:
        el = soup.select_one(sel)
        if el and el.get_text(strip=True):
            result["brand"] = clean_text(el.get_text())
            break

    # ── Description ──
    desc_selectors = [
        "#productDescription",                    # Amazon
        "#feature-bullets",                       # Amazon bullets
        ".product-description",
        "[itemprop='description']",
        ".product__description",
        ".woocommerce-product-details__short-description",
    ]
    for sel in desc_selectors:
        el = soup.select_one(sel)
        if el and el.get_text(strip=True):
            result["description"] = clean_text(el.get_text())
            break

    # ── Features (list items) ──
    feature_selectors = [
        "#feature-bullets ul li",                 # Amazon
        ".product-features li",
        ".specifications li",
        ".product-specs li",
    ]
    for sel in feature_selectors:
        items = soup.select(sel)
        if items:
            feats = [clean_text(li.get_text()) for li in items[:15]
                     if li.get_text(strip=True)]
            if feats:
                result["features"] = " | ".join(feats)
            break

    # ── Image ──
    img_selectors = [
        "#landingImage",                          # Amazon
        "#imgBlkFront",                           # Amazon
        ".product-image img",
        "[data-testid='product-image'] img",
        "img.product-featured-image",
        "img[itemprop='image']",
    ]
    for sel in img_selectors:
        el = soup.select_one(sel)
        if el:
            result["image_url"] = (
                el.get("src") or el.get("data-src") or el.get("data-old-hires")
            )
            break

    return result


# ──────────────────────  Helpers  ──────────────────────

def _parse_price(text: str) -> Optional[float]:
    """
    Extract a numeric price from text like '$29.99', '₹1,299.00',
    '29.99 USD', etc.
    """
    if not text:
        return None
    # Remove currency symbols and thousands separators, keep decimals
    cleaned = re.sub(r"[^\d.]", "", text.replace(",", ""))
    try:
        return round(float(cleaned), 2)
    except (ValueError, TypeError):
        return None


def _merge(target: Dict, source: Dict):
    """Merge *source* into *target*, keeping existing non-None values."""
    for k, v in source.items():
        if v and not target.get(k):
            target[k] = v


def _normalise(product: Dict[str, Any], source: str) -> Dict[str, Any]:
    """Ensure every expected key exists and tag with source/success."""
    return {
        "name":        product.get("name"),
        "brand":       product.get("brand"),
        "price":       product.get("price"),
        "description": product.get("description"),
        "features":    product.get("features"),
        "image_url":   product.get("image_url"),
        "source":      source,
        "success":     bool(product.get("name") or product.get("price")),
        "error":       None,
    }


def _empty_result(source: str, error: str = None) -> Dict[str, Any]:
    """Return a failure result with all keys present."""
    return {
        "name": None, "brand": None, "price": None,
        "description": None, "features": None, "image_url": None,
        "source": source, "success": False, "error": error,
    }
