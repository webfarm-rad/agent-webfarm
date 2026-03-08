"""Take screenshots of generated demo sites for outreach."""
from __future__ import annotations

import logging
import os

from playwright.async_api import async_playwright

from config import settings

logger = logging.getLogger(__name__)


async def capture_demo_screenshot(business_id: int) -> str | None:
    """
    Take a screenshot of the generated demo site.

    Returns path to the screenshot PNG, or None on failure.
    """
    site_dir = os.path.join(settings.sites_dir, str(business_id))
    index_path = os.path.join(site_dir, "index.html")

    if not os.path.exists(index_path):
        logger.warning(f"No index.html for business {business_id}")
        return None

    screenshot_path = os.path.join(site_dir, "screenshot.png")

    # Return cached screenshot if exists
    if os.path.exists(screenshot_path):
        return screenshot_path

    file_url = f"file://{os.path.abspath(index_path)}"

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(viewport={"width": 1280, "height": 800})
            page = await ctx.new_page()
            await page.goto(file_url, wait_until="networkidle", timeout=15000)
            # Small delay for fonts / animations
            await page.wait_for_timeout(500)
            await page.screenshot(path=screenshot_path, full_page=False)
            await ctx.close()
            await browser.close()

        logger.info(f"Screenshot saved: {screenshot_path}")
        return screenshot_path

    except Exception as e:
        logger.error(f"Screenshot failed for business {business_id}: {e}")
        return None
