"""Tables of the Full Rules, rebuilt as data (transcribed from the printed pages), plus Part 12.10-12.12
with the 09.10.2026 Change Log costs applied. Cell markup: **bold**, newline = line break,
a leading @ok/@no/@chk/@dot/@dash/@red/@blue marks a result the way the book colours it,
[[...]] = the small orange Close Quarters note, ((...)) = small grey note."""
import json

CQ = "[[⚠ Close Quarters exception: if both models are **Within 1”** of the same terrain piece AND **Within 3”** of each other, this rule is bypassed – use standard **LoS** instead.]]"
T = {}
T["los-core"] = {"title": "LoS and Cover Summary Table: Line of Sight – Core Rules", "page": 50,
  "head": ["Rule / case", "Result", "Detail"], "rows": [
  {"group": "Base system (§7.1)"},
  ["**LoS** method", "@dot 2D TOP-DOWN", "Trace a straight line from any part of the attacker’s base to any part of the target’s base, viewed from directly above."],
  ["Measurement", "@dot HORIZONTAL ONLY", "Vertical height never factors into Range or **LoS** checks."],
  ["Trace does **not** pass through Blocking Terrain", "@ok VISIBLE", "No further checks required."],
  ["Trace passes through Blocking Terrain", "@chk CHECK COVER", "Apply Full Cover or Direct Cover rules (§7.1.1). Target may still be Visible."],
  ["Terrain footprint definition", "@dot OUTER EDGE", "Gaps, windows, and doorways inside a terrain piece do block **LoS**."],
  {"group": "Effective Size & Elevation (§7.1.2)"},
  ["Model on **HIGH GROUND**", "@dot MODEL+TERRAIN SIZE", "E.g. Marine (**Size 2**) on **HIGH GROUND** (**Size 4**) = **Effective Size 6**."],
  ["Terrain piece on **HIGH GROUND**", "@dot TERRAIN+TERRAIN SIZE", "The same stacking rule applies to terrain set on elevated surfaces."],
  ["Model at **GROUND LEVEL**", "@dash NO BONUS", "**Effective Size** = model’s own **Size** characteristic only."],
  {"group": "Elevation Dead Zone (§7.1.1)"},
  ["**HIGH GROUND** model traces LoS to the **GROUND LEVEL** model **Within 1”** of the terrain base", "@no LoS BLOCKED", "Applies in both directions. Neither model can see the other."],
  ["Close Quarters override (both **Within 1”** of the same terrain AND Within 3” of each other)", "@ok LoS RESTORED", "Standard **LoS** rules apply. Dead Zone is ignored. Works in both directions."]]}
T["cover-decision"] = {"title": "Cover – Full Decision Table", "page": 51,
  "head": ["Cover type", "Condition", "LoS result", "Reference"], "rows": [
  {"group": "Full Cover"},
  ["Full Cover", "Terrain **Effective Size ≥ Effective Size** of BOTH attacker AND target", "@no LoS BLOCKED", "§7.1.1"],
  {"group": "Direct Cover"},
  ["Direct Cover\n(attacker behind terrain)", "LoS trace passes through terrain, AND attacker is **Within 1”** of that terrain AND terrain **Effective Size ≥** attacker **Effective Size**\n" + CQ, "@no LoS BLOCKED\n((unless Close Quarters))", "§7.1.1"],
  ["Direct Cover\n(target behind terrain)", "LoS trace passes through terrain, AND target is **Within 1”** of that terrain AND terrain **Effective Size ≥** target **Effective Size**\n" + CQ, "@no LoS BLOCKED\n((unless Close Quarters))", "§7.1.1"],
  {"group": "No cover / visible despite terrain"},
  ["Terrain too small", "Full Cover fails, AND neither model is **Within 1”** of terrain (Direct Cover fails)", "@ok VISIBLE", "§7.1.1"],
  ["Multiple small terrain pieces", "Trace passes through several pieces, but no single piece satisfies Full or Direct Cover", "@ok VISIBLE", "§7.1.1"],
  ["Model not **Within 1”** of terrain", "Trace passes through terrain; Direct Cover proximity condition not met for that model", "@ok VISIBLE", "§7.1.1"],
  {"group": "HIGH GROUND Cover – Evade bonus"},
  ["**HIGH GROUND** Cover", "ALL models of defending Unit are **Wholly Within HIGH GROUND** (**Size 3+**), AND at least one attacking model is NOT **Wholly Within HIGH GROUND**", "@chk EVADE ROLL GRANTED", "§7.1.3"],
  ["Attacker is also on **HIGH GROUND**", "All attacking models are **Wholly Within HIGH GROUND**", "@no NO EVADE BONUS", "§7.1.3"]]}
T["cover-flying"] = {"title": "Cover – Full Decision Table (continued)", "page": 52,
  "head": ["Cover type", "Condition", "LoS result", "Reference"], "rows": [
  {"group": "Flying Units"},
  ["Full Cover", "When checking **Line of Sight** to or from a **Flying** model, ignore the Full Cover rule.", "@ok VISIBLE – NO COVER", "§7.1.1"],
  ["Direct Cover target", "**Flying** Units’ **Effective Size** is always higher than the **Effective Size** of any terrain piece on the table.", "@ok VISIBLE – NO COVER", "§7.1.1"],
  ["Direct Cover attacker", "LoS trace passes through terrain, AND target is **Within 1”** of that terrain AND terrain **Effective Size ≥** target **Effective Size**", "@no LoS BLOCKED\n((unless Close Quarters))", "§7.1.1"],
  ["**HIGH GROUND** Cover", "**Flying** Units never benefit from **HIGH GROUND** Cover, regardless of their physical position on the battlefield.", "@no NO EVADE BONUS", "§7.1.3"]],
  "foot": "**IMPORTANT**: Each terrain piece is evaluated independently for Cover. Pieces do not combine **Effective Size** or proximity – one piece must satisfy the full condition on its own. GRASS, unlike other **Size 2** terrain, does not block movement but does block Line of Sight."}
T["blocking-elevation"] = {"title": "Blocking Terrain & Elevation – Quick Reference", "page": 52, "pair": [
  {"head": ["Size", "Blocking?", "Passable?"], "rows": [
    ["**Size 0**", "@no NOT BLOCKING", "@ok PASS FREELY"],
    ["**Size 1**", "@ok BLOCKING", "@ok PASS FREELY"],
    ["**Size 2**", "@ok BLOCKING", "@no CANNOT PASS"],
    ["**Size 2 - GRASS**", "@ok BLOCKING", "@chk PASS (destroyed)"],
    ["**Size 3+**", "@ok BLOCKING", "@no CANNOT PASS"]]},
  {"head": ["Elevation", "How to reach / rule"], "rows": [
    ["**GROUND LEVEL**", "Standing on the battlefield"],
    ["**MID GROUND**", "Horizontal terrain **Size 1–2**"],
    ["**HIGH GROUND**", "Horizontal terrain **Size 3+**"],
    ["Change elevation", "Must use an **ACCESS POINT**"],
    ["**Flying** Units", "Ignore terrain; move point-to-point"]]}]}
T["phases"] = {"title": "", "page": 54, "head": ["Phase", "Name", "Key actions"], "rows": [
  ["1", "The Movement Phase", "Deploy, Move, Disengage, Hold"],
  ["2", "The Assault Phase", "Ranged Attack, Charge, Run, Hold"],
  ["3", "The Combat Phase", "Close Ranks, Close Combat Attack"],
  ["4", "The Scoring & Cleanup Phase", "Control Markers, Score VP, Cleanup"]]}
T["marker-control"] = {"title": "Mission Marker – Calculating Control", "page": 70,
  "head": ["Scenario", "Outcome", "Notes"], "rows": [
  {"group": "How control is decided (§8.9.1)"},
  ["Player A Supply > Player B Supply", "@ok PLAYER A CONTROLS", "Sum **Current Supply Value** of all eligible contesting Units - not model count."],
  ["Player A Supply = Player B Supply", "@chk CONTESTED", "No change of control. Stays with current owner (or neutral if never held)."],
  ["Only one player contests", "@ok THAT PLAYER CONTROLS", "Includes the case where the only contesting Unit is at Supply 0."],
  ["No player contests", "@dot NO CHANGE", "Sticky Control - Marker stays with the current owner until actively reclaimed."],
  {"group": "Sticky Control (§8.9.1)"},
  ["Controlled Marker - owner moves away", "@ok STAYS CONTROLLED", "Control is only lost if the opponent ends a Scoring Phase with a higher Supply total."],
  ["Contested result (tied Supply)", "@chk NO TRANSFER", "Tied Supply never transfers control. Current owner keeps it."],
  ["Once controlled - can it revert to neutral?", "@no NEVER NEUTRAL AGAIN", "Once a player has taken control, the Marker cannot become neutral again."],
  {"group": "Marker affinity (§9.2.1)"},
  ["Markers 1 & 3", "@red RED PLAYER", "Affinity is set after the draft is complete."],
  ["Markers 2 & 4", "@blue BLUE PLAYER", "Affinity is set after the draft is complete."],
  ["Marker 5", "@dash NEUTRAL", "No player affinity."]],
  "foot": "**KEY RULE**: Control is determined by **Current Supply Value**, not the number of models. A single high-Supply Elite Unit outvotes many low-Supply models on the same Marker."}
T["marker-eligibility"] = {"title": "Mission Marker – Contesting Eligibility", "page": 71,
  "head": ["Condition", "Required?", "Detail"], "rows": [
  {"group": "Eligibility to contest – all three must be met (§8.9.1)"},
  ["Unit on the battlefield", "@ok REQUIRED", "Units in **Reserves** cannot contest."],
  ["At least one model **Within 3”** of the Marker has **LoS**, on the same elevation", "@ok REQUIRED", "Measured from base edge. **LoS** and elevation checks are both required."],
  ["**Unit is In Coherency**", "@ok REQUIRED", "**Out of Coherency** Units cannot contest or control any Marker."],
  {"group": "Special states"},
  ["Supply 0 Unit", "@chk CONDITIONAL", "Can control a Marker if no **Enemy** Units contest it. Cannot win a contest."],
  ["**BURROWED** Unit", "@no CANNOT CONTEST", "Overrides standard contesting rules regardless of position. (**BURROWED**)"],
  ["**Out of Coherency** Unit", "@no CANNOT CONTEST", "Ineligible even if models are **Within 3”**."],
  ["**Flying** Unit", "@no CANNOT CONTEST", "Airborne Units do not hold ground. Overrides standard contesting rules regardless of position. (**Flying**)"]]}
T["scales"] = {"title": "", "page": 73, "head": ["Scale", "Mineral limit", "Vespene limit", "Battlefield"], "rows": [
  ["Skirmish", "Up to 1 000", "10% of Minerals", "36” × 36”"],
  ["Standard", "Up to 2 000", "10% of Minerals", "36” × 54”"],
  ["Grand Offensive", "2 001+", "10% of Minerals", "36” × 72”"]]}
T["ability-summary"] = {"title": "Summary Table", "page": 80, "head": ["", "Active ability", "Passive ability", "Reaction ability"], "rowhead": True, "rows": [
  ["When to Use", "Immediately before declaring an action or immediately after one fully resolves", "Always on – no trigger needed", "At the exact moment the specified trigger occurs"],
  ["Requires Activation?", "**Yes** – the Unit must be currently **Activated**", "**No**", "**No**"],
  ["Player Decision?", "**Yes** – a deliberate choice", "**No** – automatic", "**Yes** – must be declared at the trigger"],
  ["Frequency", "Once per Round per Unit per named ability, unless **REPEATABLE**", "Always active – no limit", "Once per Round per Unit per named ability, unless **REPEATABLE**"],
  ["Reactions per Activation", "-", "-", "**One** Reaction per player per Activation"],
  ["Can interrupt an action?", "**No** – only before or after", "Resolves as conditions are met", "**Yes** – fires at the trigger point mid-sequence"],
  ["In Reserves?", "**No**, unless the ability states otherwise", "**No**, unless the ability states otherwise", "**No**, unless the ability states otherwise"],
  ["Effect Duration", "Expires at the **End of the Round** unless stated otherwise", "Permanent while the Unit remains on the battlefield", "Expires at the **End of the Round** unless stated otherwise"],
  ["Simultaneous Triggers", "-", "The controlling player chooses order. The **Active Player** resolves first if both players trigger", "The **Active Player** resolves first"],
  ["Cost", "Pay in full before resolving", "None", "Pay in full before resolving"]]}
T["templates"] = {"title": "", "page": 94, "head": ["", "Blast (BT)", "Flamer (FT)"], "rowhead": True, "rows": [
  ["Alignment", "As much of a template over the target model’s base", "Narrow end flush with the attacker base"],
  ["LoS check", "From the target model’s base to each model", "From the attacker base through the template to each model"],
  ["Hit Roll", "Roll to Hit as normal", "Roll to Hit as normal"],
  ["Surge Die", "No **Surge Die** is rolled", "No **Surge Die** is rolled"],
  ["Surge Result", "Equals affected models in the Main target Unit only", "Equals affected models in the Main target Unit only"],
  ["Spillover", "Resolve each affected Unit as a separate Batch. Do not apply Rate of Attack modifiers or Surge to Spillover attacks", "Resolve each affected Unit as a separate Batch. Do not apply Rate of Attack modifiers or Surge to Spillover attacks"]]}

# ---------- Part 12.10: printed values (pp. 96-106) ----------
F = "▲ FOR"
UNITS = [  # race, name, page, [(models, minerals, supply)], [(upgrade, type, [cost per composition])]
 ("Terran", "Marine", 96, [(6,160,1),(9,210,2)], [("AGG-12","SPECIALIST, "+F+" C-14 Rifle",[10,10]),("Bayonet",F+" Strike",[20,30]),("Combat Shield","-",[20,30]),("Grenades - Frag","-",[10,10]),("Rocket Launcher","SPECIALIST",[40,40]),("Slugthrower","-",[10,20])]),
 ("Terran", "Raynor’s Raiders (Marine)", 96, [(6,230,1)], []),
 ("Terran", "Marauder", 97, [(2,150,1),(4,280,2)], [("Kinetic Foam","-",[20,40]),("Laser Targeting Systems","-",[20,40]),("Veteran of Tarsonis","-",[20,30])]),
 ("Terran", "Medic", 97, [(3,110,1)], [("A-13 Flash Grenade Launcher","-",[20]),("Advanced Medic Facilities","-",[60]),("Stabilizer Medpacks","-",[30])]),
 ("Terran", "Goliath", 98, [(1,190,2)], [("Ares-Class Targeting System","-",[20]),("Haywire Missiles",F+" Hellfire Missiles",[40]),("Scatter Missiles",F+" Hellfire Missiles",[30])]),
 ("Terran", "Jim Raynor", 98, [(1,250,1)], [("C-14 Rifle",F+" Commando Rifle",[0])]),
 ("Zerg", "Zergling", 99, [(12,180,1),(18,220,2)], [("Adrenal Glands","-",[20,20]),("Burrow Ambush","-",[20,30]),("Shredding Claws",F+" Claws",[10,10])]),
 ("Zerg", "Raptor (Zergling)", 99, [(12,240,1),(18,300,2)], [("Adrenal Glands","-",[20,20]),("Burrow Ambush","-",[20,30]),("Shredding Claws",F+" Claws",[10,10])]),
 ("Zerg", "Kerrigan Swarm Raptor (Zergling)", 100, [(6,250,1)], []),
 ("Zerg", "Swarmling (Zergling)", 100, [(18,260,1)], [("Burrow Ambush","-",[20])]),
 ("Zerg", "Roach", 101, [(3,170,1)], [("Burrow Ambush","-",[20]),("Glial Reconstitution","-",[20]),("Hydriodic Bile","-",[10]),("Tunneling Claws","-",[10])]),
 ("Zerg", "Vile (Roach)", 101, [(3,200,1)], [("Burrow Ambush","-",[20]),("Glial Reconstitution","-",[20]),("Hydriodic Bile","-",[10]),("Tunneling Claws","-",[10])]),
 ("Zerg", "Corpser (Roach)", 102, [(3,240,1)], [("Burrow Ambush","-",[20]),("Glial Reconstitution","-",[20]),("Hydriodic Bile","-",[10]),("Tunneling Claws","-",[10])]),
 ("Zerg", "Hydralisk", 102, [(2,140,2),(4,260,3)], [("Ancillary Carapace","-",[20,40]),("Burrow Ambush","-",[20,40]),("Grooved Spines","-",[20,40]),("Lurking","-",[10,20])]),
 ("Zerg", "Queen", 103, [(1,150,1)], [("Creep Speed","-",[10]),("Domineering Presence","-",[10])]),
 ("Zerg", "Kerrigan", 103, [(1,250,1)], []),
 ("Protoss", "Zealot", 104, [(3,160,2)], [("Leg Enhancements","-",[20]),("My Life for Aiur","-",[10]),("We Stand as One","-",[20]),("Zealous Round","-",[10])]),
 ("Protoss", "Praetor Guard (Zealot)", 104, [(3,280,2)], []),
 ("Protoss", "Adept", 105, [(4,150,1)], [("Glaive Strike",F+" Strike",[20]),("Guidance","-",[10]),("Resonating Glaives","-",[20])]),
 ("Protoss", "Sentry", 105, [(2,130,1)], [("Hallucination","-",[30]),("Solid-Field Projectors","-",[20])]),
 ("Protoss", "Stalker", 106, [(1,170,1),(2,270,2)], [("Fury of the Nerazim","-",[20,30]),("Path of Shadows","-",[20,40])]),
 ("Protoss", "Artanis", 106, [(1,250,1)], []),
]
# Change Log 09.10.2026: (unit, upgrade or None) -> new values per composition
CL = {
 ("Marine", None): [170, 220], ("Marauder", None): [160, 290], ("Marauder", "Veteran of Tarsonis"): [20, 40],
 ("Medic", None): [120], ("Medic", "Stabilizer Medpacks"): [20], ("Goliath", None): [180], ("Jim Raynor", None): [280],
 ("Zergling", None): [150, 210], ("Raptor (Zergling)", None): [210, 260], ("Kerrigan Swarm Raptor (Zergling)", None): [230],
 ("Swarmling (Zergling)", None): [210], ("Roach", "Glial Reconstitution"): [10], ("Vile (Roach)", None): [190],
 ("Vile (Roach)", "Glial Reconstitution"): [10], ("Corpser (Roach)", None): [220], ("Corpser (Roach)", "Glial Reconstitution"): [10],
 ("Hydralisk", "Ancillary Carapace"): [20, 30], ("Hydralisk", "Lurking"): [10, 10], ("Hydralisk", "Grooved Spines"): [20, 30],
 ("Queen", None): [140], ("Zealot", None): [170], ("Praetor Guard (Zealot)", None): [260], ("Adept", None): [160],
 ("Sentry", "Solid-Field Projectors"): [10], ("Sentry", "Hallucination"): [20], ("Stalker", None): [160, 270], ("Artanis", None): [270],
}
GAS_PRINTED = {"Terran": [("Barracks",25),("Barracks (Proxy)",40),("Barracks (Tech Lab)",45),("Supply Depot",40),("Factory",35),("Engineering Bay",25),("Armory",30),("Academy",35),("Orbital Command",25),("Dropship",40)],
 "Protoss": [("Gateway",25),("Warp Gate",40),("Gate Chronoboosted",35),("Observer",25),("Nexus",35),("Overcharged Nexus",35),("Power Field",40),("Forge",30),("Warp Prism",35),("Twilight Council",45)],
 "Zerg": [("Spawning Pool",25),("Spawning Pool (Six Pool)",40),("Roach Warren",25),("Hydralisk Den",35),("Evolution Chamber",30),("Hatchery",30),("Lair",35),("Overseer",25),("Overlord",35)],
 "Creep Cards": [("Accelerating Creep",0),("Malignant Creep",10)]}
GAS_CL = {"Barracks": 30, "Barracks (Tech Lab)": 40, "Academy": 40, "Dropship": 35, "Spawning Pool (Six Pool)": 35, "Hydralisk Den": 30, "Evolution Chamber": 25, "Nexus": 40, "Twilight Council": 40}
ARMIES = [  # title, page, units [(name, models, [upgrades], supply, printed cost)], cards [(name, type, printed cost)]
 ("Terran Starter", 108, [("Marine",9,["Combat Shield","Grenades - Frag","Bayonet"],2,280),("Marauder",2,["Laser Targeting Systems"],1,170),("Marauder",2,["Veteran of Tarsonis","Kinetic Foam"],1,190),("Medic",3,["Stabilizer Medpacks"],1,140),("Goliath",1,["Scatter Missiles"],2,220)],
   [("Terran Armed Forces","Faction Card",None),("Barracks","Tactical Card",25),("Factory","Tactical Card",35),("Orbital Command","Tactical Card",25),("Supply Drop","Mission Card",None),("Gather the Resources","Mission Card",None),("Abandoned Camp","Deployment Card",None),("Agria Valley","Deployment Card",None)]),
 ("Terran Founders Edition Starter", 109, [("Marine",6,["AGG-12","Rocket Launcher"],1,210),("Raynor’s Raiders (Marine)",6,[],1,230),("Marauder",2,["Kinetic Foam"],1,170),("Medic",3,["Stabilizer Medpacks"],1,140),("Jim Raynor",1,[],1,250)],
   [("Raynor’s Raiders","Faction Card",None),("Barracks","Tactical Card",25),("Academy","Tactical Card",35),("Orbital Command","Tactical Card",25),("Supply Drop","Mission Card",None),("Divide and Conquer","Mission Card",None),("Agria Valley","Deployment Card",None),("Dirt Side","Deployment Card",None)]),
 ("Zerg Starter", 110, [("Swarmling (Zergling)",18,[],1,260),("Corpser (Roach)",3,["Burrow Ambush","Tunneling Claws","Hydriodic Bile"],1,280),("Hydralisk",4,["Ancillary Carapace"],3,300),("Queen",1,["Creep Speed"],1,160)],
   [("Zerg Swarm","Faction Card",None),("Accelerating Creep","Creep Card",0),("Evolution Chamber","Tactical Card",30),("Overseer","Tactical Card",25),("Hydralisk Den","Tactical Card",35),("Supply Drop","Mission Card",None),("Gather the Resources","Mission Card",None),("Abandoned Camp","Deployment Card",None),("Dirt Side","Deployment Card",None)]),
 ("Zerg Founders Edition Starter", 111, [("Zergling",12,[],1,180),("Kerrigan Swarm Raptor (Zergling)",6,[],1,250),("Roach",3,[],1,170),("Queen",1,[],1,150),("Kerrigan",1,[],1,250)],
   [("Kerrigan’s Swarm","Faction Card",None),("Malignant Creep","Creep Card",10),("Evolution Chamber","Tactical Card",30),("Overseer","Tactical Card",25),("Spawning Pool","Tactical Card",25),("Frontlines","Mission Card",None),("Hold Position","Mission Card",None),("Frontier","Deployment Card",None),("Char Plains","Deployment Card",None)]),
 ("Protoss Starter", 112, [("Zealot",3,["My Life for Aiur","Leg Enhancements","We Stand as One"],2,210),("Adept",4,["Resonating Glaives","Glaive Strike"],1,190),("Sentry",2,["Solid-Field Projectors","Hallucination"],1,180),("Stalker",1,["Path of Shadows","Fury of the Nerazim"],1,210),("Stalker",1,["Path of Shadows","Fury of the Nerazim"],1,210)],
   [("Daelaam","Faction Card",None),("Forge","Tactical Card",30),("Twilight Council","Tactical Card",45),("Observer","Tactical Card",25),("Hold Position","Mission Card",None),("Gather the Resources","Mission Card",None),("Abandoned Camp","Deployment Card",None),("Frontier","Deployment Card",None)]),
 ("Protoss Founders Edition Starter", 113, [("Zealot",3,["My Life for Aiur"],2,170),("Praetor Guard (Zealot)",3,[],2,280),("Adept",4,["Glaive Strike"],1,170),("Sentry",2,[],1,130),("Artanis",1,[],1,250)],
   [("Khalai","Faction Card",None),("Gateway","Tactical Card",25),("Warp Prism","Tactical Card",35),("Observer","Tactical Card",25),("Frontlines","Mission Card",None),("Divide and Conquer","Mission Card",None),("Frontier","Deployment Card",None),("Char Plains","Deployment Card",None)]),
]

def val(new, old):
    return old if new == old else {"v": new, "was": old}

def build(appdata):
    U = {u[1]: u for u in UNITS}
    out = {"units": [], "gas": {}, "armies": []}
    for race, name, page, comps, ups in UNITS:
        cn = CL.get((name, None))
        rc = []
        for k, (m, cost, sup) in enumerate(comps):
            rc.append([m, val(cn[k], cost) if cn else cost, sup])
        ru = []
        for un, ty, costs in ups:
            cu = CL.get((name, un))
            ru.append([un, ty, [val(cu[k], c) if cu else c for k, c in enumerate(costs)]])
        out["units"].append({"race": race, "name": name, "page": page, "comps": rc, "ups": ru})
    for side, lst in GAS_PRINTED.items():
        out["gas"][side] = [[n, val(GAS_CL[n], g) if n in GAS_CL else g] for n, g in lst]
    def cur(name, models, ups):
        race, _, _, comps, uplist = U[name]
        k = [c[0] for c in comps].index(models)
        base = (CL.get((name, None)) or [c[1] for c in comps])[k]
        tot = base
        for un in ups:
            u = [x for x in uplist if x[0] == un][0]
            tot += (CL.get((name, un)) or u[2])[k]
        return tot
    def printed(name, models, ups):
        race, _, _, comps, uplist = U[name]
        k = [c[0] for c in comps].index(models)
        return comps[k][1] + sum([x for x in uplist if x[0] == un][0][2][k] for un in ups)
    for title, page, units, cards in ARMIES:
        ru = []
        for n, m, ups, sup, pc in units:
            assert printed(n, m, ups) == pc, (title, n, printed(n, m, ups), pc)
            ru.append([n, m, ", ".join(ups) or "-", sup, val(cur(n, m, ups), pc)])
        rc = [[n, ty, "-" if c is None else (val(GAS_CL[n], c) if n in GAS_CL else c)] for n, ty, c in cards]
        out["armies"].append({"title": title, "page": page, "units": ru, "cards": rc})
    # cross-check the changed costs against the app's own (official) cost data
    A = {u["name"].replace("'", "’"): u for u in appdata["units"]}
    problems = []
    for race, name, page, comps, ups in UNITS:
        a = A.get(name) or A.get({"Raynor’s Raiders (Marine)": "Raynor’s Raider (Marine)"}.get(name, ""))
        if not a: problems.append("no app unit " + name); continue
        cn = CL.get((name, None)) or [c[1] for c in comps]
        app = [c["minerals"] for c in a["compositions"] if c["models"] in [x[0] for x in comps]]
        if app != cn: problems.append(f"{name}: book+changelog {cn} vs app {app}")
        for un, ty, costs in ups:
            au = [x for x in a.get("upgrades", []) if x["name"].lower() == un.lower()]
            if not au: problems.append(f"{name}: no app upgrade {un}"); continue
            exp = CL.get((name, un)) or costs
            got = au[0].get("cost_by_composition")
            idx = [i for i, c in enumerate(a["compositions"]) if c["models"] in [x[0] for x in comps]]
            got = [got[i] for i in idx] if got else got
            if got != exp: problems.append(f"{name} / {un}: book+changelog {exp} vs app {got}")
    C = {c["name"].replace("'", "’"): c for c in appdata["cards"]}
    for side, lst in GAS_PRINTED.items():
        for n, g in lst:
            exp = GAS_CL.get(n, g); got = C.get(n, {}).get("gas_cost")
            if got != exp: problems.append(f"gas {n}: book+changelog {exp} vs app {got}")
    return out, problems

if __name__ == "__main__":
    app = json.load(open("/home/claude/sc_data/starcraft_tmg_data.json"))
    pts, problems = build(app)
    print("\n".join(problems) or "all Change Log values match the app's cost data")
    json.dump({"tables": T, "points": pts}, open("tables.json", "w"), ensure_ascii=False, indent=1)
