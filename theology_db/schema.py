"""SQLite schema for theology.db v2."""

from __future__ import annotations

SCHEMA_SQL = """
PRAGMA encoding = 'UTF-8';
PRAGMA page_size = 4096;
PRAGMA foreign_keys = ON;
PRAGMA application_id = 1414028367; -- 'THY1'
PRAGMA user_version = 4;

CREATE TABLE authors (
    author_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    birth_year INTEGER,
    death_year INTEGER,
    era TEXT,
    tradition TEXT,
    notes TEXT
);

CREATE TABLE works (
    work_id TEXT PRIMARY KEY,
    author_id TEXT NOT NULL REFERENCES authors(author_id),
    title TEXT NOT NULL,
    year INTEGER,
    tradition TEXT,
    license TEXT NOT NULL,
    source TEXT NOT NULL,
    kind TEXT NOT NULL,
    language TEXT NOT NULL
);

CREATE TABLE documents (
    document_id TEXT PRIMARY KEY,
    work_id TEXT NOT NULL REFERENCES works(work_id),
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    short_title TEXT,
    year INTEGER,
    edition TEXT,
    tradition TEXT,
    license TEXT NOT NULL
);

CREATE TABLE document_units (
    unit_id INTEGER PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES documents(document_id),
    unit_kind TEXT NOT NULL,
    chapter_number INTEGER,
    unit_number INTEGER,
    section_number INTEGER,
    heading TEXT,
    question TEXT,
    answer TEXT,
    text TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE proof_texts (
    proof_id INTEGER PRIMARY KEY,
    unit_id INTEGER NOT NULL REFERENCES document_units(unit_id),
    citation_printed TEXT,
    osis TEXT,
    start_ref TEXT,
    end_ref TEXT,
    start_verse_id INTEGER,
    end_verse_id INTEGER,
    resolved INTEGER NOT NULL
);

CREATE TABLE commentaries (
    comment_id INTEGER PRIMARY KEY,
    work_id TEXT NOT NULL REFERENCES works(work_id),
    unit_kind TEXT NOT NULL,
    range_label TEXT,
    start_ref TEXT,
    end_ref TEXT,
    start_verse_id INTEGER,
    end_verse_id INTEGER,
    heading TEXT,
    text TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE treatise_sections (
    section_id INTEGER PRIMARY KEY,
    work_id TEXT NOT NULL REFERENCES works(work_id),
    unit_kind TEXT NOT NULL,
    book_number INTEGER,
    chapter_number INTEGER,
    section_number INTEGER,
    heading TEXT,
    locator TEXT,
    text TEXT NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE treatise_refs (
    ref_id INTEGER PRIMARY KEY,
    section_id INTEGER NOT NULL REFERENCES treatise_sections(section_id),
    citation_printed TEXT,
    start_ref TEXT,
    end_ref TEXT,
    start_verse_id INTEGER,
    end_verse_id INTEGER,
    resolved INTEGER NOT NULL
);

CREATE TABLE father_citations (
    citation_id INTEGER PRIMARY KEY,
    author_id TEXT REFERENCES authors(author_id),
    author_code TEXT NOT NULL,
    author_name TEXT NOT NULL,
    anf_volume TEXT,
    locator TEXT,
    citation_printed TEXT NOT NULL,
    start_ref TEXT,
    end_ref TEXT,
    start_verse_id INTEGER,
    end_verse_id INTEGER,
    resolved INTEGER NOT NULL,
    sort_order INTEGER NOT NULL
);

CREATE TABLE father_citation_stats (
    stat_id INTEGER PRIMARY KEY,
    anf_volume TEXT NOT NULL,
    author_name TEXT,
    start_page INTEGER,
    end_page INTEGER,
    scripture_book TEXT,
    citation_count INTEGER
);

CREATE TABLE topics (
    topic_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    source_document_id TEXT,
    notes TEXT
);

CREATE TABLE topic_aliases (
    alias TEXT PRIMARY KEY,
    topic_id TEXT NOT NULL REFERENCES topics(topic_id)
);

CREATE TABLE catalog (
    name TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    domain TEXT NOT NULL,
    description TEXT NOT NULL,
    row_count INTEGER,
    example_sql TEXT,
    gotchas TEXT
);

CREATE TABLE ingest_runs (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    source_path TEXT,
    pinned_url TEXT,
    license TEXT,
    commit_sha TEXT,
    source_sha256 TEXT,
    domain TEXT,
    rows_loaded INTEGER,
    rows_excluded INTEGER,
    notes TEXT,
    run_at TEXT NOT NULL
);

CREATE TABLE verification_warnings (
    id INTEGER PRIMARY KEY,
    check_name TEXT NOT NULL,
    severity TEXT NOT NULL,
    corpus TEXT,
    ref TEXT,
    detail TEXT NOT NULL
);

CREATE TABLE content_checksums (
    work_id TEXT NOT NULL,
    scope TEXT NOT NULL,
    row_count INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    PRIMARY KEY (work_id, scope)
);

CREATE VIRTUAL TABLE document_fts USING fts5(
    document_id,
    unit_kind,
    heading,
    text,
    tokenize = 'unicode61'
);

CREATE VIRTUAL TABLE commentary_fts USING fts5(
    work_id,
    start_ref,
    end_ref,
    text,
    tokenize = 'unicode61'
);

CREATE VIRTUAL TABLE treatise_fts USING fts5(
    work_id,
    locator,
    heading,
    text,
    tokenize = 'unicode61'
);

CREATE INDEX document_units_doc ON document_units (document_id, sort_order);
CREATE INDEX proof_texts_unit ON proof_texts (unit_id);
CREATE INDEX proof_texts_start_ref ON proof_texts (start_ref);
CREATE INDEX proof_texts_start_verse ON proof_texts (start_verse_id);
CREATE INDEX commentaries_work ON commentaries (work_id, sort_order);
CREATE INDEX commentaries_start_ref ON commentaries (start_ref);
CREATE INDEX commentaries_start_verse ON commentaries (start_verse_id);
CREATE INDEX commentaries_range ON commentaries (start_verse_id, end_verse_id);
CREATE INDEX treatise_sections_work ON treatise_sections (work_id, sort_order);
CREATE INDEX treatise_refs_section ON treatise_refs (section_id);
CREATE INDEX treatise_refs_start_ref ON treatise_refs (start_ref);
CREATE INDEX treatise_refs_start_verse ON treatise_refs (start_verse_id);
CREATE INDEX father_citations_author ON father_citations (author_code, sort_order);
CREATE INDEX father_citations_start_ref ON father_citations (start_ref);
CREATE INDEX father_citations_start_verse ON father_citations (start_verse_id);
CREATE INDEX father_citations_volume ON father_citations (anf_volume);

CREATE VIEW v_works AS
SELECT
    w.work_id,
    w.title,
    w.year,
    w.tradition,
    w.license,
    w.source,
    w.kind,
    w.language,
    a.author_id,
    a.name AS author,
    a.birth_year,
    a.death_year,
    a.era,
    a.tradition AS author_tradition
FROM works w
JOIN authors a ON a.author_id = w.author_id;

CREATE VIEW v_commentary AS
SELECT
    c.comment_id,
    c.work_id,
    w.title AS work,
    a.name AS author,
    w.year,
    w.tradition,
    w.license,
    c.unit_kind,
    c.range_label,
    c.start_ref,
    c.end_ref,
    c.start_verse_id,
    c.end_verse_id,
    c.heading,
    c.text
FROM commentaries c
JOIN works w ON w.work_id = c.work_id
JOIN authors a ON a.author_id = w.author_id;

CREATE VIEW v_confession_section AS
SELECT
    u.unit_id,
    d.document_id,
    d.title AS document,
    d.kind,
    w.work_id,
    w.title AS work,
    a.name AS author,
    w.year,
    COALESCE(d.tradition, w.tradition) AS tradition,
    d.license,
    u.unit_kind,
    u.chapter_number,
    u.unit_number,
    u.section_number,
    u.heading,
    u.question,
    u.answer,
    u.text
FROM document_units u
JOIN documents d ON d.document_id = u.document_id
JOIN works w ON w.work_id = d.work_id
JOIN authors a ON a.author_id = w.author_id;

CREATE VIEW v_proof_text AS
SELECT
    p.proof_id,
    p.unit_id,
    d.document_id,
    d.title AS document,
    a.name AS author,
    w.title AS work,
    w.year,
    COALESCE(d.tradition, w.tradition) AS tradition,
    d.license,
    u.unit_kind,
    u.chapter_number,
    u.unit_number,
    u.heading,
    p.citation_printed,
    p.osis,
    p.start_ref,
    p.end_ref,
    p.start_verse_id,
    p.end_verse_id,
    p.resolved
FROM proof_texts p
JOIN document_units u ON u.unit_id = p.unit_id
JOIN documents d ON d.document_id = u.document_id
JOIN works w ON w.work_id = d.work_id
JOIN authors a ON a.author_id = w.author_id;

CREATE VIEW v_treatise_section AS
SELECT
    s.section_id,
    s.work_id,
    w.title AS work,
    a.name AS author,
    w.year,
    w.tradition,
    w.license,
    s.unit_kind,
    s.book_number,
    s.chapter_number,
    s.section_number,
    s.heading,
    s.locator,
    s.text
FROM treatise_sections s
JOIN works w ON w.work_id = s.work_id
JOIN authors a ON a.author_id = w.author_id;

CREATE VIEW v_treatise_ref AS
SELECT
    r.ref_id,
    r.section_id,
    s.work_id,
    w.title AS work,
    a.name AS author,
    w.year,
    w.tradition,
    w.license,
    s.locator,
    s.heading,
    r.citation_printed,
    r.start_ref,
    r.end_ref,
    r.start_verse_id,
    r.end_verse_id,
    r.resolved
FROM treatise_refs r
JOIN treatise_sections s ON s.section_id = r.section_id
JOIN works w ON w.work_id = s.work_id
JOIN authors a ON a.author_id = w.author_id;

CREATE VIEW v_father_citation AS
SELECT
    c.citation_id,
    c.author_id,
    c.author_code,
    c.author_name,
    a.name AS author,
    a.era,
    a.tradition AS author_tradition,
    c.anf_volume,
    c.locator,
    c.citation_printed,
    c.start_ref,
    c.end_ref,
    c.start_verse_id,
    c.end_verse_id,
    c.resolved
FROM father_citations c
LEFT JOIN authors a ON a.author_id = c.author_id;

CREATE VIEW v_ante_nicene_section AS
SELECT
    s.section_id,
    s.work_id,
    w.title AS work,
    a.name AS author,
    w.year,
    w.tradition,
    w.license,
    s.unit_kind,
    s.book_number,
    s.chapter_number,
    s.section_number,
    s.heading,
    s.locator,
    s.text
FROM treatise_sections s
JOIN works w ON w.work_id = s.work_id
JOIN authors a ON a.author_id = w.author_id
WHERE w.tradition LIKE 'Patristic / Ante-Nicene%';
"""

CATALOG_ROWS: list[tuple[str, str, str, str, str, str]] = [
    (
        "catalog",
        "table",
        "core",
        "Directory of every table and view, with gotchas and example SQL. Start here.",
        "SELECT name, description, gotchas FROM catalog;",
        "Read catalog before guessing column names.",
    ),
    (
        "authors",
        "table",
        "core",
        "Human theological witnesses: name, birth/death years, era, tradition. These are authors of commentary and confession, never Scripture itself.",
        "SELECT author_id, name, era, tradition FROM authors ORDER BY name;",
        "Anonymous creeds use a corporate or traditional author row.",
    ),
    (
        "works",
        "table",
        "core",
        "One row per ingested work. Join works.author_id to authors. Every commentary and confession record is attributable through this table.",
        "SELECT work_id, title, year, tradition, license FROM works;",
        "license is the rights statement for the ingested text stream.",
    ),
    (
        "documents",
        "table",
        "confession",
        "Creed, confession, and catechism documents. document_id matches the symbolics.dev v1 id (wcf1646, lbcf1689, heidelberg, ...).",
        "SELECT document_id, title, year, edition FROM documents;",
        "documents.work_id joins works for author/license/tradition.",
    ),
    (
        "document_units",
        "table",
        "confession",
        "Structured units: creed clauses, confession paragraphs, catechism questions, and source prose prefaces. text is never an empty string.",
        "SELECT document_id, unit_kind, chapter_number, unit_number, heading, text FROM document_units WHERE document_id = 'wcf1646' ORDER BY sort_order;",
        "For catechisms, question and answer are also stored separately; text concatenates them.",
    ),
    (
        "proof_texts",
        "table",
        "confession",
        "Scripture proof-text citations mapped to canonical USFM refs and Scripture.verses.verse_id. Ranges are stored as start/end, not exploded.",
        "SELECT citation_printed, start_ref, end_ref, start_verse_id, resolved FROM proof_texts WHERE start_ref = 'ROM.8.28';",
        "Join start_ref to Scripture.verses.ref, or start_verse_id to Scripture.verses.verse_id. Unresolved citations stay in this table with resolved = 0 and are also logged in verification_warnings.",
    ),
    (
        "commentaries",
        "table",
        "commentary",
        "Verse-indexed commentary (Gill, Henry, Calvin, Spurgeon Treasury of David). A row may cover a verse, a range, a chapter introduction, or a book introduction.",
        "SELECT work_id, start_ref, end_ref, heading, text FROM commentaries WHERE start_ref = 'JHN.3.16';",
        "Join start_verse_id to Scripture.verses.verse_id. Range coverage is start_verse_id <= Scripture.verses.verse_id <= end_verse_id. Book and chapter introductions are keyed to the first verse of that book or chapter, so filter unit_kind when you want verse comments only (verse, passage). CrossWire CalvinCommentaries is chapter-only for Psalms, Zechariah, Malachi, 1-2 Timothy, and Titus. Treasury of David covers the Psalms.",
    ),
    (
        "topics",
        "table",
        "core",
        "Topic labels taken from source chapter and Lord's Day headings, plus document short titles. No generated doctrinal essays.",
        "SELECT topic_id, name, source_document_id FROM topics ORDER BY name;",
        "Topics are navigational labels from the source documents.",
    ),
    (
        "topic_aliases",
        "table",
        "core",
        "Alternate names for topics and documents (WCF, 2LCF, HC, ...).",
        "SELECT alias, topic_id FROM topic_aliases;",
        "Aliases come from source metadata.",
    ),
    (
        "document_fts",
        "virtual",
        "confession",
        "FTS5 over creed, confession, and catechism unit text.",
        "SELECT document_id, snippet(document_fts, 3, '[', ']', '...', 12) FROM document_fts WHERE document_fts MATCH 'justification' LIMIT 10;",
        "FTS5 MATCH is case-insensitive.",
    ),
    (
        "commentary_fts",
        "virtual",
        "commentary",
        "FTS5 over commentary text (Gill, Henry, Calvin).",
        "SELECT work_id, start_ref, snippet(commentary_fts, 3, '[', ']', '...', 12) FROM commentary_fts WHERE commentary_fts MATCH 'propitiation' LIMIT 10;",
        "FTS5 MATCH is case-insensitive. Default build stores full commentary text; --lean stores excerpts.",
    ),
    (
        "content_checksums",
        "table",
        "core",
        "Deterministic SHA-256 of ordered content streams per work. Independent of SQLite file layout.",
        "SELECT work_id, scope, row_count, sha256 FROM content_checksums ORDER BY work_id;",
        "verify_theology_db.py recomputes these hashes.",
    ),
    (
        "ingest_runs",
        "table",
        "core",
        "Provenance for every pinned upstream file: URL, commit/tag, license, download SHA-256, row counts. source_path is relative to the repo root; run_at is the pinned build stamp.",
        "SELECT source, commit_sha, source_sha256, rows_loaded, run_at FROM ingest_runs;",
        "run_at is not wall-clock time.",
    ),
    (
        "verification_warnings",
        "table",
        "core",
        "Every discrepancy, unmapped reference, empty source row, and coverage gap logged at build time.",
        "SELECT severity, check_name, corpus, ref, detail FROM verification_warnings ORDER BY id;",
        "Gaps are recorded here rather than filled in.",
    ),
    (
        "v_works",
        "view",
        "core",
        "Works pre-joined to authors so LLMs see author, date, tradition, and license without guessing joins.",
        "SELECT work_id, title, author, year, tradition, license FROM v_works;",
        "Use this view to separate human witnesses from Scripture.",
    ),
    (
        "v_commentary",
        "view",
        "commentary",
        "Commentary rows with author, work, year, tradition, and license. Join start_ref or start_verse_id to Scripture.verses.",
        "ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture; SELECT s.ref, s.kjv, c.author, c.work, c.tradition, c.license, c.text FROM Scripture.v_verse s JOIN v_commentary c ON c.start_verse_id = s.verse_id WHERE s.ref = 'ROM.8.1';",
        "Open Scripture.db read-only. ATTACH path is relative to a sibling Scripture-db checkout; substitute the local Scripture.db path. Range comments may start before the verse of interest; also test start_verse_id <= s.verse_id AND end_verse_id >= s.verse_id.",
    ),
    (
        "v_confession_section",
        "view",
        "confession",
        "Confession, creed, and catechism units with author, work, tradition, and license.",
        "SELECT document, chapter_number, unit_number, heading, text, author, tradition, license FROM v_confession_section WHERE document_id = 'wsc' AND unit_number = 1;",
        "Human confessional text, not Scripture.",
    ),
    (
        "v_proof_text",
        "view",
        "confession",
        "Proof texts with document attribution and canonical start/end refs.",
        "ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture; SELECT p.document, p.chapter_number, p.unit_number, p.citation_printed, s.ref, s.kjv FROM v_proof_text p JOIN Scripture.v_verse s ON s.verse_id = p.start_verse_id WHERE p.document_id = 'wcf1646' AND p.start_ref = 'ROM.3.25';",
        "start_ref joins Scripture.verses.ref; start_verse_id joins Scripture.verses.verse_id. Expand a range with Scripture.verses.verse_id BETWEEN start_verse_id AND end_verse_id.",
    ),
    (
        "treatise_sections",
        "table",
        "treatise",
        "Hierarchical sections of treatises, sermons, and catechisms (Calvin Institutes, Owen, Edwards, Augustine, Luther, Spurgeon). text is never an empty string.",
        "SELECT work_id, locator, heading, substr(text,1,200) FROM treatise_sections WHERE work_id = 'calvin-institutes' ORDER BY sort_order LIMIT 10;",
        "Join work_id to works. These rows are human theological witnesses, not Scripture.",
    ),
    (
        "treatise_refs",
        "table",
        "treatise",
        "Scripture citations extracted from treatise_sections when a printed reference could be resolved onto Scripture.verses.",
        "SELECT citation_printed, start_ref, end_ref, resolved FROM treatise_refs WHERE start_ref = 'JHN.3.16';",
        "Unresolved printed citations stay with resolved = 0. Join start_verse_id to Scripture.verses.verse_id.",
    ),
    (
        "treatise_fts",
        "virtual",
        "treatise",
        "FTS5 over treatise, sermon, and catechism section text.",
        "SELECT work_id, locator, snippet(treatise_fts, 3, '[', ']', '...', 12) FROM treatise_fts WHERE treatise_fts MATCH 'justification' LIMIT 10;",
        "FTS5 MATCH is case-insensitive.",
    ),
    (
        "v_treatise_section",
        "view",
        "treatise",
        "Treatise sections pre-joined to author, work, year, tradition, and license so local LLMs can distinguish human witnesses from Scripture.",
        "SELECT author, work, year, tradition, license, locator, heading, text FROM v_treatise_section WHERE work_id = 'calvin-institutes' AND chapter_number = 1 LIMIT 5;",
        "Human theological text, not Scripture. Filter by author or work_id.",
    ),
    (
        "v_treatise_ref",
        "view",
        "treatise",
        "Treatise Scripture citations with author, work, tradition, license, and canonical refs.",
        "ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture; SELECT t.author, t.work, t.locator, t.citation_printed, s.ref, s.kjv FROM v_treatise_ref t JOIN Scripture.v_verse s ON s.verse_id = t.start_verse_id WHERE t.start_ref = 'ROM.3.25' LIMIT 10;",
        "Open Scripture.db read-only. ATTACH path is relative to a sibling Scripture-db checkout; substitute the local Scripture.db path.",
    ),
    (
        "father_citations",
        "table",
        "patristic",
        "MIT-licensed verse-to-Father citation index from jennica/jennica.github.io fathers/bible/authors.json. Keys are NT verses; values are ANF volume locators. No CCEL prose is stored. fathers/schaff HTML is not ingested.",
        "ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture; SELECT s.ref, s.kjv, c.author_name, c.author_code, c.anf_volume, c.locator FROM Scripture.verses s JOIN father_citations c ON c.start_verse_id = s.verse_id WHERE s.ref = 'JHN.1.1' LIMIT 20;",
        "Join start_ref to Scripture.verses.ref or start_verse_id to Scripture.verses.verse_id. locator is a factual index pointer (schaff/ANF-.. path) from the MIT JSON, not a CCEL text excerpt. footnote.json was skipped.",
    ),
    (
        "father_citation_stats",
        "table",
        "patristic",
        "Volume-level citation counts from jennica aggregations.json (author, ANF volume, Scripture book, n).",
        "SELECT anf_volume, author_name, scripture_book, citation_count FROM father_citation_stats WHERE author_name = 'Justin Martyr' ORDER BY citation_count DESC;",
        "Summary counts, not verse-level. MIT License.",
    ),
    (
        "v_father_citation",
        "view",
        "patristic",
        "Verse-to-Father citations with optional author table join. Use this to hang Ante-Nicene citations on Scripture.db.",
        "ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture; SELECT s.ref, s.kjv, v.author_name, v.author_tradition, v.anf_volume FROM Scripture.v_verse s JOIN v_father_citation v ON v.start_verse_id = s.verse_id WHERE s.ref = 'ROM.1.17' AND v.resolved = 1 LIMIT 20;",
        "Open Scripture.db read-only. ATTACH path is relative to a sibling Scripture-db checkout; substitute the local Scripture.db path. Many Fathers in the index have no ingested treatise text in this database.",
    ),
    (
        "v_ante_nicene_section",
        "view",
        "patristic",
        "Treatise sections whose works are tagged Patristic / Ante-Nicene (including Tertullian Prescription, Montanist era).",
        "SELECT author, work, year, tradition, license, locator, substr(text,1,200) FROM v_ante_nicene_section WHERE work_id = 'clement-1-clement' LIMIT 5;",
        "Human theological witnesses, not Scripture. Tertullian Prescription is tagged Montanist era. Athanasius On the Incarnation was skipped (1891 IA OCR too noisy).",
    ),
]
