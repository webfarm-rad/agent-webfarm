"""Debug snippet structure on Yandex Maps."""
import asyncio
import sys
from urllib.parse import quote
from playwright.async_api import async_playwright

async def main():
    query = sys.argv[1] if len(sys.argv) > 1 else "ремонт обуви Краснодар"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080},
            locale="ru-RU",
        )
        page = await context.new_page()
        url = f"https://yandex.ru/maps/?text={quote(query)}"
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)

        if "showcaptcha" in page.url or "captcha" in page.url:
            print("CAPTCHA! Solve it in the browser...")
            for _ in range(60):
                await asyncio.sleep(2)
                if "maps" in page.url and "captcha" not in page.url:
                    break
            print(f"Continuing... URL: {page.url}")

        await asyncio.sleep(8)

        # Get first 3 snippets and dump their HTML
        snippets = await page.query_selector_all(".search-business-snippet-view")
        print(f"Found {len(snippets)} snippets\n")

        for i, snippet in enumerate(snippets[:3]):
            html = await snippet.inner_html()
            text = await snippet.inner_text()
            print(f"=== Snippet {i} ===")
            print(f"TEXT: {text[:300]}")
            print(f"\nHTML (first 1000 chars):\n{html[:1000]}")

            # Check for links
            links = await snippet.query_selector_all("a")
            print(f"\nLinks ({len(links)}):")
            for link in links:
                href = await link.get_attribute("href") or ""
                lt = (await link.inner_text()).strip()[:50]
                print(f"  href={href[:80]}  text={lt}")
            print()

        await browser.close()

asyncio.run(main())
