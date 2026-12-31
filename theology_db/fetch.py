"""Download pinned sources into sources/ and verify SHA-256."""

from __future__ import annotations

import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path

from theology_db.manifest import SourceFile, all_sources
from theology_db.textutil import sha256_bytes, sha256_file

USER_AGENT = "theology-db/1.1 (+local research build; stdlib urllib)"
RETRIES = 4


def download_bytes(url: str, timeout: int = 300) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_err: Exception | None = None
    ctx = ssl.create_default_context()
    for attempt in range(RETRIES):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                if resp.status >= 400:
                    raise urllib.error.HTTPError(url, resp.status, resp.reason, resp.headers, None)
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in (404, 410):
                break
            time.sleep(1.5 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, ssl.SSLError) as exc:
            last_err = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"failed to download {url}: {last_err}")


def ensure_sources(root: Path, progress=print) -> list[tuple[SourceFile, Path, str]]:
    sources_dir = root / "sources"
    sources_dir.mkdir(parents=True, exist_ok=True)
    results: list[tuple[SourceFile, Path, str]] = []
    items = all_sources()
    progress(f"Fetching {len(items)} pinned source files into sources/ ...")
    for i, src in enumerate(items, 1):
        dest = sources_dir / src.dest
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and dest.stat().st_size > 0:
            digest = sha256_file(dest)
            if digest != src.sha256:
                progress(f"  hash mismatch for {src.dest}; re-downloading")
                data = download_bytes(src.url)
                dest.write_bytes(data)
                digest = sha256_bytes(data)
        else:
            data = download_bytes(src.url)
            dest.write_bytes(data)
            digest = sha256_bytes(data)
        if digest != src.sha256:
            raise RuntimeError(
                f"SHA-256 mismatch for {src.name}: expected {src.sha256}, got {digest}"
            )
        results.append((src, dest, digest))
        progress(f"  {i}/{len(items)} {src.name} OK")
    return results
