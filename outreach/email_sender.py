"""Email outreach sender."""
from __future__ import annotations

import asyncio
import logging
import random
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib
from jinja2 import Environment, FileSystemLoader

from config import settings
from db.database import get_db
from outreach.screenshot import capture_demo_screenshot

logger = logging.getLogger(__name__)

_jinja_env = Environment(
    loader=FileSystemLoader("outreach/templates"),
    autoescape=True,
)

# Map Yandex categories to human-readable accusative-case text
_CATEGORY_TEXT = {
    "ремонт": "мастерских и сервисов",
    "обувь": "обувных мастерских",
    "авто": "автосервисов",
    "салон": "салонов красоты",
    "парикмахер": "парикмахерских и салонов",
    "стоматолог": "стоматологий и клиник",
    "клиник": "медицинских клиник",
    "ресторан": "ресторанов и кафе",
    "кафе": "кафе и ресторанов",
    "фитнес": "фитнес-клубов",
    "спорт": "спортивных клубов",
    "магазин": "магазинов",
    "юрид": "юридических компаний",
    "бухгалтер": "бухгалтерских компаний",
}


def _get_category_text(category: str) -> str:
    """Convert Yandex category to human-readable text for templates."""
    cat_lower = (category or "").lower()
    for keyword, text in _CATEGORY_TEXT.items():
        if keyword in cat_lower:
            return text
    return "малого бизнеса"


async def send_proposal_email(business_id: int) -> bool:
    """
    Send a proposal email to a business with embedded demo screenshot.

    Returns True if sent successfully.
    """
    db = await get_db()
    row = await db.execute("SELECT * FROM businesses WHERE id = ?", (business_id,))
    biz = await row.fetchone()
    if not biz:
        logger.error(f"Business {business_id} not found")
        return False

    if not biz["email"]:
        logger.warning(f"No email for business {biz['name']}")
        return False

    # Get demo URL
    site_row = await db.execute(
        "SELECT demo_url FROM generated_sites WHERE business_id = ? AND version = 1 ORDER BY id DESC LIMIT 1",
        (business_id,),
    )
    site = await site_row.fetchone()
    demo_url = site["demo_url"] if site else ""

    # Take screenshot of the demo
    screenshot_path = await capture_demo_screenshot(business_id)

    # Render template
    template = _jinja_env.get_template("email_proposal.html")
    html_body = template.render(
        business_name=biz["name"],
        has_website=bool(biz["website"]),
        has_screenshot=screenshot_path is not None,
        demo_url=demo_url,
        address=biz["address"],
        category_text=_get_category_text(biz["category"]),
        sender_name="Алексей",  # TODO: move to config
    )

    subject = f"Сайт для {biz['name']} — демо готов"

    # Build email
    msg = MIMEMultipart("related")
    msg["From"] = settings.email_from
    msg["To"] = biz["email"]
    msg["Subject"] = subject

    # HTML part
    html_part = MIMEMultipart("alternative")
    html_part.attach(MIMEText(html_body, "html", "utf-8"))
    msg.attach(html_part)

    # Embed screenshot as inline image
    if screenshot_path:
        try:
            with open(screenshot_path, "rb") as f:
                img = MIMEImage(f.read(), _subtype="png")
            img.add_header("Content-ID", "<demo_screenshot>")
            img.add_header("Content-Disposition", "inline", filename="demo.png")
            msg.attach(img)
        except Exception as e:
            logger.warning(f"Could not attach screenshot: {e}")

    try:
        await aiosmtplib.send(
            msg,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_user,
            password=settings.smtp_password,
            use_tls=False,
            start_tls=True,
        )
        logger.info(f"Email sent to {biz['email']} ({biz['name']})")

        # Log outreach
        await db.execute(
            """INSERT INTO outreach_log (business_id, channel, message, status)
               VALUES (?, 'email', ?, 'sent')""",
            (business_id, subject),
        )
        await db.commit()
        return True

    except Exception as e:
        logger.error(f"Failed to send email to {biz['email']}: {e}")
        return False


async def send_outreach_emails():
    """Send proposal emails to all businesses with generated sites."""
    db = await get_db()
    rows = await db.execute(
        "SELECT id, name, email FROM businesses WHERE status = 'site_generated' AND email != ''"
    )
    businesses = await rows.fetchall()

    logger.info(f"Sending emails to {len(businesses)} businesses")

    for biz in businesses:
        success = await send_proposal_email(biz["id"])
        if success:
            await db.execute(
                "UPDATE businesses SET status = 'contacted' WHERE id = ?",
                (biz["id"],),
            )
            await db.commit()

        # Anti-spam delay
        delay = random.uniform(
            settings.outreach_delay_min * 60,
            settings.outreach_delay_max * 60,
        )
        logger.info(f"Waiting {delay / 60:.1f} minutes before next email...")
        await asyncio.sleep(delay)
