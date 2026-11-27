#!/usr/bin/env python3
"""Generate the WORLD NEWS front-page SVG (newspaper infographic style).

Deterministic: pure geometry from the story table below, no randomness, no network
at render time. Layout: masthead, kicker stats, timestamped day bar, 3 lead stories
with flat illustrations, 10 story tiles, world map with numbered pins, 'also' list,
date-check footer. Rendered to 1024x1024 by main.ts via @resvg.
"""
import html, math

W = H = 1024
M = 22            # outer margin
INK = "#1d232e"   # near-black ink
PAPER = "#f7f2e8" # newsprint
RED = "#a01f2e"   # masthead red
BLUE = "#1e448c"
RULE = "#c9c0ae"  # hairline
GREY = "#6d6758"

# ---------- verified stories (sources: wires of 26-27 Nov 2026) ----------
LEADS = [
    {"no": 1, "place": "PYONGYANG", "cat": "DEFENCE", "head": "Kim vows a bigger nuclear arsenal",
     "body": "Kim calls for more warheads on a tour of nuclear plants.", "src": "KCNA / Reuters", "tag": "REPORTED",
     "art": "missile"},
    {"no": 2, "place": "USA", "cat": "ECONOMY", "head": "Black Friday opens: $12.9bn day",
     "body": "Stores open on the biggest shopping day; Adobe sees a record $12.9bn online.", "src": "Adobe", "tag": "FORECAST",
     "art": "shopping"},
    {"no": 3, "place": "GERMANY", "cat": "LABOUR", "head": "Amazon workers strike in 20 countries",
     "body": "Make Amazon Pay walkouts hit warehouses on Black Friday.", "src": "UNI Global", "tag": "REPORTED",
     "art": "union"},
]
TILES = [
    {"no": 4, "place": "GAZA", "head": "Katz warns Gaza move may displace a million", "src": "Wires", "tag": "REPORTED", "art": "city"},
    {"no": 5, "place": "WELLINGTON", "head": "NZ final count lands today; no majority", "src": "Electoral Commission", "tag": "OFFICIAL", "art": "ballot"},
    {"no": 6, "place": "LONDON", "head": "Tube drivers begin 8 days of strikes", "src": "Wires", "tag": "REPORTED", "art": "train"},
    {"no": 7, "place": "BRUSSELS", "head": "EU leaders meet on budget and Ukraine aid", "src": "Wires", "tag": "REPORTED", "art": "eu"},
    {"no": 8, "place": "HANOI", "head": "Vietnam races for a US trade deal", "src": "Wires", "tag": "REPORTED", "art": "ship"},
    {"no": 9, "place": "WASHINGTON", "head": "US clears $622m F-16 kit sale to Ukraine", "src": "US State Dept", "tag": "OFFICIAL", "art": "jet"},
    {"no": 10, "place": "KHARTOUM", "head": "Sudanese return to a ruined capital", "src": "Wires", "tag": "REPORTED", "art": "ruins"},
    {"no": 11, "place": "BASHKORTOSTAN", "head": "Four tanks burn at Russian oil station", "src": "Wires", "tag": "REPORTED", "art": "tanks"},
    {"no": 12, "place": "STRAIT OF HORMUZ", "head": "Tankers diverted as Gulf attacks spread", "src": "Wires", "tag": "REPORTED", "art": "tanker"},
    {"no": 13, "place": "BRASILIA", "head": "Brazil names bank chief finance minister", "src": "Wires", "tag": "REPORTED", "art": "bank"},
]
ALSO = [
    (14, "Kim halts aid to North Korea", "Wires"), (15, "Germany pays Syrians to go home", "Wires"),
    (16, "Estonia shuts rail border", "Wires"), (17, "Myanmar rejects genocide ruling", "Wires"),
    (18, "France warns of cyber threat", "Wires"), (19, "Khartoum dismisses Addis plan", "Wires"),
    (20, "Iraqq calls talks on Erbil row", "Wires"), (21, "Iraq jails 8 Frenchmen for ISIS", "Wires"),
    (22, "Saudi-Turkey defence pact talks", "Wires"), (23, "US praises Syria arms seizure", "Wires"),
    (24, "UN backs Palestine economy plan", "UN"), (25, "PNG unveils three-country policy", "Wires"),
    (26, "Italy slams Ukraine Libya strike", "Wires"), (27, "Armenia to expel Russian troops", "Wires"),
    (28, "Zelensky defends guarantees", "Wires"), (29, "Brazil condemns Trump tariffs", "Wires"),
    (30, "Hong Kong marks tower fire year", "Wires"), (31, "Two held over royal home burglary", "Wires"),
    (32, "Le Pen attacks EU budget deal", "Wires"), (33, "Jolie and Pitt settle lawsuit", "Wires"),
    (34, "France, Vanuatu feud over isles", "Wires"), (35, "Trump defends tariff stance", "Wires"),
    (36, "Erdogan welcomes Hafter", "Wires"),
]
DAYBAR = ["00:00 Kim's vow", "01:00 NZ count", "05:00 Amazon strikes", "07:00 Tube strikes",
          "11:00 Black Friday", "12:00 EU leaders"]
KICKER = [("20+", "AMAZON STRIKE COUNTRIES"), ("$12.9B", "BLACK FRIDAY ONLINE SALES"),
          ("$622M", "F-16 SALE TO UKRAINE"), ("8", "TUBE STRIKE DAYS"),
          ("400,000", "SPECIAL VOTES IN NZ COUNT"), ("1M", "PALESTINIANS KATZ WARNS")]
DATECHECK = ("Every story here came in, or was first reported, on Friday 27 November 2026. LEFT OUT (other days): "
             "Gaza strikes, 10 killed (26 Nov) · UK net migration 7,000 (26 Nov) · Ibiza tanker, 1 dead (26 Nov) · "
             "Depardieu to stand trial (26 Nov) · Bangkok blast, 9 hurt (26 Nov) · Jazan refinery strike, 1 killed (26 Nov) · "
             "Ebola 12,021 cases (26 Nov) · India cabinet scheme (25 Nov) · Macy's parade postponed (25 Nov).")

def esc(s):
    return html.escape(str(s), quote=True)

def art(kind, x, y, w, h):
    """Flat editorial illustration inside a box. Returns SVG group."""
    g = [f'<g clip-path="url(#c{kind}{int(x)}{int(y)})">']
    g.append(f'<clipPath id="c{kind}{int(x)}{int(y)}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
    g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#dfe6ea"/>')
    cx, cy = x + w/2, y + h/2
    if kind == "missile":
        g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#101c30"/>')
        g.append(f'<circle cx="{x+w*0.78}" cy="{y+h*0.3}" r="{h*0.14}" fill="#e8d9a0" opacity="0.9"/>')
        g.append(f'<rect x="{cx-6}" y="{y+h*0.18}" width="12" height="{h*0.5}" rx="6" fill="#cfd6dd"/>')
        g.append(f'<path d="M {cx-6} {y+h*0.18} L {cx} {y+h*0.06} L {cx+6} {y+h*0.18} Z" fill="#a33"/>')
        g.append(f'<rect x="{cx-16}" y="{y+h*0.68}" width="32" height="5" fill="#4a5560"/>')
        g.append(f'<circle cx="{cx}" cy="{y+h*0.78}" r="6" fill="#e8b96b"/>')
        for i in range(8):
            sx = x + (i+1)*w/9
            g.append(f'<circle cx="{sx:.0f}" cy="{y+h*0.16}" r="1.2" fill="#cfd8e4"/>')
    elif kind == "shopping":
        g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h*0.3}" fill="#a01f2e"/>')
        g.append(f'<rect x="{x+w*0.06}" y="{y+h*0.3}" width="{w*0.88}" height="{h*0.62}" fill="#f0e3c8" stroke="{INK}" stroke-width="1.5"/>')
        bags = ["#c8412e", "#2e6fa3", "#3a8a4a", "#d9a13c", "#7a4fa3"]
        bw = w*0.14
        for i, c in enumerate(bags):
            bx = x + w*0.1 + i*(bw + w*0.04)
            by = y + h*0.5
            g.append(f'<rect x="{bx:.0f}" y="{by:.0f}" width="{bw:.0f}" height="{h*0.32:.0f}" fill="{c}" stroke="{INK}" stroke-width="1.2"/>')
            g.append(f'<path d="M {bx+bw*0.2:.0f} {by:.0f} q {bw*0.3:.0f} -{h*0.12:.0f} {bw*0.6:.0f} 0" fill="none" stroke="{INK}" stroke-width="1.4"/>')
        g.append(f'<circle cx="{x+w*0.8}" cy="{y+h*0.42}" r="{h*0.1}" fill="{RED}"/>')
        g.append(f'<text x="{x+w*0.8}" y="{y+h*0.45}" font-size="{h*0.11}" fill="#fff" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold">%</text>')
    elif kind == "union":
        g.append(f'<rect x="{x}" y="{y+h*0.55}" width="{w}" height="{h*0.08}" fill="#8a2f24"/>')
        g.append(f'<rect x="{x}" y="{y+h*0.63}" width="{w}" height="{h*0.37}" fill="#3d464f"/>')
        for sx, lab in [(0.12, "PAY"), (0.42, "FAIR"), (0.72, "UNION")]:
            bx = x + w*sx
            g.append(f'<rect x="{bx:.0f}" y="{y+h*0.18:.0f}" width="{w*0.2:.0f}" height="{h*0.2:.0f}" fill="#e9e4d5" stroke="{INK}" stroke-width="1.3"/>')
            g.append(f'<text x="{bx+w*0.1:.0f}" y="{y+h*0.31:.0f}" font-size="{h*0.11}" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" fill="{INK}">{lab}</text>')
        g.append(f'<circle cx="{cx}" cy="{y+h*0.75}" r="{h*0.12}" fill="#e4b98a"/>')
        g.append(f'<rect x="{cx-h*0.1:.0f}" y="{y+h*0.84:.0f}" width="{h*0.2:.0f}" height="{h*0.16:.0f}" fill="#4a6fa3"/>')
    elif kind == "city":
        g.append(f'<rect x="{x}" y="{y+h*0.62}" width="{w}" height="{h*0.38}" fill="#c8b98f"/>')
        for i, (bx, bh, bw2) in enumerate([(0.05,0.45,0.14),(0.22,0.6,0.12),(0.37,0.35,0.16),(0.56,0.52,0.13),(0.72,0.42,0.15),(0.9,0.55,0.1)]):
            g.append(f'<rect x="{x+w*bx:.0f}" y="{y+h*(1-bh)*0.72:.0f}" width="{w*bw2:.0f}" height="{h*bh*0.72:.0f}" fill="#5d5344" stroke="{INK}" stroke-width="0.8"/>')
        g.append(f'<circle cx="{x+w*0.18}" cy="{y+h*0.2}" r="{h*0.1}" fill="#d9772e"/>')
        g.append(f'<path d="M {x+w*0.18:.0f} {y+h*0.32:.0f} L {x+w*0.18:.0f} {y+h*0.5:.0f}" stroke="#8a4a1e" stroke-width="2"/>')
    elif kind == "ballot":
        g.append(f'<rect x="{x+w*0.12}" y="{y+h*0.16}" width="{w*0.76}" height="{h*0.68}" rx="6" fill="#8a5a32" stroke="{INK}" stroke-width="1.4"/>')
        g.append(f'<rect x="{x+w*0.2}" y="{y+h*0.24}" width="{w*0.6}" height="{h*0.52}" rx="3" fill="#f0ead8"/>')
        g.append(f'<path d="M {x+w*0.3:.0f} {y+h*0.5:.0f} L {x+w*0.45:.0f} {y+h*0.66:.0f} L {x+w*0.72:.0f} {y+h*0.34:.0f}" fill="none" stroke="#2e7a3a" stroke-width="{h*0.09}" stroke-linecap="round"/>')
    elif kind == "train":
        g.append(f'<rect x="{x}" y="{y+h*0.45}" width="{w}" height="{h*0.3}" rx="6" fill="#a01f2e"/>')
        g.append(f'<rect x="{x+w*0.08}" y="{y+h*0.5}" width="{w*0.5}" height="{h*0.16}" rx="3" fill="#20303e"/>')
        g.append(f'<circle cx="{cx-30}" cy="{y+h*0.82}" r="8" fill="{INK}"/><circle cx="{cx+30}" cy="{y+h*0.82}" r="8" fill="{INK}"/>')
        g.append(f'<circle cx="{x+w*0.85}" cy="{y+h*0.24}" r="{h*0.12}" fill="#e9e4d5" stroke="{INK}" stroke-width="1.5"/>')
        g.append(f'<path d="M {x+w*0.85:.0f} {y+h*0.24:.0f} L {x+w*0.85:.0f} {y+h*0.36:.0f} M {x+w*0.85:.0f} {y+h*0.24:.0f} L {x+w*0.92:.0f} {y+h*0.28:.0f}" stroke="{INK}" stroke-width="2"/>')
        g.append(f'<rect x="{x}" y="{y+h*0.78}" width="{w}" height="{h*0.22}" fill="#7c8590"/>')
    elif kind == "eu":
        g.append(f'<rect x="{x+w*0.25}" y="{y+h*0.2}" width="{w*0.5}" height="{h*0.55}" fill="#20303e"/>')
        g.append(f'<circle cx="{cx}" cy="{y+h*0.4}" r="{h*0.17}" fill="#e9c33c"/>')
        for i in range(12):
            a = i * 30 * 3.14159/180
            sx = cx + h*0.13*math.cos(a); sy = y+h*0.4 + h*0.13*math.sin(a)
            g.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="2" fill="#e9c33c"/>')
        g.append(f'<path d="M {x+w*0.25:.0f} {y+h*0.75:.0f} h {w*0.5:.0f}" stroke="{INK}" stroke-width="2"/>')
    elif kind == "ship":
        g.append(f'<rect x="{x}" y="{y+h*0.6}" width="{w}" height="{h*0.4}" fill="#3a6f8f"/>')
        g.append(f'<path d="M {x+w*0.1:.0f} {y+h*0.62:.0f} h {w*0.8:.0f} l -{w*0.12:.0f} {h*0.2:.0f} h -{w*0.56:.0f} Z" fill="#a33f2e" stroke="{INK}" stroke-width="1"/>')
        for i in range(3):
            g.append(f'<rect x="{x+w*(0.28+i*0.14):.0f}" y="{y+h*0.44:.0f}" width="{w*0.1:.0f}" height="{h*0.18:.0f}" fill="{"#c8412e" if i%2 else "#2e6fa3"}" stroke="{INK}" stroke-width="0.8"/>')
    elif kind == "jet":
        g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#9db8cc"/>')
        g.append(f'<path d="M {x+w*0.08:.0f} {y+h*0.55:.0f} L {x+w*0.7:.0f} {y+h*0.5:.0f} L {x+w*0.92:.0f} {y+h*0.55:.0f} L {x+w*0.6:.0f} {y+h*0.62:.0f} Z" fill="#5a6b78"/>')
        g.append(f'<path d="M {x+w*0.4:.0f} {y+h*0.54:.0f} L {x+w*0.55:.0f} {y+h*0.3:.0f} L {x+w*0.62:.0f} {y+h*0.52:.0f} Z" fill="#46545f"/>')
        g.append(f'<path d="M {x+w*0.4:.0f} {y+h*0.58:.0f} L {x+w*0.55:.0f} {y+h*0.82:.0f} L {x+w*0.62:.0f} {y+h*0.6:.0f} Z" fill="#46545f"/>')
    elif kind == "ruins":
        g.append(f'<rect x="{x}" y="{y+h*0.7}" width="{w}" height="{h*0.3}" fill="#b8a67f"/>')
        for i in range(4):
            bx = x + w*(0.1+i*0.22)
            bh = h*(0.3 + 0.08*(i%2))
            g.append(f'<rect x="{bx:.0f}" y="{y+h*0.7-bh:.0f}" width="{w*0.15:.0f}" height="{bh:.0f}" fill="#7a6d55" stroke="{INK}" stroke-width="0.8"/>')
            g.append(f'<path d="M {bx:.0f} {y+h*0.7-bh:.0f} l {w*0.05:.0f} -{h*0.08:.0f} l {w*0.1:.0f} {h*0.03:.0f}" fill="none" stroke="{INK}" stroke-width="1"/>')
    elif kind == "tanks":
        g.append(f'<rect x="{x}" y="{y+h*0.75}" width="{w}" height="{h*0.25}" fill="#4a4f45"/>')
        for i in range(3):
            bx = x + w*(0.12+i*0.28)
            g.append(f'<rect x="{bx:.0f}" y="{y+h*0.3:.0f}" width="{w*0.18:.0f}" height="{h*0.45:.0f}" rx="{w*0.03:.0f}" fill="#b8bfc6" stroke="{INK}" stroke-width="1.2"/>')
            g.append(f'<circle cx="{bx+w*0.09:.0f}" cy="{y+h*0.24:.0f}" r="{h*0.07:.0f}" fill="#e8762e" opacity="0.9"/>')
    elif kind == "tanker":
        g.append(f'<rect x="{x}" y="{y+h*0.66}" width="{w}" height="{h*0.34}" fill="#2e5f8a"/>')
        g.append(f'<path d="M {x+w*0.08:.0f} {y+h*0.68:.0f} h {w*0.84:.0f} l -{w*0.1:.0f} {h*0.18:.0f} h -{w*0.64:.0f} Z" fill="#46545f" stroke="{INK}" stroke-width="1"/>')
        g.append(f'<rect x="{x+w*0.2:.0f}" y="{y+h*0.5:.0f}" width="{w*0.5:.0f}" height="{h*0.18:.0f}" fill="#a33f2e"/>')
        g.append(f'<rect x="{x+w*0.76:.0f}" y="{y+h*0.42:.0f}" width="{w*0.08:.0f}" height="{h*0.26:.0f}" fill="#e9e4d5" stroke="{INK}" stroke-width="1"/>')
    elif kind == "bank":
        g.append(f'<rect x="{x}" y="{y+h*0.78}" width="{w}" height="{h*0.22}" fill="#c8b98f"/>')
        g.append(f'<path d="M {x+w*0.12:.0f} {y+h*0.45:.0f} L {cx:.0f} {y+h*0.2:.0f} L {x+w*0.88:.0f} {y+h*0.45:.0f} Z" fill="#5d5344"/>')
        for i in range(4):
            bx = x + w*(0.2+i*0.16)
            g.append(f'<rect x="{bx:.0f}" y="{y+h*0.48:.0f}" width="{w*0.06:.0f}" height="{h*0.3:.0f}" fill="#e9e4d5" stroke="{INK}" stroke-width="0.9"/>')
    g.append('</g>')
    return "\n".join(g)

def tag_chip(tag, x, y):
    colors = {"REPORTED": "#5d5344", "OFFICIAL": BLUE, "FORECAST": "#8a5a1e"}
    c = colors.get(tag, GREY)
    tw = 62
    return (f'<rect x="{x}" y="{y}" width="{tw}" height="15" rx="2" fill="{c}"/>'
            f'<text x="{x+tw/2}" y="{y+11}" font-size="9.5" font-weight="bold" fill="#fff" text-anchor="middle" font-family="DejaVu Sans">{tag}</text>')

parts = []
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="DejaVu Sans">')
parts.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

# ===== masthead =====
my = M
parts.append(f'<text x="{M}" y="{my+16}" font-size="15" font-weight="bold" fill="{RED}" letter-spacing="1">THE WORLD IN ONE DAY</text>')
parts.append(f'<text x="{W-M}" y="{my+16}" font-size="12.5" fill="{INK}" text-anchor="end" font-weight="bold">36 STORIES · 9 REGIONS · 11 FIELDS</text>')
parts.append(f'<line x1="{M}" y1="{my+26}" x2="{W-M}" y2="{my+26}" stroke="{INK}" stroke-width="2.4"/>')
parts.append(f'<text x="{W/2}" y="{my+74}" font-size="52" font-weight="bold" fill="{INK}" text-anchor="middle">Friday 27 November 2026</text>')
parts.append(f'<text x="{W/2}" y="{my+96}" font-size="13.5" fill="{INK}" text-anchor="middle">Kim vows a bigger arsenal, Black Friday opens, and Amazon workers strike in 20 countries.</text>')

# ===== day bar =====
dy = my + 110
parts.append(f'<rect x="{M}" y="{dy}" width="{W-2*M}" height="18" fill="{RED}"/>')
seg = (W - 2*M) / len(DAYBAR)
for i, t in enumerate(DAYBAR):
    parts.append(f'<text x="{M + i*seg + seg/2:.0f}" y="{dy+13}" font-size="9.8" font-weight="bold" fill="#fff" text-anchor="middle">{esc(t)}</text>')

# ===== kicker stats =====
ky = dy + 30
kw = (W - 2*M) / 6
for i, (num, lab) in enumerate(KICKER):
    x = M + i*kw
    parts.append(f'<text x="{x+kw/2:.0f}" y="{ky+16}" font-size="21" font-weight="bold" fill="{INK}" text-anchor="middle">{esc(num)}</text>')
    parts.append(f'<text x="{x+kw/2:.0f}" y="{ky+29}" font-size="8.2" fill="{GREY}" text-anchor="middle">{esc(lab)}</text>')
parts.append(f'<line x1="{M}" y1="{ky+40}" x2="{W-M}" y2="{ky+40}" stroke="{RULE}" stroke-width="1"/>')

# ===== leads =====
ly = ky + 52
lw = (W - 2*M - 24) / 3
lh = 240
for i, s in enumerate(LEADS):
    x = M + i*(lw + 12)
    parts.append(art(s["art"], x, ly, lw, 110))
    parts.append(f'<text x="{x}" y="{ly+128}" font-size="10.5" font-weight="bold" fill="{RED}">{s["no"]} · {esc(s["place"])} · {esc(s["cat"])}</text>')
    # headline possibly 2 lines
    words = s["head"].split()
    lines, cur = [], ""
    for wds in words:
        if len(cur) + len(wds) < 24:
            cur = (cur + " " + wds).strip()
        else:
            lines.append(cur); cur = wds
    lines.append(cur)
    for j, ln in enumerate(lines[:2]):
        parts.append(f'<text x="{x}" y="{ly+146+j*17}" font-size="15.5" font-weight="bold" fill="{INK}">{esc(ln)}</text>')
    bodywords = s["body"].split()
    blines, cur = [], ""
    for wds in bodywords:
        if len(cur) + len(wds) < 42:
            cur = (cur + " " + wds).strip()
        else:
            blines.append(cur); cur = wds
    blines.append(cur)
    for j, ln in enumerate(blines[:2]):
        parts.append(f'<text x="{x}" y="{ly+186+j*14}" font-size="11" fill="#3a4250">{esc(ln)}</text>')
    parts.append(f'<text x="{x}" y="{ly+222}" font-size="9.5" fill="{GREY}">{esc(s["src"])}</text>')
    parts.append(tag_chip(s["tag"], x, ly+230))

# ===== tiles =====
ty = ly + lh + 16
tw = (W - 2*M - 36) / 5
th = 118
for i, s in enumerate(TILES):
    col, row = i % 5, i // 5
    x = M + col*(tw + 9)
    y = ty + row*(th + 14)
    parts.append(art(s["art"], x, y, tw, 52))
    parts.append(f'<text x="{x}" y="{y+66}" font-size="9.8" font-weight="bold" fill="{RED}">{s["no"]} · {esc(s["place"])}</text>')
    words = s["head"].split()
    tlines, cur = [], ""
    for wd in words:
        if len(cur) + len(wd) < 26:
            cur = (cur + " " + wd).strip()
        else:
            tlines.append(cur); cur = wd
    tlines.append(cur)
    for j, ln in enumerate(tlines[:2]):
        parts.append(f'<text x="{x}" y="{y+80+j*12.5}" font-size="10.8" font-weight="bold" fill="{INK}">{esc(ln)}</text>')
    parts.append(f'<text x="{x}" y="{y+108}" font-size="8.8" fill="{GREY}">{esc(s["src"])}</text>')

# ===== world map + also list =====
my2 = ty + 2*(th + 14) + 8
mw = 300
parts.append(f'<rect x="{M}" y="{my2}" width="{mw}" height="210" fill="#dfe6ea" stroke="{RULE}" stroke-width="1"/>')
parts.append(f'<text x="{M+8}" y="{my2+16}" font-size="10.5" font-weight="bold" fill="{INK}" letter-spacing="1">WHERE IT HAPPENED</text>')
# simplified continents (stretched small map)
parts.append(f'''<g transform="translate({M+6} {my2+24}) scale(0.96)">
<path d="M 12 40 L 34 30 L 58 34 L 66 52 L 56 72 L 38 82 L 22 74 L 10 56 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
<path d="M 40 88 L 52 84 L 58 100 L 52 118 L 44 130 L 40 112 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
<path d="M 96 26 L 130 22 L 158 30 L 172 46 L 164 62 L 140 66 L 118 60 L 100 48 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
<path d="M 148 70 L 162 68 L 168 84 L 158 92 L 150 82 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
<path d="M 180 40 L 214 36 L 240 44 L 248 62 L 236 78 L 210 76 L 188 62 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
<path d="M 226 92 L 252 88 L 262 102 L 250 114 L 232 108 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
<path d="M 254 130 L 262 126 L 266 140 L 258 146 Z" fill="#d9c9a3" stroke="#a89873" stroke-width="0.8"/>
</g>''')
PINS = [(1,60,60),(2,60,140),(3,150,40),(4,132,78),(5,262,140),(6,120,36),(7,138,44),(8,208,60),(9,44,52),(10,44,52),(11,196,46),(12,150,60),(13,60,116)]
for n, px, py in PINS[:13]:
    parts.append(f'<circle cx="{M+6+px}" cy="{my2+24+py}" r="7.2" fill="{RED}" stroke="#fff" stroke-width="1.4"/>')
    parts.append(f'<text x="{M+6+px}" y="{my2+24+py+3}" font-size="7.6" font-weight="bold" fill="#fff" text-anchor="middle">{n}</text>')
parts.append(f'<text x="{M+8}" y="{my2+196}" font-size="8" fill="{GREY}">Pins 1–13 = story numbers</text>')

ax = M + mw + 14
aw = W - ax - M
parts.append(f'<text x="{ax}" y="{my2+16}" font-size="10.5" font-weight="bold" fill="{INK}" letter-spacing="1">ALSO ON FRIDAY 27 NOVEMBER — 23 MORE STORIES</text>')
colw = aw / 2
for i, (n, txt, src) in enumerate(ALSO):
    col, row = i % 2, i // 2
    x = ax + col*colw
    y = my2 + 32 + row*13.6
    parts.append(f'<text x="{x}" y="{y:.0f}" font-size="9.8" fill="{INK}"><tspan font-weight="bold" fill="{RED}">{n}</tspan> {esc(txt)} <tspan fill="{GREY}">— {src}</tspan></text>')

# ===== date check footer =====
fy = H - 78
parts.append(f'<rect x="{M}" y="{fy}" width="{W-2*M}" height="64" fill="{INK}"/>')
parts.append(f'<text x="{M+10}" y="{fy+16}" font-size="10" font-weight="bold" fill="#e8b96b" letter-spacing="1">DATE CHECK</text>')
import textwrap
fl = textwrap.wrap(DATECHECK, 150)[:2]
for j, ln in enumerate(fl):
    parts.append(f'<text x="{M+10}" y="{fy+30+j*12.5}" font-size="8.8" fill="#e8e2d6">{esc(ln)}</text>')
parts.append(f'<text x="{M+10}" y="{fy+57}" font-size="8.2" fill="#9aa4b0">CONFIRMED = 2+ outlets · OFFICIAL = on the record · REPORTED = 1 outlet · FORECAST = today</text>')

parts.append('</svg>')
svg = "\n".join(parts)
open('/home/agentuser/newsbuild/image/news-cover.svg', 'w').write(svg)
print("svg bytes:", len(svg))
