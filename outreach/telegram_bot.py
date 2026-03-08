"""Telegram bot for outreach and client communication."""
from __future__ import annotations

import logging

from aiogram import Bot, Dispatcher, Router, types, F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile
from jinja2 import Environment, FileSystemLoader

from config import settings
from db.database import get_db
from outreach.screenshot import capture_demo_screenshot

logger = logging.getLogger(__name__)

router = Router()
_jinja_env = Environment(
    loader=FileSystemLoader("outreach/templates"),
    autoescape=False,
)

# Map Yandex categories to human-readable text (genitive)
_CATEGORY_TEXT = {
    "ремонт": "мастерских и сервисов",
    "обувь": "обувных мастерских",
    "авто": "автосервисов",
    "салон": "парикмахерских и салонов",
    "парикмахер": "парикмахерских и салонов",
    "стоматолог": "стоматологий и клиник",
    "клиник": "медицинских клиник",
    "ресторан": "ресторанов и кафе",
    "кафе": "кафе и ресторанов",
    "фитнес": "фитнес-клубов",
    "магазин": "магазинов",
}


def _get_category_text(category: str) -> str:
    cat_lower = (category or "").lower()
    for keyword, text in _CATEGORY_TEXT.items():
        if keyword in cat_lower:
            return text
    return "малого бизнеса"


@router.message(CommandStart())
async def cmd_start(message: types.Message):
    """Handle /start command."""
    await message.answer(
        "Здравствуйте!\n\n"
        "Я — веб-разработчик, делаю сайты для бизнеса.\n\n"
        "Если вы получили от меня предложение и хотите обсудить детали — "
        "просто напишите сюда.",
    )


@router.message(F.text)
async def handle_message(message: types.Message):
    """Handle incoming messages — log and respond."""
    db = await get_db()

    user_text = message.text or ""
    chat_id = message.chat.id

    await db.execute(
        """INSERT INTO outreach_log (business_id, channel, message, status)
           VALUES (0, 'telegram', ?, 'received')""",
        (f"[chat:{chat_id}] {user_text}",),
    )
    await db.commit()

    await message.answer(
        "Спасибо за сообщение! Отвечу в ближайшее время.\n\n"
        "Если хотите увидеть примеры работ, отправьте /demo."
    )


@router.message(F.text.startswith("/demo"))
async def cmd_demo(message: types.Message):
    """Show latest demo sites."""
    db = await get_db()
    rows = await db.execute(
        "SELECT b.name, gs.demo_url FROM generated_sites gs "
        "JOIN businesses b ON b.id = gs.business_id "
        "WHERE gs.version = 1 ORDER BY gs.id DESC LIMIT 3"
    )
    sites = await rows.fetchall()

    if not sites:
        await message.answer("Пока нет готовых демо-сайтов.")
        return

    text = "Последние работы:\n\n"
    for site in sites:
        text += f"*{site['name']}*\n{site['demo_url']}\n\n"

    await message.answer(text, parse_mode="Markdown")


async def send_telegram_message(chat_id: int | str, business_id: int) -> bool:
    """Send a proposal message via Telegram with screenshot."""
    if not settings.telegram_bot_token:
        logger.warning("Telegram bot token not configured")
        return False

    db = await get_db()
    row = await db.execute("SELECT * FROM businesses WHERE id = ?", (business_id,))
    biz = await row.fetchone()
    if not biz:
        return False

    site_row = await db.execute(
        "SELECT demo_url FROM generated_sites WHERE business_id = ? AND version = 1 ORDER BY id DESC LIMIT 1",
        (business_id,),
    )
    site = await site_row.fetchone()
    demo_url = site["demo_url"] if site else ""

    template = _jinja_env.get_template("telegram_proposal.txt")
    text = template.render(
        business_name=biz["name"],
        demo_url=demo_url,
        category_text=_get_category_text(biz["category"]),
    )

    # Take screenshot for photo attachment
    screenshot_path = await capture_demo_screenshot(business_id)

    try:
        bot = Bot(token=settings.telegram_bot_token)

        if screenshot_path:
            # Send screenshot as photo with caption
            photo = FSInputFile(screenshot_path)
            await bot.send_photo(
                chat_id=chat_id,
                photo=photo,
                caption=text,
                parse_mode="Markdown",
            )
        else:
            # Fallback to text-only
            await bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")

        await bot.session.close()

        await db.execute(
            """INSERT INTO outreach_log (business_id, channel, message, status)
               VALUES (?, 'telegram', ?, 'sent')""",
            (business_id, text),
        )
        await db.commit()
        logger.info(f"Telegram message sent to {chat_id} for {biz['name']}")
        return True

    except Exception as e:
        logger.error(f"Failed to send Telegram message: {e}")
        return False


def create_bot() -> tuple[Bot, Dispatcher] | None:
    """Create and return bot + dispatcher for polling."""
    if not settings.telegram_bot_token:
        logger.warning("Telegram bot token not set, skipping bot")
        return None

    bot = Bot(token=settings.telegram_bot_token)
    dp = Dispatcher()
    dp.include_router(router)
    return bot, dp
