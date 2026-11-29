"""Draw the three Tableau Public dashboards as 1280 x 800 wireframes from exports/tableau/*.csv (D65).

Each wireframe is the build target for docs/tableau_spec.md: real numbers, real sort orders and the
default state of every parameter (exploration share 1.388%, guardrail limit 2%, Video category and
good views selected on the heatmap). The budget math mirrors the Tableau calculated fields and
dashboard/src/simulate.ts. Text is Arial, the font the spec uses, so the wireframes match Tableau
Public. Build notes live in the spec, not on the canvas.

Usage:
  uv run python scripts/tableau_wireframes.py   # writes docs/img/tableau/{1-decision,2-where,3-budget}.png
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "exports" / "tableau"
OUT = REPO / "docs" / "img" / "tableau"
W, H = 1280, 800
PAD = 24
FONT = "Arial"

# Palette (docs/tableau_spec.md), the site's tokens plus the heatmap's two fills.
BG, SURFACE, INK, INK2, INK3 = "#fdfdfb", "#ffffff", "#262048", "#5d5973", "#6f6b80"
RULE, RULE_STRONG, CONTEXT, CONTEXT_INK = "#e0ded9", "#cfccd0", "#d8d6da", "#9e9aab"
ACCENT, ACCENT_WEAK, BAD = "#5b3df5", "#ece8fe", "#d4382c"
WORSE, BETTER, MIXED_ROW, UNTESTED = "#f5c6a0", "#dcdfe5", "#f1f0f3", "#f1f0f3"
MINUS = "−"
SHARE_MIN, SHARE_MAX, LIMIT = 0.00658, 0.01388, 0.02


def rows(name: str) -> list[dict]:
    with (DATA / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fl(r: dict, k: str) -> float:
    return float(r[k])


def signed(v: float, digits: int) -> str:
    s = f"{abs(v):.{digits}f}"
    return s if float(s) == 0 else f"{MINUS if v < 0 else '+'}{s}"


class Canvas:
    def __init__(self) -> None:
        self.fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(H, 0)
        self.ax.axis("off")
        self.fig.patch.set_facecolor(BG)

    def text(self, x, y, s, px=12, color=INK, weight="normal", ha="left", va="top", **kw):
        self.ax.text(x, y, s, fontsize=px * 0.72, color=color, fontweight=weight, ha=ha, va=va, family=FONT, **kw)

    def rect(self, x, y, w, h, fc, ec="none", lw=1, z=1, round_=0):
        if round_:
            self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={round_}", fc=fc, ec=ec, lw=lw, zorder=z))
        else:
            self.ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z))

    def line(self, x1, y1, x2, y2, color=RULE, lw=1, dash=None, z=2):
        self.ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=dash or "-", zorder=z, solid_capstyle="butt")

    def dot(self, x, y, r=5, fc=INK, ec=None, lw=1.5, z=4, marker="o"):
        self.ax.scatter([x], [y], s=(r * 0.72 * 2) ** 2, c=[fc], edgecolors=[ec or fc], linewidths=lw, zorder=z, marker=marker)

    def save(self, name: str) -> None:
        OUT.mkdir(parents=True, exist_ok=True)
        self.fig.savefig(OUT / name, dpi=200, facecolor=BG)
        plt.close(self.fig)
        print(f"wrote {(OUT / name).relative_to(REPO)}")


def chrome(c: Canvas, active: int, title: str, subtitle: str) -> None:
    """Top bar (48 px): workbook name, three navigation buttons, About; then the finding and one line."""
    c.rect(0, 0, W, 48, SURFACE)
    c.line(0, 48, W, 48, RULE)
    c.text(PAD, 24, "Feed exploration budget", 13, INK, "bold", va="center")
    x = 704
    for i, (lab, w) in enumerate([("1  Decision", 112), ("2  Where it hurts", 152), ("3  Budget workbench", 176)]):
        on = i == active
        c.rect(x, 12, w, 24, INK if on else SURFACE, INK, 1.2, z=2, round_=12)
        c.text(x + w / 2, 24, lab, 11, SURFACE if on else INK, "bold", ha="center", va="center", zorder=3)
        x += w + 8
    c.rect(W - PAD - 72, 12, 72, 24, SURFACE, ACCENT, 1.2, z=2, round_=12)
    c.text(W - PAD - 36, 24, "About", 11, ACCENT, "bold", ha="center", va="center", zorder=3)
    c.text(PAD, 64, title, 26, INK, "bold")
    c.text(PAD, 100, subtitle, 13, INK2)


# --- 1. Decision ---------------------------------------------------------------------------------
def decision() -> None:
    c = Canvas()
    k = {r["kpi_key"]: r for r in rows("kpis")}
    chrome(c, 0, "Exploration's real cost is bad targeting, not bad videos",
           "Random slots vs the recommended videos in the same feed request. KuaiRand, 26,955 users, Apr 23 to May 8, 2022.")
    rel = k["per_slot_effective_view"]["label"].split("(")[1].rstrip(")")
    tiles = [
        ("PER RANDOM SLOT", k["per_slot_effective_view"]["display"], f"good views vs recommended ({rel})", INK),
        ("WHOLE FEED AT 1.388%", f'{k["feed_effective_view_pp"]["display"]} · {k["feed_effective_view_relative"]["display"]}', "good-view rate, and share of its current level", INK),
        ("WHY", k["targeting_share"]["display"], "of the per-slot gap is targeting, not content", ACCENT),
        ("GUARDRAILS AT 1.388%", "Hold", f'dislikes {k["feed_hate_at_top_share"]["display"]}, fast skips {k["feed_fast_skip_at_top_share"]["display"]} (limit +2%); dance fails', INK),
    ]
    tw = (W - 2 * PAD - 3 * 16) / 4
    for i, (lab, val, sub, col) in enumerate(tiles):
        x = PAD + i * (tw + 16)
        c.line(x, 136, x + tw, 136, INK, 1.5)
        c.text(x, 146, lab, 10, INK3, "bold")
        c.text(x, 162, val, 30, col, "bold")
        c.text(x, 204, sub, 11, INK2)

    # Waterfall (left, 424 px)
    wf = rows("waterfall")
    x0, y0, w0 = PAD, 256, 424
    c.text(x0, y0, "Most of the gap is who sees the video", 15, INK, "bold")
    c.text(x0, y0 + 24, f"Good-view rate. Same-day sample: {int(wf[0]['sample_users']):,} users who saw both", 11, INK2)
    c.text(x0, y0 + 39, "random and recommended pool videos on the same day.", 11, INK2)
    base, top = 640, 336
    scale = (base - top) / 0.6
    for v in (0, 0.2, 0.4, 0.6):
        yy = base - v * scale
        c.line(x0 + 32, yy, x0 + w0, yy, RULE, 0.8, z=1)
        c.text(x0 + 26, yy, f"{int(v * 100)}%", 10, INK3, ha="right", va="center")
    bw, step = 72, 96
    for i, r in enumerate(wf):
        bx = x0 + 44 + i * step
        y1, y2 = base - fl(r, "bar_end") * scale, base - fl(r, "bar_start") * scale
        col = ACCENT if r["kind"] == "targeting" else CONTEXT_INK if r["kind"] == "content" else CONTEXT
        c.rect(bx, y1, bw, y2 - y1, col, z=3)
        c.text(bx + bw / 2, y1 - 5, r["display"], 13, ACCENT if r["kind"] == "targeting" else INK, "bold", ha="center", va="bottom")
        c.text(bx + bw / 2, base + 7, {"recommended": "Recommended", "content": "Content gap",
                                       "targeting": "Targeting gap", "random": "Random"}[r["step_key"]], 11, INK2, ha="center")
        if i < 3:
            c.line(bx + bw, y1, bx + step, y1, CONTEXT_INK, 1, ":")

    # Scorecard (right, 776 px)
    sc = rows("scorecard")
    sx, sy = 480, 256
    c.text(sx, sy, "Every engagement metric falls; both guardrails get worse", 15, INK, "bold")
    c.text(sx, sy + 24, "Random minus recommended, 95% interval on one relative axis. Red: a guardrail getting worse.", 11, INK2)
    cr = {"rec": sx + 286, "rnd": sx + 360, "d": sx + 446, "dp": sx + 504}
    hy = sy + 52
    c.text(sx, hy, "Metric", 10, INK3, "bold")
    for key, lab in (("rec", "Recommended"), ("rnd", "Random"), ("d", "Δ"), ("dp", "Δ %")):
        c.text(cr[key], hy, lab, 10, INK3, "bold", ha="right")
    ax0, ax1 = sx + 540, W - PAD
    dom = (-1.0, 1.5)
    px = lambda v: ax0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax1 - ax0)
    for v in (-1, 0, 1):
        c.text(px(v), hy, "0" if v == 0 else f"{'+' if v > 0 else MINUS}{abs(int(v * 100))}%", 10, INK3, ha="center")
    c.line(sx, hy + 16, ax1, hy + 16, INK, 1.2)
    y = hy + 22
    group = None
    for r in sc:
        if r["metric_group"] != group:
            group = r["metric_group"]
            c.text(sx, y + 3, group.upper(), 9.5, INK3, "bold")
            y += 18
        worse, prim = r["guardrail_worse"] == "true", r["is_primary"] == "true"
        if prim:
            c.rect(sx - 6, y - 3, ax1 - sx + 6, 21, ACCENT_WEAK, z=0)
        col = BAD if worse else ACCENT if prim else CONTEXT_INK
        c.text(sx, y, r["metric_label"], 11.5, INK, "bold" if prim else "normal")
        c.text(cr["rec"], y, r["recommended_display"], 11, INK2, ha="right")
        c.text(cr["rnd"], y, r["random_display"], 11, INK2, ha="right")
        c.text(cr["d"], y, r["delta_display"], 11, BAD if worse else INK, "bold", ha="right")
        c.text(cr["dp"], y, r["delta_rel_display"], 11, BAD if worse else INK, ha="right")
        yc = y + 7
        c.line(px(0), yc - 8, px(0), yc + 8, INK3, 0.8)
        c.line(px(fl(r, "delta_rel_ci_low")), yc, px(fl(r, "delta_rel_ci_high")), yc, col, 3)
        c.dot(px(fl(r, "delta_rel")), yc, 4, col)
        c.line(sx, y + 18, ax1, y + 18, RULE, 0.6, z=1)
        y += 22

    # Recommendation
    ry = 696
    c.line(PAD, ry - 12, W - PAD, ry - 12, RULE)
    c.text(PAD, ry, "RECOMMENDATION", 10, ACCENT, "bold")
    for i, s in enumerate(["1  Exploration up to 1.388% of the feed is safe to keep.",
                           "2  Keep dance videos out of the random pool.",
                           "3  Next, test 2-3% targeted exploration."]):
        c.text(200, ry - 2 + i * 24, s, 14, INK, "bold")
    c.text(720, ry, "Its payoff is long-run and was not measured here.", 11, INK2)
    c.text(720, ry + 18, "Next experiment: 4 arms, randomized by user, about 4 weeks.", 11, INK2)
    c.save("1-decision.png")


# --- 2. Where it hurts ----------------------------------------------------------------------------
FILL = {"worse": WORSE, "better": BETTER, "overlap": None, "not interpreted": None}


def where() -> None:
    c = Canvas()
    chrome(c, 1, "What is shown matters more than who sees it",
           "Each cell: random vs recommended for that segment. Color: worse or better than the whole feed in that metric.")
    heat = {(r["segment_key"], r["metric_key"]): r for r in rows("segment_metric")}

    def key(s):  # categories by good-view change (largest loss first), mixed last; other dimensions in order
        ev = heat.get((s["segment_key"], "effective_view"))
        by_value = s["dimension"] == "category_segment"
        return (int(s["dimension_order"]), s["mixed"] == "true", float(ev["relative"]) if by_value and ev else int(s["segment_order"]))

    segs = sorted((s for s in rows("segments") if s["dimension"] != "overall"), key=key)
    metrics = [("effective_view", "Good views"), ("new_category_effective_view", "Good views,\nnew category"),
               ("hate", "Dislikes"), ("fast_skip", "Fast skips")]
    hx, lab_w, cw, rh = PAD, 236, 80, 12.2
    cx0 = hx + lab_w
    c.text(hx, 128, "Segment × metric: Δ % for each segment", 14, INK, "bold")
    # legend: one line under the title, inside the heatmap's width
    lx, ly = hx, 152
    for fc, lab, w in ((WORSE, "Worse than the whole feed", 150), (BETTER, "Better", 58),
                       (SURFACE, "Interval overlaps the feed", 152), (MIXED_ROW, "Mixed group, not interpreted", 170)):
        c.rect(lx, ly, 12, 10, fc, RULE_STRONG if fc in (SURFACE, MIXED_ROW) else "none", 0.8, z=2)
        c.text(lx + 16, ly - 1, lab, 9.5, INK2)
        lx += 16 + w
    for i, (m, lab) in enumerate(metrics):
        cx = cx0 + i * cw + cw / 2
        c.text(cx, 186, lab, 10.5, INK, "bold", ha="center", va="bottom", linespacing=1.05)
        c.text(cx, 189, f"feed {heat[('category_segment/1', m)]['feed_relative_display']}", 9.5, INK3, ha="center")
    c.line(hx, 204, cx0 + 4 * cw, 204, INK, 1.2)
    y = 208
    dim, starts = None, {}
    sel_dim, sel_metric = "category_segment", 0
    for s in segs:
        if s["dimension"] != dim:
            if dim is not None:
                starts[dim] = (starts[dim][0], y)
                y += 4
                c.line(hx, y - 2, cx0 + 4 * cw, y - 2, RULE, 0.8)
            dim = s["dimension"]
            starts[dim] = (y, y)
        k, mixed = s["segment_key"], s["mixed"] == "true"
        if mixed:
            c.rect(hx + 20, y, lab_w - 20 + 4 * cw, rh, MIXED_ROW, z=1)
        name = s["segment_label"].replace("Mixed category group", "Mixed group").replace(" (not interpreted)", "")
        c.text(hx + 24, y + rh / 2, name + ("  · not interpreted" if mixed else ""), 9.8, INK3 if mixed else INK, va="center")
        for i, (m, _) in enumerate(metrics):
            r = heat[(k, m)]
            x = cx0 + i * cw
            fc = FILL[r["vs_feed_flag"]]
            if fc:
                c.rect(x + 1, y + 0.8, cw - 2, rh - 1.6, fc, z=2)
            c.text(x + cw / 2, y + rh / 2, r["relative_display"], 9.5, INK3 if mixed else INK, ha="center", va="center", zorder=3)
        y += rh
    starts[dim] = (starts[dim][0], y)
    short = {"category_segment": "Category", "duration_bucket": "Length", "activity_tercile": "Activity",
             "active_group": "App", "tenure_band": "Age", "follow_band": "Follows"}
    for d, (a, b) in starts.items():
        c.text(hx + 8, (a + b) / 2, short[d].upper(), 8.5, INK3, "bold", ha="center", va="center", rotation=90)
    a, b = starts[sel_dim]
    c.rect(cx0 + sel_metric * cw + 0.5, a, cw - 1, b - a, "none", INK, 2, z=5)  # selected: outline only

    # Detail panel (right): the clicked cell's dimension and metric
    labels = {s["segment_key"]: s for s in rows("segments")}
    det = [r for r in rows("segment_detail") if r["metric_key"] == "effective_view" and r["segment_key"].startswith("category_segment/")]
    det.sort(key=lambda r: (labels[r["segment_key"]]["mixed"] == "true", fl(r, "estimate")))
    px0, py0 = 632, 128
    c.rect(px0 - 12, py0 - 8, W - PAD - px0 + 12, 660, SURFACE, RULE, 1, z=0, round_=6)
    c.text(px0, py0, "Video category: every type loses good views; gaming the most", 14, INK, "bold")
    c.text(px0, py0 + 22, "Good views, random minus recommended, 95% interval. Click a heatmap cell to change dimension and metric.", 10.5, INK2)
    ax0, ax1 = px0 + 168, W - PAD - 64
    dom = (-0.45, -0.25)
    px = lambda v: ax0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax1 - ax0)
    ty, rr = py0 + 56, 24
    for v in (-0.45, -0.40, -0.35, -0.30, -0.25):
        c.text(px(v), ty, f"{MINUS}{abs(v * 100):.0f} pp", 9.5, INK3, ha="center")
        c.line(px(v), ty + 16, px(v), ty + 18 + len(det) * rr, RULE, 0.6, z=1)
    feed = fl(det[0], "feed_estimate")
    c.line(px(feed), ty + 14, px(feed), ty + 20 + len(det) * rr, INK3, 1.2, "--", z=2)
    c.text(px(feed), ty + 22 + len(det) * rr, f"Whole feed {det[0]['feed_estimate_display']}", 10, INK3, ha="center")
    c.text(ax1 + 34, ty, "vs rest", 9.5, INK3, ha="center")
    y = ty + 28
    for r in det:
        s = labels[r["segment_key"]]
        mixed, top = s["mixed"] == "true", r["most_harmful"] == "true"
        col = CONTEXT if mixed else ACCENT if top else INK
        name = s["segment_label"].replace("Mixed category group", "Mixed group").replace(" (not interpreted)", "")
        c.text(ax0 - 10, y, name, 10.5, INK3 if mixed else INK, "bold" if top else "normal", ha="right", va="center")
        c.line(px(fl(r, "ci_low")), y, px(fl(r, "ci_high")), y, col, 2)
        c.dot(px(fl(r, "estimate")), y, 4.2, col)
        if top:
            c.text(px(fl(r, "ci_high")) + 8, y, r["estimate_display"], 10.5, ACCENT, "bold", va="center")
        if not mixed and r["marker"] in ("strong", "bh"):
            c.dot(ax1 + 34, y, 4.5, INK if r["marker"] == "strong" else SURFACE, INK, 1.3, marker="D")
        y += rr
    ly = ty + 44 + len(det) * rr
    c.dot(px0 + 6, ly + 6, 4.5, INK, INK, marker="D")
    c.text(px0 + 18, ly, "Differs from the rest of its group: passes BH and the stricter BY", 10, INK2)
    c.dot(px0 + 6, ly + 22, 4.5, SURFACE, INK, 1.3, marker="D")
    c.text(px0 + 18, ly + 16, "Passes BH only", 10, INK2)
    c.text(px0, ly + 38, "At this sample size nearly every difference is significant; read the size of an effect, not its marker.", 10.5, INK)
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

    shown = sorted((r for r in b.values() if r["default_view"] == "true"), key=lambda r: -fl(r, "hate_rel_effect"))

    # Controls (left column, 240 px)
    cx, cwid = PAD, 240
    c.rect(cx, 128, cwid, 648, SURFACE, RULE, 1, z=0, round_=6)
    ix = cx + 16
    c.text(ix, 144, "EXPLORATION SHARE", 10, INK3, "bold")
    c.text(ix, 160, "1.388%", 26, INK, "bold")
    c.rect(ix, 200, cwid - 32, 4, INK, z=2)
    c.dot(ix + cwid - 32, 202, 6.5, SURFACE, INK, 2)
    c.text(ix, 212, "0.658%", 9.5, INK3)
    c.text(ix + cwid - 32, 212, "1.388%", 9.5, INK3, ha="right")
    c.text(ix, 230, "Above 1.388% is untested.", 10, INK2)
    c.text(ix, 264, "GUARDRAIL LIMIT", 10, INK3, "bold")
    c.rect(ix, 282, 72, 28, BG, RULE_STRONG, 1, z=1, round_=4)
    c.text(ix + 36, 296, "2.0%", 14, INK, "bold", ha="center", va="center", zorder=2)
    c.rect(ix + 84, 285, 104, 22, ACCENT_WEAK, z=1, round_=11)
    c.text(ix + 136, 296, "pre-registered", 10, ACCENT, "bold", ha="center", va="center", zorder=2)
    c.text(ix, 318, "Any other value is labelled what-if.", 10, INK2)
    c.text(ix, 350, "SEGMENTS", 10, INK3, "bold")
    c.rect(ix, 368, 100, 24, INK, z=1, round_=12)
    c.text(ix + 50, 380, "Binding (8)", 10.5, SURFACE, "bold", ha="center", va="center", zorder=2)
    c.rect(ix + 108, 368, 100, 24, SURFACE, INK, 1, z=1, round_=12)
    c.text(ix + 158, 380, "All (45)", 10.5, INK, "bold", ha="center", va="center", zorder=2)
    c.line(ix, 412, ix + cwid - 32, 412, RULE)
    sel = b["overall/all"]
    c.text(ix, 426, "SELECTED: WHOLE FEED", 10, INK3, "bold")
    c.text(ix, 444, "Clear", 20, INK, "bold")
    # At share line: where the segment stands at the chosen share (same linear rule as the dots)
    g = bind(sel)
    now = share * fl(sel, f"{g[0]}_rel_effect")
    past = share >= g[1]
    c.text(ix, 472, f"At {share * 100:.3f}%: {'past' if past else 'within'} the limit,", 11, BAD if past else INK, "bold")
    c.text(ix, 487, f"{'dislikes' if g[0] == 'hate' else 'fast skips'} {signed(now * 100, 2)}%", 11, BAD if past else INK, "bold")
    c.text(ix, 506, "No guardrail reaches the 2.0% limit", 10, INK2)
    c.text(ix, 520, "up to 1.388%, the highest share in the data.", 10, INK2)
    c.text(ix, 548, "COST PER 1,000 FEED IMPRESSIONS", 10, INK3, "bold")
    for i, (key, lab) in enumerate([("effective_view_per_impression", "good views"), ("new_author_follow_per_impression", "follows of a new creator"),
                                    ("new_category_effective_view_per_impression", "good views in a new category")]):
        v = share * fl(sel, key) * 1000
        c.text(ix, 566 + i * 54, signed(v, 1 if abs(v) >= 1 else 3), 22, INK, "bold")
        c.text(ix, 594 + i * 54, lab, 10.5, INK2)

    # Main panel: dislikes at the chosen share vs the limit
    mx, my = 288, 128
    c.text(mx, my, "Dislikes at 1.388%: only dance is clearly past the limit", 14, INK, "bold")
    c.text(mx, my + 22, "Change in the feed's dislike rate at the chosen share, 95% interval. Violet line: the limit.", 10.5, INK2)
    ax0, ax1 = mx + 176, 760
    dom = (-0.01, 0.10)
    px = lambda v: ax0 + (v - dom[0]) / (dom[1] - dom[0]) * (ax1 - ax0)
    ty = my + 56
    for v in (0, 0.02, 0.04, 0.06, 0.08, 0.10):
        c.text(px(v), ty, f"+{v * 100:.0f}%" if v else "0%", 9.5, INK3, ha="center")
    ry0, rh = ty + 34, 40
    n = len(shown)
    c.line(px(0), ry0 - 12, px(0), ry0 + n * rh - 16, INK3, 0.8)
    c.line(px(LIMIT), ry0 - 14, px(LIMIT), ry0 + n * rh - 16, ACCENT, 2.2, z=3)
    c.text(px(LIMIT), ry0 + n * rh - 12, "limit 2.0%", 10.5, ACCENT, "bold", ha="center")
    # Binding-share panel, row-aligned
    bx0, bx1 = 832, W - PAD - 8
    bpx = lambda v: bx0 + v / 0.03 * (bx1 - bx0)
    c.text(bx0 - 16, my, "Where each segment reaches the limit", 14, INK, "bold")
    c.text(bx0 - 16, my + 22, "Share at which its first guardrail hits the limit.", 10.5, INK2)
    c.rect(bpx(SHARE_MAX), ry0 - 14, bpx(0.03) - bpx(SHARE_MAX), n * rh - 2, UNTESTED, z=0)
    c.rect(bpx(0), ry0 - 14, bpx(SHARE_MIN) - bpx(0), n * rh - 2, "#f7f6f8", z=0)
    c.text((bpx(SHARE_MAX) + bpx(0.03)) / 2, ry0 + n * rh - 12, "Untested, needs a new test", 10.5, INK3, "bold", ha="center")
    for v in (0, 0.01, 0.02, 0.03):
        c.text(bpx(v), ty, f"{v * 100:.0f}%", 9.5, INK3, ha="center")
    c.line(bpx(share), ry0 - 14, bpx(share), ry0 + n * rh - 16, INK, 1.5, z=3)
    c.text(bpx(share), ry0 - 30, "now 1.388%", 9.5, INK, "bold", ha="center")
    for i, r in enumerate(shown):
        y = ry0 + i * rh
        st = status(r)
        col = BAD if st != "clear" else CONTEXT_INK
        if r["segment_key"] == "overall/all":
            c.rect(mx - 6, y - 15, W - PAD - mx + 6, rh - 8, "#f3f2ee", z=0)
        c.text(ax0 - 10, y, labels[r["segment_key"]]["segment_label"], 11, INK, "bold" if st == "actionable" else "normal", ha="right", va="center")
        lo, mid, hi = (share * fl(r, f"hate_rel_{x}") for x in ("low", "effect", "high"))
        c.line(px(lo), y, px(hi), y, col, 2.2)
        c.dot(px(mid), y, 5, col if st != "watch" else SURFACE, col, 1.8)
        tag = {"actionable": "Actionable", "watch": "Watch", "clear": "Clear"}[st]
        c.text(px(hi) + 7, y, f"{signed(mid * 100, 2)}%  {tag}", 10.5, BAD if st != "clear" else INK3, "bold" if st != "clear" else "normal", va="center")
        g = bind(r)
        if st == "clear":  # never extrapolated past the data
            c.ax.annotate("", xy=(bpx(SHARE_MAX) + 20, y), xytext=(bpx(SHARE_MAX) + 4, y),
                          arrowprops=dict(arrowstyle="-|>", color=CONTEXT_INK, lw=1.4), zorder=4)
            c.text(bpx(SHARE_MAX) + 26, y, "beyond 1.388%", 10, INK3, va="center")
        elif g:
            bs = g[1]
            below = bs < SHARE_MIN
            c.dot(bpx(bs), y, 5, col if st != "watch" else SURFACE, col, 1.8)
            c.text(bpx(bs) + (9 if below else -9), y, f"{bs * 100:.3f}%" + (" below the data" if below else ""), 10, INK2,
                   ha="left" if below else "right", va="center")
    ly = ry0 + n * rh + 20
    for j, (fc, ec, lw, lab) in enumerate([(BAD, BAD, 1, "Actionable: past the limit even at the low end of its interval"),
                                           (SURFACE, BAD, 1.8, "Watch: past the limit at the estimate; interval too wide to be sure"),
                                           (CONTEXT_INK, CONTEXT_INK, 1, "Clear: within the limit up to 1.388%")]):
        c.dot(mx + 6, ly + 6 + j * 20, 4.5, fc, ec, lw)
        c.text(mx + 18, ly + j * 20, lab, 10.5, INK2)
    c.save("3-budget.png")


if __name__ == "__main__":
    decision()
    where()
    budget()
