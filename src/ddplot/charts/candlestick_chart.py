from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .. import _r, _stats
from .._utils import chart_script, ck_col, ck_df, ck_flag, ck_font, ck_is_day, ck_string, ck_time
from .._widget import Widget


def candlestick_chart(
    data,
    date,
    open,
    high,
    low,
    close,
    volume=None,
    moving_average=None,
    up_col="#2e9d5b",
    down_col="#e5484d",
    ma_colors=None,
    value_format=",.2f",
    date_format=None,
    y_title=None,
    zoom=True,
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    grid_col="#ececec",
    width=None,
    height=None,
) -> Widget:
    """Create a candlestick chart

    Draws the open, high, low and close prices of each period as a candle: the
    body spans the open and the close (green when the price went up, red when
    it went down) and the wick spans the low and the high. Volumes can be shown
    as bars below the prices, and moving averages of the close as lines. The
    periods are drawn side by side, so days without trading leave no gap.

    Parameters
    ----------
    data
        A data frame with one row per period.
    date
        The name of the column with the dates (dates, date-times or text).
    open
        The names of the numeric columns with the prices.
    high
        The names of the numeric columns with the prices.
    low
        The names of the numeric columns with the prices.
    close
        The names of the numeric columns with the prices.
    volume
        Optional. The name of a numeric column with the volumes.
    moving_average
        Optional. One or more window lengths (in periods) for moving averages
        of the close, such as ``[20, 50]``.
    up_col
        The colours of the rising and the falling candles. Default to "#2e9d5b"
        and "#e5484d".
    down_col
        The colours of the rising and the falling candles. Default to "#2e9d5b"
        and "#e5484d".
    ma_colors
        Optional. The colours of the moving averages.
    value_format
        A d3 format for the prices. Defaults to ",.2f".
    date_format
        Optional. A d3 time format for the dates, such as "%d/%m/%Y". Defaults
        to "%b %-d, %Y" (with the time when the dates have one).
    y_title
        Optional. The title of the price axis.
    zoom
        Boolean. Let the viewer zoom and pan in time. Defaults to True.
    hover
        Boolean. Show the crosshair and the prices. Defaults to True.
    animate
        Boolean. Let the candles appear when the chart is drawn. Defaults to
        True.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 16.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    text_col
        The colour of the text and the axes. Defaults to "#333333".
    grid_col
        The colour of the grid lines; ``None`` for none. Defaults to "#ececec".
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
    **Interactions.** Move the mouse over the chart: a crosshair follows it and
    the prices of the period are written at the top. Scroll to zoom in time and
    drag to pan (``zoom``); the price axis fits the visible candles, and a
    double-click resets the view. The candles appear from left to right when
    the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, date, "date")
    for a, val in (("open", open), ("high", high), ("low", low), ("close", close)):
        ck_col(data, val, a, numeric=True)
    ck_col(data, volume, "volume", numeric=True, null_ok=True)
    for a, val in (("zoom", zoom), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_string(value_format, "value_format", null_ok=False)
    ck_string(date_format, "date_format")
    font = ck_font(font)
    if moving_average is not None:
        ma = _r.as_vec(moving_average)
        if not all(_r.is_number(k) for k in ma) or any(_r.is_na(k) or k < 2 for k in ma):
            raise ValueError("'moving_average' must be window lengths of at least 2")
    t = ck_time(_r.col(data, date), date)

    def column(nm):
        s = _r.col(data, nm)
        return s.reset_index(drop=True)

    d = pd.DataFrame({"t": t, "o": column(open), "h": column(high), "l": column(low), "c": column(close)})
    if volume is not None:
        d["v"] = _r.as_numeric(_r.col(data, volume))
    keep = np.ones(len(d), dtype=bool)
    for k in ("t", "o", "h", "l", "c"):
        keep &= np.isfinite(_r.as_numeric(d[k]))
    d = d[keep].reset_index(drop=True)
    if len(d) == 0:
        raise ValueError("'data' has no complete rows")
    d = d.iloc[_r.order(d["t"].tolist())].reset_index(drop=True)
    d["h"] = np.maximum(np.maximum(d["h"], d["o"]), d["c"])
    d["l"] = np.minimum(np.minimum(d["l"], d["o"]), d["c"])
    mas = None
    if moving_average is not None:
        mas = []
        for k in [int(k) for k in _r.as_vec(moving_average)]:
            m = _stats.moving_average(d["c"].tolist(), k)
            mas.append({"k": k, "v": [x if math.isfinite(x) else None for x in m]})
    if ma_colors is None:
        ma_colors = ["#efb118", "#a463f2", "#4269d0", "#ff8ab7"]
    ma_colors = _r.as_vec(ma_colors)
    if mas is not None:
        ma_colors = _r.rep_len(ma_colors, len(mas))

    return Widget(
        data=d,
        scripts=chart_script("candlestickchart.js"),
        width=width,
        height=height,
        name="candlestick_chart",
        options={
            "hasVolume": volume is not None,
            "day": ck_is_day(_r.col(data, date)),
            "mas": mas,
            "upCol": up_col,
            "downCol": down_col,
            "maColors": ma_colors,
            "valueFormat": value_format,
            "dateFormat": date_format,
            "ytitle": y_title,
            "zoom": zoom,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
            "gridCol": grid_col,
        },
    )
