# Chart patterns

## Choose by question

| Question | Starting point | Check first |
|---|---|---|
| What changed over time? | `line` or `combo` | Use a real time column or a sortable period key; month names alone merge years. |
| Which categories are largest? | `bar`, optionally horizontal | Pick sum, count, or distinct count deliberately. Label a Top N cutoff. |
| How does the mix differ across groups? | `bar_pct` | A percent stack shows composition, not total size. Pair it with a total if both matter. |
| How does a metric compare with a target or period? | `kpi`, `bullet`, or `target` | Align actuals and targets at the same grain. Verify which periods are compared and how missing or zero baselines display. |
| Where does volume flow between stages or dimensions? | `sankey` | Check units, aggregation, and what each transition represents. |
| Is the spread or relationship the story? | `histogram` / `box`, or `scatter` | Treat missing values and distinguish correlation from causation. |
| What records explain the aggregate? | `table` on the same dashboard | Select permitted fields and apply the same filter dimensions. |

## Keep period comparison, filters, and selectors separate

- **Compare periods:** `compare={"年": [2026, 2025], "period": "月"}` uses current then base values. In this implementation the card renders the current value and growth rate; if the prior-period amount needs to be visible, add a separate KPI calculated for the same base scope. Values must match the column. With a period column, verify matching period labels and test partial years, zero/missing baselines, and negative values. For nonstandard business logic, calculate it explicitly rather than assuming a visual default.
- **Filter by a clicked dimension:** `link="sales"` is two-way by default. `link=("sales", "out")` sends only and `link=("sales", "in")` receives only on charts that support it. Make matching field names available across the chart datasets. On one Streamlit page, matching groups can span separate `.show()` calls. For an offline deliverable, export the charts together as one dashboard; separate HTML files or browser tabs do not share filter state. `drill=["大区", "省份"]` is a within-chart hierarchy; validate that the levels exist and relate.
- **Switch the selected measure:** a selectable KPI uses `metric=`; compatible measure roles use `edv.follow()`. Use `edv.column(...)` to define aggregations where relevant. It is not a dimension filter, and not every chart role accepts it.
- **Compute a ratio:** KPI `metrics=` and `expr=` can calculate a ratio from aggregated components, e.g. sales divided by distinct order IDs. Use `"count"` for row count only if each row is the event you mean. Verify the denominator and behavior under filters.

## Runnable example: filter both years by region

The chart shows only current-year totals by region; clicking a region filters the comparison KPI across both years and updates the prior-year KPI. Keep the two-year input intact for the comparison card. This dataset has only January in each year, so the prior-year card already uses the aligned month; in real data apply the same reporting-period cutoff before building the separate base card.

```python
import pandas as pd
import easy_data_viz as edv

df = pd.DataFrame(
    {
        "年": [2025, 2025, 2026, 2026],
        "月": [1, 1, 1, 1],
        "大区": ["华东", "华北", "华东", "华北"],
        "销售额": [100, 80, 120, 70],
    }
)
current = df.loc[df["年"].eq(2026)]
comparison = edv.kpi(
    df,
    value="销售额",
    agg="sum",
    label="2026 年 1 月销售额",
    compare={"年": [2026, 2025], "period": "月"},
    link=("sales", "in"),
)
prior = edv.kpi(
    df.loc[df["年"].eq(2025)],
    value="销售额",
    agg="sum",
    label="2025 年 1 月销售额",
    link=("sales", "in"),
)
region = edv.bar(
    current, x="大区", y="销售额", agg="sum",
    title="2026 年 1 月各大区销售额", link=("sales", "out"),
)
board = edv.dashboard(comparison, prior, region, cols=2, title="销售概览")
board.save("sales-dashboard.html")
```

Open the file. The unfiltered totals should be 190 and 180; click 华东 and check 120 vs. 100 (+20%). Clear the filter and check that both totals return. In Streamlit, replace the last line with `board.show()` and run the script with `streamlit run`. Only use `edv.streamlit_dashboard([...])` when you need its Streamlit integration (such as click results in v2); ordinary browser-side filters don't require a Python callback.

To place these linked cards in different Streamlit containers, keep their `link` parameters and render them separately in the app:

```python
import streamlit as st

left, right = st.columns(2)
with left:
    comparison.show()
    prior.show()
with right:
    region.show()
```

This does not require bundling them in one `edv.show(...)` call. Keep the receiver's dataset at the grain needed to recompute both periods.
