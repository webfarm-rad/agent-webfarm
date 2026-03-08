"""Pipeline stage definitions."""
from __future__ import annotations

from enum import Enum


class Stage(str, Enum):
    SCRAPE = "scrape"
    ANALYZE = "analyze"
    GENERATE = "generate"
    OUTREACH = "outreach"
    PAYMENT = "payment"


STAGE_ORDER = [
    Stage.SCRAPE,
    Stage.ANALYZE,
    Stage.GENERATE,
    Stage.OUTREACH,
    Stage.PAYMENT,
]

STAGE_DESCRIPTIONS = {
    Stage.SCRAPE: "Parsing businesses from Yandex Maps",
    Stage.ANALYZE: "Analyzing business websites",
    Stage.GENERATE: "Generating demo sites via Claude",
    Stage.OUTREACH: "Sending proposals (email + Telegram)",
    Stage.PAYMENT: "Processing payments and delivering sites",
}
