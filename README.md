# ddplot

Interactive D3 charts from pandas data frames, with a simple Python API: one
function per chart, one call per chart.

```python
import pandas as pd
import ddplot

sales = pd.DataFrame({
    "month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
    "revenue": [120, 135, 128, 160, 172, 190],
})

chart = ddplot.bar_chart(sales, x="month", y="revenue", title="Revenue")
chart                       # in Jupyter, the chart shows itself
chart.save("revenue.html")  # a standalone HTML file
chart.show()                # opens it in the web browser
html = chart.to_html()      # the HTML page, as a string
```

The charts are SVG, interactive (tooltips, legends, zoom, buttons) and
animated. They work offline: D3 and the chart scripts are bundled in every
page.

## Installation

```bash
pip install ddplot
```

ddplot needs `numpy` and `pandas`.

## Charts

| | |
|---|---|
| Bars, lines and points | `bar_chart`, `horz_bar_chart`, `lollipop_chart`, `horz_lollipop`, `line_chart`, `area_chart`, `area_band`, `stacked_area_chart`, `anim_line_chart`, `scatter_plot`, `pie_chart`, `histogram`, `animated_histogram` |
| Distributions | `box_plot`, `violin_plot`, `density_plot`, `ridgeline_plot`, `beeswarm_plot`, `hexbin_plot` |
| Parts of a whole | `treemap_chart`, `sunburst_chart`, `circle_packing`, `waffle_chart`, `crowd_chart`, `mosaic_chart`, `funnel_chart`, `waterfall_chart`, `parliament_chart` |
| Comparisons and rankings | `dumbbell_chart`, `slope_chart`, `bump_chart`, `radar_chart`, `radial_bar_chart`, `rose_chart`, `likert_chart`, `bullet_chart`, `heatmap_chart`, `pulse_grid` |
| Time | `calendar_heatmap`, `candlestick_chart`, `gantt_chart`, `streamgraph` |
| Flows and networks | `sankey_diagram`, `chord_diagram`, `network_graph` |
| Animated races | `bar_chart_race`, `line_race`, `bubble_race`, `radial_bar_race`, `treemap_race`, `donut_race` |
| A single value | `gauge_chart`, `liquid_chart`, `heart_fill`, `glass_fill`, `plant_growth`, `flame`, `flower`, `hair_growth`, `nose_growth`, `muscle_growth` |
| Flags | `create_flag`, `flag_countries`, `create_bundesland_flag`, `flag_bundeslaender` |

Every function is documented: `help(ddplot.scatter_plot)`.

## Input data

- **Data frames**: pandas, or anything with a `to_pandas()` method (such as a
  polars data frame). Columns are named by strings: `x="month"`.
- **Categories**: a pandas `Categorical` column keeps the order of its
  categories (in legends, axes and stacking); other text columns are ordered by
  first appearance or alphabetically, as each chart's documentation says.
- **Dates**: a datetime column whose values all fall at midnight is treated as
  dates; any other datetime column (with or without a time zone) as
  date-times. `datetime.date` values and `"YYYY-MM-DD"` strings work too.
- **Time series**: `line_chart()`, `area_chart()` and `stacked_area_chart()`
  also take a Series, or a data frame, indexed by dates (`DatetimeIndex` or
  `PeriodIndex`), with no `x`.
- **Several values**: a list (`["a", "b"]`). Where values are matched to
  names, such as colours to groups, a dict (`{"a": "red", "b": "blue"}`).
- **Choices**: arguments with a fixed set of values show them as a tuple in
  the signature (`sort=("descending", "ascending", "none")`); the first is the
  default, and a unique prefix is enough (`sort="asc"`).

`chord_diagram()` names its column of origins `from_` (`from` is a Python
keyword); `**{"from": "origin"}` works too.

The statistics drawn by some charts (density estimates and their bandwidth
rules, loess and linear trend lines with confidence bands, hierarchical
clustering, quartiles, moving averages) are computed in Python, with NumPy,
before drawing.

## Embedding

`widget.to_html(full_html=False)` returns an HTML fragment (the scripts and the
chart's `<div>`) to embed in another page or web framework.
`widget.to_json()` returns the payload that the chart script receives.

## Development

- `src/ddplot/charts/`: one module per function.
- `src/ddplot/js/`: the D3 scripts of the charts.
- `src/ddplot/lib/`: D3 v6.2.0 and the r2d3 browser runtime that runs the chart
  scripts.

```bash
python3 tests/test_payloads.py        # or: pytest
python3 tools/render_check.py         # draw every test chart in headless Chromium
```

`tests/fixtures/` holds, for each function, calls and the payload each one
must send to the browser. After an intended change of output, re-record them
with `python3 tests/test_payloads.py --update [function ...]` and review the
diff. `render_check.py` needs Playwright (`pip install playwright` and
`playwright install chromium`).

ddplot is also available for R: <https://github.com/feddelegrand7/ddplot>.

## License

MIT. D3 v6 and r2d3 are under the BSD 3-clause license (see
`src/ddplot/lib/`).
