const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const https = require('https');
const http = require('http');

const IMG_DIR = path.join(__dirname, '..', 'sites', 'cosmetology-profiljestetiki', 'img');

const searches = [
  { query: 'интенсивный уход лицо косметолог процедура нанесение', filename: 'detail-care.jpg' },
  { query: 'миндальный пилинг нанесение лицо процедура', filename: 'detail-peeling.jpg' },
  { query: 'биоревитализация веки глаза инъекция косметолог', filename: 'detail-biorev-eye.jpg' },
  { query: 'биоревитализация лицо шприц гиалуроновая кислота', filename: 'detail-biorev-style.jpg' },
  { query: 'биоревитализация глубокая возрастная кожа процедура', filename: 'detail-biorev-strong.jpg' },
  { query: 'мезотерапия волос инъекция кожа головы трихолог', filename: 'detail-hair-meso.jpg' },
  { query: 'чистка лица механическая ультразвук косметолог', filename: 'detail-cleaning.jpg' },
];

function downloadImage(url, filepath) {
  return new Promise((resolve, reject) => {
    const protocol = url.startsWith('https') ? https : http;
    const request = protocol.get(url, {
      timeout: 15000,
      headers: {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Accept': 'image/*',
      }
    }, (response) => {
      if (response.statusCode >= 300 && response.statusCode < 400 && response.headers.location) {
        downloadImage(response.headers.location, filepath).then(resolve).catch(reject);
        return;
      }
      if (response.statusCode !== 200) { reject(new Error(`HTTP ${response.statusCode}`)); return; }
      const fileStream = fs.createWriteStream(filepath);
      response.pipe(fileStream);
      fileStream.on('finish', () => {
        fileStream.close();
        const stats = fs.statSync(filepath);
        if (stats.size < 5000) { fs.unlinkSync(filepath); reject(new Error('Too small')); }
        else resolve(filepath);
      });
      fileStream.on('error', reject);
    });
    request.on('timeout', () => { request.destroy(); reject(new Error('Timeout')); });
    request.on('error', reject);
  });
}

async function searchAndDownload(page, search) {
  const filepath = path.join(IMG_DIR, search.filename);
  if (fs.existsSync(filepath)) { console.log(`✓ SKIP ${search.filename}`); return true; }
  try {
    await page.goto(`https://yandex.ru/images/search?text=${encodeURIComponent(search.query)}&isize=medium&type=photo`, { waitUntil: 'domcontentloaded', timeout: 20000 });
    await page.waitForTimeout(2000 + Math.random() * 1500);
    const imageUrls = await page.evaluate(() => {
      const urls = [];
      const links = document.querySelectorAll('a[href*="img_url="]');
      for (const link of links) {
        try { const u = new URL(link.href); const img = u.searchParams.get('img_url'); if (img && !urls.includes(img)) urls.push(img); } catch(e) {}
      }
      if (urls.length < 3) {
        document.querySelectorAll('img.ImagesContentImage-Image').forEach(img => { if (img.src?.startsWith('http')) urls.push(img.src.replace('&n=13', '&n=33')); });
      }
      return urls.slice(0, 10);
    });
    for (const url of imageUrls) {
      try { await downloadImage(url, filepath); const s = fs.statSync(filepath); console.log(`✓ OK ${search.filename} (${Math.round(s.size/1024)}KB)`); return true; } catch(e) {}
    }
    const thumbs = await page.evaluate(() => Array.from(document.querySelectorAll('img.ImagesContentImage-Image')).slice(0, 5).map(i => i.src).filter(Boolean));
    for (const t of thumbs) { try { await downloadImage(t, filepath); console.log(`✓ OK ${search.filename} [thumb]`); return true; } catch(e) {} }
    console.log(`✗ FAIL ${search.filename}`); return false;
  } catch(e) { console.log(`✗ ERROR ${search.filename}: ${e.message}`); return false; }
}

(async () => {
  console.log(`Downloading ${searches.length} detail photos...\n`);
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36', viewport: { width: 1280, height: 800 }, locale: 'ru-RU' });
  const page = await context.newPage();
  let ok = 0;
  for (let i = 0; i < searches.length; i++) {
    if (await searchAndDownload(page, searches[i])) ok++;
    if (i < searches.length - 1) await page.waitForTimeout(1000 + Math.random() * 1500);
  }
  await browser.close();
  console.log(`\nСкачано: ${ok}/${searches.length}`);
})();
