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
INDEX_FILE = ROOT / "docs" / "index.html"

TZ = ZoneInfo("Europe/Kyiv")
WORKDAYS = 1  # скільки останніх робочих днів (пн-пт) тримати в стрічці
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
    return re.sub(r"\s*\n\s*", " ", s.strip())


def build_item(day, joke):
    pub = datetime(day.year, day.month, day.day, 8, 0, tzinfo=TZ)
    text = one_line(joke)
    return (
        "    <item>\n"
        f"      <title>{escape(text)}</title>\n"
        f"      <link>{escape(SITE_URL)}/</link>\n"
        f"      <guid isPermaLink=\"false\">joke-{day.isoformat()}</guid>\n"
        f"      <pubDate>{format_datetime(pub)}</pubDate>\n"
        "    </item>\n"
    )


def build_index(joke, day):
    body = "<br>".join(escape(line) for line in joke.splitlines())
    return (
        '<!DOCTYPE html>\n<html lang="uk">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{escape(CHANNEL_TITLE)}</title>\n"
        "<style>body{font-family:Arial,sans-serif;max-width:640px;margin:60px auto;padding:0 16px;"
        "color:#222;line-height:1.5}h1{font-size:22px}p{font-size:20px}small{color:#777}</style>\n"
        "</head>\n<body>\n"
        f"<h1>{escape(CHANNEL_TITLE)}</h1>\n<p>{body}</p>\n"
        f"<small>{day.strftime('%d.%m.%Y')}</small>\n</body>\n</html>\n"
    )


def main():
    jokes = load_jokes()
    today = datetime.now(TZ).date()

    # останні WORKDAYS робочих днів (пн-пт), від найновішого; вихідні пропускаємо
    days = []
    day = today
    while len(days) < WORKDAYS:
        if day.weekday() < 5:
            days.append(day)
        day -= timedelta(days=1)

    items = [build_item(d, jokes[d.toordinal() % len(jokes)]) for d in days]
    latest = days[0]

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
    INDEX_FILE.write_text(build_index(jokes[latest.toordinal() % len(jokes)], latest), encoding="utf-8")
    print(f"Записано {OUT_FILE} ({len(items)} записів, анекдотів у списку: {len(jokes)})")


if __name__ == "__main__":
    main()
