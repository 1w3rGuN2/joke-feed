#!/usr/bin/env python3
"""Генерує RSS-стрічку «Анекдот дня» з файлу jokes.txt.

Щодня обирається наступний анекдот зі списку (по колу).
У стрічку потрапляють анекдоти за останні DAYS днів.
Результат: docs/rss.xml
"""
import os
import re
from datetime import datetime, timedelta
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
JOKES_FILE = ROOT / "jokes.txt"
OUT_FILE = ROOT / "docs" / "rss.xml"

TZ = ZoneInfo("Europe/Kyiv")
DAYS = 7  # скільки останніх днів тримати в стрічці
SITE_URL = os.environ.get("SITE_URL", "https://example.github.io/joke-feed").rstrip("/")
CHANNEL_TITLE = "Анекдот дня"
CHANNEL_DESC = "Щодня новий анекдот"


def load_jokes():
    text = JOKES_FILE.read_text(encoding="utf-8")
    # анекдоти розділені рядком, що містить лише ---
    parts = re.split(r"^\s*---\s*$", text, flags=re.MULTILINE)
    jokes = [p.strip() for p in parts if p.strip()]
    if not jokes:
        raise SystemExit("jokes.txt порожній")
    return jokes


def one_line(s):
    return re.sub(r"\s*\n\s*", " — ", s.strip())


def build_item(day, joke):
    pub = datetime(day.year, day.month, day.day, 8, 0, tzinfo=TZ)
    text = one_line(joke)
    return (
        "    <item>\n"
        f"      <title>{escape(text)}</title>\n"
        f"      <link>{escape(SITE_URL)}/?d={day.isoformat()}</link>\n"
        f"      <guid isPermaLink=\"false\">joke-{day.isoformat()}</guid>\n"
        f"      <pubDate>{format_datetime(pub)}</pubDate>\n"
        f"      <description>{escape(text)}</description>\n"
        "    </item>\n"
    )


def main():
    jokes = load_jokes()
    today = datetime.now(TZ).date()

    items = []
    for i in range(DAYS):  # від сьогодні назад
        day = today - timedelta(days=i)
        joke = jokes[day.toordinal() % len(jokes)]
        items.append(build_item(day, joke))

    now = datetime.now(TZ)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        f"    <title>{escape(CHANNEL_TITLE)}</title>\n"
        f"    <link>{escape(SITE_URL)}/</link>\n"
        f"    <description>{escape(CHANNEL_DESC)}</description>\n"
        "    <language>uk</language>\n"
        f"    <lastBuildDate>{format_datetime(now)}</lastBuildDate>\n"
        + "".join(items)
        + "  </channel>\n"
        "</rss>\n"
    )

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(xml, encoding="utf-8")
    print(f"Записано {OUT_FILE} ({len(items)} записів, анекдотів у списку: {len(jokes)})")


if __name__ == "__main__":
    main()
