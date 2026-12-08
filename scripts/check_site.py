#!/usr/bin/env python3
"""
Prüft die fertig gebaute Website (Standard: _site/) – wird in der GitHub Action
"Build & Deploy" nach dem Jekyll-Build ausgeführt, lokal z.B. mit:

    python3 scripts/check_site.py _site

Fehler (Build schlägt fehl):
  * interne Links/Bilder/Skripte, deren Ziel im Build nicht existiert
  * ungültiges JSON-LD (<script type="application/ld+json">)

Hinweise (Build läuft weiter, stehen in der Zusammenfassung der Action):
  * bekannte defekte Links aus scripts/known-broken-links.txt
  * Seiten ohne sinnvolle Meta-Description
  * eingebundene Bilder über 1 MB

Nur Python-Standardbibliothek.
"""

import html
import json
import os
import re
import sys
import urllib.parse
from collections import defaultdict
from html.parser import HTMLParser

SITE_HOSTS = {"www.nfdi4objects.net", "nfdi4objects.net"}
PLACEHOLDER_DESCRIPTIONS = {"", "beschreibung", "description"}
IMAGE_WARN_BYTES = 1_000_000
MAX_LISTED = 40
KNOWN_BROKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "known-broken-links.txt")

# Attribute, deren Ziel geprüft wird (Tag -> Attribut)
LINK_ATTRS = {
    "a": "href",
    "link": "href",
    "img": "src",
    "script": "src",
    "source": "src",
    "iframe": "src",
}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []          # (tag, url)
        self.jsonld = []         # Inhalte der JSON-LD-Blöcke
        self.description = None
        self._in_jsonld = False
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content") or ""
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._buf = []
        attr = LINK_ATTRS.get(tag)
        if attr and a.get(attr):
            # <link rel="preconnect"/"dns-prefetch"> zeigen auf Hosts, nicht auf Dateien
            if tag == "link" and (a.get("rel") or "") in ("preconnect", "dns-prefetch"):
                return
            self.links.append((tag, a[attr]))
        if tag == "img" and a.get("srcset"):
            for part in a["srcset"].split(","):
                url = part.strip().split(" ")[0]
                if url:
                    self.links.append(("img", url))

    def handle_endtag(self, tag):
        if tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._buf))
            self._in_jsonld = False

    def handle_data(self, data):
        if self._in_jsonld:
            self._buf.append(data)


def page_url(site, path):
    rel = os.path.relpath(path, site).replace(os.sep, "/")
    if rel.endswith("index.html"):
        rel = rel[: -len("index.html")]
    return "/" + rel


def resolve(site, base_url, url):
    """Gibt den Pfad im Build zurück, oder None, wenn der Link nicht intern ist."""
    url = html.unescape(url.strip())
    if not url or url.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme in ("http", "https") or url.startswith("//"):
        if parsed.netloc not in SITE_HOSTS:
            return None
    elif parsed.scheme:
        return None
    target = urllib.parse.urljoin(base_url, parsed.path)
    target = urllib.parse.unquote(target)
    return os.path.normpath(os.path.join(site, target.lstrip("/")))


def exists(path):
    return os.path.isfile(path) or os.path.isfile(os.path.join(path, "index.html"))


def load_known_broken():
    if not os.path.isfile(KNOWN_BROKEN_FILE):
        return set()
    with open(KNOWN_BROKEN_FILE, encoding="utf-8") as fh:
        return {line.strip() for line in fh if line.strip() and not line.startswith("#")}


def main():
    site = sys.argv[1] if len(sys.argv) > 1 else "_site"
    known_broken = load_known_broken()
    if not os.path.isdir(site):
        print(f"Build-Verzeichnis fehlt: {site}")
        return 1

    broken = defaultdict(set)          # Ziel -> Seiten
    bad_jsonld = []                    # (Seite, Fehler)
    weak_description = []
    big_images = defaultdict(set)      # Bild -> Seiten
    pages = 0

    for root, _dirs, files in os.walk(site):
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(root, name)
            pages += 1
            base = page_url(site, path)
            parser = PageParser()
            with open(path, encoding="utf-8", errors="replace") as fh:
                parser.feed(fh.read())

            for tag, url in parser.links:
                target = resolve(site, base, url)
                if target is None:
                    continue
                if not exists(target):
                    broken[url].add(base)
                elif tag == "img" and os.path.isfile(target) and os.path.getsize(target) > IMAGE_WARN_BYTES:
                    big_images[target].add(base)

            for block in parser.jsonld:
                try:
                    json.loads(block)
                except ValueError as error:
                    bad_jsonld.append((base, str(error)))

            # Weiterleitungsseiten (meta refresh) haben keine Description
            if parser.description is not None and parser.description.strip().lower() in PLACEHOLDER_DESCRIPTIONS:
                weak_description.append(base)

    lines = [f"### Prüfung des Builds ({pages} Seiten)", ""]

    def section(title, items):
        lines.append(f"**{title}: {len(items)}**")
        for item in items[:MAX_LISTED]:
            lines.append(f"- {item}")
        if len(items) > MAX_LISTED:
            lines.append(f"- … und {len(items) - MAX_LISTED} weitere")
        lines.append("")

    def link_lines(items):
        return [
            f"`{url}` – auf {len(src)} Seite(n), z.B. `{sorted(src)[0]}`"
            for url, src in sorted(items, key=lambda kv: -len(kv[1]))
        ]

    new_broken = {u: s for u, s in broken.items() if u not in known_broken}
    old_broken = {u: s for u, s in broken.items() if u in known_broken}

    errors = 0
    if new_broken:
        errors += len(new_broken)
        section("❌ Defekte interne Links", link_lines(new_broken.items()))
    if old_broken:
        section("⚠️ Bekannte defekte Links (scripts/known-broken-links.txt)", link_lines(old_broken.items()))
    if bad_jsonld:
        errors += len(bad_jsonld)
        section("❌ Ungültiges JSON-LD", [f"`{p}`: {e}" for p, e in bad_jsonld])
    if weak_description:
        section("⚠️ Seiten ohne sinnvolle Meta-Description", [f"`{p}`" for p in sorted(weak_description)])
    if big_images:
        section("⚠️ Eingebundene Bilder über 1 MB", [
            f"`{os.path.relpath(img, site)}` ({os.path.getsize(img) / 1e6:.1f} MB) – z.B. auf `{sorted(src)[0]}`"
            for img, src in sorted(big_images.items(), key=lambda kv: -os.path.getsize(kv[0]))
        ])
    if not errors:
        lines.append("✅ Keine defekten internen Links, JSON-LD gültig.")

    report = "\n".join(lines)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(report + "\n")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
