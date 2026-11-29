"""E4: automated accessibility checks of every route, in both languages, at phone width.

axe-core 4.10.2 (vendor/axe.min.js) with its WCAG 2.0/2.1/2.2 A and AA rules, plus a measurement
of touch targets: each visible link, button and form control, against 24 px (WCAG 2.2, 2.5.8, AA)
and 44 px (2.5.5, AAA). Automated rules find a minority of accessibility problems; a pass here is
not a claim that the page is accessible.

python3 e04_access.py  ->  results/e04_access.json
"""
import sys
from playwright.sync_api import sync_playwright
from browser import BASE, HERE, ROUTES, context, save, settled

AXE = (HERE / "vendor" / "axe.min.js").read_text(encoding="utf-8")
RUN = """async () => { const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } });
  return { violations: r.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, help: v.help })), passes: r.passes.length, incomplete: r.incomplete.length } }"""
TARGETS = """() => { const out = [];
  for (const el of document.querySelectorAll('a[href], button, input, select, textarea, [role=button], [tabindex]:not([tabindex="-1"])')) {
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    if (r.width === 0 || r.height === 0 || s.visibility === 'hidden' || s.display === 'none' || el.disabled) continue;
    if (el.type === 'hidden' || (el.type === 'file' && s.opacity === '0')) continue;
    out.push([Math.round(r.width), Math.round(r.height)]); }
  return out }"""


def main():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lang in ("zh", "en"):
            for route in ROUTES:
                ctx = context(b, lang=lang, route=route)
                ctx.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
                page = ctx.new_page()
                page.goto(BASE + route, wait_until="load")
                settled(page, route)
                page.wait_for_timeout(1200)
                page.add_script_tag(content=AXE)
                res = page.evaluate(RUN)
                t = page.evaluate(TARGETS)
                res["targets"] = {"n": len(t), "under24": sum(min(w, h) < 24 for w, h in t), "under44": sum(min(w, h) < 44 for w, h in t)}
                res["html_lang"] = page.evaluate("document.documentElement.lang")
                out[f"{lang} {route}"] = res
                print(lang, route, [(v["id"], v["nodes"]) for v in res["violations"]], res["targets"], res["html_lang"], file=sys.stderr)
                ctx.close()
        b.close()
    save("e04_access.json", out)


if __name__ == "__main__":
    main()
