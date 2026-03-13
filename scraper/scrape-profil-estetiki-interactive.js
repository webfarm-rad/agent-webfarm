const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const page = await browser.newPage();
  
  console.log('=== Opening Yandex Maps page ===');
  await page.goto('https://yandex.com/maps/org/132926595279/', { 
    waitUntil: 'domcontentloaded',
    timeout: 60000 
  });
  
  console.log('\n⏸️  PAUSED FOR 45 SECONDS ⏸️');
  console.log('Please:');
  console.log('1. Solve CAPTCHA if needed');
  console.log('2. Click on "Товары и услуги" tab to load services');
  console.log('3. Scroll through all services');
  console.log('4. Click on photos to view gallery');
  console.log('5. Wait for script to continue automatically...\n');
  
  await page.waitForTimeout(45000);
  
  console.log('\n=== Starting extraction ===');
  
  const businessData = await page.evaluate(() => {
    const data = {
      name: '',
      description: '',
      rating: '',
      reviewCount: '',
      workingHours: [],
      services: [],
      pricing: [],
      photos: [],
      address: '',
      phone: '',
      website: '',
      categories: [],
      features: [],
      allText: ''
    };
    
    // Capture ALL text on page for manual review
    data.allText = document.body.innerText;
    
    // Business name
    const nameSelectors = [
      'h1.orgpage-header-view__header',
      '.card-title-view__title',
      'h1',
      '.business-card-title-view__title'
    ];
    for (const selector of nameSelectors) {
      const el = document.querySelector(selector);
      if (el && el.textContent.trim()) {
        data.name = el.textContent.trim();
        break;
      }
    }
    
    // Rating
    const ratingSelectors = [
      '.business-rating-badge-view__rating',
      '.business-card-rating-view__rating',
      '[class*="rating"]'
    ];
    for (const selector of ratingSelectors) {
      const el = document.querySelector(selector);
      if (el && el.textContent.includes('Рейтинг')) {
        data.rating = el.textContent.trim();
        break;
      }
    }
    
    // Review count
    const reviewSelectors = [
      '.business-rating-badge-view__text',
      '.business-card-rating-view__count',
      '.business-reviews-card-view__count'
    ];
    for (const selector of reviewSelectors) {
      const el = document.querySelector(selector);
      if (el) {
        data.reviewCount = el.textContent.trim();
        break;
      }
    }
    
    // Address
    const addressSelectors = [
      '.orgpage-header-view__address',
      '.business-card-title-view__address',
      '[class*="address"]'
    ];
    for (const selector of addressSelectors) {
      const el = document.querySelector(selector);
      if (el && el.textContent.includes('Краснодар')) {
        data.address = el.textContent.trim();
        break;
      }
    }
    
    // Phone
    const phoneSelectors = [
      '.orgpage-phones-view__phone-number',
      '.business-contacts-view__phone-number',
      'a[href^="tel:"]',
      '[class*="phone"]'
    ];
    for (const selector of phoneSelectors) {
      const elements = document.querySelectorAll(selector);
      elements.forEach(el => {
        const text = el.textContent.trim();
        if (text.match(/\+7|8\s?\(?\d{3}\)?/)) {
          if (!data.phone) data.phone = text;
        }
      });
    }
    
    // Website
    const links = document.querySelectorAll('a[href^="http"]');
    links.forEach(link => {
      if (!link.href.includes('yandex') && !link.href.includes('google') && !link.href.includes('apple')) {
        if (!data.website) data.website = link.href;
      }
    });
    
    // Categories
    const categoryEls = document.querySelectorAll('.business-card-title-view__category, [class*="category"]');
    categoryEls.forEach(el => {
      const cat = el.textContent.trim();
      if (cat && cat.length < 50 && !data.categories.includes(cat)) {
        data.categories.push(cat);
      }
    });
    
    // Description
    const descSelectors = [
      '.business-card-title-view__description',
      '.business-snippet-view__description',
      '.orgpage-description-view__description',
      '[class*="description"]'
    ];
    for (const selector of descSelectors) {
      const el = document.querySelector(selector);
      if (el && el.textContent.length > 20) {
        data.description = el.textContent.trim();
        break;
      }
    }
    
    // Working hours
    const hoursEls = document.querySelectorAll('.business-working-hours-view, [class*="working-hours"], [class*="hours"]');
    hoursEls.forEach(el => {
      const text = el.textContent.trim();
      if (text && text.length > 5) {
        data.workingHours.push(text);
      }
    });
    
    // Services - try multiple selectors
    const serviceSelectors = [
      '.business-menu-view__item-title',
      '.orgpage-prices-view__item',
      '.business-services-view__item',
      '[class*="service"]',
      '[class*="menu-item"]',
      'h3', 'h4'
    ];
    
    const serviceTexts = new Set();
    serviceSelectors.forEach(selector => {
      const elements = document.querySelectorAll(selector);
      elements.forEach(el => {
        const text = el.textContent.trim();
        if (text && text.length > 3 && text.length < 200) {
          serviceTexts.add(text);
        }
      });
    });
    
    data.services = Array.from(serviceTexts);
    
    // Pricing - look for price patterns
    const pricePattern = /(\d+[\s\u00A0]?\d*)\s*₽/g;
    const textNodes = document.body.innerText;
    const lines = textNodes.split('\n');
    
    lines.forEach(line => {
      if (pricePattern.test(line) && line.length < 200) {
        const match = line.match(/(.+?)\s*[—–-]?\s*(\d+[\s\u00A0]?\d*\s*₽)/);
        if (match) {
          data.pricing.push({
            service: match[1].trim(),
            price: match[2].trim()
          });
        }
      }
    });
    
    // Features
    const featureEls = document.querySelectorAll('.business-features-view__item, [class*="feature"]');
    featureEls.forEach(el => {
      const feature = el.textContent.trim();
      if (feature && feature.length < 100) {
        data.features.push(feature);
      }
    });
    
    // Photos - comprehensive collection
    const photoUrls = new Set();
    
    // All images
    const allImages = document.querySelectorAll('img');
    allImages.forEach(img => {
      if (img.src && (img.src.includes('avatars.mds.yandex.net') || img.src.includes('avatars.dzeninfra.ru'))) {
        let url = img.src;
        // Try to get original/large version
        url = url.replace(/\/\d+x\d+/, '/orig');
        url = url.replace(/\/XXS$/, '/XXL');
        url = url.replace(/\/S$/, '/XXL');
        url = url.replace(/\/M$/, '/XXL');
        url = url.replace(/\/L$/, '/XXL');
        photoUrls.add(url);
      }
    });
    
    // Background images
    const allElements = document.querySelectorAll('*');
    allElements.forEach(el => {
      const style = window.getComputedStyle(el);
      if (style.backgroundImage && style.backgroundImage !== 'none') {
        const match = style.backgroundImage.match(/url\(["']?([^"')]+)["']?\)/);
        if (match && (match[1].includes('avatars.mds.yandex.net') || match[1].includes('avatars.dzeninfra.ru'))) {
          let url = match[1];
          url = url.replace(/\/\d+x\d+/, '/orig');
          photoUrls.add(url);
        }
      }
    });
    
    data.photos = Array.from(photoUrls);
    
    return data;
  });
  
  // Save full page text for manual review
  const textOutputPath = '/Users/radium/agent webfarm/scraper/profil-estetiki-fulltext.txt';
  fs.writeFileSync(textOutputPath, businessData.allText, 'utf-8');
  delete businessData.allText;
  
  // Save structured data
  const outputPath = '/Users/radium/agent webfarm/scraper/profil-estetiki-info.json';
  fs.writeFileSync(outputPath, JSON.stringify(businessData, null, 2), 'utf-8');
  
  console.log('\n=== EXTRACTION COMPLETE ===');
  console.log('\n=== SUMMARY ===');
  console.log('Business:', businessData.name);
  console.log('Rating:', businessData.rating);
  console.log('Reviews:', businessData.reviewCount);
  console.log('Address:', businessData.address);
  console.log('Phone:', businessData.phone);
  console.log('Website:', businessData.website || 'Not found');
  console.log('Categories:', businessData.categories.length, '-', businessData.categories.join(', '));
  console.log('Description:', businessData.description ? (businessData.description.substring(0, 100) + '...') : 'Not found');
  console.log('\n=== COLLECTED DATA ===');
  console.log('Photos:', businessData.photos.length);
  console.log('Services:', businessData.services.length);
  console.log('Pricing items:', businessData.pricing.length);
  console.log('Features:', businessData.features.length);
  console.log('Working hours entries:', businessData.workingHours.length);
  
  console.log('\n=== FILES SAVED ===');
  console.log('1. Structured data:', outputPath);
  console.log('2. Full page text:', textOutputPath);
  
  if (businessData.services.length > 0) {
    console.log('\n=== SERVICES (first 20) ===');
    businessData.services.slice(0, 20).forEach((service, i) => {
      console.log(`${i + 1}. ${service}`);
    });
  }
  
  if (businessData.pricing.length > 0) {
    console.log('\n=== PRICING (first 20) ===');
    businessData.pricing.slice(0, 20).forEach((item, i) => {
      console.log(`${i + 1}. ${item.service} — ${item.price}`);
    });
  }
  
  if (businessData.photos.length > 0) {
    console.log('\n=== PHOTOS (first 10 URLs) ===');
    businessData.photos.slice(0, 10).forEach((url, i) => {
      console.log(`${i + 1}. ${url}`);
    });
  }
  
  console.log('\n✅ Script complete. Browser will close in 5 seconds...');
  await page.waitForTimeout(5000);
  
  await browser.close();
})();
