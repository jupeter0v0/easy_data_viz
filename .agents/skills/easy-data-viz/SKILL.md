---
name: easy-data-viz
description: Build, review, or troubleshoot pandas charts and interactive HTML or Streamlit dashboards using easy_data_viz. Use for chart selection, KPI year-over-year comparisons, drill-down, cross-filtering, metric switching, and runnable examples using this library.
license: MIT
---

# easy_data_viz

Use this skill to turn a business question and a known data schema into working Python with `easy_data_viz`. Use direct chart calls. No model service is needed at runtime.

## Workflow

1. **Pin down the numbers.** Identify the row grain, metric, aggregation, dimensions, and time scope. Use actual column names and types from the project or an approved field dictionary. Don't infer that a line count equals order count, or invent a prior period if the data lacks one. If the schema is missing, use clearly labeled synthetic data or ask for the minimum field information needed.
2. **Choose the smallest useful view.** Start with one chart for one question. Add KPI cards, trends, comparisons, and detail only when they help the reader decide or drill further. For selection, examples, and API boundaries, read [chart patterns](references/chart-patterns.md).
3. **Check the installed API.** The installed function signature and behavior win over examples. Use `inspect.signature(edv.<function>)` and `help(edv.<function>)` locally. In the source repository, use `docs/api/` or `docs/easy_catalog.json` for lookups and `examples/` for runnable cases. Most role arguments are column names, not Series. Check each signature before adding `link`, `drill`, or layout options.
4. **Build and verify in the requested format.** Use `.save("dashboard.html")` for an offline deliverable; use `.show()` inside a Streamlit app. Separate `.show()` calls can link within the same Streamlit page through matching `link` groups. Keep filter columns available in each receiving dataset. To export one linked HTML file, use `edv.dashboard(...)` and save it once; separate HTML files or browser tabs do not share link state. Verify the smallest runnable example. For interactive deliverables, check clicks and reset in a browser if possible; distinguish this from a Python-only smoke test.
5. **Protect the inputs and deliverables.** Interactive output can contain browser-side data, including values not visible in the initial chart. Share it only after checking what was embedded. Never infer approval to upload business data or field descriptions.

Return runnable code or the requested artifact, the assumptions that affect interpretation, and the verification actually performed.
