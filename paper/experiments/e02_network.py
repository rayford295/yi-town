"""E2: which other hosts each page calls, and what is left of the page when they do not answer.

Three conditions per route, on a first visit with nothing cached:
  open     every request allowed; the hosts contacted are recorded
  blocked  requests to a list of hosts unreachable from mainland China are refused
  alone    every request to another host is refused
Then, after one online visit to the front page has installed the service worker:
  offline  the network is switched off and every route is opened again

A page "holds" when its view renders, no script error is thrown, and no image of its own is broken.

python3 e02_network.py  ->  results/e02_network.json
"""
import re, sys
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from browser import BASE, ROUTES, context, save, settled

# Suffixes of hosts that do not resolve or connect from mainland networks (Google, YouTube and
# their asset hosts). A stand-in for the real thing, which this experiment could not run from there.
BLOCKED = ("google.com", "googleapis.com", "gstatic.com", "youtube.com", "youtube-nocookie.com", "ytimg.com", "googlevideo.com", "ggpht.com", "doubleclick.net")
host = lambda u: urlparse(u).hostname or ""
blocked = lambda u: any(host(u) == s or host(u).endswith("." + s) for s in BLOCKED)
STATE = """() => { const v = document.querySelector('#view');
  const imgs = [...document.images].filter((i) => i.complete && i.currentSrc);
  return { text: v ? v.innerText.trim().length : 0, canvases: document.querySelectorAll('canvas').length,
           broken: imgs.filter((i) => i.naturalWidth === 0).map((i) => new URL(i.currentSrc).hostname),
           frames: [...document.querySelectorAll('iframe')].map((f) => { try { return new URL(f.src).hostname } catch (e) { return '' } }) } }"""


def look(ctx, route):
    page = ctx.new_page()
    seen, failed, errors = {}, [], []
    page.on("request", lambda r: seen.__setitem__(host(r.url), seen.get(host(r.url), 0) + 1))
    page.on("requestfailed", lambda r: failed.append(host(r.url)))
    page.on("pageerror", lambda e: errors.append(str(e)[:120]))
    try:
        page.goto(BASE + route, wait_until="load", timeout=45000)
        ok = settled(page, route, 15000)
    except Exception as e:
        ok = False; errors.append("navigation: " + str(e)[:80])
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    page.wait_for_timeout(800)
    try:
        st = page.evaluate(STATE)
    except Exception:
        st = {"text": 0, "canvases": 0, "broken": [], "frames": []}
    page.close()
    third = {h: n for h, n in seen.items() if h and h != "localhost"}
    return {"rendered": ok, "errors": errors, "third_party": third, "failed": sorted(set(failed)), **st,
            "holds": bool(ok and not errors and not [b for b in st["broken"] if b == "localhost"] and (st["text"] > 0 or st["canvases"] > 0))}


def main():
    out = {"blocked_suffixes": BLOCKED, "routes": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for route in ROUTES:
            row = {}
            for cond in ("open", "blocked", "alone"):
                ctx = context(b, route=route)
                if cond == "blocked":
                    ctx.route(lambda u: blocked(u), lambda r: r.abort())
                if cond == "alone":
                    ctx.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
                row[cond] = look(ctx, route)
                ctx.close()
            out["routes"][route] = row
            print(route, {c: row[c]["holds"] for c in row}, sorted(row["open"]["third_party"]), file=sys.stderr)
        # Offline, after one visit.
        ctx = context(b, service_workers="allow")
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.evaluate("navigator.serviceWorker.ready.then(() => true)")
        page.wait_for_timeout(4000)                      # the precache finishes
        page.close()
        ctx.set_offline(True)
        for route in ROUTES:
            ctx.add_init_script(f"try{{sessionStorage.setItem('yi.door','{route}')}}catch(e){{}}")
            out["routes"][route]["offline"] = look(ctx, route)
            print("offline", route, out["routes"][route]["offline"]["holds"], out["routes"][route]["offline"]["errors"][:1], file=sys.stderr)
        ctx.close()
        b.close()
    save("e02_network.json", out)


if __name__ == "__main__":
    main()
