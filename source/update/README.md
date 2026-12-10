# Card and cost updates

Tools for taking in a new set of Archon PDFs (card sheets and/or a Units and Upgrade Points table). They read the PDFs' positioned text, not page coordinates worked out by hand, so they should keep working on new sheets. Nothing here changes the data or the app except `art.py --install`.

Needs PyMuPDF and Pillow (`pip install --break-system-packages pymupdf pillow`). Put the PDFs in their own folder and run the tools with `python3 -I`.

## 1. Compare: `compare.py`

```sh
python3 -I source/update/compare.py PDF [PDF ...] [--data /home/claude/sc_data/starcraft_tmg_data.json] [--out /home/claude/update_report]
```

It works out by itself which PDF is the cost table and which are card sheets, then writes:

- `report.md`: every difference from the built data, plus what is new and what could not be read. Sections:
  - **Cost table**: compositions (models, Minerals, Supply), every upgrade cost, gas costs, units or cards missing on either side, numbers printed green/red (Archon's change marking).
  - **Unit: …**: stats, Supply Profile, faction tags, UNIQUE, combat tags, combat role, army slot, base, every weapon row (all columns and keywords), every ability and upgrade (name, type, cost, phase), the wording of both faces word by word, and capitalisation.
  - **Card: …**: card type, UNIQUE, slots, faction tags, resource value, abilities (name, type, phase), wording.
  - **New units / New cards**: everything read from the card, so it can be transcribed from `parsed.json`.
  - **New Mission Cards / New Deployment Cards**: names only (mission rules are not parsed).
- `parsed.json`: everything read from the PDFs.
- `stats.png`: each unit's stat line and Supply brackets cut from the card and turned upright, to check by eye.

Known typo corrections (a unit's `corrections` notes quote the printed spelling) are not reported again. An ability printed on the UPGRADE side but stored as built-in by an owner decision (Stukov) is reported as one line, as a reminder.

**Not checked automatically:** card art; mission and deployment rules and geometry; a weapon's SPECIALIST flag (taken from the cost table's type column). Card typos are not corrected by the tool: a difference is for a person to confirm against the card.

## 2. Art: `art.py`

```sh
python3 -I source/update/art.py PDF [PDF ...] [--only id,id] [--all] [--out /home/claude/update_art] [--install]
```

Run it after the new cards are in the data and built (pictures are named by data id). It finds each picture from the name printed beside it:

- unit portraits from the unit card's art face (`img/units/`),
- card art from Faction / Tactical / Creep / Virus cards (`img/cards/`),
- miniature cut-outs from the cost table (`img/minis/`),
- both sides of each Deployment Card (`img/deploy/<id>-standard|skirmish.webp`).

By default it only cuts pictures the app does not have yet. Older cost tables printed larger miniature photos, so existing pictures are kept unless `--only` names them or `--all` is given. Look at `review.png`, then run again with `--install` to copy them into `/home/claude/app/img`.

## Validation (10 Dec 2026)

Run on the December 2026 card sheets and the 24.11.2026 table:

- against the data as it was before that update, the report listed exactly the changes found by hand that day (Wild Mutation 10 → 0, Barracks (Reactor) new, Tal'darim Pylon and Infested Missile Turret roles, Phasing Scarab base, Virus Card and Infested Command Center tags and UNIQUE, Firebat "This Unit" capitalisation, Media Blitz, The Long March for Aiur / Blood Bath);
- against the data after the update it reports nothing but the Stukov decision;
- `art.py --all` reproduced all 31 hand-cut pictures of that update pixel for pixel (the deployment maps to within 1 px of size), and put all 45 miniature cut-outs on the right units.
