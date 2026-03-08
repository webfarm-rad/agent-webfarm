"""Dashboard API routes."""
from __future__ import annotations

import io
import os
import zipfile
from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse

from config import settings
from db.database import get_db
from pipeline.runner import pipeline

router = APIRouter(prefix="/api")


@router.get("/stats")
async def get_stats():
    """Overall pipeline statistics."""
    db = await get_db()

    total = await db.execute("SELECT COUNT(*) as cnt FROM businesses")
    total_count = (await total.fetchone())["cnt"]

    by_status = await db.execute(
        "SELECT status, COUNT(*) as cnt FROM businesses GROUP BY status"
    )
    status_counts = {row["status"]: row["cnt"] for row in await by_status.fetchall()}

    sites = await db.execute("SELECT COUNT(*) as cnt FROM generated_sites")
    sites_count = (await sites.fetchone())["cnt"]

    emails = await db.execute(
        "SELECT COUNT(*) as cnt FROM outreach_log WHERE channel = 'email'"
    )
    emails_count = (await emails.fetchone())["cnt"]

    payments = await db.execute(
        "SELECT COUNT(*) as cnt, COALESCE(SUM(amount), 0) as total FROM payments WHERE status = 'paid'"
    )
    payment_row = await payments.fetchone()

    return {
        "total_businesses": total_count,
        "by_status": status_counts,
        "sites_generated": sites_count,
        "emails_sent": emails_count,
        "payments_received": payment_row["cnt"],
        "revenue": payment_row["total"],
    }


@router.get("/businesses")
async def list_businesses(status: Optional[str] = None, limit: int = 50, offset: int = 0):
    """List businesses with optional status filter."""
    db = await get_db()

    if status:
        rows = await db.execute(
            "SELECT * FROM businesses WHERE status = ? ORDER BY id DESC LIMIT ? OFFSET ?",
            (status, limit, offset),
        )
    else:
        rows = await db.execute(
            "SELECT * FROM businesses ORDER BY id DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )

    businesses = [dict(row) for row in await rows.fetchall()]
    return {"businesses": businesses, "count": len(businesses)}


@router.get("/businesses/{business_id}")
async def get_business(business_id: int):
    """Get business details."""
    db = await get_db()
    row = await db.execute("SELECT * FROM businesses WHERE id = ?", (business_id,))
    biz = await row.fetchone()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")

    # Get generated sites
    sites_rows = await db.execute(
        "SELECT * FROM generated_sites WHERE business_id = ? ORDER BY version",
        (business_id,),
    )
    sites = [dict(row) for row in await sites_rows.fetchall()]

    # Get outreach log
    outreach_rows = await db.execute(
        "SELECT * FROM outreach_log WHERE business_id = ? ORDER BY sent_at DESC",
        (business_id,),
    )
    outreach = [dict(row) for row in await outreach_rows.fetchall()]

    # Get payments
    payment_rows = await db.execute(
        "SELECT * FROM payments WHERE business_id = ? ORDER BY created_at DESC",
        (business_id,),
    )
    payments = [dict(row) for row in await payment_rows.fetchall()]

    return {
        "business": dict(biz),
        "sites": sites,
        "outreach": outreach,
        "payments": payments,
    }


@router.post("/pipeline/start")
async def start_pipeline(request: Request):
    """Start the pipeline."""
    body = await request.json()
    queries = body.get("queries", ["кафе Москва"])
    limit = body.get("limit", settings.scraper_limit)

    if pipeline.status.running:
        raise HTTPException(status_code=409, detail="Pipeline is already running")

    pipeline.start(queries, limit)
    return {"status": "started", "queries": queries, "limit": limit}


@router.post("/pipeline/stop")
async def stop_pipeline():
    """Stop the running pipeline."""
    pipeline.stop()
    return {"status": "stopped"}


@router.get("/pipeline/status")
async def pipeline_status():
    """Get current pipeline status."""
    return pipeline.status.to_dict()


@router.get("/sites/{business_id}/preview")
async def preview_site(business_id: int):
    """Preview a generated demo site."""
    db = await get_db()
    row = await db.execute(
        "SELECT html_path FROM generated_sites WHERE business_id = ? ORDER BY version DESC LIMIT 1",
        (business_id,),
    )
    site = await row.fetchone()
    if not site or not site["html_path"]:
        raise HTTPException(status_code=404, detail="Site not found")

    return FileResponse(site["html_path"], media_type="text/html")


@router.get("/sites/{site_id}/pages")
async def list_site_pages(site_id: int):
    """List all pages for a generated site."""
    db = await get_db()
    row = await db.execute("SELECT * FROM generated_sites WHERE id = ?", (site_id,))
    site = await row.fetchone()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    pages_rows = await db.execute(
        "SELECT * FROM site_pages WHERE site_id = ? ORDER BY id", (site_id,)
    )
    pages = [dict(r) for r in await pages_rows.fetchall()]

    return {
        "site": dict(site),
        "pages": pages,
    }


@router.get("/sites/{site_id}/download")
async def download_site(site_id: int):
    """Download the full site as a ZIP archive."""
    db = await get_db()
    row = await db.execute("SELECT * FROM generated_sites WHERE id = ?", (site_id,))
    site = await row.fetchone()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    site_dir = site["html_path"]
    if not site_dir or not os.path.isdir(site_dir):
        raise HTTPException(status_code=404, detail="Site files not found on disk")

    # Build ZIP in memory
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _dirs, files in os.walk(site_dir):
            for fname in files:
                full_path = os.path.join(root, fname)
                arcname = os.path.relpath(full_path, site_dir)
                zf.write(full_path, arcname)
    buf.seek(0)

    business_id = site["business_id"]
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="site_{business_id}.zip"'
        },
    )


@router.post("/sites/generate-multipage/{business_id}")
async def generate_multipage(business_id: int):
    """Manually trigger multipage site generation for a business."""
    db = await get_db()
    row = await db.execute("SELECT * FROM businesses WHERE id = ?", (business_id,))
    biz = await row.fetchone()
    if not biz:
        raise HTTPException(status_code=404, detail="Business not found")

    # Check if already generating
    existing = await db.execute(
        "SELECT id, generation_status FROM generated_sites WHERE business_id = ? AND site_type = 'multi' AND generation_status = 'generating'",
        (business_id,),
    )
    if await existing.fetchone():
        raise HTTPException(status_code=409, detail="Multipage site is already being generated")

    from generator.site_generator import generate_multipage_site
    result = await generate_multipage_site(business_id)
    if not result:
        raise HTTPException(status_code=500, detail="Site generation failed")

    await db.execute(
        "UPDATE businesses SET status = 'delivered' WHERE id = ?",
        (business_id,),
    )
    await db.commit()

    return {"status": "ok", "site_dir": result, "business_id": business_id}


@router.post("/payments/create/{business_id}")
async def create_business_payment(business_id: int):
    """Create a payment link for a business."""
    from payments.yookassa import create_payment
    result = await create_payment(business_id)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create payment")
    return result


@router.post("/payments/webhook")
async def payment_webhook(request: Request):
    """Handle YooKassa webhook."""
    from payments.yookassa import handle_webhook
    data = await request.json()
    success = await handle_webhook(data)
    if not success:
        raise HTTPException(status_code=400, detail="Webhook processing failed")
    return {"status": "ok"}
