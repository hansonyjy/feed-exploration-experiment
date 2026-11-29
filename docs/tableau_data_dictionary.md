# Tableau data dictionary

The Tableau Public workbook (D65, [docs/tableau_spec.md](tableau_spec.md)) reads seven CSVs in `exports/tableau/`. `scripts/build_dashboard_data.py` writes them from the same tables as the site's JSON, and `--check` fails if any is stale or breaks a rule listed at the end of this file. Do not edit them by hand. To rebuild them, run:

```bash
python scripts/build_dashboard_data.py
```

## Conventions

- **Rates and changes are fractions.** 0.346 means 34.6%, and a change of −0.346 is −34.6 pp. Relative changes are fractions too: −0.63 is −63%.
- **`*_display` columns** are ready-made text in the site's formats: a real minus sign (−), pp for absolute changes, and % for relative ones. Use them for labels and tooltips. For any number Tableau computes, use the formats in the spec.
- **Booleans** are `true` or `false`. Load them as Boolean.
- **Keys:** `segment_key` is `dimension/segment`, for example `category_segment/1` or `overall/all`. `metric_key` is the analysis metric name, for example `effective_view` or `hate`.
- **Terms:** good views = effective views (watch time at least as long as the median view of videos of similar length). Dislikes = hate (the dislike button). Fast skips = watched for less than 3 seconds.

## Relationships

Use one data source with relationships, not joins. `segments` is the hub, because it holds every segment's label.

| From | To | Fields | Cardinality |
|---|---|---|---|
| segments | segment_metric | segment_key | one to many |
| segments | segment_detail | segment_key | one to many |
| segments | budget_inputs | segment_key | one to one |
| segment_metric | segment_detail | segment_key and metric_key | one to one |

`kpis`, `scorecard` and `waterfall` are separate data sources with no relationships, one per dashboard 1 sheet.

## Files

### kpis.csv
Dashboard 1's key figures. One row per figure (6 rows). Key: `kpi_key`.

| Column | Type | Meaning |
|---|---|---|
| kpi_key | string | `per_slot_effective_view`, `feed_effective_view_pp`, `feed_effective_view_relative`, `targeting_share`, `feed_hate_at_top_share`, `feed_fast_skip_at_top_share` |
| kpi_order | integer | Display order |
| value | number | The value as a fraction |
| display | string | Formatted value, for example `−34.6 pp`, `−0.48 pp`, `−0.88%`, `94%`, `+1.60%` |
| label | string | Plain-language caption |

### scorecard.csv
Random vs recommended slots in the same feed request (Comparison A, each user weighted equally). One row per metric (11 rows). Key: `metric_key`.

| Column | Type | Meaning |
|---|---|---|
| metric_key | string | Metric id |
| metric_label | string | Site label: Good views, Watched to the end, Watch time, Likes, Comments, Shares, Profile visits, Follows of a new creator, Good views in a new category, Dislikes, Fast skips (under 3 s) |
| metric_group | string | Engagement, Discovery or Guardrails |
| metric_order | integer | Row order, 1 to 11 |
| is_guardrail | boolean | Dislikes and fast skips |
| is_primary | boolean | Good views, the pre-registered primary metric |
| recommended_rate | number | Recommended slots' rate (watch time in ms) |
| random_rate | number | Random slots' rate: recommended + Δ |
| delta, delta_ci_low, delta_ci_high | number | Random minus recommended, with its 95% interval |
| delta_rel, delta_rel_ci_low, delta_rel_ci_high | number | Δ divided by the recommended rate, with its interval |
| methods_agree | boolean | Bootstrap and regression agree (true for all 11) |
| guardrail_worse | boolean | A guardrail that rises; colored red |
| recommended_display, random_display, delta_display, delta_rel_display | string | Formatted text, for example `54.8%`, `20.2%`, `−34.6 pp`, `−63%` |

### waterfall.csv
The good-view gap split into content and targeting (Comparison C, the same-day sample). Four steps. Key: `step_key`.

| Column | Type | Meaning |
|---|---|---|
| step_order | integer | 1 to 4 |
| step_key | string | `recommended`, `content`, `targeting`, `random` |
| step_label | string | Plain label |
| kind | string | `level`, `content` or `targeting`; drives color |
| bar_start, bar_end | number | Gantt start and end, as good-view rates |
| value | number | A level's rate, or the step's change (negative) |
| display | string | `54.9%`, `−2.1 pp`, `−33.6 pp`, `19.2%` |
| sample_users | integer | Users in the same-day sample (22,335) |

### segments.csv
Every segment the workbook shows, with plain labels. 45 rows: the whole feed plus 44 segments. Key: `segment_key`.

| Column | Type | Meaning |
|---|---|---|
| segment_key | string | Key |
| dimension | string | `overall`, `category_segment`, `duration_bucket`, `activity_tercile`, `active_group`, `tenure_band`, `follow_band` |
| dimension_label | string | Whole feed, Video category, Video length, User activity before the test, App's activity group, Account age, Accounts followed |
| dimension_order | integer | 0 to 6 |
| segment_group | string | Whole feed, Content or Users |
| segment | string | Raw segment id |
| segment_label | string | Plain label from the committed seeds |
| segment_order | integer | Natural order within the dimension |
| mixed | boolean | A mixed category group, formed for sample size only and not interpreted |
| mixed_members | string | For mixed groups, the categories it contains |
| n_users | integer | Users in the segment (blank for the whole feed) |

### segment_metric.csv
Heatmap cells: 44 segments × 4 metrics (176 rows). Key: `segment_key` + `metric_key`.

| Column | Type | Meaning |
|---|---|---|
| segment_key, metric_key | string | Keys |
| metric_label | string | Good views, Good views in a new category, Dislikes, Fast skips (under 3 s) |
| metric_order | integer | Heatmap column order, 1 to 4 |
| harm_direction | string | `lower` (good views: a fall is harm) or `higher` (dislikes, fast skips: a rise is harm) |
| relative, relative_ci_low, relative_ci_high | number | The segment's own random vs recommended change (Δ %), with its 95% interval |
| feed_relative | number | The whole feed's Δ % for the metric |
| vs_feed_flag | string | `worse`, `better`, `overlap` or `not interpreted` (see the rule below) |
| mixed | boolean | Mixed category group |
| relative_display | string | Cell text, for example `−77%` |
| relative_interval_display | string | For example `−77% to −76%` |
| feed_relative_display | string | For example `−63%` |

`vs_feed_flag` rule: mixed groups are `not interpreted`. Otherwise the flag is `overlap` when the segment's interval contains `feed_relative`. Outside that, it is `worse` when the whole interval lies on the harm side of the feed's value (below it for `lower`, above it for `higher`) and `better` when it lies on the other side.

### segment_detail.csv
The detail dot plot: the same 176 cells, in percentage points, with the segment tests. Key: `segment_key` + `metric_key`.

| Column | Type | Meaning |
|---|---|---|
| segment_key, metric_key | string | Keys |
| metric_order | integer | 1 to 4 |
| estimate, ci_low, ci_high | number | Random minus recommended for the segment, with its 95% interval |
| relative, relative_ci_low, relative_ci_high | number | The same, relative to the segment's recommended rate |
| baseline_rec | number | The segment's recommended rate |
| feed_estimate, feed_relative | number | The whole feed's values, for the reference line |
| marker | string | `strong` (passes BH and BY), `bh` (BH only) or `none`: the segment differs from the rest of its dimension |
| marker_label | string | `BH and BY`, `BH only` or blank |
| methods_agree | boolean | Bootstrap and regression agree on the segment's effect |
| bh_q, by_q | number | Benjamini-Hochberg and Benjamini-Yekutieli q-values (regression) |
| mixed | boolean | Mixed category group |
| most_harmful | boolean | The interpretable segment with the most harmful estimate in its dimension and metric; the one violet mark |
| estimate_display, interval_display, feed_estimate_display | string | For example `−42.2 pp`, `−42.6 pp to −41.9 pp`, `−34.6 pp` |

### budget_inputs.csv
Inputs to the budget workbench: everything the linear rule needs, per segment. 45 rows. Key: `segment_key`.

| Column | Type | Meaning |
|---|---|---|
| segment_key | string | Key |
| hate_baseline, fast_skip_baseline | number | The recommended rate the guardrail is measured against (see `baseline_from`) |
| hate_rel_effect, hate_rel_low, hate_rel_high | number | A random slot's relative effect on dislikes, with its 95% interval. At share s, the feed's dislikes change by s × this. |
| fast_skip_rel_effect, fast_skip_rel_low, fast_skip_rel_high | number | The same for fast skips |
| effective_view_per_impression, new_author_follow_per_impression, new_category_effective_view_per_impression | number | Random minus recommended per impression. Cost per 1,000 impressions at share s = s × this × 1,000. |
| baseline_from | string | `segment` (user segments use their own rate) or `whole feed` (content segments and the whole feed use the feed's rate) |
| status_at_2pct | string | `actionable`, `watch` or `clear` at the pre-registered 2% limit; for QA and the default view. The workbook computes status live. |
| binding_guardrail_at_2pct | string | `hate` or `fast_skip`: the first guardrail to reach 2% |
| binding_share_at_2pct | number | The share where it reaches 2% (point estimate) |
| default_view | boolean | Shown before Show all: dance, the six watch-list segments and the whole feed (8 rows) |

## What `--check` enforces

- Every CSV matches what the build script would write now. A stale file fails.
- Dance is the only actionable segment at the 2% limit, six segments are on watch, and `default_view` holds exactly 8 rows.
- Heatmap flags are only `worse`, `better`, `overlap` or `not interpreted`, and mixed groups are exactly the `not interpreted` cells.
- Each dimension and metric has exactly one `most_harmful` segment.
- Every `segment_key` in `segment_metric`, `segment_detail` and `budget_inputs` exists in `segments`.
