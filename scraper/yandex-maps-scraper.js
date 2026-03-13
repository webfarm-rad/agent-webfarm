const { chromium } = require('playwright');

async function scrapeYandexMaps() {
  const browser = await chromium.launch({
    headless: false,  // Открываем видимый браузер
    slowMo: 100
  });

  const context = await browser.newContext({
    locale: 'ru-RU',
    viewport: { width: 1920, height: 1080 }
  });

  const page = await context.newPage();

  console.log('\n=== ИНСТРУКЦИЯ ===');
  console.log('1. Браузер откроется автоматически');
  console.log('2. Если увидишь капчу — реши её вручную');
  console.log('3. Затем поищи бизнесы (парикмахерская/автосервис/ремонт обуви)');
  console.log('4. Скрипт автоматически соберёт данные');
  console.log('5. Нажми Ctrl+C когда соберём 5 бизнесов\n');

  const cities = [
    { name: 'Екатеринбург', coords: '60.597465,56.838011', query: 'парикмахерская' },
    { name: 'Нижний Новгород', coords: '44.002045,56.326887', query: 'автосервис' },
    { name: 'Самара', coords: '50.195000,53.195878', query: 'ремонт обуви' },
    { name: 'Ростов-на-Дону', coords: '39.701505,47.235191', query: 'косметология' },
    { name: 'Воронеж', coords: '39.200268,51.671970', query: 'стоматология' }
  ];

  const allBusinesses = [];

  for (const city of cities) {
    console.log(`\n🔍 Ищу: ${city.query} в ${city.name}...\n`);

    const url = `https://yandex.ru/maps/?ll=${city.coords}&mode=search&text=${encodeURIComponent(city.query)}&z=12`;
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });

    // Даём время на решение капчи
    console.log('⏳ Жду 10 секунд (если капча — реши её)...');
    await page.waitForTimeout(10000);

    // Ждём появления результатов поиска
    try {
      await page.waitForSelector('.search-snippet-view', { timeout: 15000 });
    } catch (e) {
      console.log('⚠️  Результаты не загрузились, пропускаю...');
      continue;
    }

    // Собираем данные о бизнесах
    const businesses = await page.evaluate(() => {
      const items = [];
      const snippets = document.querySelectorAll('.search-snippet-view');

      for (let i = 0; i < Math.min(snippets.length, 3); i++) {
        const snippet = snippets[i];

        const name = snippet.querySelector('.search-business-snippet-view__title')?.textContent?.trim();
        const address = snippet.querySelector('.search-business-snippet-view__address')?.textContent?.trim();
        const phone = snippet.querySelector('[href^="tel:"]')?.textContent?.trim();
        const rating = snippet.querySelector('.business-rating-badge-view__rating')?.textContent?.trim();
        const reviews = snippet.querySelector('.business-rating-badge-view__count')?.textContent?.trim();
        const link = snippet.querySelector('a[href*="/org/"]')?.href;

        if (name && address) {
          items.push({
            name,
            address,
            phone: phone || 'нет данных',
            rating: rating || 'нет рейтинга',
            reviews: reviews || '0',
            link: link || 'нет ссылки'
          });
        }
      }

      return items;
    });

    console.log(`✅ Найдено бизнесов: ${businesses.length}`);
    businesses.forEach((b, idx) => {
      console.log(`\n${idx + 1}. ${b.name}`);
      console.log(`   📍 ${b.address}`);
      console.log(`   📞 ${b.phone}`);
      console.log(`   ⭐ ${b.rating} (${b.reviews} отзывов)`);
      console.log(`   🔗 ${b.link}`);
    });

    allBusinesses.push(...businesses.map(b => ({ ...b, city: city.name, category: city.query })));

    // Пауза между городами
    await page.waitForTimeout(3000);
  }

  // Сохраняем результаты
  const fs = require('fs');
  const output = {
    timestamp: new Date().toISOString(),
    total: allBusinesses.length,
    businesses: allBusinesses
  };

  fs.writeFileSync(
    '/Users/radium/agent webfarm/scraper/scraped-businesses.json',
    JSON.stringify(output, null, 2),
    'utf-8'
  );

  console.log(`\n\n✅ Готово! Найдено ${allBusinesses.length} бизнесов`);
  console.log('📁 Данные сохранены в: scraper/scraped-businesses.json\n');

  await browser.close();
}

scrapeYandexMaps().catch(console.error);
