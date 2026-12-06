"""HTTP fetching with a local source cache."""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import httpx

DEFAULT_CACHE_DIR = Path(".cache/sources")
USER_AGENT = "lfi-programme-md/0.1 (community Markdown conversion of the official programme book)"
RETRY_STATUS = {429, 500, 502, 503, 504}


class FetchError(RuntimeError):
    """A source could not be fetched or read from the cache."""


@dataclass(frozen=True)
class FetchResult:
    url: str
    final_url: str
    status_code: int
    text: str
    fetched_at: str | None = None


def cache_paths(cache_dir: Path, url: str) -> tuple[Path, Path]:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return cache_dir / f"{digest}.body", cache_dir / f"{digest}.json"


def fetch_text(
    url: str,
    *,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    refresh: bool = False,
    offline: bool = False,
    retries: int = 3,
    timeout: float = 30.0,
) -> FetchResult:
    """Fetch text, using a local cache so converter work can run offline."""

    body_path, meta_path = cache_paths(cache_dir, url)

    if not refresh and body_path.is_file():
        meta = {}
        if meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return FetchResult(
            url=url,
            final_url=meta.get("final_url", url),
            status_code=meta.get("status_code", 200),
            text=body_path.read_text(encoding="utf-8"),
            fetched_at=meta.get("fetched_at"),
        )

    if offline:
        raise FetchError(f"no cached copy of {url} (run without --offline)")

    cache_dir.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,text/plain;q=0.9,*/*;q=0.1"}

    last_error: Exception | None = None
    with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
        for attempt in range(1, retries + 1):
            try:
                response = client.get(url)
                if response.status_code in RETRY_STATUS and attempt < retries:
                    time.sleep(2 ** (attempt - 1))
                    continue
                response.raise_for_status()
                text = response.text
                break
            except (httpx.TransportError, httpx.HTTPStatusError) as exc:
                last_error = exc
                if attempt == retries:
                    raise FetchError(f"cannot fetch {url}: {exc}") from exc
                time.sleep(2 ** (attempt - 1))
        else:  # pragma: no cover - loop always breaks or raises
            raise FetchError(f"cannot fetch {url}: {last_error}")

    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    body_path.write_text(text, encoding="utf-8", newline="\n")
    meta_path.write_text(
        json.dumps(
            {
                "source_url": url,
                "final_url": str(response.url),
                "status_code": response.status_code,
                "content_type": response.headers.get("content-type", ""),
                "size": len(text.encode("utf-8")),
                "fetched_at": fetched_at,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )

    return FetchResult(
        url=url,
        final_url=str(response.url),
        status_code=response.status_code,
        text=text,
        fetched_at=fetched_at,
    )
