"""Pipeline orchestrator — runs stages sequentially."""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime

from pipeline.stages import Stage, STAGE_ORDER, STAGE_DESCRIPTIONS

logger = logging.getLogger(__name__)


@dataclass
class PipelineStatus:
    running: bool = False
    current_stage: Stage | None = None
    completed_stages: list[str] = field(default_factory=list)
    started_at: str | None = None
    error: str | None = None

    def to_dict(self) -> dict:
        return {
            "running": self.running,
            "current_stage": self.current_stage.value if self.current_stage else None,
            "completed_stages": self.completed_stages,
            "started_at": self.started_at,
            "error": self.error,
        }


class PipelineRunner:
    """Orchestrates the full sales pipeline."""

    def __init__(self):
        self.status = PipelineStatus()
        self._task: asyncio.Task | None = None

    def start(self, queries: list[str], limit: int = 20):
        """Start the pipeline in the background."""
        if self.status.running:
            logger.warning("Pipeline is already running")
            return

        self._task = asyncio.create_task(self._run(queries, limit))

    def stop(self):
        """Stop the running pipeline."""
        if self._task and not self._task.done():
            self._task.cancel()
            self.status.running = False
            self.status.current_stage = None
            logger.info("Pipeline stopped")

    async def _run(self, queries: list[str], limit: int):
        """Execute all pipeline stages."""
        self.status.running = True
        self.status.started_at = datetime.utcnow().isoformat()
        self.status.completed_stages = []
        self.status.error = None

        try:
            # Stage 1: SCRAPE
            self.status.current_stage = Stage.SCRAPE
            logger.info(f"=== Stage: {STAGE_DESCRIPTIONS[Stage.SCRAPE]} ===")
            from scraper.yandex_maps import scrape_yandex_maps
            for query in queries:
                await scrape_yandex_maps(query, limit=limit)
            self.status.completed_stages.append(Stage.SCRAPE.value)

            # Stage 2: ANALYZE
            self.status.current_stage = Stage.ANALYZE
            logger.info(f"=== Stage: {STAGE_DESCRIPTIONS[Stage.ANALYZE]} ===")
            from scraper.website_analyzer import analyze_businesses
            await analyze_businesses()
            self.status.completed_stages.append(Stage.ANALYZE.value)

            # Stage 3: GENERATE
            self.status.current_stage = Stage.GENERATE
            logger.info(f"=== Stage: {STAGE_DESCRIPTIONS[Stage.GENERATE]} ===")
            from generator.site_generator import generate_sites_for_targets
            await generate_sites_for_targets()
            self.status.completed_stages.append(Stage.GENERATE.value)

            # Stage 4: OUTREACH
            self.status.current_stage = Stage.OUTREACH
            logger.info(f"=== Stage: {STAGE_DESCRIPTIONS[Stage.OUTREACH]} ===")
            from outreach.email_sender import send_outreach_emails
            await send_outreach_emails()
            self.status.completed_stages.append(Stage.OUTREACH.value)

            # Stage 5: PAYMENT (webhook-driven, just mark as ready)
            self.status.current_stage = Stage.PAYMENT
            logger.info(f"=== Stage: {STAGE_DESCRIPTIONS[Stage.PAYMENT]} ===")
            logger.info("Payment stage is webhook-driven. Pipeline complete.")
            self.status.completed_stages.append(Stage.PAYMENT.value)

        except asyncio.CancelledError:
            logger.info("Pipeline was cancelled")
        except Exception as e:
            logger.error(f"Pipeline failed at stage {self.status.current_stage}: {e}")
            self.status.error = str(e)
        finally:
            self.status.running = False
            self.status.current_stage = None


# Global pipeline instance
pipeline = PipelineRunner()
