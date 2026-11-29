"""E5: does each page fit, at six widths and in both languages?

For every route x language x width: whether the page scrolls sideways, how many visible elements
reach past the right edge, how many text boxes cut their text off, and the page's height. The
Chinese and English renderings of one page are then compared.

python3 e05_layout.py  ->  results/e05_layout.json
"""
import sys
from playwright.sync_api import sync_playwright
from browser import BASE, ROUTES, context, save, settled

WIDTHS = [320, 360, 390, 430, 768, 1280]
MEASURE = """() => { const W = document.documentElement.clientWidth; let past = 0, cut = 0, small = 0, texts = 0;
  for (const el of document.querySelectorAll('#app *')) {
    const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect(); if (r.width === 0 || r.height === 0) continue;
    const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (r.right > W + 1 && r.left < W && s.position !== 'fixed' && !el.closest('canvas, .leaflet-container, [aria-hidden=true]')) past++;
    if (own) { texts++; if (parseFloat(s.fontSize) < 12) small++;
      if ((s.overflow === 'hidden' || s.overflowX === 'hidden') && (el.scrollWidth > el.clientWidth + 1) && s.textOverflow !== 'ellipsis') cut++; } }
  return { sideways: document.documentElement.scrollWidth > W + 1, past, cut, small, texts, height: document.documentElement.scrollHeight,
           chars: (document.querySelector('#view')?.innerText || '').length } }"""


def main():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for lang in ("zh", "en"):
            for route in ROUTES:
                for w in WIDTHS:
                    ctx = context(b, lang=lang, route=route, viewport={"width": w, "height": 844 if w < 700 else 900},
                                  is_mobile=w < 700, has_touch=w < 700, device_scale_factor=2)
                    ctx.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
                    page = ctx.new_page()
                    page.goto(BASE + route, wait_until="load")
                    settled(page, route)
                    page.wait_for_timeout(700)
                    out[f"{lang} {route} {w}"] = page.evaluate(MEASURE)
                    ctx.close()
                print(lang, route, [(w, out[f"{lang} {route} {w}"]["sideways"], out[f"{lang} {route} {w}"]["past"], out[f"{lang} {route} {w}"]["cut"]) for w in WIDTHS], file=sys.stderr)
        b.close()
    save("e05_layout.json", {"widths": WIDTHS, "cells": out})


if __name__ == "__main__":
    main()
