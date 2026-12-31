"""Ingest the MIT jennica verse-to-Father citation index (no CCEL prose)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from theology_db.refs import VerseIndex, resolve_osis
from theology_db.textutil import clean_text

# jennica verse keys use USFM-like NT book codes (JUD = Jude).
JENNICA_BOOKS = {
    "1CO": "1CO",
    "1JN": "1JN",
    "1PE": "1PE",
    "1TH": "1TH",
    "1TI": "1TI",
    "2CO": "2CO",
    "2JN": "2JN",
    "2PE": "2PE",
    "2TH": "2TH",
    "2TI": "2TI",
    "3JN": "3JN",
    "ACT": "ACT",
    "COL": "COL",
    "EPH": "EPH",
    "GAL": "GAL",
    "HEB": "HEB",
    "JAS": "JAS",
    "JHN": "JHN",
    "JUD": "JUD",
    "LUK": "LUK",
    "MAT": "MAT",
    "MRK": "MRK",
    "PHM": "PHM",
    "PHP": "PHP",
    "REV": "REV",
    "ROM": "ROM",
    "TIT": "TIT",
}

AUTHOR_ID_MAP = {
    "CLT": "clement-of-rome",
    "CLE": "clement-of-rome",
    "IGN": "ignatius-of-antioch",
    "POL": "polycarp-of-smyrna",
    "JUS": "justin-martyr",
    "IRE": "irenaeus",
    "TER": "tertullian",
    "TET": "tertullian",
    "APO": None,  # Apostolic Constitutions / Didache volume grouping
}

VOLUME_RE = re.compile(r"schaff/(ANF-\d+)/", re.I)
KEY_RE = re.compile(r"^([A-Z0-9]+)-(\d+)-(\d+)$")


def parse_jennica_citations(
    authors_path: Path,
    aggregations_path: Path,
    index: VerseIndex,
) -> tuple[list[dict], list[dict], list[dict]]:
    data = json.loads(authors_path.read_text(encoding="utf-8"))
    id_to_author = data["id_to_author"]
    verses = data["verses"]
    citation_rows: list[dict] = []
    warnings: list[dict] = []
    sort_order = 0
    unresolved = 0
    for key in sorted(verses, key=_verse_sort_key):
        m = KEY_RE.match(key)
        if not m:
            warnings.append(
                {
                    "check_name": "unmapped_proof",
                    "severity": "warning",
                    "corpus": "jennica-anf-verse-index",
                    "ref": key,
                    "detail": "Citation key is not BOOK-CHAPTER-VERSE",
                }
            )
            continue
        book_tok, chap_s, verse_s = m.group(1), m.group(2), m.group(3)
        usfm = JENNICA_BOOKS.get(book_tok)
        if not usfm:
            warnings.append(
                {
                    "check_name": "unmapped_proof",
                    "severity": "warning",
                    "corpus": "jennica-anf-verse-index",
                    "ref": key,
                    "detail": f"Unknown jennica book prefix {book_tok}",
                }
            )
            continue
        osis_book = _osis(usfm)
        resolved = resolve_osis(f"{osis_book}.{int(chap_s)}.{int(verse_s)}", index)
        if not resolved.resolved:
            unresolved += 1
        authors_here = verses[key]
        for code in sorted(authors_here):
            locators = authors_here[code]
            name = id_to_author.get(code) or code
            author_id = AUTHOR_ID_MAP.get(code)
            for locator in locators:
                locator_c = clean_text(str(locator))
                if not locator_c:
                    continue
                vol_m = VOLUME_RE.search(locator_c)
                volume = vol_m.group(1) if vol_m else None
                sort_order += 1
                citation_rows.append(
                    {
                        "author_id": author_id,
                        "author_code": code,
                        "author_name": clean_text(str(name)) or code,
                        "anf_volume": volume,
                        "locator": locator_c,
                        "citation_printed": key,
                        "start_ref": resolved.start_ref,
                        "end_ref": resolved.end_ref,
                        "start_verse_id": resolved.start_verse_id,
                        "end_verse_id": resolved.end_verse_id,
                        "resolved": 1 if resolved.resolved else 0,
                        "sort_order": sort_order,
                    }
                )
    if unresolved:
        warnings.append(
            {
                "check_name": "unresolved_proof",
                "severity": "info",
                "corpus": "jennica-anf-verse-index",
                "ref": None,
                "detail": f"{unresolved} jennica verse keys did not resolve onto Scripture.verses",
            }
        )

    agg = json.loads(aggregations_path.read_text(encoding="utf-8"))
    stats: list[dict] = []
    for volume in sorted(agg):
        for item in agg[volume]:
            if not isinstance(item, list) or len(item) < 4:
                continue
            author_name, start_page, end_page, books = item[0], item[1], item[2], item[3]
            if not isinstance(books, dict):
                continue
            for book_name in sorted(books):
                n = books[book_name]
                stats.append(
                    {
                        "anf_volume": volume,
                        "author_name": clean_text(str(author_name)) or None,
                        "start_page": start_page if isinstance(start_page, int) else None,
                        "end_page": end_page if isinstance(end_page, int) else None,
                        "scripture_book": clean_text(str(book_name)) or None,
                        "citation_count": n if isinstance(n, int) else None,
                    }
                )
    return citation_rows, stats, warnings


def _verse_sort_key(key: str) -> tuple:
    m = KEY_RE.match(key)
    if not m:
        return (99, key, 0, 0)
    book, ch, vs = m.group(1), int(m.group(2)), int(m.group(3))
    order = list(JENNICA_BOOKS).index(book) if book in JENNICA_BOOKS else 98
    return (order, book, ch, vs)


_USFM_OSIS = {
    "MAT": "Matt",
    "MRK": "Mark",
    "LUK": "Luke",
    "JHN": "John",
    "ACT": "Acts",
    "ROM": "Rom",
    "1CO": "1Cor",
    "2CO": "2Cor",
    "GAL": "Gal",
    "EPH": "Eph",
    "PHP": "Phil",
    "COL": "Col",
    "1TH": "1Thess",
    "2TH": "2Thess",
    "1TI": "1Tim",
    "2TI": "2Tim",
    "TIT": "Titus",
    "PHM": "Phlm",
    "HEB": "Heb",
    "JAS": "Jas",
    "1PE": "1Pet",
    "2PE": "2Pet",
    "1JN": "1John",
    "2JN": "2John",
    "3JN": "3John",
    "JUD": "Jude",
    "REV": "Rev",
}


def _osis(usfm: str) -> str:
    return _USFM_OSIS.get(usfm, usfm)
