"""Parse CrossWire SWORD zCom/zCom4 commentary modules (stdlib only)."""

from __future__ import annotations

import html
import re
import struct
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

from theology_db.canon import CANON_CODES
from theology_db.refs import VerseIndex, resolve_usfm_range
from theology_db.textutil import clean_text

_TAG_RE = re.compile(r"<[^>]+>")
_TITLE_RE = re.compile(r"<title\b[^>]*>(.*?)</title>", re.I | re.S)
_LB_RE = re.compile(r"(?i)<lb\b[^>]*/?>")
_BLOCK_END_RE = re.compile(r"(?i)</(p|div|l|lg|verse|chapter|title)>")
_WHITESPACE_RE = re.compile(r"[ \t]+\n")
_MULTI_NL_RE = re.compile(r"\n{3,}")

CALVIN_CHAPTER_ONLY = ("PSA", "ZEC", "MAL", "1TI", "2TI", "TIT")


def osis_to_text(raw: str) -> tuple[str | None, str | None]:
    """Return (heading, body) from an OSIS fragment. No generated wording."""
    if not raw:
        return None, None
    heading = None
    for match in _TITLE_RE.finditer(raw):
        title = clean_text(_strip_tags(match.group(1)))
        if title:
            heading = title
            break
    text = raw
    text = _LB_RE.sub("\n", text)
    text = _BLOCK_END_RE.sub("\n", text)
    text = _strip_tags(text)
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = _WHITESPACE_RE.sub("\n", text)
    text = _MULTI_NL_RE.sub("\n\n", text)
    body = clean_text(text)
    return heading, body


def _strip_tags(value: str) -> str:
    return _TAG_RE.sub(" ", value)


def parse_sword_zip(
    zip_path: Path,
    corpus: str,
    index: VerseIndex,
    lean: bool,
) -> tuple[list[dict], list[dict], set[str]]:
    """Parse a CrossWire rawzip commentary (MHC zCom4 or CalvinCommentaries zCom)."""
    with zipfile.ZipFile(zip_path) as zf:
        conf_name, conf = _read_conf(zf)
        datapath = (conf.get("DataPath") or "").strip().lstrip("./").rstrip("/") + "/"
        moddrv = (conf.get("ModDrv") or "").strip()
        size_width = 4 if moddrv.lower() == "zcom4" else 2
        ot_prefix = datapath + "ot"
        nt_prefix = datapath + "nt"
        rows: list[dict] = []
        warnings: list[dict] = []
        books_seen: set[str] = set()
        sort_order = 0
        for testament, prefix, book_list in (
            ("ot", ot_prefix, CANON_CODES[:39]),
            ("nt", nt_prefix, CANON_CODES[39:]),
        ):
            part_rows, part_warns, part_books, sort_order = _parse_testament(
                zf,
                prefix,
                size_width,
                book_list,
                index,
                lean,
                corpus,
                sort_order,
            )
            rows.extend(part_rows)
            warnings.extend(part_warns)
            books_seen.update(part_books)
        if corpus == "calvin":
            for book in CALVIN_CHAPTER_ONLY:
                if book in books_seen:
                    warnings.append(
                        {
                            "check_name": "calvin_chapter_only",
                            "severity": "warning",
                            "corpus": corpus,
                            "ref": book,
                            "detail": (
                                "CrossWire CalvinCommentaries stores "
                                f"{book} as chapter-level comments only "
                                "(not verse-by-verse). Coverage gap is in the "
                                "SWORD module, not filled from CCEL or HelloAO."
                            ),
                        }
                    )
        warnings.append(
            {
                "check_name": "sword_module",
                "severity": "info",
                "corpus": corpus,
                "ref": None,
                "detail": f"Parsed {conf_name} ModDrv={moddrv} DistributionLicense={conf.get('DistributionLicense')}",
            }
        )
        return rows, warnings, books_seen


def _read_conf(zf: zipfile.ZipFile) -> tuple[str, dict[str, str]]:
    confs = [n for n in zf.namelist() if n.endswith(".conf")]
    if not confs:
        raise RuntimeError("SWORD zip has no .conf")
    name = sorted(confs)[0]
    text = zf.read(name).decode("utf-8", "replace")
    data: dict[str, str] = {}
    pending_key = None
    pending_val: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if pending_key is not None:
            cont = line.endswith("\\")
            pending_val.append(line[:-1] if cont else line)
            if not cont:
                data[pending_key] = "".join(pending_val)
                pending_key = None
                pending_val = []
            continue
        if not line or line.startswith("#") or (line.startswith("[") and line.endswith("]")):
            continue
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if val.endswith("\\"):
            pending_key = key
            pending_val = [val[:-1]]
        else:
            data[key] = val
    return name, data


def _parse_testament(
    zf: zipfile.ZipFile,
    prefix: str,
    size_width: int,
    book_list: tuple[str, ...],
    index: VerseIndex,
    lean: bool,
    corpus: str,
    sort_order: int,
) -> tuple[list[dict], list[dict], set[str], int]:
    bzs_name = prefix + ".bzs"
    bzv_name = prefix + ".bzv"
    bzz_name = prefix + ".bzz"
    names = set(zf.namelist())
    if bzs_name not in names or bzv_name not in names or bzz_name not in names:
        raise RuntimeError(f"missing SWORD files for {prefix}")
    bzs = zf.read(bzs_name)
    bzv = zf.read(bzv_name)
    bzz = zf.read(bzz_name)
    blocks_meta = _read_u32_triples(bzs)
    verse_recs = _read_verse_index(bzv, size_width)
    slots = _sword_kjv_slots(index, book_list)
    if len(slots) != len(verse_recs):
        raise RuntimeError(
            f"{prefix} verse index {len(verse_recs)} != KJV slot map {len(slots)}"
        )
    cache: dict[int, bytes] = {}

    def block_bytes(bufno: int) -> bytes:
        if bufno not in cache:
            if bufno < 0 or bufno >= len(blocks_meta):
                cache[bufno] = b""
            else:
                offset, size, _uncomp = blocks_meta[bufno]
                blob = bzz[offset : offset + size]
                cache[bufno] = zlib.decompress(blob) if blob else b""
        return cache[bufno]

    unique_offsets: dict[int, list[int]] = defaultdict(list)
    seen_off: dict[int, set[int]] = defaultdict(set)
    for bufno, off, size in verse_recs:
        if size and off not in seen_off[bufno]:
            seen_off[bufno].add(off)
            unique_offsets[bufno].append(off)
    for bufno in unique_offsets:
        unique_offsets[bufno].sort()

    def actual_size(bufno: int, offset: int, stored: int) -> int:
        offs = unique_offsets.get(bufno) or []
        data = block_bytes(bufno)
        nxt = None
        for cand in offs:
            if cand > offset:
                nxt = cand
                break
        if nxt is None:
            recovered = max(0, len(data) - offset)
        else:
            recovered = max(0, nxt - offset)
        if size_width == 2:
            return recovered or stored
        return stored or recovered

    rows: list[dict] = []
    warnings: list[dict] = []
    books_seen: set[str] = set()
    current: dict | None = None

    def flush() -> None:
        nonlocal current, sort_order
        if current is None:
            return
        heading, body = osis_to_text(current["raw"])
        if not body:
            warnings.append(
                {
                    "check_name": "empty_source_row",
                    "severity": "info",
                    "corpus": corpus,
                    "ref": current["range_label"],
                    "detail": f"Omitted empty {corpus} OSIS unit",
                }
            )
            current = None
            return
        if lean:
            body = _excerpt(body)
        resolved = resolve_usfm_range(current["range_label"], index)
        if not resolved.resolved:
            warnings.append(
                {
                    "check_name": "unresolved_commentary_ref",
                    "severity": "warning",
                    "corpus": corpus,
                    "ref": current["range_label"],
                    "detail": resolved.detail or "unresolved",
                }
            )
        sort_order += 1
        books_seen.add(current["book"])
        rows.append(
            {
                "unit_kind": current["kind"],
                "range_label": current["range_label"],
                "start_ref": resolved.start_ref,
                "end_ref": resolved.end_ref,
                "start_verse_id": resolved.start_verse_id,
                "end_verse_id": resolved.end_verse_id,
                "heading": heading,
                "text": body,
                "sort_order": sort_order,
                "resolved": resolved.resolved,
            }
        )
        current = None

    for slot, rec in zip(slots, verse_recs):
        book, chapter, verse = slot
        bufno, offset, stored_size = rec
        if book is None or stored_size == 0:
            flush()
            continue
        key = (bufno, offset)
        if current is not None and current["key"] == key and current["book"] == book:
            current["end_chapter"] = chapter
            current["end_verse"] = verse
            current["range_label"] = _range_label(
                book,
                current["start_chapter"],
                current["start_verse"],
                chapter,
                verse,
            )
            current["kind"] = _unit_kind(
                current["start_chapter"],
                current["start_verse"],
                chapter,
                verse,
                index,
                book,
            )
            continue
        flush()
        data = block_bytes(bufno)
        length = actual_size(bufno, offset, stored_size)
        chunk = data[offset : offset + length]
        try:
            raw = chunk.decode("utf-8")
        except UnicodeDecodeError:
            raw = chunk.decode("utf-8", "replace")
            warnings.append(
                {
                    "check_name": "utf8_replace",
                    "severity": "warning",
                    "corpus": corpus,
                    "ref": _range_label(book, chapter, verse, chapter, verse),
                    "detail": "OSIS bytes were not strict UTF-8; replacement characters used",
                }
            )
        current = {
            "key": key,
            "book": book,
            "start_chapter": chapter,
            "start_verse": verse,
            "end_chapter": chapter,
            "end_verse": verse,
            "range_label": _range_label(book, chapter, verse, chapter, verse),
            "kind": _unit_kind(chapter, verse, chapter, verse, index, book),
            "raw": raw,
        }
    flush()
    return rows, warnings, books_seen, sort_order


def _unit_kind(
    start_ch: int,
    start_v: int,
    end_ch: int,
    end_v: int,
    index: VerseIndex,
    book: str,
) -> str:
    if start_ch == 0 and start_v == 0 and end_ch == 0:
        return "book"
    if start_v == 0 and end_v == 0 and start_ch == end_ch and start_ch > 0:
        return "chapter"
    if start_ch == end_ch and start_ch > 0:
        last = index.chapter_verses.get((book, start_ch), [])
        last_v = last[-1][0] if last else None
        if start_v in (0, 1) and end_v == last_v:
            return "chapter"
        if start_v == end_v:
            return "verse"
        return "passage"
    return "passage"


def _range_label(book: str, sc: int, sv: int, ec: int, ev: int) -> str:
    if sc == 0 and sv == 0 and ec == 0:
        return book
    if sv == 0 and ev == 0 and sc == ec:
        return f"{book}.{sc}"
    if sc == 0:
        sc, sv = 1, 1
    if ec == 0:
        return book
    if sc == ec and sv == ev:
        if sv == 0:
            return f"{book}.{sc}"
        return f"{book}.{sc}.{sv}"
    if sc == ec:
        if sv == 0:
            return f"{book}.{sc}"
        return f"{book}.{sc}.{sv}-{ev}"
    if sv == 0 and ev == 0:
        return f"{book}.{sc}"
    start_v = sv if sv else 1
    if ev == 0:
        return f"{book}.{sc}.{start_v}"
    return f"{book}.{sc}.{start_v}-{ec}.{ev}"


def _sword_kjv_slots(
    index: VerseIndex, book_list: tuple[str, ...]
) -> list[tuple[str | None, int | None, int | None]]:
    slots: list[tuple[str | None, int | None, int | None]] = [
        (None, None, None),
        (None, None, None),
    ]
    for book in book_list:
        slots.append((book, 0, 0))
        chapters = sorted({ch for ch, _v, _vid, _ref in index.book_verses.get(book, [])})
        for chapter in chapters:
            slots.append((book, chapter, 0))
            for verse, _vid, _ref in index.chapter_verses[(book, chapter)]:
                slots.append((book, chapter, verse))
    return slots


def _read_u32_triples(data: bytes) -> list[tuple[int, int, int]]:
    recs = []
    for i in range(0, len(data) // 12 * 12, 12):
        recs.append(struct.unpack_from("<III", data, i))
    return recs


def _read_verse_index(data: bytes, size_width: int) -> list[tuple[int, int, int]]:
    recs = []
    if size_width == 4:
        step = 12
        for i in range(0, len(data) // step * step, step):
            recs.append(struct.unpack_from("<III", data, i))
        return recs
    step = 10
    for i in range(0, len(data) // step * step, step):
        bufno, offset = struct.unpack_from("<II", data, i)
        size = struct.unpack_from("<H", data, i + 8)[0]
        recs.append((bufno, offset, size))
    return recs


def _excerpt(text: str, limit: int = 800) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    sp = cut.rfind(" ")
    if sp >= 400:
        cut = cut[:sp]
    return cut.rstrip() + "…"


