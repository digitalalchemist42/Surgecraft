"""Art for the v1.10.26 cards from the official December 2026 card sheets and the 24.11.2026 cost table
(replaces the crops of the owner's photographs, owner decision 10 Dec 2026):
unit portraits (img/units), miniature cut-outs (img/minis), Faction/Tactical/Virus card art (img/cards) and the
The Long March for Aiur / Blood Bath deployment maps (img/deploy). Same method as upd1026/extract_1009.py.
Usage: python3 -I extract_1210.py   (PDFs in /home/claude/upd1210/pdf/)"""
import pymupdf, json, re
from PIL import Image, ImageChops
P = "/home/claude/upd1210/pdf/"; APP = "/home/claude/app/"
PR, ZE, TE, CT = "protoss-w4.pdf", "zerg-w4.pdf", "terran-w4.pdf", "cost-table-11.2026.pdf"
UNIT_PAGES = {"alarak": (PR, 1), "taldarim-pylon": (PR, 2), "slayer": (PR, 3), "reaver": (PR, 4), "scarab": (PR, 5),
              "solarite-scarab": (PR, 6), "phasing-scarab": (PR, 7), "stukov": (ZE, 1), "infested-missile-turret": (ZE, 2),
              "infested-trooper": (ZE, 3), "infested-marine": (ZE, 4), "firebat": (TE, 1)}
# Card art face (the large copy of the picture), located by the cell it sits in on the page.
# sideways=True: the sheet prints the card turned 90 degrees.
CARD_ART = {"taldarim": (PR, 12, (94, 81), True), "robotics-support-bay": (PR, 12, (355, 80), True),
            "healing-pathogen": (ZE, 5, (91, 80), True), "stukovs-forces": (ZE, 5, (341, 80), True),
            "weighted-pustule": (ZE, 5, (91, 438), True), "hungering-infestation": (ZE, 5, (341, 438), True),
            "infested-barracks": (ZE, 6, (94, 72), True), "infested-command-center": (ZE, 6, (343, 72), True),
            "hive": (ZE, 6, (343, 429), True), "barracks-reactor": (TE, 2, (295, 138), False)}
MINIS = {"firebat": "FIREBAT", "stukov": "STUKOV", "infested-marine": "INFESTED MARINE",
         "infested-trooper": "INFESTED TROOPER", "alarak": "ALARAK", "slayer": "SLAYER", "reaver": "REAVER"}
docs = {}
def doc(f):
    if f not in docs: docs[f] = pymupdf.open(P + f)
    return docs[f]
def pix_to_pil(d, xref):
    pix = pymupdf.Pixmap(d, xref); info = d.extract_image(xref); sm = info.get("smask", 0)
    if pix.n - pix.alpha >= 4: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    if sm:
        mask = pymupdf.Pixmap(d, sm)
        if pix.alpha: pix = pymupdf.Pixmap(pix, 0)
        pix = pymupdf.Pixmap(pix, mask)
    mode = "RGBA" if pix.alpha else ("RGB" if pix.n >= 3 else "L")
    im = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
    return im.convert("RGBA") if mode != "RGB" else im
def save(im, path, maxw):
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    if im.mode == "RGBA":
        bbox = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if bbox: im = im.crop(bbox)
    im.save(path, "WEBP", quality=80, method=6); return im.size
def upright_like_page(d, page, info, im):
    """Rotate the stored bitmap to match how it appears on the page."""
    bb = pymupdf.Rect(info["bbox"]) & page.rect
    pg = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=bb, alpha=False)
    ref = Image.frombytes("RGB", (pg.width, pg.height), pg.samples).convert("L").resize((64, 64))
    def score(k):
        r = im.rotate(k, expand=True).convert("RGBA")
        flat = Image.new("RGB", r.size, (230, 230, 230)); flat.paste(r, mask=r.getchannel("A"))
        return sum(ImageChops.difference(flat.convert("L").resize((64, 64)), ref).getdata())
    k = min((0, 90, 180, 270), key=score)
    return im.rotate(k, expand=True), k
rep = {"units": {}, "minis": {}, "cards": {}, "deploy": {}, "missing": []}
for uid, (f, p) in UNIT_PAGES.items():
    d = doc(f); page = d[p - 1]
    c = [i for i in page.get_image_info(xrefs=True) if i["xref"] and 280 <= i["width"] <= 420 and i["height"] >= 560]
    if not c: rep["missing"].append("unit " + uid); continue
    # the art face's copy (lower card, printed upright); the same bitmap is reused upside down on the rules side
    info = max(c, key=lambda i: i["bbox"][1])
    im, k = upright_like_page(d, page, info, pix_to_pil(d, info["xref"]))
    rep["units"][uid] = {"size": save(im, APP + f"img/units/{uid}.webp", 306), "src": f"{f} p{p}", "rot": k}
for cid, (f, p, (x, y), sideways) in CARD_ART.items():
    d = doc(f); page = d[p - 1]
    hit = [i for i in page.get_image_info(xrefs=True) if i["xref"] and abs(i["bbox"][0] - x) < 4 and abs(i["bbox"][1] - y) < 4]
    if not hit: rep["missing"].append("card " + cid); continue
    im, k = upright_like_page(d, page, hit[0], pix_to_pil(d, hit[0]["xref"]))
    if sideways: im = im.rotate(-90, expand=True)  # the sheet prints these cards turned 90 degrees anticlockwise
    rep["cards"][cid] = {"size": save(im, APP + f"img/cards/{cid}.webp", 420), "src": f"{f} p{p}", "page_rot": k}
# Miniature photos in the cost table: the one whose vertical centre is nearest the unit's heading on the same side.
norm = lambda s: re.sub(r"[^A-Z0-9]", "", s.upper())
d = doc(CT)
for pno in range(1, len(d)):
    page = d[pno]
    heads = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            raw = "".join(s["text"] for s in l["spans"]).strip()
            if raw.startswith("("): continue  # "(INFESTED MARINE)" under Infested Trooper is not the Infested Marine heading
            t = norm(raw)
            for uid, name in MINIS.items():
                if t == norm(name) or (uid == "infested-trooper" and t == "INFESTEDTROOPER") or (uid == "slayer" and t == "SLAYER"):
                    heads.append((uid, l["bbox"]))
    imgs = [i for i in page.get_image_info(xrefs=True) if i["xref"] and i["width"] >= 60 and i["bbox"][1] > 20 and i["bbox"][3] < 800
            and d.extract_image(i["xref"]).get("smask")]
    for uid, hb in heads:
        side = [i for i in imgs if (i["bbox"][0] < 300) == (hb[0] < 300) and i["bbox"][3] <= hb[3] + 30]
        if not side: rep["missing"].append("mini " + uid); continue
        best = min(side, key=lambda i: abs(i["bbox"][3] - hb[3]))
        rep["minis"][uid] = {"size": save(pix_to_pil(d, best["xref"]), APP + f"img/minis/{uid}.webp", 260), "page": pno + 1,
                             "gap": round(hb[3] - best["bbox"][3])}
for uid in MINIS:
    if uid not in rep["minis"]: rep["missing"].append("mini " + uid)
# Deployment card: Skirmish side (Blood Bath) upright, Standard side (The Long March for Aiur) upside down, lower-left cell of PR p12.
page = doc(PR)[11]; Z = 4
for name, side in (("THE LONG MARCH FOR AIUR", "standard"), ("BLOOD BATH", "skirmish")):
    hit = None
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            if "".join(s["text"] for s in l["spans"]).strip().upper() == name: hit = l
    if not hit: rep["missing"].append("deploy " + name); continue
    x0, y0, x1, y1 = hit["bbox"]; up = hit["dir"][0] > 0
    clip = pymupdf.Rect(48, y0 - 8, 298, y0 + 175) if up else pymupdf.Rect(48, y1 - 175, 298, y1 + 8)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(Z, Z), clip=clip, alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if not up: im = im.rotate(180)
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
    if box: im = im.crop(box)
    im.save(APP + f"img/deploy/the-long-march-for-aiur-{side}.webp", "WEBP", quality=82, method=6)
    rep["deploy"][side] = {"size": im.size, "clip": [round(v) for v in clip], "upright_text": up}
print(json.dumps(rep, indent=1))
