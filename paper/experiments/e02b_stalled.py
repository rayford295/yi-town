"""E2b: the same block list as E2, but the blocked hosts never answer (a refused request fails at
once; a filtered one hangs). For each route: time until the view renders, and whether the
browser's load event arrives within 15 seconds, with the hosts open and with them stalled.

python3 e02b_stalled.py  ->  results/e02b_stalled.json
"""
import statistics, sys
from playwright.sync_api import sync_playwright
from browser import BASE, ROUTES, context, save, settled
from e02_network import blocked


def once(b, route, stalled):
    ctx = context(b, route=route)
    if stalled:
        ctx.route(lambda u: blocked(u), lambda r: None)          # held open, never answered
    page = ctx.new_page()
    page.goto(BASE + route, wait_until="commit")
    ok = settled(page, route, 15000)
    ready = page.evaluate("performance.now()")
    try:
        page.wait_for_load_state("load", timeout=15000); loaded = page.evaluate("performance.timing.loadEventStart - performance.timing.navigationStart")
    except Exception:
        loaded = None
    fonts = page.evaluate("[...document.fonts].filter((f) => f.status === 'loaded').length")
    ctx.close()
    return {"ok": ok, "ready": ready, "load": loaded, "fonts": fonts}


def main():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for route in ROUTES:
            row = {}
            for cond in ("open", "stalled"):
                runs = [once(b, route, cond == "stalled") for _ in range(3)]
                row[cond] = {"rendered": all(r["ok"] for r in runs), "ready": statistics.median(r["ready"] for r in runs),
                             "load_fired": sum(r["load"] is not None for r in runs), "fonts": max(r["fonts"] for r in runs)}
            out[route] = row
            print(route, row, file=sys.stderr)
        b.close()
    save("e02b_stalled.json", out)


if __name__ == "__main__":
    main()
