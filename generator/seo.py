"""SEO utilities: sitemap, robots.txt, Schema.org markup."""
from __future__ import annotations

from datetime import datetime, timezone


def generate_sitemap(pages: list[dict], domain: str) -> str:
    """Generate sitemap.xml content.

    Args:
        pages: List of dicts with at least 'filename' key.
        domain: Site domain including protocol, e.g. 'https://example.com'.

    Returns:
        Valid sitemap.xml string.
    """
    domain = domain.rstrip("/")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    urls = []
    for page in pages:
        filename = page["filename"]
        # index.html → root URL
        loc = f"{domain}/" if filename == "index.html" else f"{domain}/{filename}"
        priority = "1.0" if filename == "index.html" else "0.8"
        urls.append(
            f"  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>{priority}</priority>\n"
            f"  </url>"
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n"
        "</urlset>\n"
    )


def generate_robots_txt(domain: str) -> str:
    """Generate robots.txt content.

    Args:
        domain: Site domain including protocol.

    Returns:
        robots.txt string.
    """
    domain = domain.rstrip("/")
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {domain}/sitemap.xml\n"
    )


def build_schema_org(business: dict, page_type: str) -> str:
    """Build Schema.org JSON-LD markup for a page.

    Args:
        business: Dict with name, category, address, phone, email keys.
        page_type: One of 'home', 'about', 'contacts', 'services', etc.

    Returns:
        <script type="application/ld+json">...</script> block.
    """
    import json

    schema: dict = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": business.get("name", ""),
        "description": business.get("description", ""),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": business.get("address", ""),
        },
    }

    if business.get("phone"):
        schema["telephone"] = business["phone"]
    if business.get("email"):
        schema["email"] = business["email"]
    if business.get("domain"):
        schema["url"] = business["domain"]

    # Add category-specific @type refinements
    category = business.get("category", "").lower()
    type_map = {
        "ресторан": "Restaurant",
        "кафе": "CafeOrCoffeeShop",
        "стоматолог": "Dentist",
        "автосервис": "AutoRepair",
        "салон красоты": "BeautySalon",
        "парикмахерская": "HairSalon",
        "фитнес": "HealthClub",
    }
    for keyword, schema_type in type_map.items():
        if keyword in category:
            schema["@type"] = schema_type
            break

    script_content = json.dumps(schema, ensure_ascii=False, indent=2)
    return f'<script type="application/ld+json">\n{script_content}\n</script>'
