#!/usr/bin/env python3
"""Draws the app screens on the home page as SVG, in the page's own colours.

    python3 scripts/draw-screens.py

Each screen follows the real app's layout at 412 x 892 dp, with made-up videos, posts and notes.
Colours are class names that shoal.css's Material roles fill in (see screens.css),
so the screens change with the theme and the wallpaper colour. The results replace everything
between <!-- screen:NAME --> and <!-- /screen --> in index.html.
"""
import re
from html import escape
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "index.html"
W, H = 412, 892


def t(x, y, text, size=14, c="s", w=400, a=None):
    """Text. y is the baseline."""
    extra = (f' font-weight="{w}"' if w != 400 else "") + (f' text-anchor="{a}"' if a else "")
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{c}"{extra}>{escape(text, quote=False)}</text>'


def run(x, y, *parts):
    """Pieces of text in different styles, one after another: (text, size, class, weight)."""
    spans = "".join(f'<tspan class="{c}" font-size="{size}" font-weight="{w}"{" dx=" + chr(34) + "6" + chr(34) if n else ""}>{escape(text, quote=False)}</tspan>' for n, (text, size, c, w) in enumerate(parts))
    return f'<text x="{x}" y="{y}" class="s">{spans}</text>'


def r(x, y, w, h, rad=0, c="c", extra=""):
    rx = f' rx="{rad}"' if rad else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{rx} class="{c}"{extra}/>'


def o(x, y, rad, c="p", extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" class="{c}"{extra}/>'


def p(d, c="p", extra=""):
    return f'<path d="{d}" class="{c}"{extra}/>'


def i(name, x, y, c="v", size=24):
    return f'<use href="#i-{name}" x="{x}" y="{y}" width="{size}" height="{size}" class="{c}"/>'


def fish(kind, x, y, size, c="op"):
    """A cuttlefish from the icons, which are drawn in a 56-unit square that starts at 26,26."""
    k = round(size / 56, 3)
    return f'<use href="#{kind}" transform="translate({x} {y}) scale({k}) translate(-26 -26)" class="{c}"/>'


def cookie(x, y, rad, c="p"):
    return f'<use href="#cookie" transform="translate({x} {y}) scale({rad})" class="{c}"/>'


def g(inner, x=0, y=0, extra=""):
    return f'<g transform="translate({x} {y})"{extra}>{inner}</g>'


def button(x, y, w, h, text, bg="p", fg="op", size=14):
    return r(x, y, w, h, h / 2, bg) + t(x + w / 2, y + h / 2 + 5, text, size, fg, 500, "middle")


def chip(x, y, w, text, on=False, style="tube"):
    bg, fg = {"tube": ("s", "f") if on else ("h", "s"), "feed": ("sc", "osc") if on else ("line", "v")}[style]
    return r(x, y, w, 32, 8, bg) + t(x + w / 2, y + 21, text, 14, fg, 500, "middle")


def switch(x, y, on):
    if on:
        return r(x, y, 52, 32, 16, "p") + o(x + 36, y + 16, 12, "op")
    return r(x + 1, y + 1, 50, 30, 15, "track") + o(x + 16, y + 16, 8, "o")


def status():
    return t(24, 32, "10:00", 14, "s now", 500) + i("wifi", 326, 18, "s", 18) + i("signal", 346, 18, "s", 18) + i("battery", 366, 18, "s", 18)


def bar():
    return r(152, 880, 108, 4, 2, "s")


def nav(items, on, y=812):
    out, step = r(0, y, W, H - y, 0, "c"), W / len(items)
    for n, (icon, name) in enumerate(items):
        x = step * (n + .5)
        if n == on:
            out += r(x - 32, y + 10, 64, 32, 16, "sc")
        out += i(icon, x - 12, y + 14, "osc" if n == on else "v") + t(x, y + 60, name, 12, "s" if n == on else "v", 500, "middle")
    return out + bar()


# Made-up pictures, 412 x 232, all in the theme's colours. -----------------------------------------
def art_cuttlefish():
    dots = "".join(o(x, y, q, "pc") for x, y, q in ((158, 60, 5), (252, 52, 7), (270, 84, 4), (146, 92, 4)))
    return (r(0, 0, W, 232, 0, "pc") + o(206, 104, 150, "a1") + cookie(206, 100, 84, "p") + dots + fish("cuttle-apps", 156, 48, 100, "pc")
            + p("M0 186C60 168 104 196 170 184S300 164 412 188V232H0Z", "ts") + p("M0 206C80 192 150 214 230 204S350 196 412 208V232H0Z", "tc")
            + p("M40 200c-10-18 6-30-2-50 16 14 4 32 12 50Zm18 2c-4-14 8-20 4-36 12 12 2 24 6 36Z", "p")
            + p("M352 198c-10-20 8-34 0-58 18 18 6 38 12 58Zm22 4c-4-14 8-20 4-36 12 12 2 24 6 36Z", "p"))


def art_tides():
    stars = "".join(o(x, y, q, "pc") for x, y, q in ((40, 40, 2), (96, 24, 1.5), (180, 30, 2), (232, 60, 1.5), (380, 36, 2), (300, 200, 2), (262, 168, 1.5), (24, 190, 1.5), (390, 150, 1.5)))
    return (r(0, 0, W, 232, 0, "ab") + stars + '<ellipse cx="136" cy="118" rx="104" ry="70" class="a2"/>' + o(136, 118, 58, "p")
            + p("M100 86c16-14 34-8 42 2s-6 18-16 18-10 14-22 12-16-22-4-32Zm52 44c14-8 30-2 30 10s-14 26-24 24-18-26-6-34Z", "pc")
            + p("M216 118H282", "dash") + o(326, 100, 34, "ts") + o(314, 90, 7, "a3") + o(336, 108, 9, "a3") + o(330, 84, 4, "a3"))


def art_railway():
    arches = "".join(f"M{x} 232V178a17 17 0 0 1 34 0V232Z" for x in range(12, 412, 48))
    windows = "".join(r(x, 127, 13, 10, 3, "ts") for x in (*range(100, 170, 20), *range(188, 258, 20)))
    return (r(0, 0, W, 232, 0, "ts") + o(318, 64, 32, "f2") + p("M0 150 70 74 124 128 190 52 268 138 330 96 412 160V232H0Z", "a4")
            + p("M0 212C70 190 130 206 210 198S340 192 412 208V232H0Z", "tc") + p("M0 146H412V232H0Z" + arches, "p", ' fill-rule="evenodd"')
            + r(90, 118, 82, 26, 6, "f2") + r(178, 118, 82, 26, 6, "f2") + p("M266 144V124q0-6 6-6h22q26 4 34 26Z", "f2") + windows + r(280, 126, 16, 10, 3, "ts"))


def art_bread():
    return (r(0, 0, W, 232, 0, "sc") + o(206, 250, 190, "a1") + '<ellipse cx="206" cy="190" rx="150" ry="16" class="a4"/>'
            + p("M76 172c-14-54 40-104 130-104s144 50 130 104c-4 14-20 18-130 18S80 186 76 172Z", "tc")
            + p("M140 92q26 34 14 80M196 80q26 40 14 96M252 88q24 36 12 86", "slash"))


def shrink(inner, x, y, w, h, rad, sx=0, zoom=None):
    """A piece of a 412 x 232 picture in a rounded box."""
    shrink.n += 1
    k = zoom or max(w / W, h / 232)
    name = f"cut{shrink.n}"
    return (f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}"/></clipPath>'
            f'<g clip-path="url(#{name})"><g transform="translate({round(x - sx * k, 1)} {y}) scale({round(k, 3)})">{inner}</g></g>')


shrink.n = 0


def length(x, y, text):
    w = 12 + 7.4 * len(text)
    return r(x - w, y - 22, w, 22, 6, "scrim") + t(x - w / 2, y - 6.5, text, 12, "white", 500, "middle")


def face(x, y, rad, kind, bg="p", fg="op"):
    return o(x, y, rad, bg) + (i(kind, x - rad * .62, y - rad * .62, fg, rad * 1.24) if len(kind) > 1 else t(x, y + rad * .36, kind, rad, fg, 600, "middle"))


# CuttleTube -----------------------------------------------------------------------------------------
TUBE = (("home", "Home"), ("shorts", "Shorts"), ("subs", "Subscriptions"), ("you", "You"))


def video(y, art, long, avatar, l1, l2, meta):
    return (shrink(art, 0, y, W, 232, 0) + length(404, y + 224, long) + avatar(32, y + 262)
            + t(60, y + 256, l1, 16, "s", 500) + (t(60, y + 278, l2, 16, "s", 500) if l2 else "") + t(60, y + (298 if l2 else 277), meta, 12.5, "v")
            + i("more", 382, y + 244, "s", 22))


def tube_home():
    return (status() + cookie(32, 84, 15) + fish("cuttletube", 20.5, 72.5, 23) + t(54, 91, "CuttleTube", 21, "s", 700)
            + i("bell", 324, 72, "s") + i("search", 372, 72, "s")
            + r(16, 128, 40, 32, 8, "h") + i("explore", 26, 134, "s", 20) + chip(66, 128, 46, "All", True) + chip(122, 128, 74, "Science")
            + chip(206, 128, 78, "Cooking") + chip(294, 128, 70, "Trains") + chip(374, 128, 70, "Music")
            + video(174, art_cuttlefish(), "12:41", lambda x, y: face(x, y, 18, "S", "tc", "otc"), "How cuttlefish change colour", "in under a second", "Shallow Water · 214K views · 3 days ago")
            + video(490, art_railway(), "24:08", lambda x, y: face(x, y, 18, "N", "p", "op"), "The slowest train in Scotland", "", "Northbound · 86K views · 1 week ago")
            + nav(TUBE, 0))


def tube_player():
    full = 380
    bits = ((40, 34, "seg1"), (214, 20, "seg2"), (352, 44, "seg3"))
    controls = (i("down", 14, 58, "white") + i("tune", 374, 58, "white") + i("back10", 104, 134, "white", 34) + i("on10", 274, 134, "white", 34)
                + cookie(206, 151, 34, "p") + i("play", 190, 135, "op", 32) + run(16, 246, ("4:12 / 11:36", 13, "white", 500), ("·  Spring tides", 13, "white", 400))
                + i("cc", 334, 229, "white", 22) + i("full", 374, 229, "white", 22)
                + r(16, 262, full, 4, 2, "wdim") + r(16, 262, 138, 4, 2, "p2") + "".join(r(x, 262, w, 4, 0, c) for x, w, c in bits) + o(154, 264, 7, "p2"))
    return (status() + shrink(art_tides(), 0, 48, W, 232, 0) + r(0, 48, W, 232, 0, "veil") + controls
            + t(16, 314, "Why there are two high tides", 20, "s") + t(16, 340, "a day, not one", 20, "s") + t(16, 364, "1.2M views   2 years ago   …more", 13, "v")
            + face(34, 404, 18, "M", "tc", "otc") + run(64, 409, ("Moon Desk", 15, "s", 500), ("318K", 13, "v", 400)) + button(304, 386, 92, 36, "Subscribe", "s", "f")
            + r(16, 438, 82, 36, 18, "h") + r(80, 438, 18, 36, 0, "h") + i("up", 28, 446, "s", 20) + t(56, 461, "48K", 14, "s", 500)
            + r(100, 438, 78, 36, 18, "h") + r(100, 438, 18, 36, 0, "h") + i("downv", 112, 446, "s", 20) + t(140, 461, "392", 14, "s", 500)
            + button(188, 438, 104, 36, "Download", "sc", "osc") + r(302, 438, 94, 36, 18, "h") + i("share", 314, 446, "s", 20) + t(342, 461, "Share", 14, "s", 500)
            + r(16, 490, 380, 94, 14, "c") + run(30, 516, ("Comments", 14, "s", 600), ("718", 13, "v", 400)) + i("expand", 362, 499, "s")
            + face(43, 550, 13, "R", "p", "op") + t(66, 548, "I live by the sea and still had this", 14, "s") + t(66, 567, "the wrong way round.", 14, "s")
            + video(600, art_bread(), "8:55", lambda x, y: face(x, y, 18, "F", "p", "op"), "Bread with four ingredients", "", "Flour Hour") + bar())


def tube_sponsor():
    rows = (("Sponsor", "seg1", 1), ("Self-promotion", "seg4", 1), ("Interaction reminder", "seg3", 1), ("Intro", "seg5", 0), ("Endcards / credits", "seg6", 0),
            ("Preview / recap", "seg2", 0), ("Non-music section", "seg7", 0), ("Filler tangent", "seg8", 0))
    out = status() + i("back", 18, 72, "s") + t(58, 91, "Settings", 22, "s") + i("search", 372, 72, "s")
    out += r(16, 120, 380, 86, 18, "c") + t(32, 148, "Ambient mode", 16, "s") + t(32, 170, "A soft glow of the video’s colours", 13.5, "v") + t(32, 189, "around the player", 13.5, "v") + switch(328, 147, True)
    out += t(32, 240, "SponsorBlock", 14, "pt", 600)
    out += r(16, 256, 380, 86, 18, "c") + t(32, 284, "Skip segments", 16, "s") + t(32, 306, "Crowd-sourced skipping of sponsors", 13.5, "v") + t(32, 325, "and other filler", 13.5, "v") + switch(328, 283, True)
    for n, (name, c, on) in enumerate(rows):
        y = 345 + n * 59
        out += r(16, y, 380, 56, 18 if n == len(rows) - 1 else 6, "c") + o(39, y + 28, 7, c) + t(60, y + 33, name, 16, "s") + switch(328, y + 12, on)
    return out + bar()


# CuttleFeed -----------------------------------------------------------------------------------------
FEED = (("home", "Home"), ("search", "Search"), ("bell", "Notifications"), ("you", "You"))


def actions(y, reply, again, like, liked=False):
    return (i("chat", 68, y, "v", 19) + t(93, y + 14, reply, 13, "v") + i("repeat", 152, y, "v", 20) + t(177, y + 14, again, 13, "v")
            + i("liked" if liked else "like", 236, y, "like" if liked else "v", 19) + t(261, y + 14, like, 13, "like" if liked else "v")
            + i("share", 318, y, "v", 19) + i("more", 372, y, "v", 19))


def feed_home():
    return (status() + cookie(32, 84, 15) + fish("cuttlefeed", 20.5, 72.5, 23) + t(54, 91, "CuttleFeed", 21, "s", 700) + i("feeds", 324, 72, "s") + i("search", 372, 72, "s")
            + chip(16, 124, 48, "All", True, "feed") + chip(72, 124, 78, "Bluesky", False, "feed") + chip(158, 124, 56, "RSS", False, "feed") + chip(222, 124, 74, "Lemmy", False, "feed") + chip(304, 124, 76, "Twitter", False, "feed")
            + t(16, 184, "Bluesky", 11.5, "pt", 700) + face(37, 219, 21, "I", "tc", "otc") + run(68, 212, ("Isla Marsh", 14.5, "s", 700), ("@isla.example · 12m", 13.5, "v", 400))
            + t(68, 234, "Low tide at six this morning and the", 15.5) + t(68, 256, "whole bay to myself.", 15.5)
            + shrink(art_bay(), 68, 270, 328, 184, 14) + actions(466, "14", "32", "208", True) + r(0, 498, W, 1, 0, "ov")
            + t(16, 520, "RSS", 11.5, "pt", 700) + t(16, 544, "The Garden Letter · 1h", 12.5, "v") + t(16, 567, "What to plant in January, even", 16, "s", 700) + t(16, 588, "if the ground is frozen", 16, "s", 700)
            + t(16, 611, "Broad beans, garlic and one brave", 14, "v") + t(16, 630, "row of peas under a fleece…", 14, "v") + shrink(art_plant(), 316, 534, 80, 80, 12, 166)
            + i("star", 20, 645, "v", 20) + i("done", 98, 645, "v", 20) + i("share", 176, 645, "v", 20) + r(0, 678, W, 1, 0, "ov")
            + t(16, 700, "Bluesky", 11.5, "pt", 700) + face(37, 735, 21, "T", "p", "op") + run(68, 728, ("Tomas Reed", 14.5, "s", 700), ("@tomas.example · 1h", 13.5, "v", 400))
            + t(68, 750, "Finished the quilt. Eleven months,", 15.5) + t(68, 772, "one cat, no regrets.", 15.5) + actions(784, "9", "4", "121")
            + nav(FEED, 0))


def art_bay():
    return (r(0, 0, W, 232, 0, "ts") + o(290, 92, 36, "f2") + p("M0 120 80 84 150 116 236 78 330 118 412 96V160H0Z", "a4") + r(0, 128, W, 104, 0, "p")
            + p("M0 150q26-10 52 0t52 0 52 0 52 0 52 0 52 0 52 0 52 0V160H0Z", "pc") + r(262, 134, 56, 4, 2, "f2") + r(272, 142, 36, 4, 2, "f2")
            + p("M0 190C90 160 190 206 290 180S380 172 412 180V232H0Z", "tc") + p("M0 212C110 196 220 222 412 202V232H0Z", "ts"))


def art_plant():
    return (r(0, 0, W, 232, 0, "pc") + p("M0 172C120 156 280 160 412 172V232H0Z", "tc") + p("M280 176C278 130 282 104 284 74", "stem")
            + p("M283 128C240 126 224 98 222 72 262 72 284 92 283 128Zm1-26c2-34 24-52 58-54 0 32-22 56-58 54Z", "p"))


def feed_discover():
    rows = (("Slow mornings", "@bench.example", ("Coffee, fog and quiet streets. No screens",), "Liked by 4.1K people", "bread"),
            ("Rock pools", "@tidewalk.example", ("What people found on the shore today,", "with names from those who know"), "Liked by 12.6K people", "fish"),
            ("Trains, mostly", "@northbound.example", ("Branch lines, night trains and the", "odd ferry"), "Liked by 8.3K people", "rail"))
    out = status() + i("back", 18, 72, "s") + t(58, 91, "Feeds", 22, "s")
    for x, name, on in ((56, "My feeds", 0), (166, "Discover feeds", 1), (274, "RSS", 0), (362, "Lemmy", 0)):
        out += t(x, 145, name, 14, "pt" if on else "v", 500, "middle")
    out += r(118, 160, 96, 3, 1.5, "p") + r(0, 163, W, 1, 0, "ov") + r(16, 176, 380, 52, 26, "line") + i("search", 30, 190, "v") + t(68, 208, "Search feeds", 16, "v")
    y = 246
    for name, by, words, liked, art in rows:
        pic = {"bread": (art_bread(), 90), "fish": (art_cuttlefish(), 90), "rail": (art_railway(), 180)}[art]
        out += shrink(pic[0], 16, y, 46, 46, 11, pic[1]) + t(74, y + 18, name, 16, "s", 600) + t(74, y + 39, "By " + by, 13.5, "v")
        for n, line in enumerate(words):
            out += t(16, y + 69 + n * 20, line, 14.5, "s")
        end = y + 69 + (len(words) - 1) * 20
        out += t(16, end + 23, liked, 12.5, "v", 500) + button(16, end + 37, 126, 40, "Pin to Home") + r(150.5, end + 37.5, 77, 39, 19.5, "line") + t(189, end + 62, "Save", 14, "v", 500, "middle") + r(0, end + 92, W, 1, 0, "ov")
        y = end + 108
    return out + bar()


def feed_article():
    words = ("The ground looks finished in January.", "It isn’t. Under the frost there is", "enough warmth for garlic to put down", "roots, and garlic that has been cold", "makes far better cloves in summer.")
    more = ("Push each clove in with the point up,", "a hand’s width apart, and walk away.", "That really is the whole job.")
    out = status() + i("back", 18, 72, "s") + t(58, 90, "The Garden Letter", 17, "s", 500) + i("text", 280, 72, "s") + i("share", 326, 72, "s") + i("open", 372, 72, "s")
    for n, line in enumerate(("What to plant in January,", "even if the ground", "is frozen")):
        out += t(20, 152 + n * 36, line, 28, "s", 700)
    out += t(20, 254, "2 January 2027", 14, "v today") + shrink(art_plant(), 20, 274, 372, 190, 18)
    for n, line in enumerate(words):
        out += t(20, 500 + n * 29, line, 17.5, "s")
    for n, line in enumerate(more):
        out += t(20, 660 + n * 29, line, 17.5, "s")
    return out + r(0, 804, W, 88, 0, "c") + i("star", 28, 826, "pt") + t(60, 843, "Star", 14, "pt", 500) + button(276, 818, 120, 40, "Next unread", "pc", "opc") + bar()


# CuttleNotes, as from the version without Markdown marks ----------------------------------------------
def tick(x, y, on, text, size=14.5):
    box = (r(x, y, 18, 18, 3, "p") + p(f"M{x + 4} {y + 9.5}l3.6 3.6 6.8-7", "tick")) if on else r(x + 1, y + 1, 16, 16, 2.5, "box")
    return box + t(x + 29, y + 14, text, size, "v gone" if on else "s")


def pinned(x, y):
    return i("pin", x, y, "pt", 18)


def notes_home():
    left, right = 12, 210
    return (status() + r(16, 62, 292, 46, 23, "h") + i("search", 32, 73, "v") + t(68, 91, "Search your notes", 16, "v") + i("more", 372, 73, "s")
            + r(12.5, 128.5, 88, 31, 8, "line") + t(56, 149, "#garden", 14, "v", 500, "middle") + r(108.5, 128.5, 76, 31, 8, "line") + t(146, 149, "#home", 14, "v", 500, "middle")
            + t(16, 196, "Pinned", 13.5, "pt", 500)
            + r(left, 210, 190, 214, 16, "pc") + t(26, 238, "Camping list", 16, "s", 600) + pinned(172, 222) + tick(26, 256, 1, "Tent") + tick(26, 290, 1, "Head torch") + tick(26, 324, 0, "Matches") + tick(26, 358, 0, "Good biscuits") + t(26, 406, "2 of 4 done", 12.5, "pt", 500)
            + r(right, 210, 190, 186, 16, "ts") + t(224, 238, "Allotment", 16, "s", 600) + pinned(370, 222)
            + t(224, 264, "Garlic goes in this", 14, "v") + t(224, 284, "week. Move the water", 14, "v") + t(224, 304, "butt before it freezes.", 14, "v") + t(224, 336, "Seeds: broad beans,", 14, "v") + t(224, 356, "chard, one pumpkin.", 14, "v") + t(224, 382, "#garden", 13, "pt", 500)
            + t(16, 458, "Others", 13.5, "pt", 500)
            + r(left, 472, 190, 150, 16, "sc") + t(26, 500, "Soup for eight", 16, "s", 600) + t(26, 526, "Three leeks, a kilo of", 14, "v") + t(26, 546, "potatoes, stock. Blend", 14, "v") + t(26, 566, "half of it so there’s", 14, "v") + t(26, 586, "something to chew.", 14, "v")
            + r(right, 472, 190, 188, 16, "c") + t(224, 500, "Bay sketch", 16, "s", 600) + shrink(art_bay(), 224, 514, 162, 130, 10, 60)
            + r(left, 630, 190, 170, 16, "c") + t(26, 658, "Books to return", 16, "s", 600) + tick(26, 674, 0, "The tide tables") + tick(26, 708, 0, "Knots") + tick(26, 742, 1, "Bread, slowly")
            + r(right, 668, 190, 62, 16, "c") + t(224, 696, "Bike lock code", 16, "s", 600) + i("lock", 366, 681, "v", 18)
            + r(178, 744, 56, 56, 16, "sc fab") + i("checklist", 194, 760, "osc") + r(246, 744, 150, 56, 16, "pc fab") + i("add", 262, 760, "opc") + t(296, 777, "New note", 15, "opc", 500)
            + nav((("note", "Notes"), ("bellf", "Reminders")), 0))


def notes_note():
    return (r(0, 0, W, H, 0, "ts") + status() + i("back", 18, 72, "s") + t(58, 89, "Notes", 15, "s", 500) + i("pin", 324, 72, "s") + i("more", 372, 72, "s")
            + t(22, 152, "Allotment", 30, "s", 700) + t(22, 186, "Garlic goes in this week. Move the", 16.5) + t(22, 212, "water butt before it freezes.", 16.5)
            + t(22, 262, "Before Sunday", 22, "s", 700) + tick(26, 282, 1, "Order seed potatoes", 16.5) + tick(26, 322, 0, "Fix the gate", 16.5) + tick(26, 362, 0, "Ask Priya about manure", 16.5)
            + t(22, 432, "Bed plan", 22, "s", 700) + shrink(plan(), 22, 450, 368, 206, 16)
            + t(22, 694, "Beans behind the garlic so they don’t", 16.5) + run(22, 720, ("shade it. See", 16.5, "s", 400), ("Last year’s beds", 16.5, "pt link", 400))
            + t(22, 766, "#garden", 15, "pt", 500) + r(22, 792, 368, 1, 0, "o") + t(22, 822, "1 note links here", 14, "pt", 600) + bar())


def plan():
    beds = ((24, 26, 108, 180, "Garlic", "p", "op"), (148, 26, 116, 84, "Beans", "tc", "otc"), (148, 122, 116, 84, "Chard", "pc", "opc"), (280, 26, 108, 180, "Pumpkin", "tc", "otc"))
    return r(0, 0, W, 232, 0, "f2") + "".join(r(x, y, w, h, 12, c) + t(x + w / 2, y + h / 2 + 6, name, 18, fg, 600, "middle") for x, y, w, h, name, c, fg in beds)


# Cuttle Apps -----------------------------------------------------------------------------------------
def icon(kind, x, y):
    bg, fg = {"cuttletube": ("#FFE1DF", "#DD4649"), "cuttlefeed": ("#DFE8FF", "#007AED"), "cuttlenotes": ("#000", "#fff"), "cuttle-apps": ("#9FF2E2", "#006B5E")}[kind]
    ink = "#000" if kind == "cuttlenotes" else "#fff"
    shape = f'<rect x="{x + 6}" y="{y + 9}" width="40" height="34" rx="10" fill="{fg}"/>' if kind == "cuttletube" else f'<use href="#cookie" transform="translate({x + 26} {y + 26}) scale(20)" fill="{fg}"/>'
    return f'<rect x="{x}" y="{y}" width="52" height="52" rx="16" fill="{bg}"/>{shape}<use href="#{kind}" transform="translate({x + 11} {y + 11}) scale(.536) translate(-26 -26)" fill="{ink}"/>'


def entry(y, kind, name, lines, act):
    """One app in the list. Lines are (text, class)."""
    bw = 104 if act == "Open" else 78
    out = r(12, y, 388, 108, 28, "c") + icon(kind, 28, y + 28) + t(95, y + 38, name, 21, "s", 500) + i("next", 98 + len(name) * 10.9, y + 21, "v", 20)
    for n, (line, c) in enumerate(lines):
        out += t(95, y + 57 + n * 16, line, 13, c)
    return out + button(384 - bw, y + 30, bw, 48, act, *(("sc", "osc") if act == "Open" else ("p", "op")), 15)


def apps_home():
    out = status() + t(16, 92, "Cuttle Apps", 24, "s", 500) + i("spark", 276, 72, "v") + i("person", 324, 72, "v") + i("settings", 372, 72, "v")
    out += r(12, 120, 388, 328, 32, "pc") + t(36, 180, "All your apps are up", 34, "opc", 500) + t(36, 224, "to date", 34, "opc", 500)
    out += t(36, 260, "Looks for updates every hour.", 16, "opc") + t(36, 283, "Last checked just now", 14, "opc") + r(36, 304, 111, 48, 24, "swell") + t(91.5, 333, "Check now", 15, "opc", 500, "middle")
    out += o(196, 367, 7, "sun") + "".join(r(195, 355, 2, 3, 1, "sun", f' transform="rotate({n * 45} 196 367)"') for n in range(8))
    out += p("M12 395C70 386 130 384 190 391S320 396 400 388V416A32 32 0 0 1 368 448H44A32 32 0 0 1 12 416Z", "swell")
    out += '<g transform="rotate(90 322 405)">' + fish("cuttle-apps", 298, 381, 48, "opc") + "</g>"
    out += p("M12 412C60 420 90 404 140 408S230 422 290 412S360 404 400 411V416A32 32 0 0 1 368 448H44A32 32 0 0 1 12 416Z", "swell")
    out += t(25, 500, "Up to date", 23, "s", 500)
    out += entry(520, "cuttletube", "CuttleTube", (("YouTube with", "v"), ("SponsorBlock", "v"), ("New: Quiet hours", "pt")), "Open")
    out += entry(636, "cuttlenotes", "CuttleNotes", (("Notes, drawing, painting,", "v"), ("documents and slides", "v")), "Open")
    out += t(25, 789, "Not installed", 23, "s", 500)
    return out + entry(809, "cuttlefeed", "CuttleFeed", (("Bluesky, RSS and Lemmy", "v"), ("9.5 MB", "v")), "Install") + bar()


# CuttleCinema. The films, shows and source are made up. ---------------------------------------------
CINEMA = (("home", "Home"), ("film", "Films"), ("tv", "Shows"), ("extension", "Sources"))


def art_harbour():
    return (r(0, 0, W, 232, 0, "ab") + "".join(o(x, y, 2, "pc") for x, y in ((40, 40), (104, 78), (330, 34), (384, 88), (286, 66)))
            + p("M206 74 0 20V120Z", "a2") + p("M206 74 412 40V130Z", "a2") + p("M186 90H226L236 200H176Z", "pc") + r(182, 60, 48, 30, 5, "ts") + p("M178 62 206 38 234 62Z", "p")
            + p("M182 132H230L233 160H179Z", "p") + p("M0 188C90 168 150 200 236 186S360 172 412 190V232H0Z", "p") + p("M0 210C100 196 220 222 412 202V232H0Z", "tc"))


def poster(kind, x, y, w=124):
    """A made-up film poster, two wide by three high, drawn at 124 x 186."""
    art = {
        "low": r(0, 0, 124, 186, 0, "ts") + o(84, 50, 22, "f2") + p("M0 104C30 90 60 116 124 98V186H0Z", "p") + p("M0 128C40 116 70 140 124 124V186H0Z", "tc") + p("M0 154C40 144 84 164 124 150V186H0Z", "pc"),
        "arms": r(0, 0, 124, 186, 0, "p") + o(62, 88, 52, "a1") + fish("cuttlecinema", 14, 40, 96, "pc"),
        "ink": r(0, 0, 124, 186, 0, "pc") + o(62, 62, 34, "tc") + p("M59 60H65V160H59Z", "p") + p("M62 118C40 116 26 100 24 80 48 80 62 96 62 118ZM62 142C84 140 98 124 100 104 76 104 62 120 62 142Z", "p") + p("M0 160C40 150 84 150 124 160V186H0Z", "p"),
        "jelly": r(0, 0, 124, 186, 0, "tc") + p("M24 82C24 44 100 44 100 82 92 90 82 82 74 88 66 94 58 94 50 88 42 82 32 90 24 82Z", "p")
                 + p("M40 92q-10 22 0 40t-2 34h6q8-18-2-36t4-38ZM60 96q-8 22 2 42t-2 36h6q6-20-2-38t2-40ZM80 92q-8 20 2 38t0 34h6q6-18-2-36t0-36Z", "p"),
        "salt": r(0, 0, 124, 186, 0, "sc") + p("M0 186 50 96 82 146 100 118 124 160V186Z", "p") + o(88, 56, 16, "ts"),
    }[kind]
    shrink.n += 1
    name = f"cut{shrink.n}"
    return (f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{w}" height="{w * 1.5}" rx="16"/></clipPath>'
            f'<g clip-path="url(#{name})"><g transform="translate({x} {y}) scale({round(w / 124, 3)})">{art}</g></g>')


def shelf(y, name, says, films):
    out = t(16, y, name, 17, "s", 700) + t(16, y + 19, says, 12.5, "v") + i("next", 372, y - 14, "v")
    for n, (kind, film, year) in enumerate(films):
        x = 16 + n * 136
        out += poster(kind, x, y + 32) + (t(x + 4, y + 238, film, 14, "s", 500) + t(x + 4, y + 255, year, 12.5, "v") if y < 500 else "")
    return out


def cinema_home():
    out = (status() + fish("cuttlecinema", 16, 70, 28, "p") + t(52, 91, "CuttleCinema", 21, "s", 700) + i("search", 324, 72, "s") + i("settings", 372, 72, "s")
           + chip(12, 124, 44, "All", True) + chip(64, 124, 84, "Tide Pool") + chip(156, 124, 104, "Home server") + r(268, 124, 40, 32, 8, "h") + i("add", 278, 130, "s", 20))
    out += t(16, 194, "Carry on watching", 17, "s", 700)
    for x, art, name, label, done in ((16, art_harbour(), "Tidewater", "S1 E1 · The Lamp", 128), (248, art_railway(), "The Night Line", "S2 E4 · Snow", 60)):
        out += shrink(art, x, 208, 220, 124, 16) + r(x + 8, 322, 204, 4, 2, "wdim") + r(x + 8, 322, done, 4, 2, "p2") + t(x + 4, 353, name, 14, "s", 500) + t(x + 4, 370, label, 12.5, "v")
    out += shelf(412, "New films", "Tide Pool · Films", (("low", "Low Water", "2024"), ("ink", "The Ink Garden", "2023"), ("arms", "Eight Arms", "2025")))
    return out + shelf(708, "Calm evenings", "Home server · Films", (("jelly", "", ""), ("salt", "", ""), ("low", "", ""))) + nav(CINEMA, 0)


def cinema_episode():
    out = status() + shrink(art_harbour(), 0, 48, W, 232, 0) + r(0, 276, W, 4, 0, "wdim") + r(0, 276, 150, 4, 0, "p2")
    out += t(12, 312, "Tidewater", 22, "s", 500) + t(12, 335, "S1 E1 · The Lamp", 14, "pt", 500) + t(12, 356, "2024\u2002 24 min\u2002 IMDb 8.1", 12.5, "v")
    out += t(16, 394, "Season 1 episodes", 16.5, "s", 700) + r(12, 406, 176, 146, 16, "sc")
    for x, art, label, name, c in ((18, art_harbour(), "S1 E1", "The Lamp", "osc"), (202, art_bay(), "S1 E2", "No Ships", "s")):
        out += shrink(art, x, 412, 164, 92, 12) + t(x + 4, 522, label, 12, c, 500) + t(x + 4, 541, name, 14, c, 500)
    out += shrink(art_tides(), 386, 412, 164, 92, 12)
    out += t(16, 590, "Streams for S1 E1", 16.5, "s", 700) + t(16, 618, "Tide Pool", 14, "pt", 500)
    for n, (name, says, on) in enumerate((("Tide Pool 1080p", "x264, 1.2 GB", 1), ("Tide Pool 4K HDR", "HEVC, 4.8 GB", 0), ("Home server", "The original file, 2.1 GB", 0))):
        y = 630 + n * 74
        out += r(12, y, 388, 66, 16, "sc" if on else "h") + i("play", 26, y + 21, "osc" if on else "pt") + t(64, y + 28, name, 14.5, "osc" if on else "s", 500) + t(64, y + 48, says, 12.5, "osc" if on else "v")
    return out + bar()


SCREENS = {
    "cinema-home": (cinema_home, "CuttleCinema’s home screen, with shows to carry on watching and rows of made-up film posters"),
    "cinema-episode": (cinema_episode, "An episode in CuttleCinema, with the season’s other episodes and a choice of streams"),
    "tube-home": (tube_home, "CuttleTube’s home screen, with topics along the top and two videos"),
    "tube-player": (tube_player, "A video in CuttleTube, with sponsor segments marked on the bar, a dislike count and a download button"),
    "tube-sponsor": (tube_sponsor, "CuttleTube’s settings for which kinds of segment SponsorBlock skips"),
    "feed-home": (feed_home, "CuttleFeed’s home screen, with Bluesky posts and an RSS article in one list"),
    "feed-discover": (feed_discover, "Bluesky feeds to pin to Home or save in CuttleFeed"),
    "feed-article": (feed_article, "An article from an RSS feed, open in CuttleFeed’s reader"),
    "notes-home": (notes_home, "CuttleNotes, with notes and checklists as coloured cards"),
    "notes-note": (notes_note, "A note about an allotment, with tick boxes and a drawing"),
    "apps-home": (apps_home, "Cuttle Apps, with two apps up to date and one ready to install"),
}


def tidy(svg):
    svg = re.sub(r'="(-?\d+)\.0"', r'="\1"', svg)
    return re.sub(r'(\d+\.\d{2})\d+', r'\1', svg)


def main():
    page = PAGE.read_text(encoding="utf-8")

    def draw(match):
        name = match[1]
        function, says = SCREENS[name]
        body = tidy(function())
        return (f'<!-- screen:{name} --><svg class="scr" viewBox="0 0 {W} {H}" role="img" aria-label="{says}">'
                f'<g id="s-{name}" class="scn">{r(0, 0, W, H, 0, "f")}{body}</g></svg><!-- /screen -->')

    page, count = re.subn(r"<!-- screen:([\w-]+) -->.*?<!-- /screen -->", draw, page, flags=re.S)
    PAGE.write_text(page, encoding="utf-8")
    print(f"{count} screens drawn")


if __name__ == "__main__":
    main()
