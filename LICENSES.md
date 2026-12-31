# Licenses and attribution — theology.db v2.1

Builder code, schema, tests, and documentation in this repository are
MIT License, Copyright (c) 2026 Holden Wilson. See `LICENSE`. Git commits
are authored as `hwilson <hwilson@5nerds.us>`.

## Licensing decision

Every upstream source ingested into `theology.db` is strictly Public
Domain, CC0 1.0, MIT, permissive CC BY 4.0, or CC Public Domain Mark 1.0.
ShareAlike (CC BY-SA), non-commercial (NC), missing/ambiguous licenses,
site EULAs, and CCEL electronic editions are intentionally excluded.

That decision is why v2 does **not** ingest:

- CrossWire `Institutes`, `SME`, `JOMortSin`, `JOCommGod`, `JOChrist`,
  `JOGlory`, `JEAffections`, `JESermons`, `Concord` (`TextSource=CCEL`)
- `samueldotj/bible-commentaries` (no repository license)
- Matthew Poole via BibleSupport e-Sword modules
- Geneva 1599 notes via CrossWire `Geneva` (Distribution License = null)
- CrossWire `Luther` (includes Graebner 1949 Galatians translation)

## Verified upstream table

Status is PASS after a live fetch on 2026-12-30.

Corpus / component | Source | Pinned ref / checksum | License | Status
--- | --- | --- | --- | ---
Creeds (11 JSON) | symbolics.dev v0.1.110 | commit a4755993d48465d6ed24f13dcf70700c5e478a4c | CC0 1.0 / PD | PASS
John Gill | HelloAO complete.json | 53adfaa6120408a6563cbdb033581eacc11d390a2950937c98f087c41cd984e2 | PD / CC PDM 1.0 | PASS
Matthew Henry | CrossWire MHC.zip | 6bcb936873ca144e317805e5c1677940fd86e2403f7c14517752e44f25c8882b | PD | PASS
Calvin Commentaries | CrossWire CalvinCommentaries.zip | df66fc8c03537499ad006d069481d2c95b600887cdbd6ce75ec5d264b573192a | PD | PASS
Spurgeon Treasury of David | CrossWire TDavid.zip | d0081cba094f399ceb95f372e13068a4d76814de4529bc6794eab0f2ed6e89cc | PD (archive.spurgeon.org; not CCEL) | PASS
Calvin Institutes Allen vol 1 | Gutenberg 45001 | fe86f80e1fa16056f7757a255e2d568cae69f7a5003cae44d8e5bdb45d834ff1 | PD (US) | PASS
Calvin Institutes Allen vol 2 | Gutenberg 64392 | 86e4b01116810953f2021ab10bebc9ad7d0ea2b55ac968045d68144f4c9a7f56 | PD (US) | PASS
Augustine Confessions Pusey | Gutenberg 3296 | ef3fa6267968c875def9091a1882d14b525a85bbf6996a3e2f130a775b2e22d2 | PD (US) | PASS
Luther 95 Theses | Gutenberg 274 | edb5dbcb5363073aa8392f40ebc9696ed566dc7e4143bce23440cff1f411b1c2 | PD (US) | PASS
Luther Large Catechism | Gutenberg 1722 | a1f3497a3e9a6a3024be1419fd588098d0949db9b966108f86750ae04eefd09f | PD (US; Triglot 1921) | PASS
Luther Small Catechism | Gutenberg 1670 | 2fe33092a3cdad3504c5f2b3f4245e92145c36338a7189af4cca5d48b8e33fb8 | PD (US) | PASS
Edwards Selected Sermons | Gutenberg 34632 | 39f34350045b3d857222e9352a6075272236515ad77eb97769ae46e6fadf9bfa | PD (US) | PASS
Augustine City of God I | Gutenberg 45304 | 2e1c6430dac8bfa81d1a43100bc3bd22a555faa3923acf3bc77b18024788c1c0 | PD (US) | PASS
Augustine City of God II | Gutenberg 45305 | e7b77de3ce08fb02cced961afda581e88975186cf922fd265d0d3b6fe3685557 | PD (US) | PASS
Spurgeon All of Grace | IA allofgraceearnes00spur_0 1895 EPUB | 01399daca6c69762f8d976f7e9f9d2b0aaec2e10e5283f85fa8dcc874e126246 | PD | PASS
Spurgeon Lectures | IA lecturestomystu00spurgoog 1877 | 8961ad2fa52aad626a53d45e629d5516389a91d2049c0cc68234ea806bbdbfaa | PD / NOT_IN_COPYRIGHT | PASS
Owen Mortification | IA owen-mortification-1668-clean | 4cab3c72230969f3e77b8abecb3f02a15254d6898b441d8ca994c09ec6bec2eb | CC Public Domain Mark 1.0 | PASS
Owen Temptation | IA owen-of-temptation-1658-tcp-readable-a4 | c55fe08a279b1b69380462e2419b9788733228ade598e8984e00f243f25fd15a | CC Public Domain Mark 1.0 | PASS
Owen Death of Death | IA deathofdeathinde00owen_2 1827 | dc6b468236f59dfaed150a4381aab8918e8faacc0e2affa214ecb4c9fa52d83f | PD | PASS
Owen Communion | IA communionwithgo00owengoog 1763 | 0e9e540a84bb64802ed635f0cf649a0bb1197564a8e9331cd4ebc08eb4fb7e34 | PD / NOT_IN_COPYRIGHT | PASS
Edwards Affections | IA treatiseonreligi00edwarich 1821 | 21b58bcffa8609384f4ffc0200ae0e34087a0348633bda1509a55ef33e95ea06 | PD / NOT_IN_COPYRIGHT | PASS
Edwards Freedom of Will | IA inquiryintomoder00edwarich 1840 EPUB | a341b5fe69e4d18cacbfa0f645f7dfed55db4b6750d12db8ae22dc945c6a2316 | PD / NOT_IN_COPYRIGHT | PASS
Augustine Doctrine + Enchiridion | IA onchristiandoctr00dods 1892 EPUB | ba41b9d81fd24f3d1a58ef83abbb08a743d4efa475a6ffcac8e9dbe9f7d7ff36 | PD | PASS
Luther Bondage of the Will | IA martinlutheronbo00luth Cole 1823 EPUB | acb795fc9991fbbfbd9c4fb5423bb41f95244ea7f109cc6ae6f36f19b9331fcb | PD | PASS
1 Clement / Ignatius / Polycarp / Martyrdom | Gutenberg 77576 ANCL 1870 | ecd34d9a0ba25db47dcac42d1a287b58e9255fb970853960266cd22d336dce27 | PD (US) | PASS
Didache Hitchcock-Brown | Gutenberg 42053 | 2a8f41c51db5286e686f0d520c5c5d272a49e9ad940c0d99ee216e8eb89a0550 | PD (US) | PASS
Justin First Apology, Dialogue, Irenaeus | IA antenicenefathers01robe 1885 OCR | 12cdc519c642b446cb4c6c3ba0bad9a2288687937975df6ca4c8b42aa6d92d84 | PD / NOT_IN_COPYRIGHT | PASS
Tertullian Apology + Prescription | IA antenicenefather03robeuoft 1885 OCR | 01a0daf55852b98bd3cbc7696521fdc8ea824d60d7f20ec747c9b6197b559795 | PD / NOT_IN_COPYRIGHT | PASS
jennica verse-citation index authors.json | jennica/jennica.github.io dee6205bf7954ecac6990ce0fa0a585d09940bf9 | a1d7646e91de3719548d491fe16803d467ead3d0b24c15de97bced57b4843200 | MIT | PASS
jennica aggregations.json | same commit | 11c46ba2a86b88f92f15bea027ce5de63ee1e24fc881e34e2cc40448ac744dc6 | MIT | PASS
Builder / schema / tests / docs | this repository | — | MIT | PASS

Scripture.db is not ingested. Builds resolve citations against a frozen
read-only Scripture.db (SHA-256
`41b11e8842cba6af5e262a8028a5ec97aa2d8571b1c24d53c4613a3f9dec072a`).
