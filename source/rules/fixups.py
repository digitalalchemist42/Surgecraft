"""rules_raw.json + tables.json -> rules.json (final) and img/rules/*.webp. Hand corrections are listed here."""
import json, re, os, sys
from PIL import Image
R = json.load(open("rules_raw.json")); TB = json.load(open("tables.json"))
OUT_IMG = sys.argv[1] if len(sys.argv) > 1 else "out/img/rules"
os.makedirs(OUT_IMG, exist_ok=True)
parts = R["parts"]
def part(n): return [p for p in parts if p["num"] == str(n)][0]
def sec(sid):
    for p in parts:
        for s in p["sections"]:
            if s["id"] == sid: return s
    raise KeyError(sid)
def find(s, pred):
    for i, b in enumerate(s["blocks"]):
        if pred(b): return i
    raise KeyError(s["id"])
def txt(b): return b.get("text", "")

# Introduction
p0 = part(0); p0["title"] = "Introduction"; p0["num"] = ""; p0["sections"][0]["title"] = "The Nature of the Game"
# Part 1: "Round 1: Scoring Phase" is printed beside the start of Round 2's Movement Phase
p1 = part(1); ids = [s["id"] for s in p1["sections"]]
mv2, sc1 = sec("x-round-2-movement-phase"), sec("x-round-1-scoring-phase")
rest = sc1["blocks"][1:]; sc1["blocks"] = sc1["blocks"][:1]
mv2["blocks"] += rest
i, j = ids.index(mv2["id"]), ids.index(sc1["id"])
p1["sections"][i], p1["sections"][j] = p1["sections"][j], p1["sections"][i]
sc1["page"] = 14
# Card anatomy (5.1, 5.2): item 1 is a numbered item, not a heading; the "Unit Card obverse/reverse" labels caption the pictures
s51 = sec("s5-1"); k = find(s51, lambda b: b["t"] == "h" and txt(b).startswith("1. UNIT NAME")); s51["blocks"][k] = {"t": "ol", "text": "**1. UNIT NAME**", "page": 38}
for sid, fig, label in (("s5-1", "p038-1", "Unit Card obverse"), ("s5-2", "p039-1", "Unit Card reverse")):
    s = sec(sid); k = find(s, lambda b: b["t"] == "aside" and "Unit Card" in txt(b)); s["blocks"].pop(k)
    s["blocks"][find(s, lambda b: b.get("id") == fig)]["cap"] = label
# 3.1's Designer's Note is about Modifiers (3.4)
s31, s34 = sec("s3-1"), sec("s3-4"); k = find(s31, lambda b: b["t"] == "designer"); s34["blocks"].append(s31["blocks"].pop(k))
# 8.7.7 step 3: the first condition is printed without its bullet
s = sec("s8-7-7"); k = find(s, lambda b: b["t"] == "p" and txt(b).startswith("**Wholly Within** the **Charge Roll Distance**")); s["blocks"][k]["t"] = "li"; s["blocks"][k]["lvl"] = 1
# 10.4: the Summary Table spans two pages; show it once, after the section text
s = sec("s10-4")
s["blocks"] = [b for b in s["blocks"] if not (b["t"] == "table" and b["id"] in ("ability-summary", "ability-summary-2"))]
s["blocks"].append({"t": "table", "id": "ability-summary", "page": 80})
# 12.2 / 12.7: the printed arrows are a symbol font
s = sec("s12-2"); k = find(s, lambda b: txt(b).startswith("Control Markers")); s["blocks"][k]["text"] = "Control Markers → Score VP → End of Game Check → End of the Round Effects → Cleanup → Initiative"
s = sec("s12-7"); k = find(s, lambda b: "(Priority 1" in txt(b)); s["blocks"][k]["text"] = txt(s["blocks"][k]).replace("(Priority 1 2 3)", "(Priority 1 → 2 → 3)")
# 12.8: the heading sits inside the table panel
p12 = part(12); s127 = sec("s12-7")
s127["blocks"] = [b for b in s127["blocks"] if not (b["t"] == "table" and b["id"] == "templates")]
idx = [s["id"] for s in p12["sections"]].index("s12-7")
p12["sections"].insert(idx + 1, {"id": "s12-8", "num": "12.8", "title": "TEMPLATE WEAPONS", "level": 2, "page": 94, "blocks": [{"t": "table", "id": "templates", "page": 94}]})
# Army Building Example (9.1.6 / 9.1.7): printed costs, with what the Change Log changed
s = sec("s9-1-6"); k = find(s, lambda b: b.get("id") == "army-example")
s["blocks"][k]["cap"] = "Army Building Example: Standard Engagement, a Terran Raynor’s Raiders army (Full Rules p. 75)."
ex_units = [("Marine",9,210,220),("Marine",9,210,220),("Marine",6,160,170),("Marauder",4,280,290),("Marauder",2,150,160),("Jim Raynor",1,250,280),("Medic",3,110,120),("Medic",3,110,120),("Goliath",1,190,180)]
ex_gas = [("Barracks",25,30),("Barracks (Proxy)",40,40),("Factory",35,35),("Orbital Command",25,25),("Academy",35,40),("Engineering Bay",25,25)]
assert sum(u[2] for u in ex_units) == 1670 and sum(g[1] for g in ex_gas) == 185
s["blocks"].insert(k + 1, {"t": "chg", "page": 75, "text":
  "The picture shows the costs as printed. Under the 09.10.2026 Change Log: Marine 210 → 220 (9 models) and 160 → 170 (6 models), Marauder 280 → 290 (4 models) and 150 → 160 (2 models), Jim Raynor 250 → 280, Medic 110 → 120, Goliath 190 → 180; Barracks 25 → 30 and Academy 35 → 40 Vespene Gas. "
  f"The same army now costs {sum(u[3] for u in ex_units)} Minerals on Units (printed {sum(u[2] for u in ex_units)}) and {sum(g[2] for g in ex_gas)} Vespene Gas (printed {sum(g[1] for g in ex_gas)})."})
s7 = sec("s9-1-7"); k = find(s7, lambda b: b.get("id") == "army-example-slots"); s7["blocks"][k]["cap"] = "Army Building Example (continued): slots used."
# 12.10 - 12.12 with the Change Log
s1210 = sec("s12-10")
s1210["blocks"].append({"t": "chg", "page": 94, "text": "Costs below include the Change Log of 09.10.2026. A changed value is marked; the printed value is shown beside it."})
s1210["blocks"].append({"t": "points", "page": 96})
p12["sections"].append({"id": "s12-11", "num": "12.11", "title": "TACTICAL CARD POINTS", "level": 2, "page": 107, "blocks": [{"t": "gas", "page": 107}]})
p12["sections"].append({"id": "s12-12", "num": "12.12", "title": "EXAMPLE ARMIES", "level": 2, "page": 108, "blocks": [{"t": "armies", "page": 108}]})
# Map Layouts: already in the Terrain panel
parts.append({"id": "part-maps", "num": "", "title": "Map Layouts", "page": 115, "sections": [{"id": "x-map-layouts", "num": "", "title": "", "level": 1, "page": 115, "blocks": [
  {"t": "p", "text": "The terrain key and the nine pre-made maps (pages 115 to 124) are in the Terrain panel, with the map roll and the Battlefield Setup order of Part 9.3.", "page": 115},
  {"t": "terrain", "page": 115}]}]})

# glossary terms -> keyword reference ids
kwsrc = open("/home/claude/app/keywords.js").read()
m = re.search(r"var DATA = (\{.*?\n\});", kwsrc, re.S)
kw = json.loads(m.group(1))
kwids = {k["term"]: k["id"] for k in kw["list"]}
def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
for b in sec("part-11-intro")["blocks"]:
    if b["t"] == "term":
        base = re.sub(r"\s*(\[.*?\]|\(.*?\)|Y”).*$", "", b["text"]).strip()
        b["id"] = "g-" + slug(base)
        if base in kwids: b["kw"] = kwids[base]

# drop empty part intros, number every block for anchors, copy the images
used = set()
for p in parts:
    p["sections"] = [s for s in p["sections"] if s["blocks"] or s["title"]]
    for s in p["sections"]:
        for b in s["blocks"]:
            if b["t"] == "fig": used.add(b["id"])
            for kk in ("x", "y"): b.pop(kk, None)
sizes = 0; NAT = {}
for f in sorted(used):
    im = Image.open(f"img/{f}.webp").convert("RGB")
    w = im.width; NAT[f] = w
    if w > 800: im = im.resize((800, round(im.height * 800 / w)), Image.LANCZOS)
    im.save(f"{OUT_IMG}/{f}.webp", "WEBP", quality=62, method=6)
    sizes += os.path.getsize(f"{OUT_IMG}/{f}.webp")
for p in parts:
    for s in p["sections"]:
        for b in s["blocks"]:
            if b["t"] == "fig":
                im = Image.open(f"{OUT_IMG}/{b['id']}.webp"); b["w"], b["h"] = im.size
                b["cw"] = min(620, round(NAT[b["id"]] / 2 * 1.3))   # display width in CSS px: 144 dpi crop -> about 1.3 px per printed point
json.dump({"source": "StarCraft: Tabletop Miniatures Game, Core Rules Book (Full Rules), with the Change Log of 09.10.2026 applied to the points in Part 12",
           "changelog": "09.10.2026", "parts": parts, "tables": TB["tables"], "points": TB["points"]},
          open("rules.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("images", len(used), "KB", sizes // 1024, "json KB", os.path.getsize("rules.json") // 1024)
