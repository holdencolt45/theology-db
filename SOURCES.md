# Pinned upstream datasets for theology.db v1.1

Every fetch uses an exact URL. Git sources are pinned to a commit SHA.
Versioned HTTP dumps are pinned by release tag and raw download SHA-256.
Downloads land in `sources/` (not tracked in git). The builder refuses a
file whose SHA-256 does not match this list.

v1.1 ingest is 100% Public Domain / CC0 1.0 (builder MIT). No ShareAlike,
no NC, no EULA, no missing license.

## Creeds, confessions, and catechisms

symbolics.dev (SVRBC)
  release  v0.1.110
  commit   a4755993d48465d6ed24f13dcf70700c5e478a4c  (GitLab svrbc/symbolics.dev)
  base     https://symbolics.dev/downloads/v1/
  license  CC0 1.0 (compilation); underlying historic texts are public domain
  files    apostles.json nicene381.json chalcedon451.json athanasian.json
           lbcf1689.json wcf1646.json wlc.json wsc.json
           belgic1561.json heidelberg.json dort1619.json

Document editions ingested (as identified by the source JSON):

- Apostles' Creed — King's printers' folio, 1662
- Nicene Creed — King's printers' folio, 1662 (`nicene381`)
- Chalcedonian Definition — Philip Schaff translation, 1877
- Athanasian Creed — as printed in An Orthodox Catechism, 1680
- Second London Baptist Confession — fifth edition, 1720 (`lbcf1689`)
- Westminster Confession of Faith — third edition, 1647, with Scripture proofs (`wcf1646`)
- Westminster Larger Catechism and Shorter Catechism — Bostock printing, 1649
- Belgic Confession, Heidelberg Catechism, Canons of Dort — Reformed Dutch Church English, Constitution 1840

Download SHA-256:

    6c307da58fe7f1c21733da52faa2eea6ed0b37584abc7f2cbeb657f16301485c  apostles.json
    996abf65635b146d40723c15de03ae0279b829d6b870e5fccfbe30d65828ce48  nicene381.json
    3ae0291196488ae93662837cf5b49ae89e0dc76ae0322ab6182098f579c10f7b  chalcedon451.json
    52291d3b01c6888750c9e17de3c9b018b9702ba1ba873e36d1def4f5cf8644f5  athanasian.json
    6835439d624359af9d2f48cd0c676f9a2f6ffa2a9125956f79afc570f558c99a  lbcf1689.json
    1836c6baef1dcccf09e58ecb6d2a396540de3cd3755cee399a54114d36f6f870  wcf1646.json
    22704d6fc19c5d7f5d2e1a81402d291f70434540d84daae226cf0ba038e75114  wlc.json
    e22da9fb128233db5429a904eace1bd21cc450dac036524bdfa3fb8153fb2029  wsc.json
    8fce17f7c2426cfce9ff9ebc80ae6799a693cb88502703c9e388454ee6b716ba  belgic1561.json
    d792c9371e38739de0b18d7d6c541ee6c08d09c04eda5185a183ca33fbcd3401  heidelberg.json
    093d157019604ad8c5141e4d352f65cd3bb6d2f532effa171561e1c87f000131  dort1619.json

## Verse-indexed commentaries

HelloAO Lab Free Use Bible API — John Gill
  url      https://bible.helloao.org/api/c/john-gill/complete.json
  date     2026-12-17 (HTTP Last-Modified)
  sha256   53adfaa6120408a6563cbdb033581eacc11d390a2950937c98f087c41cd984e2
  license  Public Domain (commentary metadata: CC Public Domain Mark 1.0)
  work     John Gill, Exposition of the Old and New Testaments

CrossWire SWORD — Matthew Henry Complete Commentary (MHC)
  url      https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/MHC.zip
  sha256   6bcb936873ca144e317805e5c1677940fd86e2403f7c14517752e44f25c8882b
  version  2.2 (SwordVersionDate 2022-08-29)
  driver   zCom4 (CompressType=ZIP, BlockType=BOOK, Versification=KJV)
  license  Public Domain (mods.d/mhc.conf DistributionLicense=Public Domain;
           CrossWire ModInfo Distribution License = Public Domain;
           About: Public Domain--Copy Freely)
  work     Matthew Henry, Commentary on the Whole Bible
  dest     sources/crosswire/MHC.zip

CrossWire SWORD — CalvinCommentaries
  url      https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/CalvinCommentaries.zip
  sha256   df66fc8c03537499ad006d069481d2c95b600887cdbd6ce75ec5d264b573192a
  version  1.1 (SwordVersionDate 2022-08-01)
  driver   zCom (CompressType=ZIP, BlockType=BOOK, Versification=KJV)
  license  Public Domain (mods.d/calvincommentaries.conf DistributionLicense=Public Domain;
           CrossWire ModInfo Distribution License = Public Domain)
  work     John Calvin, Commentaries (Calvin Translation Society English)
  dest     sources/crosswire/CalvinCommentaries.zip
  notes    Direct CrossWire module only. Not CCEL ThML. Not HelloAO john-calvin.

### CalvinCommentaries coverage (logged, not filled)

The SWORD module lists commentary on many books but is **chapter-only**
(not verse-by-verse) for these books (the five groups named in the v1.1
gate: Psalms, Zechariah, Malachi, 1–2 Timothy, Titus):

    Psalms
    Zechariah
    Malachi
    1 Timothy
    2 Timothy
    Titus

Those books are written to `verification_warnings` with check_name
`calvin_chapter_only`. Books Calvin never commented, or that this module
omits (for example Judges through Song of Solomon, Acts, Revelation), are
logged as `coverage_gap`. v1.1 does not backfill those holes from CCEL or
HelloAO.

## Scripture.db join target (not ingested)

theology.db does not copy Scripture text. Builds resolve citations against
a frozen read-only Scripture.db (SHA-256
`41b11e8842cba6af5e262a8028a5ec97aa2d8571b1c24d53c4613a3f9dec072a`).
Canonical keys:

    commentaries.start_ref / proof_texts.start_ref     = Scripture.verses.ref     (USFM, e.g. GEN.1.1)
    commentaries.start_verse_id / proof_texts.start_verse_id = Scripture.verses.verse_id

## Deferred until a verified PD / CC0 / MIT / CC BY 4.0 dump is pinned

Matthew Poole, English Annotations (printed 1683–1685, public domain as a
historical work). The BibleSupport e-Sword module used in an earlier draft
has no verified electronic-text grant (site EULA). Not ingested in v1.1.

Geneva 1599 marginal notes (historical notes are public domain in principle).
CrossWire module `Geneva` has Distribution License = null and a modernised
uncredited spelling. Not ingested in v1.1.

## Not included (later queue)

Calvin's Institutes, Spurgeon, John Owen, Jonathan Edwards, Augustine, Luther.
