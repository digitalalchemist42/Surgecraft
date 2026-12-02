# Full rules smoke test: the header button opens the rules; every Part draws and every picture in it loads; Part / § references
# jump to their section; search finds text and opens the hit; Part 12 shows Change Log values with the printed value beside them;
# rulebook keywords become keyword buttons; the last Part read is reopened; nothing overflows on a phone.
import json
from playwright.sync_api import sync_playwright
R = json.load(open("/home/claude/sc_data/rules.json"))
def run(p, label, ctxargs, tap=False):
    errs = []; out = {}
    b = p.chromium.launch(); pg = b.new_context(**ctxargs).new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://localhost:8765/test.html"); pg.wait_for_function("window.__muster && __muster.S.store!=='loading'", timeout=20000)
    go = (lambda loc: loc.tap()) if tap else (lambda loc: loc.click())
    go(pg.locator('.kwbtn[data-a="rules"]')); pg.wait_for_timeout(300)
    out["opened"] = pg.locator("#rref .kr-head h2").inner_text()
    out["toc_parts"] = pg.locator("#rl-toc .rl-tl").count()
    bad_img, empty = [], []
    for part in R["parts"]:
        if tap: go(pg.locator('[data-a="rl-toc"]'))
        go(pg.locator('#rl-toc .rl-tl[data-v="%s"]' % part["id"])); pg.wait_for_timeout(120)
        if pg.locator("#rl-body .rl-pt").count() != 1 or len(pg.locator("#rl-body").inner_text()) < 80: empty.append(part["id"])
        n = pg.locator("#rl-body .rl-fig img").count()
        for k in range(n):
            img = pg.locator("#rl-body .rl-fig img").nth(k); img.scroll_into_view_if_needed()
            try: pg.wait_for_function("(i)=>i.complete&&i.naturalWidth>0", arg=img.element_handle(), timeout=8000)
            except Exception: bad_img.append((part["id"], img.get_attribute("src")))
    nfig = sum(1 for p_ in R["parts"] for s in p_["sections"] for bl in s["blocks"] if bl["t"] == "fig")
    out["figures_in_data"] = nfig; out["images_not_loaded"] = bad_img; out["empty_parts"] = empty
    # references
    if tap: go(pg.locator('[data-a="rl-toc"]'))
    go(pg.locator('#rl-toc .rl-tl[data-v="part-2"]')); pg.wait_for_timeout(150)
    ref = pg.locator('#rl-body .rl-ref[data-v="s4-4"]').first; out["ref_found"] = ref.count() == 1
    go(ref); pg.wait_for_timeout(300)
    out["ref_landed"] = pg.evaluate("(function(){var e=document.getElementById('s4-4');var r=e.getBoundingClientRect();return r.top>=0&&r.top<window.innerHeight/2;})()")
    # keywords inside the rules text
    out["keyword_buttons"] = pg.locator("#rl-body .kw").count()
    # search
    pg.fill("#rl-q", "sticky control"); pg.wait_for_timeout(500)
    out["search_hits"] = pg.locator(".rl-hits li").count()
    go(pg.locator(".rl-hits button").first); pg.wait_for_timeout(400)
    out["hit_opened_part"] = pg.locator("#rl-body .rl-pt").inner_text()
    pg.fill("#rl-q", "zzqqxx"); pg.wait_for_timeout(500); out["no_match_text"] = pg.locator(".rl-none").count() == 1
    pg.fill("#rl-q", ""); pg.wait_for_timeout(400)
    # Change Log values
    if tap: go(pg.locator('[data-a="rl-toc"]'))
    go(pg.locator('#rl-toc .rl-tl[data-v="part-12"]')); pg.wait_for_timeout(300)
    marine = pg.locator(".rl-unit").first
    out["marine_first_row"] = marine.locator("tbody tr").first.inner_text().split("\t")
    out["changed_values"] = pg.locator("span.rl-chg").count()
    out["tables"] = pg.locator("#rl-body .rl-tb").count()
    pg.screenshot(path="rules_%s.png" % label)
    out["overflow_x"] = pg.evaluate("document.documentElement.scrollWidth > window.innerWidth")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150); out["closed"] = pg.locator("#rref").count() == 0
    go(pg.locator('.kwbtn[data-a="rules"]')); pg.wait_for_timeout(300)
    out["reopened_part"] = pg.locator("#rl-body .rl-pt").inner_text()
    out["hdr_overflow"] = pg.evaluate("(function(){var a=document.querySelector('.appbar .wrap');return a.scrollWidth>a.clientWidth+1;})()")
    out["pageerrors"] = errs; b.close()
    print("=====", label)
    for k, v in out.items(): print(k, ":", v)
    ok = (out["toc_parts"] == len(R["parts"]) and not bad_img and not empty and out["ref_found"] and out["ref_landed"] and out["keyword_buttons"] > 0
          and out["search_hits"] > 0 and out["no_match_text"] and out["marine_first_row"][:2] == ["6", "170 160"] and out["changed_values"] > 40
          and not out["overflow_x"] and out["closed"] and out["reopened_part"].startswith("PART 12") and not out["hdr_overflow"] and not errs)
    print("RESULT", label, "PASS" if ok else "FAIL")
    return ok
with sync_playwright() as p:
    a = run(p, "desk", {"viewport": {"width": 1280, "height": 900}})
    c = run(p, "phone", dict(p.devices["Pixel 7"]), tap=True)
    print("ALL PASSED" if a and c else "FAILED")
