# Licenses and attribution — theology.db

Builder code, schema, tests, and documentation in this repository are
MIT License, Copyright (c) 2026 Holden Wilson. See `LICENSE`. Git commits
are authored as `hwilson <hwilson@5nerds.us>`.

## Licensing decision

Every upstream source ingested into `theology.db` is strictly Public
Domain, CC0 1.0, MIT, or permissive CC BY 4.0. ShareAlike (CC BY-SA),
non-commercial (NC), missing/ambiguous licenses, and site EULAs are
intentionally excluded.

That decision is why v1.1 does **not** ingest:

- `samueldotj/bible-commentaries` (no repository license; mixed dump)
- Matthew Poole via BibleSupport e-Sword modules (site EULA / no verified
  electronic-text grant)
- Geneva 1599 notes via CrossWire `Geneva` (Distribution License = null)
- John Calvin via CCEL ThML or HelloAO `john-calvin` (CCEL electronic
  editions carry a non-profit / republish EULA)

Matthew Poole's *English Annotations* (1683–85) and the 1599 Geneva
marginal notes remain historically public-domain works. They are deferred
until a direct upstream dump with an explicit Public Domain / CC0 / MIT /
CC BY 4.0 grant is pinned.

## Verified upstream table

Status is PASS after a live fetch on 2026-12-30.

Corpus / component | Source | Pinned ref / checksum | License | Attribution | Status
--- | --- | --- | --- | --- | ---
Creeds, confessions, catechisms (11 JSON) | symbolics.dev / GitLab `svrbc/symbolics.dev` `downloads/v1` | tag v0.1.110, commit `a4755993d48465d6ed24f13dcf70700c5e478a4c` | CC0 1.0 (compilation); historic texts Public Domain | SVRBC / symbolics.dev | PASS
John Gill Exposition | HelloAO Free Use Bible API `john-gill` complete.json | URL `https://bible.helloao.org/api/c/john-gill/complete.json`, SHA-256 `53adfaa6120408a6563cbdb033581eacc11d390a2950937c98f087c41cd984e2` | Public Domain (API `licenseUrl` = CC Public Domain Mark 1.0) | John Gill; HelloAO packaging | PASS
Matthew Henry Complete Commentary | CrossWire SWORD `MHC.zip` | URL `https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/MHC.zip`, SHA-256 `6bcb936873ca144e317805e5c1677940fd86e2403f7c14517752e44f25c8882b`, module version 2.2 (2022-08-29) | Public Domain (`DistributionLicense=Public Domain`; About: Public Domain--Copy Freely) | Matthew Henry; CrossWire SWORD MHC | PASS
John Calvin Commentaries | CrossWire SWORD `CalvinCommentaries.zip` | URL `https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/CalvinCommentaries.zip`, SHA-256 `df66fc8c03537499ad006d069481d2c95b600887cdbd6ce75ec5d264b573192a`, module version 1.1 (2022-08-01) | Public Domain (`DistributionLicense=Public Domain`) | John Calvin; Calvin Translation Society English via CrossWire. Converter: Luke Plant. | PASS
Builder / schema / tests / docs | this repository | — | MIT | Copyright (c) 2026 Holden Wilson | PASS

Live license evidence (2026-12-30):

- GitLab `svrbc/symbolics.dev` LICENSE at commit `a4755993…` is CC0 1.0 Universal.
- HelloAO `john-gill` profiles.json `licenseUrl` is `https://creativecommons.org/publicdomain/mark/1.0/`.
- CrossWire ModInfo MHC: Distribution License = Public Domain.
- CrossWire ModInfo CalvinCommentaries: Distribution License = Public Domain.
- `mods.d/mhc.conf` and `mods.d/calvincommentaries.conf` inside the pinned zips repeat `DistributionLicense=Public Domain`.

Scripture.db is not ingested. Builds resolve citations against a frozen
read-only Scripture.db (SHA-256
`41b11e8842cba6af5e262a8028a5ec97aa2d8571b1c24d53c4613a3f9dec072a`).
