"""
compare.py — Historical comparison engine for CompeteTrack AI.

Compares two product snapshots and produces a structured change report
covering price movements, feature additions/removals, and description
edits. The report is consumed by both the UI and the AI insights module.
"""

import difflib
from typing import Dict, Any, Optional, List

from utils import parse_features, format_currency


# ──────────────────────  Public Interface  ──────────────────────

def compare_snapshots(old: Optional[Dict[str, Any]],
                      new: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compare two snapshot dicts and return a structured change report.

    Returns:
        {
            "has_changes":       bool,
            "price_change":      { ... } | None,
            "feature_changes":   { ... } | None,
            "description_change": { ... } | None,
            "summary":           str,          # 1-line human summary
            "changes_list":      [str, ...],   # bullet-point list
        }
    """
    if old is None or new is None:
        return {
            "has_changes":       False,
            "price_change":      None,
            "feature_changes":   None,
            "description_change": None,
            "summary":           "Not enough snapshots to compare.",
            "changes_list":      [],
        }

    price_chg    = _compare_price(old.get("price"), new.get("price"))
    feature_chg  = _compare_features(old.get("features"), new.get("features"))
    desc_chg     = _compare_description(old.get("description"),
                                        new.get("description"))

    has_changes = any([
        price_chg and price_chg["changed"],
        feature_chg and feature_chg["changed"],
        desc_chg and desc_chg["changed"],
    ])

    changes_list = _build_changes_list(price_chg, feature_chg, desc_chg)
    summary      = _build_summary(price_chg, feature_chg, desc_chg)

    return {
        "has_changes":        has_changes,
        "price_change":       price_chg,
        "feature_changes":    feature_chg,
        "description_change": desc_chg,
        "summary":            summary,
        "changes_list":       changes_list,
    }


# ──────────────────────  Price Comparison  ──────────────────────

def _compare_price(old_price: Optional[float],
                   new_price: Optional[float]) -> Dict[str, Any]:
    """Detect price changes and compute delta / percentage."""
    if old_price is None and new_price is None:
        return {"changed": False, "old": None, "new": None,
                "delta": 0, "pct": 0, "direction": "unchanged"}

    if old_price is None or new_price is None:
        return {
            "changed":   True,
            "old":       old_price,
            "new":       new_price,
            "delta":     0,
            "pct":       0,
            "direction": "new" if old_price is None else "removed",
        }

    delta = round(new_price - old_price, 2)
    pct   = round((delta / old_price) * 100, 2) if old_price != 0 else 0.0

    if delta > 0:
        direction = "increase"
    elif delta < 0:
        direction = "decrease"
    else:
        direction = "unchanged"

    return {
        "changed":   delta != 0,
        "old":       old_price,
        "new":       new_price,
        "delta":     delta,
        "pct":       pct,
        "direction": direction,
    }


# ──────────────────────  Feature Comparison  ──────────────────────

def _compare_features(old_features: Optional[str],
                      new_features: Optional[str]) -> Dict[str, Any]:
    """Detect features added, removed, or kept unchanged."""
    old_list = set(parse_features(old_features))
    new_list = set(parse_features(new_features))

    added   = sorted(new_list - old_list)
    removed = sorted(old_list - new_list)
    kept    = sorted(old_list & new_list)

    return {
        "changed":  bool(added or removed),
        "added":    added,
        "removed":  removed,
        "kept":     kept,
        "old_count": len(old_list),
        "new_count": len(new_list),
    }


# ──────────────────────  Description Comparison  ──────────────────────

def _compare_description(old_desc: Optional[str],
                         new_desc: Optional[str]) -> Dict[str, Any]:
    """Produce a unified diff and similarity ratio for descriptions."""
    old_text = (old_desc or "").strip()
    new_text = (new_desc or "").strip()

    if old_text == new_text:
        return {"changed": False, "similarity": 1.0,
                "diff_lines": [], "old_len": len(old_text),
                "new_len": len(new_text)}

    # Compute similarity ratio (0 → completely different, 1 → identical)
    ratio = difflib.SequenceMatcher(None, old_text, new_text).ratio()

    # Unified diff for display
    diff = list(difflib.unified_diff(
        old_text.splitlines(keepends=True),
        new_text.splitlines(keepends=True),
        fromfile="Previous",
        tofile="Current",
        lineterm="",
    ))

    return {
        "changed":    True,
        "similarity": round(ratio, 4),
        "diff_lines": diff,
        "old_len":    len(old_text),
        "new_len":    len(new_text),
    }


# ──────────────────────  Summary Builders  ──────────────────────

def _build_changes_list(price_chg: Dict, feature_chg: Dict,
                        desc_chg: Dict) -> List[str]:
    """Build a bullet-point list of all detected changes."""
    items: List[str] = []

    if price_chg and price_chg["changed"]:
        d = price_chg
        if d["direction"] == "increase":
            items.append(
                f"💰 Price increased from {format_currency(d['old'])} → "
                f"{format_currency(d['new'])} (+{d['pct']}%)")
        elif d["direction"] == "decrease":
            items.append(
                f"💰 Price decreased from {format_currency(d['old'])} → "
                f"{format_currency(d['new'])} ({d['pct']}%)")
        else:
            items.append("💰 Price data changed")

    if feature_chg and feature_chg["changed"]:
        if feature_chg["added"]:
            for f in feature_chg["added"][:5]:
                items.append(f"✅ Feature added: {f}")
        if feature_chg["removed"]:
            for f in feature_chg["removed"][:5]:
                items.append(f"❌ Feature removed: {f}")

    if desc_chg and desc_chg["changed"]:
        sim = desc_chg["similarity"]
        if sim < 0.5:
            items.append("📝 Description significantly rewritten "
                         f"(similarity {sim:.0%})")
        else:
            items.append("📝 Description updated "
                         f"(similarity {sim:.0%})")

    return items


def _build_summary(price_chg: Dict, feature_chg: Dict,
                   desc_chg: Dict) -> str:
    """One-liner summarising the most important change."""
    parts = []

    if price_chg and price_chg["changed"]:
        d = price_chg
        if d["direction"] == "increase":
            parts.append(f"Price ↑ {d['pct']}%")
        elif d["direction"] == "decrease":
            parts.append(f"Price ↓ {abs(d['pct'])}%")

    if feature_chg and feature_chg["changed"]:
        n_add = len(feature_chg["added"])
        n_rem = len(feature_chg["removed"])
        if n_add:
            parts.append(f"+{n_add} feature{'s' if n_add > 1 else ''}")
        if n_rem:
            parts.append(f"−{n_rem} feature{'s' if n_rem > 1 else ''}")

    if desc_chg and desc_chg["changed"]:
        parts.append("Description updated")

    return " · ".join(parts) if parts else "No changes detected."
