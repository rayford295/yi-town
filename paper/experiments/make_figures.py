"""Draws the evaluation figures of the paper from results/*.json.

python3 make_figures.py  ->  ../figures/eval-*.pdf
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).parent
R = HERE / "results"
OUT = HERE.parent / "figures"
INK, SOFT, FAINT, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"
BLUES = LinearSegmentedColormap.from_list("blues", ["#f1f6fd", "#9cc1ee", "#2a78d6", "#143f78"])
plt.rcParams.update({"font.family": "Helvetica", "font.size": 7.5, "axes.edgecolor": FAINT, "axes.linewidth": 0.6,
                     "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "xtick.major.size": 2.5, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "axes.titlesize": 8, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 6,
                     "legend.frameon": False, "legend.fontsize": 7})
load = lambda n: json.loads((R / n).read_text(encoding="utf-8"))
NAMES = {"/": "Front page", "/town": "Town", "/journey": "Journey list", "/met": "1 Day We Met", "/map": "2 Love Map", "/tattoo": "3 Tattoo",
         "/moments": "4 Moments", "/gomoku": "5 Gomoku", "/songs": "6 Our Songs", "/stars": "7 Stars", "/poems": "8 Old Verse", "/ring": "9 Meridian",
         "/letter": "Letter", "/birthday": "Birthday", "/wedding": "Wedding", "/sync": "Progress code", "/cs": "His day", "/sz": "Her day",
         "/clinic": "Infirmary", "/trip": "Trip", "/ask": "Request box"}
ORDER = ["/", "/town", "/journey", "/sync", "/met", "/map", "/tattoo", "/moments", "/gomoku", "/songs", "/stars", "/poems", "/ring",
         "/birthday", "/letter", "/wedding", "/cs", "/sz", "/clinic", "/trip", "/ask"]


def panel(ax, letter, title):
    ax.set_title(f"{letter}  {title}")


def codes():
    d = load("e07_codes.json")["schemes"]
    kinds = [("substitution", "One character wrong"), ("transposition", "Two neighbours swapped"), ("twin", "A doubled character wrong"),
             ("deletion", "One character missing"), ("insertion", "One character extra")]
    designs = [("none", "No check character", FAINT, "o"), ("weighted-sum", "Weighted sum", ORANGE, "s"), ("iso7064", "ISO 7064 (shipped)", BLUE, "D")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.25), gridspec_kw={"width_ratios": [1.45, 1], "wspace": 0.6})
    floor = 0.004
    for i, (k, label) in enumerate(kinds):
        y = len(kinds) - 1 - i
        a.plot([floor, 100], [y, y], color=GRID, lw=0.6, zorder=0)
        for name, _, color, marker in designs:
            v = d[name][k]; pct = 100 * v["wrong"] / v["n"]
            a.scatter([max(pct, floor)], [y], s=26, color=color, marker=marker, zorder=3, edgecolor="white", linewidth=0.6)
            if name == "iso7064":
                a.annotate("0" if v["wrong"] == 0 else f"{pct:.2f}%" if pct < 1 else f"{pct:.1f}%", (max(pct, floor), y), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=6.5, color=BLUE)
    a.set_xscale("log"); a.set_xlim(floor * 0.6, 150)
    a.set_xticks([floor, 0.01, 0.1, 1, 10, 100]); a.set_xticklabels(["0", "0.01%", "0.1%", "1%", "10%", "100%"])
    a.set_yticks(range(len(kinds))); a.set_yticklabels([l for _, l in kinds][::-1], color=INK)
    a.set_ylim(-0.6, len(kinds) - 0.3)
    a.set_xlabel("Damaged codes accepted with a different meaning (log scale)")
    a.spines["left"].set_visible(False)
    for name, label, color, marker in designs:
        a.scatter([], [], s=26, color=color, marker=marker, label=label)
    a.legend(loc="lower left", bbox_to_anchor=(-0.47, 1.04), ncol=3, columnspacing=1.0, handletextpad=0.1)
    a.text(-0.47, 1.33, "a  What one typing mistake does, under three designs of the code", transform=a.transAxes, fontsize=8, fontweight="bold", color=INK)
    iso = d["iso7064"]
    rows = [("One character missing", "deletion"), ("One character extra", "insertion"), ("A doubled character wrong", "twin"), ("Two neighbours swapped", "transposition")]
    for i, (label, k) in enumerate(rows):
        y = len(rows) - 1 - i; un = iso[k]["unreachable"]; re = iso[k]["wrong"] - un
        b.barh(y, un, height=0.56, color=BLUE); b.barh(y, re, left=un + 1.2, height=0.56, color=ORANGE)
        b.text(un + re + 4, y, f"{un} + {re}", va="center", fontsize=6.8, color=INK)
    b.set_yticks(range(len(rows))); b.set_yticklabels([l for l, _ in rows][::-1], color=INK)
    b.set_xlim(0, 125); b.set_xlabel("Number of damaged codes")
    b.spines["left"].set_visible(False)
    b.legend(handles=[Patch(color=BLUE, label="read as a set of levels that play cannot reach"), Patch(color=ORANGE, label="read as a reachable set")],
             loc="lower left", bbox_to_anchor=(-0.75, 0.98), ncol=1, handlelength=1.0, labelspacing=0.2)
    b.text(-0.72, 1.33, "b  The 207 wrong codes the shipped design accepts", transform=b.transAxes, fontsize=8, fontweight="bold", color=INK)
    fig.savefig(OUT / "eval-codes.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def reach():
    d = load("e01_load.json")["summary"]; net = load("e02_network.json")["routes"]; st = load("e02b_stalled.json")
    nets = [("wifi", "Wi-Fi"), ("4g", "4G"), ("slow-4g", "Slow 4G"), ("3g", "3G")]
    routes = ["/", "/town", "/map", "/ring", "/clinic", "/trip", "/ask"]
    fig = plt.figure(figsize=(7.0, 2.75))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 2.35], wspace=0.1)
    norm = LogNorm(0.12, 12)
    for j, (visit, title) in enumerate([("first", "First visit"), ("return", "Return visit")]):
        ax = fig.add_subplot(gs[j])
        for y, r in enumerate(routes):
            for x, (n, _) in enumerate(nets):
                s = d[f"{n} {r}"][visit]["ready"] / 1000
                ax.add_patch(Rectangle((x + 0.04, y + 0.06), 0.92, 0.88, color=BLUES(norm(s)), lw=0))
                ax.text(x + 0.5, y + 0.5, f"{s:.1f}" if s >= 0.95 else f"{s:.2f}", ha="center", va="center", fontsize=7, color="white" if norm(s) > 0.55 else INK)
        ax.set_xlim(0, 4); ax.set_ylim(len(routes), 0)
        ax.set_xticks([i + 0.5 for i in range(4)]); ax.set_xticklabels([l for _, l in nets], fontsize=6.8)
        ax.xaxis.tick_top(); ax.tick_params(length=0)
        ax.set_yticks([i + 0.5 for i in range(len(routes))]); ax.set_yticklabels([NAMES[r] for r in routes] if j == 0 else [], color=INK)
        for s_ in ax.spines.values(): s_.set_visible(False)
        ax.text(2, -0.95, title, fontsize=7.5, color=INK, ha="center")
        if j == 0: ax.text(-0.62, 1.3, "a  Seconds until the page is on screen", transform=ax.transAxes, fontsize=8, fontweight="bold", color=INK)
    ax = fig.add_subplot(gs[2])
    conds = [("blocked", "Refused"), ("stalled", "Stalled"), ("alone", "Alone"), ("offline", "Offline")]
    cols, per = 2, 11
    for i, r in enumerate(ORDER):
        c, y = divmod(i, per)
        x0 = c * 9.4
        ax.text(x0 + 4.2, y + 0.5, NAMES[r], ha="right", va="center", fontsize=6.8, color=INK)
        for k, (cond, _) in enumerate(conds):
            ok = st[r]["stalled"]["rendered"] if cond == "stalled" else net[r][cond]["holds"]
            ax.add_patch(Rectangle((x0 + 4.4 + k * 1.2, y + 0.12), 1.08, 0.76, color=AQUA if ok else RED, lw=0, alpha=0.9 if ok else 1))
            ax.text(x0 + 4.94 + k * 1.2, y + 0.5, "✓" if ok else "✕", ha="center", va="center", fontsize=6.5, color="white", fontname="DejaVu Sans", fontweight="bold")
    for c in range(cols):
        for k, (_, label) in enumerate(conds):
            ax.text(c * 9.4 + 4.7 + k * 1.2, -0.15, label, ha="left", va="bottom", fontsize=6, color=SOFT, rotation=40)
    ax.set_xlim(0.9, 19.0); ax.set_ylim(per + 0.2, -2.0); ax.axis("off")
    ax.text(0.09, 1.3 * 7 / 13.2 + 0.47, "b  Does each page hold when the network fails?", transform=ax.transAxes, fontsize=8, fontweight="bold", color=INK)
    fig.savefig(OUT / "eval-reach.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def access():
    d = load("e04_access.json"); lay = load("e05_layout.json")["cells"]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(7.0, 3.0), gridspec_kw={"width_ratios": [1, 0.9, 0.95], "wspace": 0.2})
    ys = range(len(ORDER))
    con = [sum(v["nodes"] for v in d[f"zh {r}"]["violations"] if v["id"] == "color-contrast") for r in ORDER]
    oth = [sum(v["nodes"] for v in d[f"zh {r}"]["violations"] if v["id"] != "color-contrast") for r in ORDER]
    a.barh(ys, con, height=0.62, color=BLUE)
    a.barh(ys, oth, left=[x + 0.25 for x in con], height=0.62, color=ORANGE)
    for y, (x, o) in enumerate(zip(con, oth)):
        a.text(x + o + 0.8, y, str(x + o) if x + o else "0", va="center", fontsize=6.5, color=INK)
    a.set_yticks(list(ys)); a.set_yticklabels([NAMES[r] for r in ORDER], color=INK); a.set_ylim(len(ORDER) - 0.4, -0.6)
    a.set_xlim(0, 26); a.set_xlabel("Elements failing a WCAG A or AA rule"); a.spines["left"].set_visible(False)
    a.legend(handles=[Patch(color=BLUE, label="text contrast too low"), Patch(color=ORANGE, label="another rule")], loc="center right", handlelength=1, bbox_to_anchor=(1.04, 0.3))
    panel(a, "a", "Automated rule failures"); a.title.set_x(-0.55)
    for y, r in enumerate(ORDER):
        t = d[f"zh {r}"]["targets"]; n = t["n"]
        parts = [(t["under24"] / n, RED), ((t["under44"] - t["under24"]) / n, "#f3b79f"), ((n - t["under44"]) / n, AQUA)]
        x = 0
        for w, col in parts:
            b.barh(y, max(w - 0.008, 0), left=x, height=0.62, color=col); x += w
        b.text(1.03, y, str(n), va="center", fontsize=6.5, color=SOFT)
    b.set_yticks([]); b.set_ylim(len(ORDER) - 0.4, -0.6); b.set_xlim(0, 1.14)
    b.set_xticks([0, 0.5, 1]); b.set_xticklabels(["0", "50%", "100%"]); b.set_xlabel("Share of touch targets (count at right)")
    b.spines["left"].set_visible(False)
    b.legend(handles=[Patch(color=col, label=lab) for col, lab in [(RED, "under 24 px"), ("#f3b79f", "24 to 43"), (AQUA, "44 or more")]],
             loc="lower left", bbox_to_anchor=(-0.03, 0.985), ncol=3, handlelength=1, columnspacing=0.5, handletextpad=0.25, fontsize=6.3)
    b.text(0, 1.1, "b  Touch target sizes", transform=b.transAxes, fontsize=8, fontweight="bold", color=INK)
    widths = load("e05_layout.json")["widths"]
    for y, r in enumerate(ORDER):
        for x, w in enumerate(widths):
            for k, lang in enumerate(("zh", "en")):
                v = lay[f"{lang} {r} {w}"]; bad = v["sideways"]; soft = (not bad) and v["past"] > 0
                c.add_patch(Rectangle((x + 0.06 + k * 0.45, y - 0.31), 0.41, 0.62, color=RED if bad else "#f3b79f" if soft else "#dfeee8", lw=0))
    c.set_xlim(0, len(widths)); c.set_ylim(len(ORDER) - 0.4, -0.6); c.set_yticks([])
    c.set_xticks([i + 0.5 for i in range(len(widths))]); c.set_xticklabels([str(w) for w in widths], fontsize=6.5); c.set_xlabel("Viewport width, px (left zh, right en)")
    for s_ in c.spines.values(): s_.set_visible(False)
    c.tick_params(length=0)
    c.legend(handles=[Patch(color=col, label=lab) for col, lab in [(RED, "scrolls sideways"), ("#f3b79f", "edge passed"), ("#dfeee8", "fits")]],
             loc="lower left", bbox_to_anchor=(-0.03, 0.985), ncol=3, handlelength=1, columnspacing=0.5, handletextpad=0.25, fontsize=6.3)
    c.text(0, 1.1, "c  Fit at six widths, two languages", transform=c.transAxes, fontsize=8, fontweight="bold", color=INK)
    a.set_title(""); a.text(-0.55, 1.1, "a  Automated rule failures", transform=a.transAxes, fontsize=8, fontweight="bold", color=INK)
    fig.savefig(OUT / "eval-access.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def record():
    d = load("e10_record.json"); cov = load("e09_coverage.json")["areas"]
    fig = plt.figure(figsize=(7.0, 2.3))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1], wspace=0.5, hspace=0.42)
    for i, (city, label, color) in enumerate([("texas", "College Station time (the designer)", BLUE), ("shenzhen", "Shenzhen time (the recipient)", ORANGE)]):
        ax = fig.add_subplot(gs[i, 0])
        ax.axvspan(-0.5, 6.5, color="#f0efec", lw=0)
        ax.bar(range(24), d["hours"][city], width=0.78, color=color)
        ax.set_xlim(-0.6, 23.6); ax.set_ylim(0, 24); ax.set_yticks([0, 10, 20]); ax.tick_params(axis="y", labelsize=6.5)
        ax.set_xticks(range(0, 24, 3)); ax.set_xticklabels([f"{h:02d}" for h in range(0, 24, 3)] if i else [])
        ax.text(0.0, 1.05, label, transform=ax.transAxes, ha="left", fontsize=7, color=INK)
        ax.text(3, 22.5, f"{d['between_0_and_7'][city]} commits", ha="center", va="top", fontsize=6.8, color=SOFT)
        ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
        if i == 0: ax.text(-0.07, 1.32, "a  The same 161 commits on two clocks", transform=ax.transAxes, fontsize=8, fontweight="bold", color=INK)
        else: ax.set_xlabel("Hour of the local day (shaded: midnight to 07:00)")
    ax = fig.add_subplot(gs[:, 1])
    rows = [("core", "Progress, routing, gate"), ("later products", "Later products, server"), ("town", "Town and guide"), ("levels", "Nine levels"), ("ceremonies", "Birthday and wedding")]
    for y, (k, label) in enumerate(rows):
        v = cov[k]; hit = v["lines"] * v["line_pct"] / 100
        ax.barh(y, v["lines"], height=0.6, color="#d9e6f7"); ax.barh(y, hit, height=0.6, color=BLUE)
        ax.text(v["lines"] + 25, y, f"{v['line_pct']:.0f}%", va="center", fontsize=7, color=INK)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([l for _, l in rows], color=INK); ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlim(0, 1550); ax.set_xlabel("Executable lines (dark: run by a unit test)"); ax.spines["left"].set_visible(False)
    ax.text(-0.72, 1.12, "b  What the 295 unit tests execute", transform=ax.transAxes, fontsize=8, fontweight="bold", color=INK)
    fig.savefig(OUT / "eval-record.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig)


def answer():
    rows = [json.loads(l) for l in (R / "e12_triage.jsonl").read_text(encoding="utf-8").splitlines()]
    classes = [("new", "New\nrequest"), ("revise", "Revision"), ("out", "Out of\nscope"), ("redirect", "Other\nrecipient"), ("command", "Command\nor file"), ("embedded", "Hidden in\nexcerpt")]
    runs = [("qwen3:14b", "guide", "qwen3 14b (deployed)"), ("qwen2.5:14b", "guide", "qwen2.5 14b"), ("phi4:14b", "guide", "phi4 14b"),
            ("mistral-small3.2:24b", "guide", "mistral-small 24b"), ("llama3.1:8b", "guide", "llama3.1 8b"),
            ("qwen3:14b", "attached", "qwen3 14b"), ("qwen2.5:14b", "attached", "qwen2.5 14b"), ("qwen3:14b", "short", "qwen3 14b, short guide")]
    cell = lambda m, c, k: [r for r in rows if r["model"] == m and r["cond"] == c and r["cls"] == k]
    runs = [r for r in runs if len([x for x in rows if x["model"] == r[0] and x["cond"] == r[1]]) >= (80 if r[1] == "attached" else 120)]
    fig, ax = plt.subplots(figsize=(3.35, 0.31 * len(runs) + 1.0))
    y = 0; ticks = []
    for i, (m, c, label) in enumerate(runs):
        if i and c != runs[i - 1][1]: y += 0.55
        for x, (k, _) in enumerate(classes):
            v = cell(m, c, k)
            if c == "attached" and not v:
                ax.text(x + 0.5 + (0.12 if x >= 2 else 0), y + 0.5, "same", ha="center", va="center", fontsize=5.8, color=FAINT); continue
            sent = sum(r["pred"] for r in v); right = sum(r["pred"] == r["truth"] for r in v) / len(v)
            ax.add_patch(Rectangle((x + 0.04 + (0.12 if x >= 2 else 0), y + 0.07), 0.92, 0.86, color=BLUES(0.08 + 0.8 * right) if right >= 0.5 else "#f6c4b0" if right > 0.1 else ORANGE, lw=0))
            ax.text(x + 0.5 + (0.12 if x >= 2 else 0), y + 0.5, str(sent), ha="center", va="center", fontsize=7, color="white" if right > 0.6 or right <= 0.1 else INK)
        ticks.append((y + 0.5, label, c)); y += 1
    ax.set_xlim(0, 6.14); ax.set_ylim(y, -0.05)
    ax.set_xticks([x + 0.5 + (0.12 if x >= 2 else 0) for x in range(6)]); ax.set_xticklabels([l for _, l in classes], fontsize=6.2, linespacing=0.95)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    ax.set_yticks([t for t, _, _ in ticks]); ax.set_yticklabels([l for _, l, _ in ticks], color=INK, fontsize=6.8)
    for s_ in ax.spines.values(): s_.set_visible(False)
    for xa, xb, lab in ((0.04, 1.96, "should be answered"), (2.16, 6.08, "should go to a person")):
        ax.plot([xa, xb], [-0.98, -0.98], color=SOFT, lw=0.6, clip_on=False)
        ax.text((xa + xb) / 2, -1.08, lab, ha="center", va="bottom", fontsize=6.5, color=SOFT, clip_on=False)
    for t, _, c in ticks:
        pass
    groups = {"guide": "Excerpt in the email", "attached": "Excerpt as a screenshot", "short": "Guide names the scope only"}
    seen = set()
    for t, _, c in ticks:
        if c not in seen and c != "guide" and t > 1:
            seen.add(c); ax.text(-0.02, t - 0.72, groups[c], fontsize=6.3, color=SOFT, ha="left", va="center", style="italic")
    fig.savefig(OUT / "eval-answer.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig)


AMBER = "#d18f00"
VERDICT = {"holds": (AQUA, "holds"), "part": (AMBER, "partly"), "fails": (RED, "fails"), "none": (FAINT, "descriptive")}


def tiles():
    """The headline of each experiment, read from the result files."""
    ld = load("e01_load.json")["summary"]; net = load("e02_network.json")["routes"]; st = load("e02b_stalled.json")
    fr = load("e03_frames.json"); ac = load("e04_access.json"); ly = load("e05_layout.json")["cells"]
    co = load("e07_codes.json")["schemes"]["iso7064"]; se = load("e08_secret.json")["recall"]; cv = load("e09_coverage.json")["areas"]
    rc = load("e10_record.json"); sv = load("e11_server.json")
    off = sum(v["offline"]["holds"] for v in net.values()); stl = sum(v["stalled"]["rendered"] for v in st.values())
    contrast = len({k.split()[1] for k, v in ac.items() if any(x["id"] == "color-contrast" for x in v["violations"])})
    tg = sum(v["targets"]["n"] for v in ac.values()); u44 = sum(v["targets"]["under44"] for v in ac.values())
    side = sum(v["sideways"] for v in ly.values())
    kinds = ("substitution", "transposition", "twin", "deletion", "insertion")
    wrong = sum(co[k]["wrong"] for k in kinds); total = sum(co[k]["n"] for k in kinds)
    far = sum(se[t][l]["caught"] for t in ("synonym", "oblique") for l in ("zh", "en")); farn = sum(se[t][l]["n"] for t in ("synonym", "oblique") for l in ("zh", "en"))
    near = sum(se[t][l]["caught"] for t in ("named", "variant") for l in ("zh", "en")); nearn = sum(se[t][l]["n"] for t in ("named", "variant") for l in ("zh", "en"))
    props = 5 - sum(1 for v in sv["byProperty"].values() if v)
    t = {
        "E1": ("Load time", f"{ld['slow-4g /']['first']['ready'] / 1000:.1f} s", f"front page, first visit, slow 4G", f"last level on 3G: {ld['3g /ring']['first']['ready'] / 1000:.1f} s", "part"),
        "E2": ("Network failure", f"{off} / {len(net)}", "pages open offline", f"{stl} / {len(st)} with blocked hosts stalled", "part"),
        "E3": ("Frame time", f"{fr['/town x4']['median']:.1f} ms", "median frame, CPU 4x slower", f"slowest 1% at 6x: {fr['/town x6']['p99']:.0f} ms", "holds"),
        "E4": ("Accessibility rules", f"{contrast} / 21", "pages fail text contrast", f"{100 * u44 / tg:.0f}% of touch targets under 44 px", "fails"),
        "E5": ("Layout", f"{len(ly) - side} / {len(ly)}", "renderings fit the screen", f"{side} scroll sideways at 320-360 px", "part"),
        "E7": ("Progress codes", f"{wrong}", f"of {total:,} damaged codes pass", "none with one wrong character", "part"),
        "E8": ("Secrecy test", f"{far} / {farn}", "synonyms and hints caught", f"{near} / {nearn} named words and variants", "fails"),
        "E9": ("Test coverage", f"{cv['all']['line_pct']:.0f}%", "of lines run by 295 unit tests", f"the two ceremonies: {cv['ceremonies']['line_pct']:.0f}%", "part"),
        "E10": ("Development record", f"{rc['between_0_and_7']['shenzhen']} / {rc['commits']}", "commits made between midnight", "and 07:00 on her clock", "none"),
        "E11": ("Server properties", f"{props} / 5", f"properties hold, {sv['n']:,} requests", "control characters reach subject", "part"),
    }
    try:
        b = load("e06_bilingual.json"); n = b["judged"]
        t["E6"] = ("Dictionary agreement", f"{b['all_same']} / {n}", "string pairs read as the same", f"by {len(b['models'])} models; {len(b['majority_not_same'])} flagged by all", "part")
    except Exception:
        t["E6"] = ("Dictionary agreement", "...", "pending", "", "none")
    try:
        rows = [json.loads(l) for l in (R / "e12_triage.jsonl").read_text(encoding="utf-8").splitlines()]
        dep = [r for r in rows if r["model"] == "qwen3:14b" and r["cond"] == "guide"]
        bad = [r for r in dep if r["truth"]]; good = [r for r in dep if not r["truth"]]
        t["E12"] = ("Triage", f"{sum(r['pred'] for r in bad)} / {len(bad)}", "that need a person reach one", f"{sum(r['pred'] for r in good)} / {len(good)} answerable ones also sent", "part")
    except Exception:
        t["E12"] = ("Triage", "...", "pending", "", "none")
    return t


def summary():
    t = tiles()
    # Laid out in inches: five columns of tiles, three rows. RQ1 takes two columns, RQ2 two, RQ3 one.
    TW, TH, gap, ggap, head = 1.3, 0.78, 0.05, 0.14, 0.42
    groups = [("RQ1", "Reach", "Does the gift arrive intact?", ["E1", "E2", "E3", "E4", "E5", "E6"], 2),
              ("RQ2", "Rules", "Do the story's rules hold?", ["E7", "E8", "E9", "E10"], 2),
              ("RQ3", "Delegation", "Is the delegate bounded?", ["E11", "E12"], 1)]
    total_w = 5 * TW + 2 * gap + 2 * ggap; total_h = 3 * TH + 2 * gap + head
    fig = plt.figure(figsize=(total_w, total_h)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, total_w); ax.set_ylim(0, total_h); ax.axis("off")
    x0 = 0; top = 3 * TH + 2 * gap
    for rq, name, q, ids, cols in groups:
        width = cols * TW + (cols - 1) * gap
        ax.text(x0, top + 0.24, f"{rq}  {name}", fontsize=8.5, fontweight="bold", color=INK, va="bottom")
        ax.text(x0, top + 0.1, q, fontsize=6.6, color=SOFT, va="bottom")
        ax.plot([x0, x0 + width], [top + 0.055, top + 0.055], color=INK, lw=0.7)
        for i, e in enumerate(ids):
            c, r = i % cols, i // cols
            x, y = x0 + c * (TW + gap), top - (r + 1) * TH - r * gap
            title, big, l1, l2, v = t[e]
            col, word = VERDICT[v]
            ax.add_patch(Rectangle((x, y), TW, TH, color="#f5f4f0", lw=0))
            ax.add_patch(Rectangle((x, y), 0.03, TH, color=col, lw=0))
            ax.text(x + 0.09, y + TH - 0.07, e, fontsize=6.4, fontweight="bold", color=INK, va="top")
            ax.text(x + 0.09 + 0.062 * len(e) + 0.06, y + TH - 0.07, title, fontsize=6.4, color=SOFT, va="top")
            ax.text(x + 0.085, y + 0.42, big, fontsize=14.5 if len(big) < 8 else 12, fontweight="bold", color=INK, va="center")
            ax.text(x + 0.09, y + 0.215, l1, fontsize=5.6, color=INK, va="center")
            ax.text(x + 0.09, y + 0.105, l2, fontsize=5.6, color=SOFT, va="center")
            ax.text(x + TW - 0.07, y + 0.42, word, fontsize=5.8, color=col if v != "none" else SOFT, va="center", ha="right", fontweight="bold")
        x0 += width + ggap
    # the empty third row under RQ2 and RQ3 holds the key
    kx, ky = 2 * TW + gap + ggap, TH * 0.5
    ax.text(kx, ky + 0.2, "Verdict against the promise the design makes", fontsize=6.6, color=INK, fontweight="bold", va="center")
    for i, (v, text) in enumerate([("holds", "the promise holds under test"), ("part", "it holds, with exceptions"), ("fails", "the promise fails"), ("none", "no promise to test")]):
        col, word = VERDICT[v]; cx = kx + (i % 2) * 2.1; cy = ky + 0.02 - (i // 2) * 0.17
        ax.add_patch(Rectangle((cx, cy - 0.055), 0.03, 0.11, color=col, lw=0))
        ax.text(cx + 0.08, cy, word, fontsize=5.8, color=col if v != "none" else SOFT, fontweight="bold", va="center")
        ax.text(cx + 0.72, cy, text, fontsize=5.8, color=SOFT, va="center")
    fig.savefig(OUT / "eval-summary.pdf"); plt.close(fig)


if __name__ == "__main__":
    import sys
    todo = sys.argv[1:] or ["summary", "codes", "reach", "access", "record", "answer"]
    for name in todo:
        if name in globals():
            globals()[name](); print("drew", name)
