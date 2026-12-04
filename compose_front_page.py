#!/usr/bin/env python3
"""Compose the 1024x1024 newspaper front page: THE WORLD, Thursday Dec 3 2026. v2 — tighter."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
PAPER = (247, 243, 233)
INK = (17, 17, 17)
GREY = (90, 88, 80)
RULE = (17, 17, 17)
ACCENT = (150, 26, 26)
BLUE = (24, 54, 110)

F = "/usr/share/fonts/truetype/"
def font(path, size): return ImageFont.truetype(F + path, size)
SERIF_B = "dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "liberation/LiberationSans-Bold.ttf"
SANS_R = "liberation/LiberationSans-Regular.ttf"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def text_w(s, f): return d.textlength(s, font=f)
def wrap(s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(t, f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w_
    if cur: lines.append(cur)
    return lines
def fit_lines(s, f, maxw, maxlines):
    lines = wrap(s, f, maxw)
    if len(lines) <= maxlines: return lines
    lines = lines[:maxlines]
    last = lines[-1]
    while last and text_w(last + "…", f) > maxw: last = last[:-1]
    lines[-1] = last + "…"
    return lines
def draw_lines(lines, x, y, f, fill=INK, lh=1.18):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += int(f.size * lh)
    return y

MX = 16
CW = W - 2 * MX
COLW = (CW - 20) // 3
def col_x(i): return MX + i * (COLW + 10)

# ---------------- data ----------------
LEADS = [
    ("UKRAINE · KYIV", "RUSSIA BOMBARDS KYIV IN OVERNIGHT BARRAGE",
     "Drone and missile strikes hit a shopping centre and damaged the German embassy. At least four civilians were killed and dozens wounded.", ["Ukraine"]),
    ("STRAIT OF HORMUZ", "OIL TANKER HITS SEA MINE AND BURNS",
     "A tanker exploded and caught fire after striking a mine on the strait's southern route, Iran's Revolutionary Guard says.", ["Iran"]),
    ("NEPAL · HIMALAYAS", "3,915 FLOOD MISSING DECLARED DEAD",
     "Nepal declares the missing from the Himalayan flash floods dead, after a legal change let families obtain death certificates.", ["Nepal"]),
]
FEATURES = [
    ("TECHNOLOGY", "TECH GIANTS URGE POST-QUANTUM ENCRYPTION NOW",
     "Google, Microsoft, OpenAI and peers jointly call for urgent adoption of quantum-proof encryption standards.", ["United States"]),
    ("NORWAY · NOBEL", "PEACE PRIZE CHAIR REMOVED — FIRST IN 125 YEARS",
     "Norway's Labour Party drops Jørgen Watne Frydnes as Nobel Peace chair, sparking fears of political interference.", ["Norway"]),
    ("CLIMATE", "STRONGEST EL NIÑO ON RECORD TO RUN INTO 2027",
     "The WMO warns record Pacific warming will keep disrupting the world's weather well into next year.", ["Global"]),
]
BRIEFS = [
    ("IRAN SANCTIONS", "US CUTS BANK'S DOLLAR ACCESS OVER IRAN", "Treasury acts on United Bank Ltd's UAE branches.", ["Iran", "United States"]),
    ("IRAN", "IRAN VOWS TO BREAK US BLOCKADE", "Tehran defies Washington as the economy worsens.", ["Iran"]),
    ("ISRAEL", "EISENKOT NEARS PATH TO OUST NETANYAHU", "Lawmakers break ranks over a coalition with Arab parties.", ["Israel"]),
    ("BLACK SEA", "RUSSIA STRIKES TWO CARGO SHIPS OFF ODESA", "Moscow says the vessels carried weapons for Ukraine.", ["Russia", "Ukraine"]),
    ("UKRAINE", "ZELENSKYY PLEADS FOR MORE AIR DEFENCES", "The appeal follows another night of Russian attacks.", ["Ukraine"]),
    ("DENMARK–FRANCE", "DENMARK, FRANCE LINK NUCLEAR DETERRENCE", "Frederiksen meets Macron to sign a cooperation deal.", ["Denmark", "France"]),
    ("GAZA", "WINTER STORMS FLOOD 20,000+ TENTS", "Rain inundates displaced families' shelters in the Strip.", ["Gaza"]),
    ("GAZA", "GAZA FORCE COULD DEPLOY IN 60 DAYS", "Deployment of an international force could start soon.", ["Gaza"]),
    ("EUROPEAN UNION", "EU TIGHTENS VISAS FOR RUSSIAN CITIZENS", "Ministers agree stricter Schengen entry checks.", ["European Union"]),
    ("GERMANY", "BERLIN SUMMONS RUSSIAN AMBASSADOR", "Protest follows damage to Germany's embassy in Kyiv.", ["Germany"]),
    ("BRITAIN–FRANCE", "LONDON, PARIS DENY KALININGRAD CALL", "Both reject an alleged Macron–Burnham talk as fake.", ["Britain", "France"]),
    ("US · TECH", "NVIDIA CHIPS FACE SENATE HEARING", "Huang testifies on chips in an Iran-linked satellite AI.", ["United States"]),
    ("UNITED STATES", "SENATE PASSES EPSTEIN FILES ACT II", "Unanimous vote sends the bill to Trump; House was 419–4.", ["United States"]),
    ("SAUDI ARABIA", "MISSILE DEBRIS WOUNDS FOUR IN RIYADH", "A Houthi missile was intercepted over the capital.", ["Saudi Arabia"]),
    ("MAURITANIA", "100+ FEARED DEAD AS MIGRANT BOAT SINKS", "The boat went down off the West African coast.", ["Mauritania"]),
    ("CHINA · N. KOREA", "KIM JONG UN WRAPS UP CHINA VISIT", "Beijing–Tianjin tour seals deeper economic ties.", ["China", "North Korea"]),
    ("CHINA · JAPAN", "CHINA FLIES AIR PATROLS, TENSIONS RISE", "Patrols add pressure to a worsening row with Japan.", ["China", "Japan"]),
    ("SPACE · CHINA", "PENTAGON CONFIRMS CHINA SPACE-WEAPONS TEST", "Washington says Beijing tested weapons in orbit.", ["China", "United States"]),
    ("PAPUA NEW GUINEA", "PNG REJECTS BOUGAINVILLE INDEPENDENCE", "Port Moresby turns down the region's statehood push.", ["Papua New Guinea"]),
    ("SUDAN", "UAE WITHDRAWS FROM SUDAN PEACE GROUP", "The Emirates quit the bloc mediating the civil war.", ["Sudan", "UAE"]),
    ("AFRICA · UN", "UN WARNS OF FAMINE RISK IN 3 NATIONS", "Three African countries face famine without aid.", ["Africa"]),
    ("UNITED STATES", "US TO DEFINE 'ULTRA-PROCESSED FOOD'", "Washington proposes the first federal definition.", ["United States"]),
    ("RUSSIA", "RUSSIAN PETROL OUTPUT FALLS 24%", "Refinery output drops a quarter; shortages worsen.", ["Russia"]),
    ("UNITED STATES", "RUBIO WARNS UKRAINE WAR COULD SPREAD", "He cites NATO incursions, suspected Russian sabotage.", ["United States"]),
    ("UNITED STATES", "TRUMP REPORTEDLY EYES HEGSETH SUCCESSOR", "Reports say the president seeks a defence chief.", ["United States"]),
    ("UNITED STATES", "COURT CLEARS FORT HOOD EXECUTION", "First US military execution since 2008 moves closer.", ["United States"]),
    ("SPAIN", "SPAIN FACES HARD TALKS AFTER VOTE UPHEAVAL", "Coalition negotiations grow complex.", ["Spain"]),
    ("FRANCE", "FRENCH PRESIDENTIAL RACE HEATS UP", "The debate sharpens ahead of the 2027 contest.", ["France"]),
]

# ---------------- brief layout (measure first) ----------------
f_bt = font(SANS_B, 11)
f_bhead = font(SANS_B, 13)
f_bctx = font(SANS_R, 11)
BY, BOTTOM = 566, 1004

def brief_head_lines(tag, head):
    tagw = text_w(tag + " — ", f_bt)
    words, lines, cur, first = head.split(), [], "", True
    for w_ in words:
        maxw = COLW - tagw if first else COLW
        t = (cur + " " + w_).strip()
        if text_w(t, f_bhead) <= maxw: cur = t
        else:
            lines.append(cur); cur = w_; first = False
    if cur: lines.append(cur)
    if len(lines) > 2:
        lines = lines[:2]
        last = lines[-1]
        while last and text_w(last + "…", f_bhead) > COLW: last = last[:-1]
        lines[-1] = last + "…"
    return lines
def brief_height(tag, head, ctx):
    hl = len(brief_head_lines(tag, head))
    cl = len(fit_lines(ctx, f_bctx, COLW, 2))
    return hl * 15 + cl * 13 + 7, hl, cl

cols = [[], [], []]
heights = [BY, BY, BY]
for item in BRIEFS:
    need, _, _ = brief_height(item[0], item[1], item[2])
    ci = min(range(3), key=lambda i: heights[i])
    if heights[ci] + need > BOTTOM: continue
    cols[ci].append(item); heights[ci] += need
placed_briefs = sum(len(c) for c in cols)
regions = set()
for s in LEADS + FEATURES:
    regions.update(s[3])
for c in cols:
    for it in c: regions.update(it[3])
TOTAL = len(LEADS) + len(FEATURES) + placed_briefs
NREG = len(regions)

# ---------------- masthead ----------------
f_kick = font(SANS_B, 13)
d.text((MX, 8), "W O R L D   N E W S   ·   I N   O N E   I M A G E", font=f_kick, fill=INK)
r = "EST. 2026 · NO. 48,392"
d.text((W - MX - text_w(r, f_kick), 8), r, font=f_kick, fill=INK)
d.line([(MX, 26), (W - MX, 26)], fill=RULE, width=3)
f_title = font(SERIF_B, 78)
t = "THE WORLD"
d.text(((W - text_w(t, f_title)) / 2, 28), t, font=f_title, fill=INK)
d.line([(MX, 112), (W - MX, 112)], fill=RULE, width=2)
d.rectangle([MX, 118, W - MX, 152], fill=INK)
f_date = font(SANS_B, 23)
t = "THURSDAY, DECEMBER 3, 2026"
d.text(((W - text_w(t, f_date)) / 2, 124), t, font=f_date, fill=(255, 255, 255))
f_side = font(SANS_B, 13)
d.text((MX + 10, 128), f"{TOTAL} STORIES", font=f_side, fill=(255, 214, 120))
r = f"{NREG} REGIONS"
d.text((W - MX - 10 - text_w(r, f_side), 128), r, font=f_side, fill=(255, 214, 120))

# ---------------- thumbnails ----------------
def thumb_kyiv(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 46, 66))
    d.ellipse([x + w - 66, y + 6, x + w - 44, y + 28], fill=(210, 205, 190))
    for bx, bw, bh in [(6, 34, 40), (46, 26, 27), (78, 40, 48), (124, 30, 33), (200, 36, 42), (244, 28, 29), (278, 38, 46)]:
        bh = min(bh, h - 4)
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(14, 16, 24))
        for wy in range(y + h - bh + 5, y + h - 5, 9):
            d.rectangle([x + bx + 5, wy, x + bx + 9, wy + 3], fill=(240, 190, 80))
    for ex, ey, s in [(70, 22, 14), (150, 13, 19), (232, 26, 11)]:
        pts = []
        for i in range(16):
            ang = i * math.pi / 8; rad = s if i % 2 == 0 else s * 0.45
            pts.append((x + ex + rad * math.cos(ang), y + ey + rad * math.sin(ang)))
        d.polygon(pts, fill=(255, 140, 40))
        d.ellipse([x + ex - 3, y + ey - 3, x + ex + 3, y + ey + 3], fill=(255, 230, 150))
    for sx, sy in [(96, 38), (180, 34), (262, 42)]:
        d.ellipse([x + sx, y + sy, x + sx + 30, y + sy + 10], fill=(105, 105, 110))
    d.line([(x + 8, y + 11), (x + 56, y + 25)], fill=(255, 120, 90), width=2)
    d.line([(x + w - 56, y + 8), (x + w - 104, y + 22)], fill=(255, 120, 90), width=2)

def thumb_hormuz(x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(70, 110, 150))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(28, 74, 110))
    for i in range(6):
        yy = y + int(h * 0.55) + 5 + i * 6
        d.line([(x + 8 + (i % 3) * 22, yy), (x + 56 + (i % 3) * 22, yy)], fill=(140, 185, 215), width=2)
    hx, hy = x + 56, y + int(h * 0.52)
    d.polygon([(hx, hy), (hx + 186, hy), (hx + 168, hy + 18), (hx + 14, hy + 18)], fill=(22, 22, 26))
    d.rectangle([hx + 128, hy - 14, hx + 154, hy], fill=(200, 200, 205))
    d.rectangle([hx + 28, hy - 9, hx + 114, hy - 3], fill=(120, 40, 34))
    for ex, ey, s in [(hx + 88, hy - 19, 22), (hx + 114, hy - 26, 15)]:
        pts = []
        for i in range(16):
            ang = i * math.pi / 8; rad = s if i % 2 == 0 else s * 0.45
            pts.append((ex + rad * math.cos(ang), ey + rad * math.sin(ang)))
        d.polygon(pts, fill=(255, 130, 30))
    for sx in range(4):
        d.ellipse([hx + 70 + sx * 15, hy - 50 - sx * 3, hx + 100 + sx * 15, hy - 34 - sx * 3], fill=(40, 40, 44))
    mx_, my_ = x + w - 48, y + h - 22
    d.ellipse([mx_ - 11, my_ - 11, mx_ + 11, my_ + 11], fill=(30, 30, 34))
    for i in range(8):
        ang = i * math.pi / 4
        d.line([(mx_, my_), (mx_ + 16 * math.cos(ang), my_ + 16 * math.sin(ang))], fill=(30, 30, 34), width=3)

def thumb_nepal(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(150, 180, 205))
    d.polygon([(x, y + h), (x + 70, y + 10), (x + 140, y + h)], fill=(90, 105, 125))
    d.polygon([(x + 56, y + 28), (x + 70, y + 10), (x + 86, y + 28), (x + 76, y + 24), (x + 70, y + 31), (x + 63, y + 24)], fill=(245, 248, 250))
    d.polygon([(x + w, y + h), (x + w - 90, y + 6), (x + w - 180, y + h)], fill=(105, 118, 138))
    d.polygon([(x + w - 106, y + 21), (x + w - 90, y + 6), (x + w - 72, y + 21), (x + w - 82, y + 17), (x + w - 90, y + 23), (x + w - 98, y + 17)], fill=(245, 248, 250))
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(52, 104, 150))
    for i in range(5):
        yy = y + int(h * 0.62) + 4 + i * 6
        d.line([(x + 10 + (i % 4) * 30, yy), (x + 62 + (i % 4) * 30, yy)], fill=(170, 205, 235), width=2)
    for hx in (36, 150, 238):
        base = y + int(h * 0.62)
        d.rectangle([x + hx, base - 10, x + hx + 18, base + 2], fill=(96, 66, 44))
        d.polygon([(x + hx - 3, base - 10), (x + hx + 9, base - 18), (x + hx + 21, base - 10)], fill=(60, 40, 30))

def thumb_chip(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 20, 34))
    cx, cy, s = x + w // 2, y + h // 2, h - 10
    for i in range(-3, 4):
        px = cx + i * (s // 6)
        d.line([(px, y + 3), (px, cy - s // 2)], fill=(50, 130, 170), width=2)
        d.line([(px, cy + s // 2), (px, y + h - 3)], fill=(50, 130, 170), width=2)
        py = cy + i * (s // 6)
        d.line([(x + 30, py), (cx - s // 2, py)], fill=(50, 130, 170), width=2)
        d.line([(cx + s // 2, py), (x + w - 30, py)], fill=(50, 130, 170), width=2)
    d.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], outline=(90, 220, 255), width=3)
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(120, 235, 255))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(235, 252, 255))

def thumb_nobel(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 34, 64))
    cx, cy = x + w // 2, y + h // 2 + 5
    d.polygon([(cx - 13, y + 1), (cx + 2, y + 1), (cx - 3, cy - 14), (cx - 18, cy - 14)], fill=(200, 40, 40))
    d.polygon([(cx + 13, y + 1), (cx - 2, y + 1), (cx + 3, cy - 14), (cx + 18, cy - 14)], fill=(235, 235, 240))
    r = h // 2 - 8
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(226, 178, 60), outline=(150, 110, 20), width=2)
    d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], outline=(150, 110, 20), width=1)
    f_m = font(SERIF_B, 17)
    t = "N"
    d.text((cx - text_w(t, f_m) / 2, cy - 10), t, font=f_m, fill=(120, 84, 14))
    for sx, sy in [(26, 10), (w - 38, 14), (44, h - 14), (w - 58, h - 12)]:
        d.line([(x + sx - 4, y + sy), (x + sx + 4, y + sy)], fill=(255, 230, 140), width=2)
        d.line([(x + sx, y + sy - 4), (x + sx, y + sy + 4)], fill=(255, 230, 140), width=2)

def thumb_nino(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 26, 52))
    cx, cy, r = x + w // 2, y + h // 2, h // 2 - 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 90, 160))
    d.polygon([(cx - r + 8, cy - r + 8), (cx - r + 26, cy - r + 5), (cx - r + 30, cy - r + 16), (cx - r + 16, cy - r + 24), (cx - r + 6, cy - r + 17)], fill=(64, 150, 84))
    d.polygon([(cx + r - 30, cy + 4), (cx + r - 13, cy), (cx + r - 9, cy + 12), (cx + r - 23, cy + 15)], fill=(64, 150, 84))
    for i in range(22):
        ang = i * 0.55; rad = 4 + i * 0.95
        px, py = cx + 3 + rad * math.cos(ang), cy + rad * math.sin(ang) * 0.8
        if (px - cx) ** 2 + (py - cy) ** 2 < (r - 2) ** 2:
            d.ellipse([px - 2.6, py - 2.6, px + 2.6, py + 2.6], fill=(255, 90, 40) if i % 3 else (255, 170, 50))
    d.ellipse([cx + 1, cy - 3, cx + 7, cy + 3], fill=(255, 60, 30))

THUMBS = [thumb_kyiv, thumb_hormuz, thumb_nepal, thumb_chip, thumb_nobel, thumb_nino]

# ---------------- lead row ----------------
f_tag = font(SANS_B, 12)
f_lead_h = font(SANS_B, 19)
f_lead_c = font(SANS_R, 12)
LY = 160
for i, (tag, head, ctx, _) in enumerate(LEADS):
    x = col_x(i)
    THUMBS[i](x, LY, COLW, 96)
    d.rectangle([x, LY + 96, x + COLW, LY + 112], fill=INK)
    d.text((x + 6, LY + 98), tag, font=f_tag, fill=(255, 255, 255))
    y = draw_lines(fit_lines(head, f_lead_h, COLW, 2), x, LY + 116, f_lead_h, lh=1.12)
    draw_lines(fit_lines(ctx, f_lead_c, COLW, 3), x, y + 2, f_lead_c, fill=(40, 40, 40), lh=1.16)
d.line([(MX, 368), (W - MX, 368)], fill=RULE, width=2)

# ---------------- feature row ----------------
f_feat_h = font(SANS_B, 16)
f_feat_c = font(SANS_R, 12)
FY = 376
for i, (tag, head, ctx, _) in enumerate(FEATURES):
    x = col_x(i)
    THUMBS[i + 3](x, FY, COLW, 56)
    d.rectangle([x, FY + 56, x + COLW, FY + 72], fill=BLUE)
    d.text((x + 6, FY + 58), tag, font=f_tag, fill=(255, 255, 255))
    y = draw_lines(fit_lines(head, f_feat_h, COLW, 2), x, FY + 76, f_feat_h, lh=1.12)
    draw_lines(fit_lines(ctx, f_feat_c, COLW, 2), x, y + 2, f_feat_c, fill=(40, 40, 40), lh=1.16)
d.line([(MX, 524), (W - MX, 524)], fill=RULE, width=3)

# ---------------- in brief ----------------
d.rectangle([MX, 530, W - MX, 558], fill=INK)
f_bh = font(SANS_B, 17)
d.text((MX + 8, 535), "THE DAY IN BRIEF", font=f_bh, fill=(255, 255, 255))
r = "MORE OF THE DAY · AROUND THE WORLD"
f_bh2 = font(SANS_B, 12)
d.text((W - MX - 8 - text_w(r, f_bh2), 539), r, font=f_bh2, fill=(255, 214, 120))

for ci, items in enumerate(cols):
    x = col_x(ci); y = BY
    for tag, head, ctx, _ in items:
        tagw = text_w(tag + " — ", f_bt)
        lines = brief_head_lines(tag, head)
        d.text((x, y + 1), tag + " —", font=f_bt, fill=ACCENT)
        d.text((x + tagw, y), lines[0], font=f_bhead, fill=INK)
        yy = y + 15
        if len(lines) > 1:
            d.text((x, yy), lines[1], font=f_bhead, fill=INK)
            yy += 15
        yy = draw_lines(fit_lines(ctx, f_bctx, COLW, 2), x, yy, f_bctx, fill=(60, 60, 60), lh=1.16)
        yy += 2
        d.line([(x, yy), (x + COLW, yy)], fill=(200, 196, 184), width=1)
        y = yy + 5
for gx in (col_x(1) - 5, col_x(2) - 5):
    d.line([(gx, BY), (gx, BOTTOM)], fill=(200, 196, 184), width=1)

f_foot = font(SANS_R, 10)
d.text((MX, 1009), "Compiled from wire reports of Thursday, December 3, 2026 (UTC). One day, one page.", font=f_foot, fill=GREY)

img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"), optimize=True)
print("stories:", TOTAL, "| regions:", NREG, "| briefs placed:", placed_briefs, "of", len(BRIEFS))
print("size:", os.path.getsize("/tmp/newsbuild/entry.png"), "bytes")
