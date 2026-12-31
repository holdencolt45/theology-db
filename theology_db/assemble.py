"""Build theology.db from pinned sources."""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import stat
from datetime import datetime, timezone
from pathlib import Path

from theology_db.canon import CANON_CODES, USFM_NAME
from theology_db.fetch import ensure_sources
from theology_db.manifest import SYMBOLICS_DOCS
from theology_db.metadata import AUTHORS, DOC_TO_WORK, TREATISE_JOBS, WORKS
from theology_db.parse_commentaries import parse_gill
from theology_db.parse_sword import parse_sword_zip
from theology_db.parse_symbolics import parse_symbolics_document
from theology_db.parse_treatises import parse_treatise_files
from theology_db.parse_ante_nicene import parse_ante_nicene_work
from theology_db.parse_citations import parse_jennica_citations
from theology_db.refs import VerseIndex, resolve_osis
from theology_db.schema import CATALOG_ROWS, SCHEMA_SQL
from theology_db.textutil import clean_text, sha256_file, sha256_stream

DEFAULT_RUN_AT = "2026-12-30T00:00:00Z"
SCRIPTURE_SHA256 = "41b11e8842cba6af5e262a8028a5ec97aa2d8571b1c24d53c4613a3f9dec072a"


def default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def default_scripture(root: Path) -> Path:
    return (root.parent / "Scripture-db" / "Scripture.db").resolve()


def resolve_run_at(cli_value: str | None) -> str:
    if cli_value:
        return cli_value
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch:
        dt = datetime.fromtimestamp(int(epoch), tz=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return DEFAULT_RUN_AT


def sqlite_ro_uri(path: Path) -> str:
    return path.resolve().as_uri() + "?mode=ro&immutable=1"


def load_verse_index(scripture_db: Path) -> VerseIndex:
    if not scripture_db.is_file():
        raise FileNotFoundError(f"Scripture.db not found: {scripture_db}")
    digest = sha256_file(scripture_db)
    if digest != SCRIPTURE_SHA256:
        raise RuntimeError(
            f"Scripture.db SHA-256 mismatch: expected {SCRIPTURE_SHA256}, got {digest}"
        )
    con = sqlite3.connect(sqlite_ro_uri(scripture_db), uri=True)
    try:
        rows = list(
            con.execute(
                "SELECT verse_id, ref, book, chapter, verse FROM verses ORDER BY verse_id"
            )
        )
    finally:
        con.close()
    if len(rows) != 31102:
        raise RuntimeError(f"Scripture.verses count {len(rows)} != 31102")
    return VerseIndex(rows)


class Warnings:
    def __init__(self) -> None:
        self.rows: list[tuple] = []

    def add(self, check_name: str, severity: str, corpus: str | None, ref: str | None, detail: str) -> None:
        detail_c = clean_text(detail) or "unspecified discrepancy"
        self.rows.append((check_name, severity, clean_text(corpus), clean_text(ref), detail_c))


def build_database(
    root: Path,
    run_at: str,
    lean: bool,
    scripture_db: Path,
    progress=print,
) -> Path:
    ensure_sources(root, progress=progress)
    index = load_verse_index(scripture_db)
    warnings = Warnings()
    db_path = root / "theology.db"
    if db_path.exists():
        db_path.chmod(0o644)
        db_path.unlink()

    con = sqlite3.connect(db_path)
    try:
        con.executescript(SCHEMA_SQL)
        _insert_authors_works(con)
        unit_count, proof_count = _ingest_symbolics(con, root, index, warnings)
        commentary_counts = _ingest_commentaries(con, root, index, warnings, lean)
        treatise_counts = _ingest_treatises(con, root, index, warnings, lean)
        citation_counts = _ingest_citations(con, root, index, warnings)
        _insert_ingest_runs(con, root, run_at, unit_count, proof_count, commentary_counts, treatise_counts, citation_counts)
        _write_checksums(con)
        _write_warnings(con, warnings)
        _write_catalog(con)
        _write_fts(con)
        con.commit()
        con.execute("VACUUM")
        con.commit()
    finally:
        con.close()

    digest = sha256_file(db_path)
    sha_path = root / "theology.db.sha256"
    sha_path.write_text(f"{digest}  theology.db\n", encoding="utf-8")
    db_path.chmod(0o444)
    progress(f"Wrote {db_path.name} sha256={digest}")
    return db_path


def _insert_authors_works(con: sqlite3.Connection) -> None:
    con.executemany(
        "INSERT INTO authors(author_id, name, birth_year, death_year, era, tradition, notes) VALUES (?,?,?,?,?,?,?)",
        AUTHORS,
    )
    con.executemany(
        "INSERT INTO works(work_id, author_id, title, year, tradition, license, source, kind, language) VALUES (?,?,?,?,?,?,?,?,?)",
        WORKS,
    )


def _ingest_symbolics(
    con: sqlite3.Connection,
    root: Path,
    index: VerseIndex,
    warnings: Warnings,
) -> tuple[int, int]:
    unit_id = 0
    proof_id = 0
    topic_aliases: dict[str, str] = {}
    topics: dict[str, tuple] = {}

    for doc_id, filename, _digest in SYMBOLICS_DOCS:
        path = root / "sources" / "symbolics" / filename
        data = json.loads(path.read_text(encoding="utf-8"))
        parsed = parse_symbolics_document(data)
        work_id = DOC_TO_WORK[doc_id]
        license_s = "Public Domain / CC0 (symbolics.dev)"
        con.execute(
            """INSERT INTO documents(document_id, work_id, kind, title, short_title, year, edition, tradition, license)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                parsed["document_id"],
                work_id,
                parsed["kind"],
                parsed["title"],
                parsed["short_title"],
                parsed["year"],
                parsed["edition"],
                parsed["tradition"],
                license_s,
            ),
        )
        work_row = con.execute(
            "SELECT tradition FROM works WHERE work_id = ?", (work_id,)
        ).fetchone()
        topic_id = f"doc:{doc_id}"
        topics[topic_id] = (
            topic_id,
            parsed["title"],
            doc_id,
            "Document title used as a navigational topic.",
        )
        if parsed["short_title"]:
            topic_aliases[parsed["short_title"]] = topic_id
        topic_aliases[parsed["title"]] = topic_id
        for alias in parsed["aliases"]:
            topic_aliases[alias] = topic_id
        for ch in parsed["chapter_titles"]:
            tid = f"{doc_id}:ch:{ch['number']}"
            topics[tid] = (tid, ch["title"], doc_id, "Confession chapter heading from source.")
        for sec in parsed["sections"]:
            tid = f"{doc_id}:sec:{sec['number']}"
            topics[tid] = (tid, sec["title"], doc_id, "Catechism section heading from source.")

        if not parsed["units"]:
            warnings.add("empty_document", "error", doc_id, None, "No units parsed from source document")

        for unit in parsed["units"]:
            unit_id += 1
            con.execute(
                """INSERT INTO document_units(
                    unit_id, document_id, unit_kind, chapter_number, unit_number, section_number,
                    heading, question, answer, text, sort_order
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    unit_id,
                    doc_id,
                    unit["unit_kind"],
                    unit["chapter_number"],
                    unit["unit_number"],
                    unit["section_number"],
                    unit["heading"],
                    unit["question"],
                    unit["answer"],
                    unit["text"],
                    unit["sort_order"],
                ),
            )
            seen_proofs: set[tuple] = set()
            for printed, osis in unit["proofs"]:
                key = (printed, osis)
                if key in seen_proofs:
                    continue
                seen_proofs.add(key)
                proof_id += 1
                if not osis:
                    warnings.add(
                        "unmapped_proof",
                        "warning",
                        doc_id,
                        printed,
                        "Proof citation has no OSIS mapping in source",
                    )
                    con.execute(
                        """INSERT INTO proof_texts(
                            proof_id, unit_id, citation_printed, osis, start_ref, end_ref,
                            start_verse_id, end_verse_id, resolved
                        ) VALUES (?,?,?,?,?,?,?,?,?)""",
                        (proof_id, unit_id, printed, None, None, None, None, None, 0),
                    )
                    continue
                resolved = resolve_osis(osis, index)
                if not resolved.resolved:
                    warnings.add(
                        "unresolved_proof",
                        "warning",
                        doc_id,
                        resolved.start_ref or osis,
                        resolved.detail or f"unresolved OSIS {osis}",
                    )
                con.execute(
                    """INSERT INTO proof_texts(
                        proof_id, unit_id, citation_printed, osis, start_ref, end_ref,
                        start_verse_id, end_verse_id, resolved
                    ) VALUES (?,?,?,?,?,?,?,?,?)""",
                    (
                        proof_id,
                        unit_id,
                        printed,
                        osis,
                        resolved.start_ref,
                        resolved.end_ref,
                        resolved.start_verse_id,
                        resolved.end_verse_id,
                        1 if resolved.resolved else 0,
                    ),
                )
        _ = work_row

    con.executemany(
        "INSERT INTO topics(topic_id, name, source_document_id, notes) VALUES (?,?,?,?)",
        [topics[k] for k in sorted(topics)],
    )
    alias_rows = []
    for alias in sorted(topic_aliases):
        alias_c = clean_text(alias)
        if alias_c:
            alias_rows.append((alias_c, topic_aliases[alias]))
    # PRIMARY KEY alias: keep first deterministic mapping if collisions
    inserted = set()
    final_aliases = []
    for alias, tid in alias_rows:
        if alias in inserted:
            continue
        inserted.add(alias)
        final_aliases.append((alias, tid))
    con.executemany("INSERT INTO topic_aliases(alias, topic_id) VALUES (?,?)", final_aliases)
    return unit_id, proof_id


def _ingest_commentaries(
    con: sqlite3.Connection,
    root: Path,
    index: VerseIndex,
    warnings: Warnings,
    lean: bool,
) -> dict[str, int]:
    gill_path = root / "sources" / "helloao" / "john-gill.complete.json"
    mhc_path = root / "sources" / "crosswire" / "MHC.zip"
    calvin_path = root / "sources" / "crosswire" / "CalvinCommentaries.zip"
    tdavid_path = root / "sources" / "crosswire" / "TDavid.zip"
    jobs = [
        ("gill-exposition", "gill", lambda: parse_gill(gill_path, index, lean)),
        ("henry-commentary", "henry", lambda: parse_sword_zip(mhc_path, "henry", index, lean)),
        ("calvin-commentaries", "calvin", lambda: parse_sword_zip(calvin_path, "calvin", index, lean)),
        ("spurgeon-treasury-of-david", "tdavid", lambda: parse_sword_zip(tdavid_path, "tdavid", index, lean)),
    ]
    comment_id = 0
    counts: dict[str, int] = {}
    expected_gaps = {
        "calvin": (
            "CrossWire CalvinCommentaries does not cover every canonical book; "
            "Psalms, Zechariah, Malachi, 1-2 Timothy, and Titus are chapter-only. "
            "Gaps are logged, not filled from CCEL or HelloAO."
        ),
        "gill": "Gill is verse-keyed; some verses share a comment or lack a distinct entry.",
        "henry": "Henry often comments verse ranges rather than every verse as a separate row.",
        "tdavid": "Treasury of David is a Psalms commentary; other canonical books are out of scope.",
    }
    for work_id, corpus, loader in jobs:
        rows, warns, books_seen = loader()
        for w in warns:
            warnings.add(w["check_name"], w["severity"], w["corpus"], w["ref"], w["detail"])
        missing = [b for b in CANON_CODES if b not in books_seen]
        if corpus == "tdavid":
            missing = []
            if "PSA" not in books_seen:
                warnings.add(
                    "coverage_gap",
                    "warning",
                    corpus,
                    "PSA",
                    "Treasury of David has no ingested Psalms rows.",
                )
        for book in missing:
            warnings.add(
                "coverage_gap",
                "warning",
                corpus,
                book,
                f"{corpus} has no ingested rows for {USFM_NAME[book]} ({book}). {expected_gaps[corpus]}",
            )
        if corpus == "tdavid":
            warnings.add(
                "coverage",
                "info",
                corpus,
                "PSA",
                "Treasury of David covers Psalms only.",
            )
        elif not missing:
            warnings.add(
                "coverage",
                "info",
                corpus,
                None,
                f"{corpus} includes all 66 canonical books at book level.",
            )
        loaded = 0
        for row in rows:
            text = clean_text(row["text"])
            if not text:
                warnings.add("empty_source_row", "info", corpus, row.get("range_label"), "Omitted empty commentary text")
                continue
            comment_id += 1
            loaded += 1
            con.execute(
                """INSERT INTO commentaries(
                    comment_id, work_id, unit_kind, range_label, start_ref, end_ref,
                    start_verse_id, end_verse_id, heading, text, sort_order
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    comment_id,
                    work_id,
                    row["unit_kind"],
                    row["range_label"],
                    row["start_ref"],
                    row["end_ref"],
                    row["start_verse_id"],
                    row["end_verse_id"],
                    row["heading"],
                    text,
                    row["sort_order"],
                ),
            )
        counts[work_id] = loaded
        warnings.add(
            "row_count",
            "info",
            corpus,
            None,
            f"{corpus} loaded {loaded} commentary rows covering {len(books_seen)} books.",
        )
    if lean:
        warnings.add(
            "lean_build",
            "info",
            None,
            None,
            "Lean build stored commentary excerpts (first ~800 characters) rather than full text.",
        )
    return counts


def _ingest_treatises(
    con: sqlite3.Connection,
    root: Path,
    index: VerseIndex,
    warnings: Warnings,
    lean: bool,
) -> dict[str, int]:
    section_id = 0
    ref_id = 0
    counts: dict[str, int] = {}
    for work_id, mode, rel_paths in TREATISE_JOBS:
        if mode == "ante-nicene":
            rows, warns = parse_ante_nicene_work(root, work_id, index, lean)
        else:
            paths = [root / "sources" / rel for rel in rel_paths]
            rows, warns = parse_treatise_files(paths, mode, index, lean)
        for w in warns:
            warnings.add(w["check_name"], w["severity"], w["corpus"], w["ref"], w["detail"])
        loaded = 0
        for row in rows:
            text = clean_text(row["text"])
            if not text:
                warnings.add(
                    "empty_source_row",
                    "info",
                    work_id,
                    row.get("locator"),
                    "Omitted empty treatise section",
                )
                continue
            section_id += 1
            loaded += 1
            con.execute(
                """INSERT INTO treatise_sections(
                    section_id, work_id, unit_kind, book_number, chapter_number, section_number,
                    heading, locator, text, sort_order
                ) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (
                    section_id,
                    work_id,
                    row["unit_kind"],
                    row["book_number"],
                    row["chapter_number"],
                    row["section_number"],
                    row["heading"],
                    row["locator"],
                    text,
                    row["sort_order"],
                ),
            )
            seen_printed: set[str] = set()
            for printed, resolved in row.get("refs") or []:
                if not printed or printed in seen_printed:
                    continue
                seen_printed.add(printed)
                ref_id += 1
                con.execute(
                    """INSERT INTO treatise_refs(
                        ref_id, section_id, citation_printed, start_ref, end_ref,
                        start_verse_id, end_verse_id, resolved
                    ) VALUES (?,?,?,?,?,?,?,?)""",
                    (
                        ref_id,
                        section_id,
                        printed,
                        resolved.start_ref,
                        resolved.end_ref,
                        resolved.start_verse_id,
                        resolved.end_verse_id,
                        1 if resolved.resolved else 0,
                    ),
                )
        counts[work_id] = loaded
        warnings.add(
            "row_count",
            "info",
            work_id,
            None,
            f"{work_id} loaded {loaded} treatise sections.",
        )
        if loaded < 1:
            warnings.add(
                "empty_document",
                "error",
                work_id,
                None,
                f"No treatise sections parsed for {work_id}",
            )
    return counts


def _ingest_citations(
    con: sqlite3.Connection,
    root: Path,
    index: VerseIndex,
    warnings: Warnings,
) -> dict[str, int]:
    authors_path = root / "sources" / "jennica" / "authors.json"
    aggregations_path = root / "sources" / "jennica" / "aggregations.json"
    rows, stats, warns = parse_jennica_citations(authors_path, aggregations_path, index)
    for w in warns:
        warnings.add(w["check_name"], w["severity"], w["corpus"], w["ref"], w["detail"])
    citation_id = 0
    for row in rows:
        citation_id += 1
        con.execute(
            """INSERT INTO father_citations(
                citation_id, author_id, author_code, author_name, anf_volume, locator,
                citation_printed, start_ref, end_ref, start_verse_id, end_verse_id,
                resolved, sort_order
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                citation_id,
                row["author_id"],
                row["author_code"],
                row["author_name"],
                row["anf_volume"],
                row["locator"],
                row["citation_printed"],
                row["start_ref"],
                row["end_ref"],
                row["start_verse_id"],
                row["end_verse_id"],
                row["resolved"],
                row["sort_order"],
            ),
        )
    stat_id = 0
    for row in stats:
        stat_id += 1
        con.execute(
            """INSERT INTO father_citation_stats(
                stat_id, anf_volume, author_name, start_page, end_page,
                scripture_book, citation_count
            ) VALUES (?,?,?,?,?,?,?)""",
            (
                stat_id,
                row["anf_volume"],
                row["author_name"],
                row["start_page"],
                row["end_page"],
                row["scripture_book"],
                row["citation_count"],
            ),
        )
    warnings.add(
        "row_count",
        "info",
        "jennica-anf-verse-index",
        None,
        f"jennica verse-citation index loaded {citation_id} locator rows and {stat_id} aggregation rows. footnote.json skipped (CCEL HTML footnote ids, no Father attribution).",
    )
    return {"jennica-anf-verse-index": citation_id, "jennica-aggregations": stat_id}


def _insert_ingest_runs(con, root: Path, run_at: str, unit_count: int, proof_count: int, commentary_counts: dict, treatise_counts: dict | None = None, citation_counts: dict | None = None) -> None:
    from theology_db.manifest import all_sources

    rows_loaded_map = {
        "helloao-john-gill": commentary_counts.get("gill-exposition", 0),
        "crosswire-mhc": commentary_counts.get("henry-commentary", 0),
        "crosswire-calvincommentaries": commentary_counts.get("calvin-commentaries", 0),
        "crosswire-tdavid": commentary_counts.get("spurgeon-treasury-of-david", 0),
        "gutenberg-45001": treatise_counts.get("calvin-institutes", 0) if treatise_counts else 0,
        "gutenberg-64392": treatise_counts.get("calvin-institutes", 0) if treatise_counts else 0,
        "gutenberg-3296": treatise_counts.get("augustine-confessions", 0) if treatise_counts else 0,
        "gutenberg-274": treatise_counts.get("luther-95-theses", 0) if treatise_counts else 0,
        "gutenberg-1722": treatise_counts.get("luther-large-catechism", 0) if treatise_counts else 0,
        "gutenberg-1670": treatise_counts.get("luther-small-catechism", 0) if treatise_counts else 0,
        "gutenberg-34632": treatise_counts.get("edwards-selected-sermons", 0) if treatise_counts else 0,
        "gutenberg-45304": treatise_counts.get("augustine-city-of-god", 0) if treatise_counts else 0,
        "gutenberg-45305": treatise_counts.get("augustine-city-of-god", 0) if treatise_counts else 0,
        "ia-all-of-grace": treatise_counts.get("spurgeon-all-of-grace", 0) if treatise_counts else 0,
        "ia-lectures-students": treatise_counts.get("spurgeon-lectures", 0) if treatise_counts else 0,
        "ia-owen-mortification": treatise_counts.get("owen-mortification", 0) if treatise_counts else 0,
        "ia-owen-temptation": treatise_counts.get("owen-temptation", 0) if treatise_counts else 0,
        "ia-owen-death-of-death": treatise_counts.get("owen-death-of-death", 0) if treatise_counts else 0,
        "ia-owen-communion": treatise_counts.get("owen-communion", 0) if treatise_counts else 0,
        "ia-edwards-affections": treatise_counts.get("edwards-religious-affections", 0) if treatise_counts else 0,
        "ia-edwards-freedom-will": treatise_counts.get("edwards-freedom-of-will", 0) if treatise_counts else 0,
        "ia-augustine-doctrine": treatise_counts.get("augustine-christian-doctrine", 0) if treatise_counts else 0,
        "ia-luther-bondage": treatise_counts.get("luther-bondage-of-will", 0) if treatise_counts else 0,
        "gutenberg-77576": (
            (treatise_counts.get("clement-1-clement", 0) if treatise_counts else 0)
            + (treatise_counts.get("ignatius-epistles", 0) if treatise_counts else 0)
            + (treatise_counts.get("polycarp-philippians", 0) if treatise_counts else 0)
            + (treatise_counts.get("polycarp-martyrdom", 0) if treatise_counts else 0)
        ),
        "gutenberg-42053": treatise_counts.get("didache", 0) if treatise_counts else 0,
        "ia-anf-vol1": (
            (treatise_counts.get("justin-first-apology", 0) if treatise_counts else 0)
            + (treatise_counts.get("justin-dialogue-trypho", 0) if treatise_counts else 0)
            + (treatise_counts.get("irenaeus-against-heresies", 0) if treatise_counts else 0)
        ),
        "ia-anf-vol3": (
            (treatise_counts.get("tertullian-apology", 0) if treatise_counts else 0)
            + (treatise_counts.get("tertullian-prescription", 0) if treatise_counts else 0)
        ),
        "jennica-authors": citation_counts.get("jennica-anf-verse-index", 0) if citation_counts else 0,
        "jennica-aggregations": citation_counts.get("jennica-aggregations", 0) if citation_counts else 0,
        "jennica-license": 0,
    }
    run_id = 0
    for src in all_sources():
        run_id += 1
        loaded = rows_loaded_map.get(src.name)
        if loaded is None and src.domain == "confession":
            doc_id = src.name.replace("symbolics-", "")
            loaded = con.execute(
                "SELECT COUNT(*) FROM document_units WHERE document_id = ?", (doc_id,)
            ).fetchone()[0]
        if loaded is None and src.domain == "treatise" and treatise_counts:
            loaded = 0
        con.execute(
            """INSERT INTO ingest_runs(
                id, source, source_path, pinned_url, license, commit_sha, source_sha256,
                domain, rows_loaded, rows_excluded, notes, run_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                run_id,
                src.name,
                f"sources/{src.dest}",
                src.url,
                src.license,
                src.commit,
                src.sha256,
                src.domain,
                loaded,
                0,
                src.notes,
                run_at,
            ),
        )
    _ = unit_count, proof_count


def _write_checksums(con: sqlite3.Connection) -> None:
    works = [r[0] for r in con.execute("SELECT work_id FROM works ORDER BY work_id")]
    for work_id in works:
        n_comments = con.execute(
            "SELECT COUNT(*) FROM commentaries WHERE work_id = ?", (work_id,)
        ).fetchone()[0]
        n_treat = con.execute(
            "SELECT COUNT(*) FROM treatise_sections WHERE work_id = ?", (work_id,)
        ).fetchone()[0]
        n_cite = 0
        if work_id == "jennica-anf-verse-index":
            n_cite = con.execute("SELECT COUNT(*) FROM father_citations").fetchone()[0]
        lines: list[str] = []
        if n_comments:
            for row in con.execute(
                "SELECT range_label, start_ref, end_ref, text FROM commentaries WHERE work_id = ? ORDER BY sort_order, comment_id",
                (work_id,),
            ):
                lines.append(f"{row[0] or ''}\t{row[1] or ''}\t{row[2] or ''}\t{row[3]}\n")
        elif n_treat:
            for row in con.execute(
                "SELECT unit_kind, locator, heading, text FROM treatise_sections WHERE work_id = ? ORDER BY sort_order, section_id",
                (work_id,),
            ):
                lines.append(f"{row[0]}\t{row[1] or ''}\t{row[2] or ''}\t{row[3]}\n")
        elif n_cite:
            for row in con.execute(
                "SELECT citation_printed, author_code, locator FROM father_citations ORDER BY sort_order, citation_id",
            ):
                lines.append(f"{row[0]}\t{row[1]}\t{row[2] or ''}\n")
        else:
            doc = con.execute("SELECT document_id FROM documents WHERE work_id = ?", (work_id,)).fetchone()
            if doc:
                for row in con.execute(
                    "SELECT unit_kind, chapter_number, unit_number, text FROM document_units WHERE document_id = ? ORDER BY sort_order, unit_id",
                    (doc[0],),
                ):
                    lines.append(f"{row[0]}\t{row[1] or ''}\t{row[2] or ''}\t{row[3]}\n")
        digest = sha256_stream(lines)
        con.execute(
            "INSERT INTO content_checksums(work_id, scope, row_count, sha256) VALUES (?,?,?,?)",
            (work_id, "ALL", len(lines), digest),
        )


def _write_warnings(con: sqlite3.Connection, warnings: Warnings) -> None:
    for i, row in enumerate(warnings.rows, 1):
        con.execute(
            "INSERT INTO verification_warnings(id, check_name, severity, corpus, ref, detail) VALUES (?,?,?,?,?,?)",
            (i, *row),
        )


def _write_catalog(con: sqlite3.Connection) -> None:
    counts = {}
    for name, kind, _domain, _desc, _ex, _got in CATALOG_ROWS:
        if kind == "view":
            counts[name] = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        elif kind == "virtual":
            counts[name] = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        else:
            try:
                counts[name] = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            except sqlite3.Error:
                counts[name] = None
    for name, kind, domain, desc, example, gotchas in CATALOG_ROWS:
        con.execute(
            "INSERT INTO catalog(name, kind, domain, description, row_count, example_sql, gotchas) VALUES (?,?,?,?,?,?,?)",
            (name, kind, domain, desc, counts.get(name), example, gotchas),
        )
    # catalog row_count for catalog itself is stale until after insert; fix
    n = con.execute("SELECT COUNT(*) FROM catalog").fetchone()[0]
    con.execute("UPDATE catalog SET row_count = ? WHERE name = 'catalog'", (n,))


def _write_fts(con: sqlite3.Connection) -> None:
    con.execute(
        """INSERT INTO document_fts(document_id, unit_kind, heading, text)
           SELECT document_id, unit_kind, heading, text FROM document_units ORDER BY unit_id"""
    )
    con.execute(
        """INSERT INTO commentary_fts(work_id, start_ref, end_ref, text)
           SELECT work_id, start_ref, end_ref, text FROM commentaries ORDER BY comment_id"""
    )
    con.execute(
        """INSERT INTO treatise_fts(work_id, locator, heading, text)
           SELECT work_id, locator, heading, text FROM treatise_sections ORDER BY section_id"""
    )


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Build theology.db from pinned public-domain sources (stdlib only). --help never builds or downloads.",
    )
    p.add_argument("--root", type=Path, default=None, help="Project root holding sources/ and receiving theology.db")
    p.add_argument("--build-date", dest="build_date", default=None, help="UTC stamp written to ingest_runs.run_at")
    p.add_argument("--lean", action="store_true", help="Store commentary excerpts instead of full text")
    p.add_argument(
        "--scripture-db",
        type=Path,
        default=None,
        help="Read-only Scripture.db used to resolve verse references (default: sibling Scripture-db/Scripture.db)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    root = (args.root or default_root()).resolve()
    run_at = resolve_run_at(args.build_date)
    scripture = (args.scripture_db or default_scripture(root)).resolve()
    build_database(root, run_at, args.lean, scripture)
    return 0
