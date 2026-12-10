import json, re, sys, collections
import pymupdf as fitz
d = json.load(open('/home/claude/sc_data/starcraft_tmg_data.json'))
units = {u['id']: u for u in d['units']}; cards = {c['id']: c for c in d['cards']}
tok = lambda s: collections.Counter(w for w in re.findall(r"[a-z0-9]+", s.lower().replace("’", "'")))
BOILER = tok("blizzard entertainment inc tm 2026 archon v 1 10 26 09 december 0 fold here unit cards faction keyword dmg s dice surge type hit roa target rng name combat phase assault movement any upgrade close ranged role army slot mm models supply shield speed armour evade hit points size tags tactical card scenario mission deployment")
def stored(x):
    parts = [x['name']]
    for k in ('abilities', 'upgrades', 'weapons'):
        for a in x.get(k, []):
            parts += [a['name'], a.get('text') or '', a.get('cost') or '', a.get('type') or '']
            if a.get('kind') == 'weapon' or 'rng' in a:
                parts += [a.get(f) or '' for f in ('rng', 'target', 'roa', 'hit', 'surge_type', 's_dice', 'dmg')] + a.get('keywords', [])
                if a.get('replaces'): parts += ['FOR', a['replaces']]
    parts += x.get('combat_tags', []) + x.get('faction_tags', [])
    return ' '.join(parts)
CHECK = [('protoss-w4', 1, 'u', 'alarak'), ('protoss-w4', 2, 'u', 'taldarim-pylon'), ('protoss-w4', 3, 'u', 'slayer'),
         ('protoss-w4', 4, 'u', 'reaver'), ('protoss-w4', 5, 'u', 'scarab'), ('protoss-w4', 6, 'u', 'solarite-scarab'),
         ('protoss-w4', 7, 'u', 'phasing-scarab'), ('zerg-w4', 1, 'u', 'stukov'), ('zerg-w4', 2, 'u', 'infested-missile-turret'),
         ('zerg-w4', 3, 'u', 'infested-trooper'), ('zerg-w4', 4, 'u', 'infested-marine'), ('terran-w4', 1, 'u', 'firebat')]
for f, n, k, i in CHECK:
    page = tok(fitz.open(f'pdf/{f}.pdf')[n - 1].get_text())
    st = tok(stored(units[i]))
    miss = st - page; extra = page - st - BOILER
    print(f'== {i}: stored-not-printed {dict(miss)} | printed-not-stored {dict(extra)}')
