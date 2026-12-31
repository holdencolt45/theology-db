"""Parse non-CCEL Ante-Nicene Father editions into treatise sections."""

from __future__ import annotations

import re
from pathlib import Path

from theology_db.parse_treatises import extract_refs, split_sections, strip_gutenberg
from theology_db.refs import VerseIndex
from theology_db.textutil import clean_text

RUNNING_HEADERS = {
    "THE FIRST APOLOGY OF JUSTIN.",
    "THE FIRST APOLOGY OF JUSTIN",
    "THE SECOND APOLOGY OF JUSTIN.",
    "THE SECOND APOLOGY OF JUSTIN",
    "DIALOGUE WITH TRYPHO.",
    "DIALOGUE WITH TRYPHO",
    "IREN^US AGAINST HERESIES.",
    "IRENÆUS AGAINST HERESIES.",
    "IRENAEUS AGAINST HERESIES.",
    "ON PRESCRIPTION AGAINST HERETICS.",
    "ON PRESCRIPTION AGAINST HERETICS",
    "THE APOLOGY.",
    "THE APOLOGY",
    "APOLOGY.",
    "APOLOGY",
}

PAGE_NUM_RE = re.compile(r"^\d{1,4}$")
ACCURACY_RE = re.compile(r"text on this page is estimated", re.I)


def collapse_ocr(text: str) -> str:
    text = text.replace("\f", "\n").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def load_plain(path: Path) -> str:
    data = path.read_bytes()
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    if "PROJECT GUTENBERG" in text.upper():
        text = strip_gutenberg(text)
    return collapse_ocr(text)


def _strip_running(text: str, extra: set[str] | None = None) -> str:
    skip = {h.upper() for h in RUNNING_HEADERS}
    if extra:
        skip |= {h.upper() for h in extra}
    keep: list[str] = []
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            keep.append("")
            continue
        if PAGE_NUM_RE.match(s) or ACCURACY_RE.search(s):
            continue
        if s.upper() in skip:
            continue
        keep.append(line)
    return "\n".join(keep)


def _slice(text: str, start: re.Pattern[str], end: re.Pattern[str] | None) -> str:
    m = start.search(text)
    if not m:
        return ""
    rest = text[m.start() :]
    if end is None:
        return rest
    n = end.search(rest, m.end() - m.start())
    if n:
        return rest[: n.start()]
    return rest


def _prep_rows(text: str, mode: str, index: VerseIndex, lean: bool) -> list[dict]:
    text = clean_text(text) or ""
    if not text:
        return []
    sections = split_sections(text, mode)
    rows = []
    for i, sec in enumerate(sections, 1):
        body = sec["text"]
        if lean and len(body) > 800:
            cut = body[:800]
            sp = cut.rfind(" ")
            if sp >= 400:
                cut = cut[:sp]
            body = cut.rstrip() + "…"
        refs = extract_refs(sec["text"], index)
        rows.append({**sec, "text": body, "sort_order": i, "refs": refs})
    return rows


# start/end regexes are searched on collapsed, unstripped source text.
WORK_SLICES: dict[str, tuple[str, str, re.Pattern[str], re.Pattern[str] | None, str]] = {
    "clement-1-clement": (
        "gutenberg/pg77576.txt",
        "chapter",
        re.compile(r"^THE FIRST EPISTLE OF CLEMENT TO THE CORINTHIANS\.\[[0-9]+\]", re.M),
        re.compile(r"^THE SECOND EPISTLE OF CLEMENT", re.M),
        "THE FIRST EPISTLE OF CLEMENT TO THE CORINTHIANS.",
    ),
    "ignatius-epistles": (
        "gutenberg/pg77576.txt",
        "chapter",
        re.compile(r"^THE EPISTLE OF IGNATIUS TO THE EPHESIANS\.", re.M),
        re.compile(r"^THE EPISTLES OF IGNATIUS AFTER THE SYRIAC VERSION", re.M),
        "THE EPISTLES OF IGNATIUS.",
    ),
    "polycarp-philippians": (
        "gutenberg/pg77576.txt",
        "chapter",
        re.compile(r"^THE EPISTLE OF POLYCARP TO THE PHILIPPIANS\.\[[0-9]+\]", re.M),
        re.compile(r"^THE MARTYRDOM OF POLYCARP", re.M),
        "THE EPISTLE OF POLYCARP TO THE PHILIPPIANS.",
    ),
    "polycarp-martyrdom": (
        "gutenberg/pg77576.txt",
        "chapter",
        re.compile(r"^THE MARTYRDOM OF POLYCARP\.", re.M),
        re.compile(r"^THE EPISTLE OF BARNABAS", re.M),
        "THE MARTYRDOM OF POLYCARP.",
    ),
    "didache": (
        "gutenberg/pg42053.txt",
        "chapter",
        re.compile(r"^Chap\. I:", re.M),
        re.compile(r"^THE TITLE\s*$", re.M),
        "THE DIDACHE, OR TEACHING OF THE TWELVE APOSTLES.",
    ),
    "justin-first-apology": (
        "ia/antenicenefathers01robe_djvu.txt",
        "chapter",
        re.compile(r"^THE FIRST APOLOGY OF JUSTIN\.\s*$", re.M),
        re.compile(r"^THE SECOND APOLOGY OF JUSTIN", re.M),
        "THE FIRST APOLOGY OF JUSTIN.",
    ),
    "justin-dialogue-trypho": (
        "ia/antenicenefathers01robe_djvu.txt",
        "chapter",
        re.compile(r"^DIALOGUE WITH TRYPHO\.\s*$", re.M),
        re.compile(r"^IREN.?US AGAINST HERESIES\.\s*$", re.M),
        "DIALOGUE WITH TRYPHO.",
    ),
    "irenaeus-against-heresies": (
        "ia/antenicenefathers01robe_djvu.txt",
        "chapter",
        re.compile(r"^IREN.?US AGAINST HERESIES\.\s*$", re.M),
        re.compile(r"^FRAGMENTS FROM THE LOST WRITINGS", re.M | re.I),
        "IRENAEUS AGAINST HERESIES.",
    ),
    "tertullian-apology": (
        "ia/antenicenefather03robeuoft_djvu.txt",
        "chapter",
        re.compile(r"^THE APOLOGY\.i\s*$", re.M),
        re.compile(r"^ON IDOLATRY", re.M),
        "THE APOLOGY.",
    ),
    "tertullian-prescription": (
        "ia/antenicenefather03robeuoft_djvu.txt",
        "chapter",
        re.compile(r"^THE PRESCRIPTION AGAINST HERETICS,\s*$", re.M),
        re.compile(r"^THE FIVE BOOKS AGAINST MARCION", re.M),
        "THE PRESCRIPTION AGAINST HERETICS.",
    ),
}


def parse_ante_nicene_work(
    root: Path,
    work_id: str,
    index: VerseIndex,
    lean: bool,
) -> tuple[list[dict], list[dict]]:
    warnings: list[dict] = []
    spec = WORK_SLICES.get(work_id)
    if spec is None:
        warnings.append(
            {
                "check_name": "empty_document",
                "severity": "error",
                "corpus": work_id,
                "ref": None,
                "detail": f"No Ante-Nicene slice spec for {work_id}",
            }
        )
        return [], warnings
    rel, mode, start, end, extra_header = spec
    path = root / "sources" / rel
    text = load_plain(path)
    body = _slice(text, start, end)
    body = _strip_running(body, {extra_header})
    rows = _prep_rows(body, mode, index, lean)
    if not rows:
        warnings.append(
            {
                "check_name": "empty_document",
                "severity": "error",
                "corpus": work_id,
                "ref": None,
                "detail": f"No treatise sections parsed for {work_id} from {rel}",
            }
        )
    return rows, warnings
