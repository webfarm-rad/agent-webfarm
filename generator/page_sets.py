"""Page set definitions per business category."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class PageSpec:
    """Specification for a single page to generate."""
    filename: str
    title_ru: str
    page_type: str
    content_guide: str  # brief instruction for Claude on what to put on this page


# Common pages every business gets
COMMON_PAGES: list[PageSpec] = [
    PageSpec(
        filename="index.html",
        title_ru="Главная",
        page_type="home",
        content_guide=(
            "Hero-секция с названием, слоганом и CTA-кнопкой. "
            "Краткий блок преимуществ (3-4 карточки). "
            "Секция «Почему мы» с ключевыми фактами. "
            "Блок с отзывами (2-3 placeholder). "
            "CTA-блок перед футером."
        ),
    ),
    PageSpec(
        filename="about.html",
        title_ru="О нас",
        page_type="about",
        content_guide=(
            "История компании / мастера. "
            "Миссия и ценности. "
            "Команда (placeholder-карточки сотрудников). "
            "Фотогалерея рабочего процесса (placeholder-изображения)."
        ),
    ),
    PageSpec(
        filename="contacts.html",
        title_ru="Контакты",
        page_type="contacts",
        content_guide=(
            "Адрес, телефон, email, график работы. "
            "Встроенная Яндекс.Карта с адресом бизнеса. "
            "Контактная форма (имя, телефон, сообщение — только фронтенд). "
            "Ссылки на соцсети (placeholder)."
        ),
    ),
]

# Category-specific extra pages
CATEGORY_PAGES: dict[str, list[PageSpec]] = {
    "restaurant": [
        PageSpec(
            filename="menu.html",
            title_ru="Меню",
            page_type="menu",
            content_guide=(
                "Категории блюд (завтраки, салаты, основные, десерты, напитки). "
                "Каждая категория — карточки с названием, описанием и ценой (placeholder). "
                "Фильтрация по категориям."
            ),
        ),
        PageSpec(
            filename="events.html",
            title_ru="Мероприятия",
            page_type="events",
            content_guide=(
                "Банкеты, корпоративы, дни рождения. "
                "Описание залов и вместимости. "
                "Форма бронирования (фронтенд)."
            ),
        ),
    ],
    "beauty": [
        PageSpec(
            filename="services.html",
            title_ru="Услуги и цены",
            page_type="services",
            content_guide=(
                "Категории услуг: стрижки, окрашивание, маникюр, косметология и т.д. "
                "Таблица/карточки с названием услуги, описанием, ценой. "
                "CTA-кнопка «Записаться»."
            ),
        ),
        PageSpec(
            filename="portfolio.html",
            title_ru="Портфолио",
            page_type="portfolio",
            content_guide=(
                "Галерея работ (placeholder-изображения в сетке). "
                "Фильтрация по категориям (стрижки, окрашивание и т.д.). "
                "До/после секция."
            ),
        ),
    ],
    "auto_service": [
        PageSpec(
            filename="services.html",
            title_ru="Услуги",
            page_type="services",
            content_guide=(
                "Категории: диагностика, ремонт двигателя, ходовая, электрика, кузовной ремонт, ТО. "
                "Карточки услуг с описанием и ориентировочной ценой. "
                "CTA-кнопка «Записаться на сервис»."
            ),
        ),
        PageSpec(
            filename="works.html",
            title_ru="Наши работы",
            page_type="portfolio",
            content_guide=(
                "Примеры выполненных работ (placeholder-карточки). "
                "Каждая карточка: фото, описание проблемы, что сделано."
            ),
        ),
    ],
    "dental": [
        PageSpec(
            filename="services.html",
            title_ru="Услуги",
            page_type="services",
            content_guide=(
                "Категории: терапия, хирургия, ортодонтия, имплантация, отбеливание, детская стоматология. "
                "Карточки с описанием и ценами."
            ),
        ),
        PageSpec(
            filename="doctors.html",
            title_ru="Врачи",
            page_type="team",
            content_guide=(
                "Карточки врачей: фото (placeholder), ФИО, специализация, стаж, образование. "
                "Возможность записаться к конкретному врачу."
            ),
        ),
    ],
    "fitness": [
        PageSpec(
            filename="programs.html",
            title_ru="Программы",
            page_type="programs",
            content_guide=(
                "Тренажёрный зал, групповые занятия, йога, бассейн, персональные тренировки. "
                "Расписание занятий (placeholder-таблица)."
            ),
        ),
        PageSpec(
            filename="pricing.html",
            title_ru="Абонементы",
            page_type="pricing",
            content_guide=(
                "Тарифные карточки: разовое, месячное, годовое. "
                "Сравнение что входит. "
                "CTA-кнопка «Купить абонемент»."
            ),
        ),
    ],
    "repair": [
        PageSpec(
            filename="services.html",
            title_ru="Услуги и цены",
            page_type="services",
            content_guide=(
                "Список услуг с ценами в формате таблицы или карточек. "
                "Группировка по категориям."
            ),
        ),
        PageSpec(
            filename="works.html",
            title_ru="Наши работы",
            page_type="portfolio",
            content_guide=(
                "Примеры работ с фото до/после (placeholder). "
                "Описание выполненных заказов."
            ),
        ),
    ],
    "default": [
        PageSpec(
            filename="services.html",
            title_ru="Услуги и цены",
            page_type="services",
            content_guide=(
                "Список услуг с описанием и ценами. "
                "Карточки или таблица. "
                "CTA-кнопка «Заказать»."
            ),
        ),
    ],
}

# Mapping from Russian Yandex Maps category substrings to our keys
_CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "restaurant": [
        "ресторан", "кафе", "бар", "пиццерия", "суши", "столовая",
        "бистро", "кофейня", "пекарня", "кондитерская", "фастфуд",
        "шашлычная", "чайхана", "пельменная", "блинная",
    ],
    "beauty": [
        "салон красоты", "парикмахерская", "барбершоп", "маникюр",
        "педикюр", "косметолог", "спа", "визаж", "наращивание",
        "эпиляция", "солярий", "бровист",
    ],
    "auto_service": [
        "автосервис", "автомастерская", "шиномонтаж", "автомойка",
        "сто ", "авторемонт", "кузовной", "автоэлектрик",
        "техобслуживание", "авторемонт",
    ],
    "dental": [
        "стоматолог", "стоматология", "зубной", "дентал",
        "ортодонт", "имплант",
    ],
    "fitness": [
        "фитнес", "тренажёрный", "тренажерный", "спортзал",
        "спортивный клуб", "йога", "пилатес", "бассейн",
        "единоборств",
    ],
    "repair": [
        "ремонт", "мастерская", "ателье", "починка",
        "реставрация", "сервисный центр", "ремонт обуви",
        "ремонт одежды", "ремонт техники", "ремонт телефонов",
    ],
}


def _match_category(yandex_category: str) -> str:
    """Match a Yandex Maps category string to one of our keys using fuzzy keyword matching."""
    cat_lower = yandex_category.lower().strip()
    for key, keywords in _CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in cat_lower:
                return key
    return "default"


def get_pages_for_category(yandex_category: str) -> list[PageSpec]:
    """Return full list of pages (common + category-specific) for a business category.

    Args:
        yandex_category: Raw category string from Yandex Maps (Russian).

    Returns:
        Ordered list of PageSpec objects to generate.
    """
    key = _match_category(yandex_category)
    extra = CATEGORY_PAGES.get(key, CATEGORY_PAGES["default"])
    return COMMON_PAGES + extra


def get_reference_images(yandex_category: str, refs_dir: str) -> list[str]:
    """Find reference screenshot files for the matched category.

    Reference images are organized in refs_dir as either:
    - refs/{category_key}/*.png  (subfolder per category)
    - refs/*.png                 (fallback: use all images in root)

    Args:
        yandex_category: Raw category string from Yandex Maps.
        refs_dir: Path to the references directory.

    Returns:
        List of absolute paths to PNG/JPG reference images.
    """
    if not os.path.isdir(refs_dir):
        return []

    key = _match_category(yandex_category)

    # Try category subfolder first
    cat_dir = os.path.join(refs_dir, key)
    if os.path.isdir(cat_dir):
        search_dir = cat_dir
    else:
        # Fall back to root refs dir (all images are general references)
        search_dir = refs_dir

    images = []
    for fname in sorted(os.listdir(search_dir)):
        if fname.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            images.append(os.path.join(search_dir, fname))

    return images
