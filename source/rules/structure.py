"""pass1.json -> rules_raw.json: parts, sections and blocks in reading order."""
import json, re, sys
pages = json.load(open(sys.argv[1]))
DECOR = set(json.load(open("decor.json")))

def clean(t):
    t = t.replace("", "▲").replace(" ", " ").replace("\xa0", " ").replace("­", "").replace("\u0002", "-")
    t = re.sub(r"\*\*(\s*)\*\*", r"\1", t)                  # **a** **b** -> **a b**
    t = re.sub(r"_(\s*)_", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = t.replace("** .", "**.").replace("** ,", "**,")
    return t

def join(a, b):
    if a.endswith("-") and not a.endswith(" -"): return a + b
    if a.endswith("-**") and b.startswith("**"): return a[:-2] + b[2:]
    return a + " " + b

stream = []   # flat list of tokens
for pg in pages:
    pr = pg["printed"]
    items = [i for i in pg["items"]]
    figs = [f for f in pg["figs"] if f["id"] not in DECOR]
    body = [i for i in items if i["k"] not in ("side", "table", "other", "white", "figtitle", "tabletitle", "sym")]
    side = sorted([i for i in items if i["k"] == "side"], key=lambda i: (round(i["x"] / 150), i["y"], i["x"]))
    tables = [i for i in items if i["k"] == "table"]
    # sidebar groups
    groups = []
    for s in side:
        g = groups[-1] if groups else None
        label = re.match(r"\*\*(Abathur’s TIP|NOTE|DESIGNER’S NOTE)", s["t"]) or s["t"].startswith("**In this example") or s["t"].startswith("_In this example")
        if g and not label and abs(s["x"] - g["x"]) < 30 and (4 <= s["y"] - g["ly"] < 20 or abs(s["y"] - g["ly"]) < 2.5):
            g["lines"].append(s); g["y1"] = s["y1"]; g["ly"] = s["y"]; g["x1"] = max(g["x1"], s["x1"])
        elif g and g.get("tiplabel") and not label and abs(s["x"] - g["x"]) < 30:
            g["lines"].append(s); g["y1"] = s["y1"]; g["ly"] = s["y"]; g["tiplabel"] = False
        else:
            groups.append({"x": s["x"], "y": s["y"], "x1": s["x1"], "y1": s["y1"], "lines": [s], "ly": s["y"],
                           "tiplabel": s["t"].strip("*_ ") == "Abathur’s TIP"})
    for g in groups:
        txt = ""
        for l in g["lines"]: txt = join(txt, l["t"]) if txt else l["t"]
        txt = clean(txt)
        first = re.sub(r"[*_]", "", txt)
        if first.startswith("Abathur’s TIP"):
            g["kind"] = "tip"; txt = re.sub(r"^\*\*Abathur’s TIP\s*", "**", txt)
        elif first.startswith("DESIGNER’S NOTE"): g["kind"] = "designer"; txt = re.sub(r"^\*\*DESIGNER’S NOTE\s*", "**", txt)
        elif first.startswith("NOTE"): g["kind"] = "note"; txt = re.sub(r"^\*\*NOTE\s*", "**", txt)
        elif first.startswith("In this example") or first.startswith("This example"): g["kind"] = "caption"
        else: g["kind"] = "aside"
        txt = txt.replace("_", "").replace("****", "")
        txt = re.sub(r"^\s*\**\s*:\s*", "", txt) if g["kind"] in ("designer", "note") else txt
        txt = re.sub(r"\*\*(\s*)\*\*", r"\1", txt).strip()
        txt = re.sub(r"^\*\*\s+", "**", txt)
        g["text"] = txt
    # captions go with the nearest picture
    def dist(a, b):
        dx = max(0, max(a[0], b[0]) - min(a[2], b[2])); dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
        return dx + dy
    for g in groups:
        if g["kind"] == "caption" and figs:
            gb = [g["x"], g["y"], g["x1"], g["y1"]]
            f = min(figs, key=lambda f: dist(gb, f["bbox"]))
            if dist(gb, f["bbox"]) < 140:
                f.setdefault("caps", []).append(g["text"]); g["kind"] = "used"
    # position floats (figures, tables, sidebars) among the body lines
    def anchor(bbox, overlap_needed=True):
        x0, y0, x1, y1 = bbox
        best = -1
        for idx, it in enumerate(body):
            ov = min(x1, it["x1"]) - max(x0, it["x"]) > 10
            if (ov or not overlap_needed) and it["y1"] <= y0 + 6:
                if best == -1 or (body[best]["y"] <= it["y"]) or not overlap_needed and False: best = idx
        return best
    floats = {}
    for f in figs:
        floats.setdefault(anchor(f["bbox"]), []).append(("fig", f))
    for t in tables:
        floats.setdefault(anchor([t["x"], t["y"], t["x1"], t["y1"]]), []).append(("table", t))
    for g in groups:
        if g["kind"] == "used": continue
        # sidebar: last body line in reading order whose top is above the sidebar's top
        best = -1
        for idx, it in enumerate(body):
            if it["y"] <= g["y"] + 4: best = idx
            else:
                if best != -1: break
        floats.setdefault(best, []).append(("side", g))
    for item in floats.get(-1, []): stream.append(item + (pr,))
    held = []
    HEAD = ("h1", "h2", "h3", "h4", "h4n", "term")
    for idx, it in enumerate(body):
        stream.append(("line", it, pr))
        held += floats.get(idx, [])
        nxt = body[idx + 1] if idx + 1 < len(body) else None
        if it["k"] in HEAD and nxt is not None: continue
        for item in held: stream.append(item + (pr,))
        held = []
    for item in held: stream.append(item + (pr,))

# -------- build blocks --------
COLR = {}
for pg in pages:
    xs = [i for i in pg["items"] if i["k"] == "body"]
    COLR[pg["printed"]] = xs
def colright(it, pr):
    xs = [j["x1"] for j in COLR[pr] if abs(j["x"] - it["x"]) < 15 or abs(j["x"] - it["x"]) < 15 + 12]
    return max(xs) if xs else it["x1"]
parts = []; cur_part = None; cur_sec = None; para = None
def new_part(title, page):
    global cur_part, cur_sec
    flush()
    m = re.match(r"PART (\d+):\s*(.*)", title)
    num = m.group(1) if m else "0"
    cur_part = {"id": "part-" + num, "num": num, "title": (m.group(2) if m else title).strip(), "page": page, "sections": []}
    parts.append(cur_part)
    cur_sec = {"id": cur_part["id"] + "-intro", "num": "", "title": "", "level": 1, "page": page, "blocks": []}
    cur_part["sections"].append(cur_sec)
def new_sec(title, level, page):
    global cur_sec
    flush()
    m = re.match(r"(\d+(?:\.\d+)+)\s+(.*)", title)
    num = m.group(1) if m else ""
    ttl = (m.group(2) if m else title).strip()
    sid = "s" + num.replace(".", "-") if num else "x-" + re.sub(r"[^a-z0-9]+", "-", ttl.lower()).strip("-")
    cur_sec = {"id": sid, "num": num, "title": ttl, "level": level, "page": page, "blocks": []}
    cur_part["sections"].append(cur_sec)
pending = []
def add(b):
    if b["t"] in ("fig", "table", "tip", "note", "designer", "aside", "caption") and para is not None:
        pending.append(b); return
    flush()
    cur_sec["blocks"].append(b)
def flush():
    while pending: cur_sec["blocks"].append(pending.pop(0))

new_part("Introduction", 4); parts[0]["id"] = "part-0"; parts[0]["title"] = "Introduction"
prev = None   # previous line token (for joins)
pending_h = None
i = 0
while i < len(stream):
    tok = stream[i]; kind = tok[0]; pr = tok[-1]
    if kind == "fig":
        f = tok[1]; para = None
        add({"t": "fig", "id": f["id"], "title": f.get("title", ""), "cap": " ".join(f.get("caps", [])), "w": f["w"], "h": f["h"], "page": pr}); i += 1; continue
    if kind == "table":
        add({"t": "table", "id": tok[1]["id"], "page": pr}); i += 1; continue
    if kind == "side":
        g = tok[1]
        add({"t": g["kind"], "text": g["text"], "page": pr}); i += 1; continue
    it = tok[1]; k = it["k"]; t = clean(it["t"])
    if k == "h1":
        # "PART 8:" + "THE GAME SEQUENCE"
        txt = t; j = i + 1
        while j < len(stream) and stream[j][0] == "line" and stream[j][1]["k"] == "h1" and stream[j][1]["y"] - stream[j-1][1]["y"] < 30:
            txt += " " + clean(stream[j][1]["t"]); j += 1
        new_part(txt, pr); para = None; i = j; continue
    if k in ("h2", "h3"):
        txt = t; j = i + 1
        while j < len(stream) and stream[j][0] == "line" and stream[j][1]["k"] == k and 0 < stream[j][1]["y"] - stream[j-1][1]["y"] < 16:
            txt += " " + clean(stream[j][1]["t"]); j += 1
        txt = txt.replace("( FULL RULES )", "(FULL RULES)").replace("(FULL RULES )", "(FULL RULES)")
        if cur_part["num"] == "0" and k == "h2":
            cur_sec["title"] = txt.title()
        else:
            new_sec(txt, 2 if k == "h2" else 3, pr)
        para = None; i = j; continue
    if k == "term":
        txt = t; add({"t": "term", "text": txt, "page": pr}); para = None; i += 1; continue
    if k == "h4n" and re.fullmatch(r"\**\d+\**", t.strip()):
        i += 1; continue          # callout numbers drawn beside a card picture
    if k == "h4n" and not re.fullmatch(r"\**\d+\.\s*[A-Z0-9 ()&’'\-]+\**", t.strip()):
        k = "body"; it = dict(it, k="body"); t = "**" + t if not t.startswith("**") else t
    if k == "body" and not it["b"] and re.fullmatch(r"\*\*[A-Z0-9 &’'()\-:]{3,48}\*\*", t.strip()) and re.search(r"[A-Z]{3}", t):
        k = "h4"
    if k in ("h4", "h4n"):
        txt = re.sub(r"^\*\*|\*\*$", "", t).strip().rstrip(":")
        add({"t": "h", "text": txt, "page": pr}); para = None; i += 1; continue
    # body line
    raw = it["raw"]
    is_sub = raw.lstrip().startswith("•")
    is_num = bool(re.match(r"^(\*\*)?\d+\.\s", t)) and not prev_is_cont if False else bool(re.match(r"^(\*\*)?\d+\.(\*\*)?\s", t))
    starts_new = it["b"] or is_sub or is_num
    if para is not None and not starts_new and prev is not None:
        dy = it["y"] - prev["y"]
        same_line = abs(dy) < 2.5 and it["x"] > prev["x"]
        same_col_cont = same_line or (0 < dy < 17 and it["x"] >= para["x"] - 4 and abs(it["x"] - para["x"]) < 40)
        ended = prev["x1"] < colright(prev, pr) - 22 and re.search(r"[.:!?”)]\**_?$", prev["t"]) and not same_line
        if ended: same_col_cont = False
        new_col = ((dy < -30 and abs(it["x"] - para["x"]) > 60) or prev["pr"] != pr) and not re.search(r"[.:!?”)]\**_?$", para["b"]["text"])
        if same_col_cont or new_col:
            if new_col and not same_col_cont: para["x"] = it["x"]
            para["b"]["text"] = join(para["b"]["text"], t.lstrip("• ").strip() if False else t)
            prev = dict(it, pr=pr); i += 1; continue
    if it["b"]: b = {"t": "li", "lvl": 1, "text": t, "page": pr}
    elif is_sub:
        tt = re.sub(r"^\*\*•\*\*\s*", "", t)
        tt = re.sub(r"^\*\*•\s*", "**", tt); tt = re.sub(r"^•\s*", "", tt)
        b = {"t": "li", "lvl": 2, "text": tt, "page": pr}
    elif is_num: b = {"t": "ol", "text": t, "page": pr}
    else: b = {"t": "p", "text": t, "page": pr}
    add(b); para = {"b": b, "x": it["x"] + (11 if (it["b"] or is_sub) else 0) - (0 if not (it["b"] or is_sub) else 11)}
    prev = dict(it, pr=pr); i += 1

for p in parts:
    for s in p["sections"]:
        for b in s["blocks"]:
            if "text" in b: b["text"] = clean(b["text"])
json.dump({"parts": parts}, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
n = sum(len(s["blocks"]) for p in parts for s in p["sections"])
print("parts", len(parts), "sections", sum(len(p["sections"]) for p in parts), "blocks", n)
