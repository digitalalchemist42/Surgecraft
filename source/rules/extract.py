"""Full Rules PDF -> page item lists (pass 1). usage: python3 -I extract.py <pdf> <out.json> <imgdir>"""
import sys, json, re, io, os, pymupdf
from PIL import Image

pdf, outp, imgdir = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(imgdir, exist_ok=True)
d = pymupdf.open(pdf)
DECOR = {2220, 2766, 5026, 2936}
PURPLE, DARK, WHITE = 0x54277c, 0x1d1d1b, 0xffffff
# printed page -> pdf index is +1
SKIP_TABLE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regions.json")))

def span_kind(s):
    f, sz, c = s["font"], round(s["size"], 1), s["color"]
    if f.startswith("Geogrotesque"): return "chrome"
    if f.startswith("Wingdings"): return "bullet" if s["text"].strip() == "X" else "sym"
    if f.startswith("Gineso") and sz >= 15: return "h1"
    if f.startswith("AvianoFuture"): return "h2"
    if f == "Gineso-NorBla" and sz >= 12.5: return "h2"
    if f == "Gineso-NorBol" and 10.5 <= sz < 12.5 and c == PURPLE: return "h3"
    if f == "Gineso-NorBol" and sz < 10.5 and c == DARK: return "term"
    if f.startswith("Gineso") and c == WHITE: return "figtitle"
    if f.startswith("Gineso") and c == PURPLE: return "tabletitle"
    if f == "NotoSans-CondensedExtraB" and sz >= 9.8 and c in (DARK, PURPLE): return "h4"
    if f == "NotoSans-CondensedBlack" and sz >= 11.5: return "h4n"
    if c == PURPLE and ("Italic" in f or "ExtraCondensedB" in f or "BoldIt" in f): return "side"
    if c == WHITE: return "white"
    if c == DARK and f.startswith("NotoSans"): return "body"
    return "other"

def fmt(spans):
    out = ""
    for s in spans:
        t = s["text"]
        if not t: continue
        f = s["font"]
        bold = "ExtraB" in f or "Black" in f or "BoldIt" in f or "ExtraCondensedB" in f
        ital = "Ital" in f or "It" == f[-2:]
        core = t.strip()
        if not core: out += t; continue
        lead = t[:len(t) - len(t.lstrip())]; trail = t[len(t.rstrip()):]
        if bold: core = "**" + core + "**"
        elif ital: core = "_" + core + "_"
        out += lead + core + trail
    out = out.replace("****", "").replace("__", "")
    return out

pages = []
for pi in range(5, 96):       # printed 4..94 (95 is the 12.10 intro page continued in tables)
    page = d[pi]; printed = pi - 1
    regdefs = SKIP_TABLE.get(str(printed), [])
    regs = [pymupdf.Rect(r[:4]) for r in regdefs]
    items = []
    # figures: union of real images
    boxes = []
    for im in page.get_image_info(xrefs=True):
        if not im["xref"] or im["xref"] in DECOR: continue
        r = pymupdf.Rect(im["bbox"]) & page.rect
        if r.width < 40 or r.height < 25: continue
        if any(r.intersects(g) for g in regs): continue
        boxes.append(r)
    merged = True
    while merged:
        merged = False
        for a in range(len(boxes)):
            for b in range(a + 1, len(boxes)):
                A, B = boxes[a], boxes[b]
                if (A + (-6, -6, 6, 6)).intersects(B):
                    boxes[a] = A | B; boxes.pop(b); merged = True; break
            if merged: break
    td = page.get_text("dict")
    # figure titles (white Gineso) sit in a banner just above/inside the image: extend the box
    for b in td["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if span_kind(s) == "figtitle":
                    r = pymupdf.Rect(l["bbox"])
                    for k, B in enumerate(boxes):
                        if r.x0 >= B.x0 - 20 and r.x1 <= B.x1 + 20 and B.y0 - 30 <= r.y0 <= B.y1:
                            boxes[k] = B | (r + (-6, -4, 6, 4))
    # keep pictures clear of the text around them: trim a box away from any text line it overlaps
    txtlines = []
    for b in td["blocks"]:
        for l in b.get("lines", []):
            ks = [span_kind(s) for s in l["spans"] if s["text"].strip()]
            tt = "".join(s["text"] for s in l["spans"]).strip()
            if ks and ks[0] in ("body", "side", "h1", "h2", "h3", "h4", "h4n", "term", "bullet") and tt and not tt.isdigit():
                txtlines.append(pymupdf.Rect(l["bbox"]))
    for k in range(len(boxes)):
        B = boxes[k]
        for _ in range(3):
            for r in txtlines:
                I = B & r
                if I.is_empty or I.width < 3 or I.height < 3: continue
                cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
                opts = [(r.y1 - B.y0, "top"), (B.y1 - r.y0, "bottom"), (r.x1 - B.x0, "left"), (B.x1 - r.x0, "right")]
                cut, side = min(opts)
                if side == "top": B.y0 = r.y1 + 1
                elif side == "bottom": B.y1 = r.y0 - 1
                elif side == "left": B.x0 = r.x1 + 1
                else: B.x1 = r.x0 - 1
        boxes[k] = B
    boxes = [B for B in boxes if B.width > 30 and B.height > 20]
    figs = []
    for k, B in enumerate(boxes):
        name = f"p{printed:03d}-{k+1}"
        clip = B + (-2, -2, 2, 2)
        pm = page.get_pixmap(dpi=144, clip=clip)
        im = Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGB")
        if im.width > 1100: im = im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS)
        im.save(f"{imgdir}/{name}.webp", "WEBP", quality=72, method=6)
        title = []
        for b in td["blocks"]:
            for l in b.get("lines", []):
                if pymupdf.Rect(l["bbox"]).intersects(B) and any(span_kind(s) == "figtitle" for s in l["spans"]):
                    title.append("".join(s["text"] for s in l["spans"]).strip())
        figs.append({"k": "fig", "id": name, "bbox": list(B), "title": " ".join(title).strip(), "w": im.width, "h": im.height})
    # text lines
    for b in td["blocks"]:
        for l in b.get("lines", []):
            spans = [s for s in l["spans"] if s["text"] != ""]
            if not spans: continue
            r = pymupdf.Rect(l["bbox"])
            if any(r.intersects(g) for g in regs): continue
            kinds = [span_kind(s) for s in spans if s["text"].strip()]
            if kinds and kinds[0] not in ("body", "side", "h1", "h2", "h3", "h4", "h4n", "term", "bullet") and any(r.intersects(pymupdf.Rect(f["bbox"])) for f in figs):
                continue  # labels and titles drawn on a picture are part of it
            if not kinds: continue
            if "chrome" in kinds: continue
            k0 = kinds[0]
            bullet = False
            if k0 == "bullet":
                bullet = True; spans = [s for s in spans if span_kind(s) != "bullet"]
                kinds = kinds[1:]; k0 = kinds[0] if kinds else "body"
            if k0 == "sym": continue
            text = fmt(spans).replace("\t", " ")
            text = re.sub(r"\s+", " ", text).strip()
            if not text: continue
            items.append({"k": k0, "t": text, "raw": "".join(s["text"] for s in spans).replace("\t", " ").strip(),
                          "x": round(r.x0, 1), "y": round(r.y0, 1), "x1": round(r.x1, 1), "y1": round(r.y1, 1),
                          "b": bullet, "sub": text.startswith("•") or text.startswith("**•**")})
    for r in regdefs:
        g = pymupdf.Rect(r[:4]); kind, rid = r[4].split(":")
        if kind == "f":
            pm = page.get_pixmap(dpi=144, clip=g)
            im = Image.open(io.BytesIO(pm.tobytes("png"))).convert("RGB")
            im.save(f"{imgdir}/{rid}.webp", "WEBP", quality=72, method=6)
            figs.append({"k": "fig", "id": rid, "bbox": list(g), "title": "", "w": im.width, "h": im.height, "manual": True})
        else:
            items.append({"k": "table", "id": rid, "x": g.x0, "y": g.y0, "x1": g.x1, "y1": g.y1})
    pages.append({"printed": printed, "items": items, "figs": figs, "w": page.rect.width})
json.dump(pages, open(outp, "w"), ensure_ascii=False, indent=0)
print("pages", len(pages), "figs", sum(len(p["figs"]) for p in pages))
