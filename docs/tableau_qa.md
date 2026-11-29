# Tableau QA checklist

Run this after building the workbook from [tableau_spec.md](tableau_spec.md) and before publishing it, then once more on the published Tableau Public page. Every expected value comes from `exports/tableau/*.csv`, using the same rules as the site's simulator (`dashboard/src/simulate.ts`). `scripts/build_dashboard_data.py --check` guards the anchor rows (dance actionable, six on watch, eight default rows).

Unless a check says otherwise, start from the defaults: share 1.388%, limit 2%, Binding view, the whole feed selected, and the heatmap on Video category × Good views.

## 1. Decision

- [ ] Title reads "Exploration's real cost is bad targeting, not bad videos".
- [ ] Key figures: **−34.6 pp** ("good views vs recommended (−63%)"), **−0.48 pp · −0.88%**, **94%** in violet, **Hold** with "dislikes +1.60%, fast skips +1.32% (limit +2%); dance fails".
- [ ] Waterfall bars, left to right: **54.9%**, **−2.1 pp**, **−33.6 pp** (violet, the only violet bar), **19.2%**. The subtitle says the same-day sample has **22,335** users.
- [ ] Scorecard, 11 rows in this order: Good views, Watched to the end, Watch time, Likes, Comments, Shares, Profile visits, Follows of a new creator, Good views in a new category, Dislikes, Fast skips (under 3 s).
- [ ] Good views row: 54.8%, 20.2%, −34.6 pp, −63%, with a violet dot and band.
- [ ] Dislikes row: 0.053%, 0.111%, **+0.058 pp**, **+110%**, in red. Fast skips row: 33.1%, 63.6%, **+30.4 pp**, **+92%**, in red. No other row is red.
- [ ] Watch time row reads 23.5 s, 7.1 s, −16.4 s, −70%.
- [ ] The interval axis runs from −100% to +150%, and every dot sits inside its interval.
- [ ] The recommendation's three lines match the memo: "safe to keep" at 1.388%, keep dance out, test 2-3% targeted.

## 2. Where it hurts

- [ ] Title reads "What is shown matters more than who sees it". The heatmap uses no violet and no red.
- [ ] The column headers show the whole feed: Good views **feed −63%**, Good views in a new category **feed −31%**, Dislikes **feed +110%**, Fast skips **feed +92%**.
- [ ] 44 rows in six groups (Category 18, Length 9, Activity 3, App 3, Age 4, Follows 7). Category rows run Gaming, Anime, Music, Dance, Sports, Art, Short drama, Food, Film TV and variety, Comedy, then the eight mixed groups.
- [ ] Spot cells (text, then color):

  | Segment | Good views | New category | Dislikes | Fast skips |
  |---|---|---|---|---|
  | Gaming | −77% warm | −28% none | +107% none | +127% warm |
  | Dance | −66% warm | −45% warm | +382% warm | +104% warm |
  | Sports | −64% none | −40% warm | 0% cool grey | +101% warm |
  | Account age 181 to 365 days | −62% cool grey | −45% warm | +203% none | +102% warm |

- [ ] Flag counts by column (worse / better / overlap): Good views 12 / 17 / 7; New category 14 / 11 / 11; Dislikes 2 / 4 / 30; Fast skips 19 / 13 / 4. Plus 8 "not interpreted" cells per column.
- [ ] Mixed group rows are light grey with "· not interpreted" and no warm or cool color.
- [ ] Default selection: the Category × Good views block is outlined in ink, with no fill.
- [ ] Detail title: "Video category: Gaming loses the most good views". Gaming is the only violet mark, at **−42.2 pp** (interval −42.6 pp to −41.9 pp). The dashed whole-feed line is at **−34.6 pp**. Mixed groups are grey and last.
- [ ] Click Dislikes × Video category. The title becomes "Video category: Dance raises dislikes the most", and Dance is the violet mark at **+0.252 pp**.
- [ ] Click Good views × User activity. Low-activity or new users is the violet mark at **−37.0 pp**. It is the most harmful in pp even though its relative change is the smallest.
- [ ] Every category in the Video category × Good views view has a filled diamond (BH and BY) in the "vs rest" column; mixed groups have none.
- [ ] The significance caveat is visible under the detail chart.

## 3. Budget workbench

Defaults (share 1.388%, limit 2%):

- [ ] Eight rows in this order: Dance, Account age 181 to 365 days, Short drama, Music, Anime, Art, Mid-activity users, Whole feed.
- [ ] Dance: **+6.91%**, Actionable, a filled red dot. Binding share **0.402%**, labelled "below the data".
- [ ] Watch rows (open red dots) with binding shares: tenure 181 to 365 **+3.47% / 0.801%**, Short drama **+2.55% / 1.088%**, Music **+2.48% / 1.118%**, Anime **+2.34% / 1.188%**, Art **+2.12% / 1.307%**, Mid-activity users **+2.04% / 1.359%**.
- [ ] Whole feed: **+1.60%** (interval +1.22% to +1.99%), Clear, grey. On the binding-share panel it shows an arrow at 1.388% labelled "beyond 1.388%"; no dot is drawn past 1.388%.
- [ ] Selected whole feed: "Clear", then **"At 1.388%: within the limit, dislikes +1.60%"** in ink, then "No guardrail reaches the 2% limit up to 1.388%, the highest share in the data."
- [ ] Costs per 1,000 impressions: **−4.8** good views, **−0.023** follows of a new creator, **−0.077** good views in a new category.
- [ ] The violet limit line is at +2%, and the limit tag reads "pre-registered".
- [ ] The area above 1.388% is grey and labelled "Untested, needs a new test".

Move the share to **0.658%**:

- [ ] Dance reads **+3.28%** (interval +2.32% to +4.29%), still Actionable.
- [ ] Whole feed reads **+0.76%**. Costs: **−2.3** good views, **−0.011** follows, **−0.036** new-category good views.
- [ ] Statuses don't change (they depend on the limit only); the "now" line moves to 0.658%.
- [ ] Select Dance: the At share line reads **"At 0.658%: past the limit, dislikes +3.28%"** in red.

Move the share to **1.000%**:

- [ ] Whole feed **+1.15%**, Dance **+4.98%**, tenure 181 to 365 **+2.50%**.

The At share line around a binding share (select Account age 181 to 365 days, limit 2%; it binds at 0.801%):

- [ ] At **0.798%**: "At 0.798%: within the limit, dislikes +1.99%", in ink. Status still reads Watch.
- [ ] At **0.808%**: "At 0.808%: past the limit, dislikes +2.02%", in red.
- [ ] Select Mid-activity users at 1.388%: "At 1.388%: past the limit, dislikes +2.04%".

Change the limit (share back at 1.388%):

- [ ] **3%**: the tag reads "what-if". 1 Actionable (Dance), 1 Watch, 43 Clear in the All view.
- [ ] **1%**: 32 Actionable and 13 Watch, with no Clear rows, so the Binding view shows all 45.
- [ ] **5%**: no Actionable rows; 1 Watch.
- [ ] **2%** again: 1 Actionable, 6 Watch, 38 Clear, and the tag reads "pre-registered".

Selection and toggle:

- [ ] Click Dance. The card shows "Actionable" and "Dislikes cross the 2% limit already at 0.658%, the lowest share in the data, even at the low end of the interval." Costs at 1.388%: **−5.1** good views, **−0.021** follows, **−0.104** new-category good views.
- [ ] Click "All (45)": 45 rows, sorted by dislike effect, with mixed groups included. Click "Binding (8)" to return to the eight rows.

## 4. About overlay

- [ ] The About button opens the overlay on each of the three dashboards; Close hides it. It is hidden on first load.
- [ ] Method has five lines, data quality three, and the overlay names 7.81% and 3.11% missing duration and the 0.630% to 1.388% insertion rates.
- [ ] The four links open the right pages: the site, the memo PDF, the dbt docs, the GitHub repo.

## 5. Navigation and actions

- [ ] Each dashboard's own button is filled; the other two go to the right dashboard from every dashboard.
- [ ] After a heatmap click, no other marks are greyed out.
- [ ] Clearing the budget selection returns the card to the whole feed.

## 6. Phone layout (375 px wide, Tableau Public's phone preview)

- [ ] Decision: key figures in 2 × 2, then the waterfall, the scorecard table and the recommendation; nothing is cut off sideways.
- [ ] Where it hurts: the heatmap is hidden; the dimension and metric dropdowns drive the detail chart.
- [ ] Budget workbench: the slider, limit, selected-segment card, costs and the Binding dot plot fit the width.
- [ ] About opens and closes on the phone.

## 7. Copy and publishing

- [ ] There are no em dashes; minus signs are true minus signs (−).
- [ ] Terms are "good views" and "dislikes" everywhere. "Effective view" appears only in About's definition, and "hate" nowhere.
- [ ] Every title is a finding.
- [ ] The description and attribution are present, and data download is on.
- [ ] The published page has no broken links, and every dashboard fits 1280 × 800 with no scrollbars.
