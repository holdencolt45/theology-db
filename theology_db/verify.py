"""Read-only verification of theology.db."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from theology_db.assemble import default_root, default_scripture, sqlite_ro_uri
from theology_db.textutil import sha256_file, sha256_stream

TEXT_COLUMNS = {
    "authors": ["author_id", "name", "era", "tradition", "notes"],
    "works": ["work_id", "author_id", "title", "tradition", "license", "source", "kind", "language"],
    "documents": ["document_id", "work_id", "kind", "title", "short_title", "edition", "tradition", "license"],
    "document_units": ["document_id", "unit_kind", "heading", "question", "answer", "text"],
    "proof_texts": ["citation_printed", "osis", "start_ref", "end_ref"],
    "commentaries": ["work_id", "unit_kind", "range_label", "start_ref", "end_ref", "heading", "text"],
    "treatise_sections": ["work_id", "unit_kind", "heading", "locator", "text"],
    "treatise_refs": ["citation_printed", "start_ref", "end_ref"],
    "father_citations": ["author_id", "author_code", "author_name", "anf_volume", "locator", "citation_printed", "start_ref", "end_ref"],
    "father_citation_stats": ["anf_volume", "author_name", "scripture_book"],
    "topics": ["topic_id", "name", "source_document_id", "notes"],
    "topic_aliases": ["alias", "topic_id"],
    "catalog": ["name", "kind", "domain", "description", "example_sql", "gotchas"],
    "ingest_runs": ["source", "source_path", "pinned_url", "license", "commit_sha", "source_sha256", "domain", "notes", "run_at"],
    "verification_warnings": ["check_name", "severity", "corpus", "ref", "detail"],
    "content_checksums": ["work_id", "scope", "sha256"],
}

EXPECTED_DOCUMENTS = {
    "apostles",
    "nicene381",
    "chalcedon451",
    "athanasian",
    "lbcf1689",
    "wcf1646",
    "wlc",
    "wsc",
    "belgic1561",
    "heidelberg",
    "dort1619",
}

EXPECTED_WORKS = {
    "gill-exposition",
    "henry-commentary",
    "calvin-commentaries",
    "spurgeon-treasury-of-david",
}

EXPECTED_TREATISES = {
    "calvin-institutes",
    "spurgeon-all-of-grace",
    "spurgeon-lectures",
    "owen-mortification",
    "owen-temptation",
    "owen-death-of-death",
    "owen-communion",
    "edwards-religious-affections",
    "edwards-freedom-of-will",
    "edwards-selected-sermons",
    "augustine-confessions",
    "augustine-city-of-god",
    "augustine-christian-doctrine",
    "luther-95-theses",
    "luther-small-catechism",
    "luther-large-catechism",
    "luther-bondage-of-will",
    "clement-1-clement",
    "ignatius-epistles",
    "polycarp-philippians",
    "polycarp-martyrdom",
    "didache",
    "justin-first-apology",
    "justin-dialogue-trypho",
    "irenaeus-against-heresies",
    "tertullian-apology",
    "tertullian-prescription",
}


class VerifyError(Exception):
    pass


def verify_database(db_path: Path, scripture_db: Path | None, sha_path: Path | None = None) -> list[str]:
    notes: list[str] = []
    if not db_path.is_file():
        raise VerifyError(f"missing database {db_path}")
    digest = sha256_file(db_path)
    if sha_path is None:
        sha_path = db_path.with_name("theology.db.sha256")
    if sha_path.is_file():
        line = sha_path.read_text(encoding="utf-8").strip()
        expected = line.split()[0]
        if expected != digest:
            raise VerifyError(f"file hash mismatch: sha256 file {expected} vs actual {digest}")
        notes.append(f"file sha256 OK {digest}")
    else:
        notes.append(f"file sha256 {digest} (no detached seal found)")

    con = sqlite3.connect(sqlite_ro_uri(db_path), uri=True)
    con.row_factory = sqlite3.Row
    try:
        _check_empty_strings(con)
        _check_required(con)
        _check_checksums(con)
        _check_ingest(con)
        if scripture_db is not None:
            _check_scripture(con, scripture_db)
        notes.append("internal checks OK")
    finally:
        con.close()
    return notes


def _check_empty_strings(con: sqlite3.Connection) -> None:
    for table, cols in TEXT_COLUMNS.items():
        for col in cols:
            n = con.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {col} = ''"
            ).fetchone()[0]
            if n:
                raise VerifyError(f"{table}.{col} has {n} empty strings")
            n2 = con.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {col} IS NOT NULL AND {col} != TRIM({col})"
            ).fetchone()
            # TRIM in SQLite only strips spaces, not all whitespace; still useful
            if n2[0]:
                raise VerifyError(f"{table}.{col} has {n2[0]} untrimmed values")


def _check_required(con: sqlite3.Connection) -> None:
    docs = {r[0] for r in con.execute("SELECT document_id FROM documents")}
    missing = EXPECTED_DOCUMENTS - docs
    if missing:
        raise VerifyError(f"missing documents: {sorted(missing)}")
    works = {r[0] for r in con.execute("SELECT work_id FROM commentaries")}
    missing_w = EXPECTED_WORKS - works
    if missing_w:
        raise VerifyError(f"missing commentary works: {sorted(missing_w)}")
    for work_id in EXPECTED_WORKS:
        n = con.execute("SELECT COUNT(*) FROM commentaries WHERE work_id = ?", (work_id,)).fetchone()[0]
        if n < 1:
            raise VerifyError(f"{work_id} has no commentary rows")
    treatises = {r[0] for r in con.execute("SELECT DISTINCT work_id FROM treatise_sections")}
    missing_t = EXPECTED_TREATISES - treatises
    if missing_t:
        raise VerifyError(f"missing treatise works: {sorted(missing_t)}")
    for work_id in EXPECTED_TREATISES:
        n = con.execute("SELECT COUNT(*) FROM treatise_sections WHERE work_id = ?", (work_id,)).fetchone()[0]
        if n < 1:
            raise VerifyError(f"{work_id} has no treatise sections")
    n_tfts = con.execute("SELECT COUNT(*) FROM treatise_fts").fetchone()[0]
    n_t = con.execute("SELECT COUNT(*) FROM treatise_sections").fetchone()[0]
    if n_tfts != n_t:
        raise VerifyError(f"treatise_fts {n_tfts} != treatise_sections {n_t}")
    n_cite = con.execute("SELECT COUNT(*) FROM father_citations").fetchone()[0]
    if n_cite < 1000:
        raise VerifyError(f"too few father_citations: {n_cite}")
    n_ante = con.execute("SELECT COUNT(*) FROM v_ante_nicene_section").fetchone()[0]
    if n_ante < 20:
        raise VerifyError(f"too few Ante-Nicene treatise sections: {n_ante}")
    n_units = con.execute("SELECT COUNT(*) FROM document_units").fetchone()[0]
    if n_units < 100:
        raise VerifyError(f"too few document units: {n_units}")
    n_proofs = con.execute("SELECT COUNT(*) FROM proof_texts").fetchone()[0]
    if n_proofs < 100:
        raise VerifyError(f"too few proof texts: {n_proofs}")
    n_cat = con.execute("SELECT COUNT(*) FROM catalog").fetchone()[0]
    if n_cat < 10:
        raise VerifyError("catalog is incomplete")
    n_fts = con.execute("SELECT COUNT(*) FROM commentary_fts").fetchone()[0]
    n_c = con.execute("SELECT COUNT(*) FROM commentaries").fetchone()[0]
    if n_fts != n_c:
        raise VerifyError(f"commentary_fts {n_fts} != commentaries {n_c}")
    n_dfts = con.execute("SELECT COUNT(*) FROM document_fts").fetchone()[0]
    if n_dfts != n_units:
        raise VerifyError(f"document_fts {n_dfts} != document_units {n_units}")


def _check_checksums(con: sqlite3.Connection) -> None:
    works = [r[0] for r in con.execute("SELECT work_id FROM works ORDER BY work_id")]
    stored = {
        r["work_id"]: r
        for r in con.execute("SELECT work_id, scope, row_count, sha256 FROM content_checksums")
    }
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
        rec = stored.get(work_id)
        if rec is None:
            raise VerifyError(f"missing content checksum for {work_id}")
        if rec["sha256"] != digest or rec["row_count"] != len(lines):
            raise VerifyError(f"content checksum mismatch for {work_id}")


def _check_ingest(con: sqlite3.Connection) -> None:
    n = con.execute("SELECT COUNT(*) FROM ingest_runs").fetchone()[0]
    if n < 30:
        raise VerifyError(f"ingest_runs too small: {n}")
    for row in con.execute("SELECT source_path, pinned_url, run_at FROM ingest_runs"):
        path = row["source_path"] or ""
        if path.startswith("/") or path.startswith("file:"):
            raise VerifyError(f"absolute source_path stored: {path}")
        if not row["run_at"]:
            raise VerifyError("ingest_runs.run_at missing")
        if not row["pinned_url"]:
            raise VerifyError("ingest_runs.pinned_url missing")


def _check_scripture(con: sqlite3.Connection, scripture_db: Path) -> None:
    if not scripture_db.is_file():
        raise VerifyError(f"Scripture.db not found: {scripture_db}")
    uri = sqlite_ro_uri(scripture_db)
    con.execute(f"ATTACH DATABASE '{uri}' AS Scripture")
    try:
        n = con.execute("SELECT COUNT(*) FROM Scripture.verses").fetchone()[0]
        if n != 31102:
            raise VerifyError(f"Scripture.verses count {n} != 31102")
        unresolved_proofs = con.execute(
            """
            SELECT COUNT(*) FROM proof_texts p
            WHERE p.resolved = 1 AND (
                p.start_verse_id IS NULL
                OR NOT EXISTS (SELECT 1 FROM Scripture.verses v WHERE v.verse_id = p.start_verse_id)
                OR (p.end_verse_id IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.verse_id = p.end_verse_id
                ))
                OR (p.start_ref IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.ref = p.start_ref
                ))
            )
            """
        ).fetchone()[0]
        if unresolved_proofs:
            raise VerifyError(f"{unresolved_proofs} resolved proof texts fail Scripture join")
        unresolved_comments = con.execute(
            """
            SELECT COUNT(*) FROM commentaries c
            WHERE c.start_verse_id IS NOT NULL AND (
                NOT EXISTS (SELECT 1 FROM Scripture.verses v WHERE v.verse_id = c.start_verse_id)
                OR (c.start_ref IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.ref = c.start_ref
                ))
                OR (c.end_verse_id IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.verse_id = c.end_verse_id
                ))
            )
            """
        ).fetchone()[0]
        if unresolved_comments:
            raise VerifyError(f"{unresolved_comments} commentary rows fail Scripture join")
        unresolved_treatise = con.execute(
            """
            SELECT COUNT(*) FROM treatise_refs r
            WHERE r.resolved = 1 AND (
                r.start_verse_id IS NULL
                OR NOT EXISTS (SELECT 1 FROM Scripture.verses v WHERE v.verse_id = r.start_verse_id)
                OR (r.end_verse_id IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.verse_id = r.end_verse_id
                ))
                OR (r.start_ref IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.ref = r.start_ref
                ))
            )
            """
        ).fetchone()[0]
        if unresolved_treatise:
            raise VerifyError(f"{unresolved_treatise} resolved treatise refs fail Scripture join")
        unresolved_fathers = con.execute(
            """
            SELECT COUNT(*) FROM father_citations c
            WHERE c.resolved = 1 AND (
                c.start_verse_id IS NULL
                OR NOT EXISTS (SELECT 1 FROM Scripture.verses v WHERE v.verse_id = c.start_verse_id)
                OR (c.start_ref IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM Scripture.verses v WHERE v.ref = c.start_ref
                ))
            )
            """
        ).fetchone()[0]
        if unresolved_fathers:
            raise VerifyError(f"{unresolved_fathers} resolved father_citations fail Scripture join")
        row_f = con.execute(
            """
            SELECT s.ref, c.author_code
            FROM Scripture.verses s
            JOIN father_citations c ON c.start_verse_id = s.verse_id
            WHERE s.ref = 'JHN.1.1'
            LIMIT 1
            """
        ).fetchone()
        if row_f is None:
            raise VerifyError("ATTACH join on JHN.1.1 returned no father_citations")
        # ATTACH join smoke test
        row = con.execute(
            """
            SELECT s.ref, c.work_id
            FROM Scripture.verses s
            JOIN commentaries c ON c.start_verse_id = s.verse_id
            WHERE s.ref = 'GEN.1.1'
            LIMIT 1
            """
        ).fetchone()
        if row is None:
            # GEN.1.1 should exist in at least Gill or Henry
            raise VerifyError("ATTACH join on GEN.1.1 returned no commentary")
        row2 = con.execute(
            """
            SELECT p.start_ref, v.ref
            FROM proof_texts p
            JOIN Scripture.verses v ON v.verse_id = p.start_verse_id
            WHERE p.resolved = 1
            LIMIT 1
            """
        ).fetchone()
        if row2 is None:
            raise VerifyError("ATTACH join on proof_texts returned no row")
        # stored refs that claim resolution must match verses.ref
        mismatch = con.execute(
            """
            SELECT COUNT(*) FROM commentaries c
            JOIN Scripture.verses v ON v.verse_id = c.start_verse_id
            WHERE c.start_ref IS NOT NULL AND c.start_ref != v.ref
            """
        ).fetchone()[0]
        if mismatch:
            raise VerifyError(f"{mismatch} commentary start_ref values disagree with Scripture.verses.ref")
    finally:
        con.execute("DETACH DATABASE Scripture")


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Verify theology.db read-only. --help never rebuilds.",
    )
    p.add_argument("--root", type=Path, default=None, help="Project root containing theology.db")
    p.add_argument("--db", type=Path, default=None, help="Path to theology.db")
    p.add_argument(
        "--scripture-db",
        type=Path,
        default=None,
        help="Read-only Scripture.db for ATTACH DATABASE reference checks",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    root = (args.root or default_root()).resolve()
    db_path = (args.db or (root / "theology.db")).resolve()
    scripture = args.scripture_db
    if scripture is None:
        candidate = default_scripture(root)
        scripture = candidate if candidate.is_file() else None
    else:
        scripture = scripture.resolve()
    try:
        notes = verify_database(db_path, scripture, root / "theology.db.sha256")
    except VerifyError as exc:
        print(f"VERIFY FAIL: {exc}")
        return 1
    for line in notes:
        print(line)
    if scripture is None:
        print("Scripture ATTACH checks skipped (no --scripture-db)")
    else:
        print(f"ATTACH DATABASE OK against {scripture.name}")
    print("VERIFY OK")
    return 0
