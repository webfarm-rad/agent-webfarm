"""Data models for the application."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Business:
    id: int | None = None
    name: str = ""
    category: str = ""
    address: str = ""
    phone: str = ""
    email: str = ""
    website: str = ""
    website_score: int = -1
    status: str = "new"
    yandex_url: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class GeneratedSite:
    id: int | None = None
    business_id: int = 0
    html_path: str = ""
    demo_url: str = ""
    version: int = 1
    site_type: str = "single"  # 'single' or 'multi'
    page_count: int = 1
    total_tokens: int = 0
    generation_status: str = "completed"  # 'pending', 'generating', 'completed', 'failed'
    domain: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class OutreachLog:
    id: int | None = None
    business_id: int = 0
    channel: str = ""
    message: str = ""
    status: str = "sent"
    sent_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class SitePage:
    id: int | None = None
    site_id: int = 0
    filename: str = ""
    title: str = ""
    page_type: str = ""
    generation_status: str = "pending"  # 'pending', 'generating', 'completed', 'failed'
    token_usage: int = 0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class Payment:
    id: int | None = None
    business_id: int = 0
    amount: float = 0.0
    yookassa_id: str = ""
    status: str = "pending"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
