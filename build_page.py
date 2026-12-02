#!/usr/bin/env python3
"""Publish the local dashboard, byte-for-byte, onto GitHub Pages with a live feed.

GitHub Pages cannot proxy, so the only edits are:
  * fetch('/api/status')  -> fetch(LIVE + '/api/status').catch(fallback to the static copy)
  * href="/diff/<slug>"   -> href(LIVE + '/diff/<slug>')
Everything else (markup, CSS, JS) is untouched.
"""
import os
import re
import sys
import urllib.request

LIVE = "https://sviniak.tailb4228d.ts.net:10000"
DATA = ("https://raw.githubusercontent.com/saatvik-viniak/qwen36-dashboard-data/"
        "main/status.json")
LOCAL = "http://127.0.0.1:8765"
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url, binary=False):
    with urllib.request.urlopen(url, timeout=15) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def main():
    html = get(LOCAL + "/")
    status = get(LOCAL + "/api/status", binary=True)

    assert "fetch('/api/status')" in html, "dashboard HTML changed shape"
    html = html.replace(
        "fetch('/api/status')",
        f"fetch('{DATA}?t=' + Math.floor(Date.now() / 30000))"
        " .catch(() => fetch('/api/status'))",
    )
    html = html.replace('href="/diff/${b.slug}"', f'href="{LIVE}/diff/${{b.slug}}"')

    os.makedirs(os.path.join(HERE, "api"), exist_ok=True)
    open(os.path.join(HERE, "index.html"), "w").write(html)
    open(os.path.join(HERE, "api", "status"), "wb").write(status)

    redirect = f"""<!doctype html><meta charset="utf-8">
<title>redirect</title>
<script>
  var p = location.pathname + location.search;
  location.replace("{LIVE}" + p);
</script>
<p>Moved to <a href="{LIVE}">the live dashboard</a>.</p>
"""
    open(os.path.join(HERE, "404.html"), "w").write(redirect)
    print("published exact dashboard, live feed:", LIVE)


if __name__ == "__main__":
    main()
