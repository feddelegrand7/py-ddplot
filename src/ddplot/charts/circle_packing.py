from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import (chart_script, ck_col, ck_colors, ck_df, ck_flag, ck_font,
                      ck_levels, ck_num, ck_string)
from .._widget import Widget


def circle_packing(
    data,
    label,
    value=None,
    group=None,
    colors=None,
    padding=3,
    show_labels=True,
    value_format=",.0f",
    label_font_size=11,
    zoom=True,
    legend=True,
    legend_font_size=11,
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    width=None,
    height=None,
) -> Widget:
    """Create a circle packing chart

    Draws a hierarchy as nested circles: every item is a circle whose area is
    proportional to its value, packed inside the circle of its group, itself
    packed inside the circle of its parent group, and so on. It shows the same
    part-to-whole structure as a treemap, with the groups easier to tell apart.

    Parameters
    ----------
    data
        A data frame with one row per item.
    label
        The name of the column with the item names.
    value
        Optional. The name of a numeric column with the sizes. When ``None``,
        every row counts as 1.
    group
        Optional. The names of one or more columns giving the groups, from the
        outermost to the innermost, such as ``["continent", "region"]``.
    colors
        Optional. Colours of the outermost groups: one per group or a dict
        matched to the groups.
    padding
        The space between circles in pixels. Defaults to 3.
    show_labels
        Boolean. Write the names of the circles that are large enough. Defaults
        to True.
    value_format
        A d3 format for the values. Defaults to ",.0f".
    label_font_size
        The largest font size of the labels. Defaults to 11.
    zoom
        Boolean. Click a group to zoom into it. Defaults to True.
    legend
        Boolean. Show a legend of the outermost groups. Defaults to True.
    legend_font_size
        The font size of the legend. Defaults to 11.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Grow the circles when the chart is drawn. Defaults to True.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 16.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    text_col
        The colour of the text. Defaults to "#333333".
    width
        Optional. The size of the chart.
    height
        Optional. The size of the chart.

    Returns
    -------
    ddplot.Widget
        An r2d3 htmlwidget.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** Hover a circle to see its value and its share of its
    group. Click a group to zoom into it and click the background (or the
    zoomed group) to zoom back out (``zoom``). The circles grow level by level
    when the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, label, "label")
    ck_col(data, value, "value", numeric=True, null_ok=True)
    groups = []
    if group is not None:
        groups = _r.as_vec(group)
        if not groups or not all(isinstance(g, str) for g in groups):
            raise ValueError("'group' must be one or more column names")
        for g in groups:
            ck_col(data, g, "group")
    ck_num(padding, "padding", 0)
    for a, val in (("show_labels", show_labels), ("zoom", zoom), ("legend", legend),
                   ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_string(value_format, "value_format", null_ok=False)
    font = ck_font(font)
    v = np.ones(len(data)) if value is None else _r.as_numeric(_r.col(data, value))
    keep = ~_r.na_mask(_r.col(data, label)) & np.isfinite(v) & (np.nan_to_num(v, nan=-1) > 0)
    for g in groups:
        keep &= ~_r.na_mask(_r.col(data, g))
    if not keep.any():
        raise ValueError("'data' has no positive values")
    by = {"label": [x for x, k in zip(_r.as_character(_r.col(data, label)), keep) if k]}
    for k, g in enumerate(groups):
        by["g%d" % k] = [x for x, kk in zip(_r.as_character(_r.col(data, g)), keep) if kk]
    # rows with the same label and groups are added up
    items = _r.aggregate({"value": [float(x) for x in v[keep]]}, by, _r.fsum)
    top_groups = ck_levels(_r.sub(_r.col(data, groups[0]), keep)) if groups else []

    return Widget(
        data=pd.DataFrame(items),
        scripts=chart_script("circlepacking.js"),
        width=width,
        height=height,
        name="circle_packing",
        options={
            "depth": len(groups),
            "groupNames": groups,
            "topGroups": top_groups,
            "valueName": "Count" if value is None else value,
            "colors": ck_colors(colors, top_groups if top_groups else ["all"]),
            "padding": padding,
            "showLabels": show_labels,
            "valueFormat": value_format,
            "labelFontSize": label_font_size,
            "zoom": zoom,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
