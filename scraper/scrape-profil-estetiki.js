const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const browser = await chromium.launch({ headless: false });
  const page = await browser.newPage();
  
  console.log('Navigating to Yandex Maps page...');
  await page.goto('https://yandex.com/maps/org/132926595279/', { 
    waitUntil: 'networkidle',
    timeout: 60000 
  });
  
  console.log('Waiting 15 seconds for possible CAPTCHA solving...');
  await page.waitForTimeout(15000);
  
  console.log('Starting data extraction...');
  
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
      otherInfo: {}
    };
    
    // Business name
    const nameEl = document.querySelector('h1.orgpage-header-view__header');
    if (nameEl) data.name = nameEl.textContent.trim();
    
    // Rating and reviews
    const ratingEl = document.querySelector('.business-rating-badge-view__rating');
    if (ratingEl) data.rating = ratingEl.textContent.trim();
    
    const reviewCountEl = document.querySelector('.business-rating-badge-view__text');
    if (reviewCountEl) data.reviewCount = reviewCountEl.textContent.trim();
    
    // Address
    const addressEl = document.querySelector('.orgpage-header-view__address');
    if (addressEl) data.address = addressEl.textContent.trim();
    
    // Phone
    const phoneEl = document.querySelector('.orgpage-phones-view__phone-number');
    if (phoneEl) data.phone = phoneEl.textContent.trim();
    
    // Website
    const websiteEl = document.querySelector('.orgpage-header-view__link');
    if (websiteEl) data.website = websiteEl.href;
    
    // Categories
    const categoryEls = document.querySelectorAll('.business-card-title-view__category');
    categoryEls.forEach(el => {
      data.categories.push(el.textContent.trim());
    });
    
    // Description
    const descEl = document.querySelector('.business-card-title-view__description');
    if (descEl) data.description = descEl.textContent.trim();
    
    // Working hours
    const hoursEls = document.querySelectorAll('.business-working-hours-view__text');
    hoursEls.forEach(el => {
      data.workingHours.push(el.textContent.trim());
    });
    
    // Services - multiple possible selectors
    const serviceSelectors = [
      '.business-services-view__item',
      '.business-features-view__item',
      '.business-menu-view__item-title',
      '.orgpage-service-list-view__item'
    ];
    
    serviceSelectors.forEach(selector => {
      const serviceEls = document.querySelectorAll(selector);
      serviceEls.forEach(el => {
        const text = el.textContent.trim();
        if (text && !data.services.includes(text)) {
          data.services.push(text);
        }
      });
    });
    
    // Pricing information
    const priceSelectors = [
      '.business-menu-view__item-price',
      '.business-prices-view__item',
      '.price-item',
      '.orgpage-prices-view__item'
    ];
    
    priceSelectors.forEach(selector => {
      const priceEls = document.querySelectorAll(selector);
      priceEls.forEach(el => {
        const text = el.textContent.trim();
        if (text) {
          data.pricing.push(text);
        }
      });
    });
    
    // Photos - multiple approaches
    const photoUrls = new Set();
    
    // Method 1: img tags
    const imgEls = document.querySelectorAll('img[src*="avatars.mds.yandex.net"], img[src*="avatars.dzeninfra.ru"]');
    imgEls.forEach(img => {
      if (img.src && !img.src.includes('logo')) {
        // Get higher resolution version
        let url = img.src;
        url = url.replace(/\/\d+x\d+/, '/orig');
        photoUrls.add(url);
      }
    });
    
    // Method 2: background images
    const bgImgEls = document.querySelectorAll('[style*="background-image"]');
    bgImgEls.forEach(el => {
      const style = el.getAttribute('style');
      const match = style.match(/url\(["']?([^"')]+)["']?\)/);
      if (match && (match[1].includes('avatars.mds.yandex.net') || match[1].includes('avatars.dzeninfra.ru'))) {
        let url = match[1];
        url = url.replace(/\/\d+x\d+/, '/orig');
        photoUrls.add(url);
      }
    });
    
    // Method 3: gallery items
    const galleryEls = document.querySelectorAll('.business-photos-view__photo, .business-gallery-view__photo');
    galleryEls.forEach(el => {
      const imgEl = el.querySelector('img');
      if (imgEl && imgEl.src) {
        let url = imgEl.src;
        url = url.replace(/\/\d+x\d+/, '/orig');
        photoUrls.add(url);
      }
    });
    
    data.photos = Array.from(photoUrls);
    
    // Additional business info
    const featureEls = document.querySelectorAll('.business-features-view__item');
    featureEls.forEach(el => {
      const feature = el.textContent.trim();
      if (feature) {
        data.otherInfo[feature] = true;
      }
    });
    
    return data;
  });
  
  console.log('\nExtracted data:');
  console.log('Name:', businessData.name);
  console.log('Rating:', businessData.rating);
  console.log('Reviews:', businessData.reviewCount);
  console.log('Photos found:', businessData.photos.length);
  console.log('Services found:', businessData.services.length);
  console.log('Pricing items found:', businessData.pricing.length);
  
  // Try to click on photos to get more
  console.log('\nTrying to access photo gallery...');
  try {
    const photoButton = await page.locator('.business-photos-view__all, .business-gallery-view__all').first();
    if (await photoButton.count() > 0) {
      await photoButton.click();
      await page.waitForTimeout(3000);
      
      const galleryPhotos = await page.evaluate(() => {
        const photos = [];
        const imgEls = document.querySelectorAll('.gallery-view__image img, .business-gallery-modal__image img');
        imgEls.forEach(img => {
          if (img.src) {
            let url = img.src;
            url = url.replace(/\/\d+x\d+/, '/orig');
            photos.push(url);
          }
        });
        return photos;
      });
      
      businessData.photos = [...new Set([...businessData.photos, ...galleryPhotos])];
      console.log('Total photos after gallery:', businessData.photos.length);
      
      // Close gallery
      await page.keyboard.press('Escape');
      await page.waitForTimeout(1000);
    }
  } catch (e) {
    console.log('Could not access photo gallery:', e.message);
  }
  
  // Try to get services/menu if available
  console.log('\nLooking for services/menu section...');
  try {
    const menuTab = await page.locator('text=/Услуги|Меню|Прайс/i').first();
    if (await menuTab.count() > 0) {
      await menuTab.click();
      await page.waitForTimeout(2000);
      
      const servicesData = await page.evaluate(() => {
        const services = [];
        const prices = [];
        
        // Look for service items with prices
        const itemEls = document.querySelectorAll('.business-menu-view__item, .business-services-view__item, .orgpage-service-list-view__item');
        itemEls.forEach(item => {
          const titleEl = item.querySelector('.business-menu-view__item-title, .business-services-view__title');
          const priceEl = item.querySelector('.business-menu-view__item-price, .business-services-view__price');
          
          if (titleEl) {
            const service = titleEl.textContent.trim();
            const price = priceEl ? priceEl.textContent.trim() : '';
            services.push(service);
            if (price) {
              prices.push(`${service}: ${price}`);
            }
          }
        });
        
        return { services, prices };
      });
      
      if (servicesData.services.length > 0) {
        businessData.services = [...new Set([...businessData.services, ...servicesData.services])];
      }
      if (servicesData.prices.length > 0) {
        businessData.pricing = [...new Set([...businessData.pricing, ...servicesData.prices])];
      }
      
      console.log('Services updated:', businessData.services.length);
      console.log('Pricing items updated:', businessData.pricing.length);
    }
  } catch (e) {
    console.log('Could not access services section:', e.message);
  }
  
  // Save to file
  const outputPath = '/Users/radium/agent webfarm/scraper/profil-estetiki-info.json';
  fs.writeFileSync(outputPath, JSON.stringify(businessData, null, 2), 'utf-8');
  
  console.log('\n=== SCRAPING COMPLETE ===');
  console.log('Data saved to:', outputPath);
  console.log('\nSummary:');
  console.log('- Business name:', businessData.name);
  console.log('- Rating:', businessData.rating, '(', businessData.reviewCount, ')');
  console.log('- Address:', businessData.address);
  console.log('- Phone:', businessData.phone);
  console.log('- Photos:', businessData.photos.length);
  console.log('- Services:', businessData.services.length);
  console.log('- Pricing items:', businessData.pricing.length);
  console.log('- Working hours entries:', businessData.workingHours.length);
  
  await browser.close();
})();
