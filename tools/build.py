#!/usr/bin/env python3
"""Generate the animated, theme-aware SVG panels of the organisation profile.

Standard library only. Run from the repository root:

    python3 tools/build.py

Writes every panel to profile/assets/. Facts come from docs/sources.md; change them there
first, then here.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "profile" / "assets"
DATA = Path(__file__).resolve().parent / "data"

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"

# Brand palette, from sunprime.it (css/base.min.css).
NAVY = "#000D33"
BLUE = "#0043FF"
LIME = "#F6FF97"
ORANGE = "#F26B43"
GRAY = "#ADB5BD"

THEMES = {
    "light": {
        "bg": "#F4F5FA", "edge": "#E1E5F0", "ink": NAVY, "soft": "#4D5675",
        "faint": "#8A93AD", "line": "#D5DAE8", "dot": "#C9CFE0",
        "solar": ORANGE, "bess": BLUE, "hi": BLUE, "track": "#E4E8F2",
    },
    "dark": {
        "bg": NAVY, "edge": "#1B2A5C", "ink": "#FFFFFF", "soft": "#B8C0D9",
        "faint": "#7480A6", "line": "#24346B", "dot": "#24346B",
        "solar": ORANGE, "bess": "#5C8AFF", "hi": LIME, "track": "#14224D",
    },
}

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def logo_paths() -> tuple[list[str], list[str]]:
    """Return (mark, wordmark) path data from the site's logo (viewBox 0 0 138 32)."""
    d = re.findall(r' d="([^"]+)"', (DATA / "logo.svg").read_text())
    return d[:4], d[4:]


MARK, WORDMARK = logo_paths()


def svg(w: int, h: int, title: str, css: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
        f'height="{h}" role="img" aria-label="{esc(title)}" font-family="{FONT}">'
        f"<title>{esc(title)}</title><style>{css}{REDUCED}</style>{body}</svg>\n"
    )


def card(w: int, h: int, t: dict) -> str:
    return (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="24" fill="{t["bg"]}" '
            f'stroke="{t["edge"]}" stroke-width="2"/>')


def text(x, y, s, size, fill, weight=400, anchor="start", extra="", spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing is not None else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{ls} {extra}>{esc(s)}</text>')


def eyebrow(x, y, s, t):
    return text(x, y, s.upper(), 13, t["hi"] if t["bg"] == NAVY else t["soft"], 700, spacing=2.2)


ENTER = (".up{animation:up .9s cubic-bezier(.2,.7,.2,1) backwards}"
         "@keyframes up{from{opacity:0;transform:translateY(14px)}}"
         ".grow{transform-box:fill-box;transform-origin:0 50%;"
         "animation:grow 1.6s cubic-bezier(.2,.7,.2,1) backwards}"
         "@keyframes grow{from{transform:scaleX(0)}}"
         ".rise{transform-box:fill-box;transform-origin:50% 100%;"
         "animation:rise 1.4s cubic-bezier(.2,.7,.2,1) backwards}"
         "@keyframes rise{from{transform:scaleY(0)}}")


def delay(s: float) -> str:
    return f'style="animation-delay:{s:.2f}s"'


# --------------------------------------------------------------------------- hero
def hero() -> str:
    w, h = 1200, 480
    horizon = 318
    css = (ENTER +
           ".sun{animation:sunrise 3.2s cubic-bezier(.2,.7,.2,1) backwards}"
           "@keyframes sunrise{from{transform:translateY(150px)}}"
           ".halo{transform-box:fill-box;transform-origin:center;animation:halo 4.5s ease-out infinite}"
           "@keyframes halo{0%{transform:scale(.6);opacity:.55}100%{transform:scale(2.1);opacity:0}}"
           ".pv{animation:pv 6s ease-in-out infinite}"
           "@keyframes pv{0%,100%{opacity:0}12%{opacity:.55}32%{opacity:0}}"
           ".spark{animation:spark 3s ease-in-out infinite}"
           "@keyframes spark{0%,100%{opacity:.15}50%{opacity:1}}")
    b = [
        "<defs>"
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}"/>'
        f'<stop offset=".62" stop-color="#001652"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>'
        '<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#F6FF97" stop-opacity=".55"/>'
        '<stop offset=".45" stop-color="#F26B43" stop-opacity=".18"/><stop offset="1" stop-color="#F26B43" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="disc" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#FFFFFF"/>'
        f'<stop offset=".35" stop-color="{LIME}"/><stop offset="1" stop-color="#F2C94C"/></radialGradient>'
        '<radialGradient id="bl" cx=".1" cy="1" r=".8"><stop offset="0" stop-color="#0043FF" stop-opacity=".45"/>'
        '<stop offset="1" stop-color="#0043FF" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#001A66"/>'
        f'<stop offset="1" stop-color="{NAVY}"/></linearGradient>'
        f'<linearGradient id="hz" x1="0" x2="1"><stop offset="0" stop-color="{LIME}" stop-opacity="0"/>'
        f'<stop offset=".72" stop-color="{LIME}" stop-opacity=".9"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}" stop-opacity=".55"/><stop offset=".45" stop-color="{NAVY}" stop-opacity="0"/><stop offset="1" stop-color="{NAVY}" stop-opacity=".65"/></linearGradient>'
        f'<clipPath id="above"><rect width="{w}" height="{horizon}"/></clipPath>'
        f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="24"/></clipPath>'
        "</defs>",
        f'<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#sky)"/>',
        f'<rect width="{w}" height="{h}" fill="url(#bl)"/>',
    ]
    # stars / sparks
    for i, (x, y) in enumerate([(640, 60), (720, 120), (1110, 70), (1040, 40), (560, 190),
                                (1150, 210), (820, 50), (690, 250), (480, 40)]):
        b.append(f'<circle class="spark" cx="{x}" cy="{y}" r="1.6" fill="#FFFFFF" {delay(i * .37)}/>')
    # sun
    sx, sy = 905, 196
    b.append(f'<g clip-path="url(#above)"><g class="sun">'
             f'<circle cx="{sx}" cy="{sy}" r="230" fill="url(#glow)"/>')
    for i in range(3):
        b.append(f'<circle class="halo" cx="{sx}" cy="{sy}" r="96" fill="none" stroke="{LIME}" '
                 f'stroke-width="1.5" {delay(i * 1.5)}/>')
    b.append(f'<circle cx="{sx}" cy="{sy}" r="96" fill="url(#disc)"/>')
    sc = 3.6
    b.append(f'<g transform="translate({sx - 15 * sc:.1f},{sy - 16 * sc:.1f}) scale({sc})" fill="{NAVY}">'
             + "".join(f'<path d="{d}"/>' for d in MARK) + "</g>")
    b.append("</g></g>")
    # ground + PV field in perspective
    b.append(f'<rect y="{horizon}" width="{w}" height="{h - horizon}" fill="url(#ground)"/>')
    vx, K, lift = 760.0, 165.0, 9.0
    z = 1.0
    r = 0
    while z < 7:
        z1 = z * 1.16
        step, pw = 0.5, 0.4
        lo = int(math.floor((-60 - vx) * z / K / step)) - 1
        hi = int(math.ceil((w + 60 - vx) * z / K / step)) + 1
        for c in range(lo, hi):
            X0, X1 = c * step, c * step + pw

            def P(X, Z, up=0.0):
                return vx + X * K / Z, horizon + (K - up) / Z

            pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in
                           (P(X0, z), P(X1, z), P(X1, z1, lift * 6), P(X0, z1, lift * 6)))
            b.append(f'<polygon points="{pts}" fill="#071F73" stroke="#2F57D4" stroke-width=".6"/>')
            dl = (c * step * K / z + 900) / 1400 * 2.4 + r * 0.35
            b.append(f'<polygon class="pv" points="{pts}" fill="{LIME}" {delay(dl)}/>')
        z = z1 * 1.3
        r += 1
    b.append(f'<rect y="{horizon}" width="{w}" height="{h - horizon}" fill="url(#fade)"/>')
    b.append(f'<rect y="{horizon - 1}" width="{w}" height="2" fill="url(#hz)"/>')
    # copy
    b.append(f'<g class="up" transform="translate(64,58) scale(1.55)" fill="#FFFFFF">'
             + "".join(f'<path d="{d}"/>' for d in MARK + WORDMARK) + "</g>")
    b.append(f'<g class="up" {delay(.3)}>'
             + text(64, 160, "Where others see idle land,", 46, "#FFFFFF", 700, spacing=-0.8)
             + f'<text x="64" y="214" font-size="46" font-weight="700" letter-spacing="-0.8" fill="#FFFFFF">'
               f'we see <tspan fill="{LIME}">energy.</tspan></text></g>')
    b.append(f'<g class="up" {delay(.6)}>'
             + text(64, 256, "An integrated energy platform that develops, builds and operates", 18, "#C9D1EA")
             + text(64, 280, "utility-scale solar PV and battery storage across Italy.", 18, "#C9D1EA")
             + "</g>")
    b.append(f'<g class="up" {delay(.9)}>'
             f'<rect x="64" y="404" width="220" height="40" rx="20" fill="{NAVY}" fill-opacity=".72" stroke="{LIME}" stroke-width="1.2"/>'
             + text(174, 429, "L'ENERGIA OVUNQUE.", 14, LIME, 700, "middle", spacing=2.4)
             + "</g>")
    b.append(f'<g class="up" {delay(1.1)}>'
             + text(1136, 436, "Independent power producer · Milano · since 2020", 14, "#C9D1EA", 500, "end")
             + "</g></g>")
    return svg(w, h, "Sunprime — where others see idle land, we see energy. Integrated platform that "
               "develops, builds and operates utility-scale solar PV and battery storage across Italy.",
               css, "".join(b))


# --------------------------------------------------------------------------- numbers
def numbers(t: dict) -> str:
    w, h = 1200, 430
    b = [card(w, h, t), eyebrow(48, 60, "By the numbers", t),
         text(48, 98, "A platform built to scale.", 30, t["ink"], 700, spacing=-0.5)]

    def figure(x, y, big, unit, cap, color, d, size=64):
        return (f'<g class="up" {delay(d)}>'
                f'<text x="{x}" y="{y}" fill="{t["ink"]}" font-weight="800" letter-spacing="-2">'
                f'<tspan font-size="{size}">{esc(big)}</tspan><tspan font-size="24" dx="6" letter-spacing="0" '
                f'fill="{color}" font-weight="700">{esc(unit)}</tspan></text>'
                + text(x, y + 26, cap, 14, t["soft"], 500) + "</g>")

    def tag(x, y, label, color):
        return (f'<circle cx="{x + 6}" cy="{y - 5}" r="6" fill="{color}"/>'
                + text(x + 20, y, label, 13, t["ink"], 700, spacing=1.8))

    # Solar
    b.append(tag(48, 150, "SOLAR PV", t["solar"]))
    b.append(figure(48, 222, "359", "MWp", "in operation", t["solar"], .1))
    b.append(figure(300, 222, ">1", "GWp", "backlog", t["solar"], .25))
    bw = 520
    op = bw * 359 / 1359
    b.append(f'<rect x="48" y="272" width="{bw}" height="12" rx="6" fill="{t["track"]}"/>')
    b.append(f'<rect class="grow" x="48" y="272" width="{bw}" height="12" rx="6" fill="{t["solar"]}" fill-opacity=".28" {delay(.6)}/>')
    b.append(f'<rect class="grow" x="48" y="272" width="{op:.1f}" height="12" rx="6" fill="{t["solar"]}" {delay(.3)}/>')
    b.append(text(48, 306, "operating vs. backlog", 12, t["faint"], 500))
    # BESS
    x0 = 632
    b.append(f'<line x1="600" y1="138" x2="600" y2="306" stroke="{t["line"]}" stroke-width="1.5"/>')
    b.append(tag(x0, 150, "BATTERY STORAGE · BESS", t["bess"]))
    b.append(figure(x0, 222, "20.16", "MW", "in operation", t["bess"], .2, 50))
    b.append(figure(x0 + 196, 222, "250", "MW", "under construction", t["bess"], .35, 50))
    b.append(figure(x0 + 390, 222, "1.5", "GW", "backlog", t["bess"], .5, 50))
    tot = 20.16 + 250 + 1500
    bx, bw2 = x0, 520
    b.append(f'<rect x="{bx}" y="272" width="{bw2}" height="12" rx="6" fill="{t["track"]}"/>')
    b.append(f'<rect class="grow" x="{bx}" y="272" width="{bw2}" height="12" rx="6" fill="{t["bess"]}" fill-opacity=".22" {delay(.8)}/>')
    b.append(f'<rect class="grow" x="{bx}" y="272" width="{bw2 * 270.16 / tot:.1f}" height="12" rx="6" fill="{t["bess"]}" fill-opacity=".6" {delay(.55)}/>')
    b.append(f'<rect class="grow" x="{bx}" y="272" width="{max(bw2 * 20.16 / tot, 8):.1f}" height="12" rx="6" fill="{t["bess"]}" {delay(.3)}/>')
    b.append(text(bx, 306, "operating · under construction · backlog", 12, t["faint"], 500))
    # strip
    b.append(f'<line x1="48" y1="336" x2="{w - 48}" y2="336" stroke="{t["line"]}" stroke-width="1.5"/>')
    stats = [(">€950M", "equity & project financing"), ("180", "professionals"),
             ("6", "sites across Italy"), ("2020", "founded in Milano")]
    for i, (v, c) in enumerate(stats):
        x = 48 + i * 276
        b.append(f'<g class="up" {delay(.6 + i * .12)}>' + text(x, 384, v, 30, t["hi"] if t["bg"] == NAVY else t["ink"], 800, spacing=-0.6)
                 + text(x, 406, c, 14, t["soft"], 500) + "</g>")
    return svg(w, h, "By the numbers: solar PV 359 MWp in operation and over 1 GWp backlog; battery storage "
               "20.16 MW in operation, 250 MW under construction, 1.5 GW backlog; over 950 million euro of "
               "equity and project financing; 180 professionals; 6 sites; founded 2020.", ENTER, "".join(b))


# --------------------------------------------------------------------------- value chain
CHAIN = [
    ("Origination", "Site & surface", "scouting"),
    ("Development", "Design &", "permitting"),
    ("Engineering", "Technical &", "structural design"),
    ("Procurement", "Suppliers &", "materials"),
    ("Construction", "Civil & electrical", "works"),
    ("Connection", "Grid", "integration"),
    ("Asset Mgmt", "Monitoring of", "operating assets"),
    ("O&M", "Ordinary & extra-", "ordinary maintenance"),
]


def chain(t: dict) -> str:
    w, h = 1200, 350
    n = len(CHAIN)
    xs = [100 + i * (1000 / (n - 1)) for i in range(n)]
    y = 200
    cycle = 6.0
    css = (ENTER +
           f".flow{{animation:flow {cycle}s linear infinite}}"
           f"@keyframes flow{{from{{stroke-dashoffset:1100}}to{{stroke-dashoffset:0}}}}"
           f".node{{animation:node {cycle}s ease-in-out infinite}}"
           f"@keyframes node{{0%,100%{{fill:{t['bg']}}}6%,14%{{fill:{t['hi']}}}24%{{fill:{t['bg']}}}}}"
           f".num{{animation:num {cycle}s ease-in-out infinite}}"
           f"@keyframes num{{0%,100%{{fill:{t['ink']}}}6%,14%{{fill:{t['bg']}}}24%{{fill:{t['ink']}}}}}")
    b = [card(w, h, t), eyebrow(48, 60, "One platform · every phase in-house", t),
         text(48, 98, "From the first site visit to the last kilowatt-hour.", 30, t["ink"], 700, spacing=-0.5),
         f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{t["line"]}" stroke-width="3"/>',
         f'<line class="flow" x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{t["hi"]}" '
         f'stroke-width="3" stroke-linecap="round" stroke-dasharray="90 1010"/>']
    step = cycle * (1000 / 1100) / (n - 1) * 0.95
    for i, (name, d1, d2) in enumerate(CHAIN):
        x = xs[i]
        dl = i * step
        b.append(f'<g class="up" {delay(i * .08)}>'
                 f'<circle class="node" cx="{x:.1f}" cy="{y}" r="27" fill="{t["bg"]}" stroke="{t["hi"]}" '
                 f'stroke-width="2.5" {delay(dl)}/>'
                 + text(f"{x:.1f}", y + 6, f"{i + 1:02d}", 16, t["ink"], 800, "middle", f'class="num" {delay(dl)}')
                 + text(f"{x:.1f}", y + 62, name, 16, t["ink"], 700, "middle")
                 + text(f"{x:.1f}", y + 84, d1, 13, t["soft"], 400, "middle")
                 + text(f"{x:.1f}", y + 101, d2, 13, t["soft"], 400, "middle") + "</g>")
    return svg(w, h, "Integrated value chain, every phase in-house: " +
               ", ".join(c[0] for c in CHAIN) + ".", css, "".join(b))


# --------------------------------------------------------------------------- milestones
def milestones(t: dict) -> str:
    w, h = 1200, 470
    years = list(range(2020, 2027))
    xs = {yr: 130 + i * (940 / 6) for i, yr in enumerate(years)}
    axis = 342
    capital = {2021: (100, "equity"), 2022: (148, "project fin. I"), 2024: (204, "project fin. II"),
               2026: (507, "project fin. III")}
    events = {2020: "Sunprime founded", 2021: "€100M equity raised", 2022: "First project financing",
              2023: "", 2024: "100 MWp connected", 2025: "200 MWp connected", 2026: "300 MWp connected"}
    b = [card(w, h, t), eyebrow(48, 60, "Milestones", t),
         text(48, 98, "Six years of capital, connections and growth.", 30, t["ink"], 700, spacing=-0.5),
         f'<line x1="70" y1="{axis}" x2="{w - 70}" y2="{axis}" stroke="{t["line"]}" stroke-width="2"/>']
    scale = 175 / 507
    for i, yr in enumerate(years):
        x = xs[yr]
        if yr in capital:
            v, lbl = capital[yr]
            bh = v * scale
            b.append(f'<rect class="rise" x="{x - 30:.1f}" y="{axis - bh:.1f}" width="60" height="{bh:.1f}" '
                     f'rx="8" fill="{t["bess"]}" {delay(.2 + i * .12)}/>')
            b.append(f'<g class="up" {delay(.9 + i * .12)}>'
                     + text(f"{x:.1f}", f"{axis - bh - 30:.1f}", f"€{v}M", 20, t["ink"], 800, "middle")
                     + text(f"{x:.1f}", f"{axis - bh - 12:.1f}", lbl, 12, t["soft"], 500, "middle") + "</g>")
        b.append(f'<circle cx="{x:.1f}" cy="{axis}" r="6" fill="{t["bg"]}" stroke="{t["ink"]}" stroke-width="2.5"/>')
        b.append(text(f"{x:.1f}", axis + 36, str(yr), 18, t["ink"] if events[yr] else t["faint"], 800, "middle"))
        if events[yr]:
            b.append(text(f"{x:.1f}", axis + 58, events[yr], 13, t["soft"], 500, "middle"))
        if "MWp" in events[yr]:
            b.append(f'<g class="up" {delay(1.4 + i * .1)}><rect x="{x - 34:.1f}" y="{axis + 72}" width="68" height="24" '
                     f'rx="12" fill="{t["solar"]}"/>'
                     + text(f"{x:.1f}", axis + 89, events[yr].split()[0], 13, "#FFFFFF", 800, "middle") + "</g>")
    b.append(text(w - 48, 98, "Over €950M raised in equity and project financing", 14, t["soft"], 500, "end"))
    return svg(w, h, "Milestones: 2020 founded; 2021 100 million euro equity; 2022 first project financing, "
               "148 million; 2024 second project financing, 204 million, and 100 MWp connected; 2025 200 MWp "
               "connected; 2026 third project financing, 507 million, and 300 MWp connected.",
               ENTER, "".join(b))


# --------------------------------------------------------------------------- footprint
SITES = [  # name, role, lat, lon, people
    ("Milano", "Headquarters", 45.4642, 9.1900, 108),
    ("Calvatone", "Central operations base", 45.1290, 10.4400, 44),
    ("Torino", "Regional hub", 45.0703, 7.6869, 10),
    ("Padova", "Regional hub", 45.4064, 11.8768, 10),
    ("Salerno", "Regional hub", 40.6824, 14.7681, 5),
    ("Bologna", "Regional hub", 44.4949, 11.3426, 3),
]
PROJECTS = [  # label, kind, lat, lon, metric
    ("Rosarno (RC)", "Ground-mounted PV", 38.4870, 15.9786, "17 GWh / year"),
    ("Ascoli Piceno (AP)", "Rooftop PV · OSI", 42.8540, 13.5750, "12 GWh / year"),
    ("San Giorgio Canavese (TO)", "Battery storage", 45.3350, 7.7980, "10 MW / 40 MWh"),
]


def inside(x, y, ring):
    c = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c


def footprint(t: dict) -> str:
    w, h = 1200, 660
    polys = json.loads((DATA / "italy.json").read_text())["polygons"]
    k, kx = 56.0, 56.0 * math.cos(math.radians(42))
    lon0, lat0, ox, oy = 6.55, 47.15, 40, 40

    def proj(lat, lon):
        return ox + (lon - lon0) * kx, oy + (lat0 - lat) * k

    step = 8.0
    dots = []
    y = oy
    while y < h - 30:
        x = ox
        while x < 600:
            lon, lat = lon0 + (x - ox) / kx, lat0 - (y - oy) / k
            for poly in polys:
                if inside(lon, lat, poly[0]) and not any(inside(lon, lat, r) for r in poly[1:]):
                    dots.append((x, y))
                    break
            x += step
        y += step
    css = (ENTER +
           ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.8s ease-out infinite}"
           "@keyframes ping{0%{transform:scale(.4);opacity:.9}100%{transform:scale(2.6);opacity:0}}"
           ".twinkle{animation:tw 3.6s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}")
    b = [card(w, h, t)]
    b.append(f'<g fill="{t["dot"]}">' + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.5"/>' for x, y in dots) + "</g>")
    # sites
    for i, (name, role, lat, lon, n) in enumerate(SITES):
        x, y = proj(lat, lon)
        r = 4 + math.sqrt(n) * 0.9
        b.append(f'<circle class="ping" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="{t["hi"]}" '
                 f'stroke-width="2" {delay(i * .45)}/>')
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{t["hi"]}" stroke="{t["bg"]}" stroke-width="2"/>')
    for i, (label, kind, lat, lon, m) in enumerate(PROJECTS):
        x, y = proj(lat, lon)
        b.append(f'<rect class="twinkle" x="{x - 6:.1f}" y="{y - 6:.1f}" width="12" height="12" '
                 f'transform="rotate(45 {x:.1f} {y:.1f})" fill="{t["solar"]}" stroke="{t["bg"]}" '
                 f'stroke-width="2" {delay(i * .8)}/>')
    # right column
    X = 640
    b.append(eyebrow(X, 80, "One team, across Italy", t))
    b.append(text(X, 120, "180 people · 6 sites", 32, t["ink"], 800, spacing=-0.6))
    y = 168
    for i, (name, role, lat, lon, n) in enumerate(SITES):
        b.append(f'<g class="up" {delay(.1 + i * .1)}>'
                 f'<circle cx="{X + 7}" cy="{y - 5}" r="6" fill="{t["hi"]}"/>'
                 + text(X + 24, y, name, 16, t["ink"], 700)
                 + text(X + 130, y, role, 14, t["soft"], 400)
                 + text(w - 48, y, str(n), 16, t["ink"], 800, "end") + "</g>")
        b.append(f'<rect x="{X + 24}" y="{y + 9}" width="{w - 48 - X - 24}" height="5" rx="2.5" fill="{t["track"]}"/>')
        b.append(f'<rect class="grow" x="{X + 24}" y="{y + 9}" width="{(w - 48 - X - 24) * n / 108:.1f}" height="5" '
                 f'rx="2.5" fill="{t["hi"]}" {delay(.3 + i * .1)}/>')
        y += 44
    y += 22
    b.append(f'<line x1="{X}" y1="{y - 22}" x2="{w - 48}" y2="{y - 22}" stroke="{t["line"]}" stroke-width="1.5"/>')
    b.append(eyebrow(X, y + 12, "Flagship projects", t))
    y += 52
    for i, (label, kind, lat, lon, m) in enumerate(PROJECTS):
        b.append(f'<g class="up" {delay(.8 + i * .12)}>'
                 f'<rect x="{X + 1}" y="{y - 11}" width="11" height="11" transform="rotate(45 {X + 6.5} {y - 5.5})" fill="{t["solar"]}"/>'
                 + text(X + 24, y, label, 16, t["ink"], 700)
                 + text(X + 24, y + 22, kind, 14, t["soft"], 400)
                 + text(w - 48, y, m, 16, t["ink"], 800, "end") + "</g>")
        y += 54
    return svg(w, h, "Footprint: 180 people across six sites — Milano headquarters (108), Calvatone central "
               "operations base (44), Torino (10), Padova (10), Salerno (5) and Bologna (3). Flagship projects: "
               "Rosarno ground-mounted PV, 17 GWh a year; OSI rooftop PV in Ascoli Piceno, 12 GWh a year; "
               "San Giorgio Canavese battery storage, 10 MW / 40 MWh.", css, "".join(b))


# --------------------------------------------------------------------------- solutions
def icon(kind: str, c: str, a: str) -> str:
    s = f'fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "ground":
        return (f'<circle cx="44" cy="14" r="7" fill="{a}"/>'
                f'<path {s} d="M4 50h56M10 44l8-16h18l-8 16zM30 44l8-16h18l-8 16zM18 44v6M38 44v6"/>')
    if kind == "agri":
        return (f'<path {s} d="M8 22l10-12h36l-10 12zM14 22v28M48 22v28M4 50h56"/>'
                f'<path fill="{a}" d="M31 50c0-10 4-16 12-18-1 9-5 14-12 18zM31 50c0-8-3-13-10-15 1 8 4 12 10 15z"/>')
    if kind == "bess":
        return (f'<path {s} d="M10 18h40a4 4 0 0 1 4 4v24a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4V22a4 4 0 0 1 4-4zM54 28h4v8h-4"/>'
                f'<path fill="{a}" d="M33 22l-12 15h9l-3 11 12-15h-9z"/>')
    if kind == "roof":
        return (f'<path {s} d="M6 50V28l26-16 26 16v22zM24 50V38h16v12"/>'
                f'<path fill="{a}" d="M14 26l18-11 18 11-4 2.5-14-8.5-14 8.5z"/>')
    return (f'<path {s} d="M6 50V36l9-7 9 7v14zM40 50V36l9-7 9 7v14zM23 18l9-7 9 7v10H23z"/>'
            f'<circle cx="32" cy="40" r="4" fill="{a}"/><path {s} d="M24 44l5-2M40 44l-5-2M32 28v8"/>')


SOLUTIONS = [
    ("ground", "Utility-scale solar", "Ground-mounted plants", "on suitable land"),
    ("agri", "Agrivoltaics", "Energy and farming", "on the same land"),
    ("bess", "Battery storage", "Grid stability ·", "250 MW in construction"),
    ("roof", "Rooftop solar", "PV + asbestos removal", "at zero cost"),
    ("cer", "Energy communities", "CER development and", "management, end to end"),
]


def solutions(t: dict) -> str:
    w, h = 1200, 330
    b = [card(w, h, t), eyebrow(48, 60, "What we build", t),
         text(48, 98, "Five ways to turn untapped surfaces into energy.", 30, t["ink"], 700, spacing=-0.5)]
    cw, gap = 208, 16
    for i, (k, title, d1, d2) in enumerate(SOLUTIONS):
        x = 48 + i * (cw + gap)
        b.append(f'<g class="up" {delay(i * .12)}>'
                 f'<rect x="{x}" y="128" width="{cw}" height="170" rx="18" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>'
                 + text(x + cw - 18, 156, f"{i + 1:02d}", 13, t["faint"], 700, "end")
                 + f'<g transform="translate({x + 18},144) scale(.8)">{icon(k, t["ink"], t["solar"])}</g>'
                 + text(x + 18, 230, title, 17, t["ink"], 800)
                 + text(x + 18, 256, d1, 13, t["soft"], 400)
                 + text(x + 18, 274, d2, 13, t["soft"], 400) + "</g>")
    return svg(w, h, "What we build: utility-scale solar, agrivoltaics, battery storage, rooftop solar with "
               "asbestos removal, renewable energy communities.", ENTER, "".join(b))


# --------------------------------------------------------------------------- project cards
PROJECT_CARDS = {
    "rosarno": ("Ground-mounted PV", "Rosarno", "Reggio Calabria",
                ["Two 5 MWp single-axis", "tracker plants on", "industrial land"],
                [("17 GWh", "annual output"), ("12/2025", "connected")], "ground"),
    "osi": ("Rooftop PV", "OSI · Ascoli Piceno", "Marche",
            ["An industrial rooftop", "turned into a power", "plant"],
            [("12 GWh", "annual output"), ("10/2025", "connected")], "roof"),
    "san-giorgio": ("Battery storage", "San Giorgio Canavese", "Torino",
                    ["Sunprime's first", "connected BESS"],
                    [("10 / 40", "MW / MWh"), ("09/2026", "in operation")], "bess"),
}


def project(key: str, t: dict) -> str:
    kind, name, region, desc, metrics, ic = PROJECT_CARDS[key]
    w, h = 380, 300
    accent = t["bess"] if ic == "bess" else t["solar"]
    b = [card(w, h, t),
         f'<rect x="28" y="28" width="{len(kind) * 8.9 + 26:.0f}" height="26" rx="13" fill="{accent}"/>',
         text(42, 46, kind.upper(), 11, "#FFFFFF", 800, spacing=1.4),
         f'<g transform="translate({w - 76},24) scale(.75)">{icon(ic, t["faint"], accent)}</g>',
         text(28, 100, name, 24, t["ink"], 800, spacing=-0.4),
         text(28, 124, region, 14, t["soft"], 500)]
    for i, line in enumerate(desc):
        b.append(text(28, 158 + i * 20, line, 14, t["soft"], 400))
    b.append(f'<line x1="28" y1="222" x2="{w - 28}" y2="222" stroke="{t["line"]}" stroke-width="1.5"/>')
    for i, (v, c) in enumerate(metrics):
        x = 28 + i * 170
        b.append(text(x, 256, v, 22, t["ink"], 800, spacing=-0.4) + text(x, 278, c, 12, t["soft"], 500))
    b.append(text(w - 28, 124, "view project →", 13, t["hi"] if t["bg"] == NAVY else BLUE, 700, "end"))
    return svg(w, h, f"{name} ({region}) — {kind}: " + " ".join(desc) + ". " +
               "; ".join(f"{v} {c}" for v, c in metrics) + ".", "", "".join(b))


# --------------------------------------------------------------------------- avatar
def avatar() -> str:
    s = 512
    sc = 11
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" width="{s}" height="{s}">'
            f'<rect width="{s}" height="{s}" fill="{NAVY}"/>'
            f'<g transform="translate({s / 2 - 15 * sc},{s / 2 - 16 * sc}) scale({sc})" fill="#FFFFFF">'
            + "".join(f'<path d="{d}"/>' for d in MARK) + "</g></svg>\n")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"hero.svg": hero()}
    for name, t in THEMES.items():
        files[f"numbers-{name}.svg"] = numbers(t)
        files[f"value-chain-{name}.svg"] = chain(t)
        files[f"milestones-{name}.svg"] = milestones(t)
        files[f"footprint-{name}.svg"] = footprint(t)
        files[f"solutions-{name}.svg"] = solutions(t)
        for key in PROJECT_CARDS:
            files[f"project-{key}-{name}.svg"] = project(key, t)
    for fn, content in files.items():
        (OUT / fn).write_text(content, encoding="utf-8")
    (ROOT / "tools" / "avatar.svg").write_text(avatar(), encoding="utf-8")
    total = sum(len(c.encode()) for c in files.values())
    print(f"wrote {len(files)} panels, {total / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
