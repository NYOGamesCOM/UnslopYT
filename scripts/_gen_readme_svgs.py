#!/usr/bin/env python3
"""Generate SVG-first README assets for UnslopYT (Nodefleet visual language)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "readme"
PAGES = ASSETS / "pages"
BUTTONS = ASSETS / "buttons"

BG0 = "#0d1017"
BG1 = "#121624"
BG2 = "#161b28"
LINE = "#252c3d"
FG = "#ffffff"
BODY = "#c9cfdd"
MUTED = "#9aa3b5"
DIM = "#6f7789"
G = "#69e8ad"
B = "#76baff"
V = "#b39aff"
GOLD = "#ffce73"
RED = "#ff8f8f"
SANS = "Inter, 'Segoe UI', Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
W = 1200


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def shell(height: float, title: str, desc: str, accent: str, part: str, num: str, body: str) -> str:
    sid = slug(title)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height:.2f}" viewBox="0 0 {W} {height:.2f}" role="img" aria-labelledby="{sid}-t {sid}-d">
  <title id="{sid}-t">{esc(title)}</title>
  <desc id="{sid}-d">{esc(desc)}</desc>
  <defs>
    <linearGradient id="{sid}-bg" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{BG0}"/><stop offset="1" stop-color="#1a1730"/>
    </linearGradient>
    <pattern id="{sid}-grid" width="34" height="34" patternUnits="userSpaceOnUse">
      <path d="M34 0H0V34" fill="none" stroke="#ffffff" stroke-opacity=".028"/>
    </pattern>
  </defs>
  <rect width="{W}" height="{height:.2f}" rx="28" fill="url(#{sid}-bg)"/>
  <rect width="{W}" height="{height:.2f}" rx="28" fill="url(#{sid}-grid)"/>
  <circle cx="1070" cy="90" r="220" fill="{accent}" opacity=".045"/>
  <circle cx="120" cy="{height - 100:.2f}" r="200" fill="{V}" opacity=".04"/>
  <rect x="46" y="46" width="6" height="58" rx="3" fill="{accent}"/>
  <text x="72" y="66" fill="{accent}" font-family="{SANS}" font-size="13" font-weight="750" letter-spacing="2.8">{esc(part)}  ·  {esc(num)}</text>
  <text x="72" y="112.7" fill="{FG}" font-family="{SANS}" font-size="39">{esc(title)}</text>
  <text x="1148" y="108" fill="{accent}" font-family="{SANS}" font-size="74" font-weight="800" text-anchor="end" opacity=".12">{esc(num)}</text>
  <line x1="46" y1="200" x2="1154" y2="200" stroke="{LINE}"/>
{body}
</svg>'''


def card(x: float, y: float, w: float, h: float, fill: str = BG2) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{fill}" stroke="{LINE}" stroke-width="1"/>'


def prose_lines(x: float, y: float, lines: list[str], *, fill: str = BODY, size: float = 17, lh: float = 29) -> str:
    out = []
    for i, line in enumerate(lines):
        out.append(
            f'<text x="{x}" y="{y + i * lh:.2f}" fill="{fill}" font-family="{SANS}" font-size="{size}">{esc(line)}</text>'
        )
    return "\n".join(out)


def bullet_block(x: float, y: float, items: list[str], accent: str) -> tuple[str, float]:
    out = []
    cursor = y
    for item in items:
        out.append(f'<rect x="{x}" y="{cursor - 5:.2f}" width="7" height="7" rx="3.5" fill="{accent}"/>')
        out.append(
            f'<text x="{x + 22}" y="{cursor + 2:.2f}" fill="{BODY}" font-family="{SANS}" font-size="17">{esc(item)}</text>'
        )
        cursor += 32
    return "\n".join(out), cursor


def button_svg(label: str, accent: str = G, width: int | None = None) -> str:
    # Approximate width from label length
    w = width or max(120, int(32 + len(label) * 8.4 + 28))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="42" viewBox="0 0 {w} 42" role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="40.5" rx="20.25" fill="{BG1}" stroke="{accent}" stroke-opacity=".45" stroke-width="1.5"/>
  <circle cx="19" cy="21" r="3.4" fill="{accent}"/>
  <text x="32" y="26.2" fill="{FG}" font-family="{SANS}" font-size="14.5" font-weight="700">{esc(label)}</text>
  <path d="M{w - 23} 16l6 5-6 5" fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''


def gen_banner() -> None:
    write(
        ASSETS / "banner.svg",
        f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="360" viewBox="0 0 1200 360" role="img" aria-labelledby="title description">
  <title id="title">UnslopYT</title>
  <desc id="description">Firefox extension that hides YouTube videos carrying the official Made with AI disclosure.</desc>
  <defs>
    <linearGradient id="background" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#10121b"/><stop offset="1" stop-color="#1b1730"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{G}"/><stop offset=".52" stop-color="{B}"/><stop offset="1" stop-color="{V}"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".045"/>
    </pattern>
  </defs>
  <rect width="1200" height="360" rx="28" fill="url(#background)"/>
  <rect width="1200" height="360" rx="28" fill="url(#grid)"/>
  <circle cx="1060" cy="68" r="155" fill="#946dff" opacity=".10"/>
  <circle cx="1090" cy="290" r="120" fill="{RED}" opacity=".10"/>
  <rect x="64" y="58" width="8" height="244" rx="4" fill="url(#accent)"/>
  <text x="104" y="104" fill="#b9b8cb" font-family="{SANS}" font-size="17" font-weight="700" letter-spacing="4">FIREFOX  /  YOUTUBE FILTER</text>
  <text x="100" y="190" fill="{FG}" font-family="{SANS}" font-size="68" font-weight="800" letter-spacing="-2">UNSLOPYT</text>
  <text x="104" y="234" fill="#d2d0df" font-family="{SANS}" font-size="22">Hide videos YouTube already labeled as Made with AI.</text>
  <text x="104" y="278" fill="#9997ad" font-family="{SANS}" font-size="15">Official disclosures only  ·  Local cache  ·  No guessing from titles or thumbnails</text>
  <g transform="translate(880 88)">
    <rect x="0" y="20" width="220" height="148" rx="18" fill="#161925" stroke="{RED}" stroke-opacity=".7"/>
    <rect x="18" y="42" width="120" height="68" rx="10" fill="#22202a" opacity=".9"/>
    <rect x="148" y="42" width="54" height="18" rx="9" fill="{RED}"/>
    <text x="175" y="55" fill="{FG}" font-family="{SANS}" font-size="11" font-weight="800" text-anchor="middle">AI</text>
    <text x="18" y="136" fill="{MUTED}" font-family="{SANS}" font-size="12">feed card</text>
    <path d="M10 10l200 148M210 10L10 158" stroke="{RED}" stroke-width="3" stroke-opacity=".85" stroke-linecap="round"/>
  </g>
  <rect x="104" y="316" width="1096" height="2" rx="1" fill="url(#accent)" opacity=".8"/>
</svg>''',
    )


def gen_hero_stats() -> None:
    write(
        ASSETS / "hero-stats.svg",
        f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="220" viewBox="0 0 1200 220" role="img" aria-labelledby="hero-stats-t hero-stats-d">
  <title id="hero-stats-t">UnslopYT at a glance</title>
  <desc id="hero-stats-d">Official labels only, local-only storage, Firefox Manifest V3, zero third-party servers.</desc>
  <defs>
    <linearGradient id="hero-stats-bg" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{BG0}"/><stop offset="1" stop-color="#1a1730"/>
    </linearGradient>
    <pattern id="hero-stats-grid" width="34" height="34" patternUnits="userSpaceOnUse">
      <path d="M34 0H0V34" fill="none" stroke="#ffffff" stroke-opacity=".028"/>
    </pattern>
  </defs>
  <rect width="1200" height="220" rx="28" fill="url(#hero-stats-bg)"/>
  <rect width="1200" height="220" rx="28" fill="url(#hero-stats-grid)"/>
  <rect x="46" y="46" width="1108" height="128" rx="20" fill="#111622" stroke="{LINE}" stroke-width="1"/>
  <text x="192" y="110" fill="{G}" font-family="{SANS}" font-size="34" font-weight="800" text-anchor="middle">YT</text>
  <text x="192" y="134" fill="{MUTED}" font-family="{SANS}" font-size="12.5">official labels</text>
  <line x1="328" y1="72" x2="328" y2="146" stroke="{LINE}"/>
  <text x="464" y="110" fill="{B}" font-family="{SANS}" font-size="34" font-weight="800" text-anchor="middle">00</text>
  <text x="464" y="134" fill="{MUTED}" font-family="{SANS}" font-size="12.5">remote servers</text>
  <line x1="600" y1="72" x2="600" y2="146" stroke="{LINE}"/>
  <text x="736" y="110" fill="{V}" font-family="{SANS}" font-size="34" font-weight="800" text-anchor="middle">MV3</text>
  <text x="736" y="134" fill="{MUTED}" font-family="{SANS}" font-size="12.5">Firefox extension</text>
  <line x1="872" y1="72" x2="872" y2="146" stroke="{LINE}"/>
  <text x="1008" y="110" fill="{GOLD}" font-family="{SANS}" font-size="34" font-weight="800" text-anchor="middle">LOC</text>
  <text x="1008" y="134" fill="{MUTED}" font-family="{SANS}" font-size="12.5">verdict cache</text>
</svg>''',
    )


def gen_footer() -> None:
    write(
        ASSETS / "footer.svg",
        f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="120" viewBox="0 0 1200 120" role="img" aria-label="UnslopYT footer">
  <defs>
    <linearGradient id="footer-bg" x1="0" y1="0" x2="1" y2="1">
      <stop stop-color="{BG0}"/><stop offset="1" stop-color="#1a1730"/>
    </linearGradient>
    <linearGradient id="footer-ac" x1="0" y1="0" x2="1" y2="0">
      <stop stop-color="{G}"/><stop offset=".5" stop-color="{B}"/><stop offset="1" stop-color="{V}"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="120" rx="28" fill="url(#footer-bg)"/>
  <rect x="46" y="34" width="1108" height="2" rx="1" fill="url(#footer-ac)" opacity=".75"/>
  <text x="600" y="78" fill="{MUTED}" font-family="{SANS}" font-size="14" font-weight="700" letter-spacing="3" text-anchor="middle">UNSLOPYT  /  OFFICIAL AI LABELS ONLY</text>
</svg>''',
    )


def gen_buttons() -> dict[str, str]:
    specs = [
        ("What it does", G),
        ("How it works", B),
        ("Install", V),
        ("Privacy", GOLD),
        ("Limits", RED),
    ]
    mapping = {}
    for label, accent in specs:
        fname = f"link-{slug(label)}.svg"
        write(BUTTONS / fname, button_svg(label, accent))
        mapping[label] = fname
    return mapping


def page_what() -> None:
    bullets, by = bullet_block(
        78,
        290,
        [
            "Hides AI-labeled cards on Home, Search, Related, playlists, and Shorts shelves",
            "On a watch / Shorts page, pauses playback and offers a one-click override",
            "Toggle on/off from the toolbar popup; keeps a local hidden count",
            "Never classifies from titles, thumbnails, or channel vibes",
        ],
        G,
    )
    h = by + 80
    body = f'''  <text x="72" y="164" fill="{MUTED}" font-family="{SANS}" font-size="16.5">Strip the Made with AI clutter from your feed — using YouTube’s own disclosure, nothing else.</text>
  {card(46, 232, 1108, h - 260)}
  <text x="78" y="268" fill="{G}" font-family="{SANS}" font-size="12" font-weight="750" letter-spacing="2.2">FEATURES</text>
  {bullets}'''
    write(
        PAGES / "01-what-it-does.svg",
        shell(h, "What it does", "Hide YouTube videos that carry the official Made with AI / altered-content disclosure.", G, "GUIDE", "01", body),
    )


def page_how() -> None:
    rows = [
        ("01", "DOM badge", "If a card or watch page already shows YouTube’s AI badge / How this was made AI copy, hide immediately.", G),
        ("02", "Innertube", "For visible cards without a feed badge, query youtubei/v1/next and read howThisWasMadeSectionViewModel.", B),
        ("03", "Ignore noise", "Skip non-AI disclosures such as Captured with a camera or auto-dubbed audio tracks.", V),
    ]
    parts = [card(46, 232, 1108, 420)]
    parts.append(f'<text x="78" y="268" fill="{B}" font-family="{SANS}" font-size="12" font-weight="750" letter-spacing="2.2">DETECTION PIPELINE</text>')
    y = 300
    for num, title, desc, accent in rows:
        parts.append(f'<rect x="78" y="{y}" width="1044" height="92" rx="14" fill="#131926" fill-opacity=".72"/>')
        parts.append(f'<text x="100" y="{y + 38}" fill="{accent}" font-family="{SANS}" font-size="22" font-weight="800">{num}</text>')
        parts.append(f'<text x="160" y="{y + 34}" fill="{FG}" font-family="{SANS}" font-size="18" font-weight="700">{esc(title)}</text>')
        parts.append(f'<text x="160" y="{y + 62}" fill="{BODY}" font-family="{SANS}" font-size="15">{esc(desc)}</text>')
        y += 108
    parts.append(f'<text x="72" y="164" fill="{MUTED}" font-family="{SANS}" font-size="16.5">Two fast paths, one rule: only hide when YouTube itself says the content is AI / altered.</text>')
    body = "\n".join(parts)
    write(
        PAGES / "02-how-it-works.svg",
        shell(700, "How it works", "DOM labels first, then Innertube disclosure lookup, with a persistent local verdict cache.", B, "GUIDE", "02", body),
    )


def page_install() -> None:
    steps = [
        ("1", "Open about:debugging#/runtime/this-firefox"),
        ("2", "Click Load Temporary Add-on…"),
        ("3", "Select manifest.json from this repo root"),
        ("4", "Browse YouTube — AI-labeled cards disappear"),
    ]
    parts = [
        f'<text x="72" y="164" fill="{MUTED}" font-family="{SANS}" font-size="16.5">Temporary install for local development. Reloading Firefox clears temporary add-ons.</text>',
        card(46, 232, 1108, 320),
        f'<text x="78" y="268" fill="{V}" font-family="{SANS}" font-size="12" font-weight="750" letter-spacing="2.2">FIREFOX  ·  TEMPORARY ADD-ON</text>',
    ]
    y = 300
    for num, text in steps:
        parts.append(f'<circle cx="96" cy="{y + 8}" r="14" fill="{V}" fill-opacity=".18" stroke="{V}" stroke-opacity=".7"/>')
        parts.append(f'<text x="96" y="{y + 13}" fill="{V}" font-family="{SANS}" font-size="13" font-weight="800" text-anchor="middle">{num}</text>')
        if text.startswith("Open about:"):
            parts.append(f'<text x="128" y="{y + 13}" fill="{BODY}" font-family="{SANS}" font-size="17">Open </text>')
            parts.append(f'<rect x="170" y="{y - 4}" width="390" height="26" rx="6" fill="#0b1219" stroke="#233029"/>')
            parts.append(f'<text x="178" y="{y + 14}" fill="{G}" font-family="{MONO}" font-size="13.5">about:debugging#/runtime/this-firefox</text>')
        elif "manifest.json" in text:
            parts.append(f'<text x="128" y="{y + 13}" fill="{BODY}" font-family="{SANS}" font-size="17">Select </text>')
            parts.append(f'<rect x="182" y="{y - 4}" width="138" height="26" rx="6" fill="#0b1219" stroke="#233029"/>')
            parts.append(f'<text x="190" y="{y + 14}" fill="{G}" font-family="{MONO}" font-size="13.5">manifest.json</text>')
            parts.append(f'<text x="330" y="{y + 13}" fill="{BODY}" font-family="{SANS}" font-size="17"> from this repo root</text>')
        else:
            parts.append(f'<text x="128" y="{y + 13}" fill="{BODY}" font-family="{SANS}" font-size="17">{esc(text)}</text>')
        y += 56
    parts.append(f'<rect x="46" y="580" width="1108" height="96" rx="20" fill="#171225" stroke="{V}" stroke-opacity=".32"/>')
    parts.append(f'<rect x="46" y="580" width="6" height="96" rx="3" fill="{V}"/>')
    parts.append(f'<text x="78" y="620" fill="{V}" font-family="{SANS}" font-size="12" font-weight="750" letter-spacing="2.2">PERMANENT INSTALL</text>')
    parts.append(f'<text x="78" y="650" fill="#d5dae6" font-family="{SANS}" font-size="16">Zip this repo root and sign via addons.mozilla.org, or keep reloading from about:debugging.</text>')
    write(
        PAGES / "03-install.svg",
        shell(720, "Install", "Load the Manifest V3 package from the repo root in Firefox temporary debugging.", V, "GUIDE", "03", "\n".join(parts)),
    )


def page_privacy() -> None:
    bullets, by = bullet_block(
        78,
        290,
        [
            "No accounts, analytics SDKs, or third-party trackers",
            "Settings and the verdict cache stay in browser.storage.local",
            "Network traffic is only to youtube.com (disclosure lookups)",
            "Nothing is uploaded to an UnslopYT server — there isn’t one",
        ],
        GOLD,
    )
    h = by + 80
    body = f'''  <text x="72" y="164" fill="{MUTED}" font-family="{SANS}" font-size="16.5">Runs entirely in your browser. The only remote calls are the ones YouTube already makes for itself.</text>
  {card(46, 232, 1108, h - 260)}
  <text x="78" y="268" fill="{GOLD}" font-family="{SANS}" font-size="12" font-weight="750" letter-spacing="2.2">LOCAL ONLY</text>
  {bullets}'''
    write(
        PAGES / "04-privacy.svg",
        shell(h, "Privacy", "No accounts, analytics, or third-party servers — storage and cache stay on device.", GOLD, "GUIDE", "04", body),
    )


def page_limits() -> None:
    bullets, by = bullet_block(
        78,
        290,
        [
            "YouTube only labels some AI content — unlabeled slop still shows",
            "YouTube markup and disclosure wording change; selectors may need updates",
            "Innertube checks force English (hl: en) so phrase matching stays stable",
            "Fail-open: a lookup error never hides a video by accident",
        ],
        RED,
    )
    h = by + 80
    body = f'''  <text x="72" y="164" fill="{MUTED}" font-family="{SANS}" font-size="16.5">Honest boundaries so the extension doesn’t over-promise.</text>
  {card(46, 232, 1108, h - 260)}
  <text x="78" y="268" fill="{RED}" font-family="{SANS}" font-size="12" font-weight="750" letter-spacing="2.2">KNOW BEFORE YOU INSTALL</text>
  {bullets}'''
    write(
        PAGES / "05-limits.svg",
        shell(h, "Limits", "Only official YouTube AI disclosures are filtered; unlabeled AI still appears.", RED, "GUIDE", "05", body),
    )


def write_readme(buttons: dict[str, str]) -> None:
    def btn(label: str, href: str) -> str:
        return f'<a href="{href}"><img src="assets/readme/buttons/{buttons[label]}" alt="{label}" height="42"></a>'

    md = f'''<!-- Generated by scripts/_gen_readme_svgs.py — edit the generator, not this file. -->

<div align="center">
  <img src="assets/readme/banner.svg" alt="UnslopYT — Firefox extension that hides YouTube videos carrying the official Made with AI disclosure" width="100%">
</div>

<img src="assets/readme/hero-stats.svg" alt="UnslopYT at a glance: official labels only, zero remote servers, Firefox MV3, local verdict cache" width="100%">

<p align="center">
  {btn("What it does", "#what-it-does")}
  &nbsp; {btn("How it works", "#how-it-works")}
  &nbsp; {btn("Install", "#install")}
  &nbsp; {btn("Privacy", "#privacy")}
  &nbsp; {btn("Limits", "#limits")}
</p>

<a id="what-it-does"></a>

<img src="assets/readme/pages/01-what-it-does.svg" alt="What it does — Hide YouTube videos that carry the official Made with AI / altered-content disclosure" width="100%">

<a id="how-it-works"></a>

<img src="assets/readme/pages/02-how-it-works.svg" alt="How it works — DOM labels first, then Innertube disclosure lookup, with a persistent local verdict cache" width="100%">

<a id="install"></a>

<img src="assets/readme/pages/03-install.svg" alt="Install — Load the Manifest V3 package from the repo root in Firefox temporary debugging" width="100%">

<a id="privacy"></a>

<img src="assets/readme/pages/04-privacy.svg" alt="Privacy — No accounts, analytics, or third-party servers — storage and cache stay on device" width="100%">

<a id="limits"></a>

<img src="assets/readme/pages/05-limits.svg" alt="Limits — Only official YouTube AI disclosures are filtered; unlabeled AI still appears" width="100%">

<img src="assets/readme/footer.svg" alt="UnslopYT — official AI labels only" width="100%">
'''
    write(ROOT / "README.md", md)


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    PAGES.mkdir(parents=True, exist_ok=True)
    BUTTONS.mkdir(parents=True, exist_ok=True)
    gen_banner()
    gen_hero_stats()
    gen_footer()
    buttons = gen_buttons()
    page_what()
    page_how()
    page_install()
    page_privacy()
    page_limits()
    write_readme(buttons)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
