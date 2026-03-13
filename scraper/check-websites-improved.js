const { chromium } = require('playwright');
const fs = require('fs');

async function checkWebsites() {
  const data = JSON.parse(fs.readFileSync('./scraped-businesses.json', 'utf-8'));

  const browser = await chromium.launch({
    headless: false,
    slowMo: 100
  });

  const context = await browser.newContext({
    locale: 'ru-RU'
  });

  const page = await context.newPage();

  console.log('\n🔍 Проверяю наличие сайтов у бизнесов (улучшенная версия)...\n');

  for (const business of data.businesses) {
    console.log(`📍 ${business.name} (${business.city})`);

    try {
      await page.goto(business.link, { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.waitForTimeout(3000);

      // СОБИРАЕМ ТЕЛЕФОН (если ещё нет)
      if (business.phone === 'нет данных') {
        try {
          // Ищем скрытый телефон и кликаем "Показать"
          const phoneButton = await page.locator('button:has-text("Показать телефон")').first();
          if (await phoneButton.isVisible({ timeout: 1000 })) {
            await phoneButton.click();
            await page.waitForTimeout(500);
          }
        } catch {}

        // Извлекаем телефон
        const phone = await page.evaluate(() => {
          const telLink = document.querySelector('a[href^="tel:"]');
          if (telLink) {
            const href = telLink.getAttribute('href');
            return href.replace('tel:', '').trim();
          }

          // Поиск по паттерну в тексте
          const text = document.body.innerText;
          const match = text.match(/\+7\s*\(?\d{3}\)?\s*\d{3}[-\s]?\d{2}[-\s]?\d{2}/);
          return match ? match[0] : null;
        });

        if (phone) {
          business.phone = phone;
          console.log(`      📞 Телефон: ${phone}`);
        } else {
          console.log(`      ❌ Телефон не найден`);
        }
      }

      // УЛУЧШЕННАЯ ПРОВЕРКА САЙТОВ - ищем ВСЕ внешние ссылки + текст на странице
      const websiteInfo = await page.evaluate(() => {
        // ДОПОЛНИТЕЛЬНАЯ ПРОВЕРКА: ищем упоминания доменов в ТЕКСТЕ страницы
        const pageText = document.body.innerText.toLowerCase();
        const bannedInText = ['clients.site', 'yclients.com', 'dikidi.ru', 'taplink.cc', 'tilda.cc', 'wix.com'];

        for (const banned of bannedInText) {
          if (pageText.includes(banned)) {
            return {
              websites: [{ url: 'https://' + banned, text: 'найдено в тексте страницы', context: 'text' }],
              total: 1
            };
          }
        }

        const socialNetworks = [
          'vk.com', 'vk.me', 'vkontakte.ru',
          'instagram.com', 'instagr.am',
          'facebook.com', 'fb.com', 'fb.me',
          'telegram.me', 't.me', 'telegram.org',
          'whatsapp.com', 'wa.me', 'api.whatsapp.com', 'ultramsg.com', 'chat-api.com',
          'viber.com', 'chats.viber.com', 'viber.click',
          'twitter.com', 'x.com',
          'ok.ru', 'odnoklassniki.ru',
          'youtube.com', 'youtu.be',
          'tiktok.com',
          'linkedin.com',
          'snapchat.com'
        ];

        const constructors = [
          'taplink.cc', 'taplink.ru', 'taplink.at',
          'tilda.cc', 'tilda.ws',
          'wix.com',
          'nethouse.ru',
          '2gis.biz',
          'zoon.ru',
          'clients.site', 'sites.google.com',
          'yclients.com', 'dikidi.ru', 'alteg.ru', 'n720598.yclients.com',
          'yclients.com'
        ];

        const yandexDomains = [
          'yandex.ru', 'yandex.com', 'ya.ru',
          'maps.yandex.ru', 'maps.yandex.com'
        ];

        // Функция проверки - является ли URL внешним сайтом
        const isRealWebsite = (url) => {
          try {
            if (!url || !url.startsWith('http')) return false;

            const domain = new URL(url).hostname.toLowerCase();

            // Пропускаем социальные сети
            if (socialNetworks.some(sn => domain.includes(sn))) return false;

            // Пропускаем конструкторы (НЕ считаем их сайтами)
            if (constructors.some(c => domain.includes(c))) return false;

            // Пропускаем Яндекс
            if (yandexDomains.some(yd => domain.includes(yd))) return false;

            // Пропускаем служебные
            if (url.includes('tel:') || url.includes('mailto:')) return false;

            return true;
          } catch {
            return false;
          }
        };

        // Ищем ВСЕ ссылки на странице
        const allLinks = Array.from(document.querySelectorAll('a[href]'));
        const websites = [];

        for (const link of allLinks) {
          const href = link.href;
          const text = link.textContent.trim().toLowerCase();

          if (isRealWebsite(href)) {
            websites.push({
              url: href,
              text: text,
              context: link.closest('[class*="contact"]') ? 'contacts' : 'other'
            });
          }
        }

        // Также ищем URL в тексте (без ссылок)
        const bodyText = document.body.innerText;
        const urlMatches = bodyText.match(/(?:https?:\/\/|www\.)[a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,}/g) || [];

        for (const match of urlMatches) {
          const fullUrl = match.startsWith('http') ? match : 'https://' + match;
          if (isRealWebsite(fullUrl)) {
            websites.push({
              url: fullUrl,
              text: 'найдено в тексте',
              context: 'text'
            });
          }
        }

        // Убираем дубликаты
        const uniqueWebsites = [...new Map(websites.map(w => [w.url, w])).values()];

        return {
          websites: uniqueWebsites,
          total: uniqueWebsites.length
        };
      });

      if (websiteInfo.total > 0) {
        business.website = websiteInfo.websites[0].url;
        business.hasWebsite = true;
        business.websiteContext = websiteInfo.websites[0].context;
        console.log(`   ❌ Есть сайт: ${websiteInfo.websites[0].url}`);
        if (websiteInfo.total > 1) {
          console.log(`      (найдено ещё ${websiteInfo.total - 1} URL)`);
        }
      } else {
        business.hasWebsite = false;
        console.log(`   ✅ Сайта НЕТ - подходит!`);
      }

      // Собираем дополнительную информацию для оценки уровня
      const businessLevel = await page.evaluate(() => {
        const reviews = document.querySelector('[class*="reviews"]')?.textContent;
        const rating = document.querySelector('[class*="rating"]')?.textContent;
        const photos = document.querySelectorAll('[class*="photo"]').length;
        const hours = document.querySelector('[class*="schedule"]')?.textContent;
        const description = document.querySelector('[class*="description"]')?.textContent;

        // Извлекаем числа
        const reviewCount = reviews ? parseInt(reviews.match(/\d+/)?.[0] || '0') : 0;
        const ratingValue = rating ? parseFloat(rating.match(/[\d,\.]+/)?.[0]?.replace(',', '.') || '0') : 0;

        return {
          reviewCount,
          ratingValue,
          photosCount: photos,
          hasHours: !!hours,
          hasDescription: !!description
        };
      });

      // АВТОМАТИЧЕСКАЯ ОЦЕНКА УРОВНЯ БИЗНЕСА
      let level = 'BASIC'; // landing (3-5K)
      let levelScore = 0;

      // Чем больше отзывов = серьезнее бизнес
      if (businessLevel.reviewCount > 50) levelScore += 3;
      else if (businessLevel.reviewCount > 20) levelScore += 2;
      else if (businessLevel.reviewCount > 5) levelScore += 1;

      // Высокий рейтинг
      if (businessLevel.ratingValue >= 4.7) levelScore += 2;
      else if (businessLevel.ratingValue >= 4.3) levelScore += 1;

      // Много фото = заботятся о презентации
      if (businessLevel.photosCount > 15) levelScore += 2;
      else if (businessLevel.photosCount > 5) levelScore += 1;

      // Есть график работы и описание
      if (businessLevel.hasHours && businessLevel.hasDescription) levelScore += 1;

      // Определяем уровень сайта
      if (levelScore >= 6) {
        level = 'FULL'; // полноценный сайт (8-10K)
      } else if (levelScore >= 3) {
        level = 'STANDARD'; // средний сайт (5-7K)
      }

      business.level = level;
      business.levelScore = levelScore;
      business.reviewCount = businessLevel.reviewCount;
      business.ratingValue = businessLevel.ratingValue;
      business.photosCount = businessLevel.photosCount;

      console.log(`      Уровень: ${level} (score: ${levelScore}) - ${businessLevel.reviewCount} отзывов, ${businessLevel.ratingValue} рейтинг`);

    } catch (e) {
      console.log(`   ⚠️  Ошибка: ${e.message}`);
      business.hasWebsite = 'error';
    }

    await page.waitForTimeout(2000);
  }

  // Фильтруем только те, у кого НЕТ сайта
  const businessesWithoutWebsite = data.businesses.filter(b => b.hasWebsite === false);

  // Статистика по уровням
  const byLevel = {
    BASIC: businessesWithoutWebsite.filter(b => b.level === 'BASIC').length,
    STANDARD: businessesWithoutWebsite.filter(b => b.level === 'STANDARD').length,
    FULL: businessesWithoutWebsite.filter(b => b.level === 'FULL').length
  };

  console.log(`\n\n📊 Итого:`);
  console.log(`   Всего проверено: ${data.businesses.length}`);
  console.log(`   БЕЗ сайта: ${businessesWithoutWebsite.length}`);
  console.log(`   С сайтом: ${data.businesses.filter(b => b.hasWebsite === true).length}`);
  console.log(`   Ошибки: ${data.businesses.filter(b => b.hasWebsite === 'error').length}`);
  console.log(`\n📊 Распределение по уровням (без сайта):`);
  console.log(`   BASIC (landing, 3-5K): ${byLevel.BASIC}`);
  console.log(`   STANDARD (средний, 5-7K): ${byLevel.STANDARD}`);
  console.log(`   FULL (полный, 8-10K): ${byLevel.FULL}`);

  // Сохраняем обновлённые данные
  fs.writeFileSync('./scraped-businesses.json', JSON.stringify(data, null, 2), 'utf-8');

  // Сохраняем отфильтрованный список (только без сайтов)
  const filtered = {
    timestamp: new Date().toISOString(),
    total: businessesWithoutWebsite.length,
    byLevel: byLevel,
    businesses: businessesWithoutWebsite
  };
  fs.writeFileSync('./leads-no-website.json', JSON.stringify(filtered, null, 2), 'utf-8');

  console.log(`\n✅ Готово!`);
  console.log(`   Все данные: scraped-businesses.json`);
  console.log(`   Только без сайтов: leads-no-website.json\n`);

  await browser.close();
}

checkWebsites().catch(console.error);
