"""Pinned upstream datasets. Never a floating branch."""

from __future__ import annotations

from dataclasses import dataclass

SYMBOLICS_TAG = "v0.1.110"
SYMBOLICS_COMMIT = "a4755993d48465d6ed24f13dcf70700c5e478a4c"
GILL_URL = "https://bible.helloao.org/api/c/john-gill/complete.json"
GILL_SHA256 = "53adfaa6120408a6563cbdb033581eacc11d390a2950937c98f087c41cd984e2"
MHC_URL = "https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/MHC.zip"
MHC_SHA256 = "6bcb936873ca144e317805e5c1677940fd86e2403f7c14517752e44f25c8882b"
CALVIN_URL = "https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/CalvinCommentaries.zip"
CALVIN_SHA256 = "df66fc8c03537499ad006d069481d2c95b600887cdbd6ce75ec5d264b573192a"
TDAVID_URL = "https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/TDavid.zip"
TDAVID_SHA256 = "d0081cba094f399ceb95f372e13068a4d76814de4529bc6794eab0f2ed6e89cc"

SYMBOLICS_DOCS: tuple[tuple[str, str, str], ...] = (
    ("apostles", "apostles.json", "6c307da58fe7f1c21733da52faa2eea6ed0b37584abc7f2cbeb657f16301485c"),
    ("nicene381", "nicene381.json", "996abf65635b146d40723c15de03ae0279b829d6b870e5fccfbe30d65828ce48"),
    ("chalcedon451", "chalcedon451.json", "3ae0291196488ae93662837cf5b49ae89e0dc76ae0322ab6182098f579c10f7b"),
    ("athanasian", "athanasian.json", "52291d3b01c6888750c9e17de3c9b018b9702ba1ba873e36d1def4f5cf8644f5"),
    ("lbcf1689", "lbcf1689.json", "6835439d624359af9d2f48cd0c676f9a2f6ffa2a9125956f79afc570f558c99a"),
    ("wcf1646", "wcf1646.json", "1836c6baef1dcccf09e58ecb6d2a396540de3cd3755cee399a54114d36f6f870"),
    ("wlc", "wlc.json", "22704d6fc19c5d7f5d2e1a81402d291f70434540d84daae226cf0ba038e75114"),
    ("wsc", "wsc.json", "e22da9fb128233db5429a904eace1bd21cc450dac036524bdfa3fb8153fb2029"),
    ("belgic1561", "belgic1561.json", "8fce17f7c2426cfce9ff9ebc80ae6799a693cb88502703c9e388454ee6b716ba"),
    ("heidelberg", "heidelberg.json", "d792c9371e38739de0b18d7d6c541ee6c08d09c04eda5185a183ca33fbcd3401"),
    ("dort1619", "dort1619.json", "093d157019604ad8c5141e4d352f65cd3bb6d2f532effa171561e1c87f000131"),
)


def symbolics_url(doc_id: str) -> str:
    return f"https://symbolics.dev/downloads/v1/{doc_id}.json"


@dataclass(frozen=True)
class SourceFile:
    name: str
    url: str
    dest: str
    license: str
    commit: str
    sha256: str
    domain: str
    notes: str = ""


def all_sources() -> list[SourceFile]:
    items: list[SourceFile] = []
    for doc_id, filename, digest in SYMBOLICS_DOCS:
        items.append(
            SourceFile(
                name=f"symbolics-{doc_id}",
                url=symbolics_url(doc_id),
                dest=f"symbolics/{filename}",
                license="CC0 1.0 / public domain (symbolics.dev v1; underlying historical text public domain)",
                commit=f"{SYMBOLICS_TAG}@{SYMBOLICS_COMMIT}",
                sha256=digest,
                domain="confession",
                notes="Versioned /downloads/v1 JSON for symbolics.dev release 0.1.110",
            )
        )
    items.append(
        SourceFile(
            name="helloao-john-gill",
            url=GILL_URL,
            dest="helloao/john-gill.complete.json",
            license="Public Domain (HelloAO Free Use Bible API; CC Public Domain Mark 1.0)",
            commit="helloao-complete-2026-12-17",
            sha256=GILL_SHA256,
            domain="commentary",
            notes="John Gill Exposition; HelloAO complete.json pinned by download SHA-256",
        )
    )
    items.append(
        SourceFile(
            name="crosswire-mhc",
            url=MHC_URL,
            dest="crosswire/MHC.zip",
            license="Public Domain (CrossWire SWORD MHC; DistributionLicense=Public Domain)",
            commit="MHC-2.2-2022-08-29",
            sha256=MHC_SHA256,
            domain="commentary",
            notes="Matthew Henry Complete Commentary, CrossWire rawzip MHC.zip ModDrv=zCom4",
        )
    )
    items.append(
        SourceFile(
            name="crosswire-calvincommentaries",
            url=CALVIN_URL,
            dest="crosswire/CalvinCommentaries.zip",
            license="Public Domain (CrossWire SWORD CalvinCommentaries; DistributionLicense=Public Domain)",
            commit="CalvinCommentaries-1.1-2022-08-01",
            sha256=CALVIN_SHA256,
            domain="commentary",
            notes=(
                "John Calvin Commentaries, CrossWire rawzip CalvinCommentaries.zip ModDrv=zCom. "
                "Chapter-only in module: Psalms, Zechariah, Malachi, 1 Timothy, 2 Timothy, Titus. "
                "Not CCEL ThML and not HelloAO john-calvin."
            ),
        )
    )
    items.extend(_v2_sources())
    items.extend(_v21_sources())
    return items


def _v2_sources() -> list[SourceFile]:
    return [
        SourceFile(
            name="crosswire-tdavid",
            url=TDAVID_URL,
            dest="crosswire/TDavid.zip",
            license="Public Domain (CrossWire SWORD TDavid; DistributionLicense=Public Domain; TextSource=archive.spurgeon.org, not CCEL)",
            commit="TDavid-2.1-2022-06-05",
            sha256=TDAVID_SHA256,
            domain="commentary",
            notes="C. H. Spurgeon Treasury of David, CrossWire rawzip TDavid.zip ModDrv=zCom4. TextSource=http://archive.spurgeon.org/treasury/",
        ),
        SourceFile(
            name="gutenberg-45001",
            url="https://www.gutenberg.org/cache/epub/45001/pg45001.txt",
            dest="gutenberg/pg45001.txt",
            license="Public Domain (US; Project Gutenberg ebook 45001; original Allen translation PD; PG header/footer stripped at ingest)",
            commit="pg-45001",
            sha256="fe86f80e1fa16056f7757a255e2d568cae69f7a5003cae44d8e5bdb45d834ff1",
            domain="treatise",
            notes="Calvin Institutes of the Christian Religion vol. 1 of 2, John Allen translation",
        ),
        SourceFile(
            name="gutenberg-64392",
            url="https://www.gutenberg.org/cache/epub/64392/pg64392.txt",
            dest="gutenberg/pg64392.txt",
            license="Public Domain (US; Project Gutenberg ebook 64392; original Allen translation PD; PG header/footer stripped at ingest)",
            commit="pg-64392",
            sha256="86e4b01116810953f2021ab10bebc9ad7d0ea2b55ac968045d68144f4c9a7f56",
            domain="treatise",
            notes="Calvin Institutes of the Christian Religion vol. 2 of 2, John Allen translation",
        ),
        SourceFile(
            name="gutenberg-3296",
            url="https://www.gutenberg.org/cache/epub/3296/pg3296.txt",
            dest="gutenberg/pg3296.txt",
            license="Public Domain (US; Project Gutenberg ebook 3296; Pusey translation PD; PG header/footer stripped at ingest)",
            commit="pg-3296",
            sha256="ef3fa6267968c875def9091a1882d14b525a85bbf6996a3e2f130a775b2e22d2",
            domain="treatise",
            notes="Augustine Confessions, E. B. Pusey translation",
        ),
        SourceFile(
            name="gutenberg-274",
            url="https://www.gutenberg.org/cache/epub/274/pg274.txt",
            dest="gutenberg/pg274.txt",
            license="Public Domain (US; Project Gutenberg ebook 274; PG header/footer stripped at ingest)",
            commit="pg-274",
            sha256="edb5dbcb5363073aa8392f40ebc9696ed566dc7e4143bce23440cff1f411b1c2",
            domain="treatise",
            notes="Luther 95 Theses / Disputation on the Power and Efficacy of Indulgences",
        ),
        SourceFile(
            name="gutenberg-1722",
            url="https://www.gutenberg.org/cache/epub/1722/pg1722.txt",
            dest="gutenberg/pg1722.txt",
            license="Public Domain (US; Project Gutenberg ebook 1722; Bente and Dau Triglot 1921; PG header/footer stripped at ingest)",
            commit="pg-1722",
            sha256="a1f3497a3e9a6a3024be1419fd588098d0949db9b966108f86750ae04eefd09f",
            domain="treatise",
            notes="Luther Large Catechism, Bente and Dau translation from Triglot Concordia 1921",
        ),
        SourceFile(
            name="gutenberg-1670",
            url="https://www.gutenberg.org/cache/epub/1670/pg1670.txt",
            dest="gutenberg/pg1670.txt",
            license="Public Domain (US; Project Gutenberg ebook 1670; Robert E. Smith / Project Wittenberg; PG header/footer stripped at ingest)",
            commit="pg-1670",
            sha256="2fe33092a3cdad3504c5f2b3f4245e92145c36338a7189af4cca5d48b8e33fb8",
            domain="treatise",
            notes="Luther Small Catechism, Robert E. Smith translation hosted by Project Gutenberg",
        ),
        SourceFile(
            name="gutenberg-34632",
            url="https://www.gutenberg.org/cache/epub/34632/pg34632.txt",
            dest="gutenberg/pg34632.txt",
            license="Public Domain (US; Project Gutenberg ebook 34632; Edwards sermons PD; PG header/footer stripped at ingest)",
            commit="pg-34632",
            sha256="39f34350045b3d857222e9352a6075272236515ad77eb97769ae46e6fadf9bfa",
            domain="treatise",
            notes="Selected Sermons of Jonathan Edwards, ed. H. Norman Gardiner, including Sinners in the Hands of an Angry God",
        ),
        SourceFile(
            name="gutenberg-45304",
            url="https://www.gutenberg.org/cache/epub/45304/pg45304.txt",
            dest="gutenberg/pg45304.txt",
            license="Public Domain (US; Project Gutenberg ebook 45304; Dods edition PD; PG header/footer stripped at ingest)",
            commit="pg-45304",
            sha256="2e1c6430dac8bfa81d1a43100bc3bd22a555faa3923acf3bc77b18024788c1c0",
            domain="treatise",
            notes="Augustine City of God volume I, Marcus Dods edition",
        ),
        SourceFile(
            name="gutenberg-45305",
            url="https://www.gutenberg.org/cache/epub/45305/pg45305.txt",
            dest="gutenberg/pg45305.txt",
            license="Public Domain (US; Project Gutenberg ebook 45305; Dods edition PD; PG header/footer stripped at ingest)",
            commit="pg-45305",
            sha256="e7b77de3ce08fb02cced961afda581e88975186cf922fd265d0d3b6fe3685557",
            domain="treatise",
            notes="Augustine City of God volume II, Marcus Dods edition",
        ),
        SourceFile(
            name="ia-all-of-grace",
            url="https://archive.org/download/allofgraceearnes00spur_0/allofgraceearnes00spur_0.epub",
            dest="ia/allofgraceearnes00spur_0.epub",
            license="Public Domain (Internet Archive allofgraceearnes00spur_0, 1895 edition)",
            commit="ia-allofgraceearnes00spur_0",
            sha256="01399daca6c69762f8d976f7e9f9d2b0aaec2e10e5283f85fa8dcc874e126246",
            domain="treatise",
            notes="Spurgeon All of Grace, 1895 Internet Archive EPUB",
        ),
        SourceFile(
            name="ia-lectures-students",
            url="https://archive.org/download/lecturestomystu00spurgoog/lecturestomystu00spurgoog_djvu.txt",
            dest="ia/lecturestomystu00spurgoog_djvu.txt",
            license="Public Domain (Internet Archive lecturestomystu00spurgoog, 1877, possible-copyright-status NOT_IN_COPYRIGHT)",
            commit="ia-lecturestomystu00spurgoog",
            sha256="8961ad2fa52aad626a53d45e629d5516389a91d2049c0cc68234ea806bbdbfaa",
            domain="treatise",
            notes="Spurgeon Lectures to My Students, 1877 Google Books scan OCR",
        ),
        SourceFile(
            name="ia-owen-mortification",
            url="https://archive.org/download/owen-mortification-1668-clean/owen-mortification-1668-clean_djvu.txt",
            dest="ia/owen-mortification-1668-clean_djvu.txt",
            license="Public Domain (CC Public Domain Mark 1.0; Internet Archive owen-mortification-1668-clean)",
            commit="ia-owen-mortification-1668-clean",
            sha256="4cab3c72230969f3e77b8abecb3f02a15254d6898b441d8ca994c09ec6bec2eb",
            domain="treatise",
            notes="Owen Of the Mortification of Sin in Believers, 1668 text, CC Public Domain Mark 1.0",
        ),
        SourceFile(
            name="ia-owen-temptation",
            url="https://archive.org/download/owen-of-temptation-1658-tcp-readable-a4/owen-of-temptation-1658-tcp-readable-a4_djvu.txt",
            dest="ia/owen-of-temptation-1658-tcp-readable-a4_djvu.txt",
            license="Public Domain (CC Public Domain Mark 1.0; Internet Archive owen-of-temptation-1658-tcp-readable-a4)",
            commit="ia-owen-of-temptation-1658-tcp-readable-a4",
            sha256="c55fe08a279b1b69380462e2419b9788733228ade598e8984e00f243f25fd15a",
            domain="treatise",
            notes="Owen Of Temptation, 1658 TCP readable text, CC Public Domain Mark 1.0",
        ),
        SourceFile(
            name="ia-owen-death-of-death",
            url="https://archive.org/download/deathofdeathinde00owen_2/deathofdeathinde00owen_2_djvu.txt",
            dest="ia/deathofdeathinde00owen_2_djvu.txt",
            license="Public Domain (Internet Archive deathofdeathinde00owen_2, 1827 edition)",
            commit="ia-deathofdeathinde00owen_2",
            sha256="dc6b468236f59dfaed150a4381aab8918e8faacc0e2affa214ecb4c9fa52d83f",
            domain="treatise",
            notes="Owen The Death of Death in the Death of Christ, 1827 edition OCR",
        ),
        SourceFile(
            name="ia-owen-communion",
            url="https://archive.org/download/communionwithgo00owengoog/communionwithgo00owengoog_djvu.txt",
            dest="ia/communionwithgo00owengoog_djvu.txt",
            license="Public Domain (Internet Archive communionwithgo00owengoog, 1763, possible-copyright-status NOT_IN_COPYRIGHT)",
            commit="ia-communionwithgo00owengoog",
            sha256="0e9e540a84bb64802ed635f0cf649a0bb1197564a8e9331cd4ebc08eb4fb7e34",
            domain="treatise",
            notes="Owen Of Communion with God, 1763 Google Books scan OCR",
        ),
        SourceFile(
            name="ia-edwards-affections",
            url="https://archive.org/download/treatiseonreligi00edwarich/treatiseonreligi00edwarich_djvu.txt",
            dest="ia/treatiseonreligi00edwarich_djvu.txt",
            license="Public Domain (Internet Archive treatiseonreligi00edwarich, 1821, possible-copyright-status NOT_IN_COPYRIGHT)",
            commit="ia-treatiseonreligi00edwarich",
            sha256="21b58bcffa8609384f4ffc0200ae0e34087a0348633bda1509a55ef33e95ea06",
            domain="treatise",
            notes="Edwards Religious Affections, 1821 edition OCR",
        ),
        SourceFile(
            name="ia-edwards-freedom-will",
            url="https://archive.org/download/inquiryintomoder00edwarich/inquiryintomoder00edwarich.epub",
            dest="ia/inquiryintomoder00edwarich.epub",
            license="Public Domain (Internet Archive inquiryintomoder00edwarich, 1840, possible-copyright-status NOT_IN_COPYRIGHT)",
            commit="ia-inquiryintomoder00edwarich",
            sha256="a341b5fe69e4d18cacbfa0f645f7dfed55db4b6750d12db8ae22dc945c6a2316",
            domain="treatise",
            notes="Edwards Freedom of the Will, 1840 edition EPUB",
        ),
        SourceFile(
            name="ia-augustine-doctrine",
            url="https://archive.org/download/onchristiandoctr00dods/onchristiandoctr00dods.epub",
            dest="ia/onchristiandoctr00dods.epub",
            license="Public Domain (Internet Archive onchristiandoctr00dods, 1892 Dods)",
            commit="ia-onchristiandoctr00dods",
            sha256="ba41b9d81fd24f3d1a58ef83abbb08a743d4efa475a6ffcac8e9dbe9f7d7ff36",
            domain="treatise",
            notes="Augustine On Christian Doctrine and the Enchiridion, Marcus Dods 1892 EPUB",
        ),
        SourceFile(
            name="ia-luther-bondage",
            url="https://archive.org/download/martinlutheronbo00luth/martinlutheronbo00luth.epub",
            dest="ia/martinlutheronbo00luth.epub",
            license="Public Domain (Internet Archive martinlutheronbo00luth, Henry Cole 1823; Library of Congress unaware of copyright restrictions)",
            commit="ia-martinlutheronbo00luth",
            sha256="acb795fc9991fbbfbd9c4fb5423bb41f95244ea7f109cc6ae6f36f19b9331fcb",
            domain="treatise",
            notes="Luther Bondage of the Will, Henry Cole 1823 EPUB",
        ),
    ]


def _v21_sources() -> list[SourceFile]:
    jennica = "dee6205bf7954ecac6990ce0fa0a585d09940bf9"
    raw = f"https://raw.githubusercontent.com/jennica/jennica.github.io/{jennica}"
    return [
        SourceFile(
            name="gutenberg-77576",
            url="https://www.gutenberg.org/cache/epub/77576/pg77576.txt",
            dest="gutenberg/pg77576.txt",
            license="Public Domain (US; Project Gutenberg ebook 77576; Ante-Nicene Christian Library vol. I, T. and T. Clark 1870, Roberts and Donaldson; PG header/footer stripped at ingest; not CCEL)",
            commit="pg-77576",
            sha256="ecd34d9a0ba25db47dcac42d1a287b58e9255fb970853960266cd22d336dce27",
            domain="treatise",
            notes="Apostolic Fathers English: 1 Clement, Ignatius shorter epistles, Polycarp Philippians, Martyrdom of Polycarp",
        ),
        SourceFile(
            name="gutenberg-42053",
            url="https://www.gutenberg.org/cache/epub/42053/pg42053.txt",
            dest="gutenberg/pg42053.txt",
            license="Public Domain (US; Project Gutenberg ebook 42053; Hitchcock and Brown 1885 Didache English from Bryennios; PG header/footer stripped at ingest; not CCEL)",
            commit="pg-42053",
            sha256="2a8f41c51db5286e686f0d520c5c5d272a49e9ad940c0d99ee216e8eb89a0550",
            domain="treatise",
            notes="Didache English chapters I-XVI only; Greek transcription and editorial notes are not stored as treatise text",
        ),
        SourceFile(
            name="ia-anf-vol1",
            url="https://archive.org/download/antenicenefathers01robe/antenicenefathers01robe_djvu.txt",
            dest="ia/antenicenefathers01robe_djvu.txt",
            license="Public Domain (Internet Archive antenicenefathers01robe, Ante-Nicene Fathers vol. I 1885 Roberts-Donaldson American edition; NOT_IN_COPYRIGHT; original printed book OCR, not CCEL HTML)",
            commit="ia-antenicenefathers01robe",
            sha256="12cdc519c642b446cb4c6c3ba0bad9a2288687937975df6ca4c8b42aa6d92d84",
            domain="treatise",
            notes="Justin First Apology, Dialogue with Trypho, Irenaeus Against Heresies. Apostolic Fathers in this scan are not re-ingested (Gutenberg 77576 is used instead).",
        ),
        SourceFile(
            name="ia-anf-vol3",
            url="https://archive.org/download/antenicenefather03robeuoft/antenicenefather03robeuoft_djvu.txt",
            dest="ia/antenicenefather03robeuoft_djvu.txt",
            license="Public Domain (Internet Archive antenicenefather03robeuoft, Ante-Nicene Fathers vol. III 1885-1903; NOT_IN_COPYRIGHT; original printed book OCR, not CCEL HTML)",
            commit="ia-antenicenefather03robeuoft",
            sha256="01a0daf55852b98bd3cbc7696521fdc8ea824d60d7f20ec747c9b6197b559795",
            domain="treatise",
            notes="Tertullian Apology and Prescription Against Heretics only. Remaining Tertullian corpus in vol. III is not ingested.",
        ),
        SourceFile(
            name="jennica-authors",
            url=f"{raw}/fathers/bible/authors.json",
            dest="jennica/authors.json",
            license="MIT License (jennica/jennica.github.io Copyright (c) 2023 jennica)",
            commit=jennica,
            sha256="a1d7646e91de3719548d491fe16803d467ead3d0b24c15de97bced57b4843200",
            domain="index",
            notes="Verse-to-Father citation index only. Locators name schaff/ANF HTML paths as index keys; those HTML files are not ingested.",
        ),
        SourceFile(
            name="jennica-aggregations",
            url=f"{raw}/fathers/bible/aggregations.json",
            dest="jennica/aggregations.json",
            license="MIT License (jennica/jennica.github.io Copyright (c) 2023 jennica)",
            commit=jennica,
            sha256="11c46ba2a86b88f92f15bea027ce5de63ee1e24fc881e34e2cc40448ac744dc6",
            domain="index",
            notes="ANF volume citation counts by author and Scripture book. No prose.",
        ),
        SourceFile(
            name="jennica-license",
            url=f"{raw}/LICENSE",
            dest="jennica/LICENSE",
            license="MIT License (jennica/jennica.github.io Copyright (c) 2023 jennica)",
            commit=jennica,
            sha256="0130a2afd3c4319657927c6da04ad8f7f71e930e81425001af9b516b9cd7b92e",
            domain="license",
            notes="Upstream MIT license text for the citation index",
        ),
    ]
