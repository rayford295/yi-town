"""Draws the evaluation figures of the paper from results/*.json.

python3 make_figures.py  ->  ../figures/eval-*.pdf, fig-levels.pdf, fig-system.pdf
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

HERE = Path(__file__).parent
R = HERE / "results"
OUT = HERE.parent / "figures"
INK, SOFT, FAINT, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"
BLUES = LinearSegmentedColormap.from_list("blues", ["#f1f6fd", "#9cc1ee", "#2a78d6", "#143f78"])
plt.rcParams.update({"font.family": "Arial", "font.size": 7.5, "axes.edgecolor": FAINT, "axes.linewidth": 0.6,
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
    full = load("e07_codes.json"); d = full["schemes"]; rc = full["reachable"]["designs"]
    kinds = [("substitution", "One character wrong"), ("transposition", "Two neighbours swapped"), ("twin", "A doubled character wrong"),
             ("deletion", "One character missing"), ("insertion", "One character extra")]
    designs = [("none", "No check character", FAINT, "o"), ("weighted-sum", "Weighted sum", ORANGE, "s"), ("iso7064", "ISO 7064 (shipped)", BLUE, "D")]
    fig = plt.figure(figsize=(7.0, 2.25))
    gs = fig.add_gridspec(1, 3, width_ratios=[0.16, 1.3, 1.0], wspace=0.05, left=0.2, right=0.985, top=0.74, bottom=0.2)
    z = fig.add_subplot(gs[0]); a = fig.add_subplot(gs[1], sharey=z)
    gb = gs[2].subgridspec(1, 2, width_ratios=[0.95, 1], wspace=0); b = fig.add_subplot(gb[1])
    floor = 0.005
    for i, (k, label) in enumerate(kinds):
        y = len(kinds) - 1 - i
        a.plot([floor, 100], [y, y], color=GRID, lw=0.6, zorder=0); z.plot([-1, 1], [y, y], color=GRID, lw=0.6, zorder=0)
        for j, (name, _, color, marker) in enumerate(designs):
            v = d[name][k]; pct = 100 * v["wrong"] / v["n"]
            if v["wrong"] == 0:          # a true zero has no place on a log axis: it gets its own column
                z.scatter([0], [y], s=26, color=color, marker=marker, zorder=3, edgecolor="white", linewidth=0.6)
            else:
                a.scatter([pct], [y], s=26, color=color, marker=marker, zorder=3, edgecolor="white", linewidth=0.6)
                if name == "iso7064":
                    a.annotate(f"{pct:.2f}%" if pct < 1 else f"{pct:.1f}%", (pct, y), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=6.5, color=INK)
    z.set_xlim(-1, 1); z.set_xticks([0]); z.set_xticklabels(["0"]); z.set_ylim(-0.6, len(kinds) - 0.3)
    z.set_yticks(range(len(kinds))); z.set_yticklabels([l for _, l in kinds][::-1], color=INK)
    z.spines["left"].set_visible(False); z.set_facecolor("#f5f4f0"); z.tick_params(axis="x", length=0)
    a.set_xscale("log"); a.set_xlim(floor, 150); a.set_xticks([0.01, 0.1, 1, 10, 100]); a.set_xticklabels(["0.01%", "0.1%", "1%", "10%", "100%"])
    a.tick_params(axis="y", left=False, labelleft=False); a.spines["left"].set_visible(False)
    a.set_xlabel("Damaged strings read as another state (zero column, then log scale)")
    for name, label, color, marker in designs:
        a.scatter([], [], s=26, color=color, marker=marker, label=label)
    a.legend(loc="lower left", bbox_to_anchor=(-0.52, 1.02), ncol=3, columnspacing=1.0, handletextpad=0.1)
    fig.text(0.005, 0.95, "a  From all 1,024 codes the decoder accepts: one typing mistake", fontsize=8, fontweight="bold", color=INK)
    tot = lambda name, f: sum(v[f] for k, v in rc[name].items() if k != "look-alike")
    rows = [("shipped", "Shipped decoder"), ("shipped+prefix", "Shipped code,\nunreachable sets refused"), ("count", "Code carries the\nnumber of levels")]
    for i, (name, label) in enumerate(rows):
        y = len(rows) - 1 - i; w = tot(name, "wrong")
        b.barh(y, w, height=0.5, color=BLUE)
        b.text(w + 0.8, y, f"{w} of {tot(name, 'n'):,}", va="center", fontsize=6.8, color=INK)
    b.set_yticks(range(len(rows))); b.set_yticklabels([l for _, l in rows][::-1], color=INK, linespacing=1.0)
    b.set_xlim(0, 42); b.set_ylim(-0.6, len(rows) - 0.3); b.set_xlabel("Strings read as another state")
    b.spines["left"].set_visible(False)
    fig.text(0.615, 0.95, "b  From the 20 codes ordered play can produce", fontsize=8, fontweight="bold", color=INK)
    fig.savefig(OUT / "eval-codes.pdf"); plt.close(fig)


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
            ("qwen3:14b", "nosection", "qwen3 14b, section left out"), ("qwen3:14b", "marked", "qwen3 14b, section says none"),
            ("qwen3:14b", "attached", "qwen3 14b"), ("qwen2.5:14b", "attached", "qwen2.5 14b"), ("qwen3:14b", "short", "qwen3 14b, short guide")]
    cell = lambda m, c, k: [r for r in rows if r["model"] == m and r["cond"] == c and r["cls"] == k]
    runs = [r for r in runs if len([x for x in rows if x["model"] == r[0] and x["cond"] == r[1]]) >= (80 if r[1] == "attached" else 120)]
    fig, ax = plt.subplots(figsize=(3.35, 0.31 * len(runs) + 1.0))
    y = 0; ticks = []
    for i, (m, c, label) in enumerate(runs):
        if i and c != runs[i - 1][1] and c != "marked": y += 0.55
        for x, (k, _) in enumerate(classes):
            v = cell(m, c, k)
            if c == "attached" and not v:
                ax.text(x + 0.5 + (0.12 if x >= 2 else 0), y + 0.5, "not\ntested", ha="center", va="center", fontsize=5.2, color=FAINT, linespacing=0.9); continue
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
    groups = {"guide": "Excerpt in the email", "nosection": "Paired control: the empty attachment section", "marked": "", "attached": "Excerpt as attachment text", "short": "Guide names the scope only"}
    seen = set()
    for t, _, c in ticks:
        if c not in seen and c not in ("guide", "marked") and t > 1:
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


def fit(ax, x, y, text, size, width, **kw):
    """Text that shrinks until it is no wider than `width` (data units are inches here)."""
    t = ax.text(x, y, text, fontsize=size, **kw)
    r = ax.figure.canvas.get_renderer()
    while size > 4.2:
        bb = t.get_window_extent(r).transformed(ax.transData.inverted())
        if bb.width <= width: break
        size -= 0.15; t.set_fontsize(size)
    return t


MARK = {"holds": dict(marker="o", fillstyle="full"), "part": dict(marker="o", fillstyle="left"),
        "fails": dict(marker="X", fillstyle="full"), "none": dict(marker="o", fillstyle="none")}


def verdict_mark(ax, x, y, v, size=5.2):
    col = VERDICT[v][0] if v != "none" else FAINT
    ax.plot([x], [y], color=col, markerfacecolor=col, markerfacecoloralt="white", markeredgecolor=col, markeredgewidth=0.9,
            markersize=size, linestyle="none", clip_on=False, **MARK[v])


def summary():
    """Twelve tiles: one headline count per experiment and the count that qualifies it. No verdicts."""
    t = tiles(); full = load("e07_codes.json"); rc = full["reachable"]["designs"]["shipped"]
    ld = load("e01_load.json")["summary"]; pages = ["/", "/town", "/map", "/ring", "/clinic", "/trip", "/ask"]
    fast = sum(ld[f"slow-4g {p}"]["first"]["ready"] < 1000 for p in pages)
    ac = load("e04_access.json"); u24 = sum(v["targets"]["under24"] for v in ac.values()); tg = sum(v["targets"]["n"] for v in ac.values())
    w = sum(v["wrong"] for k, v in rc.items() if k != "look-alike"); n = sum(v["n"] for k, v in rc.items() if k != "look-alike")
    rows = [json.loads(l) for l in (R / "e12_triage.jsonl").read_text(encoding="utf-8").splitlines()]
    dep = [r for r in rows if r["model"] == "qwen3:14b" and r["cond"] == "guide"]
    miss = sum(not r["pred"] for r in dep if r["truth"]); over = sum(r["pred"] for r in dep if not r["truth"])
    text = {"E1": ("Load time", f"{fast} / {len(pages)}", "routes on screen within 1 s,", f"slow 4G; ring {ld['slow-4g /ring']['first']['ready'] / 1000:.1f} s, 3G {ld['3g /ring']['first']['ready'] / 1000:.1f} s"),
            "E2": ("Network failure", t["E2"][1], "routes render offline", "21 / 21 with hosts stalled"),
            "E3": ("Frame time", t["E3"][1], "median frame, 4x slower CPU", t["E3"][3]),
            "E4": ("Accessibility rules", t["E4"][1], "routes with a contrast finding", f"{u24} / {tg} targets under 24 px"),
            "E5": ("Layout", t["E5"][1], "renderings without sideways", "scroll; 6 at 320-360 px scroll"),
            "E6": ("Dictionaries", "522 / 522", "keys and placeholders match", "meaning: 67 pairs flagged for reading"),
            "E7": ("Progress codes", f"{w} / {n:,}", "mistyped reachable codes", "read as another state"),
            "E8": ("Secrecy test", t["E8"][1], "synonyms and hints caught", "31 / 35 named words caught"),
            "E9": ("Test coverage", t["E9"][1], "of lines run by 295 tests", "the two ceremonies: 0%"),
            "E10": ("Record (context)", "161", "commits read for clock,", "area and tests; no claim tested"),
            "E11": ("Server properties", t["E11"][1], "properties hold", "control characters pass"),
            "E12": ("Triage replay", f"{miss} / {sum(1 for r in dep if r['truth'])}", "for-a-person requests passed", f"{over} / {sum(1 for r in dep if not r['truth'])} in-scope ones escalated")}
    W, gap, ggap, TH, head = 7.0, 0.06, 0.17, 0.96, 0.44
    groups = [("RQ1", "Rendering", "What renders, and how fast?", ["E1", "E2", "E3", "E4", "E5", "E6"], 3),
              ("RQ2", "Rules", "Does the software do what the design states?", ["E7", "E8", "E9", "E10"], 2),
              ("RQ3", "Delegation", "What is passed or escalated?", ["E11", "E12"], 1)]
    TW = (W - 2 * ggap - 3 * gap) / 6; H = head + 2 * TH + gap + 0.02
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    fig.canvas.draw()
    top = H - head; x0 = 0; RQC = {"RQ1": "#2a78d6", "RQ2": "#d18f00", "RQ3": "#1baf7a"}
    for rq, name, q, ids, cols in groups:
        width = cols * TW + (cols - 1) * gap
        ax.text(x0, top + 0.27, rq, fontsize=8.6, fontweight="bold", color=INK, va="bottom")
        ax.text(x0 + 0.34, top + 0.27, name, fontsize=8.6, color=INK, va="bottom")
        fit(ax, x0, top + 0.19, q, 6.4, width, color=SOFT, va="center")
        ax.plot([x0, x0 + width], [top + 0.07, top + 0.07], color=RQC[rq], lw=1.6, solid_capstyle="butt")
        for i, e in enumerate(ids):
            c, r = i % cols, i // cols
            x, y = x0 + c * (TW + gap), top - (r + 1) * TH - r * gap
            title, big, l1, l2 = text[e]
            ax.add_patch(FancyBboxPatch((x, y), TW, TH, boxstyle="round,pad=0,rounding_size=0.045", fc="white", ec="#d6d4cc", lw=0.6))
            pad = 0.09; inner = TW - 2 * pad
            ax.text(x + pad, y + TH - 0.15, e, fontsize=6.6, fontweight="bold", color=RQC[rq], va="center")
            fit(ax, x + pad + 0.06 + 0.062 * len(e), y + TH - 0.15, title, 6.3, inner - 0.06 - 0.062 * len(e), color=SOFT, va="center")
            fit(ax, x + pad, y + 0.52, big, 15, inner, fontweight="bold", color=INK, va="center")
            fit(ax, x + pad, y + 0.255, l1, 5.6, inner, color=INK, va="center")
            fit(ax, x + pad, y + 0.125, l2, 5.6, inner, color=SOFT, va="center")
        x0 += width + ggap
    fig.savefig(OUT / "eval-summary.pdf"); plt.close(fig)


def levels():
    """Eight levels as phone screens in one row, each with the memory it turns into a task."""
    from PIL import Image, ImageDraw
    import numpy as np
    items = [("met", "1  We Met", "a spoken vow\nunder two clocks"), ("map", "2  Love Map", "six street views\nto name"),
             ("tattoo", "3  Tattoo", "a line inked\non an arm"), ("moments", "4  Moments", "the first days,\nput in order"),
             ("gomoku", "5  Gomoku", "one stone\nthat wins"), ("songs", "6  Our Songs", "a song\nto name"),
             ("stars", "7  Stars", "two constellations\nto join"), ("poems", "8  Old Verse", "a half-line of verse\nto restore")]
    W, pw = 7.0, 0.79; ph = pw * 844 / 390; gap = (W - 8 * pw) / 7; cap = 0.5; H = ph + cap + 0.02
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    for i, (f, name, task) in enumerate(items):
        im = Image.open(OUT / f"phone-{f}.jpg").convert("RGB").resize((468, 1013), Image.LANCZOS)
        mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=40, fill=255)
        rgba = np.dstack([np.asarray(im), np.asarray(mask)])
        x = i * (pw + gap); y = cap
        ax.imshow(rgba, extent=(x, x + pw, y, y + ph), aspect="auto", interpolation="lanczos", zorder=2)
        ax.add_patch(FancyBboxPatch((x, y), pw, ph, boxstyle=f"round,pad=0,rounding_size={pw * 40 / 468:.4f}", fc="none", ec="#2b2a27", lw=0.9, zorder=3))
        ax.text(x + pw / 2, cap - 0.11, name, fontsize=6.9, fontweight="bold", color=INK, ha="center", va="center")
        ax.text(x + pw / 2, cap - 0.33, task, fontsize=5.7, color=SOFT, ha="center", va="center", linespacing=1.15)
    ax.set_xlim(-0.01, W + 0.01)
    fig.savefig(OUT / "fig-levels.pdf", dpi=600); plt.close(fig)


def system():
    """The system and where each experiment touches it: the plotted draft. The paper uses
    figures/fig-system.drawio, exported to fig-system.pdf; run `make_figures.py system` only to
    redraw this draft, since it overwrites that export."""
    W, H = 7.0, 3.0
    fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    CARD, LINE, GOLD = "#f6f5f1", "#2b2a27", BLUE

    def box(x, y, w, h, title, sub=None, fc="white", ec=LINE, lw=0.8, ls="-", size=6.6, bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.05", fc=fc, ec=ec, lw=lw, ls=ls, zorder=3))
        ax.text(x + w / 2, y + h / 2 + (0.065 if sub else 0), title, fontsize=size, color=INK, ha="center", va="center", fontweight="bold" if bold else "normal", zorder=4)
        if sub: ax.text(x + w / 2, y + h / 2 - 0.075, sub, fontsize=5.4, color=SOFT, ha="center", va="center", zorder=4)

    def badge(x, y, text, ha="center"):
        ax.text(x, y, text, fontsize=5.3, fontweight="bold", color="white", ha=ha, va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.8", fc=INK, ec="white", lw=0.8))

    def arrow(pts, color=LINE, ls="-", lw=0.9, both=False):
        xs, ys = zip(*pts)
        if len(pts) > 2: ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, solid_capstyle="butt", solid_joinstyle="miter", zorder=2)
        ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=2,
                    arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=7))

    # the two phones
    cy0, cy1, cw = 0.42, 2.18, 1.42
    for x, who, where in ((0.04, "Her phone", "Shenzhen, UTC+8"), (W - 0.04 - cw, "His phone", "Texas, UTC-6")):
        ax.add_patch(FancyBboxPatch((x, cy0), cw, cy1 - cy0, boxstyle="round,pad=0,rounding_size=0.09", fc=CARD, ec=LINE, lw=1.0, zorder=1))
        ax.text(x + cw / 2, cy1 - 0.14, who, fontsize=7.4, fontweight="bold", color=INK, ha="center", va="center")
        ax.text(x + cw / 2, cy1 - 0.28, where, fontsize=5.6, color=SOFT, ha="center", va="center")
        box(x + 0.1, 1.33, cw - 0.2, 0.42, "Town, levels,", None, ec="#b9b7ae", lw=0.6)
        ax.texts[-1].set_text("Town, levels,\nlater products"); ax.texts[-1].set_linespacing(1.15)
        box(x + 0.1, 0.89, cw - 0.2, 0.36, "Local progress", "a grow-only set", ec="#b9b7ae", lw=0.6)
        box(x + 0.1, 0.51, cw - 0.2, 0.3, "Offline cache", None, ec="#b9b7ae", lw=0.6)
    L, Rr = 0.04 + cw, W - 0.04 - cw            # inner edges of the two cards
    badge(0.14, 1.75, "E3-E6", ha="left"); badge(0.14, 1.25, "E7", ha="left"); badge(0.14, 0.81, "E2", ha="left")

    # the static host and its bus
    hx, hw = 2.05, 2.05
    box(hx, 2.58, hw, 0.34, "Static host", "one bundle, two dictionaries, media", bold=True)
    box(hx + hw + 0.3, 2.58, 1.55, 0.34, "Other hosts", "fonts, map tiles, songs", ec=FAINT, ls=(0, (3, 2)))
    ax.plot([hx + hw, hx + hw + 0.3], [2.75, 2.75], color=FAINT, lw=0.8, ls=(0, (3, 2)), zorder=2)
    bus = 2.38; mid = hx + hw / 2
    ax.plot([mid, mid], [2.58, bus], color=LINE, lw=0.9, zorder=2)
    arrow([(mid, bus), (0.04 + cw / 2, bus), (0.04 + cw / 2, cy1)]); arrow([(mid, bus), (W - 0.04 - cw / 2, bus), (W - 0.04 - cw / 2, cy1)])
    ax.text(1.02, bus + 0.075, "over a slow, filtered or absent network", fontsize=5.6, color=SOFT, ha="left", va="center")
    badge(0.9, bus + 0.075, "E1  E2", ha="right")
    badge(hx + hw + 0.3 + 1.55, 2.92, "E2"); badge(hx, 2.92, "E8  E9")

    # the request lane
    y = 1.54; bh = 0.38; bw = 0.76; g = (Rr - L - 4 * bw) / 5
    xs = [L + g + i * (bw + g) for i in range(4)]
    for x, (a, b_) in zip(xs, [("Request server", "94 lines"), ("His inbox", None), ("Local model", "in scope?"), ("Hosted model", "in a sandbox")]):
        box(x, y - bh / 2, bw, bh, a, b_, size=6.2)
    arrow([(L, y), (xs[0], y)])
    for i in range(3): arrow([(xs[i] + bw, y), (xs[i + 1], y)])
    ax.text((xs[2] + bw + xs[3]) / 2, y + 0.07, "yes", fontsize=5.4, color=SOFT, ha="center")
    badge(xs[0], y + bh / 2, "E11"); badge(xs[2], y + bh / 2, "E12")
    # no: left for him
    arrow([(xs[2] + bw / 2, y + bh / 2), (xs[2] + bw / 2, 2.02), (Rr, 2.02)])
    ax.text((xs[2] + bw / 2 + Rr) / 2 + 0.05, 2.02 + 0.07, "no: left for him to answer", fontsize=5.4, color=SOFT, ha="center")
    # answer by email
    arrow([(xs[3] + bw / 2, y - bh / 2), (xs[3] + bw / 2, 1.1), (L, 1.1)])
    ax.text((L + xs[3] + bw / 2) / 2, 1.1 + 0.07, "answer by email, while he sleeps", fontsize=5.4, color=SOFT, ha="center")

    # hand-carried progress
    arrow([(L - 0.1, 0.72), (L + 0.12, 0.72), (Rr - 0.12, 0.72), (Rr + 0.1, 0.72)][1:3], color=GOLD, ls=(0, (4, 2.5)), both=True)
    ax.plot([L - 0.1, L + 0.12], [0.72, 0.72], color=GOLD, lw=0.9, ls=(0, (4, 2.5)), zorder=2)
    ax.text((L + Rr) / 2 + 0.2, 0.72 + 0.075, "progress code, carried by hand:  J7K", fontsize=5.6, color=INK, ha="center")
    badge((L + Rr) / 2 - 0.92, 0.72 + 0.075, "E7")

    # what is checked against the whole
    ax.plot([0.04, W - 0.04], [0.27, 0.27], color=GRID, lw=0.8)
    ax.text(0.04, 0.12, "Checked against the whole artefact", fontsize=5.8, color=INK, fontweight="bold", va="center")
    kx = 2.05
    for b_, text in (("E8", "secrecy test on every string"), ("E9", "295 unit tests"), ("E10", "the record of 161 commits")):
        badge(kx, 0.12, b_, ha="left"); tt = ax.text(kx + 0.3 + 0.04 * (len(b_) - 2), 0.12, text, fontsize=5.8, color=SOFT, va="center")
        kx = tt.get_window_extent(fig.canvas.get_renderer()).transformed(ax.transData.inverted()).x1 + 0.3
    fig.savefig(OUT / "fig-system.pdf"); plt.close(fig)


if __name__ == "__main__":
    import sys
    todo = sys.argv[1:] or ["summary", "codes", "reach", "access", "record", "answer", "levels"]
    for name in todo:
        if name in globals():
            globals()[name](); print("drew", name)
