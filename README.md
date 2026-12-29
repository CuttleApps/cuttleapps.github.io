<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/cuttleapps.github.io-dark.svg">
  <img src="assets/readme/cuttleapps.github.io.svg" alt="Cuttle Apps" width="100%">
</picture>

This is the website for [Cuttle Apps](https://github.com/CuttleApps). It's at <https://cuttleapps.github.io>.

It's plain HTML, CSS and JavaScript, so there's nothing to build. Pushing to `main` publishes it with GitHub Pages.

| Page | What it's for |
| --- | --- |
| `index.html` | The apps, how AI is used, credits |
| `news.html` | What changed in each app, also as an Atom feed in `feed.xml` |
| `help.html` | Installing, updating, checking a download and fixing problems |
| `privacy.html`, `legal.html` | The policies the apps link to |
| `404.html` | The page for a wrong address |

`assets/shoal.css` holds the shared colours, sizes and parts. `assets/palette.js` works out a Material You
palette from a wallpaper colour, and `assets/theme.js` applies the saved one to every page before it's drawn.

What's planned for the apps is in the [roadmap](ROADMAP.md).

## Working on it

Run `python3 -m http.server` and open <http://localhost:8000>. Run `python3 scripts/check-site.py` before
you push: it finds broken links, missing files, repeated ids and invalid data. Pull requests run it too.

When you change a stylesheet or script, change the `?v=` after its name wherever it's used, so browsers
fetch the new one.

Animations are in `assets/ocean.css` and `assets/ocean.js`. They stop for people who ask for reduced motion,
when the pause button is pressed, and while the page is hidden.

## Data that updates itself

GitHub Actions keeps `releases.json` and `feed.xml` (hourly, `scripts/releases.py`), `contributors.json`
(daily) and `followers.json` (hourly) up to date. The home page also asks GitHub whether there are newer builds.

`scripts/readme-headers.py` draws the picture at the top of each app's README from its icon, in a light and a
dark version. An hourly workflow runs it. To preview, use `--local-root` with a folder holding the app
repositories. An app's `.shoal-app.json` sets its name and description.

The app screens on the home page are drawn by `scripts/draw-screens.py` as SVG in Material colour roles, so they follow the theme. Change a screen there, run it, and commit `index.html` too. `scripts/draw-qr.py` draws the QR code; run it again if the address changes. `checksums.json` lists the SHA-256 of every APK ever released, so "Check your download" can name an older build; `scripts/releases.py` keeps it up to date. The "Take screenshots" workflow takes real pictures of the apps for `shots/`, which the app READMEs use.

## AI disclosure

This site was mostly made by AI. Claude, from Anthropic, wrote most of the pages, styles and scripts, and drew
the pictures. By 28 December 2026 it was credited on 42 of the 50 changes here, not counting automatic updates.
[calamityCocoa](https://github.com/calamityCocoa) decides what goes on it. The site has more on
[how AI is used in the apps](https://cuttleapps.github.io/#ai).

## Licence and support

Free software under the GPL-3.0. If you'd like to give something, there's a [Liberapay page](https://liberapay.com/CuttleApps).
