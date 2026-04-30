"""
ai_insights.py — AI-powered competitive insight generator for CompeteTrack AI.

Now delegates to the unified ai/providers module which supports:
  • Google Gemini  (gemini-2.0-flash)
  • OpenAI         (gpt-4o-mini)
  • Groq            (llama-3.3-70b)
  • HuggingFace     (Mistral-7B)

This module is kept for backward-compatibility with existing pages.
"""

import logging
from typing import Dict, Any, Optional, List

from utils import get_env, has_api_key, format_currency

logger = logging.getLogger(__name__)


# ──────────────────────  Public Interface  ──────────────────────

def generate_insights(
    product: Dict[str, Any],
    comparison: Dict[str, Any],
    snapshots: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Generate an AI-powered competitive insight for a tracked product.

    Args:
        product:    Product dict from the DB (name, brand, url, etc.)
        comparison: Output of compare.compare_snapshots()
        snapshots:  Full snapshot history (optional, for trend context)

    Returns:
        A markdown-formatted insight string, or a helpful error message.
    """
    # Build the prompt shared by all backends
    prompt = _build_prompt(product, comparison, snapshots)

    # Delegate to the unified multi-provider system
    try:
        from ai.providers import generate_insights as _gen
        return _gen(prompt)
    except Exception:
        pass  # Fall through to legacy two-provider logic

    # Legacy fallback (OpenAI / Gemini only)
    provider = get_env("LLM_PROVIDER", "gemini").lower()
    has_openai = has_api_key("OPENAI_API_KEY")
    has_gemini = has_api_key("GEMINI_API_KEY")

    provider_order: List[str] = []
    if provider == "openai":
        provider_order = ["openai", "gemini"]
    elif provider == "gemini":
        provider_order = ["gemini", "openai"]
    else:
        provider_order = ["openai", "gemini"]

    provider_error: Optional[str] = None
    for p in provider_order:
        if p == "openai" and has_openai:
            result = _call_openai(prompt)
            if not _is_provider_error(result):
                return result
            provider_error = result
        if p == "gemini" and has_gemini:
            result = _call_gemini(prompt)
            if not _is_provider_error(result):
                return result
            provider_error = result

    if has_openai or has_gemini:
        return provider_error or "❌ Unable to generate insights with available providers."
    else:
        return (
            "⚠️ **No LLM API key configured.**\n\n"
            "Go to **Settings** page to add Gemini, OpenAI, Groq, or HuggingFace keys."
        )


def _is_provider_error(text: str) -> bool:
    """True when provider returned a formatted error response."""
    return isinstance(text, str) and text.startswith("❌")


# ──────────────────────  Prompt Builder  ──────────────────────

def _build_prompt(
    product: Dict[str, Any],
    comparison: Dict[str, Any],
    snapshots: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Construct a detailed prompt that gives the LLM full context about
    the product, its change history, and what kind of analysis we need.
    """
    sections = []

    # ── Product overview ──
    sections.append(
        "PRODUCT INFORMATION\n"
        f"- Name: {product.get('name', 'Unknown')}\n"
        f"- Brand: {product.get('brand', 'Unknown')}\n"
        f"- URL: {product.get('url', 'N/A')}\n"
    )

    # ── Latest snapshot data ──
    if snapshots:
        latest = snapshots[-1]
        sections.append(
            "LATEST SNAPSHOT\n"
            f"- Price: {format_currency(latest.get('price'))}\n"
            f"- Description: {(latest.get('description') or 'N/A')[:300]}\n"
            f"- Features: {latest.get('features', 'N/A')}\n"
            f"- Scraped at: {latest.get('scraped_at', 'N/A')}\n"
        )

    # ── Change report ──
    if comparison.get("has_changes"):
        sections.append(
            "## Detected Changes (vs. Previous Snapshot)\n" +
            "\n".join(f"- {c}" for c in comparison.get("changes_list", []))
        )

        # Price specifics
        pc = comparison.get("price_change")
        if pc and pc.get("changed"):
            sections.append(
                f"\n**Price movement:** "
                f"{format_currency(pc['old'])} → {format_currency(pc['new'])} "
                f"(Δ {pc['delta']:+.2f}, {pc['pct']:+.1f}%)"
            )

        # Feature specifics
        fc = comparison.get("feature_changes")
        if fc and fc.get("changed"):
            if fc["added"]:
                sections.append("**New features:** " +
                                ", ".join(fc["added"]))
            if fc["removed"]:
                sections.append("**Removed features:** " +
                                ", ".join(fc["removed"]))

        # Description change
        dc = comparison.get("description_change")
        if dc and dc.get("changed"):
            sections.append(
                f"Description similarity: {dc['similarity']:.0%}"
            )
    else:
        sections.append(
            "## Changes\nNo changes detected since the last snapshot."
        )

    # ── Price history ──
    if snapshots and len(snapshots) > 1:
        price_hist = [
            f"  {s.get('scraped_at', '?')}: {format_currency(s.get('price'))}"
            for s in snapshots[-10:]  # last 10 data points
        ]
        sections.append(
            "## Price History (recent)\n" + "\n".join(price_hist)
        )

    # ── Task for the LLM ──
    sections.append("""
## Your Task

You are a senior competitive intelligence analyst. Based on the data
above, provide a concise analysis in PLAIN TEXT. 

CRITICAL: Do NOT use markdown symbols like stars (* or **) for formatting.
Instead, use plain text headers and clear spacing.

Cover these points:
1. PRICE STRATEGY ASSESSMENT: What does the pricing trend suggest?
2. PRODUCT POSITIONING: How is the product positioned?
3. COMPETITIVE IMPLICATIONS: What should a competitor do?
4. KEY TAKEAWAY: One-sentence executive summary.

Keep the response under 200 words. Use simple dashes (-) for lists.
""")

    return "\n\n".join(sections)


# ──────────────────────  OpenAI Backend  ──────────────────────

def _call_openai(prompt: str) -> str:
    """Call OpenAI's chat completion API."""
    try:
        from openai import OpenAI

        client = OpenAI(api_key=get_env("OPENAI_API_KEY"))
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are CompeteTrack AI, a competitive intelligence "
                        "analyst specialising in e-commerce product tracking. "
                        "Provide sharp, data-driven insights in markdown."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
            max_tokens=600,
        )
        return response.choices[0].message.content.strip()

    except ImportError:
        return "❌ `openai` package not installed. Run: `pip install openai`"
    except Exception as exc:
        logger.error("OpenAI API error: %s", exc)
        msg = str(exc)
        if "429" in msg or "quota" in msg.lower():
            return "❌ OpenAI quota exceeded or billing limit reached. Please check your OpenAI usage/billing."
        return f"❌ OpenAI API error: {msg}"


# ──────────────────────  Gemini Backend  ──────────────────────

def _call_gemini(prompt: str) -> str:
    """Call Google Gemini's generative API."""
    try:
        import google.generativeai as genai

        genai.configure(api_key=get_env("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-2.0-flash")

        response = model.generate_content(
            f"You are CompeteTrack AI, a competitive intelligence analyst "
            f"specialising in e-commerce product tracking. Provide sharp, "
            f"data-driven insights in markdown.\n\n{prompt}",
            generation_config=genai.GenerationConfig(
                temperature=0.4,
                max_output_tokens=600,
            ),
        )
        return response.text.strip()

    except ImportError:
        return ("❌ `google-generativeai` package not installed. "
                "Run: `pip install google-generativeai`")
    except Exception as exc:
        logger.error("Gemini API error: %s", exc)
        msg = str(exc)
        if "429" in msg or "quota" in msg.lower():
            return "❌ Gemini quota exceeded or billing limit reached. Please check Gemini usage/billing."
        return f"❌ Gemini API error: {msg}"
