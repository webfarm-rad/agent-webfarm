const { chromium } = require('playwright');
const fs = require('fs');

// ПОЛНОЕ ПОКРЫТИЕ ГОРОДА ПО СЕТКЕ КООРДИНАТ
// Генерирует сетку точек для полного сканирования без пропусков

function generateGrid(centerLat, centerLon, gridSize, step) {
  const grid = [];
  const offset = Math.floor(gridSize / 2);

  for (let i = -offset; i <= offset; i++) {
    for (let j = -offset; j <= offset; j++) {
      const lat = centerLat + (i * step);
      const lon = centerLon + (j * step);
      grid.push({ lat, lon });
    }
  }

  return grid;
}

// ТЕСТОВЫЕ ГОРОДА - 3 города для проверки
const cities = [
  {
    name: 'Краснодар',
    centerLat: 45.035470,
    centerLon: 38.976748,
    gridSize: 5, // 5×5 = 25 точек (средний город ~1M)
    step: 0.02,  // ~2.2 км между точками
    zoom: 13,    // локальный радиус ~1.2 км
    queries: ['ремонт обуви', 'автосервис', 'барбершоп']
  },
  {
    name: 'Казань',
    centerLat: 55.796127,
    centerLon: 49.122414,
    gridSize: 7, // 7×7 = 49 точек (крупный город >1M)
    step: 0.015, // ~1.7 км между точками
    zoom: 14,    // локальный радиус ~600 м
    queries: ['ремонт обуви', 'автосервис', 'косметология']
  },
  {
    name: 'Самара',
    centerLat: 53.195878,
    centerLon: 50.195000,
    gridSize: 7, // 7×7 = 49 точек (крупный город >1M)
    step: 0.015,
    zoom: 14,
    queries: ['ремонт обуви', 'автосервис', 'барбершоп']
  }
];

async function gridSearch() {
  const allBusinesses = [];
  let totalRequests = 0;

  const browser = await chromium.launch({
    headless: false,
    slowMo: 50
  });

  const context = await browser.newContext({
    locale: 'ru-RU',
    viewport: { width: 1920, height: 1080 }
  });

  const page = await context.newPage();

  console.log('=== ПОЛНОЕ СКАНИРОВАНИЕ ГОРОДОВ ПО СЕТКЕ ===\n');

  for (const city of cities) {
    console.log(`\n🏙️  ${city.name}`);
    console.log(`   Сетка: ${city.gridSize}×${city.gridSize} = ${city.gridSize * city.gridSize} точек`);
    console.log(`   Ниши: ${city.queries.length}`);
    console.log(`   Запросов: ${city.gridSize * city.gridSize * city.queries.length}\n`);

    // Генерируем сетку координат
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

          // Ждём загрузку (уменьшено до 8 сек для скорости)
          await page.waitForTimeout(8000);

          // Проверяем результаты
          try {
            await page.waitForSelector('.search-snippet-view', { timeout: 3000 });
          } catch (e) {
            continue; // Нет результатов в этой точке
          }

          // Собираем данные (берём 3 результата на точку)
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
                  name: name,
                  address: `${cityName}, ${address}`,
                  phone: 'нет данных',
                  rating: rating ? `Рейтинг ${rating}` : 'Нет рейтинга',
                  reviews: reviews || '0',
                  link: link,
                  city: cityName,
                  category: category
                });
              }
            }

            return results;
          }, { cityName: city.name, category: query });

          if (businesses.length > 0) {
            allBusinesses.push(...businesses);
            queryResults += businesses.length;
          }

          // Прогресс
          if ((i + 1) % 10 === 0 || i === grid.length - 1) {
            process.stdout.write(`\r      Точка ${i + 1}/${grid.length}, найдено: ${queryResults}`);
          }

        } catch (e) {
          // Ошибка - пропускаем точку
        }

        await page.waitForTimeout(1000);
      }

      console.log(`\n      ✅ Найдено: ${queryResults}`);
    }

    // СОХРАНЯЕМ ПОСЛЕ КАЖДОГО ГОРОДА (чтобы не потерять при остановке)
    const unique = [...new Map(allBusinesses.map(b => [b.link, b])).values()];
    const output = {
      timestamp: new Date().toISOString(),
      total: unique.length,
      totalRequests: totalRequests,
      businesses: unique
    };
    fs.writeFileSync('./scraped-businesses.json', JSON.stringify(output, null, 2), 'utf-8');
    console.log(`\n💾 Сохранено ${unique.length} бизнесов (${city.name} завершён)`);
  }

  await browser.close();

  // Удаляем дубликаты по ссылке
  const unique = [...new Map(allBusinesses.map(b => [b.link, b])).values()];

  console.log(`\n\n📊 Итого:`);
  console.log(`   Всего запросов: ${totalRequests}`);
  console.log(`   Всего найдено: ${allBusinesses.length}`);
  console.log(`   Уникальных: ${unique.length}`);

  const byCity = {};
  unique.forEach(b => {
    byCity[b.city] = (byCity[b.city] || 0) + 1;
  });

  console.log(`\n📊 По городам:`);
  Object.entries(byCity).forEach(([city, count]) => {
    console.log(`   ${city}: ${count}`);
  });

  const output = {
    timestamp: new Date().toISOString(),
    total: unique.length,
    totalRequests: totalRequests,
    businesses: unique
  };

  fs.writeFileSync('./scraped-businesses.json', JSON.stringify(output, null, 2), 'utf-8');
  console.log(`\n✅ Сохранено в scraped-businesses.json`);
  console.log(`\nСледующий шаг: node check-websites-improved.js`);
}

gridSearch().catch(console.error);
