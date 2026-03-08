"""Website analyzer — evaluates business websites using Playwright + Claude."""
from __future__ import annotations

import asyncio
import base64
import logging
import random

import anthropic
from playwright.async_api import async_playwright

from config import settings
from db.database import get_db

logger = logging.getLogger(__name__)

ANALYSIS_PROMPT = """Analyze this website screenshot. Rate the website quality from 0 to 100.

Consider:
- Design quality and modernity (0-25)
- Mobile responsiveness (0-25)
- Content completeness (0-25)
- Overall professionalism (0-25)

Respond ONLY with a JSON object:
{"score": <number>, "issues": ["issue1", "issue2", ...], "summary": "<one sentence>"}
"""


async def analyze_website(url: str) -> dict:
    """
    Analyze a website: take screenshot, check basics, score with Claude.

    Returns:
        {"score": int, "issues": list[str], "summary": str, "has_ssl": bool, "is_mobile_friendly": bool}
    """
    result = {
        "score": 0,
        "issues": [],
        "summary": "No website",
        "has_ssl": False,
        "is_mobile_friendly": False,
    }

    if not url:
        return result

    logger.info(f"Analyzing website: {url}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        try:
            # Desktop screenshot
            desktop_ctx = await browser.new_context(
                viewport={"width": 1920, "height": 1080}
            )
            desktop_page = await desktop_ctx.new_page()

            try:
                response = await desktop_page.goto(url, wait_until="networkidle", timeout=20000)
            except Exception as e:
                result["issues"].append(f"Failed to load: {e}")
                result["summary"] = "Website failed to load"
                return result

            # Check SSL
            result["has_ssl"] = url.startswith("https://") or (
                response is not None and response.url.startswith("https://")
            )
            if not result["has_ssl"]:
                result["issues"].append("No SSL certificate")

            desktop_screenshot = await desktop_page.screenshot(full_page=False)
            await desktop_ctx.close()

            # Mobile check
            mobile_ctx = await browser.new_context(
                viewport={"width": 375, "height": 812},
                user_agent=(
                    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
                    "Mobile/15E148 Safari/604.1"
                ),
            )
            mobile_page = await mobile_ctx.new_page()
            try:
                await mobile_page.goto(url, wait_until="networkidle", timeout=15000)
                # Check if viewport meta tag exists
                viewport_meta = await mobile_page.query_selector(
                    'meta[name="viewport"]'
                )
                result["is_mobile_friendly"] = viewport_meta is not None
                if not result["is_mobile_friendly"]:
                    result["issues"].append("Not mobile-friendly")
            except Exception:
                result["issues"].append("Mobile version failed to load")
            finally:
                await mobile_ctx.close()

            # Claude API analysis
            if settings.anthropic_api_key:
                score_data = await _claude_analyze(desktop_screenshot)
                result["score"] = score_data.get("score", 0)
                result["issues"].extend(score_data.get("issues", []))
                result["summary"] = score_data.get("summary", "")
            else:
                # Fallback: simple heuristic scoring
                result["score"] = _heuristic_score(result)
                result["summary"] = "Scored by heuristic (no Claude API key)"

        finally:
            await browser.close()

    logger.info(f"Website {url} scored {result['score']}/100")
    return result


async def _claude_analyze(screenshot: bytes) -> dict:
    """Send screenshot to Claude for analysis."""
    import json

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    screenshot_b64 = base64.b64encode(screenshot).decode()

    try:
        response = await client.messages.create(
            model=settings.claude_model,
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": screenshot_b64,
                            },
                        },
                        {"type": "text", "text": ANALYSIS_PROMPT},
                    ],
                }
            ],
        )
        text = response.content[0].text
        # Extract JSON from response
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
    except Exception as e:
        logger.error(f"Claude analysis failed: {e}")

    return {"score": 0, "issues": ["Analysis failed"], "summary": "Analysis error"}


def _heuristic_score(result: dict) -> int:
    """Simple fallback scoring without Claude."""
    score = 50
    if result["has_ssl"]:
        score += 15
    if result["is_mobile_friendly"]:
        score += 20
    score -= len(result["issues"]) * 5
    return max(0, min(100, score))


async def analyze_businesses():
    """Analyze all businesses with status 'new' that have websites."""
    db = await get_db()

    rows = await db.execute(
        "SELECT id, name, website FROM businesses WHERE status = 'new'"
    )
    businesses = await rows.fetchall()

    logger.info(f"Analyzing {len(businesses)} businesses")

    for biz in businesses:
        biz_id, name, website = biz["id"], biz["name"], biz["website"]

        if website:
            analysis = await analyze_website(website)
        else:
            analysis = {"score": 0, "issues": ["No website"], "summary": "No website"}

        await db.execute(
            "UPDATE businesses SET website_score = ?, status = 'analyzed' WHERE id = ?",
            (analysis["score"], biz_id),
        )
        logger.info(f"  {name}: score={analysis['score']} — {analysis['summary']}")

    await db.commit()
    logger.info("Analysis complete")
