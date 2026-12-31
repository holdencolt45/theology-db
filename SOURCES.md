# Pinned upstream datasets for theology.db v2.1

Every fetch uses an exact URL. Git sources are pinned to a commit SHA.
Versioned HTTP dumps are pinned by release tag and raw download SHA-256.
Downloads land in `sources/` (not tracked in git). The builder refuses a
file whose SHA-256 does not match this list.

v2.1 ingest is Public Domain / CC0 1.0 / CC Public Domain Mark 1.0 / MIT
(builder MIT). No ShareAlike, no NC, no EULA, no missing license, no
restricted electronic-library website editions of the Fathers.

## Creeds, confessions, and catechisms

symbolics.dev (SVRBC)
  release  v0.1.110
  commit   a4755993d48465d6ed24f13dcf70700c5e478a4c  (GitLab svrbc/symbolics.dev)
  base     https://symbolics.dev/downloads/v1/
  license  CC0 1.0 (compilation); underlying historic texts are public domain
  files    apostles.json nicene381.json chalcedon451.json athanasian.json
           lbcf1689.json wcf1646.json wlc.json wsc.json
           belgic1561.json heidelberg.json dort1619.json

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
  sha256   53adfaa6120408a6563cbdb033581eacc11d390a2950937c98f087c41cd984e2
  license  Public Domain (commentary metadata: CC Public Domain Mark 1.0)

CrossWire SWORD — Matthew Henry Complete Commentary (MHC)
  url      https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/MHC.zip
  sha256   6bcb936873ca144e317805e5c1677940fd86e2403f7c14517752e44f25c8882b
  license  Public Domain (DistributionLicense=Public Domain)

CrossWire SWORD — CalvinCommentaries
  url      https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/CalvinCommentaries.zip
  sha256   df66fc8c03537499ad006d069481d2c95b600887cdbd6ce75ec5d264b573192a
  license  Public Domain (DistributionLicense=Public Domain)
  notes    Direct CrossWire module only. Not CCEL ThML. Not HelloAO john-calvin.

CrossWire SWORD — TDavid (Spurgeon Treasury of David)
  url      https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/TDavid.zip
  sha256   d0081cba094f399ceb95f372e13068a4d76814de4529bc6794eab0f2ed6e89cc
  version  2.1 (SwordVersionDate 2022-06-05)
  driver   zCom4
  license  Public Domain (DistributionLicense=Public Domain;
           TextSource=http://archive.spurgeon.org/treasury/ ; not CCEL)
  dest     sources/crosswire/TDavid.zip

## Treatises (Project Gutenberg, PG headers/footers stripped at ingest)

    fe86f80e1fa16056f7757a255e2d568cae69f7a5003cae44d8e5bdb45d834ff1  pg45001.txt
    86e4b01116810953f2021ab10bebc9ad7d0ea2b55ac968045d68144f4c9a7f56  pg64392.txt
    ef3fa6267968c875def9091a1882d14b525a85bbf6996a3e2f130a775b2e22d2  pg3296.txt
    edb5dbcb5363073aa8392f40ebc9696ed566dc7e4143bce23440cff1f411b1c2  pg274.txt
    a1f3497a3e9a6a3024be1419fd588098d0949db9b966108f86750ae04eefd09f  pg1722.txt
    2fe33092a3cdad3504c5f2b3f4245e92145c36338a7189af4cca5d48b8e33fb8  pg1670.txt
    39f34350045b3d857222e9352a6075272236515ad77eb97769ae46e6fadf9bfa  pg34632.txt
    2e1c6430dac8bfa81d1a43100bc3bd22a555faa3923acf3bc77b18024788c1c0  pg45304.txt
    e7b77de3ce08fb02cced961afda581e88975186cf922fd265d0d3b6fe3685557  pg45305.txt

- 45001 + 64392 Calvin Institutes, John Allen translation
- 3296 Augustine Confessions, E. B. Pusey
- 45304 + 45305 Augustine City of God, Marcus Dods
- 274 Luther 95 Theses
- 1670 Luther Small Catechism, Robert E. Smith (Gutenberg US PD ebook)
- 1722 Luther Large Catechism, Bente and Dau (Triglot 1921)
- 34632 Edwards Selected Sermons (includes Sinners in the Hands of an Angry God)

URLs: https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt

## Treatises (Internet Archive)

    01399daca6c69762f8d976f7e9f9d2b0aaec2e10e5283f85fa8dcc874e126246  allofgraceearnes00spur_0.epub
    8961ad2fa52aad626a53d45e629d5516389a91d2049c0cc68234ea806bbdbfaa  lecturestomystu00spurgoog_djvu.txt
    4cab3c72230969f3e77b8abecb3f02a15254d6898b441d8ca994c09ec6bec2eb  owen-mortification-1668-clean_djvu.txt
    c55fe08a279b1b69380462e2419b9788733228ade598e8984e00f243f25fd15a  owen-of-temptation-1658-tcp-readable-a4_djvu.txt
    dc6b468236f59dfaed150a4381aab8918e8faacc0e2affa214ecb4c9fa52d83f  deathofdeathinde00owen_2_djvu.txt
    0e9e540a84bb64802ed635f0cf649a0bb1197564a8e9331cd4ebc08eb4fb7e34  communionwithgo00owengoog_djvu.txt
    21b58bcffa8609384f4ffc0200ae0e34087a0348633bda1509a55ef33e95ea06  treatiseonreligi00edwarich_djvu.txt
    a341b5fe69e4d18cacbfa0f645f7dfed55db4b6750d12db8ae22dc945c6a2316  inquiryintomoder00edwarich.epub
    ba41b9d81fd24f3d1a58ef83abbb08a743d4efa475a6ffcac8e9dbe9f7d7ff36  onchristiandoctr00dods.epub
    acb795fc9991fbbfbd9c4fb5423bb41f95244ea7f109cc6ae6f36f19b9331fcb  martinlutheronbo00luth.epub

- Spurgeon All of Grace (1895 EPUB)
- Spurgeon Lectures to My Students (1877 OCR; NOT_IN_COPYRIGHT)
- Owen Mortification (CC Public Domain Mark 1.0)
- Owen Of Temptation (CC Public Domain Mark 1.0)
- Owen Death of Death (1827 OCR)
- Owen Communion with God (1763 OCR; NOT_IN_COPYRIGHT)
- Edwards Religious Affections (1821 OCR; NOT_IN_COPYRIGHT)
- Edwards Freedom of the Will (1840 EPUB; NOT_IN_COPYRIGHT)
- Augustine On Christian Doctrine and Enchiridion (Dods 1892 EPUB)
- Luther Bondage of the Will (Cole 1823 EPUB; LoC unaware of restrictions)

## Ante-Nicene Fathers (v2.1)

Project Gutenberg 77576 — The writings of the Apostolic Fathers
  url      https://www.gutenberg.org/cache/epub/77576/pg77576.txt
  sha256   ecd34d9a0ba25db47dcac42d1a287b58e9255fb970853960266cd22d336dce27
  license  Public Domain (US)
  notes    Ante-Nicene Christian Library vol. I, T. and T. Clark 1870,
           Roberts and Donaldson. Ingested: 1 Clement, Ignatius shorter
           epistles, Polycarp to the Philippians, Martyrdom of Polycarp.

Project Gutenberg 42053 — Teaching of the Twelve Apostles
  url      https://www.gutenberg.org/cache/epub/42053/pg42053.txt
  sha256   2a8f41c51db5286e686f0d520c5c5d272a49e9ad940c0d99ee216e8eb89a0550
  license  Public Domain (US)
  notes    Hitchcock and Brown 1885 English from Bryennios. English
           chapters I-XVI only.

Internet Archive antenicenefathers01robe — ANF vol. I 1885 OCR
  url      https://archive.org/download/antenicenefathers01robe/antenicenefathers01robe_djvu.txt
  sha256   12cdc519c642b446cb4c6c3ba0bad9a2288687937975df6ca4c8b42aa6d92d84
  license  Public Domain / NOT_IN_COPYRIGHT
  notes    Printed 1885 Roberts-Donaldson American edition OCR (not a
           website scrape). Ingested: Justin First Apology, Dialogue with
           Trypho, Irenaeus Against Heresies.

Internet Archive antenicenefather03robeuoft — ANF vol. III OCR
  url      https://archive.org/download/antenicenefather03robeuoft/antenicenefather03robeuoft_djvu.txt
  sha256   01a0daf55852b98bd3cbc7696521fdc8ea824d60d7f20ec747c9b6197b559795
  license  Public Domain / NOT_IN_COPYRIGHT
  notes    Tertullian Apology and Prescription Against Heretics only.

jennica/jennica.github.io fathers/bible (MIT)
  commit   dee6205bf7954ecac6990ce0fa0a585d09940bf9
  authors.json      a1d7646e91de3719548d491fe16803d467ead3d0b24c15de97bced57b4843200
  aggregations.json 11c46ba2a86b88f92f15bea027ce5de63ee1e24fc881e34e2cc40448ac744dc6
  LICENSE           0130a2afd3c4319657927c6da04ad8f7f71e930e81425001af9b516b9cd7b92e
  notes    Verse-to-Father citation index only. Locators name ANF HTML
           paths as index keys; those HTML files are not ingested.
           footnote.json skipped. fathers/schaff/ skipped.

## Scripture.db join target (not ingested)

theology.db does not copy Scripture text. Builds resolve citations against
a frozen read-only Scripture.db (SHA-256
`41b11e8842cba6af5e262a8028a5ec97aa2d8571b1c24d53c4613a3f9dec072a`).

## Deferred until a verified PD / CC0 / MIT / CC BY 4.0 dump is pinned

Matthew Poole, English Annotations — BibleSupport e-Sword EULA. Not ingested.

Geneva 1599 marginal notes — CrossWire Geneva Distribution License is null.

CrossWire Institutes, SME, JOMortSin, JOCommGod, JEAffections, JESermons,
Concord — `.conf` TextSource points at a restricted electronic-library site.
Not ingested.

Athanasius, On the Incarnation (Archibald Robertson 1891, IA
stathanasiusonth00athauoft) — skipped: scan OCR is too noisy for a
clean treatise ingest.

jennica fathers/schaff HTML — 1999 Wayback scrape of ccel.org/fathers2.
Not ingested.

jennica fathers/bible/footnote.json — maps restricted-site footnote HTML
ids to verses with no Father attribution. Not ingested.
