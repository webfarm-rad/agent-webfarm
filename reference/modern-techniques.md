# Modern Web Design Techniques Reference (2024-2026)

> Comprehensive guide to modern CSS/JS techniques for professional small business websites.
> Pure HTML/CSS/JS only -- no frameworks. All techniques tested for cross-browser compatibility.
> Complements `design-rules.md` -- this file focuses on HOW to implement, that file on WHAT to implement.

---

## Table of Contents

1. [Glassmorphism](#1-glassmorphism)
2. [Bento Grid Layouts](#2-bento-grid-layouts)
3. [Scroll-Triggered Animations](#3-scroll-triggered-animations)
4. [Parallax Effects](#4-parallax-effects)
5. [Text Reveal Animations](#5-text-reveal-animations)
6. [Smooth Scrolling & Scroll Snap](#6-smooth-scrolling--scroll-snap)
7. [Custom Cursors](#7-custom-cursors)
8. [Gradient Text](#8-gradient-text)
9. [Image Hover Effects](#9-image-hover-effects)
10. [Loading Animations & Skeleton Screens](#10-loading-animations--skeleton-screens)
11. [Micro-Animations (CSS Only)](#11-micro-animations-css-only)
12. [Trust Signals for Conversion](#12-trust-signals-for-conversion)
13. [Google Font Pairings with Cyrillic](#13-google-font-pairings-with-cyrillic)
14. [Color Palettes by Industry](#14-color-palettes-by-industry)
15. [Responsive Breakpoints](#15-responsive-breakpoints)
16. [Modern CSS Features (2025-2026)](#16-modern-css-features-2025-2026)

---

## 1. Glassmorphism

Frosted glass effect using `backdrop-filter`. Returned as a major trend in 2025-2026 under the name "light skeuomorphism" -- subtle, refined glass panels with soft shadows.

### Code

```css
/* --- Basic Glassmorphism Card --- */
.glass-card {
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(12px) saturate(180%);
  -webkit-backdrop-filter: blur(12px) saturate(180%);
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  padding: 2rem;
}

/* --- Dark Glass Variant (for dark backgrounds) --- */
.glass-card--dark {
  background: rgba(0, 0, 0, 0.25);
  backdrop-filter: blur(16px) saturate(150%);
  -webkit-backdrop-filter: blur(16px) saturate(150%);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #fff;
}

/* --- Colored Glass (tinted) --- */
.glass-card--tinted {
  background: rgba(59, 130, 246, 0.15);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(59, 130, 246, 0.2);
}

/* --- Glass Navigation Bar --- */
.glass-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid rgba(255, 255, 255, 0.3);
  transition: background 0.3s ease;
}

.glass-nav.scrolled {
  background: rgba(255, 255, 255, 0.92);
}

/* --- Graceful Degradation --- */
@supports not (backdrop-filter: blur(10px)) {
  .glass-card {
    background: rgba(255, 255, 255, 0.95);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  }
}
```

### When to Use
- **Beauty salons**: glass cards over hero images, service cards
- **Restaurants**: menu overlays, reservation forms over ambiance photos
- **Dental/Medical**: pricing cards, feature highlights -- conveys cleanliness
- **Navigation bars**: sticky headers that show content behind them

### When NOT to Use
- **Auto services / Repair shops**: too delicate, doesn't match rough/industrial aesthetic
- **On low-contrast backgrounds**: text becomes unreadable
- **On large surface areas**: GPU-intensive, causes jank on mobile
- **More than 3-4 glass elements on screen at once**: performance killer

### Performance Notes
- Keep blur between 8-15px (higher values exponentially more expensive)
- Always add `transform: translateZ(0)` for hardware acceleration
- Test on mid-range Android devices
- Browser support: ~97% globally (2025)

---

## 2. Bento Grid Layouts

Named after Japanese bento boxes -- distinct sections of varying sizes arranged in a grid. Major trend in 2025-2026, popularized by Apple.

### Code

```css
/* --- Basic Bento Grid --- */
.bento-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-auto-rows: 200px;
  gap: 1rem;
  padding: 1rem;
}

.bento-item {
  background: var(--color-bg-alt);
  border-radius: var(--radius-lg);
  padding: 2rem;
  overflow: hidden;
  position: relative;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.bento-item:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}

/* Spanning items for visual variety */
.bento-item--wide {
  grid-column: span 2;
}

.bento-item--tall {
  grid-row: span 2;
}

.bento-item--featured {
  grid-column: span 2;
  grid-row: span 2;
}

/* --- Auto-flow dense for natural packing --- */
.bento-grid--dense {
  grid-auto-flow: dense;
}

/* --- 12-Column Professional Bento --- */
.bento-pro {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  grid-auto-rows: 90px;
  gap: 1rem;
}

.bento-pro .item-hero   { grid-column: span 8; grid-row: span 3; }
.bento-pro .item-side    { grid-column: span 4; grid-row: span 2; }
.bento-pro .item-stat    { grid-column: span 4; grid-row: span 1; }
.bento-pro .item-wide    { grid-column: span 6; grid-row: span 2; }
.bento-pro .item-square  { grid-column: span 3; grid-row: span 2; }

/* --- Responsive Bento --- */
@media (max-width: 1024px) {
  .bento-grid {
    grid-template-columns: repeat(2, 1fr);
    grid-auto-rows: 180px;
  }
  .bento-item--featured {
    grid-column: span 2;
    grid-row: span 1;
  }
}

@media (max-width: 768px) {
  .bento-grid {
    grid-template-columns: 1fr;
    grid-auto-rows: auto;
  }
  .bento-item--wide,
  .bento-item--tall,
  .bento-item--featured {
    grid-column: span 1;
    grid-row: span 1;
  }
}
```

```html
<!-- Example: Services Bento Grid -->
<div class="bento-grid bento-grid--dense">
  <div class="bento-item bento-item--featured">
    <h3>Полный ремонт двигателя</h3>
    <p>Диагностика, разборка, дефектовка, сборка</p>
  </div>
  <div class="bento-item">
    <h3>Замена масла</h3>
    <p>от 1 500 руб.</p>
  </div>
  <div class="bento-item bento-item--tall">
    <img src="..." alt="Автосервис" />
  </div>
  <div class="bento-item bento-item--wide">
    <h3>Кузовной ремонт</h3>
  </div>
  <div class="bento-item">
    <h3>Шиномонтаж</h3>
  </div>
</div>
```

### When to Use
- **Services pages**: showcase different services in varied sizes (hero service bigger)
- **Portfolio pages**: dynamic gallery layouts with varying image sizes
- **Feature highlights**: company advantages/USPs with visual hierarchy
- **Home pages**: as an alternative to boring equal-column grids

### When NOT to Use
- **Pricing tables**: need uniform comparison layout
- **Long text content**: text wrapping in odd-shaped cells is awkward
- **Sites with very few items** (< 4): grid looks empty and forced

---

## 3. Scroll-Triggered Animations

IntersectionObserver + CSS transitions. Sites with scroll animations see ~37% higher engagement and ~23% longer session duration.

### Code

```css
/* --- Base Animation Classes --- */

/* Fade In Up (most versatile) */
.reveal {
  opacity: 0;
  transform: translateY(40px);
  transition: opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1),
              transform 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}

.reveal.visible {
  opacity: 1;
  transform: translateY(0);
}

/* Fade In Left */
.reveal-left {
  opacity: 0;
  transform: translateX(-60px);
  transition: opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1),
              transform 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}

.reveal-left.visible {
  opacity: 1;
  transform: translateX(0);
}

/* Fade In Right */
.reveal-right {
  opacity: 0;
  transform: translateX(60px);
  transition: opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1),
              transform 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}

.reveal-right.visible {
  opacity: 1;
  transform: translateX(0);
}

/* Scale Up */
.reveal-scale {
  opacity: 0;
  transform: scale(0.85);
  transition: opacity 0.8s ease, transform 0.8s ease;
}

.reveal-scale.visible {
  opacity: 1;
  transform: scale(1);
}

/* Staggered Children (add delay to each child) */
.reveal-stagger > * {
  opacity: 0;
  transform: translateY(30px);
  transition: opacity 0.6s ease, transform 0.6s ease;
}

.reveal-stagger.visible > *:nth-child(1) { transition-delay: 0.0s; opacity: 1; transform: translateY(0); }
.reveal-stagger.visible > *:nth-child(2) { transition-delay: 0.1s; opacity: 1; transform: translateY(0); }
.reveal-stagger.visible > *:nth-child(3) { transition-delay: 0.2s; opacity: 1; transform: translateY(0); }
.reveal-stagger.visible > *:nth-child(4) { transition-delay: 0.3s; opacity: 1; transform: translateY(0); }
.reveal-stagger.visible > *:nth-child(5) { transition-delay: 0.4s; opacity: 1; transform: translateY(0); }
.reveal-stagger.visible > *:nth-child(6) { transition-delay: 0.5s; opacity: 1; transform: translateY(0); }

/* Respect reduced motion preference */
@media (prefers-reduced-motion: reduce) {
  .reveal,
  .reveal-left,
  .reveal-right,
  .reveal-scale,
  .reveal-stagger > * {
    opacity: 1;
    transform: none;
    transition: none;
  }
}
```

```js
/* --- IntersectionObserver for Scroll Animations --- */
document.addEventListener('DOMContentLoaded', () => {
  const revealElements = document.querySelectorAll(
    '.reveal, .reveal-left, .reveal-right, .reveal-scale, .reveal-stagger'
  );

  if (!revealElements.length) return;

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target); // animate only once
        }
      });
    },
    {
      threshold: 0.15,    // trigger when 15% visible
      rootMargin: '0px 0px -50px 0px' // slight offset from bottom
    }
  );

  revealElements.forEach((el) => observer.observe(el));
});
```

### When to Use
- **Every business site**: fade-in-up on sections is universally appropriate
- **Service cards**: staggered reveal creates visual interest
- **Stats/counters**: combine with number counting animation
- **Portfolio items**: scale-up reveal works well for images

### When NOT to Use
- **Above-the-fold content**: hero section should be immediately visible
- **Navigation and CTAs**: functional elements should never be hidden
- **Too many animations on one page**: more than 15-20 animated elements feels excessive
- **Critical information**: prices, phone numbers, addresses should always be visible

---

## 4. Parallax Effects

Background elements move at a different speed than foreground content, creating depth.

### Code

```css
/* === METHOD 1: Pure CSS Parallax (perspective + translateZ) === */

.parallax-container {
  height: 100vh;
  overflow-x: hidden;
  overflow-y: auto;
  perspective: 2px;
  perspective-origin: center center;
}

.parallax-section {
  position: relative;
  transform-style: preserve-3d;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

.parallax-section__bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  transform: translateZ(-1px) scale(1.5);
  background-size: cover;
  background-position: center;
  z-index: -1;
}

.parallax-section__bg::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to bottom,
    rgba(0, 0, 0, 0.5),
    rgba(0, 0, 0, 0.3)
  );
}

/* === METHOD 2: Simple background-attachment (easiest) === */

.parallax-simple {
  background-image: url('...');
  background-attachment: fixed;
  background-position: center;
  background-size: cover;
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.parallax-simple::before {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
}

.parallax-simple__content {
  position: relative;
  z-index: 1;
  color: #fff;
  text-align: center;
}

/* Note: background-attachment: fixed doesn't work on iOS Safari */
@supports (-webkit-touch-callout: none) {
  .parallax-simple {
    background-attachment: scroll;
  }
}

/* === METHOD 3: JS-controlled parallax (most compatible) === */
```

```js
/* --- JS Parallax with requestAnimationFrame --- */
document.addEventListener('DOMContentLoaded', () => {
  const parallaxElements = document.querySelectorAll('[data-parallax]');
  if (!parallaxElements.length) return;

  let ticking = false;

  function updateParallax() {
    const scrollY = window.scrollY;

    parallaxElements.forEach((el) => {
      const speed = parseFloat(el.dataset.parallax) || 0.5;
      const rect = el.getBoundingClientRect();
      const inView = rect.top < window.innerHeight && rect.bottom > 0;

      if (inView) {
        const offset = (scrollY - el.offsetTop) * speed;
        el.style.transform = `translate3d(0, ${offset}px, 0)`;
      }
    });

    ticking = false;
  }

  window.addEventListener('scroll', () => {
    if (!ticking) {
      requestAnimationFrame(updateParallax);
      ticking = true;
    }
  }, { passive: true });
});
```

```html
<!-- Usage -->
<div class="hero" style="position: relative; overflow: hidden;">
  <div data-parallax="0.3"
       style="position: absolute; inset: -20%; background: url('...') center/cover;">
  </div>
  <div style="position: relative; z-index: 1;">
    <h1>Headline</h1>
  </div>
</div>
```

### When to Use
- **Hero sections**: atmospheric background with slow-moving photo
- **Divider sections**: between content blocks, with quote or stat overlay
- **About sections**: workshop/office photo with text overlay

### When NOT to Use
- **Mobile-first designs**: `background-attachment: fixed` fails on iOS. Use JS method or disable on mobile
- **Content-heavy pages**: parallax slows comprehension of dense text
- **More than 2-3 parallax sections per page**: becomes nauseating

---

## 5. Text Reveal Animations

Elegant text appearances using clip-path, overflow hidden, and CSS transforms.

### Code

```css
/* === TECHNIQUE 1: Clip-path reveal (left to right) === */

.text-reveal-clip {
  clip-path: inset(0 100% 0 0);
  animation: revealClip 1s cubic-bezier(0.77, 0, 0.175, 1) forwards;
}

@keyframes revealClip {
  to {
    clip-path: inset(0 0 0 0);
  }
}

/* === TECHNIQUE 2: Overflow hidden slide-up (per line) === */

.text-reveal-line {
  overflow: hidden;
}

.text-reveal-line span {
  display: inline-block;
  transform: translateY(100%);
  transition: transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}

.text-reveal-line.visible span {
  transform: translateY(0);
}

/* Staggered multi-line reveal */
.text-reveal-line.visible span:nth-child(2) { transition-delay: 0.1s; }
.text-reveal-line.visible span:nth-child(3) { transition-delay: 0.2s; }

/* === TECHNIQUE 3: Character-by-character reveal === */

.text-reveal-chars span {
  display: inline-block;
  opacity: 0;
  transform: translateY(20px);
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.text-reveal-chars.visible span {
  opacity: 1;
  transform: translateY(0);
}

/* Each character gets progressive delay (set via JS) */

/* === TECHNIQUE 4: Typewriter effect === */

.typewriter {
  border-right: 2px solid var(--color-primary);
  white-space: nowrap;
  overflow: hidden;
  animation:
    typing 3s steps(40, end),
    blink-caret 0.75s step-end infinite;
}

@keyframes typing {
  from { width: 0 }
  to { width: 100% }
}

@keyframes blink-caret {
  from, to { border-color: transparent }
  50% { border-color: var(--color-primary) }
}

/* === TECHNIQUE 5: Highlight reveal (background sweep) === */

.text-highlight {
  background-image: linear-gradient(
    to right,
    var(--color-primary-light) 50%,
    transparent 50%
  );
  background-size: 200% 100%;
  background-position: right;
  transition: background-position 0.5s ease;
  padding: 0.1em 0.3em;
}

.text-highlight.visible {
  background-position: left;
}
```

```js
/* --- JS for character-by-character reveal --- */
function splitTextToChars(element) {
  const text = element.textContent;
  element.textContent = '';
  text.split('').forEach((char, i) => {
    const span = document.createElement('span');
    span.textContent = char === ' ' ? '\u00A0' : char;
    span.style.transitionDelay = `${i * 0.03}s`;
    element.appendChild(span);
  });
}

document.querySelectorAll('.text-reveal-chars').forEach(splitTextToChars);
```

```html
<!-- Overflow hidden approach: wrap each line in a span -->
<h1 class="text-reveal-line">
  <span>Профессиональный ремонт</span>
</h1>
<h1 class="text-reveal-line">
  <span>любой сложности</span>
</h1>
```

### When to Use
- **Hero section headlines**: slide-up or clip-path reveal on page load
- **Section titles**: subtle fade-in when scrolled into view
- **Premium/luxury businesses**: beauty salons, dental clinics, restaurants
- **Highlight reveal**: for emphasizing key phrases in body text

### When NOT to Use
- **Body text**: never animate paragraphs of content
- **Functional labels**: buttons, navigation, form labels
- **Auto repair / blue-collar businesses**: feels too fancy, mismatched tone
- **More than 3-4 text reveal elements per page**: annoying if overused

---

## 6. Smooth Scrolling & Scroll Snap

### Code

```css
/* === Smooth Scrolling (site-wide) === */

html {
  scroll-behavior: smooth;
}

/* Respect reduced motion */
@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }
}

/* === Scroll Snap: Full-page sections === */

.fullpage-scroll {
  height: 100vh;
  overflow-y: auto;
  scroll-snap-type: y mandatory;
  scroll-behavior: smooth;
}

.fullpage-scroll__section {
  height: 100vh;
  scroll-snap-align: start;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* === Scroll Snap: Horizontal Carousel === */

.snap-carousel {
  display: flex;
  gap: 1rem;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  scroll-behavior: smooth;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none; /* Firefox */
  padding: 1rem 0;
}

.snap-carousel::-webkit-scrollbar {
  display: none; /* Chrome/Safari */
}

.snap-carousel__item {
  flex: 0 0 calc(33.333% - 0.667rem);
  scroll-snap-align: start;
  border-radius: var(--radius-md);
  overflow: hidden;
}

/* Responsive carousel items */
@media (max-width: 1024px) {
  .snap-carousel__item {
    flex: 0 0 calc(50% - 0.5rem);
  }
}

@media (max-width: 768px) {
  .snap-carousel__item {
    flex: 0 0 85%;
  }
}

/* === Scroll Padding (for fixed header) === */

html {
  scroll-padding-top: 80px; /* height of fixed navbar */
}

/* Or per-section: */
.section {
  scroll-margin-top: 80px;
}
```

```html
<!-- Horizontal Carousel Example: Reviews -->
<div class="snap-carousel">
  <div class="snap-carousel__item testimonial-card">
    <p>"Отличное качество работы!"</p>
    <cite>-- Мария К.</cite>
  </div>
  <div class="snap-carousel__item testimonial-card">
    <p>"Быстро и профессионально"</p>
    <cite>-- Алексей П.</cite>
  </div>
  <!-- more items -->
</div>
```

### When to Use
- **Horizontal carousels**: testimonials, partner logos, gallery previews
- **Portfolio showcases**: horizontal image gallery on mobile
- **Landing pages**: full-page snap sections (use sparingly)
- **scroll-behavior: smooth**: on every single site, always

### When NOT to Use
- **Full-page snap on content-heavy pages**: users get trapped in sections with lots of text
- **Mandatory snap on scrollable data**: tables, long lists
- **Multiple snap containers on one page**: confusing scroll behavior

---

## 7. Custom Cursors

### Code

```css
/* === CSS-only custom cursor === */

/* Simple image cursor */
.custom-cursor-img {
  cursor: url('cursor.svg') 12 12, auto;
}

/* Cursor none (for JS-driven cursor) */
.custom-cursor-js {
  cursor: none;
}

/* Different cursors on hover */
a, button, [role="button"] {
  cursor: pointer;
}

.draggable {
  cursor: grab;
}

.draggable:active {
  cursor: grabbing;
}
```

```js
/* --- JS Custom Cursor with Smooth Following --- */
document.addEventListener('DOMContentLoaded', () => {
  // Only on desktop (no touch)
  if ('ontouchstart' in window) return;

  const cursor = document.createElement('div');
  cursor.className = 'cursor-dot';
  const follower = document.createElement('div');
  follower.className = 'cursor-follower';
  document.body.appendChild(cursor);
  document.body.appendChild(follower);

  let mouseX = 0, mouseY = 0;
  let followerX = 0, followerY = 0;

  document.addEventListener('mousemove', (e) => {
    mouseX = e.clientX;
    mouseY = e.clientY;
    cursor.style.transform = `translate(${mouseX}px, ${mouseY}px)`;
  });

  // Smooth follower with lerp
  function animate() {
    followerX += (mouseX - followerX) * 0.15;
    followerY += (mouseY - followerY) * 0.15;
    follower.style.transform = `translate(${followerX}px, ${followerY}px)`;
    requestAnimationFrame(animate);
  }
  animate();

  // Hover effect on interactive elements
  document.querySelectorAll('a, button, [role="button"]').forEach((el) => {
    el.addEventListener('mouseenter', () => {
      cursor.classList.add('cursor--active');
      follower.classList.add('cursor--active');
    });
    el.addEventListener('mouseleave', () => {
      cursor.classList.remove('cursor--active');
      follower.classList.remove('cursor--active');
    });
  });

  // Hide on mouse leave
  document.addEventListener('mouseleave', () => {
    cursor.style.opacity = '0';
    follower.style.opacity = '0';
  });
  document.addEventListener('mouseenter', () => {
    cursor.style.opacity = '1';
    follower.style.opacity = '1';
  });
});
```

```css
/* Cursor styles */
.cursor-dot {
  position: fixed;
  top: -4px;
  left: -4px;
  width: 8px;
  height: 8px;
  background: var(--color-primary);
  border-radius: 50%;
  pointer-events: none;
  z-index: 10000;
  transition: width 0.2s, height 0.2s, top 0.2s, left 0.2s, opacity 0.3s;
  will-change: transform;
}

.cursor-follower {
  position: fixed;
  top: -20px;
  left: -20px;
  width: 40px;
  height: 40px;
  border: 2px solid var(--color-primary);
  border-radius: 50%;
  pointer-events: none;
  z-index: 9999;
  opacity: 0.5;
  transition: opacity 0.3s;
  will-change: transform;
}

/* Hover state: follower grows */
.cursor-dot.cursor--active {
  width: 12px;
  height: 12px;
  top: -6px;
  left: -6px;
  background: var(--color-secondary);
}

.cursor-follower.cursor--active {
  width: 60px;
  height: 60px;
  top: -30px;
  left: -30px;
  opacity: 0.3;
  border-color: var(--color-secondary);
}

/* Mix blend mode for color inversion */
.cursor-dot,
.cursor-follower {
  mix-blend-mode: difference;
}
```

### When to Use
- **Beauty salons / luxury**: creates premium, boutique feel
- **Creative agencies**: shows attention to detail
- **Portfolio sites**: demonstrates design capability

### When NOT to Use
- **Auto repair, medical, food**: feels gimmicky, out of place
- **Any business targeting older demographics**: confusing UX
- **Mobile**: always disable on touch devices
- **Sites where speed/simplicity matters**: adds unnecessary overhead
- **MOST small business sites**: this is a niche technique, use rarely

---

## 8. Gradient Text

### Code

```css
/* === Basic Gradient Text === */
.gradient-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  color: transparent; /* fallback for non-webkit */
}

/* === Animated Gradient Text === */
.gradient-text-animated {
  background: linear-gradient(
    270deg,
    var(--color-primary),
    var(--color-secondary),
    var(--color-primary)
  );
  background-size: 200% auto;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: gradientShift 3s ease infinite;
}

@keyframes gradientShift {
  0% { background-position: 0% center; }
  50% { background-position: 100% center; }
  100% { background-position: 0% center; }
}

/* Respect reduced motion */
@media (prefers-reduced-motion: reduce) {
  .gradient-text-animated {
    animation: none;
    background-position: 0% center;
  }
}

/* === Gold/Metallic Text (luxury) === */
.gradient-text-gold {
  background: linear-gradient(
    135deg,
    #bf953f,
    #fcf6ba,
    #b38728,
    #fbf5b7,
    #aa771c
  );
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

/* === Gradient Text on Dark Background === */
.gradient-text-neon {
  background: linear-gradient(90deg, #00f5d4, #00bbf9, #9b5de5);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

/* === IMPORTANT: declare background BEFORE background-clip === */
/* Otherwise background resets background-clip to border-box */
```

### When to Use
- **Hero headings**: main title on landing pages
- **Section numbers/labels**: decorative numbering ("01", "02")
- **Pricing highlights**: featured price or "Популярный" badge
- **Beauty / premium businesses**: conveys luxury and modernity

### When NOT to Use
- **Body text**: unreadable and distracting
- **Small text (< 18px)**: gradient becomes muddy and illegible
- **Multiple gradient texts on same screen**: visual chaos
- **Conservative industries**: medical, legal, government

---

## 9. Image Hover Effects

### Code

```css
/* === EFFECT 1: Scale + Shadow (Universal) === */
.img-hover-zoom {
  overflow: hidden;
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  transition: box-shadow 0.3s ease;
}

.img-hover-zoom img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}

.img-hover-zoom:hover {
  box-shadow: var(--shadow-lg);
}

.img-hover-zoom:hover img {
  transform: scale(1.08);
}

/* === EFFECT 2: Overlay with Text === */
.img-hover-overlay {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-md);
}

.img-hover-overlay img {
  width: 100%;
  display: block;
  transition: transform 0.5s ease;
}

.img-hover-overlay__content {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  opacity: 0;
  transition: opacity 0.3s ease;
  padding: 1.5rem;
  text-align: center;
}

.img-hover-overlay:hover img {
  transform: scale(1.05);
}

.img-hover-overlay:hover .img-hover-overlay__content {
  opacity: 1;
}

/* === EFFECT 3: Grayscale to Color === */
.img-hover-color {
  overflow: hidden;
  border-radius: var(--radius-md);
}

.img-hover-color img {
  width: 100%;
  display: block;
  filter: grayscale(100%);
  transition: filter 0.5s ease, transform 0.5s ease;
}

.img-hover-color:hover img {
  filter: grayscale(0%);
  transform: scale(1.03);
}

/* === EFFECT 4: Directional Sweep Overlay === */
.img-hover-sweep {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-md);
}

.img-hover-sweep::before {
  content: '';
  position: absolute;
  inset: 0;
  background: var(--color-primary);
  opacity: 0.85;
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.4s cubic-bezier(0.77, 0, 0.175, 1);
  z-index: 1;
}

.img-hover-sweep:hover::before {
  transform: scaleX(1);
}

.img-hover-sweep__text {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
  color: #fff;
  opacity: 0;
  transition: opacity 0.3s ease 0.2s;
}

.img-hover-sweep:hover .img-hover-sweep__text {
  opacity: 1;
}

/* === EFFECT 5: Border / Frame Reveal === */
.img-hover-frame {
  position: relative;
  overflow: hidden;
  border-radius: var(--radius-md);
}

.img-hover-frame::before,
.img-hover-frame::after {
  content: '';
  position: absolute;
  inset: 16px;
  border: 2px solid #fff;
  z-index: 1;
  opacity: 0;
  transition: opacity 0.3s ease, transform 0.4s ease;
}

.img-hover-frame::before {
  border-bottom: none;
  border-right: none;
  transform: translate(-12px, -12px);
}

.img-hover-frame::after {
  border-top: none;
  border-left: none;
  transform: translate(12px, 12px);
}

.img-hover-frame:hover::before,
.img-hover-frame:hover::after {
  opacity: 1;
  transform: translate(0, 0);
}

/* === EFFECT 6: Tilt on Hover (3D) === */
.img-hover-tilt {
  transform-style: preserve-3d;
  transition: transform 0.3s ease;
}

.img-hover-tilt:hover {
  transform: perspective(800px) rotateY(-5deg) rotateX(5deg) scale(1.02);
}
```

### Mix and Match Rule
- Use DIFFERENT hover effects on different sections of the same page
- Service cards: scale + shadow (Effect 1)
- Portfolio gallery: overlay with title (Effect 2)
- Team photos: grayscale to color (Effect 3)
- This variety is a key differentiator from AI-generated sites

### When NOT to Use
- **Tilt effect on mobile**: no hover on touch devices; only use on desktop
- **All 6 effects on one page**: pick 2-3 maximum
- **Heavy filter effects on low-end devices**: test performance

---

## 10. Loading Animations & Skeleton Screens

### Code

```css
/* === Skeleton Screen === */
.skeleton {
  background-color: #e2e5e7;
  background-image: linear-gradient(
    90deg,
    rgba(255, 255, 255, 0),
    rgba(255, 255, 255, 0.5),
    rgba(255, 255, 255, 0)
  );
  background-size: 40px 100%;
  background-repeat: no-repeat;
  border-radius: var(--radius-sm);
  display: inline-block;
}

@media (prefers-reduced-motion: no-preference) {
  .skeleton {
    animation: shimmer 1.5s infinite;
  }
}

@keyframes shimmer {
  0% { background-position: -200px 0; }
  100% { background-position: calc(200px + 100%) 0; }
}

/* Skeleton variants */
.skeleton--text {
  width: 100%;
  height: 1em;
  margin-bottom: 0.5em;
}

.skeleton--text:last-child {
  width: 60%;
}

.skeleton--title {
  width: 40%;
  height: 1.5em;
  margin-bottom: 1em;
}

.skeleton--image {
  width: 100%;
  aspect-ratio: 16/9;
  border-radius: var(--radius-md);
}

.skeleton--avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
}

/* === Show skeleton only when container is empty === */
.card:empty .skeleton { display: block; }
.card:not(:empty) .skeleton { display: none; }

/* === Fade-in on Image Load === */
.lazy-image {
  opacity: 0;
  transition: opacity 0.5s ease;
}

.lazy-image.loaded {
  opacity: 1;
}

/* === Page Loader (full-screen) === */
.page-loader {
  position: fixed;
  inset: 0;
  background: var(--color-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 99999;
  transition: opacity 0.5s ease, visibility 0.5s ease;
}

.page-loader.hidden {
  opacity: 0;
  visibility: hidden;
}

/* Spinner */
.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(0, 0, 0, 0.1);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* === Dot Loader === */
.dot-loader {
  display: flex;
  gap: 6px;
}

.dot-loader span {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--color-primary);
  animation: dotBounce 1.4s ease-in-out infinite;
}

.dot-loader span:nth-child(2) { animation-delay: 0.16s; }
.dot-loader span:nth-child(3) { animation-delay: 0.32s; }

@keyframes dotBounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}
```

```js
/* --- Image Lazy Load with Fade --- */
document.addEventListener('DOMContentLoaded', () => {
  const images = document.querySelectorAll('.lazy-image');

  const imgObserver = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const img = entry.target;
        img.src = img.dataset.src;
        img.onload = () => img.classList.add('loaded');
        imgObserver.unobserve(img);
      }
    });
  }, { rootMargin: '200px' });

  images.forEach((img) => imgObserver.observe(img));
});

/* --- Page Loader --- */
window.addEventListener('load', () => {
  const loader = document.querySelector('.page-loader');
  if (loader) {
    loader.classList.add('hidden');
    setTimeout(() => loader.remove(), 500);
  }
});
```

### When to Use
- **Image-heavy pages**: portfolio, gallery -- fade-in on load
- **Page transitions**: brief loader on initial load
- **Dynamic content areas**: skeleton screens while JS loads data

### When NOT to Use
- **Static content sites**: skeleton screens for content that's already in HTML is misleading
- **Page loaders on fast sites**: adds artificial delay, frustrates users
- **As a crutch for slow code**: fix performance, don't mask it

---

## 11. Micro-Animations (CSS Only)

### Code

```css
/* === Button Hover: Lift + Shadow === */
.btn-lift {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-lift:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-lift:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* === Button: Fill Sweep === */
.btn-sweep {
  position: relative;
  overflow: hidden;
  z-index: 1;
  transition: color 0.3s ease;
}

.btn-sweep::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: var(--color-primary-dark);
  transform: scaleX(0);
  transform-origin: right;
  transition: transform 0.4s cubic-bezier(0.77, 0, 0.175, 1);
  z-index: -1;
}

.btn-sweep:hover::before {
  transform: scaleX(1);
  transform-origin: left;
}

/* === Underline Slide In === */
.link-underline {
  position: relative;
  text-decoration: none;
}

.link-underline::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 100%;
  height: 2px;
  background: var(--color-primary);
  transform: scaleX(0);
  transform-origin: right;
  transition: transform 0.3s cubic-bezier(0.77, 0, 0.175, 1);
}

.link-underline:hover::after {
  transform: scaleX(1);
  transform-origin: left;
}

/* === Card Lift === */
.card-lift {
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.card-lift:hover {
  transform: translateY(-8px);
  box-shadow:
    0 4px 8px rgba(0, 0, 0, 0.04),
    0 12px 24px rgba(0, 0, 0, 0.08),
    0 24px 48px rgba(0, 0, 0, 0.06);
}

/* === Icon Bounce on Hover === */
.icon-bounce:hover {
  animation: bounce 0.5s ease;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  30% { transform: translateY(-8px); }
  60% { transform: translateY(-3px); }
}

/* === Pulse Glow (WhatsApp, CTA) === */
.pulse-glow {
  animation: pulseGlow 2s ease-in-out infinite;
}

@keyframes pulseGlow {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(37, 211, 102, 0.4);
  }
  50% {
    box-shadow: 0 0 0 15px rgba(37, 211, 102, 0);
  }
}

/* === Smooth Hamburger to X === */
.hamburger {
  width: 24px;
  height: 18px;
  position: relative;
  cursor: pointer;
}

.hamburger span {
  display: block;
  position: absolute;
  height: 2px;
  width: 100%;
  background: var(--color-text);
  border-radius: 2px;
  transition: all 0.3s ease;
}

.hamburger span:nth-child(1) { top: 0; }
.hamburger span:nth-child(2) { top: 8px; }
.hamburger span:nth-child(3) { top: 16px; }

.hamburger.active span:nth-child(1) {
  top: 8px;
  transform: rotate(45deg);
}

.hamburger.active span:nth-child(2) {
  opacity: 0;
}

.hamburger.active span:nth-child(3) {
  top: 8px;
  transform: rotate(-45deg);
}

/* === Number Counter Animation === */
.counter {
  font-size: var(--font-size-3xl);
  font-weight: 700;
  color: var(--color-primary);
  font-variant-numeric: tabular-nums;
}

/* === Marquee / Infinite Scroll (logos) === */
.marquee {
  overflow: hidden;
  white-space: nowrap;
}

.marquee__inner {
  display: inline-flex;
  animation: marquee 30s linear infinite;
}

.marquee__inner > * {
  padding: 0 2rem;
}

@keyframes marquee {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}

/* Pause on hover */
.marquee:hover .marquee__inner {
  animation-play-state: paused;
}

/* === Spring Easing (CSS linear() function -- 2025) === */
/* More natural bounce/spring than cubic-bezier */
:root {
  --ease-spring: linear(
    0, 0.006, 0.025 2.8%, 0.101 6.1%, 0.539 18.9%,
    0.721 25.3%, 0.849 31.5%, 0.937 38.1%,
    0.968 41.8%, 0.991 45.7%, 1.006 50.1%,
    1.015 55%, 1.017 63.9%, 1.001 85.6%, 1
  );
}

.spring-animate {
  transition: transform 0.6s var(--ease-spring);
}
```

```js
/* --- Animated Counter (fires on scroll) --- */
function animateCounter(el) {
  const target = parseInt(el.dataset.target, 10);
  const duration = 2000;
  const start = performance.now();
  const prefix = el.dataset.prefix || '';
  const suffix = el.dataset.suffix || '';

  function update(now) {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    // Ease out cubic
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = Math.round(eased * target);
    el.textContent = prefix + current.toLocaleString('ru-RU') + suffix;
    if (progress < 1) requestAnimationFrame(update);
  }

  requestAnimationFrame(update);
}

// Trigger with IntersectionObserver
const counters = document.querySelectorAll('[data-target]');
const counterObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      animateCounter(entry.target);
      counterObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.5 });

counters.forEach((c) => counterObserver.observe(c));
```

---

## 12. Trust Signals for Conversion

Not a CSS technique, but critical for small business sites. 88% of customers only purchase from websites they trust. Adding trust badges lifts conversion by ~12.6%.

### Must-Have Trust Elements

```html
<!-- 1. Reviews with real names and photos -->
<div class="testimonial">
  <div class="testimonial__stars">★★★★★</div>
  <blockquote class="testimonial__text">
    "Отремонтировали мои любимые сапоги за 2 дня. Идеальная работа!"
  </blockquote>
  <div class="testimonial__author">
    <img src="..." alt="Мария" class="testimonial__avatar" />
    <div>
      <strong>Мария Козлова</strong>
      <span class="testimonial__date">Февраль 2026</span>
    </div>
  </div>
</div>

<!-- 2. Statistics / Social Proof counters -->
<div class="stats-grid">
  <div class="stat">
    <span class="stat__number" data-target="15">0</span>
    <span class="stat__label">лет опыта</span>
  </div>
  <div class="stat">
    <span class="stat__number" data-target="4500" data-suffix="+">0</span>
    <span class="stat__label">довольных клиентов</span>
  </div>
  <div class="stat">
    <span class="stat__number" data-target="98" data-suffix="%">0</span>
    <span class="stat__label">рекомендуют нас</span>
  </div>
</div>

<!-- 3. Guarantees -->
<div class="guarantees-grid">
  <div class="guarantee">
    <i class="fa-solid fa-shield-check"></i>
    <h4>Гарантия 6 месяцев</h4>
    <p>На все виды работ</p>
  </div>
  <div class="guarantee">
    <i class="fa-solid fa-comments"></i>
    <h4>Бесплатная консультация</h4>
    <p>Оценим объём работ бесплатно</p>
  </div>
  <div class="guarantee">
    <i class="fa-solid fa-truck-fast"></i>
    <h4>Точные сроки</h4>
    <p>Называем дату -- выполняем в срок</p>
  </div>
</div>

<!-- 4. Yandex/Google rating badge -->
<div class="rating-badge">
  <img src="/img/yandex-maps-logo.svg" alt="Яндекс Карты" />
  <div>
    <strong>4.9</strong>
    <span>★★★★★</span>
    <span>128 отзывов</span>
  </div>
</div>

<!-- 5. Contact transparency (in footer) -->
<div class="site-footer__requisites">
  <p>ООО "Мастер-Обувь" | ИНН 7701234567 | ОГРН 1177700000001</p>
  <p>г. Москва, ул. Примерная, д. 15 | Пн-Сб: 9:00-20:00</p>
</div>
```

### Placement Hierarchy (by importance)

| Position | Trust Element | Impact |
|----------|--------------|--------|
| Hero section | Rating badge, "N лет опыта" | Immediate credibility |
| Below hero | Guarantees strip (3-4 icons) | Reduces bounce rate |
| Mid-page | Testimonials carousel | Social proof |
| Near CTA | "Бесплатно" / "Без предоплаты" | Removes purchase friction |
| Footer | ИНН/ОГРН, full address, phone | Legal legitimacy |
| Floating | WhatsApp button, phone button | Accessibility |

---

## 13. Google Font Pairings with Cyrillic

All fonts below confirmed to have Cyrillic subset support on Google Fonts.

### Top 15 Pairings

| # | Heading Font | Body Font | Style | Best For | Cyrillic Quality |
|---|-------------|-----------|-------|----------|-----------------|
| 1 | **Montserrat** (700) | **Inter** (400) | Modern geometric | Universal, auto, tech | Excellent |
| 2 | **Playfair Display** (700) | **Raleway** (400) | Elegant serif+sans | Beauty, restaurants, luxury | Good |
| 3 | **Oswald** (600) | **PT Sans** (400) | Bold condensed + clean | Auto service, repair, sports | Excellent (PT Sans native Russian) |
| 4 | **Cormorant Garamond** (600) | **Montserrat** (400) | Classic luxury | Dental, premium beauty, fine dining | Good |
| 5 | **Rubik** (700) | **Nunito** (400) | Soft modern | Medical, fitness, family services | Good |
| 6 | **Manrope** (700) | **Inter** (400) | Clean tech | Fintech, tech repair, modern clinics | Good |
| 7 | **PT Serif** (700) | **PT Sans** (400) | Russian classic | Legal, government, traditional businesses | Excellent (native Russian) |
| 8 | **Comfortaa** (700) | **Open Sans** (400) | Rounded friendly | Cafes, bakeries, children's services | Excellent |
| 9 | **Roboto Slab** (700) | **Roboto** (400) | Reliable neutral | Any small business | Good |
| 10 | **Unbounded** (700) | **Inter** (400) | Bold display | Creative agencies, modern brands | Good |
| 11 | **Merriweather** (700) | **Source Sans 3** (400) | Warm editorial | Blog-style, storytelling brands | Good |
| 12 | **Montserrat** (800) | **Noto Sans** (400) | Universal modern | Maximum language support | Excellent |
| 13 | **Bebas Neue** (400) | **Roboto** (400) | Impact condensed | Fitness, auto, extreme sports | Limited (Latin-focus heading) |
| 14 | **Lora** (600) | **Inter** (400) | Warm serif+geometric | Coffee shops, boutiques, artisan | Good |
| 15 | **Fira Sans** (700) | **Fira Sans** (400) | Single-family versatile | Tech-oriented, SaaS, IT services | Excellent |

### Category Recommendations

**Auto Service / Repair**:
```css
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@400;600;700&family=PT+Sans:wght@400;700&display=swap');
:root {
  --font-heading: 'Oswald', sans-serif;
  --font-body: 'PT Sans', sans-serif;
}
```

**Beauty / Salon**:
```css
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Raleway:wght@300;400;500;600&display=swap');
:root {
  --font-heading: 'Playfair Display', serif;
  --font-body: 'Raleway', sans-serif;
}
```

**Dental / Medical**:
```css
@import url('https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;700&family=Nunito:wght@300;400;600&display=swap');
:root {
  --font-heading: 'Rubik', sans-serif;
  --font-body: 'Nunito', sans-serif;
}
```

**Restaurant / Cafe**:
```css
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;600;700&family=Montserrat:wght@300;400;500&display=swap');
:root {
  --font-heading: 'Cormorant Garamond', serif;
  --font-body: 'Montserrat', sans-serif;
}
```

**Repair / Workshop**:
```css
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&family=Inter:wght@300;400;500&display=swap');
:root {
  --font-heading: 'Montserrat', sans-serif;
  --font-body: 'Inter', sans-serif;
}
```

**Fitness / Sports**:
```css
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=PT+Sans:wght@400;700&display=swap');
:root {
  --font-heading: 'Oswald', sans-serif;
  --font-body: 'PT Sans', sans-serif;
}
```

### Fonts to AVOID for Russian text
- **Jost**: Cyrillic proportions and structures are poor quality
- **Bebas Neue**: very limited Cyrillic; only use for short Latin headings
- **Poppins**: Cyrillic forms are inconsistent with Latin
- Fonts marked "Latin only" on Google Fonts

---

## 14. Color Palettes by Industry

### Auto Service / Repair

```css
/* Palette 1: Industrial Blue */
:root {
  --color-primary: #1a56db;       /* trust, reliability */
  --color-primary-dark: #1142a8;
  --color-primary-light: #e1effe;
  --color-secondary: #f59e0b;     /* warning/accent yellow */
  --color-bg: #ffffff;
  --color-bg-alt: #f3f4f6;
  --color-bg-dark: #111827;
  --color-text: #1f2937;
  --color-text-light: #6b7280;
}

/* Palette 2: Bold Red + Dark */
:root {
  --color-primary: #dc2626;
  --color-primary-dark: #991b1b;
  --color-primary-light: #fef2f2;
  --color-secondary: #3b82f6;
  --color-bg-dark: #0f172a;
}

/* Palette 3: Metallic/Chrome */
:root {
  --color-primary: #475569;
  --color-primary-dark: #1e293b;
  --color-primary-light: #f1f5f9;
  --color-secondary: #eab308;
  --color-bg-dark: #0c0c0c;
}
```

### Beauty / Salon

```css
/* Palette 1: Soft Rose */
:root {
  --color-primary: #be185d;       /* sophisticated pink */
  --color-primary-dark: #9d174d;
  --color-primary-light: #fdf2f8;
  --color-secondary: #d4a574;     /* warm gold */
  --color-bg: #fffbfe;
  --color-bg-alt: #fdf2f8;
  --color-bg-dark: #1c1917;
}

/* Palette 2: Muted Sage */
:root {
  --color-primary: #6b8e6b;
  --color-primary-dark: #4a6741;
  --color-primary-light: #f0faf0;
  --color-secondary: #c9a96e;
  --color-bg: #fafaf9;
}

/* Palette 3: Modern Mauve */
:root {
  --color-primary: #7c3aed;
  --color-primary-dark: #5b21b6;
  --color-primary-light: #f5f3ff;
  --color-secondary: #ec4899;
  --color-bg: #fefcff;
}
```

### Dental / Medical

```css
/* Palette 1: Clinical Teal */
:root {
  --color-primary: #0d9488;       /* teal: clean, medical */
  --color-primary-dark: #0f766e;
  --color-primary-light: #f0fdfa;
  --color-secondary: #3b82f6;     /* blue accent */
  --color-bg: #ffffff;
  --color-bg-alt: #f0fdfa;
  --color-bg-dark: #134e4a;
}

/* Palette 2: Calm Blue */
:root {
  --color-primary: #2563eb;
  --color-primary-dark: #1d4ed8;
  --color-primary-light: #eff6ff;
  --color-secondary: #06b6d4;
  --color-bg: #ffffff;
}

/* Palette 3: Modern White + Mint */
:root {
  --color-primary: #059669;
  --color-primary-dark: #047857;
  --color-primary-light: #ecfdf5;
  --color-secondary: #8b5cf6;
  --color-bg: #ffffff;
  --color-bg-alt: #f0fdf4;
}
```

### Restaurant / Cafe

```css
/* Palette 1: Warm Bistro */
:root {
  --color-primary: #92400e;       /* warm brown */
  --color-primary-dark: #78350f;
  --color-primary-light: #fffbeb;
  --color-secondary: #dc2626;     /* appetizing red */
  --color-bg: #fffbf5;
  --color-bg-alt: #fef3c7;
  --color-bg-dark: #1c1917;
}

/* Palette 2: Elegant Dark */
:root {
  --color-primary: #c9a96e;       /* gold */
  --color-primary-dark: #a67c38;
  --color-primary-light: #fefbf0;
  --color-secondary: #7f1d1d;     /* wine red */
  --color-bg: #0f0f0f;
  --color-bg-alt: #1a1a1a;
  --color-bg-dark: #000000;
  --color-text: #e5e5e5;
}

/* Palette 3: Fresh Modern */
:root {
  --color-primary: #16a34a;
  --color-primary-dark: #15803d;
  --color-primary-light: #f0fdf4;
  --color-secondary: #f97316;
  --color-bg: #ffffff;
}
```

### Repair / Workshop (Shoe, Phone, Clothing)

```css
/* Palette 1: Craftsman Brown */
:root {
  --color-primary: #78350f;       /* leather/wood */
  --color-primary-dark: #5c2d0e;
  --color-primary-light: #fef3c7;
  --color-secondary: #0369a1;     /* contrast blue */
  --color-bg: #fffcf5;
  --color-bg-alt: #f5f0e8;
  --color-bg-dark: #1c1917;
}

/* Palette 2: Clean Professional */
:root {
  --color-primary: #0ea5e9;
  --color-primary-dark: #0284c7;
  --color-primary-light: #f0f9ff;
  --color-secondary: #f59e0b;
  --color-bg: #ffffff;
}

/* Palette 3: Dark Workshop */
:root {
  --color-primary: #f59e0b;
  --color-primary-dark: #d97706;
  --color-primary-light: #fffbeb;
  --color-secondary: #ef4444;
  --color-bg-dark: #18181b;
}
```

### Fitness / Sports

```css
/* Palette 1: Energetic */
:root {
  --color-primary: #ef4444;       /* energy, action */
  --color-primary-dark: #dc2626;
  --color-primary-light: #fef2f2;
  --color-secondary: #1e293b;     /* dark contrast */
  --color-bg: #ffffff;
  --color-bg-dark: #0f172a;
}

/* Palette 2: Neon Modern */
:root {
  --color-primary: #06b6d4;
  --color-primary-dark: #0891b2;
  --color-primary-light: #ecfeff;
  --color-secondary: #a855f7;
  --color-bg-dark: #020617;
}
```

### Color Selection Rules
1. **Primary color must pass WCAG AA contrast** on both white and dark backgrounds
2. **Never use pure black (#000)** for text -- use #1f2937 or similar dark gray
3. **Accent color** should be used on max 10-15% of the page
4. **Test on color-blind simulators** before finalizing
5. **Match the business atmosphere**: an auto shop with pink is wrong; a beauty salon with neon green is wrong

---

## 15. Responsive Breakpoints

### Recommended System (Mobile-First)

```css
/* === Base: Mobile (320px+) === */
/* All default styles written for mobile first */

/* === Small Phones Fix (< 360px) === */
@media (max-width: 359px) {
  /* Ultra-small screen fixes */
  .container { padding-inline: 1rem; }
}

/* === Tablet (768px+) === */
@media (min-width: 768px) {
  /* Two-column layouts */
  /* Show more navigation items */
  /* Increase font sizes slightly */
}

/* === Small Desktop (1024px+) === */
@media (min-width: 1024px) {
  /* Full navigation visible */
  /* Three/four column grids */
  /* Show desktop-only decorative elements */
  /* Hide mobile-only elements (hamburger) */
}

/* === Large Desktop (1280px+) === */
@media (min-width: 1280px) {
  /* Max container width */
  /* Larger margins and padding */
}

/* === Extra Large (1536px+) === */
@media (min-width: 1536px) {
  /* Ultra-wide tweaks if needed */
}
```

### Key Container Pattern

```css
.container {
  width: 100%;
  max-width: var(--container-width, 1200px);
  margin-inline: auto;
  padding-inline: clamp(1rem, 4vw, 2rem);
}

.container--narrow {
  max-width: var(--container-narrow, 900px);
}

.container--wide {
  max-width: 1400px;
}
```

### Responsive Typography with clamp()

```css
:root {
  --font-size-xs:  clamp(0.75rem,  0.7rem  + 0.25vw, 0.875rem);
  --font-size-sm:  clamp(0.875rem, 0.8rem  + 0.35vw, 1rem);
  --font-size-base: clamp(1rem,    0.9rem  + 0.5vw,  1.125rem);
  --font-size-lg:  clamp(1.125rem, 1rem    + 0.6vw,  1.375rem);
  --font-size-xl:  clamp(1.5rem,   1.2rem  + 1.5vw,  2.25rem);
  --font-size-2xl: clamp(2rem,     1.5rem  + 2.5vw,  3.5rem);
  --font-size-3xl: clamp(2.5rem,   2rem    + 3vw,    5rem);

  /* Responsive spacing */
  --section-padding: clamp(3rem, 6vw, 6rem);
}
```

### Mobile Checklist

```css
/* Minimum touch targets */
button, a, input, select, textarea {
  min-height: 44px;
  min-width: 44px;
}

/* Prevent horizontal overflow */
img, video, iframe {
  max-width: 100%;
  height: auto;
}

/* Fixed phone button on mobile */
@media (max-width: 768px) {
  .mobile-cta {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    z-index: 999;
    background: var(--color-primary);
    color: #fff;
    padding: 1rem;
    text-align: center;
    font-weight: 600;
    font-size: 1.1rem;
    box-shadow: 0 -4px 12px rgba(0, 0, 0, 0.15);
  }

  /* Add bottom padding to body so content isn't hidden behind CTA */
  body {
    padding-bottom: 60px;
  }
}

/* Hide desktop-only decorative elements */
@media (max-width: 768px) {
  .desktop-only,
  .decorative-shape,
  .parallax-bg { display: none; }
}
```

### Testing Widths to Check
| Width | Device | Priority |
|-------|--------|----------|
| 320px | iPhone SE (old) | Edge case |
| 375px | iPhone SE/13 Mini | High |
| 390px | iPhone 14/15 | Critical |
| 412px | Samsung Galaxy | Critical |
| 768px | iPad Mini | High |
| 834px | iPad Air | Medium |
| 1024px | iPad Pro / small laptop | High |
| 1280px | Laptop | High |
| 1440px | Desktop monitor | Medium |
| 1920px | Full HD monitor | Medium |

---

## 16. Modern CSS Features (2025-2026)

New CSS features that are now safely usable across modern browsers.

### Container Queries

Style elements based on their container size, not viewport. Perfect for reusable card components.

```css
.card-wrapper {
  container-type: inline-size;
  container-name: card;
}

@container card (min-width: 400px) {
  .card {
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: 1.5rem;
  }
}

@container card (min-width: 600px) {
  .card {
    grid-template-columns: 280px 1fr;
  }
  .card__title {
    font-size: 1.5rem;
  }
}
```

### CSS Nesting (Native)

```css
.card {
  padding: 1.5rem;
  border-radius: var(--radius-md);

  & .card__title {
    font-size: var(--font-size-lg);
    margin-bottom: 0.5rem;
  }

  & .card__text {
    color: var(--color-text-light);
  }

  &:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
  }

  @media (max-width: 768px) {
    padding: 1rem;
  }
}
```

### The :has() Selector

```css
/* Style parent based on child state */
.form-group:has(input:focus) {
  border-color: var(--color-primary);
}

/* Card with image gets different layout */
.card:has(img) {
  padding: 0;
}

.card:not(:has(img)) {
  padding: 2rem;
}

/* Highlight nav when dropdown is open */
.nav:has(.dropdown.open) {
  background: var(--color-bg-dark);
}
```

### Subgrid

```css
.grid-layout {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
}

.grid-layout > .card {
  display: grid;
  grid-template-rows: subgrid;
  grid-row: span 3; /* card spans 3 sub-rows */
}

/* All cards' titles, content, and buttons align perfectly */
```

### View Transitions API

```css
/* Page transitions between pages */
@view-transition {
  navigation: auto;
}

::view-transition-old(root) {
  animation: fade-out 0.3s ease;
}

::view-transition-new(root) {
  animation: fade-in 0.3s ease;
}

@keyframes fade-out {
  from { opacity: 1; }
  to { opacity: 0; }
}

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}
```

### Scroll-Driven Animations (Experimental)

```css
/* Animate based on scroll position -- no JS needed */
/* Browser support: Chrome 115+, Firefox 110+ (partial) */
@supports (animation-timeline: scroll()) {
  .progress-bar {
    animation: fillProgress linear;
    animation-timeline: scroll();
  }

  @keyframes fillProgress {
    from { width: 0%; }
    to { width: 100%; }
  }

  .parallax-native {
    animation: parallaxMove linear;
    animation-timeline: view();
    animation-range: entry 0% exit 100%;
  }

  @keyframes parallaxMove {
    from { transform: translateY(100px); }
    to { transform: translateY(-100px); }
  }
}
```

### field-sizing (Form Fields Auto-size)

```css
/* Textarea/input grows to fit content */
textarea {
  field-sizing: content;
  min-height: 3rem;
  max-height: 20rem;
}
```

### Color Functions

```css
:root {
  --brand: #3b82f6;

  /* Derived colors using color-mix (supported 2024+) */
  --brand-light: color-mix(in srgb, var(--brand) 20%, white);
  --brand-dark: color-mix(in srgb, var(--brand) 80%, black);
  --brand-muted: color-mix(in srgb, var(--brand) 50%, gray);
}
```

---

## Quick Reference: Technique Selection by Business Type

| Technique | Auto | Beauty | Dental | Restaurant | Repair | Fitness |
|-----------|------|--------|--------|------------|--------|---------|
| Glassmorphism | - | +++ | ++ | ++ | - | + |
| Bento Grid | ++ | ++ | + | ++ | ++ | ++ |
| Scroll Animations | +++ | +++ | +++ | +++ | +++ | +++ |
| Parallax | ++ | +++ | + | +++ | + | ++ |
| Text Reveal | + | +++ | + | ++ | - | ++ |
| Scroll Snap Carousel | ++ | +++ | ++ | +++ | + | ++ |
| Custom Cursor | - | ++ | - | - | - | - |
| Gradient Text | + | +++ | + | ++ | - | ++ |
| Image Hover | +++ | +++ | ++ | +++ | +++ | +++ |
| Skeleton Screens | + | + | + | + | + | + |
| Animated Counters | +++ | ++ | +++ | ++ | +++ | +++ |
| Marquee Logos | ++ | ++ | +++ | + | ++ | ++ |

Legend: **+++** must use, **++** good fit, **+** optional, **-** avoid

---

## Sources

### Web Design Trends
- [20 Top Web Design Trends 2026 -- TheeDigital](https://www.theedigital.com/blog/web-design-trends)
- [Web Design Trends to Expect in 2026 -- Elementor](https://elementor.com/blog/web-design-trends-2026/)
- [10 Web Design Trends That Will Dominate 2025-2026 -- Remoteface](https://www.remoteface.com/10-web-design-trends-that-will-dominate-2025-2026/)
- [Modern Web Design Trends for Small Businesses 2025 -- HiFluence](https://www.teamhifluence.com/blog/modern-web-design-development-trends-for-small-businesses-in-2025)

### CSS Techniques
- [Modern CSS Techniques 2025 -- DesignWithRehana](https://designwithrehana.com/modern-css-techniques-you-must-know-in-2025/)
- [What You Need to Know about Modern CSS 2025 -- Frontend Masters](https://frontendmasters.com/blog/what-you-need-to-know-about-modern-css-2025-edition/)
- [State of CSS 2025 -- AexAware](https://aexaware.com/blog/state-of-css-2025-modern-features-every-business-needs)
- [Top CSS Tricks for 2026 Sites -- XHTML Team](https://www.xhtmlteam.com/blog/top-css-tricks-developers-should-use-for-2026-sites/)
- [CSS in 2026 -- LogRocket](https://blog.logrocket.com/css-in-2026/)

### Typography & Fonts
- [30 Google Font Pairings 2025 -- The Brief](https://www.thebrief.ai/blog/google-font-pairings/)
- [Best Google Font Pairings for UI Design 2025 -- Bootcamp](https://medium.com/design-bootcamp/best-google-font-pairings-for-ui-design-in-2025-ba8d006aa03d)
- [20+ Beautiful Google Font Pairings for 2026 -- LandingPageFlow](https://www.landingpageflow.com/post/google-font-pairings-for-websites)
- [Google Fonts for Beautiful Cyrillic Scripts -- Google Design](https://design.google/library/scripting-cyrillic)
- [Cyrillic on Google Fonts: Geometric Sans -- type.today](https://type.today/en/journal/geo)

### Color & Design
- [17 Trending Color Palettes for Websites 2025 -- Davey & Krista](https://daveyandkrista.com/top-trending-color-palettes-for-websites/)
- [Web Design Colors 2025 Trends -- GingerIT](https://www.gingeritsolutions.com/blog/web-design-colors-2025/)
- [Top 2026 Web Design Color Trends -- Lounge Lizard](https://www.loungelizard.com/blog/web-design-color-trends/)
- [Pantone Color of the Year 2025](https://www.pantone.com/color-of-the-year/2025)

### Trust & Conversion
- [Website Trust Signals That Boost Conversions -- Brimar](https://brimaronlinemarketing.com/blog/which-website-trust-signals-increase-conversions/)
- [Trust Signals in Web Design -- Brand Vision](https://www.brandvm.com/post/trust-signals-web-design)
- [Web Design Trends 2025: Building Trust -- SLT Creative](https://www.sltcreative.com/unique-web-design-trends-that-will-dominate)

### Code Resources
- [Glassmorphism Implementation Guide 2025 -- Playground](https://playground.halfaccessible.com/blog/glassmorphism-design-trend-implementation-guide)
- [Building Bento Grid with Modern CSS Grid -- WeAreDevelopers](https://www.wearedevelopers.com/en/magazine/682/building-a-bento-grid-layout-with-modern-css-grid-682)
- [Scroll Animations with IntersectionObserver -- freeCodeCamp](https://www.freecodecamp.org/news/scroll-animations-with-javascript-intersection-observer-api/)
- [CSS Parallax Effects -- Alvaro Trigo](https://alvarotrigo.com/blog/how-to-create-a-parallax-effect-with-css-only/)
- [CSS Gradient Text -- CSS Gradient](https://cssgradient.io/blog/css-gradient-text/)
- [Animated Gradient Text -- web.dev](https://web.dev/articles/speedy-css-tip-animated-gradient-text)

### Responsive Design
- [Responsive Design Breakpoints 2025 -- BrowserStack](https://www.browserstack.com/guide/responsive-design-breakpoints)
- [Responsive Design Breakpoints 2025 Playbook -- DEV](https://dev.to/gerryleonugroho/responsive-design-breakpoints-2025-playbook-53ih)
- [Responsive Design Best Practices 2025 -- NextNative](https://nextnative.dev/blog/responsive-design-best-practices)
