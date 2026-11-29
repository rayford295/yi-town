"""Shared set-up for the browser experiments: a phone-sized Chromium on the production build.

Start the build first, from the repository root:  npm run build && npx vite preview --port 4173
The page state is seeded the way a returning player's device would hold it (the door passed,
a player picked, every level cleared), so each route renders its own page and not a redirect.
No experiment submits a form, and requests to the site's two servers are refused.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = HERE / "results"
BASE = "http://localhost:4173"
LEVELS = ["met", "map", "tattoo", "moments", "gomoku", "songs", "stars", "poems", "ring"]
ROUTES = ["/", "/town", "/journey", "/met", "/map", "/tattoo", "/moments", "/gomoku", "/songs", "/stars",
          "/poems", "/ring", "/letter", "/birthday", "/wedding", "/sync", "/cs", "/sz", "/clinic", "/trip", "/ask"]
GROUP = {"/": "front", "/town": "town", "/journey": "town", "/sync": "town", "/birthday": "ceremony", "/wedding": "ceremony",
         "/letter": "ceremony", "/cs": "days", "/sz": "days", "/clinic": "later", "/trip": "later", "/ask": "later"}
PHONE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True,
             user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
OWN_SERVERS = ("workers.dev",)


def seed(lang="zh", route=None, player="jingyi"):
    store = {"yi.gate.2": "1", "yi.player": player, "yi.lang": lang,
             "yi.quest.jingyi": json.dumps({"cleared": LEVELS}), "yi.quest.yifan": json.dumps({"cleared": LEVELS}),
             "yi.birthday.jingyi": "1", "yi.birthday.yifan": "1"}
    js = "".join(f"try{{localStorage.setItem({json.dumps(k)},{json.dumps(v)})}}catch(e){{}};" for k, v in store.items())
    if route:
        js += f"try{{sessionStorage.setItem('yi.door',{json.dumps(route)})}}catch(e){{}};"
    return js


def context(browser, lang="zh", route=None, service_workers="block", **over):
    ctx = browser.new_context(**{**PHONE, **over}, service_workers=service_workers, locale="zh-CN" if lang == "zh" else "en-US")
    ctx.add_init_script(seed(lang, route))
    ctx.route(lambda url: any(h in url for h in OWN_SERVERS), lambda r: r.abort())
    return ctx


def settled(page, route, timeout=20000):
    """True when the route's own view has rendered something."""
    try:
        page.wait_for_function("() => { const v = document.querySelector('#view'); return v && v.children.length > 0 }", timeout=timeout)
        return True
    except Exception:
        return False


def save(name, data):
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
