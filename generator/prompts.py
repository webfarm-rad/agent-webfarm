"""Prompts for Claude API site generation."""

SITE_GENERATION_PROMPT = """You are a professional web developer. Create a complete, modern, single-page website for the following business.

## Business Information
- **Name**: {name}
- **Category**: {category}
- **Address**: {address}
- **Phone**: {phone}
- **Description**: {description}

## Requirements
1. Single HTML file with embedded CSS and JavaScript
2. Modern, professional design with a clean color scheme appropriate for the business category
3. Fully responsive (mobile-first approach)
4. Sections:
   - Hero section with business name and tagline
   - About / Services section
   - Contact information (phone, address)
   - Embedded Yandex Map with the business address
   - Footer with copyright
5. Smooth scroll navigation
6. CSS animations for visual appeal
7. Google Fonts for typography
8. Use Font Awesome for icons (CDN link)
9. Include a "Call Now" button for mobile
10. All text must be in Russian

## Technical Requirements
- Valid HTML5
- No external dependencies except CDN links (Google Fonts, Font Awesome)
- Optimized for fast loading
- Accessible (proper alt texts, semantic HTML)
- Include meta viewport tag for mobile

Return ONLY the complete HTML code, no explanations.
"""

SITE_FINAL_PROMPT = """You are a professional web developer. Create the FINAL production version of a website for this business.
This is an upgrade from a demo version — it should be polished and production-ready.

## Business Information
- **Name**: {name}
- **Category**: {category}
- **Address**: {address}
- **Phone**: {phone}
- **Email**: {email}
- **Description**: {description}

## Requirements (all from demo, plus):
1. Single HTML file with embedded CSS and JavaScript
2. Premium, polished design
3. Fully responsive
4. Sections:
   - Hero with parallax or gradient background
   - About section with business story
   - Services/Menu section with cards
   - Gallery placeholder section
   - Reviews/Testimonials section (placeholder)
   - Contact form (frontend only)
   - Yandex Map embed
   - Footer with social links placeholders
5. Smooth scroll, animations on scroll
6. SEO meta tags (title, description, Open Graph)
7. Schema.org structured data for local business
8. All text in Russian

Return ONLY the complete HTML code, no explanations.
"""

DESCRIPTION_PROMPT = """Based on the business name "{name}" in the category "{category}" located at "{address}",
write a brief 2-3 sentence business description in Russian.
Include what services they likely offer and what makes them appealing.
Return ONLY the description text, nothing else."""


# ---------------------------------------------------------------------------
# Multipage site prompts
# ---------------------------------------------------------------------------

DESIGN_SYSTEM_PROMPT = """You are a senior web designer. Generate a complete CSS design system for a multi-page website.

## Business Information
- **Name**: {name}
- **Category**: {category}
- **Description**: {description}

## Pages this site will have:
{pages_list}

## Design References
I'm attaching screenshots of high-quality foreign websites in a SIMILAR business category. Use them as VISUAL INSPIRATION for:
- Layout structure and spacing
- Color palette mood (adapt to this specific business, don't copy exactly)
- Typography hierarchy and sizing
- Card/component styling
- Hero section approach
- Overall design quality level — the generated site should match or exceed this quality

Study these references carefully and create a design system that reaches the same professional level, but with a UNIQUE identity tailored to this specific Russian business. Do NOT clone the references — use them as a quality benchmark.

## Requirements
Generate a single CSS file (style.css) that defines the ENTIRE visual design system:

1. **CSS Custom Properties** (`:root`):
   - Color palette (primary, secondary, accent, background, text, etc.) — choose colors appropriate for the business category
   - Font sizes (heading 1-4, body, small)
   - Spacing scale (xs, sm, md, lg, xl)
   - Border radius, shadows, transitions

2. **Typography**:
   - Import 1-2 Google Fonts via @import (Russian-supporting fonts: Montserrat, Open Sans, Roboto, PT Sans, Raleway, etc.)
   - Heading styles (h1-h4)
   - Body text, links, lists

3. **Layout components**:
   - `.container` (max-width, padding, centered)
   - `.grid-2`, `.grid-3`, `.grid-4` (responsive grid systems)
   - `.section` (consistent vertical padding)

4. **Header** (`.site-header`):
   - Logo area + navigation
   - Mobile hamburger menu styles
   - Sticky header on scroll
   - Active navigation link highlight

5. **Footer** (`.site-footer`):
   - Multi-column layout
   - Contact info, links, copyright
   - Dark background variant

6. **Reusable components**:
   - `.card` — versatile card with image, title, text, optional price
   - `.btn`, `.btn-primary`, `.btn-secondary`, `.btn-outline` — buttons
   - `.hero` — full-width hero section with overlay
   - `.breadcrumbs` — navigation breadcrumbs
   - `.contact-form` — styled form elements (input, textarea, select)
   - `.badge`, `.tag` — labels
   - `.gallery-grid` — image gallery layout
   - `.price-table` — pricing table
   - `.team-card` — team member card
   - `.testimonial` — review/testimonial card
   - `.cta-section` — call-to-action block
   - `.map-container` — responsive map embed container

7. **Utility classes**:
   - Text alignment, spacing margins/paddings
   - `.visually-hidden` for accessibility

8. **Responsive**:
   - Mobile-first approach
   - Breakpoints at 768px and 1024px
   - Mobile navigation styles

9. **Animations**:
   - `.fade-in`, `.slide-up` — reveal animations
   - Smooth transitions on interactive elements

IMPORTANT:
- The design must feel unique and custom, not generic/template-like
- Colors and style must match the business category atmosphere
- All text on the site will be in Russian
- Do NOT include any HTML, only CSS
- Make the design modern, clean, and professional

Return ONLY the CSS code, nothing else."""


SHARED_JS_PROMPT = """Generate shared JavaScript for a multi-page website. No frameworks, vanilla JS only.

## Required functionality:

1. **Mobile menu toggle**:
   - Hamburger button `.menu-toggle` toggles `.nav-open` on `.site-header`
   - Close menu when clicking a nav link
   - Close menu when clicking outside

2. **Smooth scroll** for anchor links (`a[href^="#"]`)

3. **Scroll animations** using IntersectionObserver:
   - Elements with `.fade-in` or `.slide-up` become visible when scrolled into view
   - Add `.visible` class when element enters viewport (threshold: 0.1)

4. **Active navigation highlight**:
   - Add `.active` class to nav link matching the current page filename
   - Match by comparing `location.pathname` with the `href` attribute

5. **Sticky header shadow**:
   - Add `.scrolled` class to `.site-header` when page is scrolled > 50px

6. **Back to top button** (optional, show when scrolled down)

## Requirements:
- Wrap in `DOMContentLoaded` event listener
- No external dependencies
- Clean, readable code
- Must work on all pages of a multi-page site

Return ONLY the JavaScript code, nothing else."""


PAGE_GENERATION_PROMPT = """You are a professional web developer. Generate a COMPLETE HTML page for a multi-page business website.

## Business Information
- **Name**: {name}
- **Category**: {category}
- **Address**: {address}
- **Phone**: {phone}
- **Email**: {email}
- **Description**: {description}

## This page
- **Filename**: {filename}
- **Title**: {page_title}
- **Page type**: {page_type}

## Content guide for this page:
{content_guide}

## Navigation (all pages of this site):
{nav_links}

## CSS Design System
The site uses an external CSS file at `css/style.css` which provides:
- All CSS custom properties, typography, layout, components
- Classes: .site-header, .site-footer, .container, .section, .card, .btn, .btn-primary, .hero, .grid-2, .grid-3, .grid-4, .contact-form, .gallery-grid, .price-table, .team-card, .testimonial, .cta-section, .map-container, .breadcrumbs, .fade-in, .slide-up
- Responsive design is handled by the CSS

## Shared JS
The site uses `js/main.js` which handles mobile menu, scroll animations, active nav highlighting.

## Requirements:
1. Generate a COMPLETE HTML5 document
2. Link to `css/style.css` and `js/main.js`
3. Use Font Awesome 6 from CDN for icons
4. Include proper SEO tags:
   - Unique `<title>`: "{page_title} — {name}"
   - `<meta name="description">` relevant to this page
   - Open Graph tags (og:title, og:description, og:type)
   - `<link rel="canonical">`
5. Include Schema.org JSON-LD:
{schema_org}
6. HEADER: Use `.site-header` with logo (business name as text) and navigation matching the nav links above. Include `.menu-toggle` button for mobile. Mark the CURRENT page link as `.active`.
7. FOOTER: Use `.site-footer` with contact info, quick links, copyright © {year}.
8. MAIN CONTENT: Fill with realistic placeholder content appropriate for the business category. Use the content guide above. Use `.fade-in` or `.slide-up` classes on content sections for scroll animations.
9. All text MUST be in Russian.
10. Use the CSS classes from the design system — do NOT write inline styles or <style> blocks.
11. Placeholder images: use `https://placehold.co/WIDTHxHEIGHT/BGCOLOR/TEXTCOLOR?text=LABEL` with appropriate dimensions and Russian labels.

Return ONLY the complete HTML code, nothing else."""
