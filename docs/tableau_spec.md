# Tableau Public workbook: build spec

The build target for the Tableau Public workbook (D65). It is a decision story for a product lead: three dashboards joined by navigation buttons, every title a finding, and the same numbers as the [memo](memo.md) and the [site](https://hansonyjy.github.io/feed-exploration-experiment/). The owner builds and publishes it in Tableau Public Desktop; no code builds it.

- **Targets:** [1-decision.png](img/tableau/1-decision.png), [2-where.png](img/tableau/2-where.png), [3-budget.png](img/tableau/3-budget.png). Each is drawn at 1280 × 800 from the CSVs, with every parameter at its default, by `scripts/tableau_wireframes.py`.
- **Data:** `exports/tableau/*.csv`, described in [tableau_data_dictionary.md](tableau_data_dictionary.md).
- **Checks after building:** [tableau_qa.md](tableau_qa.md).
- **Copy rules:** plain language, no em dashes, "good views" and "dislikes" (defined once, in About), and absolute changes before relative ones.

## 1. Canvas, grid and containers

- **Size:** fixed **1280 × 800** for every dashboard (Dashboard > Size > Fixed). It fits a 13-inch laptop browser with no sideways scroll. Phone layouts are in section 11.
- **Grid:** 8 px. Outer padding 24 px, gutters 16 px between tiles and 24 px between panels. All sizes below are multiples of 8 except the 1.5 px rules.
- **Structure:** tiled layout. The root is a vertical container holding a header bar, a title block and a content container. The only floating object is the About overlay (section 9).
- **Container padding:** inner padding 0, outer padding 0 unless listed. Turn off the dashboard title and every sheet title; titles are text objects so they can be findings.

**Shared header** (every dashboard):

| Object | x | y | w | h | Notes |
|---|---|---|---|---|---|
| Header bar (horizontal container) | 0 | 0 | 1280 | 48 | Background #ffffff, bottom border 1 px #e0ded9 |
| Workbook name (text) | 24 | 12 | 320 | 24 | "Feed exploration budget", Arial Bold 10pt, #262048 |
| Navigation: 1 Decision | 704 | 12 | 112 | 24 | Navigation button (section 10) |
| Navigation: 2 Where it hurts | 824 | 12 | 152 | 24 | |
| Navigation: 3 Budget workbench | 984 | 12 | 176 | 24 | |
| About button (sheet) | 1184 | 12 | 72 | 24 | Section 9 |
| Title (text) | 24 | 60 | 1232 | 36 | The finding, Arial Bold 20pt, #262048 |
| Subtitle (text) | 24 | 98 | 1232 | 20 | One line, Arial 10pt, #5d5973 |

**Dashboard 1, Decision:**

| Object | x | y | w | h |
|---|---|---|---|---|
| KPI tiles: 4 sheets in a horizontal container, 16 px apart | 24, 336, 648, 960 | 136 | 296 each | 96 |
| Waterfall title and subtitle (text) | 24 | 256 | 424 | 56 |
| Waterfall (sheet) | 24 | 320 | 424 | 344 |
| Scorecard title and subtitle (text) | 480 | 256 | 776 | 44 |
| Scorecard table (sheet) | 480 | 304 | 528 | 376 |
| Scorecard intervals (sheet, rows aligned with the table) | 1008 | 304 | 248 | 376 |
| Recommendation (text), top border 1 px #e0ded9 | 24 | 688 | 1232 | 88 |

**Dashboard 2, Where it hurts:**

| Object | x | y | w | h |
|---|---|---|---|---|
| Heatmap title and legend (text) | 24 | 128 | 564 | 40 |
| Heatmap (sheet) | 24 | 168 | 564 | 608 |
| Detail panel (vertical container, background #ffffff, border 1 px #e0ded9) | 620 | 120 | 636 | 660 |
| Detail title, dynamic (sheet used as a title, section 7) | 632 | 128 | 612 | 44 |
| Detail dot plot (sheet) | 632 | 176 | 548 | 496 |
| BH/BY marker column (sheet, rows aligned) | 1180 | 176 | 64 | 496 |
| Marker legend and caveat (text) | 632 | 680 | 612 | 88 |

**Dashboard 3, Budget workbench:**

| Object | x | y | w | h |
|---|---|---|---|---|
| Control column (vertical container, background #ffffff, border 1 px #e0ded9, inner padding 16) | 24 | 128 | 240 | 648 |
| p.Share slider, p.Limit type-in, limit tag, Show-all buttons, selected-segment card, three cost tiles | inside the control column | | | |
| Dislikes panel title (text) | 288 | 128 | 520 | 44 |
| Dislikes dot plot (sheet) | 288 | 176 | 520 | 400 |
| Binding-share title (text) | 816 | 128 | 440 | 44 |
| Binding-share plot (sheet, rows aligned with the dot plot) | 816 | 176 | 440 | 400 |
| Status legend (text) | 288 | 592 | 520 | 72 |

## 2. Typography

Arial only: Regular and Bold. Arial renders the same for every Tableau Public viewer and matches the wireframes. Do not use Tableau Book, Medium or Bold.

| Use | Size and weight | Color |
|---|---|---|
| Dashboard title (the finding) | 20pt Bold | #262048 |
| Subtitle | 10pt Regular | #5d5973 |
| Panel title (a finding) | 11pt Bold | #262048 |
| Panel subtitle, tooltips, captions | 8.5pt Regular | #5d5973 |
| Key-figure value | 22pt Bold | #262048 (the "Why" tile #5b3df5) |
| Key-figure and control labels (uppercase) | 7.5pt Bold | #6f6b80 |
| Table text, axis labels | 8.5pt Regular | #262048 / #6f6b80 |
| Recommendation lines | 10.5pt Bold | #262048 |

Tableau sizes are points. At 96 dpi, 1pt ≈ 1.33 px, so the wireframes' 26 px title is 20pt.

## 3. Palette

Workbook theme: Format > Workbook, font Arial, worksheet and dashboard background #fdfdfb. Grid lines and zero lines off unless listed. Borders none.

| Token | Hex | Use |
|---|---|---|
| Background | #fdfdfb | Dashboards and sheets |
| Surface | #ffffff | Header bar, detail panel, control column, About |
| Ink | #262048 | Text, data marks with no accent, the "now" share line |
| Ink 2 | #5d5973 | Secondary text |
| Ink 3 | #6f6b80 | Labels, axes, the whole-feed reference line |
| Rule | #e0ded9 | Dividers, light grid lines |
| Rule strong | #cfccd0 | Input borders |
| Context | #d8d6da | Context bars (waterfall levels) |
| Context ink | #9e9aab | Context marks (scorecard dots, the content gap, clear segments) |
| Accent (violet) | #5b3df5 | The one finding per chart: the "Why" figure, the targeting bar, good views in the scorecard, the most harmful segment in the detail chart, the limit line |
| Accent weak | #ece8fe | The primary-metric row band, the "pre-registered" tag |
| Harm red | #d4382c | Only guardrails getting worse, and actionable or watch segments |
| Heatmap worse (warm) | #f5c6a0 | The segment is worse than the whole feed |
| Heatmap better (cool grey) | #dcdfe5 | The segment is better than the whole feed |
| Mixed row | #f1f0f3 | Mixed category groups (no other color) |
| Untested band | #f1f0f3 | Shares above 1.388% |
| Below-the-data band | #f7f6f8 | Shares below 0.658% |

The heatmap uses no violet and no red. Violet vs red stays distinct under protan, deutan and tritan simulation (ΔE 116, 136, 112; D64).

## 4. Number formats

Prefer the `*_display` columns for fixed text. For numbers Tableau computes, set these custom formats. They use the true minus sign (−), so copy them exactly.

| Value | Field holds | Custom format | Example |
|---|---|---|---|
| Absolute change in pp | fraction × 100 (a calc) | `+0.0" pp";−0.0" pp";0.0" pp"` | −34.6 pp |
| Small absolute change in pp | fraction × 100 | `+0.000" pp";−0.000" pp";0" pp"` | +0.058 pp |
| Relative change, whole % | fraction | `+0%;−0%;0%` | −63% |
| Feed-level guardrail change | fraction | `+0.00%;−0.00%;0.00%` | +1.60% |
| Exploration share | fraction | `0.000%` | 1.388% |
| Guardrail limit | fraction | `0.0%` | 2.0% |
| Cost per 1,000 impressions, good views | count | `+0.0;−0.0;0.0` | −4.8 |
| Cost per 1,000 impressions, follows and new-category views | count | `+0.000;−0.000;0.000` | −0.023 |
| Rate | fraction | `0.0%` (below 1%: `0.000%`) | 54.8% |

## 5. Parameters

| Parameter | Type | Values | Default | Shown as |
|---|---|---|---|---|
| p.Share | Float | Range 0.658 to 1.388, step 0.01 (percent units) | 1.388 | Slider on dashboard 3, with title "Exploration share" and format `0.000"%"` |
| p.Limit | Float | Range 0.5 to 10, step 0.5 (percent units) | 2 | Type-in on dashboard 3, with title "Guardrail limit, % worse" |
| p.ShowAll | String | List: Binding, All | Binding | Changed by the two buttons on dashboard 3 (section 10) |
| p.Segment | String | Any segment_key | overall/all | Set by clicking a row on dashboard 3 |
| p.Dimension | String | Any dimension | category_segment | Set by clicking a heatmap cell |
| p.Metric | String | Any heatmap metric_key | effective_view | Set by clicking a heatmap cell |
| p.ShowAbout | Boolean | True, False | False | Toggled by the About button and the close button |

0.658 + 73 × 0.01 = 1.388, so the slider lands exactly on both ends of the observed range. The slider has no values above 1.388%, which were never observed.

## 6. Calculated fields

Names are what appear in the data pane; formulas use Tableau syntax. Fields that use only budget_inputs columns are row-level.

### Budget workbench (budget_inputs), matching dashboard/src/simulate.ts

```
Share                    = [p.Share] / 100
Limit                    = [p.Limit] / 100
Share min                = 0.00658
Share max                = 0.01388

Dislikes change          = [Share] * [hate_rel_effect]            // feed-level relative change at the share
Dislikes change low      = [Share] * [hate_rel_low]
Dislikes change high     = [Share] * [hate_rel_high]
Dislikes change pp       = [hate_baseline] * [Dislikes change] * 100
Fast skips change        = [Share] * [fast_skip_rel_effect]
Fast skips change low    = [Share] * [fast_skip_rel_low]
Fast skips change high   = [Share] * [fast_skip_rel_high]
Fast skips change pp     = [fast_skip_baseline] * [Fast skips change] * 100

Binding share dislikes   = IF [hate_rel_effect] > 0 THEN [Limit] / [hate_rel_effect] END
Binding share fast skips = IF [fast_skip_rel_effect] > 0 THEN [Limit] / [fast_skip_rel_effect] END
Binding share            = IF ISNULL([Binding share dislikes]) THEN [Binding share fast skips]
                           ELSEIF ISNULL([Binding share fast skips]) THEN [Binding share dislikes]
                           ELSE MIN([Binding share dislikes], [Binding share fast skips]) END
Binding guardrail        = IF ISNULL([Binding share]) THEN NULL
                           ELSEIF [Binding share] = [Binding share dislikes] THEN "Dislikes"
                           ELSE "Fast skips" END
Binding rel low          = IF [Binding guardrail] = "Dislikes" THEN [hate_rel_low] ELSE [fast_skip_rel_low] END

Status                   = IF ISNULL([Binding share]) OR [Binding share] > [Share max] THEN "Clear"
                           ELSEIF [Share max] * [Binding rel low] >= [Limit] THEN "Actionable"
                           ELSE "Watch" END
Show row                 = [p.ShowAll] = "All" OR [Status] <> "Clear" OR [segment_key] = "overall/all"
Is selected segment      = [segment_key] = [p.Segment]

Binding share plotted    = IF [Status] = "Clear" THEN [Share max] ELSE [Binding share] END   // never past the data
Binding share label      = IF [Status] = "Clear" THEN "beyond 1.388%"
                           ELSEIF [Binding share] < [Share min]
                             THEN STR(ROUND([Binding share] * 100, 3)) + "% below the data"
                           ELSE STR(ROUND([Binding share] * 100, 3)) + "%" END
Status shape             = [Status]     // Actionable: filled circle; Watch: open circle; Clear: filled circle (grey)

Limit tag                = IF [p.Limit] = 2 THEN "pre-registered" ELSE "what-if" END

Cost good views          = [Share] * [effective_view_per_impression] * 1000
Cost new-creator follows = [Share] * [new_author_follow_per_impression] * 1000
Cost new-category views  = [Share] * [new_category_effective_view_per_impression] * 1000

Status line              = IF [Status] = "Clear" THEN
                             "No guardrail reaches the " + STR([p.Limit]) + "% limit up to 1.388%, the highest share in the data."
                           ELSEIF [Status] = "Actionable" THEN
                             [Binding guardrail] + " cross the " + STR([p.Limit]) + "% limit "
                             + IIF([Binding share] < [Share min], "already at 0.658%, the lowest share in the data",
                                   "at a share of " + STR(ROUND([Binding share] * 100, 3)) + "%")
                             + ", even at the low end of the interval."
                           ELSE
                             [Binding guardrail] + " cross the " + STR([p.Limit]) + "% limit at a share of "
                             + STR(ROUND([Binding share] * 100, 3)) + "%, but the interval is too wide to be sure."
                           END

Binding change now       = IF [Binding guardrail] = "Dislikes" THEN [Dislikes change] ELSE [Fast skips change] END
Past limit now           = NOT ISNULL([Binding share]) AND [Share] >= [Binding share]
                           // same linear rule: the first guardrail's change ([Share] x effect) reaches the limit
At share line            = "At " + STR(ROUND([Share] * 100, 3)) + "%: "
                           + IIF([Past limit now], "past the limit", "within the limit")
                           + IIF(ISNULL([Binding guardrail]), "",
                                 ", " + LOWER([Binding guardrail]) + " "
                                 + IIF([Binding change now] >= 0, "+", "−")
                                 + STR(ROUND(ABS([Binding change now]) * 100, 2)) + "%")
At share color           = IIF([Past limit now], "Past", "Within")      // Past #d4382c, Within #262048
```

Status is the policy class. It depends on the limit only, not on the share, exactly as on the site: it asks whether a guardrail reaches the limit anywhere in the observed range (0.658% to 1.388%). The share moves the dots, the costs, the "now" line and the **At share line**, which says whether the segment is past the limit at the chosen share. The At share line uses the point estimate, so a Watch segment can read "within the limit" at a low share and "past the limit" at a higher one. `STR(ROUND(x, 2))` drops trailing zeros (2.0 shows as "2"); if you want "+2.00%", show [Binding change now] as a number with the format `+0.00%;−0.00%` instead of building the string.

### Heatmap and detail (segment_metric, segment_detail)

```
Heatmap color            = [vs_feed_flag]          // worse #f5c6a0, better #dcdfe5, overlap #ffffff, not interpreted #f1f0f3
Heatmap text color       = IF [mixed] THEN "Muted" ELSE "Ink" END     // Muted #6f6b80, Ink #262048
Is selected cell         = [dimension] = [p.Dimension] AND [metric_key] = [p.Metric]
Selected outline size    = IF [Is selected cell] THEN 1 ELSE 0
Segment label short      = REPLACE(REPLACE([segment_label], "Mixed category group", "Mixed group"), " (not interpreted)", "")
                           + IIF([mixed], "  · not interpreted", "")
Heatmap sort             = IF [dimension] = "category_segment" THEN
                             IIF([mixed], 1000 + [segment_order], [relative of good views])
                           ELSE [segment_order] END
relative of good views   = { FIXED [segment_key] : MIN(IF [metric_key] = "effective_view" THEN [relative] END) }

In detail                = [dimension] = [p.Dimension] AND [metric_key] = [p.Metric]
Detail color             = IF [mixed] THEN "Mixed" ELSEIF [most_harmful] THEN "Most harmful" ELSE "Other" END
                           // Mixed #d8d6da, Most harmful #5b3df5, Other #262048
Detail sort              = IF [mixed] THEN 1000 + [estimate] ELSEIF [harm_direction] = "lower" THEN [estimate]
                           ELSE -[estimate] END
Estimate pp              = [estimate] * 100
CI low pp                = [ci_low] * 100
CI width pp              = ([ci_high] - [ci_low]) * 100
Feed pp                  = [feed_estimate] * 100
Marker shape             = IF [mixed] THEN "" ELSE [marker_label] END  // BH and BY: filled diamond; BH only: open diamond
Detail title             = { FIXED [dimension], [metric_key] : MAX(IF [most_harmful] THEN [segment_label] END) }
Detail title text        = [dimension_label] + ": " + [Detail title] + " "
                           + CASE [metric_key]
                               WHEN "effective_view" THEN "loses the most good views"
                               WHEN "new_category_effective_view" THEN "loses the most good views in a new category"
                               WHEN "hate" THEN "raises dislikes the most"
                               WHEN "fast_skip" THEN "raises fast skips the most" END
```

### Decision (scorecard, waterfall)

```
Scorecard color          = IF [guardrail_worse] THEN "Worse" ELSEIF [is_primary] THEN "Primary" ELSE "Other" END
                           // Worse #d4382c, Primary #5b3df5, Other #9e9aab
Interval width           = [delta_rel_ci_high] - [delta_rel_ci_low]
Bar size                 = [bar_end] - [bar_start]
Waterfall color          = [kind]                  // level #d8d6da, content #9e9aab, targeting #5b3df5
About toggle             = NOT [p.ShowAbout]       // on a one-mark sheet, used by the About button
```

## 7. Sheets

### Dashboard 1, Decision

Title: **"Exploration's real cost is bad targeting, not bad videos"**. Subtitle: "Random slots vs the recommended videos in the same feed request. KuaiRand, 26,955 users, Apr 23 to May 8, 2022."

- **KPI tiles** (kpis.csv). Four text sheets, each filtered to its kpi_key(s). The top border is a 1.5 px #262048 line (a text object above the sheet, or the container's top border).

  | Tile | Label | Value | Caption |
  |---|---|---|---|
  | 1 | PER RANDOM SLOT | `display` of per_slot_effective_view (−34.6 pp) | "good views vs recommended (−63%)" |
  | 2 | WHOLE FEED AT 1.388% | feed_effective_view_pp + " · " + feed_effective_view_relative (−0.48 pp · −0.88%) | "good-view rate, and share of its current level" |
  | 3 | WHY | targeting_share (94%), in violet | "of the per-slot gap is targeting, not content" |
  | 4 | GUARDRAILS AT 1.388% | "Hold" | "dislikes +1.60%, fast skips +1.32% (limit +2%); dance fails", from the two guardrail rows |

- **Waterfall** (waterfall.csv). Columns: step_label (sorted by step_order, labels hidden; show "Recommended", "Content gap", "Targeting gap", "Random" as the axis header). Rows: bar_start as a Gantt bar, size = [Bar size]. Color [Waterfall color]. Label `display` above each bar, Arial Bold 10pt, with the targeting label in violet. Axis 0% to 60%, light grid. Add dotted connector lines between bar ends as reference lines, or leave them out if they look heavy. Panel title: "Most of the gap is who sees the video". Subtitle: "Good-view rate. Same-day sample: 22,335 users who saw both random and recommended pool videos on the same day."
- **Scorecard table** (scorecard.csv). Rows: metric_group, metric_label, sorted by metric_order. Columns: recommended_display, random_display, delta_display and delta_rel_display, as text in a Measure Names-free layout (four discrete columns). The text of the delta columns is colored by [Scorecard color], with red only on guardrail rows. The good-views row gets an #ece8fe band (a background mark colored by is_primary). Panel title: "Every engagement metric falls; both guardrails get worse". Subtitle: "Random minus recommended, 95% interval on one relative axis. Red: a guardrail getting worse."
- **Scorecard intervals.** Same rows, so the heights match the table: put metric_group and metric_label on Rows and hide their headers. Columns: dual axis, synchronized. A Gantt on delta_rel_ci_low with size [Interval width], 3 px, and a circle on delta_rel, size 4. Color [Scorecard color]. Fixed axis −100% to +150%, ticks at −100%, 0 and +100%, with a 0 reference line in #6f6b80.
- **Recommendation** (text object, memo wording):
  - "RECOMMENDATION" (7.5pt Bold, violet)
  - "1  Exploration up to 1.388% of the feed is safe to keep."
  - "2  Keep dance videos out of the random pool."
  - "3  Next, test 2-3% targeted exploration."
  - On the right in 8.5pt: "Its payoff is long-run and was not measured here. Next experiment: 4 arms, randomized by user, about 4 weeks."

### Dashboard 2, Where it hurts

Title: **"What is shown matters more than who sees it"**. Subtitle: "Each cell: random vs recommended for that segment. Color: worse or better than the whole feed in that metric."

- **Heatmap** (segments + segment_metric).
  - Rows: dimension_label (rotated header, 7.5pt Bold uppercase #6f6b80, using short aliases Category, Length, Activity, App, Age, Follows) and [Segment label short]. Sort by dimension_order, then by [Heatmap sort] ascending: categories by their good-views Δ %, largest loss first, with mixed groups last.
  - Columns: metric_label, sorted by metric_order. The column header shows the label plus "feed −63%" (feed_relative_display) on a second line.
  - Marks: square, size to fill the cell (about 80 × 12 px). Color [Heatmap color]. Text relative_display, centered, 7.5pt, colored by [Heatmap text color].
  - Selection outline: a dual axis with an open-square shape mark, size [Selected outline size], color #262048. It outlines the selected dimension × metric block; no fill.
  - Row dividers 1 px #e0ded9 between dimensions. Exclude the whole feed: the feed values sit in the column headers.
  - Legend as a text object above the heatmap: "Worse than the whole feed" (#f5c6a0 swatch), "Better" (#dcdfe5), "Interval overlaps the feed" (white with a #cfccd0 border), "Mixed group, not interpreted" (#f1f0f3).
- **Detail dot plot** (segments + segment_detail + segment_metric). Filter [In detail] = True.
  - Rows: [Segment label short], sorted by [Detail sort] ascending, so the most harmful segment is first and mixed groups are last.
  - Columns: dual axis, synchronized. A Gantt on [CI low pp] with size [CI width pp], 2 px, and a circle on [Estimate pp], size 4. Color [Detail color].
  - Reference line: AVG([Feed pp]), dashed #6f6b80, label "Whole feed <value> pp" using feed_estimate_display.
  - The most harmful row's label is bold, and its estimate_display is drawn in violet to the right of its interval.
  - Axis: automatic, not including zero, with format `0" pp"`.
- **Detail title.** A one-mark sheet showing [Detail title text] in 11pt Bold, plus the line "<metric_label>, random minus recommended, 95% interval. Click a heatmap cell to change dimension and metric." in 8.5pt.
- **Marker column.** Same rows as the dot plot. Shape [Marker shape]: filled diamond for "BH and BY", open diamond for "BH only", nothing for mixed groups. Color #262048. Header "vs rest".
- **Marker legend and caveat** (text):
  - Filled diamond: "Differs from the rest of its group: passes BH and the stricter BY"
  - Open diamond: "Passes BH only"
  - Caveat in 8.5pt #262048: "At this sample size nearly every difference is significant; read the size of an effect, not its marker."

### Dashboard 3, Budget workbench

Title: **"Most segments can take 1.388% exploration; dance cannot"**. Subtitle: "Move the share and the limit. Each guardrail scales linearly with the share, within the range seen in the data (0.658% to 1.388%)."

- **Control column**, top to bottom:
  - EXPLORATION SHARE, a large value (a one-mark sheet showing [Share]) and the p.Share slider, with end labels "0.658%" and "1.388%" and the line "Above 1.388% is untested."
  - GUARDRAIL LIMIT, the p.Limit type-in, and a tag sheet showing [Limit tag]: violet on #ece8fe when pre-registered, ink on #f1f0f3 for what-if. Below it: "Any other value is labelled what-if."
  - SEGMENTS, with two buttons: "Binding (8)" and "All (45)" (section 10).
  - SELECTED: <segment_label>, then [Status] in 15pt Bold (the policy class at the limit), [At share line] in 9pt Bold colored by [At share color] (where the segment stands at the chosen share), and [Status line] in 8.5pt. Filter: [Is selected segment].
  - COST PER 1,000 FEED IMPRESSIONS, three tiles: [Cost good views], [Cost new-creator follows] and [Cost new-category views], captioned "good views", "follows of a new creator" and "good views in a new category". Filter: [Is selected segment].
- **Dislikes dot plot** (segments + budget_inputs). Filter [Show row] = True.
  - Rows: segment_label, sorted by hate_rel_effect descending, so the order doesn't jump as the share moves.
  - Columns: dual axis. A Gantt on [Dislikes change low] with size high − low, and a circle on [Dislikes change]. Color: Actionable and Watch #d4382c, Clear #9e9aab. Shape: Watch is an open circle.
  - Reference line on [Limit]: solid 2 px #5b3df5, label "limit <p.Limit>%" (violet, Bold).
  - Label right of each interval: [Dislikes change] in `+0.00%`, then [Status].
  - Axis −1% to +10%, fixed, ticks every 2%. Row height 40 px in the Binding view; in All, use Fit height.
  - The whole-feed row gets a #f3f2ee band, and the selected segment a #ecebe4 band.
  - Panel title: "Dislikes at <share>: only dance is clearly past the limit". Subtitle: "Change in the feed's dislike rate at the chosen share, 95% interval. Violet line: the limit."
- **Binding-share plot.** Same rows and sort.
  - Columns: [Binding share plotted], fixed axis 0% to 3%, ticks at 0, 1, 2 and 3%.
  - Bands: 1.388% to 3% filled #f1f0f3, labelled "Untested, needs a new test"; 0% to 0.658% filled #f7f6f8.
  - Reference line at [Share]: 1.5 px #262048, labelled "now <share>".
  - Marks: circles colored and shaped as in the dislikes plot. Clear rows show a right-pointing arrow shape at 1.388% instead, with the label "beyond 1.388%". Label [Binding share label].
  - Title: "Where each segment reaches the limit". Subtitle: "Share at which its first guardrail hits the limit."
- **Status legend** (text): a filled red dot for "Actionable: past the limit even at the low end of its interval", an open red dot for "Watch: past the limit at the estimate; interval too wide to be sure", and a grey dot for "Clear: within the limit up to 1.388%".

## 8. Tooltips

Turn off the default tooltips, and turn off "Include command buttons" everywhere. Write each tooltip as sentences:

- **Scorecard:** "<metric_label>: <random_display> on random slots vs <recommended_display> on recommended ones, a change of <delta_display> (<delta_rel_display>). The 95% interval runs from <delta_rel_ci_low> to <delta_rel_ci_high> relative to the recommended rate."
- **Waterfall:** "<step_label>: <display>. Measured on the same-day sample of <sample_users> users."
- **Heatmap cell:** "<segment_label>, <metric_label>: <relative_display> for random vs recommended (95% interval <relative_interval_display>). The whole feed is <feed_relative_display>, so this segment is <worse than / better than / not clearly different from> the feed." For mixed groups: "Mixed category group of <mixed_members>, formed for sample size only. Not interpreted." Use a calc with CASE [vs_feed_flag] for the middle phrase.
- **Detail dot:** "<segment_label>: <estimate_display> (95% interval <interval_display>). Whole feed: <feed_estimate_display>. <marker_label: "Differs from the rest of its group, passes BH and BY." / "Differs from the rest of its group, passes BH only." / blank>"
- **Dislikes dot:** "At a <share> share, <segment_label> raises the feed's dislike rate by <Dislikes change> (<Dislikes change pp> pp), 95% interval <low> to <high>. Status at the <p.Limit>% limit: <Status>."
- **Binding share:** "<segment_label> first reaches the <p.Limit>% limit through <Binding guardrail> at a share of <Binding share>." For Clear rows: "No guardrail reaches the limit within the shares seen in the data."

## 9. About overlay (every dashboard)

- **Object:** a floating vertical container, x 280, y 120, w 720, h 560. Background #ffffff, 1 px #262048 border, inner padding 24.
- **Visibility:** Layout > Control visibility using value > p.ShowAbout.
- **About button:** a one-mark sheet in the header with the text "About" (violet, Bold, in a violet-outlined pill made from the container's border). Parameter action "Toggle About": source = the About sheet on every dashboard, run on Select, target p.ShowAbout, field [About toggle]; when clearing the selection, keep the current value. A matching "Close ×" sheet sits in the overlay's top right and uses the same action.
- **Content:**
  - **Title:** "How this was measured" (11pt Bold).
  - **Method** (five lines):
    1. Some feed requests showed a random video instead of a recommended one; each is a measured exploration slot.
    2. Each random video is compared with the recommended videos in the same request, each user weighted equally.
    3. Intervals: 2,000 bootstrap resamples of users, cross-checked with a fixed-effects regression; a result counts only if both agree.
    4. Metrics, tests and limits were fixed before any outcome was read (git tag prereg-v1).
    5. Good view (effective view): watch time at least as long as the median view of a video of similar length. Dislikes: the dislike button. Fast skip: under 3 seconds.
  - **Data quality** (three lines):
    1. 7.81% of recommended rows and 3.11% of random rows lack a duration; good views use only rows with one.
    2. The random share rose from 0.630% to 1.388% around May Day; the two periods are never compared.
    3. Segments come from data before the test (Apr 8 to 21, 2022); mixed category groups are not interpreted.
  - **Links:** a sheet with four marks and a URL action (Run on Select): Site https://hansonyjy.github.io/feed-exploration-experiment/ · Memo https://github.com/hansonyjy/feed-exploration-experiment/blob/main/docs/memo.pdf · Data models https://hansonyjy.github.io/feed-exploration-experiment/dbt/ · Code https://github.com/hansonyjy/feed-exploration-experiment. If your Tableau version supports hyperlinks in text objects, those work too.
  - **Footer:** "KuaiRand (Gao et al., CIKM 2022), CC BY-SA 4.0. Public data only."

## 10. Navigation and actions

| Action | Type | Source | Target | Run on | Notes |
|---|---|---|---|---|---|
| Go to Decision / Where it hurts / Budget workbench | Navigation button object | Header buttons | The dashboard | Click | Text button. The current dashboard's button is filled #262048 with white text; the others are white with a 1 px #262048 border, Arial Bold 8.5pt. Each dashboard has its own copy, styled for its active state. |
| Pick a heatmap cell | Parameter action | Heatmap | p.Dimension ← dimension | Select | Clearing keeps the current value |
| Pick a heatmap cell (metric) | Parameter action | Heatmap | p.Metric ← metric_key | Select | Clearing keeps the current value |
| Pick a segment | Parameter action | Dislikes dot plot and binding-share plot | p.Segment ← segment_key | Select | Clearing sets overall/all |
| Show binding segments | Parameter action | "Binding (8)" button sheet (one mark, value "Binding") | p.ShowAll | Select | Button filled when active (color by [p.ShowAll] = "Binding") |
| Show all segments | Parameter action | "All (45)" button sheet (value "All") | p.ShowAll | Select | |
| Toggle About | Parameter action | About and Close sheets | p.ShowAbout ← [About toggle] | Select | On every dashboard |
| Open a link | URL action | About links sheet | The URL | Select | |

To stop selected marks from turning grey after a parameter action, add a highlight action on each source sheet whose target is a field that is never used (the "True = False" trick), or set the action to clear on deselect.

## 11. Phone layouts

Add a Phone device layout to each dashboard: Fit width, height Fit width (it scrolls), padding 16. Hide objects you don't list here.

- **Decision:** header (workbook name and About only), title, subtitle, KPI tiles 2 × 2, the waterfall (full width, 280 high), the scorecard table without the interval sheet (full width), the recommendation.
- **Where it hurts:** header, title, two dropdowns (p.Dimension and p.Metric, shown as single-value lists with friendly aliases), the detail title, the dot plot (full width, labels 120 px), the marker legend and caveat. The heatmap is hidden: 45 rows by 4 metrics are unreadable at 375 px.
- **Budget workbench:** header, title, the p.Share slider, the p.Limit type-in and its tag, the selected-segment card and three cost tiles (the segment picked with a p.Segment dropdown), and the dislikes dot plot in the Binding view (full width). The binding-share plot is hidden.
- Navigation buttons stack in one row of three short labels: "Decision", "Where", "Budget".

## 12. Build notes

The notes that the first wireframes carried on the canvas now live here:

- KPI strip: four sheets from kpis.csv in a horizontal container, 16 px gutters.
- Waterfall: Gantt bars on bar_start and bar_end, color by kind, labels from display.
- Scorecard: a text table and a dot and interval sheet side by side on the same rows; shared x axis −100% to +150%; color by guardrail_worse and is_primary.
- Recommendation: a static text object in the memo's wording.
- Heatmap: rows are the dimension (rotated header) and then segment_label; color is vs_feed_flag; the outline marks the selected block; mixed groups are grey rows.
- Detail: filtered by the parameter actions p.Dimension and p.Metric from the clicked heatmap cell.
- Budget: two row-aligned sheets on the same segment rows, sorted by dislike effect, descending; the default rows are default_view = true (the same eight as [Show row] in the Binding view at 2%).
- Controls: p.Share is a slider and p.Limit a type-in. Show all is a parameter set by two button sheets; the selected segment is set by a parameter action.

## 13. Publish

- **Workbook settings:** Show sheets as tabs off. Allow access to the data on, so viewers can download the CSVs. Title "Feed exploration budget".
- **Description:** "How much of a short-video feed can go to exploration, and what does it cost? An analysis of randomized slots in the public KuaiRand dataset. Data: KuaiRand (Gao et al., CIKM 2022), CC BY-SA 4.0."
- **Thumbnail:** the Decision dashboard.
- **Before publishing:** set every parameter to its default (section 5), with p.ShowAbout = False and the heatmap selection cleared, so first-time viewers see the wireframe state. Then run [tableau_qa.md](tableau_qa.md).
