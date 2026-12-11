from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def _level_order(v):
    """Category order: factor levels when available, alphabetical otherwise."""
    if _r.is_factor(v):
        return _r.all_levels(v)
    if _r.is_numeric(v):
        nums = _r.as_numeric(v)
        strs = _r.as_character(v)
        seen = {}
        for k, s in zip(nums, strs):
            if k == k and k not in seen:
                seen[k] = s
        return [seen[k] for k in sorted(seen)]
    return _r.sort_str(_r.unique(s for s in _r.as_character(v) if s is not None))


def mosaic_chart(
    data,
    x,
    fill,
    value=None,
    colors=None,
    gap=2,
    label_type=("percent", "count", "both", "none"),
    value_format=",.0f",
    label_font_size=11,
    label_col=None,
    column_font_size=12,
    hover=True,
    animate=True,
    legend=True,
    legend_title=None,
    legend_font_size=11,
    x_title=None,
    y_title=None,
    axis_title_font_size=12,
    x_font_size=10,
    y_font_size=10,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a mosaic (Marimekko) chart.

    A mosaic chart, also called a Marimekko or Mekko chart, shows how two
    categorical variables relate to each other and to the whole. Each column
    stands for one category of ``x``, and its width is that category's share of
    the grand total. Each column is then split into stacked segments, one per
    category of ``fill``, normalised to 100% of the column. So the area of
    every cell is proportional to its count (or summed value), and you can read
    both marginal and conditional shares in a single picture. The look follows
    the mosaic example from the Vega-Lite gallery: white gaps between cells,
    percentage axes, column labels across the top and in-cell labels wherever
    they fit.

    Hovering a cell highlights it and shows a tooltip with its count, the share
    of its column in the total and its share within the column. Hovering a
    legend entry highlights every cell of that ``fill`` category, and hovering
    a column label highlights the whole column.

    Column and segment order follow the categories of ``x`` and ``fill``.
    Character columns are ordered alphabetically and numeric columns in
    increasing order.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the categorical column that defines the columns. The width
        of each column is its share of the total.
    fill
        The name of the categorical column that splits each column into stacked
        segments, normalised to 100% within the column.
    value
        Optional. The name of a numeric (non-negative) column that is summed
        for each ``x``/``fill`` combination. Defaults to ``None``, which counts
        rows instead.
    colors
        Optional. A list of colors, one per ``fill`` category, recycled if
        needed. Defaults to ``None``, which uses D3's Tableau 10 palette.
    gap
        Width in pixels of the white gaps between columns and between segments.
        Defaults to ``2``.
    label_type
        What to print inside each cell when there is room for it: ``"percent"``
        (the share within the column, the default), ``"count"`` (the count or
        summed value), ``"both"``, or ``"none"``.
    value_format
        A d3-format specifier used to display counts or values in the labels
        and the tooltip (e.g. ``",.0f"``, ``".3~s"``). Defaults to ``",.0f"``.
    label_font_size
        Font size of the in-cell labels. Defaults to ``11``.
    label_col
        Optional. Color of the in-cell labels. Defaults to ``None``, which
        picks white or near-black automatically for contrast with each cell's
        fill.
    column_font_size
        Font size of the column (``x`` category) labels drawn above the chart.
        Labels that do not fit their column are shortened or hidden. Defaults
        to ``12``.
    hover
        Whether to highlight the hovered cell and show a tooltip. Defaults to
        ``True``.
    animate
        Whether the columns grow into place with a short staggered animation on
        first render. Defaults to ``True``.
    legend
        Whether to display a legend of the ``fill`` categories. Defaults to
        ``True``.
    legend_title
        Optional. Title of the legend. Defaults to ``None``, which uses the
        name of the ``fill`` column. Use ``""`` to hide it.
    legend_font_size
        Font size of the legend text. Defaults to ``11``.
    x_title
        Optional. Title of the x-axis (bottom).
    y_title
        Optional. Title of the y-axis (left).
    axis_title_font_size
        Font size of the axis titles. Defaults to ``12``.
    x_font_size
        Font size of the x-axis tick labels. Defaults to ``10``.
    y_font_size
        Font size of the y-axis tick labels. Defaults to ``10``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. It is also the color of the gaps between
        cells. Defaults to ``"white"``.
    axis_col
        Color of the axes, the axis labels, the column labels, the legend text
        and the title. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG mosaic chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    if not isinstance(x, str):
        raise ValueError("'x' must be a single column name.")
    if not isinstance(fill, str):
        raise ValueError("'fill' must be a single column name.")
    for c in (x, fill):
        if not _r.has_col(df, c):
            raise ValueError("Column '" + c + "' not found in data.")
    if value is not None:
        if not isinstance(value, str):
            raise ValueError("'value' must be NULL or a single column name.")
        if not _r.has_col(df, value):
            raise ValueError("Column '" + value + "' not found in data.")
        if not _r.is_numeric(_r.col(df, value)):
            raise ValueError("Column '" + value + "' must be numeric.")
        vals = _r.as_numeric(_r.col(df, value))
        if np.any(vals[~np.isnan(vals)] < 0):
            raise ValueError("Column '" + value + "' must contain non-negative values only.")
    label_type = match_arg(label_type, ["percent", "count", "both", "none"], "label_type")
    if not _r.is_number(gap) or _r.is_na(gap) or gap < 0:
        raise ValueError("'gap' must be a single non-negative number.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if colors is not None and not _r.is_character_vec(colors):
        raise ValueError("'colors' must be a character vector of colors.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    xv = _r.col(df, x)
    fv = _r.col(df, fill)
    vv = np.ones(len(df)) if value is None else _r.as_numeric(_r.col(df, value))
    keep = ~_r.na_mask(xv) & ~_r.na_mask(fv) & ~np.isnan(vv)
    if not keep.all():
        warnings.warn("%d row(s) with missing values were removed." % (~keep).sum())
    x_levels = _level_order(_r.sub(xv, keep))
    fill_levels = _level_order(_r.sub(fv, keep))
    xs = [s for s, k in zip(_r.as_character(xv), keep) if k]
    fs = [s for s, k in zip(_r.as_character(fv), keep) if k]
    vs = [float(v) for v in vv[keep]]
    if not vs or _r.fsum(vs) <= 0:
        raise ValueError("Nothing to plot: the total of '" + ("counts" if value is None else value)
                         + "' must be greater than zero.")
    agg = _r.aggregate({"value": vs}, {"x": xs, "fill": fs}, _r.fsum)
    # Keep only the levels that carry a positive total
    x_tot, fill_tot = {}, {}
    for a, f, v in zip(agg["x"], agg["fill"], agg["value"]):
        x_tot.setdefault(a, []).append(v)
        fill_tot.setdefault(f, []).append(v)
    x_levels = [lv for lv in x_levels if lv in x_tot and _r.fsum(x_tot[lv]) > 0]
    fill_levels = [lv for lv in fill_levels if lv in fill_tot and _r.fsum(fill_tot[lv]) > 0]
    return Widget(
        data=pd.DataFrame(agg),
        scripts=ddplot_script("mosaicchart.js"),
        width=width,
        height=height,
        name="mosaic_chart",
        options={
            "xLevels": x_levels,
            "fillLevels": fill_levels,
            "xName": x,
            "fillName": fill,
            "valueName": "Count" if value is None else value,
            "colors": None if colors is None else (colors if isinstance(colors, dict) else _r.as_vec(colors)),
            "gap": gap,
            "labelType": label_type,
            "valueFormat": value_format,
            "labelFontSize": label_font_size,
            "labelCol": label_col,
            "columnFontSize": column_font_size,
            "hover": hover,
            "animate": animate,
            "legend": legend,
            "legendTitle": fill if legend_title is None else legend_title,
            "legendFontSize": legend_font_size,
            "xtitle": x_title,
            "ytitle": y_title,
            "axisTitleFontSize": axis_title_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
