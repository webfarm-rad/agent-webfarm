const { chromium } = require('playwright');
const fs = require('fs');

async function getPhones() {
  const data = JSON.parse(fs.readFileSync('./scraped-businesses.json', 'utf-8'));

  const browser = await chromium.launch({
    headless: false,
    slowMo: 100
  });

  const context = await browser.newContext({
    locale: 'ru-RU'
  });

  const page = await context.newPage();

  console.log('\n🔍 Собираю телефоны для каждого бизнеса...\n');

  for (const business of data.businesses) {
    console.log(`📍 ${business.name} (${business.city})`);

    try {
      await page.goto(business.link, { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.waitForTimeout(3000);

      // Ищем телефон на странице
      const phone = await page.evaluate(() => {
        // Вариант 1: кнопка с телефоном
        const phoneBtn = document.querySelector('[href^="tel:"]');
        if (phoneBtn) return phoneBtn.textContent.trim();

        // Вариант 2: текст с телефоном
        const phoneText = document.querySelector('.business-contacts-view__text');
        if (phoneText && phoneText.textContent.includes('+7')) {
          return phoneText.textContent.trim();
        }

        // Вариант 3: любой текст с +7
        const allText = document.body.innerText;
        const match = allText.match(/\+7\s*\(?\d{3}\)?\s*\d{3}[-\s]?\d{2}[-\s]?\d{2}/);
        return match ? match[0] : null;
      });

      if (phone) {
        business.phone = phone;
        console.log(`   ✅ ${phone}`);
      } else {
        console.log(`   ❌ Телефон не найден`);
      }

    } catch (e) {
      console.log(`   ⚠️  Ошибка: ${e.message}`);
    }

    await page.waitForTimeout(2000);
  }

  // Сохраняем обновлённые данные
  fs.writeFileSync('./scraped-businesses.json', JSON.stringify(data, null, 2), 'utf-8');

  console.log('\n✅ Готово! Данные обновлены в scraped-businesses.json\n');

  await browser.close();
}

getPhones().catch(console.error);
