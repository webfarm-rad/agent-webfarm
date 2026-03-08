"""Database initialization and migrations."""

from db.database import get_db

SCHEMA = """
CREATE TABLE IF NOT EXISTS businesses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT DEFAULT '',
    address TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    email TEXT DEFAULT '',
    website TEXT DEFAULT '',
    website_score INTEGER DEFAULT -1,
    status TEXT DEFAULT 'new',
    yandex_url TEXT DEFAULT '',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS generated_sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    html_path TEXT DEFAULT '',
    demo_url TEXT DEFAULT '',
    version INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (business_id) REFERENCES businesses(id)
);

CREATE TABLE IF NOT EXISTS outreach_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    channel TEXT DEFAULT '',
    message TEXT DEFAULT '',
    status TEXT DEFAULT 'sent',
    sent_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (business_id) REFERENCES businesses(id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id INTEGER NOT NULL,
    amount REAL DEFAULT 0,
    yookassa_id TEXT DEFAULT '',
    status TEXT DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (business_id) REFERENCES businesses(id)
);

CREATE INDEX IF NOT EXISTS idx_businesses_status ON businesses(status);
CREATE INDEX IF NOT EXISTS idx_businesses_category ON businesses(category);
CREATE INDEX IF NOT EXISTS idx_generated_sites_business ON generated_sites(business_id);
CREATE INDEX IF NOT EXISTS idx_outreach_log_business ON outreach_log(business_id);
CREATE INDEX IF NOT EXISTS idx_payments_business ON payments(business_id);
CREATE INDEX IF NOT EXISTS idx_payments_yookassa ON payments(yookassa_id);

CREATE TABLE IF NOT EXISTS site_pages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    title TEXT DEFAULT '',
    page_type TEXT DEFAULT '',
    generation_status TEXT DEFAULT 'pending',
    token_usage INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (site_id) REFERENCES generated_sites(id)
);

CREATE INDEX IF NOT EXISTS idx_site_pages_site ON site_pages(site_id);
"""

MIGRATIONS = [
    # Add multipage columns to generated_sites
    "ALTER TABLE generated_sites ADD COLUMN site_type TEXT DEFAULT 'single'",
    "ALTER TABLE generated_sites ADD COLUMN page_count INTEGER DEFAULT 1",
    "ALTER TABLE generated_sites ADD COLUMN total_tokens INTEGER DEFAULT 0",
    "ALTER TABLE generated_sites ADD COLUMN generation_status TEXT DEFAULT 'completed'",
    "ALTER TABLE generated_sites ADD COLUMN domain TEXT DEFAULT ''",
]


async def init_db():
    """Initialize database schema and run migrations."""
    db = await get_db()
    await db.executescript(SCHEMA)

    # Run ALTER TABLE migrations (ignore if columns already exist)
    for sql in MIGRATIONS:
        try:
            await db.execute(sql)
        except Exception:
            pass  # Column already exists

    await db.commit()
