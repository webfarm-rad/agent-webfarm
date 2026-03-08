"""Application configuration loaded from environment variables."""
from __future__ import annotations

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    # Claude API
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    claude_model: str = Field(default="claude-sonnet-4-5-20250929", alias="CLAUDE_MODEL")

    # Database
    db_path: str = Field(default="webfarm.db", alias="DB_PATH")

    # Scraper
    scraper_delay_min: int = Field(default=3, alias="SCRAPER_DELAY_MIN")
    scraper_delay_max: int = Field(default=10, alias="SCRAPER_DELAY_MAX")
    scraper_limit: int = Field(default=20, alias="SCRAPER_LIMIT")
    target_score: int = Field(default=50, alias="TARGET_SCORE")

    # Email (SMTP)
    smtp_host: str = Field(default="", alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_user: str = Field(default="", alias="SMTP_USER")
    smtp_password: str = Field(default="", alias="SMTP_PASSWORD")
    email_from: str = Field(default="", alias="EMAIL_FROM")

    # Telegram
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")

    # YooKassa
    yookassa_shop_id: str = Field(default="", alias="YOOKASSA_SHOP_ID")
    yookassa_secret_key: str = Field(default="", alias="YOOKASSA_SECRET_KEY")
    payment_amount: float = Field(default=14900.0, alias="PAYMENT_AMOUNT")
    payment_currency: str = Field(default="RUB", alias="PAYMENT_CURRENCY")

    # Dashboard
    dashboard_host: str = Field(default="0.0.0.0", alias="DASHBOARD_HOST")
    dashboard_port: int = Field(default=8000, alias="DASHBOARD_PORT")

    # Demo site hosting
    demo_base_url: str = Field(default="http://localhost:8000/sites", alias="DEMO_BASE_URL")
    sites_dir: str = Field(default="sites", alias="SITES_DIR")

    # Outreach
    outreach_delay_min: int = Field(default=5, alias="OUTREACH_DELAY_MIN")
    outreach_delay_max: int = Field(default=30, alias="OUTREACH_DELAY_MAX")

    # Multipage sites
    max_pages_per_site: int = Field(default=7, alias="MAX_PAGES_PER_SITE")
    default_site_domain: str = Field(default="https://example.com", alias="DEFAULT_SITE_DOMAIN")
    refs_dir: str = Field(default="refs", alias="REFS_DIR")


settings = Settings()
