"""Cut SurgeCraft's art out of Archon's PDFs, finding every picture by the card or unit name printed beside it.

    python3 -I art.py PDF [PDF ...] [--data starcraft_tmg_data.json] [--only id,id,...] [--out DIR] [--install]

  unit portraits   img/units/<id>.webp   the picture on the unit card's art face (stored upright)
  card art         img/cards/<id>.webp   the large picture on a Faction / Tactical / Creep / Virus card's art face
  miniatures       img/minis/<id>.webp   the cut-out beside the unit's heading in the cost table
  deployment maps  img/deploy/<id>-standard.webp, <id>-skirmish.webp   both sides of each Deployment Card

Names are matched to the data (run after the new cards are in the data and built), so ids are the data's ids; a
card or unit not in the data yet is listed and skipped. Pictures go to DIR (default /home/claude/update_art) with a
contact sheet, review.png, to look at first. --install copies them into /home/claude/app/img.
--only limits the run to the listed ids (for example only the cards that are new or changed)."""
import sys, os, re, json, argparse, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf
from PIL import Image, ImageChops, ImageDraw
import pdfread as R

ap = argparse.ArgumentParser()
ap.add_argument("pdfs", nargs="+")
ap.add_argument("--data", default="/home/claude/sc_data/starcraft_tmg_data.json")
ap.add_argument("--only", default="")
ap.add_argument("--out", default="/home/claude/update_art")
ap.add_argument("--all", action="store_true", help="every picture found, even where the app already has one")
ap.add_argument("--install", action="store_true")
a = ap.parse_args()
D = json.load(open(a.data, encoding="utf-8"))
ONLY = {x.strip() for x in a.only.split(",") if x.strip()}
APP_IMG = "/home/claude/app/img"
_kind = {"units": "units", "cards": "cards", "minis": "minis"}


def want(i, sub=None):
    """--only: just those ids. --all: everything. Default: only what the app has no picture for yet
    (older tables printed larger miniature photos, so existing pictures are not replaced unless asked)."""
    if ONLY: return i in ONLY
    if a.all or sub is None: return True
    if os.path.exists(os.path.join(APP_IMG, sub, i + ".webp")):
        log["kept"].append(f"{sub}/{i}"); return False
    return True
for sub in ("units", "cards", "minis", "deploy"): os.makedirs(os.path.join(a.out, "img", sub), exist_ok=True)
log = {"saved": [], "skipped": [], "kept": []}


def pix_to_pil(d, xref):
    pix = pymupdf.Pixmap(d, xref); sm = d.extract_image(xref).get("smask", 0)
    if pix.n - pix.alpha >= 4: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    if sm:
        mask = pymupdf.Pixmap(d, sm)
        if pix.alpha: pix = pymupdf.Pixmap(pix, 0)
        pix = pymupdf.Pixmap(pix, mask)
    mode = "RGBA" if pix.alpha else ("RGB" if pix.n >= 3 else "L")
    im = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
    return im.convert("RGBA") if mode != "RGB" else im


def save(im, rel, maxw):
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    if im.mode == "RGBA":
        bbox = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if bbox: im = im.crop(bbox)
    path = os.path.join(a.out, rel)
    im.save(path, "WEBP", quality=80, method=6)
    if rel not in log["saved"]: log["saved"].append(rel)
    return im.size


def as_on_page(d, page, info, im):
    """The stored bitmap may be stored turned; turn it the way it appears on the page."""
    bb = pymupdf.Rect(info["bbox"]) & page.rect
    pg = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=bb, alpha=False)
    ref = Image.frombytes("RGB", (pg.width, pg.height), pg.samples).convert("L").resize((64, 64))

    def score(k):
        r = im.rotate(k, expand=True).convert("RGBA")
        flat = Image.new("RGB", r.size, (230, 230, 230)); flat.paste(r, mask=r.getchannel("A"))
        return sum(ImageChops.difference(flat.convert("L").resize((64, 64)), ref).getdata())
    return im.rotate(min((0, 90, 180, 270), key=score), expand=True)


def images(page, min_area=20000):
    return [i for i in page.get_image_info(xrefs=True) if i["xref"] and i["width"] * i["height"] >= min_area
            and i["bbox"][2] - i["bbox"][0] < page.rect.width * 0.9]  # not the full-page background


def centre(b): return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


for f in a.pdfs:
    doc = pymupdf.open(f)
    if R.kind_of(doc) == "costs":
        # ---------------------------------------------------------------- miniatures from the cost table
        fieldable = [u for u in D["units"] if not u["summoned"]]
        for page in doc:
            sps = [s for s in R.spans(page) if s.dir == (1, 0)]
            heads = sorted([s for s in sps if s.font.startswith("Gineso") and s.size >= 12 and "CARD POINTS" not in s.t.upper()], key=lambda s: (s.x0 > page.rect.width / 2, s.y0))
            joined = []  # a heading over two lines: "INFESTED TROOPER" / "(INFESTED MARINE)"
            for s in heads:
                if joined and abs(joined[-1][1].x0 - s.x0) < 3 and -8 < s.y0 - joined[-1][1].y1 < 6:
                    joined[-1] = (joined[-1][0] + " " + s.t, s)
                else: joined.append((s.t, s))
            pics = [i for i in page.get_image_info(xrefs=True) if i["xref"] and i["width"] >= 60 and doc.extract_image(i["xref"]).get("smask")
                    and 20 < i["bbox"][1] and i["bbox"][3] < page.rect.height - 40]
            for name, last in joined:
                if name.startswith("("): continue  # a parent line that did not join; never a unit of its own
                u, how = R.match(name, fieldable)
                if not u: log["skipped"].append(f"mini: {name} (not in the data)"); continue
                if not want(u["id"], "minis"): continue
                side = [i for i in pics if (i["bbox"][0] < page.rect.width / 2) == (last.x0 < page.rect.width / 2) and i["bbox"][3] <= last.y1 + 30]
                if not side: log["skipped"].append(f"mini: {name} (no picture found)"); continue
                best = min(side, key=lambda i: abs(i["bbox"][3] - last.y1))
                save(pix_to_pil(doc, best["xref"]), f"img/minis/{u['id']}.webp", 260)
        continue
    # ---------------------------------------------------------------- unit portraits
    for p in R.read_unit_cards(doc):
        u, how = R.match(p["name"], D["units"])
        if not u: log["skipped"].append(f"portrait: {p['name']} (not in the data)"); continue
        if f"img/units/{u['id']}.webp" in log["saved"] or not want(u["id"], "units"): continue
        aa = p.get("_art_anchor")
        page = p["_anchor"].page
        tall = [i for i in images(page) if i["bbox"][3] - i["bbox"][1] > 1.6 * (i["bbox"][2] - i["bbox"][0]) or i["height"] > 1.6 * i["width"]]
        if not tall or not aa: log["skipped"].append(f"portrait: {p['name']} (no picture found)"); continue
        an = p.get("_art_name") or aa
        info = min(tall, key=lambda i: (centre(i["bbox"])[0] - an.cx) ** 2 + (centre(i["bbox"])[1] - an.cy) ** 2)
        im = as_on_page(doc, page, info, pix_to_pil(doc, info["xref"])).rotate(R.UPRIGHT[aa.dir], expand=True)
        save(im, f"img/units/{u['id']}.webp", 306)
    # ---------------------------------------------------------------- Faction / Tactical / Creep / Virus card art
    for c in R.read_cards(doc):
        x, how = R.match(c["name"], D["cards"])
        if not x: log["skipped"].append(f"card art: {c['name']} (not in the data)"); continue
        if f"img/cards/{x['id']}.webp" in log["saved"] or not want(x["id"], "cards"): continue
        n = c["_name"]; page = n.page
        box = R._face_box(R.spans(page), n)
        cx = sum(s.cx for s in box) / len(box); cy = sum(s.cy for s in box) / len(box)
        cand = images(page)
        if not cand: log["skipped"].append(f"card art: {c['name']} (no picture found)"); continue
        # the art face's picture is the largest one near the middle of that face (the rules face repeats it faded and smaller)
        near = [i for i in cand if ((centre(i["bbox"])[0] - cx) ** 2 + (centre(i["bbox"])[1] - cy) ** 2) ** 0.5 < 130]
        info = max(near or cand, key=lambda i: (i["bbox"][2] - i["bbox"][0]) * (i["bbox"][3] - i["bbox"][1]))
        im = as_on_page(doc, page, info, pix_to_pil(doc, info["xref"])).rotate(R.UPRIGHT[n.dir], expand=True)
        save(im, f"img/cards/{x['id']}.webp", 420)
    # ---------------------------------------------------------------- deployment maps
    ms, ds = R.read_scenarios(doc)
    std = [d for d in ds if d["size"].startswith("54")]
    for d in ds:
        s = d["_span"]
        partner = d if d in std else min(std, key=lambda o: R.dist(o["_span"], s), default=None)
        if not partner: log["skipped"].append(f"deployment: {d['name']} (no Standard side found)"); continue
        known = next((x for x in D["deployments"] if R.norm(x["standard"]) == R.norm(partner["name"])), None)
        did = known["id"] if known else re.sub(r"[^a-z0-9]+", "-", partner["name"].lower()).strip("-")
        side = "standard" if d in std else "skirmish"
        rel = f"img/deploy/{did}-{side}.webp"
        if rel in log["saved"] or not want(f"{did}-{side}", "deploy") and not (ONLY and did in ONLY): continue
        clip = R.frame_rect_to_page((s.fx0 - 15, s.fy0 - 8, s.fx0 + 235, s.fy0 + 175), s.dir) & s.page.rect
        pix = s.page.get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=clip, alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).rotate(R.UPRIGHT[s.dir], expand=True)
        bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
        box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
        if box: im = im.crop(box)
        im.save(os.path.join(a.out, rel), "WEBP", quality=82, method=6)
        log["saved"].append(rel)
        if not known: log["skipped"].append(f"deployment {partner['name']}: saved as '{did}', which is not in the data yet")

# ---------------------------------------------------------------- contact sheet and install
tiles = []
for rel in log["saved"]:
    im = Image.open(os.path.join(a.out, rel)).convert("RGBA")
    h = 200 if "/deploy/" in rel else 150
    im = im.resize((max(1, round(im.width * h / im.height)), h))
    t = Image.new("RGB", (max(im.width, 120), h + 16), (205, 205, 205)); t.paste(im, (0, 16), im)
    ImageDraw.Draw(t).text((2, 2), rel.replace("img/", ""), fill="black"); tiles.append(t)
if tiles:
    rows, row, w = [], [], 0
    for t in tiles:
        if w + t.width > 1400 and row: rows.append(row); row, w = [], 0
        row.append(t); w += t.width + 6
    rows.append(row)
    sheet = Image.new("RGB", (1400, sum(max(t.height for t in r) + 6 for r in rows)), "white"); y = 0
    for r in rows:
        x = 0
        for t in r: sheet.paste(t, (x, y)); x += t.width + 6
        y += max(t.height for t in r) + 6
    sheet.save(os.path.join(a.out, "review.png"))
if a.install:
    for rel in log["saved"]:
        os.makedirs(os.path.dirname(os.path.join("/home/claude/app", rel)), exist_ok=True)
        shutil.copy(os.path.join(a.out, rel), os.path.join("/home/claude/app", rel))
log["kept"] = f"{len(log['kept'])} already in the app, not replaced (use --all or --only to replace)"
print(json.dumps(log, indent=1))
print(f"{len(log['saved'])} pictures in {a.out}" + (" and installed in /home/claude/app/img" if a.install else "; look at review.png, then run again with --install"))
