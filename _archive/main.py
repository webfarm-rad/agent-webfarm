"""WebFarm Agent — entry point.

Usage:
    python main.py                          # Start dashboard + Telegram bot
    python main.py run "кафе Москва" --limit 5  # Run pipeline directly
    python main.py dashboard                # Start dashboard only
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys

import uvicorn

from config import settings


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


async def run_pipeline(queries: list[str], limit: int):
    """Run the full pipeline directly."""
    from db.migrations import init_db
    from pipeline.runner import pipeline

    await init_db()

    # Ensure sites directory exists
    os.makedirs(settings.sites_dir, exist_ok=True)

    pipeline.start(queries, limit)

    # Wait for completion
    while pipeline.status.running:
        stage = pipeline.status.current_stage
        if stage:
            logging.info(f"Pipeline running... stage: {stage.value}")
        await asyncio.sleep(5)

    if pipeline.status.error:
        logging.error(f"Pipeline finished with error: {pipeline.status.error}")
        sys.exit(1)
    else:
        logging.info("Pipeline completed successfully")


def run_dashboard():
    """Start the FastAPI dashboard server."""
    os.makedirs(settings.sites_dir, exist_ok=True)
    os.makedirs("dashboard/static", exist_ok=True)

    from dashboard.app import create_app
    app = create_app()

    # Start Telegram bot in background if configured
    if settings.telegram_bot_token:
        import asyncio
        from outreach.telegram_bot import create_bot

        @app.on_event("startup")
        async def start_telegram():
            result = create_bot()
            if result:
                bot, dp = result
                asyncio.create_task(dp.start_polling(bot))
                logging.info("Telegram bot started")

    uvicorn.run(app, host=settings.dashboard_host, port=settings.dashboard_port)


def main():
    setup_logging()

    parser = argparse.ArgumentParser(description="WebFarm Agent")
    subparsers = parser.add_subparsers(dest="command")

    # 'run' command
    run_parser = subparsers.add_parser("run", help="Run pipeline directly")
    run_parser.add_argument("queries", nargs="+", help="Search queries (e.g. 'кафе Москва')")
    run_parser.add_argument("--limit", type=int, default=5, help="Max businesses per query")

    # 'dashboard' command
    subparsers.add_parser("dashboard", help="Start dashboard only")

    args = parser.parse_args()

    if args.command == "run":
        asyncio.run(run_pipeline(args.queries, args.limit))
    elif args.command == "dashboard":
        run_dashboard()
    else:
        # Default: start dashboard
        run_dashboard()


if __name__ == "__main__":
    main()
