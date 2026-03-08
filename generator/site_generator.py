"""Site generator using Claude API."""
from __future__ import annotations

import logging
import os
from datetime import datetime

import anthropic

from config import settings
from db.database import get_db
from generator.prompts import (
    SITE_GENERATION_PROMPT,
    SITE_FINAL_PROMPT,
    DESCRIPTION_PROMPT,
    PAGE_GENERATION_PROMPT,
)
from generator.page_sets import get_pages_for_category, PageSpec
from generator.design_system import generate_design_system, generate_shared_js
from generator.seo import generate_sitemap, generate_robots_txt, build_schema_org

logger = logging.getLogger(__name__)


async def _generate_description(client: anthropic.AsyncAnthropic, name: str, category: str, address: str) -> str:
    """Generate a business description using Claude."""
    try:
        response = await client.messages.create(
            model=settings.claude_model,
            max_tokens=300,
            messages=[
                {
                    "role": "user",
                    "content": DESCRIPTION_PROMPT.format(
                        name=name, category=category, address=address
                    ),
                }
            ],
        )
        return response.content[0].text.strip()
    except Exception as e:
        logger.error(f"Description generation failed: {e}")
        return f"{name} — {category}"


async def generate_demo_site(business_id: int) -> str | None:
    """
    Generate a demo website for a business.

    Returns:
        Path to the generated HTML file, or None on failure.
    """
    db = await get_db()
    row = await db.execute(
        "SELECT * FROM businesses WHERE id = ?", (business_id,)
    )
    biz = await row.fetchone()
    if not biz:
        logger.error(f"Business {business_id} not found")
        return None

    logger.info(f"Generating demo site for: {biz['name']}")

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    # Generate description
    description = await _generate_description(
        client, biz["name"], biz["category"], biz["address"]
    )

    # Generate site HTML
    prompt = SITE_GENERATION_PROMPT.format(
        name=biz["name"],
        category=biz["category"],
        address=biz["address"],
        phone=biz["phone"] or "+7 (XXX) XXX-XX-XX",
        description=description,
    )

    try:
        response = await client.messages.create(
            model=settings.claude_model,
            max_tokens=8000,
            messages=[{"role": "user", "content": prompt}],
        )
        html_content = response.content[0].text.strip()

        # Clean up if wrapped in markdown code blocks
        if html_content.startswith("```"):
            lines = html_content.split("\n")
            html_content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])

    except Exception as e:
        logger.error(f"Site generation failed: {e}")
        return None

    # Save to file
    site_dir = os.path.join(settings.sites_dir, str(business_id))
    os.makedirs(site_dir, exist_ok=True)
    html_path = os.path.join(site_dir, "index.html")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    # Save to DB
    demo_url = f"{settings.demo_base_url}/{business_id}/index.html"
    await db.execute(
        """INSERT INTO generated_sites (business_id, html_path, demo_url, version)
           VALUES (?, ?, ?, 1)""",
        (business_id, html_path, demo_url),
    )
    await db.execute(
        "UPDATE businesses SET status = 'site_generated' WHERE id = ?",
        (business_id,),
    )
    await db.commit()

    logger.info(f"Demo site saved: {html_path}")
    return html_path


async def generate_final_site(business_id: int) -> str | None:
    """Generate the final production version of the website."""
    db = await get_db()
    row = await db.execute(
        "SELECT * FROM businesses WHERE id = ?", (business_id,)
    )
    biz = await row.fetchone()
    if not biz:
        logger.error(f"Business {business_id} not found")
        return None

    logger.info(f"Generating final site for: {biz['name']}")

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    description = await _generate_description(
        client, biz["name"], biz["category"], biz["address"]
    )

    prompt = SITE_FINAL_PROMPT.format(
        name=biz["name"],
        category=biz["category"],
        address=biz["address"],
        phone=biz["phone"] or "+7 (XXX) XXX-XX-XX",
        email=biz["email"] or "",
        description=description,
    )

    try:
        response = await client.messages.create(
            model=settings.claude_model,
            max_tokens=12000,
            messages=[{"role": "user", "content": prompt}],
        )
        html_content = response.content[0].text.strip()
        if html_content.startswith("```"):
            lines = html_content.split("\n")
            html_content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])

    except Exception as e:
        logger.error(f"Final site generation failed: {e}")
        return None

    site_dir = os.path.join(settings.sites_dir, str(business_id))
    os.makedirs(site_dir, exist_ok=True)
    html_path = os.path.join(site_dir, "index.html")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    demo_url = f"{settings.demo_base_url}/{business_id}/index.html"
    await db.execute(
        """INSERT INTO generated_sites (business_id, html_path, demo_url, version)
           VALUES (?, ?, ?, 2)""",
        (business_id, html_path, demo_url),
    )
    await db.commit()

    logger.info(f"Final site saved: {html_path}")
    return html_path


async def generate_sites_for_targets():
    """Generate demo sites for all analyzed businesses with low scores."""
    db = await get_db()
    rows = await db.execute(
        "SELECT id, name, website_score FROM businesses WHERE status = 'analyzed' AND website_score < ?",
        (settings.target_score,),
    )
    targets = await rows.fetchall()

    logger.info(f"Generating sites for {len(targets)} target businesses")

    for biz in targets:
        logger.info(f"  Target: {biz['name']} (score={biz['website_score']})")
        await generate_demo_site(biz["id"])


# ---------------------------------------------------------------------------
# Multipage site generation (version 2)
# ---------------------------------------------------------------------------

def _clean_code_block(text: str) -> str:
    """Remove markdown code block wrappers if present."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        end = -1 if lines[-1].strip() == "```" else len(lines)
        text = "\n".join(lines[1:end])
    return text


def _validate_page(html: str, filename: str) -> list[str]:
    """Validate generated HTML page. Returns list of issues (empty = OK)."""
    issues = []
    if 'css/style.css' not in html:
        issues.append("Missing link to css/style.css")
    if 'js/main.js' not in html:
        issues.append("Missing link to js/main.js")
    if '<title>' not in html.lower():
        issues.append("Missing <title> tag")
    if 'meta name="description"' not in html.lower():
        issues.append("Missing meta description")
    if 'site-header' not in html:
        issues.append("Missing .site-header class")
    if 'site-footer' not in html:
        issues.append("Missing .site-footer class")
    return issues


async def _generate_page(
    client: anthropic.AsyncAnthropic,
    business: dict,
    page: PageSpec,
    all_pages: list[PageSpec],
    description: str,
    schema_org: str,
    retry: int = 0,
    previous_issues: list[str] | None = None,
) -> tuple[str, int]:
    """Generate a single HTML page via Claude API.

    Returns:
        Tuple of (html_content, tokens_used).
    """
    nav_links = "\n".join(
        f"- [{p.title_ru}]({p.filename})" for p in all_pages
    )
    year = datetime.now().year

    prompt = PAGE_GENERATION_PROMPT.format(
        name=business["name"],
        category=business["category"],
        address=business["address"],
        phone=business.get("phone") or "+7 (XXX) XXX-XX-XX",
        email=business.get("email") or "",
        description=description,
        filename=page.filename,
        page_title=page.title_ru,
        page_type=page.page_type,
        content_guide=page.content_guide,
        nav_links=nav_links,
        schema_org=schema_org,
        year=year,
    )

    if retry > 0 and previous_issues:
        prompt += (
            "\n\nIMPORTANT: The previous generation had these issues, please fix them:\n"
            "- " + "\n- ".join(previous_issues)
            + "\nMake sure to include ALL required elements."
        )

    response = await client.messages.create(
        model=settings.claude_model,
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
    )
    html = _clean_code_block(response.content[0].text)
    tokens = response.usage.input_tokens + response.usage.output_tokens
    return html, tokens


def _validate_navigation_consistency(site_dir: str, pages: list[PageSpec]) -> list[str]:
    """Check that all pages link to each other correctly."""
    issues = []
    filenames = {p.filename for p in pages}
    for page in pages:
        filepath = os.path.join(site_dir, page.filename)
        if not os.path.exists(filepath):
            issues.append(f"Page file missing: {page.filename}")
            continue
        with open(filepath, "r", encoding="utf-8") as f:
            html = f.read()
        for other in filenames:
            if other not in html:
                issues.append(f"{page.filename} is missing link to {other}")
    return issues


async def generate_multipage_site(business_id: int) -> str | None:
    """Generate a complete multipage website for a business.

    This is the main orchestrator implementing the 4-phase pipeline:
    1. Design system (CSS)
    2. Shared JS
    3. Page generation (1 API call per page)
    4. SEO files (sitemap.xml, robots.txt — no API calls)

    Returns:
        Path to the site directory, or None on failure.
    """
    db = await get_db()
    row = await db.execute("SELECT * FROM businesses WHERE id = ?", (business_id,))
    biz = await row.fetchone()
    if not biz:
        logger.error(f"Business {business_id} not found")
        return None

    business = dict(biz)
    logger.info(f"Generating multipage site for: {business['name']}")

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    # Determine pages for this business category
    pages = get_pages_for_category(business["category"])
    max_pages = settings.max_pages_per_site
    if len(pages) > max_pages:
        pages = pages[:max_pages]

    domain = settings.default_site_domain.rstrip("/")

    # Create site record in DB
    site_dir = os.path.join(settings.sites_dir, str(business_id))
    demo_url = f"{settings.demo_base_url}/{business_id}/index.html"
    cursor = await db.execute(
        """INSERT INTO generated_sites
           (business_id, html_path, demo_url, version, site_type, page_count, generation_status, domain)
           VALUES (?, ?, ?, 2, 'multi', ?, 'generating', ?)""",
        (business_id, site_dir, demo_url, len(pages), domain),
    )
    site_id = cursor.lastrowid

    # Create page records
    for page in pages:
        await db.execute(
            """INSERT INTO site_pages (site_id, filename, title, page_type, generation_status)
               VALUES (?, ?, ?, ?, 'pending')""",
            (site_id, page.filename, page.title_ru, page.page_type),
        )
    await db.commit()

    total_tokens = 0

    # Generate business description
    description = await _generate_description(
        client, business["name"], business["category"], business["address"]
    )
    business["description"] = description

    try:
        # ---- Phase 1: Design System (CSS) ----
        logger.info("Phase 1: Generating design system CSS...")
        css_content, css_tokens = await generate_design_system(
            client, business, pages, description
        )
        total_tokens += css_tokens

        css_dir = os.path.join(site_dir, "css")
        os.makedirs(css_dir, exist_ok=True)
        with open(os.path.join(css_dir, "style.css"), "w", encoding="utf-8") as f:
            f.write(css_content)

        # ---- Phase 2: Shared JS ----
        logger.info("Phase 2: Generating shared JS...")
        js_content, js_tokens = await generate_shared_js(client)
        total_tokens += js_tokens

        js_dir = os.path.join(site_dir, "js")
        os.makedirs(js_dir, exist_ok=True)
        with open(os.path.join(js_dir, "main.js"), "w", encoding="utf-8") as f:
            f.write(js_content)

        # ---- Phase 3: Generate pages ----
        logger.info(f"Phase 3: Generating {len(pages)} pages...")
        for page in pages:
            schema_org = build_schema_org(business, page.page_type)

            # Update page status
            await db.execute(
                "UPDATE site_pages SET generation_status = 'generating' WHERE site_id = ? AND filename = ?",
                (site_id, page.filename),
            )
            await db.commit()

            html = None
            page_tokens = 0
            last_issues: list[str] = []

            for attempt in range(3):  # up to 2 retries
                try:
                    html, page_tokens = await _generate_page(
                        client, business, page, pages, description, schema_org,
                        retry=attempt,
                        previous_issues=last_issues if attempt > 0 else None,
                    )
                    last_issues = _validate_page(html, page.filename)
                    if not last_issues:
                        break
                    logger.warning(
                        f"Page {page.filename} attempt {attempt + 1} issues: {last_issues}"
                    )
                except Exception as e:
                    logger.error(f"Page {page.filename} attempt {attempt + 1} failed: {e}")
                    if attempt == 2:
                        raise

            if html is None:
                raise RuntimeError(f"Failed to generate {page.filename}")

            if last_issues:
                logger.warning(
                    f"Page {page.filename} generated with remaining issues: {last_issues}"
                )

            total_tokens += page_tokens

            # Save page file
            with open(os.path.join(site_dir, page.filename), "w", encoding="utf-8") as f:
                f.write(html)

            # Update page record
            await db.execute(
                """UPDATE site_pages
                   SET generation_status = 'completed', token_usage = ?
                   WHERE site_id = ? AND filename = ?""",
                (page_tokens, site_id, page.filename),
            )
            await db.commit()

            logger.info(f"  Page {page.filename} generated ({page_tokens} tokens)")

        # ---- Phase 4: SEO files ----
        logger.info("Phase 4: Generating SEO files...")
        pages_for_sitemap = [{"filename": p.filename} for p in pages]
        sitemap = generate_sitemap(pages_for_sitemap, domain)
        robots = generate_robots_txt(domain)

        with open(os.path.join(site_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write(sitemap)
        with open(os.path.join(site_dir, "robots.txt"), "w", encoding="utf-8") as f:
            f.write(robots)

        # Validate navigation consistency
        nav_issues = _validate_navigation_consistency(site_dir, pages)
        if nav_issues:
            logger.warning(f"Navigation consistency issues: {nav_issues}")

        # Update site record as completed
        await db.execute(
            """UPDATE generated_sites
               SET generation_status = 'completed', total_tokens = ?
               WHERE id = ?""",
            (total_tokens, site_id),
        )
        await db.commit()

        logger.info(
            f"Multipage site completed: {site_dir} "
            f"({len(pages)} pages, {total_tokens} total tokens)"
        )
        return site_dir

    except Exception as e:
        logger.error(f"Multipage site generation failed: {e}")
        await db.execute(
            "UPDATE generated_sites SET generation_status = 'failed' WHERE id = ?",
            (site_id,),
        )
        await db.commit()
        return None
