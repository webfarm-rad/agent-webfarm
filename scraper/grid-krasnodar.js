const { chromium } = require('playwright');
const fs = require('fs');

function generateGrid(centerLat, centerLon, gridSize, step) {
  const grid = [];
  const offset = Math.floor(gridSize / 2);
  for (let i = -offset; i <= offset; i++) {
    for (let j = -offset; j <= offset; j++) {
      grid.push({ lat: centerLat + (i * step), lon: centerLon + (j * step) });
    }
  }
  return grid;
}

const city = {
  name: 'Краснодар',
  centerLat: 45.035470,
  centerLon: 38.976748,
  gridSize: 5,
  step: 0.02,
  zoom: 13,
  queries: ['ремонт обуви', 'автосервис', 'барбершоп']
};

async function searchCity() {
  const allBusinesses = [];
  let totalRequests = 0;

  const browser = await chromium.launch({ headless: false, slowMo: 50 });
  const context = await browser.newContext({ locale: 'ru-RU', viewport: { width: 1920, height: 1080 } });
  const page = await context.newPage();

  console.log(`\n🏙️  ${city.name} - Сетка ${city.gridSize}×${city.gridSize} = ${city.gridSize * city.gridSize} точек\n`);

  const grid = generateGrid(city.centerLat, city.centerLon, city.gridSize, city.step);

  for (const query of city.queries) {
    console.log(`   🔍 ${query}:`);
    let queryResults = 0;

    for (let i = 0; i < grid.length; i++) {
      const point = grid[i];
      totalRequests++;

      try {
        const url = `https://yandex.ru/maps/?ll=${point.lon},${point.lat}&mode=search&text=${encodeURIComponent(query)}&z=${city.zoom}`;
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await page.waitForTimeout(8000);

        try {
          await page.waitForSelector('.search-snippet-view', { timeout: 3000 });
        } catch (e) {
          continue;
        }

        const businesses = await page.evaluate(({ cityName, category }) => {
          const results = [];
          const snippets = document.querySelectorAll('.search-snippet-view');
          for (let i = 0; i < Math.min(snippets.length, 3); i++) {
            const snippet = snippets[i];
            const name = snippet.querySelector('.search-business-snippet-view__title')?.textContent?.trim();
            const address = snippet.querySelector('.search-business-snippet-view__address')?.textContent?.trim();
            const rating = snippet.querySelector('.business-rating-badge-view__rating')?.textContent?.trim();
            const reviews = snippet.querySelector('.business-rating-badge-view__count')?.textContent?.trim();
            const link = snippet.querySelector('a[href*="/org/"]')?.href;
            if (name && address && link) {
              results.push({
                name, address: `${cityName}, ${address}`, phone: 'нет данных',
                rating: rating ? `Рейтинг ${rating}` : 'Нет рейтинга', reviews: reviews || '0',
                link, city: cityName, category
              });
            }
          }
          return results;
        }, { cityName: city.name, category: query });

        if (businesses.length > 0) {
          allBusinesses.push(...businesses);
          queryResults += businesses.length;
        }

        if ((i + 1) % 10 === 0 || i === grid.length - 1) {
          process.stdout.write(`\r      Точка ${i + 1}/${grid.length}, найдено: ${queryResults}`);
        }
      } catch (e) {}
      await page.waitForTimeout(1000);
    }
    console.log(`\n      ✅ Найдено: ${queryResults}`);
  }

  await browser.close();

  const unique = [...new Map(allBusinesses.map(b => [b.link, b])).values()];
  const output = { timestamp: new Date().toISOString(), total: unique.length, city: city.name, businesses: unique };
  fs.writeFileSync('./scraped-krasnodar.json', JSON.stringify(output, null, 2), 'utf-8');
  console.log(`\n✅ ${city.name} завершён: ${unique.length} бизнесов\n`);
}

searchCity().catch(console.error);
