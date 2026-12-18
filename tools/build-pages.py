#!/usr/bin/env python3
"""Build the GitHub Pages site: copy public/ into an output folder and, when a Google Analytics measurement id is
given, turn analytics on in that copy only (public/ itself never changes).

Analytics is optional and fails gracefully: with no id, or an id that isn't a GA4 measurement id (G-XXXXXXX), the
site is built without it and a notice is printed; the build never fails because of it.

With an id, the copy of index.html gets:
  - <meta name="dx-ga" content="G-…">, which the app reads to start gtag (index.html, "optional analytics");
  - the gtag.js loader script from www.googletagmanager.com;
  - that host added to the CSP's script-src, and gtag's own Trusted Types policy name (`goog#html`) allowed.

Usage:  GA_TOKEN=G-XXXXXXX python3 tools/build-pages.py [public] [_site]
"""
import os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GA_ID = re.compile(r"^G-[A-Z0-9]{4,20}$")
GTAG = "https://www.googletagmanager.com"


def add_analytics(html: str, ga: str) -> str:
    csp = re.search(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")', html)
    if not csp:
        raise ValueError("meta CSP not found")
    policy = re.sub(r"(script-src [^;]*)", r"\1 " + GTAG, csp.group(2), count=1)
    policy = re.sub(r"(trusted-types [^;]*)", r"\1 goog#html", policy, count=1)
    html = html[: csp.start(2)] + policy + html[csp.end(2):]
    tags = (f'<meta name="dx-ga" content="{ga}" />\n'
            f'<script async src="{GTAG}/gtag/js?id={ga}"></script>\n')
    i = html.find("<script>")  # the app's one inline script: analytics goes right before it
    if i < 0:
        raise ValueError("inline app script not found")
    return html[:i] + tags + html[i:]


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "public"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "_site"
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out)
    ga = os.environ.get("GA_TOKEN", "").strip()
    if not ga:
        print("GA_TOKEN not set: building without analytics.")
        return 0
    if not GA_ID.match(ga):
        print("::warning::GA_TOKEN isn't a GA4 measurement id (G-XXXXXXX): building without analytics.")
        return 0
    index = out / "index.html"
    try:
        index.write_text(add_analytics(index.read_text(encoding="utf-8"), ga), encoding="utf-8")
    except ValueError as e:
        print(f"::warning::Analytics not added ({e}): building without analytics.")
        shutil.copy2(src / "index.html", index)
        return 0
    print(f"Analytics on ({ga[:4]}…).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
