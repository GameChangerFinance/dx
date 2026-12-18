#!/usr/bin/env python3
"""DX release step (PROTOCOL.md §8.1, §11): hash the inline app script of public/index.html,
put the hash in the meta CSP, and regenerate every host config with the same CSP + security headers.

Usage:  python3 tools/update-csp.py            (run from anywhere; edits files in place)
        python3 tools/update-csp.py --check    (exit 1 if anything is out of date)
"""
import base64, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "public" / "index.html"

def main() -> int:
    check = "--check" in sys.argv
    html = INDEX.read_text(encoding="utf-8")
    inline = re.findall(r"<script>(.*?)</script>", html, re.S)
    if len(inline) != 1:
        print(f"expected exactly one inline <script>, found {len(inline)}"); return 2
    digest = "'sha384-" + base64.b64encode(hashlib.sha384(inline[0].encode("utf-8")).digest()).decode() + "'"
    m = re.search(r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")', html)
    if not m:
        print("meta CSP not found"); return 2
    csp = re.sub(r"'sha(256|384|512)-[^']*'|'sha256-INLINE'", digest, m.group(2), count=1)
    # the one <style> block is allowed by its hash, never by 'unsafe-inline' (I9)
    styles = re.findall(r"<style>(.*?)</style>", html, re.S)
    if len(styles) != 1:
        print(f"expected exactly one <style> block, found {len(styles)}"); return 2
    style_digest = "'sha384-" + base64.b64encode(hashlib.sha384(styles[0].encode("utf-8")).digest()).decode() + "'"
    csp = re.sub(r"style-src [^;]*", "style-src 'self' " + style_digest, csp, count=1)
    new_html = html[: m.start(2)] + csp + html[m.end(2):]
    header_csp = csp + "; frame-ancestors 'none'"
    headers = {
        "Content-Security-Policy": header_csp,
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
    }
    files = {
        ROOT / "public" / "index.html": new_html,
        # Netlify / Cloudflare Pages
        ROOT / "public" / "_headers": "/*\n" + "".join(f"  {k}: {v}\n" for k, v in headers.items()),
        # Vercel
        ROOT / "public" / "vercel.json": json.dumps({"headers": [{"source": "/(.*)", "headers": [{"key": k, "value": v} for k, v in headers.items()]}]}, indent=2) + "\n",
        # Azure Static Web Apps
        ROOT / "public" / "staticwebapp.config.json": json.dumps({"globalHeaders": headers}, indent=2) + "\n",
        # Apache
        ROOT / "public" / ".htaccess": "<IfModule mod_headers.c>\n" + "".join(f'  Header always set {k} "{v}"\n' for k, v in headers.items()) + "</IfModule>\n",
        # nginx (include inside the server or location block)
        ROOT / "deploy" / "nginx.conf": "# include inside the server { } block that serves public/\n" + "".join(f'add_header {k} "{v}" always;\n' for k, v in headers.items()),
        # GitHub Pages (A82): no custom headers; the meta CSP and the framed check apply
        ROOT / "public" / ".nojekyll": "",
    }
    stale = []
    for path, content in files.items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != content:
            stale.append(path.relative_to(ROOT))
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    if check:
        print("out of date: " + ", ".join(map(str, stale)) if stale else "all up to date")
        return 1 if stale else 0
    print("inline script hash:", digest)
    print("updated: " + (", ".join(map(str, stale)) or "nothing"))
    return 0

if __name__ == "__main__":
    sys.exit(main())
