const { chromium } = require('playwright');
const fs = require('fs');

// МАССОВЫЙ ПОИСК - 50-100+ бизнесов за раз
const cities = [
  // Топ-20 городов России
  { name: 'Москва', coords: '37.617644,55.755819', queries: ['ремонт обуви', 'автосервис', 'парикмахерская'] },
  { name: 'Санкт-Петербург', coords: '30.315868,59.939095', queries: ['ремонт обуви', 'автосервис', 'барбершоп'] },
  { name: 'Новосибирск', coords: '82.920430,55.030204', queries: ['ремонт обуви', 'автосервис', 'косметология'] },
  { name: 'Екатеринбург', coords: '60.597465,56.838011', queries: ['ремонт обуви', 'автосервис', 'стоматология'] },
  { name: 'Казань', coords: '49.122414,55.796127', queries: ['ремонт обуви', 'автосервис', 'барбершоп'] },
  { name: 'Нижний Новгород', coords: '44.002045,56.326887', queries: ['ремонт обуви', 'автосервис', 'косметология'] },
  { name: 'Челябинск', coords: '61.402554,55.159897', queries: ['ремонт обуви', 'автосервис', 'парикмахерская'] },
  { name: 'Самара', coords: '50.195000,53.195878', queries: ['ремонт обуви', 'автосервис', 'стоматология'] },
  { name: 'Омск', coords: '73.368221,54.989347', queries: ['ремонт обуви', 'автосервис', 'барбершоп'] },
  { name: 'Ростов-на-Дону', coords: '39.701505,47.235191', queries: ['ремонт обуви', 'автосервис', 'косметология'] },
  { name: 'Уфа', coords: '55.958736,54.734768', queries: ['ремонт обуви', 'автосервис', 'парикмахерская'] },
  { name: 'Красноярск', coords: '92.873256,56.010563', queries: ['ремонт обуви', 'автосервис', 'стоматология'] },
  { name: 'Воронеж', coords: '39.200268,51.671970', queries: ['ремонт обуви', 'автосервис', 'барбершоп'] },
  { name: 'Пермь', coords: '56.229434,58.010455', queries: ['ремонт обуви', 'автосервис', 'косметология'] },
  { name: 'Волгоград', coords: '44.515221,48.707103', queries: ['ремонт обуви', 'автосервис', 'парикмахерская'] },
  { name: 'Краснодар', coords: '38.976748,45.035470', queries: ['ремонт обуви', 'автосервис', 'стоматология'] },
  { name: 'Саратов', coords: '46.008348,51.533562', queries: ['ремонт обуви', 'автосервис', 'барбершоп'] },
  { name: 'Тюмень', coords: '65.534328,57.153033', queries: ['ремонт обуви', 'автосервис', 'косметология'] },
  { name: 'Тольятти', coords: '49.419873,53.507836', queries: ['ремонт обуви', 'автосервис', 'парикмахерская'] },
  { name: 'Ижевск', coords: '53.208864,56.852593', queries: ['ремонт обуви', 'автосервис', 'стоматология'] }
];

async function massSearch() {
  const allBusinesses = [];

  const browser = await chromium.launch({
    headless: false,
    slowMo: 50
  });

  const context = await browser.newContext({
    locale: 'ru-RU',
    viewport: { width: 1920, height: 1080 }
  });

  const page = await context.newPage();

  console.log('=== МАССОВЫЙ ПОИСК ЛИДОВ ===');
  console.log(`Города: ${cities.length}`);
  console.log(`Запросов: ${cities.reduce((sum, c) => sum + c.queries.length, 0)}`);
  console.log(`Ожидается ~${cities.reduce((sum, c) => sum + c.queries.length, 0) * 5} бизнесов\n`);

  for (const city of cities) {
    console.log(`\n🏙️  ${city.name}`);

    for (const query of city.queries) {
      console.log(`   🔍 Поиск: ${query}...`);

      try {
        const url = `https://yandex.ru/maps/?ll=${city.coords}&mode=search&text=${encodeURIComponent(query)}&z=12`;
        await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });

        // Ждём загрузки + время на капчу
        console.log(`      ⏳ Жду 15 сек (если капча - реши)...`);
        await page.waitForTimeout(15000);

        // Проверяем что результаты загрузились
        try {
          await page.waitForSelector('.search-snippet-view', { timeout: 5000 });
        } catch (e) {
          console.log(`      ⚠️  Результаты не загрузились, пропускаю`);
          continue;
        }

        // Собираем данные
        const businesses = await page.evaluate(({ cityName, category }) => {
          const results = [];
          const snippets = document.querySelectorAll('.search-snippet-view');

          for (let i = 0; i < Math.min(snippets.length, 5); i++) {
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

      } catch (e) {
        console.log(`      ❌ Ошибка: ${e.message}`);
      }

      await page.waitForTimeout(1000);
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

  fs.writeFileSync('./scraped-businesses.json', JSON.stringify(output, null, 2), 'utf-8');
  console.log(`\n✅ Сохранено в scraped-businesses.json`);
  console.log(`\nСледующий шаг: node get-phones.js`);
}

massSearch().catch(console.error);
