const { chromium } = require('playwright');
const fs = require('fs');

// ТЕСТОВЫЙ ПОИСК - 3 города для проверки
const cities = [
  { name: 'Краснодар', coords: '38.976748,45.035470', queries: ['ремонт обуви'] },
  { name: 'Казань', coords: '49.122414,55.796127', queries: ['автосервис'] },
  { name: 'Самара', coords: '50.195000,53.195878', queries: ['барбершоп'] }
];

async function testSearch() {
  const allBusinesses = [];

  const browser = await chromium.launch({
    headless: false,
    slowMo: 100
  });

  const context = await browser.newContext({
    locale: 'ru-RU',
    viewport: { width: 1920, height: 1080 }
  });

  const page = await context.newPage();

  console.log('=== ТЕСТОВЫЙ ПОИСК (3 города, 3 ниши) ===\n');

  for (const city of cities) {
    console.log(`\n🏙️  ${city.name}`);

    for (const query of city.queries) {
      console.log(`   🔍 Поиск: ${query}...`);

      try {
        const url = `https://yandex.ru/maps/?ll=${city.coords}&mode=search&text=${encodeURIComponent(query)}&z=12`;
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });

        console.log('      ⏳ Жду 15 секунд - РЕШИ КАПЧУ если появилась...');
        await page.waitForTimeout(15000);

        // Ждём появления результатов
        try {
          await page.waitForSelector('.search-snippet-view', { timeout: 5000 });
        } catch (e) {
          console.log('      ⚠️  Результаты не загрузились');
          continue;
        }

        // Собираем данные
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

            if (name && address) {
              results.push({
                name: name,
                address: `${cityName}, ${address}`,
                phone: 'нет данных',
                rating: rating ? `Рейтинг ${rating}` : 'Нет рейтинга',
                reviews: reviews || '0',
                link: link || '',
                city: cityName,
                category: category
              });
            }
          }

          return results;
        }, { cityName: city.name, category: query });

        allBusinesses.push(...businesses);
        console.log(`      ✅ Найдено: ${businesses.length}`);

        businesses.forEach((b, i) => {
          console.log(`         ${i+1}. ${b.name}`);
        });

      } catch (e) {
        console.log(`      ❌ Ошибка: ${e.message}`);
      }

      await page.waitForTimeout(2000);
    }
  }

  await browser.close();

  // Удаляем дубликаты по ссылке
  const unique = [...new Map(allBusinesses.map(b => [b.link, b])).values()];

  console.log(`\n\n📊 Итого найдено:`);
  console.log(`   Всего: ${allBusinesses.length}`);
  console.log(`   Уникальных: ${unique.length}`);

  const output = {
    timestamp: new Date().toISOString(),
    total: unique.length,
    businesses: unique
  };

  fs.writeFileSync('./test-results.json', JSON.stringify(output, null, 2), 'utf-8');
  console.log(`\n✅ Сохранено в test-results.json`);
  console.log(`\n📋 Список:`);
  unique.forEach((b, i) => {
    console.log(`${i+1}. ${b.name} (${b.city}) - ${b.rating}`);
  });
}

testSearch().catch(console.error);
