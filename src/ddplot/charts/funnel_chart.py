from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import (chart_script, ck_col, ck_df, ck_flag, ck_font, ck_levels,
                      ck_string, match_arg)
from .._widget import Widget


def funnel_chart(
    data,
    stage,
    value,
    colors=None,
    shape=("funnel", "bars"),
    show_conversion=True,
    show_percent=True,
    value_format=",.0f",
    label_font_size=12,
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
    """Create a funnel chart

    Draws the stages of a process (visits, sign-ups, purchases, ...) as centred
    bars whose width is proportional to their value, from the first stage at
    the top to the last at the bottom. The conversion from one stage to the
    next is written between the bars and the share of the first stage on the
    right.

    Parameters
    ----------
    data
        A data frame with one row per stage, in order (or a categorical column
        giving the order). Rows of the same stage are added up.
    stage
        The name of the column with the stages.
    value
        The name of the numeric column with the values.
    colors
        Optional. One colour (the stages get lighter shades of it) or one
        colour per stage. Defaults to shades of blue.
    shape
        ``"funnel"`` (the default) joins the bars with a funnel shape;
        ``"bars"`` draws the bars alone.
    show_conversion
        Boolean. Write the conversion from each stage to the next between the
        bars. Defaults to True.
    show_percent
        Boolean. Write the share of the first stage on the right. Defaults to
        True.
    value_format
        A d3 format for the values. Defaults to ",.0f".
    label_font_size
        The font size of the labels. Defaults to 12.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Grow the bars when the chart is drawn. Defaults to True.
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
    **Interactions.** Hover a stage to see its value, its share of the first
    stage, the conversion from the previous stage and how many were lost on the
    way. The bars grow one after the other when the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, stage, "stage")
    ck_col(data, value, "value", numeric=True)
    shape = match_arg(shape, ["funnel", "bars"], "shape")
    for a, val in (("show_conversion", show_conversion), ("show_percent", show_percent),
                   ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_string(value_format, "value_format", null_ok=False)
    font = ck_font(font)
    st = _r.col(data, stage)
    v = _r.as_numeric(_r.col(data, value))
    keep = ~_r.na_mask(st) & np.isfinite(v)
    if np.any(v[keep] < 0):
        raise ValueError("Column '" + value + "' must not be negative")
    stk = _r.sub(st, keep)
    stages = ck_levels(stk)
    sc = _r.as_character(stk)
    vk = v[keep]
    vals = [_r.fsum(vk[i] for i in range(len(sc)) if sc[i] == s) for s in stages]
    if not stages or max(vals) <= 0:
        raise ValueError("'data' has no positive values")
    cols = None if colors is None else _r.as_vec(colors)
    if cols is not None and (not all(isinstance(c, str) for c in cols) or len(cols) not in (1, len(stages))):
        raise ValueError("'colors' must be one colour or one colour per stage (" + str(len(stages)) + ")")

    return Widget(
        data=pd.DataFrame({"stage": stages, "value": vals}),
        scripts=chart_script("funnelchart.js"),
        width=width,
        height=height,
        name="funnel_chart",
        options={
            "colors": cols,
            "shape": shape,
            "showConversion": show_conversion,
            "showPercent": show_percent,
            "valueFormat": value_format,
            "labelFontSize": label_font_size,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
