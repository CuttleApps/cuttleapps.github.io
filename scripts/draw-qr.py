#!/usr/bin/env python3
"""Draw the home page's QR code, with the Cuttle Apps logo in the middle.

    pip install segno
    python3 scripts/draw-qr.py [address]

It uses the highest error correction (H), which can lose about 30% of the code. The logo covers
about 7%, so it still scans. Run it again if the website's address changes.
"""
import re
import sys
from pathlib import Path

import segno

address = sys.argv[1] if len(sys.argv) > 1 else 'https://cuttleapps.github.io/'
grid = [list(row) for row in segno.make(address, error='h', micro=False, boost_error=False).matrix]
size = len(grid)
middle, clear = size / 2, 4.6  # the round gap left for the logo, in modules
path = ''
for y, row in enumerate(grid):
    x = 0
    while x < size:
        if not row[x] or (x + .5 - middle) ** 2 + (y + .5 - middle) ** 2 < clear ** 2:
            x += 1
            continue
        start = x
        while x < size and row[x] and (x + .5 - middle) ** 2 + (y + .5 - middle) ** 2 >= clear ** 2:
            x += 1
        path += f'M{start} {y}h{x - start}v1h{start - x}z'
host = re.sub(r'^https?://|/$', '', address)
svg = (f'<svg class="qr" viewBox="-4 -4 {size + 8} {size + 8}" role="img" aria-label="QR code for {host}">'
       f'<path fill="currentColor" shape-rendering="crispEdges" d="{path}"/>'
       f'<g transform="translate({middle} {middle})"><g class="qr-breath"><g class="qr-cookie"><use href="#cookie" transform="scale(4.2)"/></g></g></g>'
       f'<svg class="qr-fish" x="{middle - 3.9}" y="{middle - 3.9}" width="7.8" height="7.8" viewBox="26 26 56 56">'
       + ''.join(f'<use href="#{app}"/>' for app in ('cuttle-apps', 'cuttletube', 'cuttlefeed', 'cuttlenotes')) + '</svg></svg>')
page = Path(__file__).parent.parent / 'index.html'
text, found = re.subn(r'(<button class="qr-open"[^>]*>)<svg.*?</svg>(?=</button>)', lambda m: m[1] + svg, page.read_text(), flags=re.S)
if found != 1:
    sys.exit('Could not find the QR code in index.html')
page.write_text(text)
print(f'QR code drawn for {address}, {size} modules wide')
