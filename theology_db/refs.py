"""Parse OSIS and USFM citations onto Scripture.db verse keys."""

from __future__ import annotations

import re
from dataclasses import dataclass

from theology_db.canon import OSIS_TO_USFM, USFM_ORDER, format_ref, verse_id

OSIS_POINT = re.compile(
    r"^(?P<book>[1-3]?[A-Za-z]+)\.(?P<chapter>\d+)(?:\.(?P<verse>\d+))?$"
)
USFM_RANGE = re.compile(
    r"^(?P<book>[1-3A-Z]{2,3})"
    r"(?:\.(?P<chapter>\d+)"
    r"(?:\.(?P<verse>\d+)"
    r"(?:-(?:(?P<end_chapter>\d+)\.)?(?P<end_verse>\d+))?"
    r")?)?$"
)


@dataclass(frozen=True)
class ResolvedRange:
    start_ref: str | None
    end_ref: str | None
    start_verse_id: int | None
    end_verse_id: int | None
    resolved: bool
    detail: str | None = None


class VerseIndex:
    """Lookup table loaded from Scripture.verses."""

    def __init__(self, rows: list[tuple[int, str, str, int, int]]):
        self.by_ref: dict[str, int] = {}
        self.by_id: dict[int, str] = {}
        self.book_verses: dict[str, list[tuple[int, int, int, str]]] = {}
        self.chapter_verses: dict[tuple[str, int], list[tuple[int, int, str]]] = {}
        for vid, ref, book, chapter, verse in rows:
            self.by_ref[ref] = vid
            self.by_id[vid] = ref
            self.book_verses.setdefault(book, []).append((chapter, verse, vid, ref))
            self.chapter_verses.setdefault((book, chapter), []).append((verse, vid, ref))
        for book in self.book_verses:
            self.book_verses[book].sort()
        for key in self.chapter_verses:
            self.chapter_verses[key].sort()

    def resolve_point(self, ref: str) -> tuple[int, str] | None:
        vid = self.by_ref.get(ref)
        if vid is None:
            return None
        return vid, ref

    def first_last_book(self, book: str) -> tuple[str, str, int, int] | None:
        rows = self.book_verses.get(book)
        if not rows:
            return None
        _c1, _v1, vid1, ref1 = rows[0]
        _c2, _v2, vid2, ref2 = rows[-1]
        return ref1, ref2, vid1, vid2

    def first_last_chapter(self, book: str, chapter: int) -> tuple[str, str, int, int] | None:
        rows = self.chapter_verses.get((book, chapter))
        if not rows:
            return None
        _v1, vid1, ref1 = rows[0]
        _v2, vid2, ref2 = rows[-1]
        return ref1, ref2, vid1, vid2

    def last_verse_of_chapter(self, book: str, chapter: int) -> tuple[str, int] | None:
        rows = self.chapter_verses.get((book, chapter))
        if not rows:
            return None
        _v, vid, ref = rows[-1]
        return ref, vid


def osis_book_to_usfm(token: str) -> str | None:
    if token in OSIS_TO_USFM:
        return OSIS_TO_USFM[token]
    if token in USFM_ORDER:
        return token
    return None


def parse_osis_point(token: str) -> tuple[str, int, int | None] | None:
    m = OSIS_POINT.match(token.strip())
    if not m:
        return None
    book = osis_book_to_usfm(m.group("book"))
    if book is None:
        return None
    chapter = int(m.group("chapter"))
    verse = int(m.group("verse")) if m.group("verse") else None
    return book, chapter, verse


def resolve_osis(osis: str, index: VerseIndex) -> ResolvedRange:
    raw = (osis or "").strip()
    if not raw:
        return ResolvedRange(None, None, None, None, False, "empty OSIS citation")
    if "-" in raw:
        left, right = raw.split("-", 1)
        start = parse_osis_point(left)
        end = parse_osis_point(right)
        if start is None or end is None:
            return ResolvedRange(None, None, None, None, False, f"unparsed OSIS range {raw}")
        return _resolve_span(start, end, index, raw)
    point = parse_osis_point(raw)
    if point is None:
        return ResolvedRange(None, None, None, None, False, f"unparsed OSIS {raw}")
    return _resolve_span(point, point, index, raw)


def _resolve_span(
    start: tuple[str, int, int | None],
    end: tuple[str, int, int | None],
    index: VerseIndex,
    raw: str,
) -> ResolvedRange:
    sb, sc, sv = start
    eb, ec, ev = end
    if sv is None:
        fl = index.first_last_chapter(sb, sc)
        if fl is None:
            return ResolvedRange(None, None, None, None, False, f"unknown chapter {raw}")
        start_ref, _sr_end, start_id, _sid_end = fl
    else:
        start_ref = format_ref(sb, sc, sv)
        hit = index.resolve_point(start_ref)
        if hit is None:
            return ResolvedRange(start_ref, None, None, None, False, f"unresolved start {start_ref}")
        start_id = hit[0]
    if ev is None:
        fl = index.first_last_chapter(eb, ec)
        if fl is None:
            return ResolvedRange(start_ref, None, start_id, None, False, f"unknown end chapter {raw}")
        _er_start, end_ref, _eid_start, end_id = fl
    else:
        end_ref = format_ref(eb, ec, ev)
        hit = index.resolve_point(end_ref)
        if hit is None:
            return ResolvedRange(start_ref, end_ref, start_id, None, False, f"unresolved end {end_ref}")
        end_id = hit[0]
    if start_id > end_id:
        return ResolvedRange(start_ref, end_ref, start_id, end_id, False, f"inverted range {raw}")
    return ResolvedRange(start_ref, end_ref, start_id, end_id, True, None)


def resolve_usfm_range(label: str, index: VerseIndex) -> ResolvedRange:
    raw = (label or "").strip()
    if not raw:
        return ResolvedRange(None, None, None, None, False, "empty commentary range")
    m = USFM_RANGE.match(raw)
    if not m:
        return ResolvedRange(None, None, None, None, False, f"unparsed USFM range {raw}")
    book = m.group("book")
    if book not in USFM_ORDER:
        return ResolvedRange(None, None, None, None, False, f"unknown USFM book {raw}")
    chapter = int(m.group("chapter")) if m.group("chapter") else None
    verse = int(m.group("verse")) if m.group("verse") else None
    end_chapter = int(m.group("end_chapter")) if m.group("end_chapter") else chapter
    end_verse = int(m.group("end_verse")) if m.group("end_verse") else None

    if chapter is None:
        fl = index.first_last_book(book)
        if fl is None:
            return ResolvedRange(None, None, None, None, False, f"unknown book {book}")
        start_ref, end_ref, start_id, end_id = fl
        return ResolvedRange(start_ref, end_ref, start_id, end_id, True, None)

    if verse is None:
        fl = index.first_last_chapter(book, chapter)
        if fl is None:
            return ResolvedRange(None, None, None, None, False, f"unknown chapter {raw}")
        start_ref, end_ref, start_id, end_id = fl
        return ResolvedRange(start_ref, end_ref, start_id, end_id, True, None)

    start_ref = format_ref(book, chapter, verse)
    hit = index.resolve_point(start_ref)
    if hit is None:
        return ResolvedRange(start_ref, None, None, None, False, f"unresolved {start_ref}")
    start_id = hit[0]
    if end_verse is None:
        return ResolvedRange(start_ref, start_ref, start_id, start_id, True, None)
    end_ref = format_ref(book, end_chapter or chapter, end_verse)
    hit_end = index.resolve_point(end_ref)
    if hit_end is None:
        return ResolvedRange(start_ref, end_ref, start_id, None, False, f"unresolved end {end_ref}")
    end_id = hit_end[0]
    if start_id > end_id:
        return ResolvedRange(start_ref, end_ref, start_id, end_id, False, f"inverted range {raw}")
    return ResolvedRange(start_ref, end_ref, start_id, end_id, True, None)


def next_verse_in_chapter(index: VerseIndex, book: str, chapter: int, verse: int) -> int | None:
    rows = index.chapter_verses.get((book, chapter), [])
    for i, (v, _vid, _ref) in enumerate(rows):
        if v == verse:
            if i + 1 < len(rows):
                return rows[i + 1][0]
            return None
        if v > verse:
            return v
    return None


def verse_id_safe(book: str, chapter: int, verse: int) -> int | None:
    if book not in USFM_ORDER:
        return None
    return verse_id(book, chapter, verse)
