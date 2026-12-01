#!/usr/bin/env python3
"""Embed the prototype's images and public Ubuntu fonts for offline sharing."""

from base64 import b64encode
from pathlib import Path
import mimetypes
import re
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
SOURCE_BASE = Path(
    "/home/marek.suchanek@canonical.com/dev/unified-ubuntu-documentation/"
    "docs/_build/installation"
)
INPUT = ROOT / "index.html"
OUTPUT = ROOT / "index-standalone.html"


def data_uri(data: bytes, mime_type: str) -> str:
    return f"data:{mime_type};base64,{b64encode(data).decode('ascii')}"


def embed_local_asset(html: str, attribute: str, relative_url: str) -> str:
    path = (SOURCE_BASE / relative_url).resolve()
    mime_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    uri = data_uri(path.read_bytes(), mime_type)
    return html.replace(f'{attribute}="{relative_url}"', f'{attribute}="{uri}"')


FONT_CACHE: dict[str, str] = {}


def embed_font(match: re.Match[str]) -> str:
    quote, url = match.groups()
    if url not in FONT_CACHE:
        request = Request(url, headers={"User-Agent": "caption-prototype-standalone/1.0"})
        with urlopen(request, timeout=30) as response:
            data = response.read()
        print(f"Embedded {len(data):,} bytes from {url}")
        FONT_CACHE[url] = data_uri(data, "font/woff2")
    return f"url({quote}{FONT_CACHE[url]}{quote})"


def build() -> None:
    html = INPUT.read_text(encoding="utf-8")
    for attribute, relative_url in [
        ("src", "../_static/tag.png"),
        ("href", "../_static/favicon.png"),
    ]:
        html = embed_local_asset(html, attribute, relative_url)

    html = re.sub(
        r"url\((['\"])(https://assets\.ubuntu\.com/[^'\"]+)\1\)",
        embed_font,
        html,
    )
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
