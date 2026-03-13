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

  console.log('\n🔍 Проверяю наличие сайтов у бизнесов...\n');

  for (const business of data.businesses) {
    console.log(`📍 ${business.name} (${business.city})`);

    try {
      await page.goto(business.link, { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.waitForTimeout(3000);

      // Ищем сайт на странице
      const websiteInfo = await page.evaluate(() => {
        // Ищем в блоке контактов - специфичный селектор для Яндекс.Карт
        const contactsBlock = document.querySelector('.business-contacts-view');

        // Ищем ссылку с текстом "Сайт" или иконкой сайта
        const websiteLink = Array.from(document.querySelectorAll('a')).find(link => {
          const text = link.textContent.toLowerCase();
          const href = link.href;

          // Пропускаем внутренние ссылки Яндекса
          if (href.includes('yandex') || href.includes('ya.ru') ||
              href.includes('tel:') || href.includes('mailto:') ||
              href.includes('vk.com') || href.includes('instagram.com') ||
              href.includes('facebook.com') || href.includes('whatsapp')) {
            return false;
          }

          // Ищем явное упоминание "сайт" в тексте ссылки
          return text.includes('сайт') || text.includes('site') ||
                 link.classList.contains('business-urls') ||
                 (href.startsWith('http') && !href.includes('.js') && !href.includes('.css'));
        });

        // Ищем в контактах текст с www. или http
        let websiteText = null;
        if (contactsBlock) {
          const text = contactsBlock.innerText;
          const match = text.match(/(www\.|https?:\/\/)([a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,})/);
          if (match) websiteText = match[0];
        }

        return {
          link: websiteLink ? websiteLink.href : websiteText,
          linkText: websiteLink ? websiteLink.textContent.trim() : null
        };
      });

      if (websiteInfo.link) {
        business.website = websiteInfo.link;
        business.hasWebsite = true;
        console.log(`   ❌ Есть сайт: ${websiteInfo.link} (${websiteInfo.linkText || ''})`);
      } else {
        business.hasWebsite = false;
        console.log(`   ✅ Сайта НЕТ - подходит!`);
      }

      // Собираем дополнительную информацию
      const additionalInfo = await page.evaluate(() => {
        const hours = document.querySelector('.business-schedule-view')?.textContent?.trim();
        const description = document.querySelector('.business-card-title-view__description')?.textContent?.trim();

        return { hours, description };
      });

      if (additionalInfo.hours) business.hours = additionalInfo.hours;
      if (additionalInfo.description) business.description = additionalInfo.description;

    } catch (e) {
      console.log(`   ⚠️  Ошибка: ${e.message}`);
      business.hasWebsite = 'error';
    }

    await page.waitForTimeout(2000);
  }

  // Фильтруем только те, у кого НЕТ сайта
  const businessesWithoutWebsite = data.businesses.filter(b => b.hasWebsite === false);

  console.log(`\n\n📊 Итого:`);
  console.log(`   Всего проверено: ${data.businesses.length}`);
  console.log(`   БЕЗ сайта: ${businessesWithoutWebsite.length}`);
  console.log(`   С сайтом: ${data.businesses.filter(b => b.hasWebsite === true).length}`);
  console.log(`   Неясно: ${data.businesses.filter(b => b.hasWebsite === 'unclear').length}`);

  // Сохраняем обновлённые данные
  fs.writeFileSync('./scraped-businesses.json', JSON.stringify(data, null, 2), 'utf-8');

  // Сохраняем отфильтрованный список (только без сайтов)
  const filtered = {
    timestamp: new Date().toISOString(),
    total: businessesWithoutWebsite.length,
    businesses: businessesWithoutWebsite
  };
  fs.writeFileSync('./leads-no-website.json', JSON.stringify(filtered, null, 2), 'utf-8');

  console.log(`\n✅ Готово!`);
  console.log(`   Все данные: scraped-businesses.json`);
  console.log(`   Только без сайтов: leads-no-website.json\n`);

  await browser.close();
}

checkWebsites().catch(console.error);
