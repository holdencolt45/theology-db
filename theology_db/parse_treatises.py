"""Parse Gutenberg, Internet Archive, and EPUB treatises (stdlib only)."""

from __future__ import annotations

import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

from theology_db.canon import BOOKS, OSIS_TO_USFM
from theology_db.refs import VerseIndex, resolve_osis
from theology_db.textutil import clean_text

PG_START = re.compile(
    r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^*]*\*\*\*",
    re.I,
)
PG_END = re.compile(
    r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^*]*\*\*\*",
    re.I,
)
HEADING_RE = re.compile(
    r"^(?:"
    r"BOOK\s+(?:FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|[IVXLCDM]+|\d+)\b"
    r"|CHAPTER\s+[IVXLCDM\d]+\b"
    r"|CHAP\.\s+[IVXLCDM\d]+\b"
    r"|SERMON\s+[IVXLCDM\d]+\b"
    r"|LECTURE\s+[IVXLCDM\d]+\b"
    r"|DISCOURSE\s+[IVXLCDM\d]+\b"
    r"|PART\s+[IVXLCDM\d]+\b"
    r"|SECTION\s+[IVXLCDM\d]+\b"
    r"|ARTICLE\s+[IVXLCDM\d]+\b"
    r"|THESIS\s+\d+\b"
    r"|THE\s+(?:FIRST|SECOND|THIRD|FOURTH)\s+BOOK\b"
    r"|THE\s+(?:SMALL|LARGE)\s+CATECHISM\b"
    r"|THE\s+TEN\s+COMMANDMENTS\b"
    r"|THE\s+CREED\b"
    r"|THE\s+LORD'?S\s+PRAYER\b"
    r"|THE\s+SACRAMENT\b"
    r"|THE\s+EPISTLE\s+OF\s+(?:IGNATIUS|POLYCARP)\b"
    r"|THE\s+MARTYRDOM\s+OF\s+(?:POLYCARP|IGNATIUS)\b"
    r"|THE\s+DIDACHE\b"
    r"|CHAP(?:TER)?\.?\s+[IVXLCDM\d]+\s*:"
    r")(?:[.\-:—\s].*)?$",
    re.I,
)
THESIS_RE = re.compile(r"^\[?(\d{1,2})\]?[.)]\s+\S")
ROMAN_MAP = {
    "i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8,
    "ix": 9, "x": 10, "xi": 11, "xii": 12, "xiii": 13, "xiv": 14, "xv": 15,
    "xvi": 16, "xvii": 17, "xviii": 18, "xix": 19, "xx": 20, "xxi": 21,
    "xxii": 22, "xxiii": 23, "xxiv": 24, "xxv": 25, "xxx": 30, "xl": 40,
    "l": 50, "lx": 60, "lxx": 70, "lxxx": 80, "xc": 90, "c": 100,
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
    "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
}


def strip_gutenberg(text: str) -> str:
    start = PG_START.search(text)
    end = PG_END.search(text)
    if start and end and end.start() > start.end():
        text = text[start.end() : end.start()]
    elif start:
        text = text[start.end() :]
    return text


def strip_ia_ocr(text: str) -> str:
    text = text.replace("\f", "\n")
    text = re.sub(r"\n\s*\d{1,4}\s*\n", "\n\n", text)
    return text


class _HTMLText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in {"script", "style"}:
            self.skip += 1
        if tag in {"p", "div", "br", "h1", "h2", "h3", "h4", "li", "tr", "blockquote"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.skip:
            self.skip -= 1
        if tag in {"p", "div", "h1", "h2", "h3", "h4", "li"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip:
            return
        self.parts.append(data)


def html_to_text(raw: str) -> str:
    parser = _HTMLText()
    try:
        parser.feed(raw)
        parser.close()
    except Exception:
        raw = re.sub(r"(?is)<script.*?>.*?</script>", " ", raw)
        raw = re.sub(r"(?is)<style.*?>.*?</style>", " ", raw)
        raw = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
        raw = re.sub(r"</p>", "\n", raw, flags=re.I)
        raw = re.sub(r"<[^>]+>", " ", raw)
        return raw
    return "".join(parser.parts)


def epub_to_text(path: Path) -> str:
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        ordered: list[str] = []
        container = None
        for n in names:
            if n.endswith("container.xml"):
                container = n
                break
        if container:
            root = ET.fromstring(zf.read(container))
            ns = {"c": "urn:oasis:names:tc:opendocument:xmlns:container"}
            rootfile = root.find(".//c:rootfile", ns)
            if rootfile is not None:
                opf_path = rootfile.attrib.get("full-path")
                if opf_path:
                    opf_dir = str(Path(opf_path).parent)
                    if opf_dir == ".":
                        opf_dir = ""
                    opf = ET.fromstring(zf.read(opf_path))
                    ns2 = {"o": "http://www.idpf.org/2007/opf"}
                    id_to_href = {}
                    for item in opf.findall(".//o:manifest/o:item", ns2):
                        item_id = item.attrib.get("id")
                        href = item.attrib.get("href")
                        if item_id and href:
                            id_to_href[item_id] = href
                    for iref in opf.findall(".//o:spine/o:itemref", ns2):
                        href = id_to_href.get(iref.attrib.get("idref", ""))
                        if not href:
                            continue
                        full = href if not opf_dir else f"{opf_dir}/{href}"
                        full = full.replace("\\", "/")
                        while "/./" in full:
                            full = full.replace("/./", "/")
                        if full in zf.namelist():
                            ordered.append(full)
        if not ordered:
            ordered = [
                n
                for n in names
                if n.lower().endswith((".xhtml", ".html", ".htm"))
                and "meta" not in n.lower()
            ]
            ordered.sort()
        chunks = []
        for name in ordered:
            raw = zf.read(name)
            try:
                html = raw.decode("utf-8")
            except UnicodeDecodeError:
                html = raw.decode("latin-1")
            chunks.append(html_to_text(html))
        return "\n\n".join(chunks)


def load_source_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".epub":
        text = epub_to_text(path)
    else:
        data = path.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
        if "PROJECT GUTENBERG" in text.upper():
            text = strip_gutenberg(text)
        else:
            text = strip_ia_ocr(text)
    cleaned = clean_text(text) or ""
    return cleaned


def _heading_kind(line: str) -> str:
    upper = line.upper()
    if upper in {"PREFACE", "PREFACE."}:
        return "preface"
    if upper in {"INTRODUCTION", "INTRODUCTION."}:
        return "preface"
    if upper.startswith("BOOK") or " BOOK" in f" {upper}":
        return "book"
    if upper.startswith("CHAPTER") or upper.startswith("CHAP."):
        return "chapter"
    if upper.startswith("SERMON"):
        return "sermon"
    if upper.startswith("LECTURE"):
        return "lecture"
    if upper.startswith("SECTION") or upper.startswith("ARTICLE"):
        return "section"
    if upper.startswith("THESIS") or THESIS_RE.match(line):
        return "thesis"
    return "section"


def _number_from_heading(line: str) -> int | None:
    m = re.search(r"(\d{1,3})\b", line)
    if m:
        return int(m.group(1))
    tokens = re.findall(r"[A-Za-z]+", line)
    for tok in tokens:
        n = ROMAN_MAP.get(tok.lower())
        if n:
            return n
    return None


def split_sections(text: str, mode: str) -> list[dict]:
    lines = text.split("\n")
    sections: list[dict] = []
    current_lines: list[str] = []
    heading = "Preface"
    kind = "preface"
    book_n = None
    chap_n = None
    sec_n = 0

    def flush() -> None:
        nonlocal current_lines, sec_n
        body = clean_text("\n".join(current_lines))
        current_lines = []
        if not body:
            return
        sec_n += 1
        locator_parts = []
        if book_n:
            locator_parts.append(f"Book {book_n}")
        if chap_n:
            locator_parts.append(f"Chapter {chap_n}")
        if heading:
            locator_parts.append(heading)
        locator = clean_text(" — ".join(locator_parts)) or heading
        sections.append(
            {
                "unit_kind": kind,
                "book_number": book_n,
                "chapter_number": chap_n,
                "section_number": sec_n,
                "heading": clean_text(heading),
                "locator": locator,
                "text": body,
            }
        )

    thesis_mode = mode == "theses"
    exact_heads = {"preface", "preface.", "introduction", "introduction."}
    for line in lines:
        raw = line.strip()
        is_head = False
        thesis_rest = None
        if raw and len(raw) <= 160:
            if thesis_mode:
                tm = THESIS_RE.match(raw)
                if tm:
                    is_head = True
                    thesis_rest = THESIS_RE.sub("", raw, count=1).strip()
            elif raw.lower() in exact_heads or HEADING_RE.match(raw):
                is_head = True
        if is_head:
            flush()
            if thesis_rest is not None:
                heading = f"Thesis {THESIS_RE.match(raw).group(1)}"
                kind = "thesis"
                chap_n = int(THESIS_RE.match(raw).group(1))
                if thesis_rest:
                    current_lines.append(thesis_rest)
            else:
                heading = raw
                kind = _heading_kind(raw)
                n = _number_from_heading(raw)
                if kind == "book":
                    book_n = n or book_n
                    chap_n = None
                elif kind in {"chapter", "sermon", "lecture"}:
                    chap_n = n or chap_n
            continue
        current_lines.append(line)
    flush()
    if len(sections) <= 1:
        return chunk_paragraphs(text)
    return sections


def chunk_paragraphs(text: str, target: int = 3500) -> list[dict]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    buf: list[str] = []
    size = 0
    for para in paras:
        if size and size + len(para) > target:
            chunks.append("\n\n".join(buf))
            buf = [para]
            size = len(para)
        else:
            buf.append(para)
            size += len(para) + 2
    if buf:
        chunks.append("\n\n".join(buf))
    rows = []
    for i, body in enumerate(chunks, 1):
        cleaned = clean_text(body)
        if not cleaned:
            continue
        rows.append(
            {
                "unit_kind": "section",
                "book_number": None,
                "chapter_number": None,
                "section_number": i,
                "heading": f"Section {i}",
                "locator": f"Section {i}",
                "text": cleaned,
            }
        )
    return rows


def _book_aliases() -> list[tuple[str, str]]:
    aliases: list[tuple[str, str]] = []
    for code, name, _n in BOOKS:
        aliases.append((name, code))
    extra = {
        "Canticles": "SNG",
        "Canticle": "SNG",
        "Song of Songs": "SNG",
        "Cant.": "SNG",
        "Psalm": "PSA",
        "Psalms": "PSA",
        "Ps.": "PSA",
        "Isaiah": "ISA",
        "Jeremiah": "JER",
        "Ezekiel": "EZK",
        "Matthew": "MAT",
        "Mark": "MRK",
        "Luke": "LUK",
        "Jn.": "JHN",
        "Joh.": "JHN",
        "St. John": "JHN",
        "St John": "JHN",
        "St. Paul": None,
        "I Corinthians": "1CO",
        "II Corinthians": "2CO",
        "I Thessalonians": "1TH",
        "II Thessalonians": "2TH",
        "I Timothy": "1TI",
        "II Timothy": "2TI",
        "I Peter": "1PE",
        "II Peter": "2PE",
        "I John": "1JN",
        "II John": "2JN",
        "III John": "3JN",
        "I Samuel": "1SA",
        "II Samuel": "2SA",
        "I Kings": "1KI",
        "II Kings": "2KI",
        "I Chronicles": "1CH",
        "II Chronicles": "2CH",
        "Revelation": "REV",
        "Apocalypse": "REV",
        "Ecclesiasticus": None,
        "Wisdom": None,
        "Tobit": None,
        "Judith": None,
        "Baruch": None,
        "Maccabees": None,
    }
    for name, code in extra.items():
        if code:
            aliases.append((name, code))
    for osis, usfm in OSIS_TO_USFM.items():
        aliases.append((osis, usfm))
        aliases.append((osis + ".", usfm))
    aliases.sort(key=lambda x: len(x[0]), reverse=True)
    return aliases


_ALIASES = _book_aliases()
_ALIAS_RE = re.compile(
    r"(?<![A-Za-z])("
    + "|".join(re.escape(a[0]) for a in _ALIASES)
    + r")\.?\s+(\d{1,3})\s*[:.]\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?",
    re.I,
)
_ALIAS_MAP = {a[0].lower().rstrip("."): a[1] for a in _ALIASES}


def extract_refs(text: str, index: VerseIndex) -> list[tuple[str, object]]:
    found: list[tuple[str, object]] = []
    seen: set[str] = set()
    for match in _ALIAS_RE.finditer(text):
        printed = match.group(0)
        key = printed.lower()
        if key in seen:
            continue
        seen.add(key)
        name = match.group(1).lower().rstrip(".")
        usfm = _ALIAS_MAP.get(name)
        if usfm is None:
            # try without trailing period already stripped
            usfm = _ALIAS_MAP.get(match.group(1).lower())
        if not usfm:
            continue
        ch = int(match.group(2))
        v1 = int(match.group(3))
        v2 = int(match.group(4)) if match.group(4) else v1
        if v2 < v1:
            v2 = v1
        osis = f"{_osis_book(usfm)}.{ch}.{v1}"
        if v2 != v1:
            osis = f"{_osis_book(usfm)}.{ch}.{v1}-{_osis_book(usfm)}.{ch}.{v2}"
        resolved = resolve_osis(osis, index)
        found.append((printed, resolved))
        if len(found) >= 40:
            break
    return found


_USFM_TO_OSIS = {v: k for k, v in OSIS_TO_USFM.items()}
# prefer canonical OSIS names
for osis, usfm in OSIS_TO_USFM.items():
    if osis in {
        "Gen", "Exod", "Lev", "Num", "Deut", "Josh", "Judg", "Ruth", "1Sam",
        "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Esth", "Job",
        "Ps", "Prov", "Eccl", "Song", "Isa", "Jer", "Lam", "Ezek", "Dan",
        "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph",
        "Hag", "Zech", "Mal", "Matt", "Mark", "Luke", "John", "Acts", "Rom",
        "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess",
        "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet",
        "1John", "2John", "3John", "Jude", "Rev",
    }:
        _USFM_TO_OSIS[usfm] = osis


def _osis_book(usfm: str) -> str:
    return _USFM_TO_OSIS.get(usfm, usfm)


def parse_treatise_file(
    path: Path,
    mode: str,
    index: VerseIndex,
    lean: bool,
) -> tuple[list[dict], list[dict]]:
    text = load_source_text(path)
    warnings: list[dict] = []
    if not text:
        warnings.append(
            {
                "check_name": "empty_source_row",
                "severity": "error",
                "corpus": path.name,
                "ref": None,
                "detail": f"No text parsed from {path.name}",
            }
        )
        return [], warnings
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
        rows.append(
            {
                **sec,
                "text": body,
                "sort_order": i,
                "refs": refs,
            }
        )
    return rows, warnings


def parse_treatise_files(
    paths: list[Path],
    mode: str,
    index: VerseIndex,
    lean: bool,
) -> tuple[list[dict], list[dict]]:
    all_rows: list[dict] = []
    warnings: list[dict] = []
    sort_order = 0
    for path in paths:
        rows, warns = parse_treatise_file(path, mode, index, lean)
        warnings.extend(warns)
        for row in rows:
            sort_order += 1
            row["sort_order"] = sort_order
            all_rows.append(row)
    return all_rows, warnings
