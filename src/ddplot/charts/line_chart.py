from __future__ import annotations

import math
import re

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


# ---- R's strptime() formats used by as.Date() / as.POSIXct() on text -----------------

def _fmt(date_sep, time):
    d = r"^\s*(\d{1,4})" + date_sep + r"(\d{1,2})" + date_sep + r"(\d{1,2})"
    if time == "s":
        d += r"\s*(\d{1,2}):(\d{1,2}):(\d{1,2}(?:\.\d*)?)"
    elif time == "m":
        d += r"\s*(\d{1,2}):(\d{1,2})"
    return re.compile(d)


_DATE_FORMATS = [_fmt("-", None), _fmt("/", None)]
_POSIX_FORMATS = [_fmt("-", "s"), _fmt("/", "s"), _fmt("-", "m"), _fmt("/", "m"), _fmt("-", None), _fmt("/", None)]


def _strptime(s, fmt):
    """Milliseconds since 1970 (UTC), or nan."""
    m = fmt.match(s)
    if not m:
        return np.nan
    g = m.groups()
    try:
        t = pd.Timestamp(year=int(g[0]), month=int(g[1]), day=int(g[2]),
                         hour=int(g[3]) if len(g) > 3 else 0, minute=int(g[4]) if len(g) > 4 else 0)
    except (ValueError, TypeError):
        return np.nan
    sec = float(g[5]) if len(g) > 5 else 0.0
    if len(g) > 3 and (int(g[3]) > 24 or int(g[4]) > 59 or sec > 61):
        return np.nan
    return (t - pd.Timestamp(0)) / pd.Timedelta(milliseconds=1) + sec * 1000


def _parse_text(txt, formats):
    """as.Date() / as.POSIXct() of text with tryFormats and optional = TRUE:
    the first format that reads the first non-missing value is used for all."""
    first = next((t for t in txt if t is not None), None)
    if first is None:
        return np.full(len(txt), np.nan)
    for f in formats:
        if not np.isnan(_strptime(first, f)):
            return np.array([np.nan if t is None else _strptime(t, f) for t in txt], dtype=float)
    return np.full(len(txt), np.nan)


def _iso(ms, fmt):
    return pd.Timestamp(ms, unit="ms").strftime(fmt)


def encode_time(v, what, like=None):
    """Encode a time vector for the browser: (type, values, order key)."""
    s = v if isinstance(v, pd.Series) else pd.Series(_r.as_vec(v))
    s = s.reset_index(drop=True)
    k = _r.kind(s)
    na = _r.na_mask(s)
    if k == "factor":
        k = "character"
    if k == "datetime":
        typ, ms = "datetime", _r.time_ms(s)
    elif k == "date":
        typ, ms = "date", _r.time_ms(s)
    elif k in ("integer", "double"):
        typ, ms = "number", _r.as_numeric(s)
    elif k == "character" or (k == "logical" and na.all()):
        typ = "character"
    else:
        raise ValueError("'" + what + "' must be a Date, a POSIXct date-time, a 'yyyy-mm-dd' string or a number")
    if typ == "character":
        txt = _r.as_character(s)
        parsed = _parse_text(txt, _DATE_FORMATS)
        bad = np.isnan(parsed) & ~na
        if np.all(np.isnan(parsed[~na])) or bad.any():
            pdt = _parse_text(txt, _POSIX_FORMATS)
            if np.any(np.isnan(pdt) & ~na):
                raise ValueError("'" + what + "' could not be read as dates: use the 'yyyy-mm-dd' format or a Date column")
            typ, ms = "datetime", pdt
        else:
            typ, ms = "date", np.floor(parsed / 86400000) * 86400000
    if like is not None:
        if like == "number" and typ != "number":
            raise ValueError("'" + what + "' must be numeric, like the x variable")
        if like != "number" and typ == "number":
            raise ValueError("'" + what + "' must be dates, like the x variable")
        if like == "datetime" and typ == "date":
            typ = "datetime"
        if like == "date" and typ == "datetime":
            typ = "datetime_in_date"
    if typ == "number":
        values = [None if na[i] or not math.isfinite(ms[i]) and np.isnan(ms[i]) else float(ms[i]) for i in range(len(ms))]
    elif typ == "date":
        values = [None if na[i] or np.isnan(ms[i]) else _iso(ms[i], "%Y-%m-%d") for i in range(len(ms))]
    else:
        values = [None if na[i] or np.isnan(ms[i]) else _iso(ms[i], "%Y-%m-%dT%H:%M:%SZ") for i in range(len(ms))]
    if typ == "datetime_in_date":
        typ = "date"
    return typ, values


# ---- time series --------------------------------------------------------------------------

def is_ts(data, x=None) -> bool:
    """A pandas Series, or a data frame indexed by dates with no ``x``, stands
    for R's ts / mts objects."""
    if isinstance(data, pd.Series):
        return True
    if isinstance(data, pd.DataFrame) and x is None:
        return isinstance(data.index, (pd.DatetimeIndex, pd.PeriodIndex))
    return False


def ts_to_df(obj) -> pd.DataFrame:
    """A time series as a data frame with a date column ``.date``."""
    idx = obj.index
    if isinstance(idx, pd.PeriodIndex):
        dates = idx.to_timestamp(how="start")
    elif isinstance(idx, pd.DatetimeIndex):
        dates = idx.tz_convert("UTC").tz_localize(None) if idx.tz is not None else idx
    else:
        raise ValueError("'data' must be a data frame or a ts object (a Series or a data frame indexed by dates)")
    dates = pd.DatetimeIndex(dates).normalize()
    out = pd.DataFrame({".date": dates})
    if isinstance(obj, pd.Series):
        out[".value"] = pd.to_numeric(obj, errors="coerce").to_numpy(dtype=float)
    else:
        for j, nm in enumerate(obj.columns):
            name = str(nm) if nm is not None else "Series %d" % (j + 1)
            out[name] = pd.to_numeric(obj.iloc[:, j], errors="coerce").to_numpy(dtype=float)
    return out


# ---- line_chart ----------------------------------------------------------------------------

def line_chart(
    data,
    x=None,
    y=None,
    group=None,
    lower=None,
    upper=None,
    colors=None,
    stroke=None,
    stroke_width=2,
    curve="curveLinear",
    opacity=1,
    area=False,
    points=False,
    y_scale=("linear", "log"),
    y_zero=None,
    transform=("none", "index", "percent"),
    index_base=100,
    roll_mean=None,
    show_raw=True,
    events=None,
    bands=None,
    h_lines=None,
    legend=None,
    end_labels=None,
    tooltip=True,
    navigator=True,
    range_buttons=True,
    zoom=True,
    animate=True,
    value_format=None,
    value_prefix="",
    value_suffix="",
    date_format=None,
    x_ticks=None,
    y_ticks=None,
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    title=None,
    title_font_size=20,
    subtitle=None,
    subtitle_font_size=13,
    x_font_size=11,
    y_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    grid_col="#e9e9e9",
    axis_col="#333333",
    width=None,
    height=None,
) -> Widget:
    """Create an interactive time series line chart

    Draws one or several time series as lines, with the interactions that
    people who work with time series expect: a crosshair tooltip that shows
    every series at the hovered date, a clickable legend, direct labels at the
    end of each line, range buttons (1M, 6M, YTD, 1Y, ...), a navigator with a
    brush under the chart, drag-to-zoom and double-click to reset. The y axis
    rescales to the data in view whenever you zoom.

    Series can be given in three ways:

    - **one column**: ``y = "value"``;
    - **wide data**: several columns, ``y = ["a", "b", "c"]``;
    - **long data**: one value column and a ``group`` column that names the
      series.

    A pandas Series or data frame indexed by dates (a time series) can also be
    passed directly as ``data``, in which case ``x`` and ``y`` are not needed.

    Time-series extras: ``transform = "index"`` rebases every series to 100 at
    the start of the visible range (or ``"percent"`` for the change since
    then), ``roll_mean`` overlays a moving average, ``lower`` / ``upper`` draw
    a confidence or forecast ribbon, ``bands`` shade periods such as
    recessions, ``events`` mark dates with a vertical line and ``h_lines`` draw
    reference values.

    Missing values (``None``) leave a gap in the line.

    Parameters
    ----------
    data
        A data frame, or a pandas Series / data frame indexed by dates (a
        ``DatetimeIndex`` or a ``PeriodIndex``).
    x
        The time variable. Can be a date, a date-time date-time, a character
        column in "yyyy-mm-dd" format, or a numeric column (for example years).
        Not needed when ``data`` is indexed by dates.
    y
        The value variable(s). One column name, or several column names to draw
        one line per column (wide data). For a Series indexed by dates, it is
        the name given to the series (defaults to "value").
    group
        Optional. For long data, the column whose values name the series (one
        line per value). Cannot be combined with several ``y`` columns.
    lower
        Optional. Columns holding the lower and upper bounds of a confidence or
        forecast interval, drawn as a shaded ribbon around the line. With
        several ``y`` columns, give one column per ``y`` column (use ``None``
        for series without a ribbon).
    upper
        Optional. Columns holding the lower and upper bounds of a confidence or
        forecast interval, drawn as a shaded ribbon around the line. With
        several ``y`` columns, give one column per ``y`` column (use ``None``
        for series without a ribbon).
    colors
        Optional. Colors of the series. Either a list (recycled in series
        order) or a dict keyed by series. Defaults to a built-in 10-color
        palette.
    stroke
        The color of the line when there is a single series. When ``None``
        (default), the first palette color is used.
    stroke_width
        The width of the lines. Defaults to 2.
    curve
        The line's curve type. A complete list can be found here
        <https://github.com/d3/d3-shape#curves>. Defaults to 'curveLinear';
        'curveMonotoneX' gives smooth lines that never overshoot the data.
    opacity
        The opacity of the lines (from 0 to 1). Defaults to 1.
    area
        Boolean. Fill the area under each line with a soft gradient. Defaults
        to ``False``.
    points
        Boolean. Draw a marker on every data point. Defaults to ``False``.
    y_scale
        Either "linear" (default) or "log".
    y_zero
        Boolean. Force the y axis to include 0. When ``None`` (default), 0 is
        included only when ``area = True``; otherwise the axis fits the data in
        view.
    transform
        How values are displayed: "none" (default), "index" (each series
        rebased to ``index_base`` at the first visible date, so series on
        different scales can be compared) or "percent" (change since the first
        visible date). The base moves with the zoom.
    index_base
        The value series are rebased to when ``transform = "index"``. Defaults
        to 100.
    roll_mean
        Optional. A window size (number of observations). When given, a
        trailing moving average is drawn as the main line.
    show_raw
        Boolean. When ``roll_mean`` is used, also draw the raw series as a thin
        faded line. Defaults to ``True``.
    events
        Optional. Dates to mark with a vertical line: either a list of dates, a
        dict mapping labels to dates or a data frame whose first column holds
        the dates and whose second column (optional) holds labels.
    bands
        Optional. Periods to shade, as a data frame whose first two columns are
        the start and end dates. An optional third column holds the labels and
        an optional fourth column the fill colors.
    h_lines
        Optional. Numeric reference values drawn as horizontal dashed lines
        (names are used as labels). Only drawn when ``transform = "none"``.
    legend
        Boolean. Show the interactive legend (click to hide or show a series,
        double-click to isolate it). When ``None`` (default), the legend is
        shown when there are two series or more.
    end_labels
        Boolean. Label each line at its last visible point. When ``None``
        (default), labels are shown when there are two series or more.
    tooltip
        Boolean. Show the crosshair and the tooltip on hover. Defaults to
        ``True``.
    navigator
        Boolean. Show the navigator (a miniature of the full series with a
        brush to select the visible range) under the chart. Defaults to
        ``True``; it is hidden automatically on very short charts.
    range_buttons
        Boolean. Show range buttons (1M, 6M, YTD, 1Y, 5Y, All, ...), chosen
        from the length and frequency of the data. Only used with dates.
        Defaults to ``True``.
    zoom
        Boolean. Drag horizontally on the chart to zoom into a range;
        double-click to reset. Defaults to ``True``.
    animate
        Boolean. Draw the lines in with an animation on first render. Defaults
        to ``True``.
    value_format
        Optional. A d3-format string for values in the tooltip (see
        <https://github.com/d3/d3-format>). Defaults to ",.2~f", or "+.2~%"
        with ``transform = "percent"``.
    value_prefix
        Optional. Text placed before and after the values on the y axis and in
        the tooltip, for example "$" or " km".
    value_suffix
        Optional. Text placed before and after the values on the y axis and in
        the tooltip, for example "$" or " km".
    date_format
        Optional. A d3-time-format string for the date in the tooltip (see
        <https://github.com/d3/d3-time-format>). When ``None`` (default), it is
        picked from the frequency of the data (yearly, quarterly, monthly,
        daily or intraday).
    x_ticks
        Optional. The approximate number of x-axis ticks.
    y_ticks
        Optional. The approximate number of y-axis ticks.
    x_title
        Optional. The title of the x-axis.
    x_title_font_size
        The font size of the x-axis title. Defaults to 13.
    y_title
        Optional. The title of the y-axis, shown above the axis.
    y_title_font_size
        The font size of the y-axis title. Defaults to 13.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    subtitle
        Optional. A subtitle shown under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    x_font_size
        The font size of the axis tick labels. Defaults to 11.
    y_font_size
        The font size of the axis tick labels. Defaults to 11.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    grid_col
        The color of the horizontal grid lines. Defaults to "#e9e9e9".
    axis_col
        The color of the axis text, ticks and titles. Defaults to "#333333".
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An interactive SVG line chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    args = dict(locals())
    return line_widget(**args, name="line_chart")


def line_widget(
    data,
    x=None,
    y=None,
    group=None,
    lower=None,
    upper=None,
    colors=None,
    stroke=None,
    stroke_width=2,
    curve="curveLinear",
    opacity=1,
    area=False,
    points=False,
    y_scale=("linear", "log"),
    y_zero=None,
    transform=("none", "index", "percent"),
    index_base=100,
    roll_mean=None,
    show_raw=True,
    events=None,
    bands=None,
    h_lines=None,
    legend=None,
    end_labels=None,
    tooltip=True,
    navigator=True,
    range_buttons=True,
    zoom=True,
    animate=True,
    value_format=None,
    value_prefix="",
    value_suffix="",
    date_format=None,
    x_ticks=None,
    y_ticks=None,
    x_title=None,
    x_title_font_size=13,
    y_title=None,
    y_title_font_size=13,
    title=None,
    title_font_size=20,
    subtitle=None,
    subtitle_font_size=13,
    x_font_size=11,
    y_font_size=11,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    grid_col="#e9e9e9",
    axis_col="#333333",
    width=None,
    height=None,
    extra=None,
    name="line_chart",
):
    """Shared builder for line_chart(), area_chart(), stacked_area_chart() and
    area_band(): validates the arguments, reshapes the data to long rows
    (t, s, v, lo, hi) and calls linechart.js."""
    y_scale = match_arg(y_scale, ["linear", "log"], "y_scale")
    transform = match_arg(transform, ["none", "index", "percent"], "transform")
    # ---- ts input ----
    if is_ts(data, x):
        ts_obj = data
        if x is not None:
            raise ValueError("'x' is not used when 'data' is a ts object")
        data = ts_to_df(ts_obj)
        x = ".date"
        if isinstance(ts_obj, pd.Series):
            series_name = "value" if y is None else y
            if _r.rlen(series_name) != 1:
                raise ValueError("for a univariate ts object, 'y' must be a single series name")
            series_name = _r.as_vec(series_name)[0]
            data = data.rename(columns={".value": series_name})
            y = series_name
        elif y is None:
            y = [c for c in data.columns if c != ".date"]
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame or a ts object")
    df = df.reset_index(drop=True)
    if not isinstance(x, str):
        raise ValueError("'x' must be a single column name")
    ys = _r.as_vec(y)
    if y is None or not ys or not all(isinstance(e, str) for e in ys):
        raise ValueError("'y' must be one or several column names")
    if len(set(ys)) != len(ys):
        raise ValueError("'y' contains duplicated column names")
    lows = None if lower is None else _r.as_vec(lower)
    ups = None if upper is None else _r.as_vec(upper)
    needed = [x] + ys + ([] if group is None else _r.as_vec(group)) + (lows or []) + (ups or [])
    needed = [n for n in needed if n is not None]
    missing_cols = [n for n in _r.unique(needed) if n not in list(df.columns)]
    if missing_cols:
        raise ValueError("Please check that x and y belong to the specified data frame. "
                         "Column(s) not found: " + ", ".join(missing_cols))
    for c in ys:
        if not _r.is_numeric(_r.col(df, c)):
            raise ValueError("Column '" + c + "' must be numeric")
    if group is not None and len(ys) > 1:
        raise ValueError("use either several 'y' columns (wide data) or 'group' (long data), not both")
    if group is not None and not isinstance(group, str):
        raise ValueError("'group' must be a single column name")
    if (lower is None) != (upper is None):
        raise ValueError("'lower' and 'upper' must be given together")
    if lows is not None:
        if len(lows) != len(ys) or len(ups) != len(ys):
            raise ValueError("'lower' and 'upper' must have one column per 'y' column")
        for c in lows + ups:
            if c is not None and not _r.is_numeric(_r.col(df, c)):
                raise ValueError("Column '" + c + "' must be numeric")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if not _r.is_number(stroke_width) or stroke_width <= 0:
        raise ValueError("'stroke_width' must be a single positive number")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a single number between 0 and 1")
    if roll_mean is not None:
        if not _r.is_number(roll_mean) or roll_mean < 2:
            raise ValueError("'roll_mean' must be a single number of observations, 2 or more")
        roll_mean = int(round(roll_mean))
    if not _r.is_number(index_base) or index_base <= 0:
        raise ValueError("'index_base' must be a single positive number")
    for arg, val in (("area", area), ("points", points), ("show_raw", show_raw), ("tooltip", tooltip),
                     ("navigator", navigator), ("range_buttons", range_buttons), ("zoom", zoom),
                     ("animate", animate)):
        if not _r.is_bool(val):
            raise ValueError("'" + arg + "' must be TRUE or FALSE")
    for arg, val in (("y_zero", y_zero), ("legend", legend), ("end_labels", end_labels)):
        if val is not None and not _r.is_bool(val):
            raise ValueError("'" + arg + "' must be TRUE, FALSE or NULL")

    # ---- time variable ----
    x_type, tvals = encode_time(_r.col(df, x), x)

    def nums(c):
        if c is None:
            return [np.nan] * len(df)
        return list(_r.as_numeric(_r.col(df, c)))

    # ---- reshape to long: t, s, v, lo, hi ----
    if group is not None:
        grp = _r.col(df, group)
        gvals = _r.as_character(grp)
        lev = _r.factor_levels(grp) if _r.is_factor(grp) else _r.unique(g for g in gvals if g is not None)
        lo_c = None if lows is None else lows[0]
        hi_c = None if ups is None else ups[0]
        rows = [(t, s, v, lo, hi) for t, s, v, lo, hi in
                zip(tvals, gvals, nums(ys[0]), nums(lo_c), nums(hi_c)) if s is not None]
        series = lev
    else:
        rows = []
        for i, c in enumerate(ys):
            lo_c = None if lows is None else lows[i]
            hi_c = None if ups is None else ups[i]
            rows += list(zip(tvals, [c] * len(df), nums(c), nums(lo_c), nums(hi_c)))
        series = ys
    rows = [r for r in rows if r[0] is not None]
    if not rows or all(np.isnan(e) for r in rows for e in r[2:]):
        raise ValueError("there is no non-missing value to plot")
    spos = {s: i for i, s in enumerate(series)}
    rows = [rows[i] for i in sorted(range(len(rows)),
                                    key=lambda i: (spos.get(rows[i][1], len(series)), rows[i][0]))]
    fin = lambda e: e if math.isfinite(e) else None  # noqa: E731
    long = pd.DataFrame({
        "t": [r[0] for r in rows],
        "s": [r[1] for r in rows],
        "v": [fin(r[2]) for r in rows],
        "lo": [fin(r[3]) for r in rows],
        "hi": [fin(r[4]) for r in rows],
    })
    if y_scale == "log" and transform == "none" and \
            any(e is not None and e <= 0 for c in ("v", "lo", "hi") for e in long[c].tolist()):
        raise ValueError("a log scale needs strictly positive values")

    # ---- colors ----
    series_colors = None
    if colors is not None:
        if not _r.is_character_vec(colors):
            raise ValueError("'colors' must be a character vector")
        if isinstance(colors, dict) and all(str(k) != "" for k in colors):
            m = {str(k): v for k, v in colors.items()}
            series_colors = [m.get(s) if m.get(s) is not None else "#9498a0" for s in series]
        else:
            series_colors = _r.rep_len(colors, len(series))
    elif len(series) == 1 and stroke is not None:
        series_colors = _r.as_vec(stroke)

    # ---- annotations ----
    events_list = None
    if events is not None:
        edf = _r.as_df(events)
        if edf is not None:
            ev_t = edf.iloc[:, 0]
            ev_lab = _r.as_character(edf.iloc[:, 1]) if edf.shape[1] >= 2 else [""] * len(edf)
        elif isinstance(events, dict):
            ev_t = list(events.values())
            ev_lab = [str(k) for k in events.keys()]
        else:
            ev_t = _r.as_vec(events)
            ev_lab = [""] * len(ev_t)
        _, ev_vals = encode_time(ev_t, "events", like=x_type)
        events_list = [{"t": t, "label": "" if lab is None else lab} for t, lab in zip(ev_vals, ev_lab)]
    bands_list = None
    if bands is not None:
        bdf = _r.as_df(bands)
        if bdf is None or bdf.shape[1] < 2:
            raise ValueError("'bands' must be a data frame whose first two columns are the start and end dates")
        _, b0 = encode_time(bdf.iloc[:, 0], "bands", like=x_type)
        _, b1 = encode_time(bdf.iloc[:, 1], "bands", like=x_type)
        b_lab = _r.as_character(bdf.iloc[:, 2]) if bdf.shape[1] >= 3 else [""] * len(bdf)
        b_col = _r.as_character(bdf.iloc[:, 3]) if bdf.shape[1] >= 4 else [""] * len(bdf)
        bands_list = [{"t0": b0[i], "t1": b1[i],
                       "label": "" if b_lab[i] is None else b_lab[i],
                       "color": "" if b_col[i] is None else b_col[i]} for i in range(len(bdf))]
    hlines_list = None
    if h_lines is not None:
        if not _r.is_numeric_vec(h_lines):
            raise ValueError("'h_lines' must be a numeric vector")
        if isinstance(h_lines, dict):
            hlines_list = [{"value": v, "label": str(k)} for k, v in h_lines.items()]
        else:
            hlines_list = [{"value": v, "label": ""} for v in _r.as_vec(h_lines)]

    options = {
        "xType": x_type,
        "series": series,
        "colors": series_colors,
        "curve": curve,
        "strokeWidth": stroke_width,
        "opacity": opacity,
        "area": area,
        "points": points,
        "yScale": y_scale,
        "yZero": area if y_zero is None else y_zero,
        "transform": transform,
        "indexBase": index_base,
        "rollmean": roll_mean,
        "showRaw": show_raw,
        "events": events_list,
        "bands": bands_list,
        "hlines": hlines_list,
        "legend": len(series) > 1 if legend is None else legend,
        "endLabels": len(series) > 1 if end_labels is None else end_labels,
        "tooltip": tooltip,
        "navigator": navigator,
        "rangeButtons": range_buttons,
        "zoom": zoom,
        "animate": animate,
        "valueFormat": value_format,
        "valuePrefix": value_prefix,
        "valueSuffix": value_suffix,
        "dateFormat": date_format,
        "xticks": x_ticks,
        "yticks": y_ticks,
        "xtitle": x_title,
        "xtitleFontSize": x_title_font_size,
        "ytitle": y_title,
        "ytitleFontSize": y_title_font_size,
        "title": title,
        "titleFontSize": title_font_size,
        "subtitle": subtitle,
        "subtitleFontSize": subtitle_font_size,
        "xFontSize": x_font_size,
        "yFontSize": y_font_size,
        "font": font,
        "bgcol": bg_col,
        "gridCol": grid_col,
        "axisCol": axis_col,
    }
    if extra:
        options.update(extra)
    return Widget(
        data=long,
        scripts=ddplot_script("linechart.js"),
        width=width,
        height=height,
        name=name,
        options=options,
    )
