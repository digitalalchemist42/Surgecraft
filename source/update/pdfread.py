"""Read Archon's StarCraft TMG PDFs: the Units and Upgrade Points (cost) table and the printed card sheets.

Everything here works from positioned text spans (PyMuPDF), not from page coordinates worked out by hand, so it
should keep working when Archon lays out a new sheet differently. Each span is also given "frame" coordinates:
its position turned so that its own text reads left to right, top to bottom. Cards printed upside down or sideways
are then read the same way as upright ones.
Used by compare.py and art.py."""
import re, collections, difflib
import pymupdf

PHASE_RE = re.compile(r"^(MOVEMENT|ASSAULT|COMBAT|ANY) PHASE$")
TYPES = ("ACTIVE", "PASSIVE", "REACTION")
COST_RE = re.compile(r"^\d+\s*(PE|CP|BM)$")
RACES = ("TERRAN", "PROTOSS", "ZERG")
STAT_LABELS = {"SHIELD": "shield", "SPEED": "speed", "ARMOUR": "armour", "EVADE": "evade", "HIT POINTS": "hp", "SIZE": "size"}
WEAPON_COLS = [("NAME", "name"), ("RNG", "rng"), ("TARGET", "target"), ("ROA", "roa"), ("HIT", "hit"),
               ("SURGE TYPE", "surge_type"), ("S DICE", "s_dice"), ("DMG", "dmg"), ("KEYWORD", "keywords")]


def norm(s):
    """Compare names: upper case, letters and digits only."""
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper().replace("’", "'"))


def words(s):
    return re.findall(r"[a-z0-9]+", (s or "").lower().replace("’", "'"))


class Span:
    __slots__ = ("t", "sp_l", "sp_r", "size", "font", "x0", "y0", "x1", "y1", "dir", "fx0", "fy0", "fx1", "fy1", "page")

    def __init__(self, s, d, page):
        t = s["text"].replace("\u2009", " ").replace("’", "'")
        t = re.sub(r"\ufb02 ?", "fl", re.sub(r"\ufb01 ?", "fi", t))
        self.sp_l, self.sp_r = t[:1].isspace(), t[-1:].isspace()  # a space at either edge separates it from its neighbour
        self.t = t.strip()
        self.size, self.font, self.page = s["size"], s["font"], page
        self.x0, self.y0, self.x1, self.y1 = s["bbox"]
        self.dir = (round(d[0]), round(d[1]))
        # frame: rotate so that this span's text runs left to right
        dx, dy = self.dir
        pts = [(self.x0, self.y0), (self.x1, self.y1)]
        if self.dir == (-1, 0): f = [(-x, -y) for x, y in pts]
        elif self.dir == (0, -1): f = [(-y, x) for x, y in pts]
        elif self.dir == (0, 1): f = [(y, -x) for x, y in pts]
        else: f = pts
        self.fx0, self.fx1 = sorted((f[0][0], f[1][0]))
        self.fy0, self.fy1 = sorted((f[0][1], f[1][1]))

    @property
    def fcx(self): return (self.fx0 + self.fx1) / 2

    @property
    def fcy(self): return (self.fy0 + self.fy1) / 2

    @property
    def cx(self): return (self.x0 + self.x1) / 2

    @property
    def cy(self): return (self.y0 + self.y1) / 2

    def __repr__(self): return f"<{self.t!r} {self.size:.0f} {self.dir}>"


def spans(page):
    out, seen = [], set()
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                sp = Span(s, l["dir"], page)
                key = (sp.t, round(sp.x0), round(sp.y0))
                if sp.t and key not in seen:  # the sheets often print a span twice on top of itself
                    seen.add(key); out.append(sp)
    return out


def dist(a, b): return ((a.cx - b.cx) ** 2 + (a.cy - b.cy) ** 2) ** 0.5


def lines_of(sps, tol=2.5):
    """Group spans of one direction into lines (same frame baseline), each sorted left to right."""
    rows = []
    for s in sorted(sps, key=lambda s: (s.fcy, s.fx0)):
        for r in rows:
            if abs(r[0].fcy - s.fcy) <= tol: r.append(s); break
        else: rows.append([s])
    return [sorted(r, key=lambda s: s.fx0) for r in sorted(rows, key=lambda r: r[0].fcy)]


def kind_of(doc):
    text = " ".join(doc[i].get_text() for i in range(min(len(doc), 3))).upper()
    if "UNITS AND UPGRADE POINTS" in text or ("MINERAL COST" in text and "SUPPLY VALUE" in text): return "costs"
    return "cards"


# ---------------------------------------------------------------- cost table
def read_costs(doc):
    """Units and Upgrade Points table -> {"units": {heading: {...}}, "gas": {name: gas}, "date": str}."""
    res = {"units": {}, "gas": {}, "date": None, "flags": []}
    m = re.search(r"\d\d\.\d\d\.\d{4}", doc[0].get_text())
    res["date"] = m.group(0) if m else None
    for page in doc:
        sps = [s for s in spans(page) if s.dir == (1, 0)]
        W = page.rect.width
        for side in (0, 1):
            col = [s for s in sps if (s.cx >= W / 2) == bool(side) and 20 < s.cy < page.rect.height - 12 and "point drop" not in s.t.lower() and "point increase" not in s.t.lower()]
            _read_cost_column(col, res, x0=side * W / 2)
        # coloured numbers mark changes ("Green: point drop, Red: point increase"); the legend itself is skipped
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["color"] in (0x3fa535, 0xcd1719) and re.fullmatch(r"\d+", s["text"].strip()):
                        res["flags"].append((page.number + 1, s["text"].strip(), "drop" if s["color"] == 0x3fa535 else "increase"))
    return res


def _read_cost_column(col, res, x0):
    col.sort(key=lambda s: (s.cy, s.x0))
    is_head = lambda s: s.font.startswith("Gineso") and s.size >= 12
    is_val = lambda s: s.x0 > x0 + 190 and re.fullmatch(r"\d+|-", s.t)
    # unit blocks: from a heading (one or two lines) down to the next heading or gas table
    blocks, cur, gas_mode = [], None, False
    for s in col:
        if is_head(s):
            if "CARD POINTS" in s.t.upper():
                cur, gas_mode = None, True; continue
            if cur and not cur["rows"] and s.cy - cur["hy"] < 20:
                cur["head"] += " " + s.t; cur["hy"] = s.cy; continue
            cur = {"head": s.t, "hy": s.cy, "rows": []}; blocks.append(cur); gas_mode = False; continue
        if s.t.upper() in ("NAME", "VESPENE", "GAS COST", "CREEP CARDS", "VIRUS CARDS", "VESPENE GAS COST"):
            cur, gas_mode = None, True; continue
        if gas_mode:
            res.setdefault("_gas_spans", []).append(s); continue
        if cur is not None: cur["rows"].append(s)
    for b in blocks:
        sp = b["rows"]
        vals = [s for s in sp if is_val(s)]
        anchors = []
        for v in sorted(vals, key=lambda s: s.cy):
            if anchors and abs(anchors[-1][0] - v.cy) < 4: anchors[-1][1].append(v)
            else: anchors.append([v.cy, [v]])
        rows = [{"y": y, "vals": sorted(vs, key=lambda s: s.x0), "name": [], "type": []} for y, vs in anchors]
        for s in sp:
            if is_val(s) or s.t in ("",) or s.font.startswith("Wingdings"): continue
            if not rows: continue
            r = min(rows, key=lambda r: abs(r["y"] - s.cy))
            if abs(r["y"] - s.cy) > 14: continue
            (r["name"] if ("ExtraBold" in s.font or "CondensedEx" in s.font or s.t.upper() in ("MODELS", "SUPPLY VALUE", "MINERAL COST")) else r["type"]).append(s)
        unit = {"models": [], "supply": [], "minerals": [], "upgrades": {}}
        for r in rows:
            name = " ".join(s.t for s in sorted(r["name"], key=lambda s: (s.cy, s.x0))).strip()
            v = [None if s.t == "-" else int(s.t) for s in r["vals"]]
            key = name.upper()
            if key == "MODELS": unit["models"] = v
            elif key == "SUPPLY VALUE": unit["supply"] = v
            elif key == "MINERAL COST": unit["minerals"] = v
            elif name:
                typ = " ".join(s.t for s in sorted(r["type"], key=lambda s: (s.cy, s.x0))).strip()
                unit["upgrades"][re.sub(r"\s+", " ", name)] = (re.sub(r"\s+", " ", typ) or "-", v)
        comps = [(m, mi, su) for m, mi, su in zip(unit["models"], unit["minerals"], unit["supply"]) if m is not None]
        ups = {k: (t, [c for c, m in zip(v, unit["models"]) if m is not None]) for k, (t, v) in unit["upgrades"].items()}
        res["units"][re.sub(r"\s+", " ", b["head"]).strip()] = {"compositions": comps, "upgrades": ups}
    # gas rows: a name and a number on one line
    gs = res.pop("_gas_spans", [])
    for v in [s for s in gs if re.fullmatch(r"\d+", s.t)]:
        names = [s for s in gs if not re.fullmatch(r"\d+", s.t) and abs(s.cy - v.cy) < 6 and s.x1 < v.x0]
        if names: res["gas"][" ".join(s.t for s in sorted(names, key=lambda s: s.x0))] = int(v.t)


# ---------------------------------------------------------------- card sheets
def _near(anchor, cands, maxd=1e9, after=False, dx=None):
    best, bd = None, maxd
    for c in cands:
        if c is anchor: continue
        if after and c.fcy <= anchor.fcy: continue
        if dx is not None and abs(c.fcx - anchor.fcx) > dx: continue
        d = ((c.fcx - anchor.fcx) ** 2 + (c.fcy - anchor.fcy) ** 2) ** 0.5
        if d < bd: best, bd = c, d
    return best


def _faces(sps, anchor_text):
    """Split spans into faces around each anchor span (one per card face), by direction then nearest anchor."""
    anchors = [s for s in sps if s.t.upper() == anchor_text]
    faces = {id(a): [] for a in anchors}
    for s in sps:
        same = [a for a in anchors if a.dir == s.dir]
        if same: faces[id(min(same, key=lambda a: dist(a, s)))].append(s)
    return [(a, faces[id(a)]) for a in anchors]


def _clean(t):
    t = t.replace("ﬂ", "fl").replace("ﬁ", "fi").replace("⬆", "").replace("⇧", "")
    return re.sub(r"[-]", "", t)


def read_weapons(face):
    """Weapon tables of one card face: [{name, replaces, rng, target, roa, hit, surge_type, s_dice, dmg, keywords}]."""
    out = []
    for h in [s for s in face if s.t.upper() == "NAME" and s.size < 9]:
        hdr = [s for s in face if abs(s.fcy - h.fcy) < 3 and s.size < 9]
        cols = {}
        for label, key in WEAPON_COLS:
            c = next((s for s in hdr if s.t.upper() == label), None)
            if c: cols[key] = c
        if len(cols) < 9: continue
        left, rng, kw = cols["name"].fx0 - 8, cols["rng"], cols["keywords"]
        mids = [(k, c) for k, c in cols.items() if k not in ("name", "keywords")]
        cells = [x for x in face if x not in hdr and x.fy0 > h.fy1 - 1 and x.fx0 >= left and abs(x.size - h.size) < 1.2]

        def col_of(x):
            if x.fx0 >= kw.fx0 - 3: return "keywords"
            if x.fx1 <= rng.fx0 + 2 or x.fx0 < cols["name"].fx1: return "name"
            return min(mids, key=lambda kc: abs(kc[1].fcx - x.fcx))[0]
        rows, last = [], h.fy1
        for ln in lines_of(cells):
            if ln[0].fy0 - last > 6: break
            has_rng = [x for x in ln if col_of(x) == "rng"]
            if has_rng and not re.fullmatch(r"E|\d+", has_rng[0].t): break
            if not has_rng and any(col_of(x) not in ("name", "keywords") for x in ln): break
            rows.append(ln); last = max(x.fy1 for x in ln)
        flat = [x for ln in rows for x in ln]
        anchors = sorted([x for x in flat if col_of(x) == "rng"], key=lambda x: x.fcy)
        for i, r in enumerate(anchors):
            # a row's values sit on its first line; the name and keywords may run on below it
            lo = r.fcy - 4 if i else -1e9
            hi = anchors[i + 1].fcy - 4 if i + 1 < len(anchors) else 1e9
            row = {k: [] for _, k in WEAPON_COLS}
            for x in flat:
                if lo <= x.fcy < hi: row[col_of(x)].append(x)
            j = lambda k: _clean(" ".join(x.t for x in sorted(row[k], key=lambda x: (round(x.fcy), x.fx0)))).strip()
            name, rep = re.sub(r"\s+", " ", j("name")), None
            m = re.search(r"\s*FOR\s+(.+)$", name)
            if m: rep, name = m.group(1).strip(), name[:m.start()].strip()
            kwt = re.sub(r"\s+", " ", j("keywords")).replace("( ", "(").replace(" )", ")").strip()
            kws = [] if kwt in ("", "-") else [k.strip() for k in re.split(r",\s*(?![^()]*\))", kwt) if k.strip()]
            out.append({"name": name, "replaces": rep, "rng": j("rng"), "target": j("target"), "roa": j("roa"), "hit": j("hit"),
                        "surge_type": re.sub(r"\s*,\s*", ", ", j("surge_type")), "s_dice": j("s_dice"), "dmg": j("dmg"), "keywords": kws})
    return out


def _is_name(x, loose=False):
    return ("ExtraB" in x.font or (loose and "Bold" in x.font)) and 6 <= x.size <= 8 and x.t.upper() == x.t and re.search("[A-Z]", x.t)


def face_text(face):
    """A face's text in reading order; spans that touch are joined without a space ("BURROW" + "ED")."""
    out = []
    for ln in lines_of(face):
        t = ""
        for i, x in enumerate(ln):
            glued = i and x.fx0 - ln[i - 1].fx1 < 0.6 and not ln[i - 1].sp_r and not x.sp_l and x.t[:1].isalnum() and ln[i - 1].t[-1:].isalnum()
            t += ("" if glued else " ") + x.t
        out.append(t.strip())
    return " ".join(out)


def read_abilities(face):
    """Ability headers on one face: [{name, type, cost, phase}]. Names are set in a bold face of their own and end
    with ':' (sometimes a separate span, sometimes after a first line). The body text is checked word by word elsewhere."""
    out = []
    lines = lines_of(face)
    phases = [x for x in face if PHASE_RE.match(_clean(x.t).upper().strip())]
    for li, ln in enumerate(lines):
        for i, x in enumerate(ln):
            if not _is_name(x, loose=True): continue
            strict = _is_name(x)
            nxt = ln[i + 1] if i + 1 < len(ln) else None
            if not (x.t.endswith(":") or (nxt and nxt.t == ":")): continue
            parts = [x]
            # first part of a name broken over two lines: bold upper-case spans ending the line above, close to the left
            if li and not (i and _is_name(ln[i - 1])):
                prev = [p for p in lines[li - 1] if p.fx0 >= x.fx0 - 10 and p.fx0 < x.fx0 + 170 and 0 < x.fcy - p.fcy < 14]
                tail = []
                for p in reversed(prev):
                    if _is_name(p) and not p.t.endswith(":"): tail.insert(0, p)
                    else: break
                if tail and tail[-1] is prev[-1]: parts = tail + parts
            name = _clean(" ".join(p.t for p in parts)).strip().rstrip(":").strip()
            # read on in this column: the rest of the line up to the next ability name, then the start of the next line
            right = min([y.fx0 for y in ln[i + 1:] if _is_name(y) and (y.t.endswith(":") or True) and y.fx0 > x.fx1] + [1e9]) - 2
            seq = [y for y in ln[i + 1:] if y.fx0 < right and y.t != ":"]
            if li + 1 < len(lines):
                seq += [y for y in lines[li + 1] if parts[0].fx0 - 80 <= y.fx0 < right and y.t != ":"]
            badge = seq[0] if seq and seq[0].t.upper() in TYPES else None
            if not strict and not badge: continue
            j = seq.index(badge) + 1 if badge else None
            cost = seq[j] if badge and badge.t.upper() != "PASSIVE" and j < len(seq) and COST_RE.match(seq[j].t.upper()) else None
            ph = [p for p in phases if p.fcy <= x.fcy + 1 and p.fx0 <= parts[0].fx0 + 12 and p.fx0 > x.fx0 - 200]
            phase = max(ph, key=lambda p: (p.fcy, p.fx0)).t.split()[0].title() if ph else None
            out.append({"name": re.sub(r"\s+", " ", name), "type": badge.t.title() if badge else None,
                        "cost": re.sub(r"\s+", " ", cost.t) if cost else None, "phase": phase})
    return out


def read_unit_cards(doc):
    """Unit cards: one rules face (with MODELS / SUPPLY) and one art / upgrade face (with COMBAT ROLE:) each."""
    units = []
    for page in doc:
        sps = spans(page)
        rules = _faces(sps, "MODELS / SUPPLY")
        if not rules: continue
        arts = _faces(sps, "COMBAT ROLE:")
        for anchor, face in rules:
            u = {"page": page.number + 1, "stats": {}, "supply": [], "faction_tags": [], "unique": False, "_anchor": anchor}
            big = [s for s in face if s.size >= 11 and re.search(r"[A-Z]{2}", s.t) and not re.fullmatch(r"[\d+/\-]+", s.t)]
            u["name"] = re.sub(r"\s+", " ", " ".join(s.t for s in sorted(big, key=lambda s: (round(s.fcy / 4), s.fx0))))
            for s in face:
                key = STAT_LABELS.get(s.t.upper())
                if key:
                    v = _near(s, [c for c in face if c.size >= 11 and re.fullmatch(r"[\d+/\-–]+|-", c.t.replace(" ", ""))], maxd=30, dx=12)
                    if v: u["stats"][key] = v.t.replace(" ", "")
            for s in face:
                if re.fullmatch(r"\d+-\d+", s.t) and s.size >= 11:
                    v = _near(s, [c for c in face if re.fullmatch(r"\d+", c.t) and c.size < 11], maxd=25, dx=10)
                    u["supply"].append((s.t, int(v.t) if v else None, s.fcx))
            u["supply"] = [(m, v) for m, v, _ in sorted(u["supply"], key=lambda t: t[2])]
            race = next((s for s in face if s.t in RACES), None)
            if race:
                u["race"] = race.t.title()
                chips = [s for s in face if abs(s.fcy - race.fcy) < 3 and abs(s.size - race.size) < 0.6 and s.t.upper() != "UNIQUE"]
                u["faction_tags"] = [s.t for s in sorted(chips, key=lambda s: s.fcx)]
            u["unique"] = any(s.t.upper() == "UNIQUE" for s in face)
            ct = next((s for s in face if s.t.upper() == "COMBAT TAGS:"), None)
            if ct:
                v = _near(ct, [c for c in face if c is not ct and ("," in c.t or c.t.isupper()) and abs(c.size - ct.size) < 0.6], maxd=70, after=True)
                u["combat_tags"] = [t.strip().title() for t in v.t.split(",")] if v else []
            u["weapons"] = read_weapons(face)
            u["abilities"] = read_abilities(face)
            u["text"] = face_text(face)
            # matching art / upgrade face: nearest COMBAT ROLE anchor
            if arts:
                aa, af = min(arts, key=lambda a: dist(a[0], anchor))
                role = _near(aa, [c for c in af if c.t.isupper() and c is not aa and not c.t.endswith(":")], maxd=20, after=True, dx=40)
                u["role"] = role.t.title() if role else None
                sl = next((s for s in af if s.t.upper() == "ARMY SLOT:"), None)
                slot = _near(sl, [c for c in af if c.t.isupper() and not c.t.endswith(":")], maxd=20, after=True, dx=30) if sl else None
                u["slot"] = slot.t.title() if slot else None
                mm = next((s for s in af if re.fullmatch(r"\d+\s*MM", s.t.upper())), None)
                u["base_mm"] = int(re.match(r"\d+", mm.t).group(0)) if mm else ("Flight stand" if any("FLIGHT" in s.t.upper() for s in af) else None)
                u["upgrade_weapons"] = read_weapons(af)
                u["upgrades"] = read_abilities(af)
                u["upgrade_text"] = face_text(af)
                u["_art_anchor"] = aa
                # the unit's name on the art face sits on the edge of its picture
                u["_art_name"] = max([c for c in af if c.size >= 11 and re.search(r"[A-Z]{2}", c.t)], key=lambda c: c.size, default=None)
            units.append(u)
    return units


CARD_KIND_RE = re.compile(r"^(TACTICAL|FACTION|VIRUS|CREEP) CARD$")


def _face_box(sps, first):
    """Spans of the card face whose name starts at span `first` (frame coordinates: the name sits at the face's top left)."""
    return [x for x in sps if x.dir == first.dir and first.fx0 - 22 < x.fcx < first.fx0 + 160 and first.fy0 - 22 < x.fcy < first.fy0 + 235]


def read_cards(doc):
    """Faction / Tactical / Creep / Virus cards. Each card's name is printed large on both faces; the art face is the one
    with the SUPPLY line and the card type, the rules face the one with the abilities."""
    cards = []
    for page in doc:
        sps = spans(page)
        big = [x for x in sps if x.size >= 13 and re.search(r"[A-Z]{3}", x.t) and x.t.upper() == x.t]
        clusters = []
        for x in sorted(big, key=lambda x: (x.dir, x.fcy)):
            for c in clusters:
                if c[-1].dir == x.dir and abs(c[-1].fx0 - x.fx0) < 6 and 0 < x.fcy - c[-1].fcy < 30: c.append(x); break
            else: clusters.append([x])
        by_name = collections.defaultdict(list)
        for c in clusters: by_name[norm(" ".join(x.t for x in c))].append(c)
        for key, cs in by_name.items():
            art = rules = None
            for c in cs:
                box = _face_box(sps, c[0])
                if any(x.t.upper() == "SUPPLY" or x.t.upper().startswith("SUPPLY:") for x in box) and any(CARD_KIND_RE.match(x.t.upper()) for x in box):
                    art = (c, box)
                elif any(x.t.upper() in TYPES for x in box): rules = (c, box)
            if not art: continue
            c, box = art
            kind = next(x for x in box if CARD_KIND_RE.match(x.t.upper()))
            sup = next(x for x in box if x.t.upper() == "SUPPLY" or x.t.upper().startswith("SUPPLY:"))
            sup_txt = " ".join(x.t for x in sorted([x for x in box if abs(x.fcy - sup.fcy) < 3 and x.fx0 >= sup.fx0 - 1], key=lambda x: x.fx0))
            race = next((x for x in box if x.t in RACES), None)
            tags = []
            if race:
                chips = [x for x in box if abs(x.size - race.size) < 0.6 and x.t.upper() == x.t and x.t.upper() != "UNIQUE"
                         and not CARD_KIND_RE.match(x.t.upper()) and not re.match(r"(PE|CP|BM)\s*:", x.t.upper()) and "SUPPLY" not in x.t.upper()
                         and (abs(x.fcy - race.fcy) < 3 or abs(x.fcx - race.fcx) < 25)]
                tags = [race.t] + [x.t for x in sorted(chips, key=lambda x: (x.fcy, x.fx0)) if x is not race]
            card = {"page": page.number + 1, "kind": kind.t.split()[0].title(), "name": " ".join(x.t for x in c),
                    "unique": any(x.t.upper() == "UNIQUE" for x in box), "slots": parse_slots(sup_txt), "slots_text": sup_txt,
                    "race": race.t.title() if race else None, "faction_tags": [t.title() if t in RACES else t for t in tags],
                    "rules_found": bool(rules), "_name": c[0]}
            if rules:
                rb = rules[1]
                val = None
                for x in rb:
                    m = re.fullmatch(r"(PE|CP|BM):\s*(\d+)", x.t.upper())
                    if m: val = [m.group(1), int(m.group(2))]
                card["resource"] = val
                card["abilities"] = read_abilities(rb)
                card["text"] = face_text(rb)
            cards.append(card)
    return cards


def read_scenarios(doc):
    """Mission and Deployment Card names (for spotting new ones). Missions: the name beside GAME LENGTH.
    Deployments: the name on the line of the battlefield size (54x36 / 36x36)."""
    missions, deployments = [], []
    for page in doc:
        sps = spans(page)
        for g in [s for s in sps if s.t.upper().startswith("GAME LENGTH")]:
            n = _near(g, [s for s in sps if s.dir == g.dir and 12.5 <= s.size <= 16 and -45 < s.fcy - g.fcy < 0 and -170 < s.fcx - g.fcx < 0
                          and re.search("[A-Z]{3}", s.t)], maxd=200)
            side = "skirmish" if any(s.t.upper() == "SKIRMISH LEVEL" and s.dir == g.dir and dist(s, g) < 400 for s in sps) and \
                   min([s for s in sps if s.t.upper() in ("SKIRMISH LEVEL", "STANDARD ENGAGEMENT") and s.dir == g.dir], key=lambda s: dist(s, g)).t.upper() == "SKIRMISH LEVEL" else "standard"
            if n: missions.append({"page": page.number + 1, "name": n.t.title(), "side": side})
        for z in [s for s in sps if re.search(r"\d+\s*[×x]\s*36", s.t)]:
            n = _near(z, [s for s in sps if s.dir == z.dir and s.size >= 12 and abs(s.fcy - z.fcy) < 15 and re.search("[A-Z]{3}", s.t)], maxd=260)
            if n: deployments.append({"page": page.number + 1, "name": n.t.title(), "size": re.sub(r"\s", "", z.t).rstrip("˝\""), "_span": n})
    return missions, deployments


def parse_slots(txt):
    out = {}
    for n, k in re.findall(r"(\d+)\s*[×x]\s*([A-Z]+)", (txt or "").upper()):
        out[k.title()] = out.get(k.title(), 0) + int(n)
    return out


def match(name, items, key="name"):
    """Find the data entry for a printed name: exact (letters and digits only), else a close spelling with the same
    "(Parent)" part (Raynor's Raiders / Raynor's Raider), never across parents (Barracks (Reactor) is not Barracks (Proxy))."""
    n = norm(name)
    for x in items:
        if norm(x[key]) == n: return x, "exact"
    paren = lambda s: norm("".join(re.findall(r"\(.*?\)", s)))
    items = [x for x in items if paren(x[key]) == paren(name)]
    if not items: return None, None
    best = max(items, key=lambda x: difflib.SequenceMatcher(None, norm(x[key]), n).ratio())
    r = difflib.SequenceMatcher(None, norm(best[key]), n).ratio()
    return (best, f"close spelling ({r:.2f})") if r >= 0.88 else (None, None)


def frame_rect_to_page(r, d):
    """Inverse of the frame transform for a rectangle (fx0, fy0, fx1, fy1) of text direction d."""
    fx0, fy0, fx1, fy1 = r
    if d == (-1, 0): pts = [(-fx0, -fy0), (-fx1, -fy1)]
    elif d == (0, -1): pts = [(fy0, -fx0), (fy1, -fx1)]
    elif d == (0, 1): pts = [(-fy0, fx0), (-fy1, fx1)]
    else: pts = [(fx0, fy0), (fx1, fy1)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return pymupdf.Rect(min(xs), min(ys), max(xs), max(ys))


UPRIGHT = {(1, 0): 0, (-1, 0): 180, (0, -1): -90, (0, 1): 90}  # PIL rotate() angle that makes text of this direction upright
