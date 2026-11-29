"""E3: the town's frame times while walking, as the CPU is slowed.

The player walks a square (arrow keys held for 2.5 s each way) for ten seconds at CPU slow-down
factors 1, 4 and 6, at phone size and density; the intervals between animation frames are kept.
This is a desktop Chromium rendering in software, slowed: it orders the conditions and shows
whether the loop has headroom, and it is not a measurement of any phone.

python3 e03_frames.py  ->  results/e03_frames.json
"""
import statistics, sys
from playwright.sync_api import sync_playwright
from browser import BASE, context, save, settled

RATES = [1, 4, 6]
RUNS = 3
RECORD = "window.__f = []; let last = performance.now(); const tick = (t) => { window.__f.push(t - last); last = t; requestAnimationFrame(tick) }; requestAnimationFrame(tick);"


def main():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for route in ("/town", "/journey"):                  # the list view is the still comparison
            for rate in RATES:
                runs = []
                for _ in range(RUNS):
                    ctx = context(b, route=route)
                    ctx.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
                    page = ctx.new_page()
                    page.goto(BASE + route, wait_until="load"); settled(page, route); page.wait_for_timeout(1500)
                    cdp = ctx.new_cdp_session(page)
                    cdp.send("Emulation.setCPUThrottlingRate", {"rate": rate})
                    page.evaluate(RECORD)
                    for key in ("ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp"):
                        page.keyboard.down(key); page.wait_for_timeout(2500); page.keyboard.up(key)
                    f = sorted(page.evaluate("window.__f")[5:])
                    runs.append({"frames": len(f), "median": statistics.median(f), "p95": f[int(len(f) * 0.95)], "p99": f[int(len(f) * 0.99)],
                                 "over33": sum(x > 33.4 for x in f) / len(f), "over50": sum(x > 50 for x in f) / len(f)})
                    ctx.close()
                out[f"{route} x{rate}"] = {k: statistics.median(r[k] for r in runs) for k in runs[0]}
                print(route, rate, out[f"{route} x{rate}"], file=sys.stderr)
        b.close()
    save("e03_frames.json", out)


if __name__ == "__main__":
    main()
