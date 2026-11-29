"""Draw the three Tableau Public dashboards as 1440 x 900 wireframes from exports/tableau/*.csv (D65).

Each wireframe is the build target for docs/tableau_spec.md: real numbers, real sort orders and the
default state of every parameter (exploration share 1.388%, guardrail limit 2%, Video category and
effective view selected on the heatmap). The budget math mirrors the Tableau calculated fields and
dashboard/src/simulate.ts. Fonts here are stand-ins for Tableau Book / Semibold / Bold.

Usage:
  uv run python scripts/tableau_wireframes.py   # writes docs/img/tableau/{1-decision,2-where,3-budget}.png
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "exports" / "tableau"
OUT = REPO / "docs" / "img" / "tableau"
W, H = 1440, 900
FONT = "Arial"

# Palette (docs/tableau_spec.md): the site's tokens.
BG, SURFACE, INK, INK2, INK3 = "#fdfdfb", "#ffffff", "#262048", "#5d5973", "#6f6b80"
RULE, RULE_STRONG, CONTEXT, CONTEXT_INK = "#e0ded9", "#cfccd0", "#d8d6da", "#9e9aab"
ACCENT, ACCENT_WEAK, BAD, BAD_WEAK, MIXED = "#5b3df5", "#ece8fe", "#d4382c", "#f8e2df", "#efeef1"
DIV_LOW, DIV_MID, DIV_HIGH = "#542788", "#f7f7f7", "#b35806"  # PuOr: smaller harm .. larger harm than the feed
MINUS = "−"
SHARE_MIN, SHARE_MAX, LIMIT = 0.00658, 0.01388, 0.02


def rows(name: str) -> list[dict]:
    with (DATA / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fl(r: dict, k: str) -> float:
    return float(r[k])


class Canvas:
    def __init__(self) -> None:
        self.fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(H, 0)
        self.ax.axis("off")
        self.fig.patch.set_facecolor(BG)

    def text(self, x, y, s, px=13, color=INK, weight="normal", ha="left", va="top", **kw):
        self.ax.text(x, y, s, fontsize=px * 0.72, color=color, fontweight=weight, ha=ha, va=va, family=FONT, **kw)

    def rect(self, x, y, w, h, fc, ec="none", lw=1, z=1, round_=0, hatch=None):
        if round_:
            self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={round_}", fc=fc, ec=ec, lw=lw, zorder=z))
        else:
            self.ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z, hatch=hatch))

    def line(self, x1, y1, x2, y2, color=RULE, lw=1, dash=None, z=2):
        self.ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=dash or "-", zorder=z, solid_capstyle="butt")

    def dot(self, x, y, r=5, fc=INK, ec=None, lw=1.5, z=4, marker="o"):
        self.ax.scatter([x], [y], s=(r * 0.72 * 2) ** 2, c=[fc], edgecolors=[ec or fc], linewidths=lw, zorder=z, marker=marker)

    def note(self, x, y, s):
        """Grey build note (not part of the dashboard): which Tableau object this is."""
        self.text(x, y, s, 10, "#a7a3b3", va="top", style="italic")

    def save(self, name: str) -> None:
        OUT.mkdir(parents=True, exist_ok=True)
        self.fig.savefig(OUT / name, dpi=200, facecolor=BG)
        plt.close(self.fig)
        print(f"wrote {(OUT / name).relative_to(REPO)}")


def chrome(c: Canvas, active: int, title: str, subtitle: str) -> None:
    """Top bar: workbook name, three navigation buttons, About; then the finding title and one line."""
    c.rect(0, 0, W, 56, SURFACE)
    c.line(0, 56, W, 56, RULE)
    c.text(32, 28, "Feed exploration budget", 14, INK, "bold", va="center")
    labels = ["1  Decision", "2  Where it hurts", "3  Budget workbench"]
    x = 760
    for i, lab in enumerate(labels):
        w = 8 * len(lab) + 32
        on = i == active
        c.rect(x, 14, w, 28, INK if on else SURFACE, INK, 1.2, z=2, round_=14)
        c.text(x + w / 2, 28, lab, 12, SURFACE if on else INK, "bold", ha="center", va="center", zorder=3)
        x += w + 8
    c.rect(1328, 14, 80, 28, SURFACE, ACCENT, 1.2, z=2, round_=14)
    c.text(1368, 28, "About", 12, ACCENT, "bold", ha="center", va="center", zorder=3)
    c.note(760, 44, "Navigation buttons (Tableau navigation objects) · About = show/hide button for the About container")
    c.text(32, 80, title, 30, INK, "bold")
    c.text(32, 124, subtitle, 14, INK2)


# --- 1. Decision ---------------------------------------------------------------------------------
def decision() -> None:
    c = Canvas()
    k = {r["kpi_key"]: r for r in rows("kpis")}
    chrome(c, 0, "Exploration's real cost is bad targeting, not bad videos",
           "Random slots vs the recommended videos in the same feed request. KuaiRand, 26,955 users, Apr 23 to May 8, 2022.")

    # KPI strip: four tiles, 8 px gutters
    tiles = [
        ("PER RANDOM SLOT", k["per_slot_effective_view"]["display"], "effective views vs recommended (" + k["per_slot_effective_view"]["label"].split("(")[1], INK),
        ("WHOLE FEED AT 1.388%", f'{k["feed_effective_view_pp"]["display"]}  ·  {k["feed_effective_view_relative"]["display"]}', "effective-view rate, and share of its current level", INK),
        ("WHY", k["targeting_share"]["display"], "of the per-slot gap is targeting, not content", ACCENT),
        ("GUARDRAILS AT 1.388%", "Hold", f'hate {k["feed_hate_at_top_share"]["display"]}, fast skip {k["feed_fast_skip_at_top_share"]["display"]} (limit +2%); dance fails', INK),
    ]
    tw = (W - 64 - 3 * 16) / 4
    for i, (lab, val, sub, col) in enumerate(tiles):
        x = 32 + i * (tw + 16)
        c.line(x, 160, x + tw, 160, INK, 1.5)
        c.text(x, 172, lab, 11, INK3, "bold")
        c.text(x, 192, val, 34, col, "bold")
        c.text(x, 240, sub, 12, INK2, wrap=True)
    c.note(32, 268, "KPI strip: 4 sheets from kpis.csv (BAN text), horizontal container, 16 px gutters")

    # Waterfall (left)
    wf = rows("waterfall")
    x0, y0, w0, h0 = 32, 296, 520, 440
    c.text(x0, y0, "Most of the gap is who sees the video", 18, INK, "bold")
    c.text(x0, y0 + 26, f"Effective-view rate. Same-day sample: {int(wf[0]['sample_users']):,} users who saw both random", 12, INK2)
    c.text(x0, y0 + 42, "and recommended pool videos on the same day.", 12, INK2)
    base, top = y0 + 400, y0 + 90
    scale = (base - top) / 0.6
    bw = 84
    for i, r in enumerate(wf):
        bx = x0 + 40 + i * 118
        y1, y2 = base - fl(r, "bar_end") * scale, base - fl(r, "bar_start") * scale
        col = ACCENT if r["kind"] == "targeting" else CONTEXT_INK if r["kind"] == "content" else CONTEXT
        c.rect(bx, y1, bw, y2 - y1, col, z=3)
        c.text(bx + bw / 2, y1 - 6, r["display"], 15, ACCENT if r["kind"] == "targeting" else INK, "bold", ha="center", va="bottom")
        lab = {"recommended": "Recommended", "content": "Content gap", "targeting": "Targeting gap", "random": "Random"}[r["step_key"]]
        c.text(bx + bw / 2, base + 8, lab, 12, INK2, ha="center")
        if i < 3:
            c.line(bx + bw, y1 if r["kind"] != "level" else y1, bx + 118, y1, CONTEXT_INK, 1, ":")
    for v in (0, 0.2, 0.4, 0.6):
        yy = base - v * scale
        c.line(x0 + 32, yy, x0 + w0, yy, RULE, 0.8, z=1)
        c.text(x0 + 26, yy, f"{int(v * 100)}%", 11, INK3, ha="right", va="center")
    c.note(x0, base + 30, "Gantt bars on bar_start/bar_end; color by kind; labels = display")

    # Scorecard (right)
    sc = rows("scorecard")
    sx, sy = 600, 296
    c.text(sx, sy, "Every engagement metric falls; both guardrails get worse", 18, INK, "bold")
    c.text(sx, sy + 26, "Random minus recommended, 95% interval. Bars share one relative axis. Red: a guardrail getting worse.", 12, INK2)
    cols = [("Metric", sx), ("Recommended", sx + 230), ("Random", sx + 330), ("Δ", sx + 430), ("Δ %", sx + 500)]
    hy = sy + 58
    for lab, x in cols:
        c.text(x if lab == "Metric" else x + 70, hy, lab, 11, INK3, "bold", ha="left" if lab == "Metric" else "right")
    ax0, ax1 = sx + 610, sx + 790
    dom = (-1.0, 1.5)
    px = lambda v: ax0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax1 - ax0)
    for v in (-1, -0.5, 0, 0.5, 1, 1.5):
        c.text(px(v), hy, ("0" if v == 0 else f"{'+' if v > 0 else MINUS}{abs(int(v * 100))}%"), 10, INK3, ha="center")
    c.line(sx, hy + 18, ax1, hy + 18, INK, 1.2)
    y = hy + 26
    group = None
    for r in sc:
        if r["metric_group"] != group:
            group = r["metric_group"]
            c.text(sx, y + 4, group.upper(), 10, INK3, "bold")
            y += 22
        worse = r["guardrail_worse"] == "true"
        prim = r["is_primary"] == "true"
        if prim:
            c.rect(sx - 6, y - 4, ax1 - sx + 12, 24, ACCENT_WEAK, z=0)
        col = BAD if worse else ACCENT if prim else CONTEXT_INK
        c.text(sx, y, r["metric_label"], 12.5, INK, "bold" if prim else "normal")
        c.text(sx + 300, y, r["recommended_display"], 12, INK2, ha="right")
        c.text(sx + 400, y, r["random_display"], 12, INK2, ha="right")
        c.text(sx + 500, y, r["delta_display"], 12, BAD if worse else INK, "bold", ha="right")
        c.text(sx + 570, y, r["delta_rel_display"], 12, BAD if worse else INK, ha="right")
        yc = y + 8
        c.line(px(0), yc - 9, px(0), yc + 9, INK3, 0.8)
        c.line(px(fl(r, "delta_rel_ci_low")), yc, px(fl(r, "delta_rel_ci_high")), yc, col, 3)
        c.dot(px(fl(r, "delta_rel")), yc, 4.5, col)
        c.line(sx, y + 21, ax1, y + 21, RULE, 0.6, z=1)
        y += 26
    c.note(sx, y + 4, "Text table + dot/interval sheet side by side; shared x axis −100% to +150%; color by guardrail_worse / is_primary")

    # Recommendation
    ry = 784
    c.line(32, ry - 10, W - 32, ry - 10, RULE)
    c.text(32, ry, "RECOMMENDATION", 11, ACCENT, "bold")
    recs = ["1  Exploration up to 1.388% of the feed is safe to keep.",
            "2  Keep dance videos out of the random pool.",
            "3  Next, test 2-3% targeted exploration."]
    for i, s in enumerate(recs):
        c.text(240, ry - 2 + i * 24, s, 15, INK, "bold")
    c.text(800, ry, "Its payoff is long-run and was not measured here.", 12, INK2)
    c.text(800, ry + 18, "Next experiment: 4 arms, randomized by user, about 4 weeks (memo).", 12, INK2)
    c.note(800, ry + 48, "Text object (static copy, memo wording) · fixed 1440 × 900, 32 px padding, 8 px grid")
    c.save("1-decision.png")


# --- 2. Where it hurts ----------------------------------------------------------------------------
def lerp(a: str, b: str, t: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


def diverge(v: float) -> str:
    t = max(-1.0, min(1.0, v))  # color capped at ±100% vs the whole feed; the label shows the real value
    return lerp(DIV_MID, DIV_HIGH, t) if t >= 0 else lerp(DIV_MID, DIV_LOW, -t)


def where() -> None:
    c = Canvas()
    chrome(c, 1, "What is shown matters more than who sees it",
           "Each segment's effect compared with the whole feed's. Content segments describe the random video; user segments describe the user.")
    heat = {(r["segment_key"], r["metric_key"]): r for r in rows("segment_metric")}
    # Sort: dimension order; categories by effective-view effect vs the feed (largest first), mixed last.
    def key(s):
        ev = heat.get((s["segment_key"], "effective_view"))
        by_value = s["dimension"] == "category_segment"
        return (int(s["dimension_order"]), s["mixed"] == "true",
                -float(ev["vs_feed"]) if by_value and ev else int(s["segment_order"]))
    segs = sorted(rows("segments"), key=key)
    metrics = [("effective_view", "Effective\nview"), ("new_category_effective_view", "Effective view,\nnew category"),
               ("hate", "Hate"), ("fast_skip", "Fast\nskip")]
    hx, hy = 32, 160
    lab_w, cw, rh = 262, 92, 13.4
    c.text(hx, hy, "Segment × metric: effect vs the whole feed", 16, INK, "bold")
    lx, ly = hx + lab_w, hy + 26
    for j in range(46):
        c.rect(lx + j * 8, ly, 8, 8, diverge(-1 + j / 22.5), z=2)
    c.text(lx, ly + 11, f"{MINUS}100%  smaller effect", 9.5, INK2)
    c.text(lx + 368, ly + 11, "larger effect  +100%", 9.5, INK2, ha="right")
    c.rect(hx, ly, 10, 8, MIXED, z=2)
    c.text(hx + 14, ly - 1, "mixed group, not interpreted", 9.5, INK3)
    for i, (_, lab) in enumerate(metrics):
        c.text(hx + lab_w + i * cw + cw / 2, hy + 78, lab, 11, INK2, "bold", ha="center", va="bottom", linespacing=1.1)
    y = hy + 84
    dim = None
    starts = {}
    sel_dim = "category_segment"
    for s in segs:
        if s["dimension"] != dim:
            if dim is not None:
                starts[dim] = (starts[dim][0], y, starts[dim][2])
            dim = s["dimension"]
            y += 4 if dim != "overall" else 0
            starts[dim] = (y, y, s["dimension_label"])
            c.line(hx, y - 2, hx + lab_w + 4 * cw, y - 2, RULE, 0.8)
        k = s["segment_key"]
        mixed = s["mixed"] == "true"
        label = s["segment_label"].replace(" (not interpreted)", "")
        c.text(hx + 30, y + rh / 2, label.replace("Mixed category group", "Mixed group") + ("  · not interpreted" if mixed else ""), 10.5, INK3 if mixed else INK, va="center")
        for i, (m, _) in enumerate(metrics):
            r = heat.get((k, m))
            x = hx + lab_w + i * cw
            if k == "overall/all":
                c.rect(x + 1, y + 1, cw - 2, rh - 1, DIV_MID, z=2)
                c.text(x + cw / 2, y + rh / 2, "reference", 9, INK3, ha="center", va="center", zorder=3)
                continue
            if r is None:
                continue
            fc = MIXED if mixed else diverge(fl(r, "vs_feed"))
            c.rect(x + 1, y + 1, cw - 2, rh - 1, fc, z=2)
            v = fl(r, "vs_feed")
            tc = SURFACE if (not mixed and abs(v) > 0.6) else INK3 if mixed else INK
            c.text(x + cw / 2, y + rh / 2, r["vs_feed_display"], 9.5, tc, ha="center", va="center", zorder=3)
        y += rh
    starts[dim] = (starts[dim][0], y, starts[dim][2])
    short = {"Video category": "Category", "Video length": "Length", "User activity before the test": "Activity",
             "App's activity group": "App", "Account age": "Age", "Accounts followed": "Follows"}
    for d, (y0, y1, lab) in starts.items():
        if d == "overall":
            continue
        c.text(hx + 10, (y0 + y1) / 2, short.get(lab, lab).upper(), 8.5, INK3, "bold", ha="center", va="center", rotation=90)
    # selected cell (default: Video category x Effective view)
    y0, y1, _ = starts[sel_dim]
    c.rect(hx + lab_w, y0, cw, y1 - y0, "none", INK, 2, z=5)
    c.note(hx, y + 6, "Rows: dimension (rotated header) > segment_label · color: vs_feed, diverging, capped ±100% · outline: selected")

    # Detail panel (right): dimension of the clicked cell, metric of the clicked column
    det = [r for r in rows("segment_detail") if r["metric_key"] == "effective_view" and r["segment_key"].startswith("category_segment/")]
    labels = {s["segment_key"]: s for s in segs}
    det.sort(key=lambda r: (labels[r["segment_key"]]["mixed"] == "true", fl(r, "estimate")))
    px0, py0 = 720, 160
    c.rect(px0 - 16, py0 - 12, W - 32 - px0 + 16, 700, SURFACE, RULE, 1, z=0, round_=6)
    c.text(px0, py0, "Video category: every type costs effective views; gaming the most", 16, INK, "bold")
    c.text(px0, py0 + 24, "Effective view, random minus recommended, 95% interval. Click any heatmap cell to switch dimension and metric.", 11.5, INK2)
    ax0, ax1 = px0 + 230, W - 130
    dom = (-0.45, -0.25)
    px = lambda v: ax0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax1 - ax0)
    ty = py0 + 60
    for v in (-0.45, -0.40, -0.35, -0.30, -0.25):
        c.text(px(v), ty, f"{MINUS}{abs(v * 100):.0f} pp", 10, INK3, ha="center")
        c.line(px(v), ty + 16, px(v), ty + 16 + len(det) * 26, RULE, 0.6, z=1)
    feed = fl(det[0], "feed_estimate")
    c.line(px(feed), ty + 14, px(feed), ty + 18 + len(det) * 26, INK3, 1.2, "--", z=2)
    c.text(px(feed) + 4, ty + 20 + len(det) * 26, f"Whole feed {MINUS}34.6 pp", 10.5, INK3)
    c.text(ax1 + 40, ty, "vs rest", 10, INK3, ha="center")
    y = ty + 24
    worst = min((r for r in det if labels[r["segment_key"]]["mixed"] != "true"), key=lambda r: fl(r, "estimate"))
    for r in det:
        s = labels[r["segment_key"]]
        mixed = s["mixed"] == "true"
        col = CONTEXT if mixed else ACCENT if r is worst else INK
        name = s["segment_label"].replace("Mixed category group", "Mixed group").replace(" (not interpreted)", "")
        c.text(ax0 - 12, y + 6, name, 11, INK3 if mixed else INK, "bold" if r is worst else "normal", ha="right", va="center")
        c.line(px(fl(r, "ci_low")), y + 6, px(fl(r, "ci_high")), y + 6, col, 2)
        c.dot(px(fl(r, "estimate")), y + 6, 4.5, col)
        if not mixed and r["marker"] in ("strong", "bh"):
            c.dot(ax1 + 34, y + 6, 5, ACCENT if r["marker"] == "strong" else SURFACE, ACCENT, 1.4, marker="D")
        y += 26
    c.text(px(fl(worst, "ci_high")) + 8, ty + 30, worst["estimate_display"], 11, ACCENT, "bold", va="center")
    ly = y + 30
    c.dot(px0 + 6, ly + 6, 5, ACCENT, ACCENT, marker="D")
    c.text(px0 + 18, ly, "Differs from the rest of its group: passes BH and the stricter BY", 10.5, INK2)
    c.dot(px0 + 6, ly + 24, 5, SURFACE, ACCENT, 1.4, marker="D")
    c.text(px0 + 18, ly + 18, "Passes BH only", 10.5, INK2)
    c.rect(px0, ly + 46, W - 48 - px0, 30, BG, RULE, z=1, round_=4)
    c.text(px0 + 10, ly + 61, "At this sample size nearly every difference is significant, so read the size of an effect, not its marker.", 11, INK, va="center")
    c.note(px0, ly + 86, "Detail sheet filtered by parameter actions: p.Dimension and p.Metric set from the clicked heatmap cell")
    c.save("2-where.png")


# --- 3. Budget workbench --------------------------------------------------------------------------
def budget() -> None:
    c = Canvas()
    chrome(c, 2, "Most segments can take 1.388% exploration; dance cannot",
           "Move the share and the limit. Each guardrail scales linearly with the share, within the range seen in the data (0.658% to 1.388%).")
    b = {r["segment_key"]: r for r in rows("budget_inputs")}
    labels = {s["segment_key"]: s for s in rows("segments")}
    share = SHARE_MAX

    def bind(r):
        best = None
        for g in ("hate", "fast_skip"):
            rel = fl(r, f"{g}_rel_effect")
            if rel > 0 and (best is None or LIMIT / rel < best[1]):
                best = (g, LIMIT / rel)
        return best

    def status(r):
        g = bind(r)
        if g is None or g[1] > SHARE_MAX:
            return "clear"
        return "actionable" if SHARE_MAX * fl(r, f"{g[0]}_rel_low") >= LIMIT else "watch"

    shown = [r for r in b.values() if r["default_view"] == "true"]
    shown.sort(key=lambda r: -fl(r, "hate_rel_effect"))

    # Controls (left column, 280 px)
    cx = 32
    c.rect(cx, 160, 280, 700, SURFACE, RULE, 1, z=0, round_=6)
    c.text(cx + 16, 176, "EXPLORATION SHARE", 11, INK3, "bold")
    c.text(cx + 16, 196, "1.388%", 28, INK, "bold")
    c.rect(cx + 16, 240, 248, 4, CONTEXT, z=1)
    c.rect(cx + 16, 240, 248, 4, INK, z=2)
    c.dot(cx + 264, 242, 7, SURFACE, INK, 2)
    c.text(cx + 16, 252, "0.658%", 10, INK3)
    c.text(cx + 264, 252, "1.388%", 10, INK3, ha="right")
    c.text(cx + 16, 270, "Above 1.388% is untested and needs a new test.", 10.5, INK2)
    c.text(cx + 16, 306, "GUARDRAIL LIMIT", 11, INK3, "bold")
    c.rect(cx + 16, 326, 80, 32, BG, RULE_STRONG, 1, z=1, round_=4)
    c.text(cx + 56, 342, "2.0%", 15, INK, "bold", ha="center", va="center", zorder=2)
    c.rect(cx + 108, 330, 112, 24, ACCENT_WEAK, z=1, round_=12)
    c.text(cx + 164, 342, "pre-registered", 11, ACCENT, "bold", ha="center", va="center", zorder=2)
    c.text(cx + 16, 366, "Any other value is labelled what-if.", 10.5, INK2)
    c.text(cx + 16, 402, "SEGMENTS", 11, INK3, "bold")
    c.rect(cx + 16, 422, 120, 28, INK, z=1, round_=14)
    c.text(cx + 76, 436, "Binding (8)", 11.5, SURFACE, "bold", ha="center", va="center", zorder=2)
    c.rect(cx + 144, 422, 120, 28, SURFACE, INK, 1, z=1, round_=14)
    c.text(cx + 204, 436, "All (45)", 11.5, INK, "bold", ha="center", va="center", zorder=2)
    c.line(cx + 16, 476, cx + 264, 476, RULE)
    sel = b["overall/all"]
    c.text(cx + 16, 492, "SELECTED: WHOLE FEED", 11, INK3, "bold")
    c.text(cx + 16, 512, "Clear", 22, INK, "bold")
    c.text(cx + 16, 542, "No guardrail reaches the 2.0% limit up to", 11, INK2)
    c.text(cx + 16, 558, "1.388%, the highest share in the data.", 11, INK2)
    c.text(cx + 16, 594, "COST PER 1,000 FEED IMPRESSIONS", 11, INK3, "bold")
    costs = [("effective_view_per_impression", "effective views"), ("new_author_follow_per_impression", "follows of a new creator"),
             ("new_category_effective_view_per_impression", "effective views in a new category")]
    for i, (key, lab) in enumerate(costs):
        v = share * fl(sel, key) * 1000
        s = f"{MINUS if v < 0 else '+'}{abs(v):.1f}" if abs(v) >= 1 else f"{MINUS if v < 0 else '+'}{abs(v):.3f}"
        c.text(cx + 16, 616 + i * 58, s, 24, INK, "bold")
        c.text(cx + 16, 646 + i * 58, lab, 11, INK2)
    c.note(cx + 16, 800, "Parameters: p.Share (slider), p.Limit (type-in)")
    c.note(cx + 16, 814, "Show-all: parameter + button; selection: set action")

    # Main panel: hate at the current share vs the limit, every shown segment, sorted
    mx, my = 344, 160
    c.text(mx, my, "Hate at 1.388%: only dance is clearly past the limit", 16, INK, "bold")
    c.text(mx, my + 22, "Change in the feed's hate rate at the chosen share, 95% interval. Violet line: the limit.", 11.5, INK2)
    ax0, ax1 = mx + 210, 870
    dom = (-0.01, 0.10)
    px = lambda v: ax0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax1 - ax0)
    ty = my + 60
    for v in (0, 0.02, 0.04, 0.06, 0.08, 0.10):
        c.text(px(v), ty, f"+{v * 100:.0f}%" if v else "0%", 10, INK3, ha="center")
    rows_y = ty + 30
    rh = 40
    c.line(px(0), rows_y - 10, px(0), rows_y + len(shown) * rh, INK3, 0.8)
    c.line(px(LIMIT), rows_y - 14, px(LIMIT), rows_y + len(shown) * rh, ACCENT, 2.2, z=3)
    c.text(px(LIMIT) + 4, rows_y + len(shown) * rh + 4, "limit 2.0%", 11, ACCENT, "bold")
    # Binding share panel (right), row-aligned
    bx0, bx1 = 990, W - 48
    bdom = (0, 0.03)
    bpx = lambda v: bx0 + (v - bdom[0]) / (bdom[1] - bdom[0]) * (bx1 - bx0)
    c.text(bx0, my, "Where each segment reaches the limit", 16, INK, "bold")
    c.text(bx0, my + 22, "Exploration share at which the first guardrail hits the limit.", 11.5, INK2)
    c.rect(bpx(SHARE_MAX), rows_y - 14, bpx(0.03) - bpx(SHARE_MAX), len(shown) * rh + 14, "#f1f0f3", z=0)
    c.rect(bpx(0), rows_y - 14, bpx(SHARE_MIN) - bpx(0), len(shown) * rh + 14, "#f5f4f6", z=0)
    c.text((bpx(SHARE_MAX) + bpx(0.03)) / 2, rows_y + len(shown) * rh + 4, "Untested, needs a new test", 11, INK3, "bold", ha="center")
    for v in (0, 0.01, 0.02, 0.03):
        c.text(bpx(v), ty, f"{v * 100:.0f}%", 10, INK3, ha="center")
    c.line(bpx(share), rows_y - 14, bpx(share), rows_y + len(shown) * rh, INK, 1.5, z=3)
    c.text(bpx(share), rows_y - 30, "now 1.388%", 10, INK, "bold", ha="center")
    for i, r in enumerate(shown):
        y = rows_y + i * rh
        s = labels[r["segment_key"]]
        st = status(r)
        col = BAD if st != "clear" else CONTEXT_INK
        if r["segment_key"] == "overall/all":
            c.rect(mx - 6, y - 14, W - 32 - mx + 6 - 16, rh - 4, "#f3f2ee", z=0)
        c.text(ax0 - 12, y, s["segment_label"], 12, INK, "bold" if st == "actionable" else "normal", ha="right", va="center")
        lo, mid, hi = share * fl(r, "hate_rel_low"), share * fl(r, "hate_rel_effect"), share * fl(r, "hate_rel_high")
        c.line(px(lo), y, px(hi), y, col, 2.2)
        c.dot(px(mid), y, 5.5, col if st != "watch" else SURFACE, col, 1.8)
        tag = {"actionable": "Actionable", "watch": "Watch", "clear": "Clear"}[st]
        c.text(px(hi) + 8, y, f"{'+' if mid > 0 else ''}{mid * 100:.2f}%  {tag}", 11, BAD if st != "clear" else INK3, "bold" if st != "clear" else "normal", va="center")
        g = bind(r)
        if st == "clear":
            # No extrapolation past the data: clear segments sit at the edge, labelled "beyond 1.388%".
            c.ax.annotate("", xy=(bpx(SHARE_MAX) + 22, y), xytext=(bpx(SHARE_MAX) + 4, y),
                          arrowprops=dict(arrowstyle="-|>", color=CONTEXT_INK, lw=1.4), zorder=4)
            c.text(bpx(SHARE_MAX) + 28, y, "beyond 1.388%", 10.5, INK3, va="center")
        elif g:
            bs = g[1]
            c.dot(bpx(bs), y, 5.5, col if st != "watch" else SURFACE, col, 1.8)
            below = bs < SHARE_MIN  # binds below the data: label to the right, clear of the main panel
            c.text(bpx(bs) + (10 if below else -10), y, f"{bs * 100:.3f}%" + ("  below the data" if below else ""), 10.5, INK2,
                   ha="left" if below else "right", va="center")
    leg_y = rows_y + len(shown) * rh + 40
    c.dot(mx + 6, leg_y + 6, 5, BAD)
    c.text(mx + 18, leg_y, "Actionable: past the limit even at the low end of its interval", 11, INK2)
    c.dot(mx + 6, leg_y + 26, 5, SURFACE, BAD, 1.8)
    c.text(mx + 18, leg_y + 20, "Watch: past the limit at the estimate, interval too wide to be sure", 11, INK2)
    c.dot(mx + 6, leg_y + 46, 5, CONTEXT_INK)
    c.text(mx + 18, leg_y + 40, "Clear: within the limit up to 1.388%", 11, INK2)
    c.note(mx, 872, "Two row-aligned sheets on the same Segment rows · sorted by hate change, descending · default rows: default_view = true")
    c.save("3-budget.png")


if __name__ == "__main__":
    decision()
    where()
    budget()
