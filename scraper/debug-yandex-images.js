const { chromium } = require('playwright');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1280, height: 800 },
    locale: 'ru-RU'
  });

  const page = await context.newPage();

  await page.goto('https://yandex.ru/images/search?text=массаж+лица+косметолог+процедура&isize=medium&type=photo', { waitUntil: 'domcontentloaded', timeout: 20000 });
  await page.waitForTimeout(5000);

  // Take screenshot
  await page.screenshot({ path: '/Users/radium/agent webfarm/scraper/yandex-debug.png', fullPage: false });

  // Check page structure
  const html = await page.content();

  // Look for image elements
  const info = await page.evaluate(() => {
    const result = {};

    // Check serp-items
    const serpItems = document.querySelectorAll('.serp-item');
    result.serpItemCount = serpItems.length;

    if (serpItems.length > 0) {
      const first = serpItems[0];
      result.firstSerpAttrs = Array.from(first.attributes).map(a => `${a.name}=${a.value.substring(0, 200)}`);
    }

    // Check all img tags
    const allImgs = document.querySelectorAll('img');
    result.imgCount = allImgs.length;
    result.imgSamples = Array.from(allImgs).slice(0, 10).map(img => ({
      src: img.src?.substring(0, 150),
      className: img.className,
      parentClass: img.parentElement?.className
    }));

    // Check for any data attributes with image URLs
    const allWithData = document.querySelectorAll('[data-bem], [data-state], [data-reactid]');
    result.dataElementCount = allWithData.length;

    // Check for React/Next.js data
    const scripts = document.querySelectorAll('script');
    result.scriptCount = scripts.length;

    // Look for any elements with background-image
    const allDivs = document.querySelectorAll('div, a, span');
    const withBg = [];
    allDivs.forEach(el => {
      const bg = getComputedStyle(el).backgroundImage;
      if (bg && bg !== 'none' && bg.includes('http')) {
        withBg.push(bg.substring(0, 200));
      }
    });
    result.bgImages = withBg.slice(0, 5);

    // Check for links to images
    const links = document.querySelectorAll('a[href*="img"], a[href*="image"], a[href*="photo"]');
    result.imageLinks = Array.from(links).slice(0, 5).map(a => a.href.substring(0, 150));

    return result;
  });

  console.log(JSON.stringify(info, null, 2));

  await browser.close();
})();
