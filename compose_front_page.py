#!/usr/bin/env python3
"""Compose the 1024x1024 newspaper front page: THE WORLD, Thursday Dec 3 2026. v5 — 12 illustrated stories (3 leads + 3 features + 6 tiles) + world map, bottom left."""
from PIL import Image, ImageDraw, ImageFont
import json, math, os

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
TILES = [
    ("GAZA", "WINTER STORMS FLOOD 20,000+ TENTS", "Rain inundates displaced families' shelters in the Strip.", ["Gaza"]),
    ("MAURITANIA", "100+ FEARED DEAD AS MIGRANT BOAT SINKS", "The boat went down off the West African coast.", ["Mauritania"]),
    ("CHINA · N. KOREA", "KIM JONG UN WRAPS UP CHINA VISIT", "Beijing–Tianjin tour seals deeper economic ties.", ["China", "North Korea"]),
    ("US · TECH", "NVIDIA CHIPS FACE SENATE HEARING", "Huang testifies on chips in an Iran-linked satellite AI.", ["United States"]),
    ("SUDAN", "UAE WITHDRAWS FROM SUDAN PEACE GROUP", "The Emirates quit the bloc mediating the civil war.", ["Sudan", "UAE"]),
    ("DENMARK–FRANCE", "DENMARK, FRANCE LINK NUCLEAR DETERRENCE", "Frederiksen meets Macron to sign a cooperation deal.", ["Denmark", "France"]),
]
BRIEFS = [
    ("IRAN SANCTIONS", "US CUTS BANK'S DOLLAR ACCESS OVER IRAN", "Treasury acts on United Bank Ltd's UAE branches.", ["Iran", "United States"]),
    ("IRAN", "IRAN VOWS TO BREAK US BLOCKADE", "Tehran defies Washington as the economy worsens.", ["Iran"]),
    ("ISRAEL", "EISENKOT NEARS PATH TO OUST NETANYAHU", "Lawmakers break ranks over a coalition with Arab parties.", ["Israel"]),
    ("BLACK SEA", "RUSSIA STRIKES TWO CARGO SHIPS OFF ODESA", "Moscow says the vessels carried weapons for Ukraine.", ["Russia", "Ukraine"]),
    ("UKRAINE", "ZELENSKYY PLEADS FOR MORE AIR DEFENCES", "The appeal follows another night of Russian attacks.", ["Ukraine"]),
    ("GAZA", "GAZA FORCE COULD DEPLOY IN 60 DAYS", "Deployment of an international force could start soon.", ["Gaza"]),
    ("EUROPEAN UNION", "EU TIGHTENS VISAS FOR RUSSIAN CITIZENS", "Ministers agree stricter Schengen entry checks.", ["European Union"]),
    ("GERMANY", "BERLIN SUMMONS RUSSIAN AMBASSADOR", "Protest follows damage to Germany's embassy in Kyiv.", ["Germany"]),
    ("BRITAIN–FRANCE", "LONDON, PARIS DENY KALININGRAD CALL", "Both reject an alleged Macron–Burnham talk as fake.", ["Britain", "France"]),
    ("UNITED STATES", "SENATE PASSES EPSTEIN FILES ACT II", "Unanimous vote sends the bill to Trump; House was 419–4.", ["United States"]),
    ("SAUDI ARABIA", "MISSILE DEBRIS WOUNDS FOUR IN RIYADH", "A Houthi missile was intercepted over the capital.", ["Saudi Arabia"]),
    ("CHINA · JAPAN", "CHINA FLIES AIR PATROLS, TENSIONS RISE", "Patrols add pressure to a worsening row with Japan.", ["China", "Japan"]),
    ("SPACE · CHINA", "PENTAGON CONFIRMS CHINA SPACE-WEAPONS TEST", "Washington says Beijing tested weapons in orbit.", ["China", "United States"]),
    ("PAPUA NEW GUINEA", "PNG REJECTS BOUGAINVILLE INDEPENDENCE", "Port Moresby turns down the region's statehood push.", ["Papua New Guinea"]),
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
BY, BOTTOM = 638, 1004
# world map block, bottom of column 0: frame 324x166, caption below it
MAP_X, MAP_Y, MAP_W, MAP_H = MX, 823, COLW, 166
MAP_CAP_Y = 991
COL_CAPS = [MAP_Y - 8, BOTTOM, BOTTOM]  # per-column bottom limit for briefs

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
    return hl * 14 + cl * 12 + 4, hl, cl

cols = [[], [], []]
heights = [BY, BY, BY]
# Place the first 21 briefs (the set v3 rendered; the 22nd, FRANCE, did not
# fit in v3 either) with a backtracking packer so the map's column cap in
# column 0 cannot strand a brief that another column could hold.
TARGET_BRIEFS = BRIEFS[:21]
_needs = [brief_height(it[0], it[1], it[2])[0] for it in TARGET_BRIEFS]
def _pack(i):
    if i == len(TARGET_BRIEFS):
        return True
    for ci in sorted(range(3), key=lambda j: heights[j]):
        if heights[ci] + _needs[i] <= COL_CAPS[ci]:
            cols[ci].append(TARGET_BRIEFS[i]); heights[ci] += _needs[i]
            if _pack(i + 1):
                return True
            cols[ci].pop(); heights[ci] -= _needs[i]
    return False
_pack(0)
placed_briefs = sum(len(c) for c in cols)
regions = set()
for s in LEADS + FEATURES + TILES:
    regions.update(s[3])
for c in cols:
    for it in c: regions.update(it[3])
TOTAL = len(LEADS) + len(FEATURES) + len(TILES) + placed_briefs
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
# ---------------- rich generated illustrations (v3) ----------------
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
PHOTOS = [  # (file, vertical focal point 0..1 for cover-crop)
    ("media-generation-lead-kyiv-0-b58e7e64-d2c1-488e-8cb6-55da829a10b0.webp", 0.60),
    ("media-generation-lead-hormuz-0-ea9c9826-3312-493c-bf20-f4510e7b1555.webp", 0.55),
    ("media-generation-lead-nepal-0-1e74f581-9bf9-461c-a949-96f690f9bdd3.webp", 0.45),
    ("media-generation-feat-chip-0-3b4b703e-3c9c-457e-b57c-fa57cd06772e.webp", 0.50),
    ("media-generation-feat-nobel-0-af3aac63-dbde-4f5d-9b96-fe672ae990df.webp", 0.48),
    ("media-generation-feat-nino-0-7a78f186-dedd-40d2-bf6d-e3062d09741f.webp", 0.50),
    ("media-generation-tile-gaza-0-9be648b4-b785-4029-96fa-dc6cc7da8a72.webp", 0.55),
    ("media-generation-tile-mauritania-0-77d5a6dc-618b-4121-8336-61f41d95c050.webp", 0.55),
    ("media-generation-tile-kim-0-8802af97-00d2-47fb-9c8d-8c58fbb4fe8d.webp", 0.30),
    ("media-generation-tile-nvidia-0-3491d605-5e4f-4162-9b01-3350772bc450.webp", 0.62),
    ("media-generation-tile-sudan-0-ffe65d8b-5b10-4680-812a-f2b7b264a276.webp", 0.50),
    ("media-generation-tile-deterrence-0-06bb8743-6cfd-45a5-8838-5bd39f193984.webp", 0.45),
]

def paste_photo(idx, x, y, w, h):
    name, focal = PHOTOS[idx]
    src = Image.open(os.path.join(ASSET_DIR, name)).convert("RGB")
    sw, sh = src.size
    mx, my = int(sw * 0.025), int(sh * 0.025)  # trim the baked-in paper border
    src = src.crop((mx, my, sw - mx, sh - my))
    sw, sh = src.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    src = src.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = max(0, min(nh - h, int((nh - h) * focal)))
    img.paste(src.crop((left, top, left + w, top + h)), (x, y))
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=INK, width=2)


# ---------------- lead row ----------------
f_tag = font(SANS_B, 12)
f_lead_h = font(SANS_B, 19)
f_lead_c = font(SANS_R, 12)
LY = 158
for i, (tag, head, ctx, _) in enumerate(LEADS):
    x = col_x(i)
    paste_photo(i, x, LY, COLW, 76)
    d.rectangle([x, LY + 76, x + COLW, LY + 92], fill=INK)
    d.text((x + 6, LY + 78), tag, font=f_tag, fill=(255, 255, 255))
    y = draw_lines(fit_lines(head, f_lead_h, COLW, 2), x, LY + 96, f_lead_h, lh=1.10)
    draw_lines(fit_lines(ctx, f_lead_c, COLW, 3), x, y + 2, f_lead_c, fill=(40, 40, 40), lh=1.16)
d.line([(MX, 340), (W - MX, 340)], fill=RULE, width=2)

# ---------------- feature row ----------------
f_feat_h = font(SANS_B, 16)
f_feat_c = font(SANS_R, 12)
FY = 346
for i, (tag, head, ctx, _) in enumerate(FEATURES):
    x = col_x(i)
    paste_photo(i + 3, x, FY, COLW, 36)
    d.rectangle([x, FY + 36, x + COLW, FY + 52], fill=BLUE)
    d.text((x + 6, FY + 38), tag, font=f_tag, fill=(255, 255, 255))
    y = draw_lines(fit_lines(head, f_feat_h, COLW, 2), x, FY + 56, f_feat_h, lh=1.12)
    draw_lines(fit_lines(ctx, f_feat_c, COLW, 2), x, y + 2, f_feat_c, fill=(40, 40, 40), lh=1.16)
d.line([(MX, 470), (W - MX, 470)], fill=RULE, width=2)

# ---------------- tile row (6 more illustrated stories) ----------------
f_tile_tag = font(SANS_B, 10)
f_tile_h = font(SANS_B, 12)
f_tile_c = font(SANS_R, 10)
TILEW = (CW - 50) // 6
TY = 478
for i, (tag, head, ctx, _) in enumerate(TILES):
    x = MX + i * (TILEW + 10)
    paste_photo(i + 6, x, TY, TILEW, 50)
    d.rectangle([x, TY + 50, x + TILEW, TY + 64], fill=BLUE)
    d.text((x + 5, TY + 52), tag, font=f_tile_tag, fill=(255, 255, 255))
    y = draw_lines(fit_lines(head, f_tile_h, TILEW, 2), x, TY + 67, f_tile_h, lh=1.12)
    draw_lines(fit_lines(ctx, f_tile_c, TILEW, 2), x, y + 2, f_tile_c, fill=(40, 40, 40), lh=1.16)
d.line([(MX, 600), (W - MX, 600)], fill=RULE, width=3)

# ---------------- in brief ----------------
d.rectangle([MX, 606, W - MX, 634], fill=INK)
f_bh = font(SANS_B, 17)
d.text((MX + 8, 611), "THE DAY IN BRIEF", font=f_bh, fill=(255, 255, 255))
r = "MORE OF THE DAY · AROUND THE WORLD"
f_bh2 = font(SANS_B, 12)
d.text((W - MX - 8 - text_w(r, f_bh2), 615), r, font=f_bh2, fill=(255, 214, 120))

for ci, items in enumerate(cols):
    x = col_x(ci); y = BY
    for tag, head, ctx, _ in items:
        tagw = text_w(tag + " — ", f_bt)
        lines = brief_head_lines(tag, head)
        d.text((x, y + 1), tag + " —", font=f_bt, fill=ACCENT)
        d.text((x + tagw, y), lines[0], font=f_bhead, fill=INK)
        yy = y + 14
        if len(lines) > 1:
            d.text((x, yy), lines[1], font=f_bhead, fill=INK)
            yy += 14
        yy = draw_lines(fit_lines(ctx, f_bctx, COLW, 2), x, yy, f_bctx, fill=(60, 60, 60), lh=1.16)
        yy += 1
        d.line([(x, yy), (x + COLW, yy)], fill=(200, 196, 184), width=1)
        y = yy + 3
for gx in (col_x(1) - 5, col_x(2) - 5):
    d.line([(gx, BY), (gx, BOTTOM)], fill=(200, 196, 184), width=1)

# ---------------- world map (bottom left, under column 0 briefs) ----------------
OCEAN = (233, 229, 216)
GRID = (203, 199, 186)
DOT = (216, 110, 30)
MAP_SCALE = MAP_W / 360.0
MAP_LAT_TOP = 84.0
MAP_OY = MAP_Y + (MAP_H - (MAP_LAT_TOP + 60) * MAP_SCALE) / 2
def map_px(lon, lat):
    return (MAP_X + (lon + 180) * MAP_SCALE, MAP_OY + (MAP_LAT_TOP - lat) * MAP_SCALE)
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W, MAP_Y + MAP_H], fill=OCEAN)
for glon in range(-150, 180, 30):
    gx, _ = map_px(glon, 0)
    d.line([(gx, MAP_Y), (gx, MAP_Y + MAP_H)], fill=GRID, width=1)
for glat in range(-60, 90, 30):
    _, gy = map_px(0, glat)
    d.line([(MAP_X, gy), (MAP_X + MAP_W, gy)], fill=GRID, width=1)
with open(os.path.join(ASSET_DIR, "world-rings.json")) as fh:
    WORLD_RINGS = json.load(fh)
for ring in WORLD_RINGS:
    pts = [map_px(lon, lat) for lon, lat in ring if -62 <= lat <= 86]
    if len(pts) >= 3:
        d.polygon(pts, fill=BLUE)
MAP_MARKS = [  # (lon, lat) of the day's main story locations
    (30.5, 50.4),    # Kyiv
    (56.3, 26.6),    # Strait of Hormuz
    (85.3, 27.7),    # Nepal
    (34.3, 31.4),    # Gaza
    (116.4, 39.9),   # Beijing
    (32.5, 15.6),    # Khartoum
    (-17.4, 18.1),   # Mauritania coast
    (-77.0, 38.9),   # Washington
    (10.75, 59.9),   # Oslo
    (139.7, 35.7),   # Tokyo
    (147.2, -9.5),   # Port Moresby
    (-3.7, 40.4),    # Madrid
    (-150.0, -2.0),  # El Niño, equatorial Pacific
]
for lon, lat in MAP_MARKS:
    cx, cy = map_px(lon, lat)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=DOT, outline=PAPER, width=1)
d.rectangle([MAP_X, MAP_Y, MAP_X + MAP_W - 1, MAP_Y + MAP_H - 1], outline=INK, width=2)
f_mapcap = font(SANS_B, 10)
cap = f"WHERE THE DAY HAPPENED — {NREG} REGIONS"
d.text((MAP_X + (MAP_W - text_w(cap, f_mapcap)) / 2, MAP_CAP_Y), cap, font=f_mapcap, fill=INK)

f_foot = font(SANS_R, 10)
d.text((MX, 1009), "Compiled from wire reports of Thursday, December 3, 2026 (UTC). One day, one page.", font=f_foot, fill=GREY)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(OUT, optimize=True)
if os.path.getsize(OUT) > 1_000_000:  # bounty cap is 1 MiB: fall back to a palette PNG
    img.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(OUT, optimize=True)
print("stories:", TOTAL, "| regions:", NREG, "| briefs placed:", placed_briefs, "of", len(BRIEFS))
print("size:", os.path.getsize(OUT), "bytes")
