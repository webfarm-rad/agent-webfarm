"""Scraper for Yandex Maps business listings."""
from __future__ import annotations

import asyncio
import logging
import random
import re
from urllib.parse import quote

from playwright.async_api import async_playwright, Page

from config import settings
from db.database import get_db
from db.models import Business

logger = logging.getLogger(__name__)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
]


async def _random_delay():
    delay = random.uniform(settings.scraper_delay_min, settings.scraper_delay_max)
    logger.debug(f"Waiting {delay:.1f}s...")
    await asyncio.sleep(delay)


async def _extract_from_card(card) -> dict:
    """Extract basic data directly from a search result card's text."""
    text = await card.inner_text()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return {}

    name = lines[0]

    # Find address-like line (contains "ул." / "пр." / "ш." / "Москва" etc.)
    address = ""
    category = ""
    for line in lines:
        if any(kw in line for kw in ["ул.", "пр.", "ш.", "б-р", "пер.", "наб.", "д.", ", "]) and len(line) > 10:
            address = line
            break

    # Category often follows the rating block — look for known patterns
    for line in lines:
        if line in ("Ресторан", "Кафе", "Кофейня", "Бар", "Пиццерия", "Суши-бар",
                     "Салон красоты", "Барбершоп", "Автосервис", "Пекарня",
                     "Фитнес-клуб", "Стоматология", "Аптека"):
            category = line
            break
        # Multi-word categories like "Ресторан, кофейня"
        if "," in line and any(kw in line for kw in ["есторан", "офейн", "афе", "ар", "уши"]):
            category = line
            break

    return {"name": name, "address": address, "category": category}


SOCIAL_DOMAINS = ("wa.me", "whatsapp.com", "t.me", "vk.com", "instagram.com",
                   "facebook.com", "ok.ru", "tiktok.com", "youtube.com", "twitter.com")


async def _open_and_extract_details(page: Page, card) -> Business | None:
    """Navigate to org page, extract phone/website/address/category."""
    # Find org link in card
    link = await card.query_selector("a[href*='/org/']")
    if not link:
        link = await card.query_selector("a")
    if not link:
        return None

    href = await link.get_attribute("href") or ""

    info = await _extract_from_card(card)
    if not info.get("name"):
        return None

    business = Business(
        name=info["name"],
        address=info.get("address", ""),
        category=info.get("category", ""),
    )

    try:
        if href.startswith("/"):
            href = "https://yandex.ru" + href
        if not href.startswith("http"):
            return business

        await page.goto(href, wait_until="domcontentloaded", timeout=20000)
        await asyncio.sleep(4)

        business.yandex_url = page.url

        # --- WEBSITE (stable selector) ---
        site_el = await page.query_selector(".business-urls-view__link")
        if site_el:
            site_href = await site_el.get_attribute("href") or ""
            # Strip utm params for cleaner URL
            clean = site_href.split("?")[0].rstrip("/")
            # Check it's not a social network
            if not any(d in site_href for d in SOCIAL_DOMAINS):
                business.website = clean

        # --- PHONE (text inside phone button) ---
        phone_el = await page.query_selector(".orgpage-phones-view__phone-number")
        if phone_el:
            business.phone = (await phone_el.inner_text()).strip()
        else:
            # Fallback: extract from phone content block
            phone_block = await page.query_selector(".orgpage-phones-view__content")
            if phone_block:
                text = (await phone_block.inner_text()).strip()
                # First line is usually the phone number
                phone_match = re.search(r"[\+\d][\d\s\(\)\-]{8,}", text)
                if phone_match:
                    business.phone = phone_match.group().strip()

        # --- ADDRESS (stable selectors, pick best) ---
        for sel in (".business-contacts-view__address",
                    ".orgpage-header-view__address",
                    "[class*='address']"):
            addr_el = await page.query_selector(sel)
            if addr_el:
                addr_text = (await addr_el.inner_text()).strip()
                if addr_text and len(addr_text) > 5 and len(addr_text) < 120:
                    business.address = addr_text
                    break

        # --- CATEGORY ---
        cat_el = await page.query_selector(".orgpage-header-view__category")
        if cat_el:
            business.category = (await cat_el.inner_text()).strip()
        else:
            # Fallback: last breadcrumb
            crumbs = await page.query_selector_all(".breadcrumbs-view__text")
            if crumbs:
                business.category = (await crumbs[-1].inner_text()).strip()

    except Exception as e:
        logger.warning(f"Failed to get details for {business.name}: {e}")

    return business


async def scrape_yandex_maps(
    query: str,
    limit: int | None = None,
) -> list[Business]:
    """
    Scrape businesses from Yandex Maps.

    Args:
        query: Search query, e.g. "кафе Москва"
        limit: Max results to collect

    Returns:
        List of saved Business objects.
    """
    if limit is None:
        limit = settings.scraper_limit

    logger.info(f"Scraping Yandex Maps: '{query}' (limit={limit})")
    businesses: list[Business] = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1920, "height": 1080},
            locale="ru-RU",
        )
        page = await context.new_page()
        search_url = f"https://yandex.ru/maps/?text={quote(query)}"

        try:
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await _random_delay()

            # Wait for search results list
            await page.wait_for_selector(
                "[class*='search-list'] > li",
                timeout=15000,
            )

            # Scroll to load more results
            sidebar = await page.query_selector("[class*='scroll']")
            if sidebar:
                for _ in range(min(limit // 3, 8)):
                    await sidebar.evaluate("el => el.scrollTop = el.scrollHeight")
                    await asyncio.sleep(1.5)

            cards = await page.query_selector_all("[class*='search-list'] > li")
            total_cards = len(cards)
            logger.info(f"Found {total_cards} cards in search results")

            db = await get_db()
            collected = 0
            card_idx = 0
            seen_names = set()

            while collected < limit and card_idx < total_cards:
                # Re-fetch cards each iteration (DOM refreshes after navigation)
                cards = await page.query_selector_all("[class*='search-list'] > li")
                if card_idx >= len(cards):
                    break

                card = cards[card_idx]
                card_idx += 1

                # Quick extract name to skip empty/duplicate cards
                info = await _extract_from_card(card)
                name = info.get("name", "")
                if not name or name in seen_names:
                    continue
                seen_names.add(name)

                # Navigate to detail page
                business = await _open_and_extract_details(page, card)
                if not business:
                    # Go back for next card
                    await page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
                    await asyncio.sleep(3)
                    continue

                # Check duplicate in DB
                existing = await db.execute(
                    "SELECT id FROM businesses WHERE name = ? AND address = ?",
                    (business.name, business.address),
                )
                if await existing.fetchone():
                    logger.debug(f"Skipping duplicate: {business.name}")
                    await page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
                    await asyncio.sleep(3)
                    continue

                # Save
                cursor = await db.execute(
                    """INSERT INTO businesses (name, category, address, phone, email, website, status, yandex_url)
                       VALUES (?, ?, ?, ?, ?, ?, 'new', ?)""",
                    (business.name, business.category, business.address,
                     business.phone, business.email, business.website,
                     business.yandex_url),
                )
                business.id = cursor.lastrowid
                businesses.append(business)
                collected += 1
                logger.info(f"[{collected}/{limit}] {business.name} | {business.address} | {business.phone} | {business.website}")

                # Go back to search results
                await page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
                await asyncio.sleep(3)

                await _random_delay()

            await db.commit()

        except Exception as e:
            logger.error(f"Scraping failed: {e}")
            raise
        finally:
            await browser.close()

    logger.info(f"Scraped {len(businesses)} businesses for '{query}'")
    return businesses
