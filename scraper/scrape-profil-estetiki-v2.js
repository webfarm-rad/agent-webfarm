const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();
  
  console.log('=== STEP 1: Main page ===');
  await page.goto('https://yandex.com/maps/org/132926595279/', { 
    waitUntil: 'networkidle',
    timeout: 60000 
  });
  
  console.log('Waiting 15 seconds for possible CAPTCHA solving...');
  await page.waitForTimeout(15000);
  
  console.log('Extracting main page data...');
  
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
      otherInfo: {},
      features: []
    };
    
    // Business name
    const nameEl = document.querySelector('h1.orgpage-header-view__header, .card-title-view__title');
    if (nameEl) data.name = nameEl.textContent.trim();
    
    // Rating and reviews
    const ratingEl = document.querySelector('.business-rating-badge-view__rating, .business-card-rating-view__rating');
    if (ratingEl) data.rating = ratingEl.textContent.trim();
    
    const reviewCountEl = document.querySelector('.business-rating-badge-view__text, .business-card-rating-view__count');
    if (reviewCountEl) data.reviewCount = reviewCountEl.textContent.trim();
    
    // Address
    const addressEl = document.querySelector('.orgpage-header-view__address, .business-card-title-view__address');
    if (addressEl) data.address = addressEl.textContent.trim();
    
    // Phone
    const phoneEls = document.querySelectorAll('.orgpage-phones-view__phone-number, .business-contacts-view__phone-number');
    phoneEls.forEach(el => {
      const phone = el.textContent.trim();
      if (phone && !data.phone) data.phone = phone;
    });
    
    // Website
    const websiteEl = document.querySelector('.orgpage-header-view__link, a[href*="http"]');
    if (websiteEl && websiteEl.href && !websiteEl.href.includes('yandex')) {
      data.website = websiteEl.href;
    }
    
    // Categories
    const categoryEls = document.querySelectorAll('.business-card-title-view__category');
    categoryEls.forEach(el => {
      data.categories.push(el.textContent.trim());
    });
    
    // Description
    const descSelectors = [
      '.business-card-title-view__description',
      '.business-snippet-view__description',
      '.orgpage-description-view__description'
    ];
    for (const selector of descSelectors) {
      const descEl = document.querySelector(selector);
      if (descEl) {
        data.description = descEl.textContent.trim();
        break;
      }
    }
    
    // Working hours
    const hoursContainer = document.querySelector('.business-working-hours-view');
    if (hoursContainer) {
      const hoursText = hoursContainer.textContent.trim();
      data.workingHours.push(hoursText);
    }
    
    // Features
    const featureEls = document.querySelectorAll('.business-features-view__item, .orgpage-features-view__item');
    featureEls.forEach(el => {
      const feature = el.textContent.trim();
      if (feature) {
        data.features.push(feature);
      }
    });
    
    // Photos
    const photoUrls = new Set();
    const imgEls = document.querySelectorAll('img[src*="avatars.mds.yandex.net"], img[src*="avatars.dzeninfra.ru"]');
    imgEls.forEach(img => {
      if (img.src) {
        let url = img.src.replace(/\/\d+x\d+/, '/orig');
        photoUrls.add(url);
      }
    });
    
    const bgImgEls = document.querySelectorAll('[style*="background-image"]');
    bgImgEls.forEach(el => {
      const style = el.getAttribute('style');
      const match = style.match(/url\(["']?([^"')]+)["']?\)/);
      if (match && (match[1].includes('avatars.mds.yandex.net') || match[1].includes('avatars.dzeninfra.ru'))) {
        let url = match[1].replace(/\/\d+x\d+/, '/orig');
        photoUrls.add(url);
      }
    });
    
    data.photos = Array.from(photoUrls);
    
    return data;
  });
  
  console.log('Main page data extracted');
  console.log('- Name:', businessData.name);
  console.log('- Rating:', businessData.rating);
  console.log('- Photos:', businessData.photos.length);
  
  // Navigate to prices page
  console.log('\n=== STEP 2: Services/Pricing page ===');
  await page.goto('https://yandex.com/maps/org/132926595279/prices/', { 
    waitUntil: 'networkidle',
    timeout: 60000 
  });
  
  await page.waitForTimeout(3000);
  
  console.log('Extracting services and pricing...');
  
  const servicesData = await page.evaluate(() => {
    const services = [];
    const pricing = [];
    
    // Method 1: Menu items with prices
    const menuItems = document.querySelectorAll('.business-menu-view__item, .orgpage-prices-view__item');
    menuItems.forEach(item => {
      const titleEl = item.querySelector('.business-menu-view__item-title, .orgpage-prices-view__title, h3, h4');
      const priceEl = item.querySelector('.business-menu-view__item-price, .orgpage-prices-view__price, .price');
      const descEl = item.querySelector('.business-menu-view__item-description, .orgpage-prices-view__description');
      
      if (titleEl) {
        const title = titleEl.textContent.trim();
        const price = priceEl ? priceEl.textContent.trim() : '';
        const desc = descEl ? descEl.textContent.trim() : '';
        
        services.push(title);
        
        if (price) {
          pricing.push({
            service: title,
            price: price,
            description: desc
          });
        }
      }
    });
    
    // Method 2: Look for any price-like patterns
    const allText = document.body.innerText;
    const priceMatches = allText.matchAll(/(.+?)\s*[—–-]\s*(\d+[\s\u00A0]?\d*\s*₽)/g);
    for (const match of priceMatches) {
      const service = match[1].trim();
      const price = match[2].trim();
      if (service.length < 100 && service.length > 3) {
        pricing.push({
          service: service,
          price: price,
          description: ''
        });
      }
    }
    
    // Method 3: Service groups/categories
    const categoryHeaders = document.querySelectorAll('.business-menu-view__category, .orgpage-prices-view__category');
    categoryHeaders.forEach(header => {
      const category = header.textContent.trim();
      if (category) {
        services.push(`[КАТЕГОРИЯ] ${category}`);
      }
    });
    
    return { services, pricing };
  });
  
  if (servicesData.services.length > 0) {
    businessData.services = [...new Set([...businessData.services, ...servicesData.services])];
  }
  if (servicesData.pricing.length > 0) {
    businessData.pricing = servicesData.pricing;
  }
  
  console.log('Services found:', businessData.services.length);
  console.log('Pricing items found:', businessData.pricing.length);
  
  // Navigate to reviews page to get review count
  console.log('\n=== STEP 3: Reviews page ===');
  try {
    await page.goto('https://yandex.com/maps/org/132926595279/reviews/', { 
      waitUntil: 'networkidle',
      timeout: 30000 
    });
    
    await page.waitForTimeout(2000);
    
    const reviewsData = await page.evaluate(() => {
      const reviewCountEl = document.querySelector('.business-reviews-card-view__count, .business-rating-amount-view__amount');
      const avgRatingEl = document.querySelector('.business-rating-badge-view__rating');
      
      return {
        reviewCount: reviewCountEl ? reviewCountEl.textContent.trim() : '',
        avgRating: avgRatingEl ? avgRatingEl.textContent.trim() : ''
      };
    });
    
    if (reviewsData.reviewCount) {
      businessData.reviewCount = reviewsData.reviewCount;
    }
    if (reviewsData.avgRating) {
      businessData.rating = reviewsData.avgRating;
    }
    
    console.log('Reviews:', businessData.reviewCount);
  } catch (e) {
    console.log('Could not access reviews page:', e.message);
  }
  
  // Save to file
  const outputPath = '/Users/radium/agent webfarm/scraper/profil-estetiki-info.json';
  fs.writeFileSync(outputPath, JSON.stringify(businessData, null, 2), 'utf-8');
  
  console.log('\n=== SCRAPING COMPLETE ===');
  console.log('Data saved to:', outputPath);
  console.log('\n=== SUMMARY ===');
  console.log('Business:', businessData.name);
  console.log('Rating:', businessData.rating, '(', businessData.reviewCount, 'reviews )');
  console.log('Address:', businessData.address);
  console.log('Phone:', businessData.phone);
  console.log('Website:', businessData.website || 'Not found');
  console.log('Categories:', businessData.categories.join(', ') || 'Not found');
  console.log('Description:', businessData.description ? businessData.description.substring(0, 100) + '...' : 'Not found');
  console.log('\nPhotos:', businessData.photos.length);
  console.log('Services:', businessData.services.length);
  console.log('Pricing items:', businessData.pricing.length);
  console.log('Features:', businessData.features.length);
  console.log('Working hours:', businessData.workingHours.length > 0 ? 'Yes' : 'Not found');
  
  if (businessData.services.length > 0) {
    console.log('\n=== SERVICES (first 10) ===');
    businessData.services.slice(0, 10).forEach((service, i) => {
      console.log(`${i + 1}. ${service}`);
    });
  }
  
  if (businessData.pricing.length > 0) {
    console.log('\n=== PRICING (first 10) ===');
    businessData.pricing.slice(0, 10).forEach((item, i) => {
      console.log(`${i + 1}. ${item.service} — ${item.price}`);
      if (item.description) console.log(`   ${item.description}`);
    });
  }
  
  await browser.close();
})();
