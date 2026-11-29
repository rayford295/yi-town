"""E1: how long a first visit and a return visit take on a phone-sized browser, by network.

Chromium's own throttling shapes the link and slows the CPU four times; the build is served from
this machine, so the numbers are of the site's weight and structure, not of GitHub Pages or of a
real radio. Requests to other hosts are refused here (E2 lists them), which keeps runs repeatable.

python3 e01_load.py  ->  results/e01_load.json
"""
import statistics, sys
from playwright.sync_api import sync_playwright
from browser import BASE, context, save, settled

# name: (down kbit/s, up kbit/s, round trip ms). The 4G rows are Lighthouse's presets.
NETS = {"wifi": (30000, 15000, 2), "4g": (9000, 9000, 170), "slow-4g": (1600, 750, 150), "3g": (400, 400, 400)}
ROUTES = ["/", "/town", "/map", "/ring", "/clinic", "/trip", "/ask"]
RUNS = 5
OBSERVE = """
window.__m = {};
new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.name === 'first-contentful-paint') window.__m.fcp = e.startTime; }).observe({ type: 'paint', buffered: true });
new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__m.lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true });
"""


def visit(ctx, route, net):
    page = ctx.new_page()
    cdp = ctx.new_cdp_session(page)
    cdp.send("Network.enable")
    down, up, rtt = NETS[net]
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": rtt, "downloadThroughput": down * 125, "uploadThroughput": up * 125})
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    got = {"bytes": 0, "requests": 0}
    cdp.on("Network.loadingFinished", lambda e: got.update(bytes=got["bytes"] + e["encodedDataLength"], requests=got["requests"] + 1))
    page.add_init_script(OBSERVE)
    page.goto(BASE + route, wait_until="commit", timeout=120000)
    ok = settled(page, route, 120000)
    ready = page.evaluate("performance.now()")
    try:
        page.wait_for_load_state("networkidle", timeout=120000)
    except Exception:
        pass
    m = page.evaluate("window.__m")
    out = {"ok": ok, "ready": ready, "fcp": m.get("fcp"), "lcp": m.get("lcp"), "bytes": got["bytes"], "requests": got["requests"]}
    page.close()
    return out


def main():
    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for net in NETS:
            for route in ROUTES:
                for run in range(RUNS):
                    # First visit: nothing cached, no service worker yet.
                    ctx = context(b, route=route, service_workers="allow")
                    ctx.route(lambda url: not url.startswith(BASE), lambda r: r.abort())
                    first = visit(ctx, route, net)
                    # Let the service worker finish installing, off the clock, then come back.
                    page = ctx.new_page()
                    page.goto(BASE + "/", wait_until="load")
                    try:
                        page.wait_for_function("navigator.serviceWorker.controller !== null || navigator.serviceWorker.ready.then(() => true)", timeout=30000)
                        page.wait_for_timeout(1500)
                    except Exception:
                        pass
                    page.close()
                    again = visit(ctx, route, net)
                    ctx.close()
                    rows.append({"net": net, "route": route, "run": run, "first": first, "return": again})
                    print(net, route, run, round(first["ready"]), round(again["ready"]), first["bytes"], again["bytes"], file=sys.stderr)
        b.close()
    med = lambda xs: statistics.median([x for x in xs if x is not None]) if any(x is not None for x in xs) else None
    summary = {}
    for net in NETS:
        for route in ROUTES:
            rs = [r for r in rows if r["net"] == net and r["route"] == route]
            summary[f"{net} {route}"] = {v: {k: med([r[v][k] for r in rs]) for k in ("ready", "fcp", "lcp", "bytes", "requests")} for v in ("first", "return")}
    save("e01_load.json", {"nets": NETS, "cpu": 4, "runs": RUNS, "summary": summary, "rows": rows})


if __name__ == "__main__":
    main()
