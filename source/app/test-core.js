const Core = require("./roster-core.js");
const data = require("/home/claude/sc_data/starcraft_tmg_data.json");
const C = new Core(data);
let fails = 0;
const eq = (label, got, exp) => { const ok = JSON.stringify(got) === JSON.stringify(exp); if (!ok) fails++; console.log((ok ? "PASS " : "FAIL ") + label + (ok ? "" : `  got=${JSON.stringify(got)} exp=${JSON.stringify(exp)}`)); };

// Rulebook 9.1 Army Building Example: Raynor's Raiders, Standard
const r = C.newRoster(); r.race = "Terran"; r.factionId = "raynors-raiders"; r.player = "Example";
["barracks","barracks-proxy","factory","orbital-command","academy","engineering-bay"].forEach(id => r.tactical[id] = 1);
[["marine",9],["marine",9],["marine",6],["marauder",4],["marauder",2],["jim-raynor",1],["medic",3],["medic",3],["goliath",1]]
  .forEach(([id,m]) => { const e = C.newEntry(id); e.models = m; r.units.push(e); });
const t = C.totals(r), s = C.slots(r);
// Rulebook 9.1 example totalled 1670 / 185 at the September 2026 costs; at 10.6 costs (09.10.2026) the same list is 1760 / 195.
eq("example minerals = 1760 (rulebook list at 10.6 costs)", t.minerals, 1760);
eq("example gas = 195 (rulebook list at 10.6 costs)", t.gas, 195);
eq("Core used/avail 8/8", [s.used.Core, s.available.Core], [8, 8]);
eq("Elite used/avail 2/2", [s.used.Elite, s.available.Elite], [2, 2]);
eq("Support used/avail 2/3", [s.used.Support, s.available.Support], [2, 3]);
eq("Hero used/avail 1/1", [s.used.Hero, s.available.Hero], [1, 1]);
eq("Air used/avail 0/1", [s.used.Air, s.available.Air], [0, 1]);
const errs = C.validate(r).filter(v => v.level === "error");
eq("example has no errors (missions not chosen = warnings only)", errs.map(e=>e.msg), []);

// Upgrade cost by composition + Burrow Ambush regression
const z = C.newEntry("zergling"); z.models = 18; z.upgrades = ["Burrow Ambush"];
eq("Zergling 18 + Burrow Ambush = 210+30 (10.6)", C.entryCost(z).total, 240);
z.models = 12; eq("Zergling 12 + Burrow Ambush = 150+20 (10.6)", C.entryCost(z).total, 170);
const ro = C.newEntry("roach"); ro.upgrades = ["Burrow Ambush"]; eq("Roach + Burrow Ambush = 170+20", C.entryCost(ro).total, 190);

// Specialist rules
const zr = C.newRoster(); zr.race="Terran"; zr.factionId="terran-armed-forces";
const m = C.newEntry("marine"); m.models = 6; m.upgrades = ["Rocket Launcher","AGG-12"]; zr.units.push(m);
eq("missing nominations flagged", C.validate(zr).filter(v=>/nominate/.test(v.msg)).length, 2);
m.specialists = {"Rocket Launcher":2,"AGG-12":2};
eq("same model twice flagged", C.validate(zr).some(v=>/carries both/.test(v.msg)), true);
m.specialists = {"Rocket Launcher":2,"AGG-12":7};
eq("model beyond unit size flagged", C.validate(zr).some(v=>/nominated to model 7/.test(v.msg)), true);
m.specialists = {"Rocket Launcher":2,"AGG-12":3};
eq("valid nominations ok", C.validate(zr).filter(v=>v.level==="error").length, 0);
eq("marine 6 + RL + AGG = 170+40+10 (10.6)", C.entryCost(m).total, 220);
console.log("   loadout:", C.loadoutText(m));

// Tag eligibility (rules example: Zerg Swarm cannot take Kerrigan Swarm Raptor)
const zs = C.newRoster(); zs.race="Zerg"; zs.factionId="zerg-swarm";
eq("KS Raptor not eligible for Zerg Swarm", C.eligibleUnits(zs).some(u=>u.id==="kerrigan-swarm-raptor"), false);
eq("Zerg Swarm creep options: Accelerating only (Malignant is Kerrigan's Swarm, Reactive is Zagara's Swarm)", C.eligibleCreep(zs).filter(c=>!c.provisional).map(c=>c.id).sort(), ["accelerating-creep"]);
eq("Zerg Swarm requires creep", C.validate(zs).some(v=>/requires exactly one Creep/.test(v.msg)), true);
const ks = C.newRoster(); ks.race="Zerg"; ks.factionId="kerrigans-swarm";
eq("Kerrigan's Swarm creep options", C.eligibleCreep(ks).filter(c=>!c.provisional).map(c=>c.id).sort(), ["accelerating-creep","malignant-creep"]);
eq("Virus Cards are not offered as Creep Cards", C.eligibleCreep(zs).filter(c=>c.kind!=="Creep").length, 0);
eq("summoned units never eligible", C.eligibleUnits(ks).some(u=>u.summoned), false);

// Rulebook 9.1.6 example: Kerrigan's Swarm 2 Elite -> small Hydralisk fits, full-strength needs 3
const h = C.newEntry("hydralisk"); h.models = 2; ks.units.push(h); ks.creepId = "accelerating-creep";
eq("small Hydralisk fits 2 Elite", C.validate(ks).some(v=>/Elite slots/.test(v.msg)), false);
h.models = 4;
eq("full Hydralisk overflows Elite", C.validate(ks).some(v=>/Elite slots: 3 used, 2 available/.test(v.msg)), true);

// Unique cards / units, gas limit, scales
const u2 = C.newRoster(); u2.race="Terran"; u2.factionId="raynors-raiders"; u2.tactical={"academy":2};
eq("unique tactical twice flagged", C.validate(u2).some(v=>/Unique: only one copy/.test(v.msg)), true);
u2.units=[C.newEntry("jim-raynor"), C.newEntry("jim-raynor")];
eq("unique unit twice flagged", C.validate(u2).some(v=>/Jim Raynor is Unique/.test(v.msg)), true);
eq("skirmish limits", C.limits({scale:"skirmish"}), {minerals:1000, gas:100, scale: Core.SCALES.skirmish});
eq("grand offensive limits 3000", [C.limits({scale:"grand",grandMinerals:3000}).minerals, C.limits({scale:"grand",grandMinerals:3000}).gas], [3000,300]);
eq("grand offensive floor 2001", C.limits({scale:"grand",grandMinerals:500}).minerals, 2001);
eq("skirmish 500 limits", [C.limits({scale:"skirmish",minerals:500}).minerals, C.limits({scale:"skirmish",minerals:500}).gas, C.limits({scale:"skirmish",minerals:500}).scale.side], [500,50,"skirmish"]);
eq("standard 1500 limits", [C.limits({scale:"standard",minerals:1500}).minerals, C.limits({scale:"standard",minerals:1500}).gas, C.limits({scale:"standard",minerals:1500}).scale.side], [1500,150,"standard"]);
eq("size not offered at scale falls back to scale max", [C.limits({scale:"standard",minerals:500}).minerals, C.limits({scale:"skirmish",minerals:1500}).minerals], [2000,1000]);
eq("new roster defaults to 2000", C.limits(C.newRoster()).minerals, 2000);
(function(){ var r = C.newRoster(); r.scale="skirmish"; r.minerals=500;
  var back = C.normalize(JSON.parse(JSON.stringify(C.exportable(r)))).roster;
  eq("500 list survives export/import", [back.scale, C.limits(back).minerals], ["skirmish",500]);
  var old = C.normalize({format:"sc-tmg-roster",version:1,scale:"skirmish",units:[]}).roster;
  eq("older export without a size imports at scale max", C.limits(old).minerals, 1000);
  r.units = []; eq("over-500 error message uses 500", C.limits(r).minerals, 500); })();

// Double replacement warning (Goliath Haywire + Scatter)
const g = C.newRoster(); g.race="Terran"; g.factionId="terran-armed-forces"; const ge=C.newEntry("goliath"); ge.upgrades=["Haywire Missiles","Scatter Missiles"]; g.units.push(ge);
eq("double replacement warns", C.validate(g).some(v=>v.level==="warn"&&/both replace Hellfire/.test(v.msg)), true);

// Round trip export/import
const back = C.normalize(JSON.parse(JSON.stringify(C.exportable(r))));
eq("import round-trip totals", C.totals(back.roster), C.totals(r));
eq("import dropped nothing", back.dropped, []);
const bad = C.normalize({factionId:"nope", units:[{unitId:"pylon"},{unitId:"marine",models:7,upgrades:["Laser"]}]});
eq("import drops unknown/summoned/invalid", bad.dropped.length, 3);
eq("invalid model count reset to first composition", bad.roster.units[0].models, 6);
console.log("\n" + C.rosterText(r));

// ---- official v1.09.26 cards (replaced the 10.6 previews) ----
{
  const nc = C.newRoster(); nc.race = "Terran"; nc.factionId = "nova-covert-ops";
  eq("Nova Covert Ops can field both Nova modes, Spec Ops Marauder and Raven", ["nova-assault-mode","nova-stealth-mode","spec-ops-marauder","raven"].every(id => C.eligibleUnits(nc).some(u => u.id === id)), true);
  eq("Nova Covert Ops cannot field Raynor's Raiders units", C.eligibleUnits(nc).some(u => u.id === "raynors-raider"), false);
  const ta = C.newRoster(); ta.race = "Terran"; ta.factionId = "terran-armed-forces";
  eq("Spec Ops Marauder is Nova Covert Ops only (printed tag)", C.eligibleUnits(ta).some(u => u.id === "spec-ops-marauder"), false);
  eq("Nova and Raven carry only the Terran tag", ["nova-assault-mode","raven"].every(id => C.eligibleUnits(ta).some(u => u.id === id)), true);
  ["nova-assault-mode","nova-stealth-mode"].forEach(id => nc.units.push(C.newEntry(id)));
  eq("Battle Preparation: both Nova modes is an error", C.validate(nc).filter(v => v.level === "error" && /cannot include both/.test(v.msg)).length, 1);
  nc.units.pop(); eq("one Nova mode is fine", C.validate(nc).some(v => /cannot include both/.test(v.msg)), false);
  eq("Raven supply 1, 170", [C.entryCost(C.newEntry("raven")).supply, C.entryCost(C.newEntry("raven")).total], [1, 170]);
  eq("Spec Ops Marauder 230 (reissued cost table)", C.entryCost(C.newEntry("spec-ops-marauder")).total, 230);
  const tc = C.newRoster(); tc.race = "Protoss"; tc.factionId = "templar-caste";
  eq("Templar Caste fields Tassadar, Twilight and High Templar", ["tassadar","twilight-templar","high-templar"].every(id => C.eligibleUnits(tc).some(u => u.id === id)), true);
  const kh = C.newRoster(); kh.race = "Protoss"; kh.factionId = "khalai";
  eq("Twilight Templar is Templar Caste only; High Templar is not", [C.eligibleUnits(kh).some(u => u.id === "twilight-templar"), C.eligibleUnits(kh).some(u => u.id === "high-templar")], [false, true]);
  const ht = C.newEntry("high-templar"); eq("High Templar 2 models: 130, Supply 1", [C.entryCost(ht).total, C.entryCost(ht).supply], [130, 1]);
  ht.models = 4; eq("High Templar 4 models: 200, Supply 2", [C.entryCost(ht).total, C.entryCost(ht).supply], [200, 2]);
  const zs = C.newRoster(); zs.race = "Zerg"; zs.factionId = "zagaras-swarm"; eq("Zagara's Swarm requires a Creep Card", C.requiresCreep(zs), true);
  eq("Templar Archives 40 gas, 2 Support, Unique", [C.cards["templar-archives"].gas_cost, C.cards["templar-archives"].slots.Support, C.cards["templar-archives"].unique], [40, 2, true]);
  eq("Vanadium Plating 25 gas", C.cards["vanadium-plating"].gas_cost, 25);
  // v1.10.26 cards: official December 2026 card sheets and the 24.11.2026 cost table (PREVIEW until 10 Dec 2026)
  eq("no PREVIEW entries and no unofficial cost sources left", data.units.concat(data.cards).filter(x => x.provisional || x.cost_source).map(x => x.id), []);
  eq("v1.10.26 set: 12 units, 10 cards", [data.units.filter(x => x.card_version === "v1.10.26").length, data.cards.filter(x => x.card_version === "v1.10.26").length], [12, 10]);
  const fb = C.newEntry("firebat"); eq("Firebat: 4 models, Supply 1, 160 Minerals", [fb.models, C.entryCost(fb).supply, C.entryCost(fb).total], [4, 1, 160]);
  const fb6 = C.newEntry("firebat"); fb6.models = 6; fb6.upgrades.push("Incinerator Gauntlets", "Need a Light?");
  eq("Firebat 6 models with both upgrades: Supply 2, 210 + 20 + 20", [C.entryCost(fb6).supply, C.entryCost(fb6).total], [2, 250]);
  const pr = C.newRoster(); pr.race = "Terran"; pr.factionId = "terran-armed-forces"; pr.units.push(fb);
  const prv = C.validate(pr);
  eq("a roster with the Firebat gets no PREVIEW warning", prv.some(v => /unofficial costs|counted as 0 Minerals|PREVIEW/.test(v.msg)), false);
  eq("Barracks (Reactor): Terran Tactical, 35 gas, 3 Core, Unique, CP 1", [C.cards["barracks-reactor"].kind, C.cards["barracks-reactor"].gas_cost, C.cards["barracks-reactor"].slots, C.cards["barracks-reactor"].unique, C.cards["barracks-reactor"].resource], ["Tactical", 35, {Core: 3}, true, {type: "CP", value: 1}]);
  const core0 = C.slots(pr).available.Core; pr.tactical["barracks-reactor"] = 1;
  eq("Barracks (Reactor) adds 3 Core and is offered to Terran", [C.slots(pr).available.Core - core0, C.eligibleTactical(pr).some(c => c.id === "barracks-reactor")], [3, true]);
  delete pr.tactical["barracks-reactor"];
  const rv = C.newEntry("reaver"); rv.upgrades.push("Solarite Scarab", "Shuttle");
  eq("Reaver 200, Solarite Scarab 20, Shuttle 20", C.entryCost(rv).total, 240);
  const sl2 = C.newEntry("slayer"); sl2.models = 2;
  eq("Alarak 260; Slayer 1 = 180, 2 = 280 (Supply 2)", [C.entryCost(C.newEntry("alarak")).total, C.entryCost(C.newEntry("slayer")).total, C.entryCost(sl2).total, C.entryCost(sl2).supply], [260, 180, 280, 2]);
  eq("Robotics Support Bay 35 gas", C.cards["robotics-support-bay"].gas_cost, 35);
  eq("combat role and base as printed (December 2026 sheets)", ["alarak","slayer","taldarim-pylon","scarab","solarite-scarab","phasing-scarab","infested-trooper","infested-missile-turret"].map(id => [C.units[id].combat_role, C.units[id].base_mm]),
     [["Damage Dealer", 40], ["Damage Dealer", 80], ["Tactician", 80], ["Damage Dealer", 50], ["Damage Dealer", 50], ["Damage Dealer", 50], ["Damage Dealer", 40], ["Tactician", 80]]);
  eq("Reaver as printed", [C.units["reaver"].stats.shield, C.units["reaver"].stats.size, C.units["reaver"].army_slot, C.units["reaver"].base_mm], [6, 4, "Elite", 150]);
  const td = C.newRoster(); td.race = "Protoss"; td.factionId = "taldarim";
  eq("Slayer is Tal'darim only", [C.eligibleUnits(td).some(u => u.id === "slayer"), C.eligibleUnits(kh).some(u => u.id === "slayer")], [true, false]);
  // Stukov's Forces (v1.10.26): Virus Card instead of Creep Card; Ashes of the UED brings Terran Ground Mechanical units
  const sf = C.newRoster(); sf.race = "Zerg"; sf.factionId = "stukovs-forces";
  eq("Stukov's Forces asks for a Virus Card (Infestation)", C.requiredCard(sf), {kind: "Virus", ability: "Infestation"});
  eq("Stukov's Forces Virus Card options", C.eligibleCreep(sf).map(c => c.id).sort(), ["healing-pathogen","hungering-infestation","weighted-pustule"]);
  eq("Stukov's Forces without a Virus Card is an error", C.validate(sf).some(v => v.level === "error" && /exactly one Virus Card \(Infestation\)/.test(v.msg)), true);
  sf.creepId = "accelerating-creep"; eq("a Creep Card is not allowed with Stukov's Forces", C.validate(sf).some(v => v.level === "error" && /Accelerating Creep is not allowed/.test(v.msg)), true);
  sf.creepId = "weighted-pustule"; eq("a Virus Card satisfies Stukov's Forces", C.validate(sf).some(v => /Virus Card/.test(v.msg) && v.level === "error"), false);
  eq("Zerg Swarm still asks for a Creep Card, not a Virus Card", [C.requiredCard(zs).kind, C.eligibleCreep(zs).some(c => c.kind === "Virus")], ["Creep", false]);
  const zsv = C.newRoster(); zsv.race = "Zerg"; zsv.factionId = "zerg-swarm"; zsv.creepId = "weighted-pustule";
  eq("a Virus Card is not allowed with Zerg Swarm", C.validate(zsv).some(v => v.level === "error" && /Weighted Pustule is not allowed/.test(v.msg)), true);
  const sfu = C.eligibleUnits(sf).map(u => u.id);
  eq("Ashes of the UED: Goliath and Siege Tank join; Marine, Raven, Marauder do not", [sfu.includes("goliath"), sfu.includes("siege-tank"), sfu.includes("marine"), sfu.includes("raven"), sfu.includes("marauder")], [true, true, false, false, false]);
  eq("Stukov's Forces fields Infested Trooper, Infested Marine, Stukov and other Zerg units", ["infested-trooper","infested-marine","stukov","zergling"].every(id => sfu.includes(id)), true);
  eq("other Zerg factions do not get the Terran units or the Infested Trooper", [C.eligibleUnits(zs).some(u => u.race === "Terran"), C.eligibleUnits(zs).some(u => u.id === "infested-trooper")], [false, false]);
  sf.units.push(C.newEntry("goliath"));
  const gv = C.validate(sf);
  eq("a Goliath in Stukov's Forces is legal by tags and gets the Infested note", [gv.some(v => v.level === "error" && /Goliath.*has tags/.test(v.msg)), gv.some(v => v.level === "info" && /Goliath.*Ashes of the UED.*Infested.*BM.*BURROWED/.test(v.msg))], [false, true]);
  eq("the Infested Missile Turret is summonable by Stukov's Forces", require("./battle-core.js").summonable(C, sf).some(u => u.id === "infested-missile-turret"), true);
  // Stukov's Forces costs and slots (24.11.2026 table, December 2026 sheets)
  const sk = C.newRoster(); sk.race = "Zerg"; sk.factionId = "stukovs-forces";
  eq("Stukov's Forces gives 4 Core, 2 Elite, 1 Hero", [C.slots(sk).available.Core, C.slots(sk).available.Elite, C.slots(sk).available.Hero, C.slots(sk).available.Support], [4, 2, 1, 0]);
  eq("Stukov 240, Infested Trooper 210 (Elite)", [C.entryCost(C.newEntry("stukov")).total, C.entryCost(C.newEntry("infested-trooper")).total, C.units["infested-trooper"].army_slot], [240, 210, "Elite"]);
  eq("Stukov: Plague Warden and Bio-Kill Switch are built-in abilities, no upgrades", [["Plague Warden", "Bio-Kill Switch"].every(n => C.units["stukov"].abilities.some(a => a.name === n)), C.units["stukov"].upgrades.length], [true, 0]);
  const imu = C.newEntry("infested-marine"); imu.upgrades.push("Plagued Munitions");
  eq("Infested Marine with Plagued Munitions: 170", C.entryCost(imu).total, 170);
  eq("Stukov's Forces cards: gas, slots, Unique", ["infested-command-center","infested-barracks","hive"].map(id => [C.cards[id].gas_cost, C.cards[id].slots, C.cards[id].unique]),
     [[30, {Elite: 1}, true], [30, {Core: 1}, false], [35, {Core: 1, Elite: 1}, true]]);
  eq("Virus Card gas: Healing Pathogen 0, Weighted Pustule 5, Hungering Infestation 10", ["healing-pathogen","weighted-pustule","hungering-infestation"].map(id => C.cards[id].gas_cost), [0, 5, 10]);
  eq("Virus Cards printed Unique, tags Zerg and Stukov's Forces", ["healing-pathogen","weighted-pustule","hungering-infestation"].map(id => [C.cards[id].unique, C.cards[id].faction_tags]), [[true, ["Zerg", "Stukov's Forces"]], [true, ["Zerg", "Stukov's Forces"]], [true, ["Zerg", "Stukov's Forces"]]]);
  eq("Infested Command Center: Stukov's Forces only (printed tag)", [C.eligibleTactical(sk).some(c => c.id === "infested-command-center"), C.eligibleTactical(zs).some(c => c.id === "infested-command-center"), C.cards["infested-command-center"].faction_tags], [true, false, ["Zerg", "Stukov's Forces"]]);
  eq("Wild Mutation costs 0 (24.11.2026)", C.units["infested-marine"].upgrades.find(u => u.name === "Wild Mutation").cost_by_composition, [0]);
  sk.creepId = "hungering-infestation"; sk.tactical["hive"] = 1; sk.units.push(C.newEntry("stukov"), C.newEntry("infested-trooper"), C.newEntry("infested-marine"));
  const skt = C.totals(sk), skv = C.validate(sk);
  eq("Stukov's Forces roster totals", [skt.minerals, skt.gas, skt.supply], [610, 45, 4]);
  eq("Stukov's Forces roster: no slot errors", skv.filter(v => v.level === "error" && /slot/i.test(v.msg)).map(v => v.msg), []);
  eq("Stukov's Forces roster: no PREVIEW warning", skv.some(v => /unofficial costs|counted as 0 Minerals/.test(v.msg)), false);
  // Tal'darim and Robotics Support Bay: slot sides photographed 17 Nov 2026
  const tdr = C.newRoster(); tdr.race = "Protoss"; tdr.factionId = "taldarim";
  eq("Tal'darim gives 4 Core, 1 Elite, 1 Hero", [C.slots(tdr).available.Core, C.slots(tdr).available.Elite, C.slots(tdr).available.Hero, C.slots(tdr).available.Support], [4, 1, 1, 0]);
  tdr.tactical["robotics-support-bay"] = 1;
  eq("Robotics Support Bay adds 2 Elite and is Unique", [C.slots(tdr).available.Elite, C.cards["robotics-support-bay"].unique], [3, true]);
  tdr.units.push(C.newEntry("alarak"), C.newEntry("slayer"));
  eq("a Tal'darim roster with Alarak and a Slayer has no slot or tag errors", C.validate(tdr).filter(v => v.level === "error" && /slots|has tags/.test(v.msg)).map(v => v.msg), []);
  const tdt = C.totals(tdr), tdv = C.validate(tdr);
  eq("Tal'darim roster totals: Alarak 260 + Slayer 180, Robotics Support Bay 35 gas", [tdt.minerals, tdt.gas], [440, 35]);
  eq("Tal'darim roster: no PREVIEW warning", tdv.some(v => /unofficial costs|counted as 0 Minerals/.test(v.msg)), false);
  const im = C.newEntry("infested-marine"); eq("Infested Marine: one composition, 6 models, Supply 2, 160", [C.units["infested-marine"].compositions.length, im.models, C.entryCost(im).supply, C.entryCost(im).total], [1, 6, 2, 160]);
  eq("new units carry card version, role and base", [C.units["tassadar"].card_version, C.units["defiler"].combat_role, C.units["zagara"].base_mm], ["v1.09.26", "Lifesaver", 100]);
  eq("Holo Decoy combat tags as printed", C.units["holo-decoy"].combat_tags, ["Psionic", "Ground"]);
  eq("Zagara's Broodmother kept as a built-in ability (no table price)", [C.units["zagara"].abilities.some(a => a.name === "Broodmother"), C.units["zagara"].upgrades.length], [true, 0]);
}
// ---- v1.09.26 Zerg cards ----
{
  const zr = C.newRoster(); zr.race = "Zerg"; zr.factionId = "zagaras-swarm"; zr.creepId = "reactive-creep"; zr.tactical = { "defiler-mound": 1 };
  ["zagara","vileling","defiler","bile-launcher"].forEach(id => zr.units.push(C.newEntry(id)));
  zr.units[2].upgrades = ["Plague", "Cancerous Bite"];
  eq("Zagara 250, Vileling 18 = 180, Defiler 130+20+20, Bile Launcher 150", zr.units.map(e => C.entryCost(e).total), [250, 180, 170, 150]);
  eq("Vileling 18 models = Supply 2", C.entryCost(zr.units[1]).supply, 2);
  eq("Zagara's Swarm roster totals 750 / 45 gas (Reactive Creep 10 + Defiler Mound 35)", [C.totals(zr).minerals, C.totals(zr).gas], [750, 45]);
  eq("Zagara's Swarm roster with Defiler Mound's Support slot is legal", C.validate(zr).filter(v => v.level === "error").map(v => v.msg), []);
  zr.tactical = {}; eq("without Defiler Mound, two Support units overflow the slot", C.validate(zr).some(v => v.level === "error" && /Support/.test(v.msg)), true);
  eq("Reactive Creep offered to Zagara's Swarm", C.eligibleCreep(zr).some(c => c.id === "reactive-creep"), true);
  const ks = C.newRoster(); ks.race = "Zerg"; ks.factionId = "kerrigans-swarm";
  eq("Reactive Creep and Vileling are Zagara's Swarm only (printed tags)", [C.eligibleCreep(ks).some(c => c.id === "reactive-creep"), C.eligibleUnits(ks).some(u => u.id === "vileling")], [false, false]);
  eq("Defiler upgrade Cancerous Bite is a SIDEARM weapon", C.units["defiler"].upgrades.find(x => x.name === "Cancerous Bite").keywords.includes("SIDEARM"), true);
}
// ---- example armies still legal at 10.6 costs ----
{
  const Ex = require("./examples.js");
  ["Terran","Protoss","Zerg"].forEach(race => { const r2 = Ex.build(C, race); const t2 = C.totals(r2), l2 = C.limits(r2);
    eq(race + " example legal at 10.6 costs (" + t2.minerals + " / " + t2.gas + ")", C.validate(r2).filter(v => v.level === "error").map(v => v.msg), []); });
}
// ---- pre-made terrain maps (Full Rules, Map Layouts pp. 115-124; Part 9.3: D6 Standard, D3 Skirmish) ----
{
  const T = C.data.terrain, std = T.maps.filter(m => m.scale === "standard"), sk = T.maps.filter(m => m.scale === "skirmish");
  eq("terrain: 6 Standard and 3 Skirmish maps, numbered in printed order", [std.map(m => m.number), sk.map(m => m.number), T.maps.map(m => m.page)], [[1,2,3,4,5,6], [1,2,3], [116,117,118,119,120,121,122,123,124]]);
  eq("terrain: 14 piece types in the Terrain Key", T.key.pieces.length, 14);
  const n = m => m.requires.reduce((a, q) => a + q[0], 0), ramps = m => (m.requires.find(q => q[1] === "Lost Temple Ramp") || [0])[0];
  eq("terrain: pieces per map as printed (Standard 30, or 32 with two ramps; Skirmish 15, or 16 with one ramp)", [std.map(n), sk.map(n), T.maps.map(ramps)], [[30,30,30,30,32,32], [15,15,16], [0,0,0,0,2,2,0,0,1]]);
}
{ // short form for links and QR codes
  const strip = x => { const y = JSON.parse(JSON.stringify(x)); y.notes = ""; return y; };
  const rq = C.newRoster(); rq.race = "Terran"; rq.factionId = "raynors-raiders"; rq.name = "QR \u2013 test"; rq.player = "Sam"; rq.notes = "not carried";
  rq.tactical = { barracks: 2, factory: 1 }; rq.missions = [Object.keys(C.missions)[0]]; rq.deployments = [Object.keys(C.deployments)[0]];
  const withUp = Object.keys(C.units).map(id => C.units[id]).filter(u => u.race === "Terran" && u.upgrades.length)[0];
  const e1 = C.newEntry(withUp.id); e1.upgrades = [withUp.upgrades[withUp.upgrades.length - 1].name]; e1.specialists = {}; e1.specialists[e1.upgrades[0]] = 2;
  const e2 = C.newEntry("marine"); e2.models = 9; rq.units.push(e1, e2);
  const packed = C.pack(rq), back = C.unpack(JSON.parse(JSON.stringify(packed)));
  eq("pack/unpack: the roster comes back the same, without notes", C.exportable(C.normalize(back).roster), strip(C.exportable(C.normalize(C.exportable(rq)).roster)));
  eq("pack: upgrades are written as positions", typeof packed[10][0][2][0], "number");
  eq("pack: much shorter than the full export", JSON.stringify(packed).length < JSON.stringify(C.exportable(rq)).length / 2, true);
  eq("unpack: refuses other shapes", [C.unpack(null), C.unpack([1]), C.unpack({})], [null, null, null]);
}
console.log(fails ? `\n${fails} FAILED` : "\nALL PASSED");
process.exit(fails ? 1 : 0);
