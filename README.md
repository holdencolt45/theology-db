# theology.db v2.1

A local, deterministic SQLite companion to Scripture.db. It stores historic
creeds and confessions, proof-text citations, verse-indexed commentaries, and
classic treatises/sermons as **human theological witnesses**, clearly
attributed by author, work, date, tradition, and license. It does not contain
Bible verse text.

Builder code is MIT License, Copyright (c) 2026 Holden Wilson. Every ingested
upstream source is Public Domain, CC0 1.0, CC Public Domain Mark 1.0, or MIT.
See `LICENSE`, `LICENSES.md`, and `NOTICE`.

## Canonical join keys

Every Scripture citation is stored two ways, matching Scripture.db:

    start_ref / end_ref           USFM text id, e.g. GEN.1.1, ROM.3.25
    start_verse_id / end_verse_id INTEGER keys, e.g. 1001001

Join `start_ref` to `Scripture.verses.ref`, or `start_verse_id` to
`Scripture.verses.verse_id`. A range covers
`Scripture.verses.verse_id BETWEEN start_verse_id AND end_verse_id`.

Open Scripture.db read-only:

    ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture;

Substitute the local path to your frozen Scripture.db. Never attach it writable.

## Why `theology.db` and `sources/` are not in git

Both are generated, and both are rebuilt by the build script:

- **Size.** `theology.db` is well over GitHub's 100 MiB per-file limit.
- **Licenses.** Upstream texts are Public Domain or CC0 1.0 only (see
  `LICENSES.md`). The repo ships the toolchain, pinned URLs and checksums
  (`SOURCES.md`), and attribution (`NOTICE`, `LICENSES.md`); each build
  fetches the texts directly from those pinned upstream sources.
- **Verification.** `theology.db.sha256` and the `content_checksums` table
  let anyone confirm that their own build matches.

## Build (Python 3 standard library only)

Building `theology.db` requires **only Python 3's standard library: no AI and
no third-party packages**.

    python3 build_theology_db.py
    python3 verify_theology_db.py --scripture-db ../Scripture-db/Scripture.db
    python3 -m unittest discover -s tests -v

`build_theology_db.py` downloads the pinned files listed in `SOURCES.md` into
`sources/`, writes `theology.db`, VACUUMs, chmod 444, and writes
`theology.db.sha256`.

Options (`python3 build_theology_db.py --help`):

    --root PATH           project root holding sources/ and receiving theology.db
    --build-date ISO_UTC  fixed UTC stamp written to ingest_runs.run_at
    --lean                store commentary excerpts (~800 characters) instead of full text
    --scripture-db PATH   read-only Scripture.db used to resolve verse references

Default `run_at` is `2026-12-30T00:00:00Z`, also overridable with
`SOURCE_DATE_EPOCH`. `--help` never downloads or builds.

The default build stores full commentary text.

The builder refuses a download whose SHA-256 does not match `SOURCES.md`.
`ingest_runs.source_path` is stored relative to the repo root (`sources/...`),
never as an absolute local path.

## Verification: two layers

1. **Content layer (`content_checksums`).** SHA-256 of the ordered text stream
   per work. `verify_theology_db.py` opens theology.db read-only
   (`mode=ro&immutable=1`), recomputes those hashes, checks NULL-not-empty-string
   hygiene, and, with `--scripture-db`, ATTACHes Scripture.db read-only to
   confirm every stored verse id and ref resolves.
2. **Whole-file seal (`theology.db.sha256`).** Standard `sha256sum` format after
   VACUUM. Because `ingest_runs.source_path` is relative and `ingest_runs.run_at`
   is a pinned build stamp, two builds from the same sources on the **same
   SQLite version** are byte-for-byte identical.

## v2.1 corpus

Preserves 100% of v2 (which preserved v1.1):

- symbolics.dev CC0 creeds, confessions, and catechisms (11 documents)
- HelloAO John Gill (CC Public Domain Mark 1.0)
- CrossWire MHC — Matthew Henry (Public Domain)
- CrossWire CalvinCommentaries — John Calvin (Public Domain)
- v2 treatises: Calvin Institutes, Spurgeon, Owen, Edwards, Augustine, Luther

Adds Ante-Nicene Fathers from non-CCEL Public Domain editions, plus an MIT
verse-citation index:

- Clement of Rome, *1 Clement* (Gutenberg 77576, ANCL 1870)
- Ignatius of Antioch, genuine shorter *Epistles* (same)
- Polycarp, *Epistle to the Philippians* and *Martyrdom of Polycarp* (same)
- *Didache* (Gutenberg 42053, Hitchcock and Brown 1885)
- Justin Martyr, *First Apology* and *Dialogue with Trypho* (IA ANF vol. I 1885 OCR)
- Irenaeus, *Against Heresies* (IA ANF vol. I 1885 OCR)
- Tertullian, *Apology* and *Prescription Against Heretics* (IA ANF vol. III 1885 OCR; Prescription is Montanist era)
- jennica/jennica.github.io `fathers/bible/authors.json` MIT verse-to-Father index (no CCEL prose; `fathers/schaff/` HTML is not ingested)

Skipped: Athanasius *On the Incarnation* (1891 Robertson IA OCR too noisy);
jennica `footnote.json` (CCEL HTML footnote ids, no Father attribution);
jennica `fathers/schaff/` (1999 Wayback scrape of ccel.org/fathers2).

The v2 treatises remain:

- John Calvin, *Institutes of the Christian Religion* (John Allen; Gutenberg 45001+64392)
- C. H. Spurgeon, *Treasury of David* (CrossWire TDavid, TextSource=archive.spurgeon.org)
- C. H. Spurgeon, *All of Grace* (IA 1895 EPUB)
- C. H. Spurgeon, *Lectures to My Students* (IA 1877 OCR)
- John Owen, *Mortification of Sin*, *Of Temptation*, *Death of Death*, *Communion with God*
- Jonathan Edwards, *Religious Affections*, *Freedom of the Will*, *Selected Sermons* (includes *Sinners*)
- Augustine, *Confessions* (Pusey), *City of God* (Dods), *On Christian Doctrine* and *Enchiridion* (Dods 1892)
- Martin Luther, *95 Theses*, *Small Catechism*, *Large Catechism* (Bente/Dau 1921), *Bondage of the Will* (Cole 1823)

CrossWire CalvinCommentaries is **chapter-only** for Psalms, Zechariah,
Malachi, 1 Timothy, 2 Timothy, and Titus. Those holes are logged in
`verification_warnings` and are not filled from CCEL or HelloAO.

Deferred until a direct Public Domain / CC0 / MIT / CC BY 4.0 dump is pinned:

- Matthew Poole, *English Annotations*
- Geneva 1599 marginal notes

Skipped CrossWire Institutes, SME, Owen/Edwards genbooks, and Concord because
their `.conf` files set `TextSource=CCEL`.

## Query

    sqlite3 theology.db "SELECT name, description FROM catalog"

    sqlite3 theology.db "SELECT author, work, tradition, license, unit_kind, text FROM v_commentary WHERE start_ref = 'JHN.1.1' AND work_id = 'gill-exposition' AND unit_kind = 'verse'"

    sqlite3 theology.db "SELECT document, unit_number, question, answer FROM v_confession_section WHERE document_id = 'wsc' AND unit_number = 1"

    sqlite3 theology.db "SELECT author, work, locator, substr(text,1,240) FROM v_treatise_section WHERE work_id = 'calvin-institutes' LIMIT 5"

    sqlite3 theology.db "SELECT snippet(treatise_fts, 3, '[', ']', '...', 12) FROM treatise_fts WHERE treatise_fts MATCH 'justification' LIMIT 5"

    sqlite3 theology.db "SELECT snippet(commentary_fts, 3, '[', ']', '...', 12) FROM commentary_fts WHERE commentary_fts MATCH 'propitiation' LIMIT 5"

    sqlite3 theology.db "SELECT author, work, tradition, license, locator, substr(text,1,200) FROM v_ante_nicene_section WHERE work_id = 'clement-1-clement' LIMIT 3"

    sqlite3 theology.db "SELECT author_name, anf_volume, start_ref, locator FROM v_father_citation WHERE start_ref = 'JHN.1.1' LIMIT 8"

Study join:

    sqlite3
    ATTACH DATABASE 'file:theology.db?mode=ro&immutable=1' AS theology;
    ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture;
    SELECT s.ref, s.kjv, c.author, c.work, c.license, c.text
    FROM Scripture.v_verse s
    JOIN theology.v_commentary c
      ON s.verse_id BETWEEN c.start_verse_id AND c.end_verse_id
    WHERE s.ref = 'ROM.8.1';

Father citation join:

    sqlite3
    ATTACH DATABASE 'file:theology.db?mode=ro&immutable=1' AS theology;
    ATTACH DATABASE 'file:../Scripture-db/Scripture.db?mode=ro&immutable=1' AS Scripture;
    SELECT s.ref, s.kjv, f.author_name, f.anf_volume, f.locator
    FROM Scripture.v_verse s
    JOIN theology.v_father_citation f ON f.start_verse_id = s.verse_id
    WHERE s.ref = 'JHN.1.1' AND f.resolved = 1
    LIMIT 20;

`catalog` lists every table and view with example SQL and gotchas.

## Layout

    build_theology_db.py
    verify_theology_db.py
    theology_db/          library (schema, parsers, assemble, verify)
    tests/
    sources/              downloaded on build, not tracked in git
    theology.db           built locally, not tracked in git
    theology.db.sha256    tracked whole-file seal
    LICENSE LICENSES.md NOTICE SOURCES.md README.md
