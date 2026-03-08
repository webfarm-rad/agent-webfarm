"""YooKassa payment integration."""
from __future__ import annotations

import logging
import uuid

from config import settings
from db.database import get_db

logger = logging.getLogger(__name__)


def _configure_yookassa():
    """Configure YooKassa SDK."""
    from yookassa import Configuration
    Configuration.account_id = settings.yookassa_shop_id
    Configuration.secret_key = settings.yookassa_secret_key


async def create_payment(business_id: int) -> dict | None:
    """
    Create a YooKassa payment for a business.

    Returns:
        {"payment_id": str, "confirmation_url": str} or None
    """
    _configure_yookassa()

    db = await get_db()
    row = await db.execute("SELECT * FROM businesses WHERE id = ?", (business_id,))
    biz = await row.fetchone()
    if not biz:
        logger.error(f"Business {business_id} not found")
        return None

    idempotency_key = str(uuid.uuid4())

    try:
        from yookassa import Payment as YKPayment
        payment = YKPayment.create(
            {
                "amount": {
                    "value": f"{settings.payment_amount:.2f}",
                    "currency": settings.payment_currency,
                },
                "confirmation": {
                    "type": "redirect",
                    "return_url": f"{settings.demo_base_url}/payment/success?business_id={business_id}",
                },
                "capture": True,
                "description": f"Сайт для {biz['name']}",
                "metadata": {
                    "business_id": str(business_id),
                },
            },
            idempotency_key,
        )

        # Save to DB
        await db.execute(
            """INSERT INTO payments (business_id, amount, yookassa_id, status)
               VALUES (?, ?, ?, 'pending')""",
            (business_id, settings.payment_amount, payment.id),
        )
        await db.commit()

        logger.info(f"Payment created for {biz['name']}: {payment.id}")

        return {
            "payment_id": payment.id,
            "confirmation_url": payment.confirmation.confirmation_url,
        }

    except Exception as e:
        logger.error(f"Failed to create payment: {e}")
        return None


async def handle_webhook(data: dict) -> bool:
    """
    Handle YooKassa webhook notification.

    Args:
        data: Webhook payload from YooKassa

    Returns:
        True if processed successfully.
    """
    event = data.get("event")
    payment_obj = data.get("object", {})
    payment_id = payment_obj.get("id")

    if not payment_id:
        logger.warning("Webhook missing payment id")
        return False

    db = await get_db()

    if event == "payment.succeeded":
        # Update payment status
        await db.execute(
            "UPDATE payments SET status = 'paid' WHERE yookassa_id = ?",
            (payment_id,),
        )

        # Get business_id from metadata or DB
        row = await db.execute(
            "SELECT business_id FROM payments WHERE yookassa_id = ?",
            (payment_id,),
        )
        payment_row = await row.fetchone()
        if not payment_row:
            logger.error(f"Payment {payment_id} not found in DB")
            return False

        business_id = payment_row["business_id"]

        # Update business status
        await db.execute(
            "UPDATE businesses SET status = 'paid' WHERE id = ?",
            (business_id,),
        )
        await db.commit()

        logger.info(f"Payment {payment_id} succeeded for business {business_id}")

        # Generate multipage site (version 2)
        from generator.site_generator import generate_multipage_site
        final_path = await generate_multipage_site(business_id)
        if final_path:
            await db.execute(
                "UPDATE businesses SET status = 'delivered' WHERE id = ?",
                (business_id,),
            )
            await db.commit()
            logger.info(f"Final site delivered for business {business_id}")

        return True

    elif event == "payment.canceled":
        await db.execute(
            "UPDATE payments SET status = 'refunded' WHERE yookassa_id = ?",
            (payment_id,),
        )
        await db.commit()
        logger.info(f"Payment {payment_id} canceled")
        return True

    logger.warning(f"Unhandled webhook event: {event}")
    return False
