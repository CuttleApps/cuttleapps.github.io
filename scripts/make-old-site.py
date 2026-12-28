#!/usr/bin/env python3
"""Makes the small site that stays at shoalapps.github.io after the organisation is renamed.

    python3 scripts/make-old-site.py CuttleApps old-site

CuttleFeed identifies itself to Bluesky by the exact address of oauth/blobfish.json and Bluesky
doesn't follow redirects there, so that file is copied unchanged. The other pages only send
visitors to the same page on the new site.
"""
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ("index.html", "help.html", "news.html", "privacy.html", "legal.html")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cuttle Apps has moved</title>
<link rel="canonical" href="{url}">
{refresh}<style>body{{font:1.1rem/1.6 system-ui,sans-serif;max-width:34rem;margin:20vh auto;padding:0 1.5rem;color-scheme:light dark}}</style>
</head>
<body>
<h1>Cuttle Apps has moved</h1>
<p>This page is now at <a href="{url}">{url}</a>.</p>
</body>
</html>
"""


def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", sys.argv[1]):
        sys.exit("Usage: make-old-site.py <new organisation name> <empty folder>")
    owner, out = sys.argv[1].lower(), Path(sys.argv[2])
    if owner == "shoalapps":
        sys.exit("The new name has to differ from the old one.")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        sys.exit(f"{out} isn't empty.")
    site = f"https://{owner}.github.io/"
    for name in PAGES:
        url = html.escape(site + ("" if name == "index.html" else name))
        refresh = f'<meta http-equiv="refresh" content="0; url={url}">\n'
        (out / name).write_text(PAGE.format(url=url, refresh=refresh), encoding="utf-8")
    # A mistyped or old address gets the link but isn't sent on by itself.
    (out / "404.html").write_text(PAGE.format(url=html.escape(site), refresh=""), encoding="utf-8")
    (out / "oauth").mkdir()
    shutil.copyfile(ROOT / "oauth/blobfish.json", out / "oauth/blobfish.json")
    shutil.copyfile(ROOT / "logo.png", out / "logo.png")
    (out / ".nojekyll").touch()


main()
