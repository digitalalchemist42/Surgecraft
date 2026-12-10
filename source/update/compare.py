"""Compare Archon's PDFs (cost table and/or card sheets) with the built SurgeCraft data and write a change report.

    python3 -I compare.py PDF [PDF ...] [--data starcraft_tmg_data.json] [--out DIR]

Finds out by itself which PDF is the cost table and which are card sheets. Writes to DIR (default
/home/claude/update_report):
  report.md    what differs, what is new, what could not be read; read this first
  parsed.json  everything read from the PDFs (new units and cards are transcribed here, ready to copy)
  stats.png    every unit's stat line and Supply brackets cut from the rules face, for checking by eye
Nothing in the data or the app is changed. Unit data must match the printed cards exactly, so every difference is
for a person to confirm (some are known typo corrections listed in the unit's "corrections")."""
import sys, os, re, json, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf
import pdfread as R

ap = argparse.ArgumentParser()
ap.add_argument("pdfs", nargs="+")
ap.add_argument("--data", default="/home/claude/sc_data/starcraft_tmg_data.json")
ap.add_argument("--out", default="/home/claude/update_report")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
D = json.load(open(a.data, encoding="utf-8"))
UNITS, CARDS = D["units"], D["cards"]
rep = collections.defaultdict(list)   # section -> lines
parsed = {"costs": None, "units": [], "cards": [], "missions": [], "deployments": [], "files": {}}


match = R.match


def known(x, *vals):
    """A difference is a known correction when the unit's corrections note quotes the printed value."""
    c = " ".join(x.get("corrections") or []).upper()
    return any(v and str(v).upper() in c for v in vals)


def diff(sec, label, have, printed, x=None):
    if have != printed:
        tag = " (listed as a correction)" if x is not None and known(x, printed if not isinstance(printed, list) else None) else ""
        rep[sec].append(f"- **{label}**: data `{have}` → printed `{printed}`{tag}")


BOILER = set(R.words("blizzard entertainment inc tm archon v december fold here unit cards faction keyword dmg s dice surge type "
                     "hit roa target rng name combat phase assault movement any upgrade close ranged role army slot mm models "
                     "supply shield speed armour evade points size tags tactical card scenario mission deployment unique for"))


def wordcheck(sec, label, stored, printed, extra_ok="", corrections=(), body=None):
    st, pr = collections.Counter(R.words(stored)), collections.Counter(R.words(printed))
    fixed = set(R.words(" ".join(corrections)))  # typo corrections already recorded: both spellings are expected
    miss = {k: v for k, v in (st - pr).items() if k not in fixed}
    extra = {k: v for k, v in ((pr - st) - collections.Counter(R.words(extra_ok))).items() if k not in BOILER and k not in fixed and not k.isdigit() and len(k) > 1}
    if miss or extra:
        rep[sec].append(f"- **{label} wording**: in data, not printed: `{miss}`; printed, not in data: `{extra}`")
    # capitalisation ("This unit" against a printed "This Unit"); names printed in capitals are not compared
    tok = lambda t: collections.Counter(re.findall(r"[A-Za-z][A-Za-z0-9']*", t))
    cs, cp = tok(body if body is not None else stored), tok(printed)
    low = lambda C, w: sum(n for k, n in C.items() if k.lower() == w.lower() and not k.isupper())
    # only words that occur as often in both, so text printed outside the abilities (titles, labels) cannot cause it
    case = sorted({(w, v) for w in (cs - cp) for v in cp if v.lower() == w.lower() and v != w and not v.isupper() and not w.isupper()
                   and w.lower() not in fixed and low(cs, w) == low(cp, w)})
    if case: rep[sec].append(f"- **{label} capitalisation**: " + ", ".join(f"data `{w}` / printed `{v}`" for w, v in case))


def ab_text(lst): return " ".join(" ".join([x["name"], x.get("text") or "", x.get("type") or "", x.get("cost") or ""]) for x in lst if x.get("kind", "ability") == "ability")


def wp_text(lst):
    return " ".join(" ".join([w["name"], *(w.get(k) or "" for k in ("rng", "target", "roa", "hit", "surge_type", "s_dice", "dmg")), *w.get("keywords", []),
                              ("FOR " + w["replaces"]) if w.get("replaces") else ""]) for w in lst if w.get("kind") == "weapon" or "rng" in w)


def cmp_weapons(sec, x, have, printed, what):
    hv = {R.norm(w["name"]): w for w in have}
    pv = {R.norm(w["name"]): w for w in printed}
    for k in sorted(set(hv) | set(pv)):
        if k not in pv: rep[sec].append(f"- **{what} {hv[k]['name']}**: in data, not found on the card"); continue
        if k not in hv: rep[sec].append(f"- **{what} {pv[k]['name']}**: printed, not in data: `{pv[k]}`"); continue
        h, p = hv[k], pv[k]
        for f in ("rng", "target", "roa", "hit", "surge_type", "s_dice", "dmg"):
            diff(sec, f"{what} {h['name']} {f}", str(h[f]), p[f], x)
        hk = [R.norm(k) for k in h["keywords"]]; pk = [R.norm(k) for k in p["keywords"]]
        if sorted(hk) != sorted(pk) and not known(x, *p["keywords"]):
            rep[sec].append(f"- **{what} {h['name']} keywords**: data `{h['keywords']}` → printed `{p['keywords']}`")
        if (h.get("replaces") or None) and p["replaces"] and R.norm(h["replaces"]) != R.norm(p["replaces"]) and not known(x, p["replaces"]):
            rep[sec].append(f"- **{what} {h['name']} replaces**: data `{h['replaces']}` → printed `{p['replaces']}`")


def cmp_abilities(sec, x, have, printed, what):
    hv = {R.norm(h["name"]): h for h in have}
    pv = {R.norm(p["name"]): p for p in printed}
    for k in sorted(set(hv) | set(pv)):
        if k not in pv:
            # a name corrected for a typo is still found if the correction quotes the printed spelling
            if not known(x, hv[k]["name"]): rep[sec].append(f"- **{what} {hv[k]['name']}**: in data, not found on the card")
            continue
        if k not in hv:
            if not known(x, pv[k]["name"]): rep[sec].append(f"- **{what} {pv[k]['name']}**: printed, not in data (type {pv[k]['type']}, cost {pv[k]['cost']}, phase {pv[k]['phase']})")
            continue
        h, p = hv[k], pv[k]
        diff(sec, f"{what} {h['name']} type", h.get("type"), p["type"])
        if h.get("cost") is not None or p["cost"] is not None: diff(sec, f"{what} {h['name']} cost", h.get("cost"), p["cost"])
        if p["phase"]: diff(sec, f"{what} {h['name']} phase", h.get("phase"), p["phase"])


# ---------------------------------------------------------------- read the PDFs
for f in a.pdfs:
    doc = pymupdf.open(f)
    kind = R.kind_of(doc)
    parsed["files"][os.path.basename(f)] = kind
    if kind == "costs":
        parsed["costs"] = R.read_costs(doc)
        continue
    us = R.read_unit_cards(doc); cs = R.read_cards(doc); ms, ds = R.read_scenarios(doc)
    for u in us: u["file"] = os.path.basename(f)
    for c in cs: c["file"] = os.path.basename(f)
    parsed["units"] += us; parsed["cards"] += cs; parsed["missions"] += ms; parsed["deployments"] += ds

# the same card printed on two sheets (a reprint in another faction's file): compare once, but say if the copies differ
def dedupe(items, keyf):
    out = {}
    for it in items:
        k = R.norm(it["name"])
        if k in out and keyf(out[k]) != keyf(it): rep["Copies that differ between sheets"].append(f"- {it['name']}: {out[k]['file']} p{out[k]['page']} vs {it['file']} p{it['page']}")
        out.setdefault(k, it)
    return list(out.values())


clean = lambda d: {k: v for k, v in d.items() if not k.startswith("_") and k not in ("text", "upgrade_text")}
parsed["units"] = dedupe(parsed["units"], lambda u: json.dumps({k: v for k, v in clean(u).items() if k not in ("page", "file")}, sort_keys=True, default=str))
parsed["cards"] = dedupe(parsed["cards"], lambda c: (c["slots"], c["unique"], c["faction_tags"], c.get("resource")))

# ---------------------------------------------------------------- cost table
c = parsed["costs"]
if c:
    S = f"Cost table ({c['date']})"
    rep[S]
    fieldable = [u for u in UNITS if not u["summoned"]]
    seen = set()
    for head, t in c["units"].items():
        u, how = match(head, fieldable)
        if not u: rep[S].append(f"- **New in the table: {head}** `{t}`"); continue
        seen.add(u["id"])
        if how != "exact": rep[S].append(f"- {head} matched to {u['name']} by {how}")
        have = [(x["models"], x["minerals"], x["supply"]) for x in u["compositions"]]
        diff(S, f"{u['name']} compositions (models, minerals, supply)", have, [tuple(x) for x in t["compositions"]])
        hu = {R.norm(x["name"]): x for x in u["upgrades"]}
        for n, (typ, costs) in t["upgrades"].items():
            x = hu.pop(R.norm(n), None)
            if not x: rep[S].append(f"- **{u['name']} upgrade {n}** in the table, not on the unit (`{typ}`, {costs})"); continue
            diff(S, f"{u['name']} upgrade {x['name']} cost", x.get("cost_by_composition"), costs)
        for x in hu.values(): rep[S].append(f"- **{u['name']} upgrade {x['name']}** on the unit, not in the table")
    for u in fieldable:
        if u["id"] not in seen: rep[S].append(f"- {u['name']} is not in the table")
    nonf = [x for x in CARDS if x["kind"] != "Faction"]
    seen = set()
    for n, g in c["gas"].items():
        x, how = match(n, nonf)
        if not x: rep[S].append(f"- **New card in the table: {n}**, {g} gas"); continue
        seen.add(x["id"])
        diff(S, f"{x['name']} gas", x.get("gas_cost"), g)
    for x in nonf:
        if x["id"] not in seen: rep[S].append(f"- {x['name']} is not in the table")
    for p, v, kind in c["flags"]: rep[S].append(f"- Marked as a point {kind} on p{p}: {v}")

# ---------------------------------------------------------------- unit cards
for p in parsed["units"]:
    u, how = match(p["name"], UNITS)
    if not u:
        rep["New units (full reading in parsed.json)"].append(f"- **{p['name']}** ({p['file']} p{p['page']}): {p.get('race')}, {p.get('slot')}, {p.get('role')}, {p.get('base_mm')} mm, stats {p['stats']}, supply {p['supply']}")
        continue
    S = f"Unit: {u['name']} ({p['file']} p{p['page']})"
    rep[S]
    if how != "exact": rep[S].append(f"- matched by {how} (printed `{p['name']}`)")
    hs = {k: str(v) for k, v in u["stats"].items()}
    diff(S, "stats", hs, p["stats"], u)
    diff(S, "Supply Profile", [(x["models"], x["supply"]) for x in u["supply_profile"]], p["supply"])
    if p.get("faction_tags"): diff(S, "faction tags", [R.norm(t) for t in u["faction_tags"]], [R.norm(t) for t in p["faction_tags"]])
    diff(S, "UNIQUE", bool(u["unique"]), p["unique"])
    if "combat_tags" in p: diff(S, "combat tags", [R.norm(t) for t in u["combat_tags"]], [R.norm(t) for t in p["combat_tags"]])
    if "role" in p:
        diff(S, "combat role", u["combat_role"], p["role"])
        if not u["summoned"] or p["slot"]: diff(S, "army slot", u["army_slot"], p["slot"])
        diff(S, "base", u["base_mm"], p["base_mm"])
    cmp_weapons(S, u, u["weapons"], p["weapons"], "weapon")
    cmp_abilities(S, u, u["abilities"], p["abilities"], "ability")
    up_ab = [x for x in u["upgrades"] if x.get("kind") == "ability"]
    up_wp = [x for x in u["upgrades"] if x.get("kind") == "weapon"]
    if "upgrades" in p:
        cmp_abilities(S, u, up_ab, p["upgrades"], "upgrade")
        cmp_weapons(S, u, up_wp, p["upgrade_weapons"], "upgrade weapon")
    # wording: both faces together against everything stored for the unit (an ability printed on the upgrade side but
    # stored as built-in, by an owner decision, is then reported once, by name, not as two walls of words)
    wordcheck(S, "card", ab_text(u["abilities"]) + " " + wp_text(u["weapons"]) + " " + ab_text(up_ab) + " " + wp_text(up_wp),
              p["text"] + " " + p.get("upgrade_text", ""),
              " ".join([u["name"]] * 3 + u["combat_tags"] + u["faction_tags"] * 2 + [u.get("combat_role") or "", u.get("army_slot") or "",
                        f"{u['base_mm']}mm" if isinstance(u.get("base_mm"), int) else str(u.get("base_mm") or ""), u["race"]]), u.get("corrections") or [],
              " ".join((x.get("text") or "") for x in u["abilities"] + up_ab))
    if "upgrades" in p:
        for h in u["abilities"]:
            if R.norm(h["name"]) in {R.norm(x["name"]) for x in p["upgrades"]}:
                rep[S] = [l for l in rep[S] if not l.lower().startswith(f"- **ability {h['name']}**".lower()) and not l.lower().startswith(f"- **upgrade {h['name']}**".lower())]
                rep[S].append(f"- **{h['name']}** is printed on the UPGRADE side but stored as a built-in ability (check DATA_NOTES for an owner decision)")

# ---------------------------------------------------------------- Faction / Tactical / Creep / Virus cards
for p in parsed["cards"]:
    x, how = match(p["name"], CARDS)
    if not x:
        rep["New cards (full reading in parsed.json)"].append(f"- **{p['name']}** ({p['file']} p{p['page']}): {p['kind']} card, {p['race']}, tags {p['faction_tags']}, "
                                                           f"{'UNIQUE, ' if p['unique'] else ''}slots {p['slots_text']!r}, resource {p.get('resource')}, "
                                                           f"abilities {[(b['name'], b['type'], b['phase']) for b in p.get('abilities', [])]}")
        continue
    S = f"Card: {x['name']} ({p['file']} p{p['page']})"
    rep[S]
    diff(S, "card type", x["kind"], p["kind"])
    diff(S, "UNIQUE", bool(x["unique"]), p["unique"])
    diff(S, "slots", x["slots"], p["slots"])
    diff(S, "faction tags", [R.norm(t) for t in x["faction_tags"]], [R.norm(t) for t in p["faction_tags"]])
    if p.get("rules_found"):
        r = p.get("resource")
        diff(S, "resource", [x["resource"]["type"], x["resource"]["value"]] if x["resource"]["value"] is not None else None, r)
        cmp_abilities(S, x, [dict(b, cost=None) for b in x["abilities"]], [dict(b, cost=None) for b in p["abilities"]], "ability")
        wordcheck(S, "rules side", " ".join(b["name"] + " " + b["text"] + " " + b["type"] for b in x["abilities"]), p["text"],
                  " ".join([x["name"], x["resource"]["type"]] + x["faction_tags"]), x.get("corrections") or [],
                  " ".join(b["text"] for b in x["abilities"]))
    else:
        rep[S].append("- rules side not found on the sheet")

# ---------------------------------------------------------------- scenario cards
mnames = {R.norm(m["name"]) for m in D["missions"]}
for m in parsed["missions"]:
    line = f"- {m['name']} ({m['side']} side)"
    if R.norm(m["name"]) not in mnames and line not in rep["New Mission Cards"]: rep["New Mission Cards"].append(line)
dnames = {R.norm(d[s]) for d in D["deployments"] for s in ("standard", "skirmish")}
for d in parsed["deployments"]:
    line = f"- {d['name']} ({d['size']})"
    if R.norm(d["name"]) not in dnames and line not in rep["New Deployment Cards"]: rep["New Deployment Cards"].append(line)

# ---------------------------------------------------------------- stat strips for checking by eye
try:
    from PIL import Image, ImageDraw
    strips = []
    for p in parsed["units"]:
        an = p["_anchor"]; page = an.page
        face = [s for s in R.spans(page) if s.dir == an.dir and s.size >= 11 and abs(s.fcy - an.fcy) < 40]
        if not face: continue
        r = pymupdf.Rect(min(s.x0 for s in face), min(s.y0 for s in face), max(s.x1 for s in face), max(s.y1 for s in face)) + (-6, -8, 6, 8)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2.5, 2.5), clip=r, alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        im = im.rotate({(1, 0): 0, (-1, 0): 180, (0, -1): -90, (0, 1): 90}[an.dir], expand=True)
        strips.append((f"{p['name']} ({p['file']} p{p['page']})", im))
    if strips:
        W = max(im.width for _, im in strips); H = sum(im.height + 18 for _, im in strips)
        out = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(out); y = 0
        for t, im in strips:
            dr.text((4, y + 3), t, fill="red"); y += 18; out.paste(im, (0, y)); y += im.height
        out.save(os.path.join(a.out, "stats.png"))
except Exception as e:  # the report is still useful without the picture
    rep["Notes"].append(f"- stats.png not made: {e}")

# ---------------------------------------------------------------- write
json.dump(parsed, open(os.path.join(a.out, "parsed.json"), "w"), indent=1, ensure_ascii=False,
          default=lambda o: None if isinstance(o, R.Span) else str(o))
with open(os.path.join(a.out, "report.md"), "w") as fh:
    fh.write("# Update report\n\nFiles: " + ", ".join(f"{k} ({v})" for k, v in parsed["files"].items()) + "\n\n")
    fh.write(f"Read: {len(parsed['units'])} unit cards, {len(parsed['cards'])} Faction/Tactical/Creep/Virus cards, "
             f"{len(parsed['missions'])} mission sides, {len(parsed['deployments'])} deployment sides"
             + (f", cost table with {len(c['units'])} units and {len(c['gas'])} gas costs" if c else "") + ".\n\n")
    changed = {k: v for k, v in rep.items() if v}
    same = [k for k, v in rep.items() if not v]
    if not changed: fh.write("**No differences.**\n\n")
    for k, v in changed.items(): fh.write(f"## {k}\n" + "\n".join(v) + "\n\n")
    if same: fh.write("## Matching the data exactly\n" + "\n".join(f"- {k}" for k in same) + "\n")
print(open(os.path.join(a.out, "report.md")).read())
