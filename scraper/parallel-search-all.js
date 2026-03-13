const { chromium } = require('playwright');
const fs = require('fs');

// 3 ГОРОДА × 5 НИШ С ВЫСОКИМ ЧЕКОМ = 15 БРАУЗЕРОВ ПАРАЛЛЕЛЬНО!

const tasks = [
  // Краснодар
  { city: 'Краснодар', lat: 45.035470, lon: 38.976748, gridSize: 5, step: 0.02, zoom: 13, niche: 'стоматология' },
  { city: 'Краснодар', lat: 45.035470, lon: 38.976748, gridSize: 5, step: 0.02, zoom: 13, niche: 'косметология' },
  { city: 'Краснодар', lat: 45.035470, lon: 38.976748, gridSize: 5, step: 0.02, zoom: 13, niche: 'лазерная эпиляция' },
  { city: 'Краснодар', lat: 45.035470, lon: 38.976748, gridSize: 5, step: 0.02, zoom: 13, niche: 'ремонт обуви' },
  { city: 'Краснодар', lat: 45.035470, lon: 38.976748, gridSize: 5, step: 0.02, zoom: 13, niche: 'автосервис' },

  // Казань
  { city: 'Казань', lat: 55.796127, lon: 49.122414, gridSize: 7, step: 0.015, zoom: 14, niche: 'стоматология' },
  { city: 'Казань', lat: 55.796127, lon: 49.122414, gridSize: 7, step: 0.015, zoom: 14, niche: 'косметология' },
  { city: 'Казань', lat: 55.796127, lon: 49.122414, gridSize: 7, step: 0.015, zoom: 14, niche: 'лазерная эпиляция' },
  { city: 'Казань', lat: 55.796127, lon: 49.122414, gridSize: 7, step: 0.015, zoom: 14, niche: 'ремонт обуви' },
  { city: 'Казань', lat: 55.796127, lon: 49.122414, gridSize: 7, step: 0.015, zoom: 14, niche: 'автосервис' },

  // Самара
  { city: 'Самара', lat: 53.195878, lon: 50.195000, gridSize: 7, step: 0.015, zoom: 14, niche: 'стоматология' },
  { city: 'Самара', lat: 53.195878, lon: 50.195000, gridSize: 7, step: 0.015, zoom: 14, niche: 'косметология' },
  { city: 'Самара', lat: 53.195878, lon: 50.195000, gridSize: 7, step: 0.015, zoom: 14, niche: 'лазерная эпиляция' },
  { city: 'Самара', lat: 53.195878, lon: 50.195000, gridSize: 7, step: 0.015, zoom: 14, niche: 'ремонт обуви' },
  { city: 'Самара', lat: 53.195878, lon: 50.195000, gridSize: 7, step: 0.015, zoom: 14, niche: 'автосервис' }
];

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

async function searchTask(task) {
  const { city, lat, lon, gridSize, step, zoom, niche } = task;
  const allBiz = [];

  const browser = await chromium.launch({ headless: false, slowMo: 50 });
  const context = await browser.newContext({ locale: 'ru-RU', viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();

  console.log(`\n🚀 ${city} - ${niche}`);

  const grid = generateGrid(lat, lon, gridSize, step);

  for (let i = 0; i < grid.length; i++) {
    const point = grid[i];

    try {
      const url = `https://yandex.ru/maps/?ll=${point.lon},${point.lat}&mode=search&text=${encodeURIComponent(niche)}&z=${zoom}`;
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.waitForTimeout(7000);

      try {
        await page.waitForSelector('.search-snippet-view', { timeout: 2000 });
      } catch (e) {
        continue;
      }

      const biz = await page.evaluate(({ cityName, category }) => {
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
      }, { cityName: city, category: niche });

      allBiz.push(...biz);

      if ((i + 1) % 5 === 0 || i === grid.length - 1) {
        process.stdout.write(`\r   ${city} - ${niche}: ${i+1}/${grid.length} точек, найдено: ${allBiz.length}`);
      }
    } catch (e) {}

    await page.waitForTimeout(800);
  }

  await browser.close();

  const unique = [...new Map(allBiz.map(b => [b.link, b])).values()];
  const filename = `./result-${city.toLowerCase()}-${niche.replace(/\s+/g, '-')}.json`;
  fs.writeFileSync(filename, JSON.stringify({ total: unique.length, city, niche, businesses: unique }, null, 2));

  console.log(`\n✅ ${city} - ${niche}: ${unique.length} бизнесов`);
  return unique;
}

async function main() {
  console.log('\n=== 15 БРАУЗЕРОВ ПАРАЛЛЕЛЬНО ===');
  console.log('Решай капчи во всех окнах!\n');

  const startTime = Date.now();

  // Запускаем все 15 задач параллельно
  const results = await Promise.all(tasks.map(task => searchTask(task)));

  // Объединяем все результаты
  const allBusinesses = results.flat();
  const unique = [...new Map(allBusinesses.map(b => [b.link, b])).values()];

  const output = {
    timestamp: new Date().toISOString(),
    total: unique.length,
    businesses: unique
  };

  fs.writeFileSync('./scraped-businesses.json', JSON.stringify(output, null, 2));

  const elapsed = Math.round((Date.now() - startTime) / 1000 / 60);

  console.log(`\n\n📊 ИТОГО:`);
  console.log(`   Время: ${elapsed} минут`);
  console.log(`   Всего: ${allBusinesses.length}`);
  console.log(`   Уникальных: ${unique.length}`);
  console.log(`\n✅ Сохранено в scraped-businesses.json`);
  console.log(`\nСледующий шаг: node check-websites-improved.js`);
}

main().catch(console.error);
