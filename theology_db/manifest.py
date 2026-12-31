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
    return items
