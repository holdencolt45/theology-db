"""Parse HelloAO Gill JSON and CrossWire SWORD commentary modules. No generated commentary."""

from __future__ import annotations

import json
from pathlib import Path

from theology_db.canon import CANON_CODES
from theology_db.parse_sword import osis_to_text, parse_sword_zip
from theology_db.refs import VerseIndex, resolve_usfm_range
from theology_db.textutil import clean_text

__all__ = ["parse_gill", "parse_sword_zip", "osis_to_text"]


def _join_content(content) -> str | None:
    parts: list[str] = []
    if content is None:
        return None
    if isinstance(content, str):
        return clean_text(content)
    if isinstance(content, list):
        for item in content:
            if isinstance(item, str):
                t = clean_text(item)
                if t:
                    parts.append(t)
            elif isinstance(item, dict):
                t = clean_text(item.get("text") or item.get("content"))
                if t:
                    parts.append(t)
    return clean_text("\n".join(parts)) if parts else None


def parse_gill(path: Path, index: VerseIndex, lean: bool) -> tuple[list[dict], list[dict], set[str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows: list[dict] = []
    warnings: list[dict] = []
    books_seen: set[str] = set()
    sort_order = 0
    for book in data.get("books") or []:
        book_id = book.get("id")
        if book_id not in CANON_CODES:
            warnings.append(
                {
                    "check_name": "non_canon_book",
                    "severity": "warning",
                    "corpus": "gill",
                    "ref": book_id,
                    "detail": f"Skipped non-canon book {book_id}",
                }
            )
            continue
        books_seen.add(book_id)
        intro = clean_text(book.get("introduction"))
        if intro:
            resolved = resolve_usfm_range(book_id, index)
            sort_order += 1
            rows.append(
                _comment_row(
                    "book",
                    book_id,
                    resolved,
                    None,
                    intro,
                    sort_order,
                    lean,
                )
            )
        for chapter_wrap in book.get("chapters") or []:
            chapter = chapter_wrap.get("chapter") or chapter_wrap
            ch_num = chapter.get("number")
            intro_ch = clean_text(chapter.get("introduction") or chapter_wrap.get("introduction"))
            if intro_ch and ch_num:
                resolved = resolve_usfm_range(f"{book_id}.{ch_num}", index)
                sort_order += 1
                rows.append(_comment_row("chapter", f"{book_id}.{ch_num}", resolved, None, intro_ch, sort_order, lean))
            content = chapter.get("content") or []
            verse_items = [c for c in content if isinstance(c, dict) and c.get("type") == "verse"]
            for i, item in enumerate(verse_items):
                verse = item.get("number")
                text = _join_content(item.get("content"))
                if not text or not verse or not ch_num:
                    if not text:
                        warnings.append(
                            {
                                "check_name": "empty_source_row",
                                "severity": "info",
                                "corpus": "gill",
                                "ref": f"{book_id}.{ch_num}.{verse}" if verse and ch_num else book_id,
                                "detail": "Omitted empty Gill commentary row",
                            }
                        )
                    continue
                start_label = f"{book_id}.{ch_num}.{verse}"
                end_verse = verse
                if i + 1 < len(verse_items):
                    nxt = verse_items[i + 1].get("number")
                    if isinstance(nxt, int) and nxt > verse:
                        rows_ch = index.chapter_verses.get((book_id, ch_num), [])
                        prev_v = None
                        for v, _vid, _ref in rows_ch:
                            if v >= nxt:
                                break
                            if v >= verse:
                                prev_v = v
                        if prev_v:
                            end_verse = prev_v
                label = start_label if end_verse == verse else f"{book_id}.{ch_num}.{verse}-{end_verse}"
                resolved = resolve_usfm_range(label, index)
                if not resolved.resolved:
                    warnings.append(
                        {
                            "check_name": "unresolved_commentary_ref",
                            "severity": "warning",
                            "corpus": "gill",
                            "ref": start_label,
                            "detail": resolved.detail or "unresolved",
                        }
                    )
                sort_order += 1
                rows.append(_comment_row("verse", label, resolved, None, text, sort_order, lean))
    return rows, warnings, books_seen


def _excerpt(text: str, limit: int = 800) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    sp = cut.rfind(" ")
    if sp >= 400:
        cut = cut[:sp]
    return cut.rstrip() + "…"


def _comment_row(kind, range_label, resolved, heading, text, sort_order, lean) -> dict:
    body = _excerpt(text) if lean else text
    return {
        "unit_kind": kind,
        "range_label": range_label,
        "start_ref": resolved.start_ref,
        "end_ref": resolved.end_ref,
        "start_verse_id": resolved.start_verse_id,
        "end_verse_id": resolved.end_verse_id,
        "heading": heading,
        "text": body,
        "sort_order": sort_order,
        "resolved": resolved.resolved,
    }
