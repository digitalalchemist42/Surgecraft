# Full rules: rulebook PDF → `sc_data/rules.json` + `img/rules/`

These scripts rebuild the text, tables and pictures shown in the app's Rules panel (`app/ui/07c-rules.js`) from the
Core Rules Book PDF. The PDF is not in the repo (it is a free download from Archon Studio); put it somewhere outside the
repo and pass its path. Needs PyMuPDF and Pillow (`pip install --break-system-packages pymupdf pillow`).

```sh
mkdir -p /home/claude/rules_work && cd /home/claude/rules_work && cp /path/to/repo/source/rules/* .
python3 -I extract.py "/path/to/Full Rules.pdf" pass1.json img   # pass 1: every page's text lines (font-classified) and picture crops
python3 -I structure.py pass1.json rules_raw.json                 # pass 2: parts, sections, paragraphs, lists, notes, figures in reading order
python3 -I tables.py                                              # tables.json: rebuilt tables + Part 12.10-12.12 with the Change Log applied
python3 -I fixups.py out/img/rules                                # hand corrections -> rules.json, pictures re-encoded to out/img/rules
cp rules.json /home/claude/sc_data/rules.json && rm -rf /home/claude/app/img/rules && cp -r out/img/rules /home/claude/app/img/rules
```

Then rebuild the page as usual (`build_page.py`, which embeds `rules.json` as `<script id="sc-rules">`).

| File | What it does |
|---|---|
| `extract.py` | Classifies each text line by font (body, headings, purple sidebar text, table text, picture labels), merges overlapping images into figures and crops them at 144 dpi, trimmed clear of any body text. Decorative images (the recurring page furniture) are skipped by xref. |
| `regions.json` | Per printed page, the areas holding a table (`t:<id>`, text dropped and replaced by the rebuilt table) or a picture cut by hand (`f:<id>`, the Army Building Example). |
| `structure.py` | Joins lines into paragraphs (justified-text fragments, column and page breaks, hyphenation), bullets (`▶` level 1, `•` level 2), numbered items, sub-headings; groups sidebars into Abathur's tips, Designer's notes and notes; attaches "In this example" captions to the nearest picture; places pictures, tables and notes after the paragraph they sit beside. |
| `decor.json` | Picture crops left out (cover and chapter art, line drawings, miniature photos with no rules content). |
| `tables.py` | The 11 rulebook tables transcribed as data (cell markup is described at the top of the file), the 12.10 unit and upgrade costs, 12.11 Vespene Gas costs and 12.12 example armies as printed, and the 09.10.2026 Change Log. Changed values are stored as `{"v": new, "was": printed}`; every example-army total is recomputed from the parts and checked against the printed total, and every changed value is checked against the app's own cost data (`starcraft_tmg_data.json`). |
| `fixups.py` | Hand corrections, each commented: Part 1's "Round 1: Scoring Phase" box order, card-anatomy item 1, picture captions, a Designer's Note moved next to the rule it explains, the missing bullet in 8.7.7, the two-page Summary Table, the symbol-font arrows in 12.2 and 12.7, the 12.8 heading, the Army Building Example change note, Parts 12.10-12.12 and a Map Layouts link to the Terrain panel; glossary terms get ids and the matching keyword id from `keywords.js`. |

The Change Log of 09.10.2026 changes only Mineral and Vespene Gas costs, so rule text is as printed. Its "Adept 250 → 270" line sits under the Artanis paragraph and is Artanis (250 is Artanis's printed cost, 270 is the current table's).
