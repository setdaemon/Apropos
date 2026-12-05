#!/usr/bin/env python3
"""Insert a new essay as the newest chapter in apropos.html.

The article is a JSON file:

  {
    "id": "why-the-title-is-short-kebab",
    "title_en": "Why the English Title Reads Like This",
    "title_zh": "中文标题",
    "date": "2026-12-06",
    "paragraphs": [
      {"en": "First English paragraph.", "zh": "第一段中文。"}
    ],
    "pair_map": {
      "c3-p2-zh": [[[0], [0]], [[1, 2], [1]]]
    }
  }

pair_map is optional. Leave it out when English and Chinese sentence
counts already match; the page then pairs them in order. Supply it only
when a translation splits or joins a sentence, using the same shape as
the existing map in apropos.html. Keys are the Chinese region ids this
script assigns: title-zh-N and cN-pK-zh, where N is the new chapter
number.

This script only edits apropos.html. It does not change epoch.html or
index.html, and it does not rewrite existing chapters.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path


INSERT_COMMENT = (
    "      <!-- Newest chapter first. Insert later essays above the previous newest. -->\n"
)
NAV_OL_OPEN = '    <nav aria-label="Articles">\n      <ol>\n'
PAIRMAP_OPEN = "      var pairMap = {\n"


def die(message: str, code: int = 1) -> None:
    print(f"add-article: {message}", file=sys.stderr)
    raise SystemExit(code)


def integer_to_roman(n: int) -> str:
    if n < 1 or n > 3999:
        die(f"chapter number {n} is out of range")
    parts = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]
    out = []
    for value, numeral in parts:
        while n >= value:
            out.append(numeral)
            n -= value
    return "".join(out)


def roman_to_integer(text: str) -> int:
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    prev = 0
    for ch in text.upper():
        if ch not in values:
            die(f"not a roman numeral: {text}")
        value = values[ch]
        total += value
        if value > prev:
            total -= 2 * prev
        prev = value
    return total


def parse_iso_date(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        die(f"date must be YYYY-MM-DD, got {value!r}")


def format_display_date(d: date) -> str:
    return f"{d.day} {d.strftime('%B')} {d.year}"


def typograph_title(text: str) -> str:
    escaped = html.escape(text, quote=False)
    return escaped.replace(" × ", "&nbsp;×&nbsp;").replace(" ×", "&nbsp;×").replace("× ", "×&nbsp;")


def escape_text(text: str) -> str:
    return html.escape(text, quote=False)


def slug_ok(value: str) -> bool:
    return bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value))


def load_article(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"article file not found: {path}")
    except json.JSONDecodeError as exc:
        die(f"invalid JSON in {path}: {exc}")
    if not isinstance(data, dict):
        die("article JSON must be an object")
    for key in ("id", "title_en", "title_zh", "date", "paragraphs"):
        if key not in data:
            die(f"missing field: {key}")
    if not slug_ok(data["id"]):
        die("id must be a lowercase kebab-case slug, e.g. why-the-sky-is-blue")
    paragraphs = data["paragraphs"]
    if not isinstance(paragraphs, list) or not paragraphs:
        die("paragraphs must be a non-empty list")
    cleaned = []
    for i, item in enumerate(paragraphs, 1):
        if not isinstance(item, dict) or "en" not in item or "zh" not in item:
            die(f"paragraph {i} must have en and zh")
        en = item["en"].strip()
        zh = item["zh"].strip()
        if not en or not zh:
            die(f"paragraph {i} has empty en or zh")
        cleaned.append({"en": en, "zh": zh})
    data["paragraphs"] = cleaned
    data["date"] = parse_iso_date(str(data["date"]))
    data["title_en"] = str(data["title_en"]).strip()
    data["title_zh"] = str(data["title_zh"]).strip()
    if not data["title_en"] or not data["title_zh"]:
        die("title_en and title_zh must not be empty")
    pair_map = data.get("pair_map") or {}
    if not isinstance(pair_map, dict):
        die("pair_map must be an object if present")
    data["pair_map"] = pair_map
    return data


def current_chapter_count(page: str) -> int:
    numbers = re.findall(
        r'<p class="chapter__no">([IVXLCDM]+)</p>',
        page,
    )
    if not numbers:
        die("could not find any chapter numbers in apropos.html")
    return max(roman_to_integer(n) for n in numbers)


def build_graf(prefix: str, index: int, en: str, zh: str) -> str:
    zh_id = f"{prefix}-p{index}-zh"
    return (
        f'          <div class="graf">\n'
        f'            <p class="graf__en">{escape_text(en)}'
        f'<button type="button" class="zh-btn" data-zh-toggle aria-expanded="false" '
        f'aria-controls="{zh_id}">中文</button></p>\n'
        f'            <div class="zh" id="{zh_id}" role="region" lang="zh-Hans" aria-hidden="true">\n'
        f'              <div class="zh__inner">\n'
        f'                <p>{escape_text(zh)}</p>\n'
        f'              </div>\n'
        f'            </div>\n'
        f'          </div>\n'
    )


def build_chapter(article: dict, number: int) -> str:
    roman = integer_to_roman(number)
    chapter_id = article["id"]
    title_en = typograph_title(article["title_en"])
    title_zh = escape_text(article["title_zh"])
    iso = article["date"].isoformat()
    display = format_display_date(article["date"])
    title_zh_id = f"title-zh-{number}"
    prefix = f"c{number}"
    grafs = "\n".join(
        build_graf(prefix, i, p["en"], p["zh"])
        for i, p in enumerate(article["paragraphs"], 1)
    )
    return (
        f'      <article class="chapter" id="{html.escape(chapter_id, quote=True)}">\n'
        f'        <header class="chapter__head">\n'
        f'          <p class="chapter__no">{roman}</p>\n'
        f'          <h1 class="chapter__title">{title_en}'
        f'<button type="button" class="zh-btn" data-zh-toggle aria-expanded="false" '
        f'aria-controls="{title_zh_id}">中文</button></h1>\n'
        f'          <div class="zh" id="{title_zh_id}" role="region" lang="zh-Hans" aria-hidden="true">\n'
        f'            <div class="zh__inner">\n'
        f'              <p class="chapter__title-zh">{title_zh}</p>\n'
        f'            </div>\n'
        f'          </div>\n'
        f'          <p class="chapter__date"><time datetime="{iso}">{display}</time></p>\n'
        f'        </header>\n'
        f'\n'
        f'        <div class="body">\n'
        f'\n'
        f'{grafs}\n'
        f'        </div>\n'
        f'      </article>\n'
        f'\n'
    )


def build_nav_item(article: dict, number: int) -> str:
    roman = integer_to_roman(number)
    chapter_id = html.escape(article["id"], quote=True)
    title_en = typograph_title(article["title_en"])
    iso = article["date"].isoformat()
    display = format_display_date(article["date"])
    return (
        f'        <li>\n'
        f'          <a href="#{chapter_id}">\n'
        f'            <span class="nav__no">{roman}</span>\n'
        f'            <span class="nav__title">{title_en}</span>\n'
        f'            <time datetime="{iso}">{display}</time>\n'
        f'          </a>\n'
        f'        </li>\n'
    )


def encode_pair_map_value(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(", ", ": "))


def merge_pair_map(page: str, additions: dict) -> str:
    if not additions:
        return page
    if PAIRMAP_OPEN not in page:
        die("could not find pairMap in apropos.html")
    existing_block = re.search(
        r"      var pairMap = \{.*?\n      \};",
        page,
        flags=re.S,
    )
    if not existing_block:
        die("could not parse pairMap in apropos.html")
    for key in additions:
        pattern = r'"' + re.escape(key) + r'"\s*:'
        if re.search(pattern, existing_block.group(0)):
            die(f"pair_map key already exists: {key}")
    lines = []
    for key, value in additions.items():
        lines.append(f'        "{key}": {encode_pair_map_value(value)},')
    insertion = "\n".join(lines) + "\n"
    # Place new keys first, like newest chapter first, just after the opening brace.
    return page.replace(PAIRMAP_OPEN, PAIRMAP_OPEN + insertion, 1)


def insert_chapter(page: str, article: dict, number: int) -> str:
    chapter_id = article["id"]
    if re.search(rf'id="{re.escape(chapter_id)}"', page):
        die(f"chapter id already exists: {chapter_id}")
    if INSERT_COMMENT not in page:
        die("could not find the newest-chapter insertion comment in apropos.html")
    if NAV_OL_OPEN not in page:
        die("could not find the contents list in apropos.html")
    chapter = build_chapter(article, number)
    nav_item = build_nav_item(article, number)
    page = page.replace(INSERT_COMMENT, INSERT_COMMENT + chapter, 1)
    page = page.replace(NAV_OL_OPEN, NAV_OL_OPEN + nav_item, 1)
    remapped = {}
    prefix = f"c{number}"
    for key, value in article["pair_map"].items():
        remapped[key] = value
    allowed_ids = {f"title-zh-{number}"} | {
        f"{prefix}-p{i}-zh" for i in range(1, len(article["paragraphs"]) + 1)
    }
    unknown = set(remapped) - allowed_ids
    if unknown:
        die("pair_map has ids that do not belong to this chapter: " + ", ".join(sorted(unknown)))
    page = merge_pair_map(page, remapped)
    return page


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Insert a new essay at the top of apropos.html."
    )
    parser.add_argument("article", type=Path, help="path to the article JSON file")
    parser.add_argument(
        "--html",
        type=Path,
        default=None,
        help="path to apropos.html (default: <repo>/apropos.html)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="write nothing; print the commit message and new chapter id",
    )
    parser.add_argument(
        "--print-message",
        action="store_true",
        help="print the git commit message to stdout",
    )
    args = parser.parse_args(argv)

    article = load_article(args.article)
    html_path = args.html
    if html_path is None:
        html_path = Path(__file__).resolve().parent.parent / "apropos.html"
    if not html_path.is_file():
        die(f"apropos.html not found: {html_path}")

    page = html_path.read_text(encoding="utf-8")
    number = current_chapter_count(page) + 1
    updated = insert_chapter(page, article, number)
    roman = integer_to_roman(number)
    message = f"Add chapter {roman}: {article['title_en']}"

    if args.print_message or args.dry_run:
        print(message)
        print(f"id={article['id']}")
        print(f"number={number}")
        print(f"prefix=c{number}")
    if args.dry_run:
        return 0

    tmp = html_path.with_name(html_path.name + ".tmp")
    tmp.write_text(updated, encoding="utf-8")
    tmp.replace(html_path)
    print(f"updated {html_path} with chapter {roman} ({article['id']})")
    if not args.print_message:
        print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
