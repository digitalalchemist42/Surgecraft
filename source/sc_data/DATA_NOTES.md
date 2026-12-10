# StarCraft TMG — Verified Card Dataset Notes

Source of truth for the roster app: `starcraft_tmg_data.json` (built from visual transcription of every card, cross-checked against the PDF text layer and the Units and Upgrade Points table dated 24.11.2026).

## Contents (all official, after the v1.10.26 card sheets, 2026-12-10)
- 57 unit entries: 45 fieldable, 12 summoned (Point Defense Drone, Pylon, Omega Worm, Roachling, Auto-Turret, Holo Decoy, Sabotage Drone, Scarab, Solarite Scarab, Phasing Scarab, Tal'darim Pylon, Infested Missile Turret)
- 59 cards: 12 Faction, 41 Tactical, 3 Creep, 3 Virus
- 8 Mission Cards (each with Standard + Skirmish side), 8 Deployment Cards (Standard 54x36 side + Skirmish 36x36 side)
- PREVIEW entries: none. `PREVIEW_OK` in `build.py` is empty, so the build fails if any entry is marked provisional.

## v1.10.26 official card sheets and the 24.11.2026 cost table (2026-12-10)
Sources (owner-supplied): `Protoss_Faction_4.pdf`, `StarCraft-Zerg-P2P-W4-Card-Sheets-A4_EN.pdf`, `StarCraft-Terran-P2P-W4-Card-Sheets-A4_EN.pdf` (all "December 2026, v.1.0", cards v1.10.26) and `StarCraft-TMG-Cost-Table-11.2026_EN.pdf` ("Units and Upgrade Points", 24.11.2026). **Owner decision (10 Dec 2026): these supersede starcraft-builder.com.** Every v1.10.26 entry lost PREVIEW and its `cost_source`; the roster's PREVIEW warnings no longer fire.

**Checks performed:** every stat line and Supply bracket read from the rendered card pages (12 units, all match); every weapon row read from the text layer (all match); every ability, weapon and upgrade compared word for word with the text layer in both directions (only differences: the typo corrections already listed below, and the Firebat casing below); every cell of the cost table transcribed (`source/upd1210/costs1124.py`) and compared programmatically with the built data, after the build: 0 mismatches. No cell of the cost table is marked green or red (the legend is printed, nothing uses it).

**Cost table changes:** Infested Marine **Wild Mutation 10 → 0**. New: **Barracks (Reactor) 35 gas**. Every other value, including every one taken from starcraft-builder.com on 28 and 30 Nov, matches the table.

**Card changes (printed values replace earlier assumptions or site values):**
- **Phasing Scarab** base 32 mm → **50 mm** (the site's 32 mm was wrong).
- **Tal'darim Pylon** combat role Damage Dealer → **Tactician** (80 mm confirmed).
- **Infested Missile Turret** role and base were unknown: **Tactician, 80 mm**.
- **Firebat Stimpack**: "This **Unit** suffers… This **Unit** gains…" (the photograph had been read as lower case).
- **Virus Cards** (Healing Pathogen, Weighted Pustule, Hungering Infestation): card type **Virus Card** now printed (the assumption is confirmed); **UNIQUE**; tags **Zerg + Stukov's Forces**; Supply "-".
- **Infested Command Center**: tags **Zerg + Stukov's Forces**, so only Stukov's Forces can take it (owner decision: as printed).
- New card **Barracks (Reactor)**: Terran Tactical Card, UNIQUE, tag Terran, Supply 3× Core, CP 1. Go! Go! Go! (Movement, Active), Terran Charge (Assault, Reaction).

**Confirmed as stored:** army slots, roles and bases of Alarak (Hero, Damage Dealer, 40 mm), Slayer (Elite, Damage Dealer, 80 mm), Reaver, Infested Trooper (Elite, Damage Dealer, 40 mm), Infested Marine (Core), Firebat (Core), Scarab and Solarite Scarab (50 mm), Stukov (Hero, Tactician, 40 mm); no upgrades on Alarak, Slayer or Infested Trooper; Scarab Combat Tags Psionic, Ground; Stukov's Forces Faction Card (UNIQUE, Zerg + Stukov's Forces, 4 Core / 2 Elite / 1 Hero, BM 1); Infested Barracks (1 Core, not Unique), Hive (UNIQUE, 1 Elite + 1 Core); Tal'darim (no PE printed on either side); Robotics Support Bay (UNIQUE, 2 Elite, PE 1, tag Protoss).

**Owner decision — Stukov (10 Dec 2026):** Plague Warden and Bio-Kill Switch are printed on the UPGRADE side, but the 24.11.2026 table lists no upgrades for Stukov. Kept as built-in abilities (always available, no cost), as for Zagara's Broodmother.

**New scenario cards:**
- Mission **Media Blitz** (v1.10.26): Standard 6 Supply, +2/Round, 5 Rounds, ends at a 10 VP lead; Skirmish 3, +1, 5, 8. All Mission Markers Activated. End of Round 2 & 3: 1 VP per Controlled Marker of your colour, 2 per Opponent's colour, 3 per Neutral; End of Round 4 & 5: 1 per Opponent's colour, 2 per Neutral (own colour nothing). Typo normalized: "Gain 1 VPs" → "Gain 1 VP". The Battle tab suggests these VP from Marker control and the colours of Part 9.2 Step 4 (owner decision); own-colour Markers in Rounds 4 and 5 are listed with no VP.
- Deployment **The Long March for Aiur** (Standard; the card also prints "Created by Dark Swarm") / **Blood Bath** (Skirmish). The card prints v1.09.26 although it ships with the December 2026 sheets. Map images cut from Protoss Faction 4 p.12; geometry not transcribed (same as the other deployments).

**Art (owner decision: replace the photograph crops):** `source/upd1210/extract_1210.py`. Unit portraits for all 12 units from the card sheets' art faces; card art for Tal'darim, Robotics Support Bay, Stukov's Forces, the three Virus Cards, Infested Barracks, Infested Command Center, Hive and Barracks (Reactor); miniature cut-outs for Firebat, Stukov, Infested Marine, Infested Trooper, Alarak, Slayer and Reaver from the 24.11.2026 cost table (about 120 px in the PDF, smaller than the earlier photograph crops); The Long March for Aiur / Blood Bath maps. Summoned units still have no miniature (the app shows their portrait).

## Terrain maps (2026-11-16)
Source: Full Rules, Map Layouts (printed pages 115-124), and Part 9.3 Battlefield Setup. Extracted by `source/terrain/extract_terrain.py` into `terrain.json` and `img/terrain/`.
- Terrain Key (p. 115): 14 piece types.
- 6 Standard maps (pp. 116-121, 36" x 54") and 3 Skirmish maps (pp. 122-124, 36" x 36"). Part 9.3: roll D6 for Standard, D3 for Skirmish.
- Each map's "Assembly requires" list is parsed from the page text: Standard maps use 30 pieces (maps 5 and 6: 32, with 2 Lost Temple Ramps); Skirmish maps 15 (map 3: 16, with 1 ramp).
- **Assumption:** the rulebook does not print map numbers. Maps are numbered in the order the pages appear, so a roll of 1 is the first Standard (or Skirmish) map printed.
- Images are the printed maps cropped at 150 dpi (the placed image is larger than the part that shows on the page, so the crop keeps only the visible map). Piece positions are not transcribed as data.
- The Battlefield Setup order in the app is a short restatement of Part 9.3, not the printed wording. The Terrain Density Guidelines are not in the app (owner chose maps, roll and setup steps only).

## History: v1.10.26 cards from photographs (2026-11-15 to 2026-11-30) — superseded on 2026-12-10 by the section above
Kept as a record of what was assumed before the official sheets. Where it disagrees with the section above, the section above is current.

Source: the owner's photographs of printed v1.10.26 cards. Archon has published no card sheets and no cost table for these (downloads page checked 15 Nov 2026: cost table still 10.2026). Every entry is `provisional` (shown as PREVIEW) in `cards_1010.py`.

**Owner decision (15 Nov 2026):** usable in the builder at **0 Minerals / 0 Gas** until a cost table lists them; a roster holding any of them gets a warning. Superseded: the Stukov's Forces set has used starcraft-builder.com costs since 28 Nov 2026 and the rest of the set since 30 Nov 2026 (both below), so no entry is at 0 any more. The 0-cost warning is still in the roster check for any future PREVIEW entry without a `cost_source`.

**Added (12 units, 9 cards):** Firebat; Reaver, Scarab, Solarite Scarab, Phasing Scarab (summoned); Alarak; Slayer (Stalker); Tal'darim Pylon (summoned); Infested Marine; Infested Trooper (Infested Marine); Stukov; Infested Missile Turret (summoned). Cards: Tal'darim and Stukov's Forces (Faction), Robotics Support Bay, Infested Command Center, Infested Barracks, Hive (Tactical), Weighted Pustule, Hungering Infestation, Healing Pathogen (Virus).

**Zealot and High Templar v1.10.26 reprints** (both sides photographed): identical to the stored cards; no change.

**17 Nov 2026 photographs** (sharp; fronts of Infested Marine, Infested Trooper, Stukov, Infested Missile Turret; upgrade sides of Infested Marine and Stukov; the Stukov's Forces rules side):
- **Infested Marine Supply corrected:** 1-3 models = Supply 1, 4-6 = Supply 2 (the 15 Nov low-resolution reading of 0 / 1 was an assumption and was wrong). Compositions now 3 (Supply 1) and 6 (Supply 2).
- Confirmed as transcribed: Infested Trooper Bayonet Hit 5+; Infested Missile Turret Detection Within 8" (other cards print 6"; reproduced as printed) and Firefly Missiles RoA 8; every other stat, ability and weapon on these four cards.
- Portraits re-cropped from these photographs (`upd1110/art2.py`).

**17 Nov 2026, second set** (sharp; both sides of Tal'darim and Robotics Support Bay, the Reaver's upgrade side, fronts of Alarak, Slayer, Tal'darim Pylon, Solarite and Phasing Scarab):
- **Tal'darim** (Faction Card): UNIQUE, tags Protoss and Tal'darim, **Supply 4x Core, 1x Elite, 1x Hero**. No PE value is printed on either side (other Faction Cards print one); recorded as no value, so it generates no PE when Exhausted.
- **Robotics Support Bay** (Tactical Card): **UNIQUE**, tag Protoss, **Supply 2x Elite**, PE 1.
- Every other card in this set matches the earlier transcription. Card art for both cards is now cut from their art faces (`upd1110/art3.py`).

**28 Nov 2026 — Stukov's Forces costs and slots from starcraft-builder.com.** Source: https://www.starcraft-builder.com/en/new-list with the Stukov's Forces Faction Card, every command card and unit opened and read on 28 Nov 2026. That site also marks these PREVIEW and does not say where its figures come from; no Archon cost table lists them yet. **Owner decision (28 Nov 2026):** use its costs, keep the entries PREVIEW. Each changed entry has `cost_source: "starcraft-builder.com (28 Nov 2026)"`, and the roster check now gives a separate warning for these ("unofficial costs and slots") instead of the 0-cost warning. Firebat, the Tal'darim set, Reaver, Alarak and Slayer were left at 0 until 30 Nov (below).
- **Stukov's Forces:** slots **4x Core, 2x Elite, 1x Hero**, BM 1.
- **Tactical:** Infested Command Center 30 gas, 1x Elite, BM 1, **UNIQUE**; Infested Barracks 30 gas, 1x Core, BM 1; Hive 35 gas, 1x Core + 1x Elite, BM 1, **UNIQUE**. Tags still recorded as Zerg only (the site shows none).
- **Virus:** Healing Pathogen 0 gas, Weighted Pustule 5, Hungering Infestation 10.
- **Stukov:** 1 model, Supply 1, **240**. **Plague Warden and Bio-Kill Switch moved from upgrades to built-in abilities** (owner decision): the photographed card prints them on its upgrade side, but the site lists them as abilities and gives no upgrade cost for either. Stukov has no upgrades.
- **Infested Marine:** one composition only, **6 models, Supply 2, 160** (the assumed 3-model composition is removed). Upgrades: Burrow Ambush 20, Infested Missile Launcher - Acid Blast 20, Infested Missile Launcher - Scourgeshot 20, Plagued Munitions 10, Wild Mutation 10.
- **Infested Trooper:** **Army Slot Elite** (earlier assumed Core); 3 models, Supply 1, **210**; no upgrades.
- Infested Missile Turret: summoned, no cost; tagged with the same `cost_source` so it is grouped in the same roster warning.
- Cross-check: every stat, weapon, ability and existing cost the site shows for the other units in a Stukov's Forces list (Zerg units, Goliath, Siege Tank, Roachling) matches this dataset. The site also lets Kerrigan and Zagara join Stukov's Forces, which this dataset already allows (both are tagged Zerg only).

**30 Nov 2026 — the rest of the set priced from starcraft-builder.com.** Source: the site's own card data (the Protoss and Terran preview entries in its build `mwyq4gyd`, version 2.29), read on 30 Nov 2026. **Owner decision (30 Nov 2026):** use these costs as for Stukov's Forces; entries stay PREVIEW with `cost_source: "starcraft-builder.com (30 Nov 2026)"`.
- **Firebat:** 4 models, Supply 1, **160**; 6 models, Supply 2, **210** (the site's compositions match the ones assumed on 15 Nov). Incinerator Gauntlets **20 / 20**, Need a Light? **20 / 20**.
- **Reaver:** 1 model, Supply 2, **200**. Solarite Scarab **20**, Phasing Scarab **20**, Shuttle **20**.
- **Alarak:** 1 model, Supply 1, **260**, Hero. The site lists no upgrades.
- **Slayer (Stalker):** 1 model, Supply 1, **180**; 2 models, Supply 2, **280**, Elite. The site lists no upgrades.
- **Robotics Support Bay:** **35 gas**. Its 2x Elite, UNIQUE and PE 1 on the site match the photographed card. The site offers it only to Tal'darim; this dataset keeps the printed tag (Protoss), so every Protoss Faction Card can take it.
- **Tal'darim** (Faction Card): the site's 4x Core, 1x Elite, 1x Hero and no PE per round match the photographed card. No cost (Faction Card).
- Scarab, Solarite Scarab, Phasing Scarab, Tal'darim Pylon: summoned, no cost (the site also shows 0); tagged with the same `cost_source` so the roster groups them in the unofficial-cost warning.
- **Combat role and base size from the site (owner decision, 30 Nov 2026)** for the units whose photographed sides do not print them: Alarak Damage Dealer, 40 mm; Slayer Damage Dealer, 80 mm; Tal'darim Pylon Damage Dealer, 80 mm; Scarab and Solarite Scarab Damage Dealer, 50 mm; **Phasing Scarab Damage Dealer, 32 mm** (the site gives it a smaller base than the other two Scarabs; reproduced as the site shows it); Infested Trooper Damage Dealer, 40 mm. The Infested Missile Turret still has neither (the site lists none). Check: where SurgeCraft already has a printed role and base (Reaver, Firebat, Infested Marine, Stukov, and every official summoned unit), the site's values match the cards, so the site sets these per unit rather than by default.
- The site flags its own Reaver, Alarak, Slayer, Tal'darim Pylon, Solarite and Phasing Scarab profiles as having unresolved discrepancies; none of its stat lines was taken.
- **Not added:** the site also lists a Terran Tactical Card **Barracks (Reactor)** (PREVIEW, 35 gas, 3x Core, UNIQUE, CP 1, abilities Go! Go! Go! and Terran Charge). The site marks it as still missing an official source, card image and ability costs/types, and no photograph of it exists here, so it is not in this dataset.
- **Whole-catalogue cross-check (30 Nov 2026):** every official unit (45) and card (49) on the site was compared with this dataset: compositions, Supply, Mineral costs, every upgrade cost, army slots, gas costs, slots granted, Unique and resource values all match. The only difference: the site does not mark Faction Cards as Unique (this dataset follows the printed cards). The site's current costs are its 2026-10 set; its only other set (2026-09) holds the pre-10.6 costs.

**Stukov's Forces (Faction Card, BM 1):**
- **Ashes of the UED** is applied by the builder: Units with the Terran Faction Tag and both Ground and Mechanical Combat Tags may be added (currently Goliath and Siege Tank). The roster check notes for each that it gains the Infested Combat Tag, its CP costs count as BM and it cannot gain the BURROWED Status. The battle tracker already pays every cost with the army's own resource cards, so these costs are paid with BM cards; the cards themselves still print "CP". Stored on the card as `army_building`.
- **Infestation** asks for exactly one **Virus Card** (a new card type). Stored on the card as `required_card`; the roster keeps the Virus Card in the same field as a Creep Card (`creepId`).
- **Hostile Incubation** sets the Infested Missile Turret (summoned, tags Zerg + Stukov's Forces).
- Not photographed: its army slot side. Slots now from starcraft-builder.com (see 28 Nov above). Tags (Zerg, Stukov's Forces) and UNIQUE are assumed, as on every other Faction Card.

**Virus Cards — assumption:** Weighted Pustule, Hungering Infestation and Healing Pathogen were photographed on their rules side only, which does not print the card type. They are recorded as **Virus Cards** (not Creep Cards) because Stukov's Forces requires a Virus Card and no other card fits, and their rules (Stukov's Creep, INFESTATION effects) belong to that faction. As Virus Cards they are offered only to Stukov's Forces; other Zerg factions no longer see them as Creep options.

**Not photographed, so unknown or assumed:**
- Upgrade sides of Alarak, Slayer and Infested Trooper: army slot assumed for Alarak (Hero) and Slayer (Elite), and starcraft-builder.com lists the same; Infested Trooper's Elite is from starcraft-builder.com. Role and base from starcraft-builder.com (30 Nov); the site lists no upgrades for any of the three.
- Slot side of Stukov's Forces, Infested Command Center, Infested Barracks, Hive: not photographed; slots and Unique now from starcraft-builder.com, faction tags still unknown (recorded as Zerg only).
- Card type, tags and Unique of the three Virus Cards (see above).
- Role and base of the summoned units: from starcraft-builder.com (30 Nov) except the Infested Missile Turret (still unknown). The Scarab's Combat Tags line (cut off; taken from the other two Scarabs).

**Card typos normalized:** Reaver Large "Impassible"; Scarabs' Nimble "againts"; Slayer "BUFF ROA (1)"; Infested Marine "NON-LETHAL Damage (1)".
**Reproduced as printed:** Firebat Stimpack wording; Infested Marine's Wild Mutation (Close Combat weapon printed FOR Infested C-14 Rifle); Stukov's "Corrode Armor" (ability name) with "DEBUFF Armour (1)".

Art: portraits and card art are crops of the photographs (`upd1110/art.py`, `upd1110/art2.py`); minis are the same crops, not cut-outs. Stukov's Forces uses the Zerg emblem; Tal'darim and Robotics Support Bay art is cut from their art faces.

## v1.09.26 card update (2026-10-22)
Sources: Terran Update 3, Protoss Update 2, Zerg Update 3 (10-2026), cards v1.09.26, sheets dated September 2026 v.1.0. Transcribed visually and cross-checked against the PDF text layer: every ability name, type, cost and text, and every weapon row, matches (differences were typography only: `''` for `"`, bullet glyphs, a space before a colon in "PSI LIGHTNING :").

The other files delivered with this update were checked and are **not** changes:
- Terran Update 1 & 2, Protoss Update 1 & 4, Zerg Update 1 & 2 are byte-for-byte identical to Terran/Protoss/Zerg Units 1 & 2.
- Change Log 10-2026 is the 09.10.2026 changelog already applied in the 10.6 update.
- There is no Protoss Update 3 (owner confirmed nothing missing).

**Unit Cost Table reissued (same date, 09.10.2026)** — four cells differ from the first 10.6 table; read visually and parsed from the text layer:
- Spec Ops Marauder 240 → 230 · High Templar 2 models 120 → 130 (4 models stays 200) · Defiler 160 → 130 · Bile Launcher now listed at 150.
- These now agree with the preview cards; the earlier preview-vs-table conflicts are resolved.

**Changes from the preview transcriptions:**
- Faction tags now printed: Spec Ops Marauder and Sabotage Drone = Terran + Nova Covert Ops; Twilight Templar = Protoss + Templar Caste; Vileling and Reactive Creep = Zerg + Zagara's Swarm. Consequence: these are only eligible in that faction (Reactive Creep is no longer offered to Zerg Swarm or Kerrigan's Swarm). All other new units and Tactical Cards carry the race tag only.
- Faction Cards Nova Covert Ops, Templar Caste, Zagara's Swarm: tags race + faction name, UNIQUE.
- UNIQUE printed on Templar Archives, Defiler Mound and Reactive Creep.
- Holo Decoy combat tags: Psionic, Ground (Biological removed).
- High Templar 3–4 models → Supply 2 is printed (was inferred).
- Defiler Burrow Ambush printed wording differs from other Zerg cards: "deploy from Reserves" and "No model may be placed Within 10"". Reproduced as printed.
- Bile Launcher Source of Creep: no comma before "counts".
- Abilities reordered to printed order (Nova Assault Mode, Holo Decoy, Tassadar, Twilight Templar, Vileling, Bile Launcher, Zagara's Swarm).
- Combat role and base size added for all 14 units; Raven uses a flight stand (`base_mm: "Flight stand"`).
- Real card art extracted from the PDFs for the 14 unit portraits and 7 cards; generated placeholder art removed.

**Owner decision — Zagara's Broodmother:** the card prints Broodmother on its UPGRADE side, but the cost table lists no upgrades for Zagara. Kept as a built-in ability (always available, no cost) until a table prices it.

**New scenario cards:**
- Mission **Fire in the Sky** (Standard 5 Supply, +3/Round, 5 Rounds, win at a 10 VP lead; Skirmish 3, +2, 5, 8). Markers carry a Sabotage Level 1–3 (starts at 1); an Unengaged Unit Within 3" of a Controlled Marker may perform a Sabotage Action (±1); from Round 2 a Controlled Marker that is Neutral or the Opponent's colour scores VP equal to its level. The Battle tab tracks levels, offers the Sabotage action and suggests the VP.
- Deployment **One Bridge Too Close** (Standard) / **Power Lines** (Skirmish). Map images cropped from Terran Update 3 p.8; geometry not transcribed (same as other deployments).

## 10.6 update (Changelog + Unit Cost Table 10.6, 09.10.2026)
Cost table and changelog agree line for line. No rule-text changes in the changelog.

**Unit costs changed:** Marine 170/220 · Marauder 160/290 · Medic 120 · Goliath 180 · Jim Raynor 280 · Zergling 150/210 · Raptor 210/260 · Kerrigan (Swarm) Raptor 230 · Swarmling 210 · Vile 190 · Corpser 220 · Queen 140 · Zealot 170 · Praetor Guard 260 · Adept 160 · Stalker 160/270 · Artanis 270.

**Upgrades changed:** Veteran of Tarsonis 20/40 · Stabilizer Medpacks 20 · Glial Reconstitution 10 (all three Zerg units) · Hydralisk upgrades 20/30, 20/30, 10/10 · Sentry upgrades 20 and 10.

**Gas changed:** Barracks 30 · Barracks Tech Lab 40 · Academy 40 · Dropship 35 · Spawning Pool (Six Pool) 35 · Hydralisk Den 30 · Evolution Chamber 25 · Nexus 40 · Twilight Council 40.

**Changelog typo:** under Artanis the changelog prints "Adept 250→270"; the cost table confirms this is Artanis 270 (Adept is 160).

Rulebook 9.1 example roster now totals 1760 minerals / 195 gas at 10.6 costs.

## Verification performed (original dataset)
1. Every card half read visually at 200 dpi (upside-down halves rotated).
2. Weapon rows, stat lines, supply brackets: 126 values cross-checked against PDF text layer; all consistent (flags were text-wrap / column-order artifacts only).
3. Abilities: 165 name/type/cost checks against text layer; only flags are the deliberate corrections below.
4. Tactical/Faction slot allocations and resource values: exact multiset match with text layer.
5. Cost table vs cards (programmatic): every composition's supply matches the card's Supply Profile; every upgrade on each card appears in the cost table and vice versa; FOR-replacement targets and SPECIALIST flags agree; every Tactical Card has a gas cost. 0 errors. Checker was mutation-tested. Re-run after each update: 0 errors.

## Cost-table re-verification (2026-09-25)
- Every cell of the Unit Cost Table (pp.2-16) read visually at 150 dpi and re-parsed independently from the text layer.
- Result: 27 units, 34 compositions (models / minerals / supply), 64 upgrades (88 cost cells), 35 Tactical/Creep gas costs — all match.
- **Bug found and fixed:** upgrades shared between unit definitions (Burrow Ambush, Leg Enhancements) were one object in memory, so the last unit built overwrote the others' point costs. Fix: every unit is deep-copied before costs are attached; a post-assembly guard now fails the build if any upgrade cost is missing, the wrong length, or differs from the table.
- Point values the cost table does **not** contain (by design, not omissions): summoned units have no cost (Rules 9.1.9); Faction Cards have no gas cost; the table lists gas only, so Cocoon's missing BM value is still unresolved.

## Corrections applied (card typos)
| Card | Printed | Corrected |
|---|---|---|
| Marine | AGG-12 "FOR C-14 RIFFLE" | FOR C-14 Rifle |
| Marauder | "Concusive Shells" | Concussive Shells |
| Adept | "Resonating Glaves" | Resonating Glaives (cost table spelling) |
| Roach, Corpser | Glial Reconstitution "1 CP" | 1 BM (Zerg resource; Vile prints 1 BM) |
| Pylon | combat tag "ARMORED" | Armoured |
| Siege Tank | "Impassible Terrain"; LONG RANGE (24) | Impassable; LONG RANGE (24") |
| Immortal | LONG RANGE (16) | LONG RANGE (16") |
| Raynor's Raiders (faction) | "Point Defence Drone" | Point Defense Drone (unit card title) |
| Engineering Bay / Forge | "Infantry Armor" / "Ground Armor" | Armour |
| Armory | "...used gain CRITICAL HIT" | gains |
| Nerazim (faction) | "...first Weapon used CRITICAL HIT (2)" | used gains CRITICAL HIT (2) |
| Tassadar | "PSI LIGHTNING :" | Psi Lightning |

## List sizes (app interpretation of Part 9.1.1, 2026-10-12)
- The rulebook defines three scales: Skirmish (up to 1,000 Minerals, 36x36), Standard (up to 2,000, 36x54), Grand Offensive (2,001+, 36x72). It does not define 500 or 1,500 as scales.
- The app offers five list sizes: 500 and 1,000 under Skirmish, 1,500 and 2,000 under Standard, and Grand Offensive. Owner decision: follow the "up to" wording, so a 500 list uses the Skirmish battlefield and Skirmish Level card sides, and a 1,500 list uses Standard.
- Vespene Gas stays 10% of the Mineral limit (50 at 500, 150 at 1,500), per 9.1.4.

## Open questions (not corrected — need publisher/FAQ or owner decision)
- **Zagara – Broodmother** printed as an UPGRADE with no cost-table price (kept as a built-in ability, see above).
- **Stukov – Plague Warden, Bio-Kill Switch** printed as UPGRADES with no cost-table price (kept as built-in abilities, owner decision 10 Dec 2026).
- **Cocoon** (Zerg Tactical, 30 gas): no BM value printed.
- **Sentry – Solid-Field Projectors** upgrade text is identical to the base Force Field ability (paid upgrade with no effect as printed).
- **Kerrigan's Swarm slots**: card = 3 Core, 2 Elite, 1 Hero; rulebook 9.1.2 example says 3 Core, 1 Hero, 2 Support. Card used.
- **Air slots** exist on 4 Faction Cards; the Raven is Flying but printed as a Support unit, so the Air slot is still unused.
- **Vile – Tunneling Claws** printed under Movement Phase (Any Phase on Roach/Corpser).
- **Artefact Hunt** prints no special-winning-condition VP lead.
- **Siege Tank – Mode Transformation** is a purchasable upgrade (20 minerals); without it the tank cannot enter SIEGE MODE, so the Shock Cannon is unusable. Reproduced as printed.

## Not yet transcribed
- Deployment-zone and Mission Marker coordinates on Deployment Cards (names/pairings are done).
- Combat-range indicator bars and flavour text.
