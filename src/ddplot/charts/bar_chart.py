from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r, _stats
from .._utils import ddplot_script, match_arg
from .._widget import Widget

_PALETTE = ["#4269d0", "#efb118", "#ff725c", "#6cc5b0", "#3ca951",
            "#ff8ab7", "#a463f2", "#97bbf5", "#9c6b4e", "#9498a0"]

_FUNS = {
    "sum": _r.fsum,
    "mean": _stats.mean,
    "median": _stats.median,
    "min": lambda x: float(min(x)),
    "max": lambda x: float(max(x)),
    "count": lambda x: float(len(x)),
}


def _check_xy(data, x, y):
    df = _r.as_df(data)
    if df is None or not isinstance(x, str) or not _r.has_col(df, x) or \
            (y is not None and (not isinstance(y, str) or not _r.has_col(df, y))):
        raise ValueError("Please check that x and y belong to the specified data frame")
    return df


def ref_list(ref_lines):
    if ref_lines is None:
        return None
    if isinstance(ref_lines, dict):
        return [{"value": v, "label": str(k)} for k, v in ref_lines.items()]
    return [{"value": v, "label": ""} for v in _r.as_vec(ref_lines)]


def bar_chart(
    data,
    x,
    y=None,
    fill=None,
    sort="none",
    padding_width=0.2,
    x_ticks=None,
    x_font_size=11,
    y_font_size=11,
    y_ticks=None,
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    title=None,
    title_font_size=20,
    stroke=None,
    stroke_width=None,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    opacity=1,
    axis_col="#333333",
    width=None,
    height=None,
    group=None,
    position=("grouped", "stacked", "percent"),
    agg=("sum", "mean", "median", "min", "max", "count"),
    labels=True,
    highlight=None,
    ref_lines=None,
    negative_fill=None,
    corner_radius=3,
    legend=None,
    controls=True,
    tooltip=True,
    animate=True,
    value_format=None,
    value_prefix="",
    value_suffix="",
    subtitle=None,
    subtitle_font_size=13,
    grid_col="#e9e9e9",
) -> Widget:
    """Create an interactive bar chart.

    Draws one bar per category, or, with ``group``, grouped, stacked or 100%
    stacked bars. The data can be one row per bar, or raw rows that are
    aggregated for you (``agg``); leave ``y`` empty to count rows. Bars grow in
    when the chart is drawn, show their values, and can be re-sorted and
    re-arranged from the chart itself.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The name of the categorical variable (one bar per value).
    y
        The name of the numeric variable. When ``None``, the rows of each
        category are counted.
    fill
        The colour of the bars. A single colour, or, without ``group``, one
        colour per category (recycled; a dict maps colours to categories). With
        ``group``, one colour per group (a dict maps colours to groups).
        Defaults to a built-in palette.
    sort
        The initial order of the bars: ``"none"`` (default, the order of the
        data or of the categories), ``"ascending"`` or ``"descending"``. With
        ``group``, categories are sorted by their total.
    padding_width
        The space between bars, from 0 to 0.99. Defaults to 0.2.
    x_ticks
        Not used; kept for compatibility.
    x_font_size
        The font size of the category labels. Defaults to 11.
    y_font_size
        The font size of the value axis labels. Defaults to 11.
    y_ticks
        Optional. The approximate number of value axis ticks.
    x_title
        Optional. The title of the category axis.
    x_title_font_size
        The font size of the category axis title. Defaults to 13.
    y_title
        Optional. The title of the value axis, drawn above it. Defaults to the
        name of ``y`` (or "Count"); use ``""`` to hide it.
    y_title_font_size
        The font size of the value axis title. Defaults to 13.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    stroke
        Optional. The stroke colour of the bars.
    stroke_width
        Optional. The stroke width of the bars.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    opacity
        The opacity of the bars (from 0 to 1). Defaults to 1.
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    group
        Optional. The name of a column that splits each bar into groups (one
        colour per group, with a clickable legend).
    position
        How groups are drawn: ``"grouped"`` (default, side by side),
        ``"stacked"`` or ``"percent"`` (stacked to 100%). It can be changed
        from the chart when ``controls = True``.
    agg
        How rows with the same category (and group) are combined: ``"sum"``
        (default), ``"mean"``, ``"median"``, ``"min"``, ``"max"`` or
        ``"count"``. With one row per bar, every option but ``"count"`` returns
        the value itself.
    labels
        Boolean. Write the values on the bars (labels that do not fit are
        skipped). Defaults to ``True``.
    highlight
        Optional. A list of categories to emphasise; the other bars are drawn
        in grey (or faded, with ``group``).
    ref_lines
        Optional. Numeric values drawn as dashed reference lines across the
        bars (e.g. a target or an average); names are used as labels.
    negative_fill
        Optional. The colour of negative bars (without ``group``).
    corner_radius
        The radius of the rounded bar ends, in pixels. Defaults to 3; use 0 for
        square bars.
    legend
        Boolean. Show the legend. When ``None`` (default), it is shown when
        ``group`` is used.
    controls
        Boolean. Show the layout and sort buttons. Defaults to ``True``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    animate
        Boolean. Animate the bars when the chart is first drawn. Defaults to
        ``True``.
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"``, ``".1f"``
        or ``"~s"``.
    value_prefix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        km"``.
    value_suffix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        km"``.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    grid_col
        The colour of the grid lines. Defaults to "#e9e9e9"; use ``None`` to
        hide them.

    Returns
    -------
    ddplot.Widget
        An interactive SVG bar chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover a bar to see its value, its share of the total
    and its rank; with ``group``, the tooltip lists every group for that
    category.

    - The buttons at the top right switch between grouped, stacked and 100%
      bars (with ``group``) and between the original order, largest first and
      smallest first.
    - Click a legend entry to hide or show a group, double-click it to isolate
      it. Hovering a legend entry highlights the group.
    """
    data = _check_xy(data, x, y)
    return bar_widget(
        data=data, cat=x, val=y, orientation="vertical",
        fill=fill, sort=sort, padding_width=padding_width,
        cat_font_size=x_font_size, val_font_size=y_font_size, val_ticks=y_ticks,
        cat_title=x_title, cat_title_font_size=x_title_font_size,
        val_title=y_title, val_title_font_size=y_title_font_size,
        title=title, title_font_size=title_font_size,
        subtitle=subtitle, subtitle_font_size=subtitle_font_size,
        stroke=stroke, stroke_width=stroke_width, font=font, bg_col=bg_col,
        opacity=opacity, axis_col=axis_col, grid_col=grid_col,
        width=width, height=height,
        group=group, position=match_arg(position, ["grouped", "stacked", "percent"], "position"),
        agg=match_arg(agg, ["sum", "mean", "median", "min", "max", "count"], "agg"),
        labels=labels, highlight=highlight, ref_lines=ref_lines,
        negative_fill=negative_fill, corner_radius=corner_radius, legend=legend,
        controls=controls, tooltip=tooltip, animate=animate,
        value_format=value_format, value_prefix=value_prefix, value_suffix=value_suffix,
        name="bar_chart",
    )


def _as_levels(v, keep_order):
    vals = _r.as_character(v)
    if _r.is_factor(v):
        lv = _r.factor_levels(v)
    else:
        present = _r.unique(e for e in vals if e is not None)
        lv = present if keep_order else _r.sort_str(present)
    if any(e is None for e in vals):
        vals = ["(missing)" if e is None else e for e in vals]
        lv = lv + ["(missing)"]
    return vals, lv


def bar_widget(data, cat, val, orientation, fill, sort, padding_width,
               cat_font_size, val_font_size, val_ticks,
               cat_title, cat_title_font_size, val_title, val_title_font_size,
               title, title_font_size, subtitle, subtitle_font_size,
               stroke, stroke_width, font, bg_col, opacity, axis_col, grid_col,
               width, height, group, position, agg, labels, highlight,
               ref_lines, negative_fill, corner_radius, legend, controls,
               tooltip, animate, value_format, value_prefix, value_suffix,
               shape="bar", stem_width=None, stem_color=None,
               dot_radius=None, dot_stroke=None, dot_stroke_width=None, name="bar_chart"):
    """Shared builder for bar_chart(), horz_bar_chart(), lollipop_chart() and
    horz_lollipop(): validates the arguments, aggregates the data to one value
    per category (and group), and calls barchart.js."""
    if not isinstance(sort, str) or sort not in ("none", "ascending", "descending"):
        raise ValueError("\n    the sort parameter can only take the following values:\n"
                         "    'none', 'ascending' or 'descending'\n       ")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if not _r.is_number(padding_width) or padding_width < 0 or padding_width > 0.99:
        raise ValueError("'padding_width' must be a number between 0 and 0.99")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a number between 0 and 1")
    if group is not None and (not isinstance(group, str) or not _r.has_col(data, group)):
        raise ValueError("'group' must be the name of a column of 'data'")
    if ref_lines is not None and not _r.is_numeric_vec(ref_lines):
        raise ValueError("'ref_lines' must be a numeric vector")

    cvals, clevels = _as_levels(_r.col(data, cat), True)
    if group is None:
        gvals, glevels = [""] * len(data), None
    else:
        gvals, glevels = _as_levels(_r.col(data, group), False)

    if val is None:
        agg = "count"
        vv = np.ones(len(data))
    else:
        vcol = _r.col(data, val)
        if not _r.is_numeric(vcol) and agg != "count":
            raise ValueError("'" + val + "' must be a numeric column (or use agg = \"count\")")
        vv = _r.as_numeric(vcol) if _r.is_numeric(vcol) else np.ones(len(data))

    rows = [(c, g, float(v)) for c, g, v in zip(cvals, gvals, vv)]
    if agg != "count":
        rows = [r for r in rows if np.isfinite(r[2])]
    if not rows:
        raise ValueError("no data left to plot")
    fun = _FUNS[agg]
    groups_of = {}
    for c, g, v in rows:
        groups_of.setdefault((c, g), []).append(v)
    pts = pd.DataFrame({
        "c": [k[0] for k in groups_of],
        "g": [k[1] for k in groups_of],
        "v": [float(fun(vs)) for vs in groups_of.values()],
        "n": [len(vs) for vs in groups_of.values()],
    })
    present_c = set(pts["c"])
    cats = [c for c in clevels if c in present_c]
    present_g = set(pts["g"])
    groups = None if glevels is None else [g for g in glevels if g in present_g]

    # ---- colours ----
    named = isinstance(fill, dict)
    fills = _r.as_vec(fill)

    def map_colours(keys, default):
        out = _r.rep_len(default, len(keys))
        if fill is not None:
            if named:
                m = {str(k): v for k, v in fill.items()}
                out = [m[k] if m.get(k) is not None else o for k, o in zip(keys, out)]
            else:
                out = [str(c) for c in _r.rep_len(fills, len(keys))]
        return [str(c) for c in out]

    group_colors = None
    cat_colors = None
    bar_fill = _PALETTE[0]
    if groups is not None:
        if len(fills) == 1 and not named:
            group_colors = _r.rep_len(_PALETTE, len(groups))  # a single colour cannot tell groups apart
        else:
            group_colors = map_colours(groups, _PALETTE)
    elif fill is not None and (len(fills) > 1 or named):
        cat_colors = map_colours(cats, _PALETTE[0])
    elif fill is not None:
        bar_fill = str(fills[0])

    # ---- titles ----
    if val_title is None:
        if agg == "count":
            val_title = "Count"
        elif agg in ("mean", "median", "min", "max") and (pts["n"] > 1).any():
            val_title = {"mean": "Mean", "median": "Median", "min": "Minimum", "max": "Maximum"}[agg] + " of " + val
        else:
            val_title = val

    if legend is None:
        legend = groups is not None

    return Widget(
        data=pts,
        scripts=ddplot_script("barchart.js"),
        name=name,
        options={
            "orientation": orientation,
            "shape": shape,
            "stemWidth": stem_width,
            "stemColor": stem_color,
            "dotRadius": dot_radius,
            "dotStroke": dot_stroke,
            "dotStrokeWidth": dot_stroke_width,
            "stateKey": "|".join("" if p is None else str(p) for p in (shape, orientation, cat, val, group, agg)),
            "categories": cats,
            "groups": [] if groups is None else groups,
            "groupName": group,
            "catName": cat,
            "valName": "Count" if val is None else val,
            "agg": agg,
            "fill": bar_fill,
            "colors": [] if group_colors is None else group_colors,
            "catColors": [] if cat_colors is None else cat_colors,
            "negativeFill": negative_fill,
            "sort": sort,
            "position": position,
            "paddingWidth": padding_width,
            "labels": _r.is_true(labels),
            "highlight": [_r.r_str(h) for h in _r.as_vec(highlight)],
            "refLines": ref_list(ref_lines),
            "cornerRadius": corner_radius,
            "legend": _r.is_true(legend),
            "controls": _r.is_true(controls),
            "tooltip": _r.is_true(tooltip),
            "animate": _r.is_true(animate),
            "valueFormat": value_format,
            "valuePrefix": value_prefix,
            "valueSuffix": value_suffix,
            "valTicks": val_ticks,
            "catFontSize": cat_font_size,
            "valFontSize": val_font_size,
            "catTitle": cat_title,
            "catTitleFontSize": cat_title_font_size,
            "valTitle": val_title,
            "valTitleFontSize": val_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "subtitle": subtitle,
            "subtitleFontSize": subtitle_font_size,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "font": font,
            "bgcol": bg_col,
            "opacity": opacity,
            "axisCol": axis_col,
            "gridCol": None if grid_col is None or _r.is_na(grid_col) else grid_col,
            "width": width,
            "height": height,
        },
    )
