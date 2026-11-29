"""Build the dashboard's data files from committed exports (D61). Standard library only; no BigQuery.

Reads exports/*.csv and two seeds, and writes one JSON file per dashboard page to exports/dashboard/.
Source rows are copied as they are (a few rows dropped, listed below), with the source file's SHA-256
so a stale build is caught. The few numbers the pages show that are not a column in an export (random
rates, the waterfall's random rate, shares and counts) are derived here, in DERIVED below, so the
browser only formats numbers and never computes them. Each table is stored as columns plus one row per
line.

Usage:
  python scripts/build_dashboard_data.py          # write exports/dashboard/*.json and exports/tableau/*.csv
  python scripts/build_dashboard_data.py --check  # fail if a committed file is stale or a check fails

The Tableau CSVs (docs/tableau_data_dictionary.md) are tidy views of the same JSON tables, joined on
segment_key ("dimension/segment") and metric_key, with display strings formatted as on the site.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPO_ROOT / "exports" / "dashboard"
TABLEAU_DIR = REPO_ROOT / "exports" / "tableau"


def keep_all(row: dict) -> bool:
    return True


def not_session_exit(row: dict) -> bool:
    # Session exit is not identifiable from these logs (D53); it never reaches the dashboard.
    return not row["analysis"].startswith("A_session_exit")


# page -> table name -> (source path relative to the repo, row filter, key columns that must be unique)
PAGES: dict[str, dict[str, tuple[str, object, list[str]]]] = {
    "headline": {
        "comparison_a": ("exports/comparison_a_prod.csv", not_session_exit,
                         ["analysis", "metric", "variant", "weighting"]),
        "missing_duration": ("exports/missing_duration_by_arm_prod.csv", keep_all, ["is_rand"]),
        "load_tables": ("docs/load_manifest.md", keep_all, ["table"]),
        "dbt_nodes": ("exports/build/dbt_nodes.csv", keep_all, ["resource_type", "name"]),
        "bytes_billed": ("exports/build/bytes_billed_by_month.csv", keep_all, ["month_pt"]),
        "power_next": ("exports/memo/power_next_experiment.csv", keep_all, ["alpha"]),
    },
    "decomposition": {
        "comparison_c": ("exports/comparison_c_prod.csv", keep_all, ["metric", "variant", "term"]),
        "comparison_b": ("exports/comparison_b_prod.csv", keep_all, ["metric", "variant"]),
        "bridge_b_c": ("exports/bridge_b_c_prod.csv", keep_all, ["metric"]),
        "comparison_c_vs_a": ("exports/comparison_c_vs_a_prod.csv", keep_all, ["metric"]),
        "comparison_c_sample": ("exports/comparison_c_sample_prod.csv", keep_all, ["group"]),
        "pool_attributes": ("exports/health/hc02b_pool_attributes.csv", keep_all, ["video_set"]),
    },
    "segments": {
        "segments": ("exports/segments_prod.csv", keep_all, ["dimension", "segment", "metric"]),
        "merge_map": ("dbt/seeds/segment_merge_map.csv", keep_all, ["dimension", "segment"]),
        "category_labels": ("dbt/seeds/category_labels.csv", keep_all, ["category_segment"]),
        "duration_buckets": ("dbt/seeds/frozen_duration_buckets.csv", keep_all, ["duration_bucket"]),
        "band_map": ("dbt/seeds/segment_band_map.csv", keep_all, ["dimension", "band"]),
    },
    "budget": {
        "budget": ("exports/exploration_budget_prod.csv", keep_all, ["dimension", "segment"]),
        "category_labels": ("dbt/seeds/category_labels.csv", keep_all, ["category_segment"]),
        "duration_buckets": ("dbt/seeds/frozen_duration_buckets.csv", keep_all, ["duration_bucket"]),
        "band_map": ("dbt/seeds/segment_band_map.csv", keep_all, ["dimension", "band"]),
    },
}

INT_RE = re.compile(r"^-?\d+$")


def is_number(s: str) -> bool:
    try:
        float(s)
    except ValueError:
        return False
    return s.strip().lower() not in ("nan", "inf", "-inf", "infinity", "-infinity")


def column_type(values: list[str]) -> str:
    """One type per column: bool, int, float, or str. Empty cells are null and do not set the type."""
    present = [v for v in values if v != ""]
    if present and all(v in ("True", "False") for v in present):
        return "bool"
    if present and all(INT_RE.match(v) for v in present):
        return "int"
    if present and all(is_number(v) for v in present):
        return "float"
    return "str"


def convert(value: str, kind: str):
    if value == "":
        return None
    if kind == "bool":
        return value == "True"
    if kind == "int":
        return int(value)
    if kind == "float":
        return float(value)
    return value


def load_manifest_csv(text: str) -> list[str]:
    """The 'BigQuery tables' table of docs/load_manifest.md, as CSV lines (counts only)."""
    section = text.split("## BigQuery tables", 1)[1].split("\n## ", 1)[0]
    out = ["table,parquet_rows,bigquery_rows,event_dates"]
    for line in section.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[1].replace(",", "").isdigit():
            out.append(",".join([cells[0], cells[1].replace(",", ""), cells[2].replace(",", ""), cells[3]]))
    return out


def read_table(path: str, keep, key: list[str]) -> tuple[dict, dict]:
    raw = (REPO_ROOT / path).read_bytes()
    lines = raw.decode("utf-8").splitlines()
    if path.endswith(".md"):
        lines = load_manifest_csv(raw.decode("utf-8"))
    reader = csv.DictReader(lines)
    columns = list(reader.fieldnames or [])
    rows = [r for r in reader if keep(r)]
    types = {c: column_type([r[c] for r in rows]) for c in columns}
    table = {"columns": columns, "types": [types[c] for c in columns],
             "rows": [[convert(r[c], types[c]) for c in columns] for r in rows]}
    seen = set()
    for r in rows:
        k = tuple(r[c] for c in key)
        if k in seen:
            raise SystemExit(f"{path}: duplicate key {dict(zip(key, k))}")
        seen.add(k)
    source = {"path": path, "sha256": hashlib.sha256(raw).hexdigest(), "rows_kept": len(rows)}
    return table, source


def value_type(values: list) -> str:
    present = [v for v in values if v is not None]
    if present and all(isinstance(v, bool) for v in present):
        return "bool"
    if present and all(isinstance(v, int) and not isinstance(v, bool) for v in present):
        return "int"
    if present and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in present):
        return "float"
    return "str"


def as_table(columns: list[str], rows: list[list]) -> dict:
    types = [value_type([r[i] for r in rows]) for i in range(len(columns))]
    return {"columns": columns, "types": types, "rows": rows}


def recs(table: dict) -> list[dict]:
    return [dict(zip(table["columns"], r)) for r in table["rows"]]


A_METRICS = ["effective_view", "naive_completion", "watch_time_ms", "like_", "comment_", "forward_",
             "profile_enter", "new_author_follow", "new_category_effective_view", "hate", "fast_skip"]


def a_main(src: dict) -> dict[str, dict]:
    rows = [r for r in recs(src["comparison_a"])
            if r["analysis"] == "A_request" and r["variant"] == "main" and r["weighting"] == "equal_user"]
    return {r["metric"]: r for r in rows}


def c_main(src: dict, metric: str) -> dict[str, dict]:
    return {r["term"]: r for r in recs(src["comparison_c"]) if r["variant"] == "main" and r["metric"] == metric}


# The next experiment proposed in docs/memo.md (design parameters, not results): four arms randomized by
# user for about four weeks, dance excluded from the random pool in every arm. The control share is the
# top observed share; the guardrail limit is the pre-registered 2% (D48). Sample sizes come from
# scripts/power_next_experiment.py (exports/memo/power_next_experiment.csv).
NEXT_WEEKS = 4
GUARDRAIL_LIMIT = 0.02
NEXT_ARMS = [  # arm, share (None = the top observed share), how pool videos are chosen, targeted
    ("Control", None, "at random (current policy)", False),
    ("Random 2%", 0.02, "at random", False),
    ("Targeted 2%", 0.02, "matched to the user's interests", True),
    ("Targeted 3%", 0.03, "matched to the user's interests", True),
]


def derive_headline(src: dict) -> dict:
    a = a_main(src)
    score = []
    for m in A_METRICS:
        r = a[m]
        base, est, lo, hi = r["baseline_rec"], r["estimate"], r["ci_low"], r["ci_high"]
        # Random-arm level = recommended level + random-minus-recommended difference (same weighting).
        # Relative interval = absolute interval / recommended rate (baseline treated as fixed, as in D59).
        score.append([m, base, base + est, est, lo, hi, r["relative"], lo / base, hi / base,
                      r["bootstrap_and_regression_agree"]])
    c = c_main(src, "effective_view")
    rec, content, targeting = c["total"]["baseline_rec_all"], c["content"]["estimate"], c["targeting"]["estimate"]
    shares = [r["recommended_share"] for r in recs(src["budget"]) if r["recommended_share"] is not None]
    ev = a["effective_view"]
    loads = {r["table"]: r for r in recs(src["load_tables"])}
    nodes = recs(src["dbt_nodes"])
    models = [n for n in nodes if n["resource_type"] == "model"]
    billed = recs(src["bytes_billed"])
    (pn,) = recs(src["power_next"])
    build = [[
        sum(loads[t]["bigquery_rows"] for t in ("log_random_treat", "log_standard_pre", "log_standard_treat")),
        loads["user_features"]["bigquery_rows"], loads["video_features_basic"]["bigquery_rows"],
        sum(r["bytes_billed"] for r in billed), max(r["snapshot_date"] for r in billed),
        len(models), *(sum(n["layer"] == layer for n in models) for layer in ("staging", "intermediate", "marts")),
        sum(n["resource_type"] == "test" for n in nodes), sum(n["resource_type"] == "seed" for n in nodes),
    ]]
    return {
        "scorecard": (as_table(["metric", "recommended_rate", "random_rate", "estimate", "ci_low", "ci_high",
                                "relative", "relative_ci_low", "relative_ci_high", "methods_agree"], score),
                      ["comparison_a"]),
        "waterfall": (as_table(["recommended_rate", "content_gap", "targeting_gap", "random_rate", "total_gap",
                                "targeting_share", "n_users", "a_gap"],
                               [[rec, content, targeting, rec - content - targeting, c["total"]["estimate"],
                                 targeting / c["total"]["estimate"], c["total"]["n_users"], -ev["estimate"]]]),
                      ["comparison_c", "comparison_a"]),
        # Feed-level effective-view change at the top observed share (D48's linear rule: share x the
        # random-minus-recommended difference), absolute and relative to the feed's rate.
        "headline_facts": (as_table(["n_users", "n_random_requests", "n_metrics", "all_methods_agree", "top_share",
                                     "feed_effective_view_change", "feed_effective_view_relative"],
                                    [[ev["n_users"], ev["n_units"], len(score),
                                      all(r[-1] is True for r in score), max(shares),
                                      max(shares) * ev["estimate"], max(shares) * ev["relative"]]]),
                           ["comparison_a", "budget"]),
        "next_arms": (as_table(["arm", "share", "pool", "targeted"],
                               [[arm, max(shares) if s is None else s, pool, tg] for arm, s, pool, tg in NEXT_ARMS]),
                      ["budget"]),
        "next_facts": (as_table(["weeks", "guardrail_limit", "slot_users_per_arm", "slot_delta", "feed_users_per_arm",
                                 "feed_users_total", "feed_delta", "hate_mde_relative", "power", "alpha", "comparisons"],
                                [[NEXT_WEEKS, GUARDRAIL_LIMIT, pn["slot_users_per_arm"], pn["slot_delta"],
                                  pn["feed_users_per_arm"], pn["feed_users_total_four_arms"], pn["feed_delta"],
                                  pn["hate_mde_at_feed_n"] / pn["hate_mean"], pn["power"], pn["alpha"],
                                  pn["comparisons"]]]),
                       ["power_next"]),
        "build_facts": (as_table(["raw_log_rows", "n_users_dataset", "n_videos", "bytes_billed_total",
                                  "bytes_snapshot_date", "n_models", "n_models_staging", "n_models_intermediate",
                                  "n_models_marts", "n_tests", "n_seeds"], build),
                        ["load_tables", "dbt_nodes", "bytes_billed"]),
    }


def derive_decomposition(src: dict) -> dict:
    c = c_main(src, "effective_view")
    total, content, targeting = (c[k]["estimate"] for k in ("total", "content", "targeting"))
    # B: each pool video's rate when recommended vs when random (random = recommended + difference).
    b = {r["metric"]: r for r in recs(src["comparison_b"]) if r["variant"] == "main"}
    dumbbell = [[m, b[m]["baseline_rec"], b[m]["baseline_rec"] + b[m]["estimate"], b[m]["estimate"], b[m]["ci_low"],
                 b[m]["ci_high"], b[m]["relative"], b[m]["bootstrap_and_regression_agree"], b[m]["n_videos"]]
                for m in A_METRICS]
    # C in random-minus-recommended terms (the export is recommended minus random), as on page 1.
    decomp = []
    for m in A_METRICS:
        cm = c_main(src, m)
        row = [m]
        for term in ("total", "content", "targeting"):
            r = cm[term]
            row += [-r["estimate"], -r["ci_high"], -r["ci_low"], r["bootstrap_and_regression_agree"]]
        row.append(cm["targeting"]["estimate"] / cm["total"]["estimate"])
        decomp.append(row)
    pool = {r["video_set"]: json.loads(r["duration_ms_deciles"]) for r in recs(src["pool_attributes"])}
    bridge = {r["metric"]: r for r in recs(src["bridge_b_c"])}
    ev = bridge["effective_view"]
    h, hc, hb = bridge["hate"], c_main(src, "hate"), b["hate"]
    return {
        "decomposition_facts": (as_table(
            ["total_gap", "content_gap", "targeting_gap", "targeting_share", "effective_view_methods_agree"],
            [[total, content, targeting, targeting / total,
              all(c[k]["bootstrap_and_regression_agree"] is True for k in ("total", "content", "targeting"))]]),
            ["comparison_c"]),
        "dumbbell": (as_table(["metric", "recommended_rate", "random_rate", "estimate", "ci_low", "ci_high", "relative",
                               "methods_agree", "n_videos"], dumbbell), ["comparison_b"]),
        "decomposition_table": (as_table(
            ["metric", "total", "total_ci_low", "total_ci_high", "total_agree", "content", "content_ci_low",
             "content_ci_high", "content_agree", "targeting", "targeting_ci_low", "targeting_ci_high",
             "targeting_agree", "targeting_share"], decomp), ["comparison_c"]),
        # HC 2: median (5th of 11 decile edges) duration of distinct videos; the standard side is the dev sample.
        "pool_length": (as_table(["pool_median_s", "standard_median_s", "standard_source"],
                                 [[pool["pool"][5] / 1000, pool["standard_exposed_dev5"][5] / 1000, "dev sample"]]),
                        ["pool_attributes"]),
        "bridge_effective_view": (as_table(
            ["b_all", "b_on_c_sample", "b_on_c_sample_ci_low", "b_on_c_sample_ci_high", "c_targeting", "sample_part",
             "weighting_part", "share_random_items_kept", "b_n_videos", "b_on_c_sample_n_videos"],
            [[ev["b_all"], ev["b_on_c_sample"], ev["b_on_c_sample_ci_low"], ev["b_on_c_sample_ci_high"],
              ev["c_targeting_rand_minus_rec"], ev["sample_part"], ev["weighting_part"], ev["share_random_items_kept"],
              b["effective_view"]["n_videos"], ev["b_on_c_sample_n_videos"]]]), ["bridge_b_c", "comparison_b"]),
        "hate_facts": (as_table(
            ["c_total_rise", "c_content_rise", "c_content_agree", "c_targeting_rise", "c_targeting_agree",
             "targeting_share", "b_all", "b_all_ci_low", "b_all_ci_high", "b_all_agree", "b_on_c_sample",
             "b_on_c_sample_ci_low", "b_on_c_sample_ci_high", "b_on_c_sample_agree"],
            [[-hc["total"]["estimate"], -hc["content"]["estimate"], hc["content"]["bootstrap_and_regression_agree"],
              -hc["targeting"]["estimate"], hc["targeting"]["bootstrap_and_regression_agree"],
              hc["targeting"]["estimate"] / hc["total"]["estimate"], hb["estimate"], hb["ci_low"], hb["ci_high"],
              hb["bootstrap_and_regression_agree"], h["b_on_c_sample"], h["b_on_c_sample_ci_low"],
              h["b_on_c_sample_ci_high"], h["b_on_c_sample_agree"]]]), ["comparison_c", "comparison_b", "bridge_b_c"]),
    }


def derive_segments(src: dict) -> dict:
    labels = {r["category_segment"]: r["label_en"] for r in recs(src["category_labels"])}
    ev = [r for r in recs(src["segments"]) if r["metric"] == "effective_view"]
    cats = [r for r in ev if r["dimension"] == "category_segment" and r["interpretable"] is True]
    worst = min(cats, key=lambda r: r["estimate"])
    best = max(cats, key=lambda r: r["estimate"])
    labs = {(r[0], r[1]): r for r in segment_labels(src)["segment_labels"][0]["rows"]}
    all_rows = recs(src["segments"])
    # Points for the dot plot: relative interval = absolute interval / the segment's recommended rate.
    # Marker for the contrast with the rest of the dimension (D57, D59): "strong" if it is a finding under
    # both BH and BY (both methods, same sign), "bh" if under BH only, "none" otherwise.
    points = []
    for r in all_rows:
        marker = "strong" if r["finding_by"] is True else "bh" if r["finding_bh"] is True else "none"
        base = r["baseline_rec"]
        points.append([r["dimension"], r["segment"], r["metric"], r["estimate"], r["ci_low"], r["ci_high"], base,
                       r["relative"], r["ci_low"] / base, r["ci_high"] / base, marker, r["effect_agree"],
                       r["n_users"]])
    a = a_main(src)
    reference = [[m, a[m]["estimate"], a[m]["relative"]] for m in ("effective_view", "new_author_follow",
                                                                    "new_category_effective_view", "hate", "fast_skip")]
    by = {(r["dimension"], r["segment"], r["metric"]): r for r in all_rows}
    buckets = {r["duration_bucket"]: r for r in recs(src["duration_buckets"])}
    dur = [r for r in ev if r["dimension"] == "duration_bucket"]
    upper = lambda s: buckets[max(int(x) for x in s.split("+"))]["upper_inclusive_ms"]
    short = [r["estimate"] for r in dur if upper(r["segment"]) is not None and upper(r["segment"]) <= 60000]
    long_ = [r["estimate"] for r in dur if upper(r["segment"]) is None or upper(r["segment"]) > 60000]
    t3, t1 = by[("activity_tercile", "3", "effective_view")], by[("activity_tercile", "no_pre_period+1", "effective_view")]
    callouts = [[worst["segment"], labels[worst["segment"]], worst["estimate"], best["segment"], labels[best["segment"]],
                 best["estimate"], max(short), min(short), max(long_), min(long_),
                 labs[("activity_tercile", "3")][2], t3["estimate"], t3["relative"], t3["baseline_rec"],
                 labs[("activity_tercile", "no_pre_period+1")][2], t1["estimate"], t1["relative"], t1["baseline_rec"]]]
    nc = lambda d, s: by[(d, s, "new_category_effective_view")]
    ncr = [nc("activity_tercile", "2"), nc("activity_tercile", "3"), nc("activity_tercile", "no_pre_period+1"),
           nc("active_group", "new_or_low+middle_active")]
    new_cat = [[labs[("activity_tercile", "2")][2], ncr[0]["estimate"], ncr[0]["effect_agree"],
                labs[("activity_tercile", "3")][2], ncr[1]["estimate"], ncr[1]["effect_agree"],
                labs[("activity_tercile", "no_pre_period+1")][2], ncr[2]["estimate"], ncr[2]["effect_agree"],
                labs[("active_group", "new_or_low+middle_active")][2], ncr[3]["estimate"], ncr[3]["effect_agree"]]]
    page3 = {
        "segment_points": (as_table(["dimension", "segment", "metric", "estimate", "ci_low", "ci_high", "baseline_rec",
                                     "relative", "relative_ci_low", "relative_ci_high", "marker", "effect_agree",
                                     "n_users"], points), ["segments"]),
        "segment_reference": (as_table(["metric", "estimate", "relative"], reference), ["comparison_a"]),
        "segment_callouts": (as_table(
            ["worst_category", "worst_label", "worst_estimate", "best_category", "best_label", "best_estimate",
             "short_min_cost", "short_max_cost", "long_min_cost", "long_max_cost", "most_active_label",
             "most_active_estimate", "most_active_relative", "most_active_baseline", "low_active_label",
             "low_active_estimate", "low_active_relative", "low_active_baseline"], callouts),
            ["segments", "duration_buckets"]),
        "new_category_note": (as_table(
            ["mid_label", "mid_estimate", "mid_agree", "most_label", "most_estimate", "most_agree", "low_label",
             "low_estimate", "low_agree", "group_label", "group_estimate", "group_agree"], new_cat), ["segments"]),
    }
    return {**segment_labels(src), **page3, "segments_facts": (as_table(
        ["worst_category", "worst_label", "worst_estimate", "best_category", "best_label", "best_estimate",
         "effective_view_methods_agree_all"],
        [[worst["segment"], labels[worst["segment"]], worst["estimate"], best["segment"], labels[best["segment"]],
          best["estimate"], all(r["effect_agree"] is True for r in ev)]]),
        ["segments", "category_labels"])}


# Plain segment labels, generated from the seeds so they never drift from the data (D61).
TERCILE_ORDER = {"no_pre_period+1": 1, "2": 2, "3": 3}
ACTIVE_GROUP_ORDER = {"new_or_low+middle_active": 1, "full_active": 2, "high_active": 3}  # make_segment_merges.py
TERCILE_LABELS = {"no_pre_period+1": "Low-activity or new users", "2": "Mid-activity users", "3": "Most active users"}
ACTIVE_GROUP_LABELS = {"full_active": "Full-active users (app's label)", "high_active": "High-active users (app's label)",
                       "new_or_low+middle_active": "New, low or mid-active users (app's label)"}


def seconds_text(ms: float) -> str:
    s = ms / 1000
    return f"{round(s)} s" if s < 90 else f"{s / 60:.1f} min"


def duration_label(segment: str, buckets: dict[int, dict]) -> str:
    parts = [int(x) for x in segment.split("+")]
    lo = buckets[min(parts)]["lower_exclusive_ms"]
    hi = buckets[max(parts)]["upper_inclusive_ms"]
    if lo is None:
        return f"Videos under {seconds_text(hi)}"
    if hi is None:
        return f"Videos over {seconds_text(lo)}"
    lo_t, hi_t = seconds_text(lo), seconds_text(hi)
    if lo_t.split()[1] == hi_t.split()[1]:
        return f"Videos {lo_t.split()[0]} to {hi_t}"
    return f"Videos {lo_t} to {hi_t}"


def band_range(band: str) -> tuple[int, int | None]:
    """'8-14' -> (8, 14); '730+' -> (730, None); '0' -> (0, 0); '(10,50]' -> (11, 50)."""
    if band.endswith("+"):
        return int(band[:-1]), None
    if band.startswith("("):
        lo, hi = band.strip("(]").split(",")
        return int(lo) + 1, int(hi)
    if "-" in band:
        lo, hi = band.split("-")
        return int(lo), int(hi)
    return int(band), int(band)


def band_label(dimension: str, merged: str, band_map: list[dict]) -> str:
    source = "register_days_range" if dimension == "tenure_band" else "follow_user_num_range"
    ranges = [band_range(r["band"]) for r in band_map if r["dimension"] == source and r["merged_band"] == merged]
    if not ranges:
        raise SystemExit(f"labels: {dimension} band {merged} is not in segment_band_map.csv")
    lo = min(r[0] for r in ranges)
    hi = None if any(r[1] is None for r in ranges) else max(r[1] for r in ranges)
    if dimension == "tenure_band":
        return f"Account age {lo} days or more" if hi is None else f"Account age {lo} to {hi} days"
    return f"Follows {lo} or more accounts" if hi is None else f"Follows {lo} to {hi} accounts"


def segment_labels(src: dict) -> dict:
    cats = {r["category_segment"]: r["label_en"] for r in recs(src["category_labels"])}
    buckets = {r["duration_bucket"]: r for r in recs(src["duration_buckets"])}
    band_map = recs(src["band_map"])
    pairs = [(r["dimension"], r["segment"]) for r in recs(src["budget"])]
    mixed = sorted(s for d, s in pairs if d == "category_segment" and "+" in s)
    rows = []
    for dim, seg in pairs:
        members = None
        if dim == "overall":
            label, group = "Whole feed", "overall"
        elif dim == "category_segment":
            group = "content"
            if "+" in seg:
                label = f"Mixed category group {mixed.index(seg) + 1} (not interpreted)"
                members = ", ".join(cats[c] for c in seg.split("+"))
            else:
                label = cats[seg]
        elif dim == "duration_bucket":
            label, group = duration_label(seg, buckets), "content"
        elif dim == "activity_tercile":
            label, group = TERCILE_LABELS[seg], "users"
        elif dim == "active_group":
            label, group = ACTIVE_GROUP_LABELS[seg], "users"
        else:
            label, group = band_label(dim, seg, band_map), "users"
        if dim == "duration_bucket":
            order = min(int(x) for x in seg.split("+"))
        elif dim in ("tenure_band", "follow_band"):
            source = "register_days_range" if dim == "tenure_band" else "follow_user_num_range"
            order = min(r["band_order"] for r in band_map if r["dimension"] == source and r["merged_band"] == seg)
        elif dim == "activity_tercile":
            order = TERCILE_ORDER[seg]
        elif dim == "active_group":
            order = ACTIVE_GROUP_ORDER[seg]
        else:
            order = 0  # categories are listed by name
        rows.append([dim, seg, label, group, members is not None, members, order])
    return {"segment_labels": (as_table(["dimension", "segment", "label", "group", "mixed", "members", "order"], rows),
                               ["budget", "category_labels", "duration_buckets", "band_map"])}


COST_METRICS = ["effective_view", "new_author_follow", "new_category_effective_view"]


def derive_budget(src: dict) -> dict:
    segs = [r for r in recs(src["budget"]) if r["dimension"] != "overall"]
    clear = [r for r in segs if r["binding_guardrail"] == "none in range"]
    # Per-impression A estimates behind the budget's costs (exploration_budget.py: cost per 1,000 =
    # share x estimate x 1,000), so the simulator can show costs at any share in the range.
    seg_est = {(r["dimension"], r["segment"], r["metric"]): r["estimate"] for r in recs(src["segments"])}
    a = a_main(src)
    costs = []
    for r in recs(src["budget"]):
        key = (r["dimension"], r["segment"])
        est = [a[m]["estimate"] if key == ("overall", "all") else seg_est[(*key, m)] for m in COST_METRICS]
        costs.append([*key, *est])
    return {
        **segment_labels(src),
        "budget_facts": (as_table(["n_segments", "n_no_guardrail_crossed"], [[len(segs), len(clear)]]), ["budget"]),
        "budget_estimates": (as_table(["dimension", "segment", *[f"{m}_estimate" for m in COST_METRICS]], costs),
                             ["budget", "segments", "comparison_a"]),
    }


DERIVED = {"headline": derive_headline, "decomposition": derive_decomposition,
           "segments": derive_segments, "budget": derive_budget}


def read_all() -> dict[str, tuple[dict, dict]]:
    out = {}
    for page in PAGES.values():
        for name, (path, keep, key) in page.items():
            out[name] = read_table(path, keep, key)
    return out


def render(page: str, all_src: dict[str, tuple[dict, dict]]) -> str:
    """Stable text: one table row per line, so diffs show exactly which rows changed."""
    sources = {name: all_src[name][1] for name in PAGES[page]}
    tables = {name: all_src[name][0] for name in PAGES[page]}
    derived_from = {}
    for name, (table, used) in DERIVED[page]({n: s[0] for n, s in all_src.items()}).items():
        tables[name] = table
        derived_from[name] = {"script": "scripts/build_dashboard_data.py", "from": [all_src[u][1]["path"] for u in used]}
    lines = ["{", f' "page": {json.dumps(page)},', f' "sources": {json.dumps(sources, ensure_ascii=False)},',
             f' "derived": {json.dumps(derived_from, ensure_ascii=False)},', ' "tables": {']
    for i, (name, t) in enumerate(tables.items()):
        lines.append(f'  {json.dumps(name)}: {{"columns": {json.dumps(t["columns"])}, '
                     f'"types": {json.dumps(t["types"])}, "rows": [')
        for j, row in enumerate(t["rows"]):
            comma = "," if j < len(t["rows"]) - 1 else ""
            lines.append("   " + json.dumps(row, ensure_ascii=False, allow_nan=False) + comma)
        lines.append("  ]}" + ("," if i < len(tables) - 1 else ""))
    lines += [" }", "}"]
    return "\n".join(lines) + "\n"


def records(page_text: str, table: str) -> list[dict]:
    t = json.loads(page_text)["tables"][table]
    return [dict(zip(t["columns"], r)) for r in t["rows"]]


def content_checks(texts: dict[str, str]) -> list[str]:
    """Assumptions the pages rely on. Each failure is a message; an empty list means all pass."""
    errors = []
    a = records(texts["headline"], "comparison_a")
    main = [r for r in a if r["analysis"] == "A_request" and r["variant"] == "main" and r["weighting"] == "equal_user"]
    if len(main) != 11:
        errors.append(f"headline: expected 11 main equal-user A rows, found {len(main)}")
    if any(r["analysis"].startswith("A_session_exit") for r in a):
        errors.append("headline: session-exit rows must be dropped (D53)")
    for r in main:
        if not (r["ci_low"] <= r["estimate"] <= r["ci_high"]):
            errors.append(f"headline: {r['metric']} estimate outside its interval")

    c = records(texts["decomposition"], "comparison_c")
    for m in {r["metric"] for r in c if r["variant"] == "main"}:
        terms = {r["term"]: r["estimate"] for r in c if r["variant"] == "main" and r["metric"] == m}
        if abs(terms["total"] - terms["content"] - terms["targeting"]) > 1e-9 * max(1.0, abs(terms["total"])):
            errors.append(f"decomposition: C terms do not add up for {m}")

    for r in records(texts["decomposition"], "dumbbell"):
        if abs(r["random_rate"] - r["recommended_rate"] - r["estimate"]) > 1e-9:
            errors.append(f"decomposition: B random rate for {r['metric']} is not recommended + difference")
    for r in records(texts["decomposition"], "decomposition_table"):
        if abs(r["total"] - r["content"] - r["targeting"]) > 1e-6 * max(1.0, abs(r["total"])):
            errors.append(f"decomposition: {r['metric']} content + targeting differs from total")
        if abs(r["targeting_share"] - r["targeting"] / r["total"]) > 1e-12:
            errors.append(f"decomposition: {r['metric']} targeting share is wrong")
        for term in ("total", "content", "targeting"):
            if not r[f"{term}_ci_low"] <= r[term] <= r[f"{term}_ci_high"]:
                errors.append(f"decomposition: {r['metric']} {term} outside its interval")
    (be,) = records(texts["decomposition"], "bridge_effective_view")
    if abs(be["b_all"] + be["sample_part"] + be["weighting_part"] - be["c_targeting"]) > 1e-9:
        errors.append("decomposition: B to C bridge parts do not add up")
    (pl,) = records(texts["decomposition"], "pool_length")
    if not pl["pool_median_s"] > pl["standard_median_s"] > 0:
        errors.append("decomposition: pool videos are not longer than standard videos (HC 2)")

    seg = records(texts["segments"], "segments")
    mm = records(texts["segments"], "merge_map")
    labels = {r["category_segment"] for r in records(texts["segments"], "category_labels")}
    finals = {(r["dimension"], r["final_segment"]) for r in mm}
    shown = {(r["dimension"], r["segment"]) for r in seg}
    if shown != finals:
        errors.append(f"segments: segment rows differ from the merge map's final segments: {sorted(shown ^ finals)}")
    missing = {r["segment"] for r in mm if r["dimension"] == "category_segment"} - labels
    if missing:
        errors.append(f"segments: categories without a label: {sorted(missing)}")

    sc = records(texts["headline"], "scorecard")
    if [r["metric"] for r in sc] != A_METRICS:
        errors.append("headline: scorecard rows differ from the 11 A metrics")
    by_metric = {r["metric"]: r for r in main}
    for r in sc:
        src = by_metric[r["metric"]]
        if abs(r["random_rate"] - r["recommended_rate"] - src["estimate"]) > 1e-12:
            errors.append(f"headline: random rate for {r['metric']} is not recommended + difference")
        if not (r["relative_ci_low"] <= r["relative"] <= r["relative_ci_high"]):
            errors.append(f"headline: {r['metric']} relative estimate outside its relative interval")
        if r["metric"] != "watch_time_ms" and not (0 <= r["random_rate"] <= 1):
            errors.append(f"headline: random rate for {r['metric']} outside 0-1")
    (w,) = records(texts["headline"], "waterfall")
    if abs(w["recommended_rate"] - w["content_gap"] - w["targeting_gap"] - w["random_rate"]) > 1e-12:
        errors.append("headline: waterfall does not add up")
    if abs(w["recommended_rate"] - w["random_rate"] - w["total_gap"]) > 1e-9:
        errors.append("headline: waterfall total differs from C's total gap")
    (hf,) = records(texts["headline"], "headline_facts")
    if abs(hf["feed_effective_view_relative"] - hf["top_share"] * by_metric["effective_view"]["relative"]) > 1e-12:
        errors.append("headline: feed-level relative change is not share x relative effect")
    if hf["top_share"] != 0.01388:
        errors.append(f"headline: top observed share is {hf['top_share']}, expected 0.01388 (D48)")

    for r in records(texts["headline"], "load_tables"):
        if r["parquet_rows"] != r["bigquery_rows"]:
            errors.append(f"build: {r['table']} row counts differ between parquet and BigQuery")
    arms = records(texts["headline"], "next_arms")
    if [r["arm"] for r in arms] != [a[0] for a in NEXT_ARMS] or arms[0]["share"] != hf["top_share"]:
        errors.append("headline: next-experiment arms differ from the memo design or the control share")
    (nf,) = records(texts["headline"], "next_facts")
    if nf["feed_users_total"] != 4 * nf["feed_users_per_arm"]:
        errors.append("headline: next-experiment total users is not four arms")
    (bf,) = records(texts["headline"], "build_facts")
    if bf["n_models"] != bf["n_models_staging"] + bf["n_models_intermediate"] + bf["n_models_marts"]:
        errors.append("build: dbt models are not all in staging, intermediate or marts")
    if not (bf["raw_log_rows"] > 0 and bf["n_tests"] > 0 and bf["bytes_billed_total"] > 0):
        errors.append("build: a build statistic is missing")

    for page in ("budget", "segments"):
        labs = records(texts[page], "segment_labels")
        names = [r["label"] for r in labs]
        if len(set(names)) != len(names):
            errors.append(f"{page}: segment labels are not unique")
        if any(not n or "+" in n or "_" in n for n in names):
            errors.append(f"{page}: a segment label still looks technical")
        have = {(r["dimension"], r["segment"]) for r in labs}
        want = {(r["dimension"], r["segment"]) for r in records(texts[page], "segments" if page == "segments" else "budget")}
        if not want <= have:
            errors.append(f"{page}: segments without a label: {sorted(want - have)}")
    dur = [r for r in records(texts["budget"], "segment_labels") if r["dimension"] == "duration_bucket"]
    if not (dur and dur[0]["label"] and any(r["label"].startswith("Videos under") for r in dur)
            and any(r["label"].startswith("Videos over") for r in dur)):
        errors.append("budget: duration labels do not cover the shortest and longest buckets")

    pts = records(texts["segments"], "segment_points")
    if len(pts) != len(records(texts["segments"], "segments")):
        errors.append("segments: point rows differ from the export")
    for r in pts:
        if abs(r["relative"] - r["estimate"] / r["baseline_rec"]) > 1e-9:
            errors.append(f"segments: relative effect for {r['dimension']}/{r['segment']}/{r['metric']} is wrong")
        if not r["relative_ci_low"] <= r["relative"] <= r["relative_ci_high"]:
            errors.append(f"segments: relative interval excludes the estimate for {r['segment']}/{r['metric']}")
    src_rows = {(r["dimension"], r["segment"], r["metric"]): r for r in records(texts["segments"], "segments")}
    for r in pts:
        s = src_rows[(r["dimension"], r["segment"], r["metric"])]
        if s["finding_by"] is True and s["finding_bh"] is not True:
            errors.append(f"segments: {r['segment']}/{r['metric']} is a BY finding but not a BH finding")
    (co,) = records(texts["segments"], "segment_callouts")
    if not (co["worst_estimate"] < co["best_estimate"] and co["long_max_cost"] < co["short_min_cost"]
            and co["most_active_estimate"] > co["low_active_estimate"]
            and co["most_active_relative"] < co["low_active_relative"]):
        errors.append("segments: a callout's claim no longer holds in the data")

    b = records(texts["budget"], "budget")
    if len(b) != 45 or not any(r["dimension"] == "overall" for r in b):
        errors.append(f"budget: expected 45 rows including overall, found {len(b)}")
    est = {(r["dimension"], r["segment"]): r for r in records(texts["budget"], "budget_estimates")}
    for r in b:
        if r["recommended_share"] is None:
            continue
        for m in COST_METRICS:
            want = r[f"{m}_change_per_1000_impressions"]
            got = r["recommended_share"] * est[(r["dimension"], r["segment"])][f"{m}_estimate"] * 1000
            if abs(got - want) > 1e-9:
                errors.append(f"budget: {m} estimate for {r['dimension']}/{r['segment']} does not reproduce the cost")
    seg_rows = {(r["dimension"], r["segment"]) for r in b if r["dimension"] != "overall"}
    if seg_rows != finals:
        errors.append("budget: segment rows differ from the merge map's final segments")
    return errors


# --- Tableau Public extracts (D65): tidy CSVs from the page JSON, so both share every number ---
SHARE_MIN, SHARE_MAX = 0.00658, 0.01388  # observed range of exploration shares (D48), as in simulate.ts
MINUS = "−"

TB_METRICS = [  # metric_key, label, group, guardrail
    ("effective_view", "Good views", "Engagement", False),
    ("naive_completion", "Watched to the end", "Engagement", False),
    ("watch_time_ms", "Watch time", "Engagement", False),
    ("like_", "Likes", "Engagement", False),
    ("comment_", "Comments", "Engagement", False),
    ("forward_", "Shares", "Engagement", False),
    ("profile_enter", "Profile visits", "Engagement", False),
    ("new_author_follow", "Follows of a new creator", "Discovery", False),
    ("new_category_effective_view", "Good views in a new category", "Discovery", False),
    ("hate", "Dislikes", "Guardrails", True),
    ("fast_skip", "Fast skips (under 3 s)", "Guardrails", True),
]
HEAT_METRICS = ["effective_view", "new_category_effective_view", "hate", "fast_skip"]
# Which direction is harm for each heatmap metric: fewer good views, more dislikes and fast skips.
HARM = {"effective_view": "lower", "new_category_effective_view": "lower", "hate": "higher", "fast_skip": "higher"}
TB_DIMENSIONS = [  # dimension, label, group
    ("overall", "Whole feed", "Whole feed"),
    ("category_segment", "Video category", "Content"),
    ("duration_bucket", "Video length", "Content"),
    ("activity_tercile", "User activity before the test", "Users"),
    ("active_group", "App's activity group", "Users"),
    ("tenure_band", "Account age", "Users"),
    ("follow_band", "Accounts followed", "Users"),
]


def sign(v: float) -> str:
    return MINUS if v < 0 else "+" if v > 0 else ""


def fmt_pp(x: float, d: int | None = None) -> str:
    """Percentage points with the site's digits (format.ts sig: 34.6, 1.94, 0.058) unless d is given."""
    v = x * 100
    a = abs(v)
    d = d if d is not None else 1 if a >= 10 else 2 if a >= 1 else 3
    return f"{sign(v)}{a:.{d}f} pp"


def fmt_pct(x: float, digits: int = 0) -> str:
    v = x * 100
    if round(abs(v), digits) == 0:
        return f"{0:.{digits}f}%"  # no sign on a value that rounds to zero
    return f"{sign(v)}{abs(v):.{digits}f}%"


def fmt_rate(x: float, metric: str) -> str:
    return f"{x / 1000:.1f} s" if metric == "watch_time_ms" else f"{x * 100:.{1 if x >= 0.01 else 3}f}%"


def csv_text(columns: list[str], rows: list[list]) -> str:
    import io
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for r in rows:
        w.writerow(["" if v is None else repr(v) if isinstance(v, float) else str(v).lower() if isinstance(v, bool) else v for v in r])
    return buf.getvalue()


def tb_status(r: dict, limit: float) -> tuple[str, str | None, float | None]:
    """Same rules as dashboard/src/simulate.ts: binding share = limit / relative effect (first guardrail
    to reach it); actionable if even the interval's low end reaches the limit at 1.388%; watch if only the
    point estimate does; none otherwise."""
    best = None
    for g in ("hate", "fast_skip"):
        rel = r[f"{g}_rel_effect"]
        if rel > 0 and (best is None or limit / rel < best[1]):
            best = (g, limit / rel)
    if best is None or best[1] > SHARE_MAX:
        return "clear", best[0] if best else None, best[1] if best else None
    g, s = best
    return ("actionable" if SHARE_MAX * r[f"{g}_rel_low"] >= limit else "watch"), g, s


def tableau_files(texts: dict[str, str]) -> dict[str, str]:
    sc = {r["metric"]: r for r in records(texts["headline"], "scorecard")}
    (hf,) = records(texts["headline"], "headline_facts")
    (wf,) = records(texts["headline"], "waterfall")
    labels = {f"{r['dimension']}/{r['segment']}": r for r in records(texts["budget"], "segment_labels")}
    points = records(texts["segments"], "segment_points")
    ref = {r["metric"]: r for r in records(texts["segments"], "segment_reference")}
    raw = {(r["dimension"], r["segment"], r["metric"]): r for r in records(texts["segments"], "segments")}
    budget = records(texts["budget"], "budget")
    est = {f"{r['dimension']}/{r['segment']}": r for r in records(texts["budget"], "budget_estimates")}
    dim = {d: (i, lab, grp) for i, (d, lab, grp) in enumerate(TB_DIMENSIONS)}
    out = {}

    feed = {r["dimension"]: r for r in budget if r["dimension"] == "overall"}["overall"]
    share = hf["top_share"]
    h, f = share * feed["hate_rel_effect"], share * feed["fast_skip_rel_effect"]
    out["kpis"] = csv_text(["kpi_key", "kpi_order", "value", "display", "label"], [
        ["per_slot_effective_view", 1, sc["effective_view"]["estimate"], fmt_pp(sc["effective_view"]["estimate"]),
         f"good views per random slot vs recommended ({fmt_pct(sc['effective_view']['relative'])})"],
        ["feed_effective_view_pp", 2, hf["feed_effective_view_change"], fmt_pp(hf["feed_effective_view_change"], 2),
         f"the feed's good-view rate at a {share * 100:.3f}% exploration share"],
        ["feed_effective_view_relative", 3, hf["feed_effective_view_relative"], fmt_pct(hf["feed_effective_view_relative"], 2),
         "of the feed's current good-view rate"],
        ["targeting_share", 4, wf["targeting_share"], fmt_pct(wf["targeting_share"]).lstrip("+"),
         "of the per-slot gap is targeting, not content (same-day sample)"],
        ["feed_hate_at_top_share", 5, h, fmt_pct(h, 2), f"dislikes in the whole feed at {share * 100:.3f}% (limit +2%)"],
        ["feed_fast_skip_at_top_share", 6, f, fmt_pct(f, 2), f"fast skips in the whole feed at {share * 100:.3f}% (limit +2%)"],
    ])

    rows = []
    for i, (m, lab, grp, guard) in enumerate(TB_METRICS, 1):
        r = sc[m]
        worse = guard and r["estimate"] > 0
        d = (lambda x: f"{sign(x)}{abs(x) / 1000:.1f} s") if m == "watch_time_ms" else fmt_pp
        rows.append([m, lab, grp, i, guard, m == "effective_view", r["recommended_rate"], r["random_rate"],
                     r["estimate"], r["ci_low"], r["ci_high"], r["relative"], r["relative_ci_low"], r["relative_ci_high"],
                     r["methods_agree"], worse, fmt_rate(r["recommended_rate"], m), fmt_rate(r["random_rate"], m),
                     d(r["estimate"]), fmt_pct(r["relative"])])
    out["scorecard"] = csv_text(["metric_key", "metric_label", "metric_group", "metric_order", "is_guardrail", "is_primary",
                                 "recommended_rate", "random_rate", "delta", "delta_ci_low", "delta_ci_high", "delta_rel",
                                 "delta_rel_ci_low", "delta_rel_ci_high", "methods_agree", "guardrail_worse",
                                 "recommended_display", "random_display", "delta_display", "delta_rel_display"], rows)

    rec, content, targ, rnd = wf["recommended_rate"], wf["content_gap"], wf["targeting_gap"], wf["random_rate"]
    n = wf["n_users"]  # the same-day sample (Comparison C): user-days with random and recommended pool videos
    out["waterfall"] = csv_text(["step_order", "step_key", "step_label", "kind", "bar_start", "bar_end", "value", "display",
                                 "sample_users"], [
        [1, "recommended", "Recommended videos", "level", 0.0, rec, rec, f"{rec * 100:.1f}%", n],
        [2, "content", "Content gap: the random pool's videos", "content", rec - content, rec, -content, fmt_pp(-content, 1), n],
        [3, "targeting", "Targeting gap: who they were shown to", "targeting", rnd, rec - content, -targ, fmt_pp(-targ, 1), n],
        [4, "random", "Random videos", "level", 0.0, rnd, rnd, f"{rnd * 100:.1f}%", n],
    ])

    seg_rows = []
    users = {f"{r['dimension']}/{r['segment']}": r["n_users"] for r in points if r["metric"] == "effective_view"}
    for k, l in sorted(labels.items(), key=lambda kv: (dim[kv[1]["dimension"]][0], kv[1]["order"])):
        di, dlab, grp = dim[l["dimension"]]
        seg_rows.append([k, l["dimension"], dlab, di, grp, l["segment"], l["label"], l["order"], l["mixed"],
                         l["members"], users.get(k)])
    out["segments"] = csv_text(["segment_key", "dimension", "dimension_label", "dimension_order", "segment_group", "segment",
                                "segment_label", "segment_order", "mixed", "mixed_members", "n_users"], seg_rows)

    heat, detail = [], []
    marker_label = {"strong": "BH and BY", "bh": "BH only"}
    mlabel = dict((m, l) for m, l, _, _ in TB_METRICS)
    # Most harmful interpretable segment per dimension and metric: the one accent in the detail chart.
    harm_sign = {m: (-1 if d == "lower" else 1) for m, d in HARM.items()}
    worst = {}
    for r in points:
        k = f"{r['dimension']}/{r['segment']}"
        if r["metric"] in HEAT_METRICS and not labels[k]["mixed"]:
            key = (r["dimension"], r["metric"])
            if key not in worst or harm_sign[r["metric"]] * r["estimate"] > harm_sign[r["metric"]] * worst[key][1]:
                worst[key] = (k, r["estimate"])
    for r in points:
        if r["metric"] not in HEAT_METRICS:
            continue
        k = f"{r['dimension']}/{r['segment']}"
        m = r["metric"]
        mo = HEAT_METRICS.index(m) + 1
        mixed = labels[k]["mixed"]
        fr = ref[m]["relative"]
        lo, hi = r["relative_ci_low"], r["relative_ci_high"]
        # Heatmap flag: the segment's own relative change vs the whole feed's, in the metric's harm
        # direction; "overlap" when the segment's 95% interval contains the whole feed's value.
        if mixed:
            flag = "not interpreted"
        elif lo <= fr <= hi:
            flag = "overlap"
        elif (hi < fr) == (HARM[m] == "lower"):
            flag = "worse"
        else:
            flag = "better"
        rel_iv = f"{fmt_pct(lo)} to {fmt_pct(hi)}"
        heat.append([k, m, mlabel[m], mo, HARM[m], r["relative"], lo, hi, fr, flag, mixed,
                     fmt_pct(r["relative"]), rel_iv, fmt_pct(fr)])
        q = raw[(r["dimension"], r["segment"], m)]
        detail.append([k, m, mo, r["estimate"], r["ci_low"], r["ci_high"], r["relative"], lo, hi, r["baseline_rec"],
                       ref[m]["estimate"], fr, r["marker"], marker_label.get(r["marker"], ""), r["effect_agree"],
                       q["bh_q_reg"], q["by_q_reg"], mixed, worst.get((r["dimension"], m), (None,))[0] == k,
                       fmt_pp(r["estimate"]), f"{fmt_pp(r['ci_low'])} to {fmt_pp(r['ci_high'])}", fmt_pp(ref[m]["estimate"])])
    out["segment_metric"] = csv_text(["segment_key", "metric_key", "metric_label", "metric_order", "harm_direction",
                                      "relative", "relative_ci_low", "relative_ci_high", "feed_relative", "vs_feed_flag",
                                      "mixed", "relative_display", "relative_interval_display", "feed_relative_display"], heat)
    out["segment_detail"] = csv_text(["segment_key", "metric_key", "metric_order", "estimate", "ci_low", "ci_high", "relative",
                                      "relative_ci_low", "relative_ci_high", "baseline_rec", "feed_estimate", "feed_relative",
                                      "marker", "marker_label", "methods_agree", "bh_q", "by_q", "mixed", "most_harmful",
                                      "estimate_display", "interval_display", "feed_estimate_display"], detail)

    brows = []
    for r in budget:
        k = f"{r['dimension']}/{r['segment']}"
        st, g, s = tb_status(r, 0.02)
        e = est[k]
        brows.append([k, r["hate_baseline"], r["hate_rel_effect"], r["hate_rel_low"], r["hate_rel_high"],
                      r["fast_skip_baseline"], r["fast_skip_rel_effect"], r["fast_skip_rel_low"], r["fast_skip_rel_high"],
                      e["effective_view_estimate"], e["new_author_follow_estimate"], e["new_category_effective_view_estimate"],
                      "segment" if dim[r["dimension"]][2] in ("Users",) else "whole feed",
                      st, g or "", s, st != "clear" or r["dimension"] == "overall"])
    out["budget_inputs"] = csv_text(["segment_key", "hate_baseline", "hate_rel_effect", "hate_rel_low", "hate_rel_high",
                                     "fast_skip_baseline", "fast_skip_rel_effect", "fast_skip_rel_low", "fast_skip_rel_high",
                                     "effective_view_per_impression", "new_author_follow_per_impression",
                                     "new_category_effective_view_per_impression", "baseline_from", "status_at_2pct",
                                     "binding_guardrail_at_2pct", "binding_share_at_2pct", "default_view"], brows)
    return out


def tableau_checks(files: dict[str, str]) -> list[str]:
    """Anchors the Tableau QA checklist (docs/tableau_qa.md) relies on."""
    errors = []
    rd = lambda name: list(csv.DictReader(files[name].splitlines()))
    b = {r["segment_key"]: r for r in rd("budget_inputs")}
    st = [r["status_at_2pct"] for r in b.values()]
    if st.count("actionable") != 1 or b["category_segment/1"]["status_at_2pct"] != "actionable":
        errors.append("tableau: dance must be the only actionable segment at the 2% limit")
    if st.count("watch") != 6:
        errors.append(f"tableau: expected 6 watch-list segments at 2%, found {st.count('watch')}")
    if sum(r["default_view"] == "true" for r in b.values()) != 8:
        errors.append("tableau: default view must hold dance, six watch-list segments and the whole feed")
    heat = rd("segment_metric")
    flags = {r["vs_feed_flag"] for r in heat}
    if not flags <= {"worse", "better", "overlap", "not interpreted"}:
        errors.append(f"tableau: unexpected heatmap flags {flags}")
    if any((r["mixed"] == "true") != (r["vs_feed_flag"] == "not interpreted") for r in heat):
        errors.append("tableau: mixed groups must be the only 'not interpreted' heatmap cells")
    det = rd("segment_detail")
    groups = {(r["segment_key"].split("/")[0], r["metric_key"]) for r in det if r["segment_key"] != "overall/all"}
    if sum(r["most_harmful"] == "true" for r in det) != len(groups):
        errors.append("tableau: expected one most-harmful segment per dimension and metric")
    keys = {r["segment_key"] for r in rd("segments")}
    for name in ("segment_metric", "segment_detail", "budget_inputs"):
        missing = {r["segment_key"] for r in rd(name)} - keys
        if missing:
            errors.append(f"tableau: {name} has keys missing from segments.csv: {sorted(missing)[:3]}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with the committed files; write nothing")
    args = parser.parse_args()
    all_src = read_all()
    texts = {page: render(page, all_src) for page in PAGES}
    errors = content_checks(texts)
    for page, text in texts.items():
        path = OUT_DIR / f"{page}.json"
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                errors.append(f"{path.relative_to(REPO_ROOT)} is stale; rerun scripts/build_dashboard_data.py")
        else:
            OUT_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.relative_to(REPO_ROOT)} ({len(text.encode()) / 1024:.0f} KB)")
    tb = tableau_files(texts)
    errors += tableau_checks(tb)
    for name, text in tb.items():
        path = TABLEAU_DIR / f"{name}.csv"
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                errors.append(f"{path.relative_to(REPO_ROOT)} is stale; rerun scripts/build_dashboard_data.py")
        else:
            TABLEAU_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.relative_to(REPO_ROOT)} ({text.count(chr(10)) - 1} rows)")
    for e in errors:
        print(f"FAIL {e}", file=sys.stderr)
    if not errors and args.check:
        print(f"ok: {len(texts)} JSON and {len(tb)} Tableau files current, all content checks pass")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
