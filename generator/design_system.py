"""Design system generation: CSS and shared JS via Claude API."""
from __future__ import annotations

import base64
import logging
import os

import anthropic

from config import settings
from generator.page_sets import PageSpec, get_reference_images
from generator.prompts import DESIGN_SYSTEM_PROMPT, SHARED_JS_PROMPT

logger = logging.getLogger(__name__)

# Max reference images to send (to control token usage)
_MAX_REF_IMAGES = 3


def _load_image_as_base64(path: str) -> tuple[str, str] | None:
    """Load an image file and return (base64_data, media_type) or None."""
    ext = os.path.splitext(path)[1].lower()
    media_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }
    media_type = media_map.get(ext)
    if not media_type:
        return None
    try:
        with open(path, "rb") as f:
            data = base64.standard_b64encode(f.read()).decode("ascii")
        return data, media_type
    except Exception as e:
        logger.warning(f"Failed to load reference image {path}: {e}")
        return None


def _clean_code_block(text: str) -> str:
    """Remove markdown code block wrappers if present."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        # Remove first line (```css / ```js / ```) and last ``` line
        end = -1 if lines[-1].strip() == "```" else len(lines)
        text = "\n".join(lines[1:end])
    return text


async def generate_design_system(
    client: anthropic.AsyncAnthropic,
    business: dict,
    pages: list[PageSpec],
    description: str,
) -> tuple[str, int]:
    """Generate the CSS design system (Phase 1).

    Loads reference screenshots from refs/ for the business category
    and sends them to Claude as visual inspiration alongside the prompt.

    Args:
        client: Anthropic client.
        business: Business dict with name, category, etc.
        pages: List of PageSpec for this site.
        description: Generated business description.

    Returns:
        Tuple of (css_content, tokens_used).
    """
    pages_list = "\n".join(f"- {p.title_ru} ({p.filename})" for p in pages)

    prompt_text = DESIGN_SYSTEM_PROMPT.format(
        name=business["name"],
        category=business["category"],
        description=description,
        pages_list=pages_list,
    )

    # Build multimodal content: reference images + text prompt
    content: list[dict] = []

    ref_paths = get_reference_images(business.get("category", ""), settings.refs_dir)
    ref_paths = ref_paths[:_MAX_REF_IMAGES]

    for path in ref_paths:
        result = _load_image_as_base64(path)
        if result:
            data, media_type = result
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": data,
                },
            })
            logger.info(f"  Reference image loaded: {os.path.basename(path)}")

    if not content:
        logger.info("  No reference images found, generating without visual refs")

    content.append({"type": "text", "text": prompt_text})

    try:
        response = await client.messages.create(
            model=settings.claude_model,
            max_tokens=6000,
            messages=[{"role": "user", "content": content}],
        )
        css = _clean_code_block(response.content[0].text)
        tokens = response.usage.input_tokens + response.usage.output_tokens
        logger.info(f"Design system generated ({tokens} tokens, {len(ref_paths)} refs)")
        return css, tokens

    except Exception as e:
        logger.error(f"Design system generation failed: {e}")
        raise


async def generate_shared_js(
    client: anthropic.AsyncAnthropic,
) -> tuple[str, int]:
    """Generate shared JavaScript (Phase 2).

    Returns:
        Tuple of (js_content, tokens_used).
    """
    try:
        response = await client.messages.create(
            model=settings.claude_model,
            max_tokens=3000,
            messages=[{"role": "user", "content": SHARED_JS_PROMPT}],
        )
        js = _clean_code_block(response.content[0].text)
        tokens = response.usage.input_tokens + response.usage.output_tokens
        logger.info(f"Shared JS generated ({tokens} tokens)")
        return js, tokens

    except Exception as e:
        logger.error(f"Shared JS generation failed: {e}")
        raise
