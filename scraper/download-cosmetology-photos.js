const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const https = require('https');
const http = require('http');

const IMG_DIR = path.join(__dirname, '..', 'sites', 'cosmetology-profiljestetiki', 'img');

const searches = [
  // Услуги (9)
  { query: 'массаж лица косметолог процедура', filename: 'service-massage.jpg' },
  { query: 'интенсивный уход за лицом косметология', filename: 'service-care.jpg' },
  { query: 'пилинг лица косметолог кабинет', filename: 'service-peeling.jpg' },
  { query: 'биоревитализация лица инъекции', filename: 'service-biorev-eye.jpg' },
  { query: 'биоревитализация гиалуроновая кислота лицо', filename: 'service-biorev-style.jpg' },
  { query: 'биоревитализация процедура косметолог шприц', filename: 'service-biorev-strong.jpg' },
  { query: 'ботокс инъекции лоб косметолог', filename: 'service-botox.jpg' },
  { query: 'мезотерапия волос процедура голова', filename: 'service-hair-meso.jpg' },
  { query: 'чистка лица ультразвуковая косметолог', filename: 'service-cleaning.jpg' },

  // Косметолог
  { query: 'косметолог женщина врач белый халат портрет', filename: 'doctor-nadezhda.jpg' },

  // Кабинет (6)
  { query: 'косметологический кабинет интерьер', filename: 'gallery-cabinet-1.jpg' },
  { query: 'кресло косметолога кабинет оборудование', filename: 'gallery-cabinet-2.jpg' },
  { query: 'косметологическое оборудование аппарат лазер', filename: 'gallery-equipment-1.jpg' },
  { query: 'профессиональная косметика препараты полка', filename: 'gallery-products.jpg' },
  { query: 'ресепшн клиника косметология интерьер', filename: 'gallery-reception.jpg' },
  { query: 'стерилизация инструменты косметология автоклав', filename: 'gallery-sterile.jpg' },

  // Процедуры (6)
  { query: 'биоревитализация процедура лицо пациент', filename: 'proc-biorev.jpg' },
  { query: 'ботулинотерапия процедура лоб пациент', filename: 'proc-botox.jpg' },
  { query: 'чистка лица ультразвук процедура', filename: 'proc-cleaning.jpg' },
  { query: 'пилинг нанесение маска лицо', filename: 'proc-peeling.jpg' },
  { query: 'мезотерапия волос инъекции голова', filename: 'proc-meso-hair.jpg' },
  { query: 'массаж лица спа расслабляющий', filename: 'proc-massage.jpg' },

  // О клинике (2)
  { query: 'косметологическая клиника интерьер уютный', filename: 'about-clinic.jpg' },
  { query: 'врач косметолог женщина портрет профессионал', filename: 'about-doctor.jpg' },

  // Портфолио (6)
  { query: 'биоревитализация результат лицо кожа', filename: 'work-biorev.jpg' },
  { query: 'ботокс результат лоб морщины до после', filename: 'work-botox.jpg' },
  { query: 'чистка лица результат чистая кожа', filename: 'work-cleaning.jpg' },
  { query: 'пилинг лица результат чистая кожа', filename: 'work-peeling.jpg' },
  { query: 'мезотерапия волос результат рост густые', filename: 'work-meso.jpg' },
  { query: 'массаж лица результат кожа сияние', filename: 'work-massage.jpg' },
];

function downloadImage(url, filepath) {
  return new Promise((resolve, reject) => {
    const protocol = url.startsWith('https') ? https : http;
    const request = protocol.get(url, {
      timeout: 15000,
      headers: {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'image/*',
      }
    }, (response) => {
      if (response.statusCode >= 300 && response.statusCode < 400 && response.headers.location) {
        downloadImage(response.headers.location, filepath).then(resolve).catch(reject);
        return;
      }
      if (response.statusCode !== 200) {
        reject(new Error(`HTTP ${response.statusCode}`));
        return;
      }
      const fileStream = fs.createWriteStream(filepath);
      response.pipe(fileStream);
      fileStream.on('finish', () => {
        fileStream.close();
        const stats = fs.statSync(filepath);
        if (stats.size < 5000) {
          fs.unlinkSync(filepath);
          reject(new Error('File too small'));
        } else {
          resolve(filepath);
        }
      });
      fileStream.on('error', reject);
    });
    request.on('timeout', () => { request.destroy(); reject(new Error('Timeout')); });
    request.on('error', reject);
  });
}

async function searchAndDownload(page, search) {
  const filepath = path.join(IMG_DIR, search.filename);

  if (fs.existsSync(filepath)) {
    console.log(`✓ SKIP ${search.filename} (exists)`);
    return true;
  }

  try {
    const searchUrl = `https://yandex.ru/images/search?text=${encodeURIComponent(search.query)}&isize=medium&type=photo`;
    await page.goto(searchUrl, { waitUntil: 'domcontentloaded', timeout: 20000 });
    await page.waitForTimeout(2000 + Math.random() * 1500);

    // Extract original image URLs from link hrefs (they contain img_url parameter)
    const imageUrls = await page.evaluate(() => {
      const urls = [];

      // Method 1: Get img_url from links
      const links = document.querySelectorAll('a[href*="img_url="]');
      for (const link of links) {
        try {
          const url = new URL(link.href);
          const imgUrl = url.searchParams.get('img_url');
          if (imgUrl && !urls.includes(imgUrl)) {
            urls.push(imgUrl);
          }
        } catch(e) {}
      }

      // Method 2: Get thumb URLs (smaller but reliable)
      if (urls.length < 3) {
        const imgs = document.querySelectorAll('img.ImagesContentImage-Image');
        for (const img of imgs) {
          if (img.src && img.src.startsWith('http')) {
            // Convert thumb to larger size
            const largeUrl = img.src.replace('&n=13', '&n=33');
            urls.push(largeUrl);
          }
        }
      }

      return urls.slice(0, 10);
    });

    console.log(`  ${search.filename}: found ${imageUrls.length} URLs`);

    // Try downloading
    for (let i = 0; i < imageUrls.length; i++) {
      try {
        await downloadImage(imageUrls[i], filepath);
        const stats = fs.statSync(filepath);
        console.log(`✓ OK ${search.filename} (${Math.round(stats.size/1024)}KB) [source ${i+1}]`);
        return true;
      } catch(e) {
        // Try next
      }
    }

    // Fallback: try Yandex thumbnails directly (always work)
    const thumbUrls = await page.evaluate(() => {
      const imgs = document.querySelectorAll('img.ImagesContentImage-Image');
      return Array.from(imgs).slice(0, 5).map(img => img.src).filter(Boolean);
    });

    for (const thumbUrl of thumbUrls) {
      try {
        await downloadImage(thumbUrl, filepath);
        const stats = fs.statSync(filepath);
        console.log(`✓ OK ${search.filename} (${Math.round(stats.size/1024)}KB) [thumb]`);
        return true;
      } catch(e) {}
    }

    console.log(`✗ FAIL ${search.filename}`);
    return false;
  } catch(e) {
    console.log(`✗ ERROR ${search.filename}: ${e.message}`);
    return false;
  }
}

(async () => {
  console.log(`Downloading ${searches.length} photos...\n`);

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    viewport: { width: 1280, height: 800 },
    locale: 'ru-RU'
  });

  const page = await context.newPage();

  let ok = 0, fail = 0;
  for (let i = 0; i < searches.length; i++) {
    const result = await searchAndDownload(page, searches[i]);
    if (result) ok++; else fail++;
    if (i < searches.length - 1) await page.waitForTimeout(1000 + Math.random() * 1500);
  }

  await browser.close();

  console.log(`\n=== ИТОГО ===`);
  console.log(`Скачано: ${ok}/${searches.length}, Ошибки: ${fail}`);

  const files = fs.readdirSync(IMG_DIR);
  console.log(`Файлов: ${files.length}`);
  let totalSize = 0;
  files.forEach(f => {
    const s = fs.statSync(path.join(IMG_DIR, f)).size;
    totalSize += s;
    console.log(`  ${f} — ${Math.round(s/1024)}KB`);
  });
  console.log(`Общий размер: ${Math.round(totalSize/1024/1024*10)/10}MB`);
})();
