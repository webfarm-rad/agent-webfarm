"""Standalone Yandex Maps scraper — outputs leads as JSON to stdout."""
from __future__ import annotations

import asyncio
import json
import random
import re
import sys
from urllib.parse import quote

from playwright.async_api import async_playwright

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

SOCIAL_DOMAINS = ("wa.me", "whatsapp.com", "t.me", "vk.com", "instagram.com",
                   "facebook.com", "ok.ru", "tiktok.com", "youtube.com", "twitter.com")


async def _wait_for_captcha(page):
    """If CAPTCHA is shown, wait for user to solve it."""
    if "showcaptcha" in page.url or "captcha" in page.url:
        print("CAPTCHA! Solve it in the browser...", file=sys.stderr)
        for _ in range(60):
            await asyncio.sleep(2)
            if "maps" in page.url and "captcha" not in page.url:
                break
        print("Continuing...", file=sys.stderr)
        await asyncio.sleep(3)


async def scrape(query: str, limit: int = 10):
    results = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent=random.choice(USER_AGENTS),
            viewport={"width": 1920, "height": 1080},
            locale="ru-RU",
        )
        page = await context.new_page()
        search_url = f"https://yandex.ru/maps/?text={quote(query)}"

        try:
            await page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(3)
            await _wait_for_captcha(page)

            # Wait for search results
            await page.wait_for_selector(".search-business-snippet-view", timeout=30000)
            await asyncio.sleep(2)

            # Scroll sidebar to load more
            sidebar = await page.query_selector("[class*='scroll__container']")
            if sidebar:
                for _ in range(min(limit // 2, 6)):
                    await sidebar.evaluate("el => el.scrollTop = el.scrollHeight")
                    await asyncio.sleep(1.5)

            # Phase 1: collect snippet data from search results page
            snippets = await page.query_selector_all(".search-business-snippet-view")
            print(f"Found {len(snippets)} snippets", file=sys.stderr)

            org_items = []
            for snippet in snippets:
                # Name from title div
                title_el = await snippet.query_selector(".search-business-snippet-view__title")
                if not title_el:
                    continue
                name = (await title_el.inner_text()).strip()
                if not name or len(name) < 2:
                    continue

                # Address from address div
                addr_el = await snippet.query_selector(".search-business-snippet-view__address")
                address = ""
                if addr_el:
                    address = (await addr_el.inner_text()).strip()

                # Category
                cat_el = await snippet.query_selector(".search-business-snippet-view__category")
                category = ""
                if cat_el:
                    category = (await cat_el.inner_text()).strip()

                # Org URL — extract from any link containing /org/
                org_url = ""
                links = await snippet.query_selector_all("a[href*='/org/']")
                for link in links:
                    href = await link.get_attribute("href") or ""
                    # Get the base org URL (without /gallery/ or /reviews/)
                    m = re.search(r'(/maps/org/[^/]+/\d+)', href)
                    if m:
                        org_url = "https://yandex.ru" + m.group(1) + "/"
                        break

                if not org_url:
                    continue

                org_items.append({
                    "name": name, "address": address, "category": category, "org_url": org_url
                })

            print(f"Collected {len(org_items)} organizations", file=sys.stderr)

            # Phase 2: visit each org page for phone + website
            collected = 0
            seen = set()

            for item in org_items:
                if collected >= limit:
                    break

                name = item["name"]
                if name in seen:
                    continue
                seen.add(name)

                biz = {
                    "name": name,
                    "address": item["address"],
                    "phone": "",
                    "website": "",
                    "category": item["category"],
                    "yandex_url": item["org_url"],
                }

                try:
                    await page.goto(item["org_url"], wait_until="domcontentloaded", timeout=20000)
                    await asyncio.sleep(4)
                    await _wait_for_captcha(page)
                    biz["yandex_url"] = page.url

                    # Website
                    site_el = await page.query_selector(".business-urls-view__link")
                    if site_el:
                        site_href = await site_el.get_attribute("href") or ""
                        clean = site_href.split("?")[0].rstrip("/")
                        if not any(d in site_href for d in SOCIAL_DOMAINS):
                            biz["website"] = clean

                    # Phone — try clicking "show phone" first
                    phone_btn = await page.query_selector("[class*='phones'] button")
                    if phone_btn:
                        try:
                            await phone_btn.click()
                            await asyncio.sleep(1)
                        except Exception:
                            pass

                    phone_el = await page.query_selector("[class*='phone-number']")
                    if phone_el:
                        biz["phone"] = (await phone_el.inner_text()).strip()

                    # Better address from detail page
                    for sel in (".business-contacts-view__address",
                                ".orgpage-header-view__address"):
                        addr_el = await page.query_selector(sel)
                        if addr_el:
                            addr = (await addr_el.inner_text()).strip()
                            if 5 < len(addr) < 120:
                                biz["address"] = addr
                                break

                    # Better category from detail page
                    cat_el = await page.query_selector(".orgpage-header-view__category")
                    if cat_el:
                        biz["category"] = (await cat_el.inner_text()).strip()

                except Exception as e:
                    print(f"  Error on {name}: {e}", file=sys.stderr)

                results.append(biz)
                collected += 1
                has_site = "HAS SITE → " + biz["website"] if biz["website"] else "NO SITE ✓"
                print(f"[{collected}/{limit}] {name} | {biz['address']} | {has_site}", file=sys.stderr)

                await asyncio.sleep(random.uniform(2, 4))

        finally:
            await browser.close()

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "ремонт обуви Краснодар"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    asyncio.run(scrape(query, limit))
