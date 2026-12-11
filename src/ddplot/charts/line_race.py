from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg, race_colors, race_player_options, race_prepare
from .._widget import Widget
from ._race import any_finite, chr_vec, is_chr_or_factor, paste_key, single_unnamed


def _event_pos(et, time_type, frames):
    out = []
    for e in et:
        try:
            if time_type == "number":
                out.append(float(e))
            elif time_type == "date":
                t = pd.Timestamp(e)
                if t.tzinfo is not None:
                    t = t.tz_convert("UTC").tz_localize(None)
                out.append(float((t.normalize() - pd.Timestamp(0)).days) * 86400000)
            elif time_type == "datetime":
                t = pd.Timestamp(e)
                t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
                out.append((t - pd.Timestamp(0, tz="UTC")) / pd.Timedelta(milliseconds=1))
            else:
                s = _r.r_str(e)
                out.append(float(frames.index(s)) if s in frames else np.nan)
        except (TypeError, ValueError):
            out.append(np.nan)
    return out


def line_race(
    data,
    x,
    y,
    group,
    mode=("value", "rank"),
    top_n=None,
    fill=None,
    category=None,
    color_category=None,
    highlight=None,
    y_scale=("linear", "log"),
    y_zero=True,
    window=None,
    grow=False,
    events=None,
    labels=True,
    stroke_width=2.5,
    dot_radius=4.5,
    fill_gaps=True,
    agg=("sum", "mean", "max", "min", "last"),
    x_title=None,
    y_title=None,
    frame_dur=700,
    ease="Linear",
    autoplay=True,
    loop=False,
    controls=True,
    start_frame="first",
    time_format=None,
    title=None,
    title_font_size=20,
    subtitle=None,
    subtitle_font_size=13,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="#333333",
    grid_col="#ececec",
    value_format=None,
    value_prefix="",
    value_suffix="",
    tooltip=True,
    width=None,
    height=None,
) -> Widget:
    """Create a racing line chart.

    Draws one line per item (a country, a product, a team...) that grows as
    time advances, with a moving head at its tip: a dot, the name of the item
    and its live value. The axes rescale smoothly as the race goes, the labels
    spread so they never overlap, and a ranking emerges. Switch to the rank
    mode to watch the same race as a bump chart (rank 1 at the top), keep only
    the leaders in colour with ``top_n``, follow a sliding window of the last
    periods with ``window``, and annotate key moments with ``events``.

    The data must be in long format: one row per line and period. The time
    column can be numeric (years), a date, a date-time, or a string or
    categorical column of ordered periods (shown as an ordinal axis, in order
    of the categories or in alphabetical order).

    Parameters
    ----------
    data
        The data frame containing the variables to consider, in long format
        (one row per line and period).
    x
        The name of the time column: numeric (e.g. years), dates, date-times,
        or a string or categorical column of ordered periods.
    y
        The name of the numeric column holding the values.
    group
        The name of the column identifying the lines (one line per distinct
        value).
    mode
        What the vertical axis shows: ``"value"`` (default) or ``"rank"`` (a
        bump chart race, rank 1 at the top). It can be changed from the chart
        when ``controls = True``.
    top_n
        Optional. A number of lines: only the current top ``top_n`` lines are
        coloured and labelled, the others are drawn as thin grey lines in the
        background. The set changes as the race goes. In rank mode, the
        vertical axis shows the first ``top_n`` ranks.
    fill
        Optional. The colour of the lines: a single colour, a list of colours
        (recycled), or a dict mapping colours to lines (or to categories, with
        ``category``). Defaults to a built-in palette.
    category
        Optional. The name of a column grouping the lines (e.g. a continent):
        the lines are coloured by category, with a clickable legend.
    color_category
        Optional. The name of a D3 categorical colour scheme, such as
        "Tableau10", "Set2" or "Dark2", used when ``fill`` is not given.
        Defaults to the ddplot palette.
    highlight
        Optional. A list of lines to pin from the start (they are highlighted,
        coloured and labelled).
    y_scale
        The scale of the values: ``"linear"`` (default) or ``"log"`` (values
        that are not positive are dropped).
    y_zero
        Boolean. Start the value axis at zero (linear scale only). Defaults to
        ``True``; use ``False`` to zoom on the range of the values seen so far.
    window
        Optional. A number of periods: the time axis then slides to show only
        the last ``window`` periods.
    grow
        Boolean. Instead of showing the whole time range from the start, let
        the time axis grow with the race, so the heads stay near the right
        edge. Ignored with ``window``. Defaults to ``False``.
    events
        Optional. Annotations that pop up when the race reaches them: a dict
        whose keys are the labels and whose values are the times (e.g. ``{"Oil
        crisis": 1973}``), or a data frame whose first column holds the times
        and second column the labels. Times use the type of the ``x`` column
        (numbers, dates or period labels).
    labels
        Boolean. Show the name and the live value next to the head of each
        line. Defaults to ``True``.
    stroke_width
        The width of the lines, in pixels. Defaults to 2.5.
    dot_radius
        The radius of the dot at the head of each line, in pixels. Defaults to
        4.5.
    fill_gaps
        Boolean. Interpolate the values of a line between the periods where it
        is known (otherwise the line is broken). Defaults to ``True``.
    agg
        How rows with the same line and period are combined: ``"sum"``
        (default), ``"mean"``, ``"max"``, ``"min"`` or ``"last"``.
    x_title
        Optional. The title of the time axis.
    y_title
        Optional. The title of the value axis, drawn above it. Defaults to the
        name of ``y``; use ``""`` to hide it.
    frame_dur
        The duration of one period, in milliseconds. Defaults to 700.
    ease
        The easing of the movement within a period, the name of a D3 easing
        function without its ``ease`` prefix, e.g. ``"Linear"`` (default, a
        constant speed) or ``"CubicInOut"``.
    autoplay
        Boolean. Start playing when the chart scrolls into view. Defaults to
        ``True``.
    loop
        Boolean. Start again at the end. Defaults to ``False``; it can be
        changed from the player.
    controls
        Boolean. Show the player and the mode buttons. Defaults to ``True``.
    start_frame
        The period shown first: ``"first"`` (default), ``"last"`` (the full
        lines) or a period number.
    time_format
        Optional. A d3 time format for date periods, e.g. ``"%b %Y"``.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".
    grid_col
        The colour of the grid lines. Defaults to "#ececec"; use ``None`` to
        hide them.
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"``, ``".1f"``
        or ``"~s"``.
    value_prefix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        years"``.
    value_suffix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        years"``.
    tooltip
        Boolean. Show tooltips on hover. Defaults to ``True``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An interactive SVG racing line chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - The player at the bottom plays and pauses the race, and
    its timeline can be dragged or clicked to move in time. The speed (0.5x to
    4x) and the loop can be changed. With the keyboard: space plays or pauses,
    the arrows step one period, Home and End jump to the start and the end.

    - Hover the chart to see a crosshair at the period under the mouse, listing
      the leading values and ranks at that time; the line closest to the mouse
      is highlighted and the others are dimmed. The tooltip keeps updating
      while the race plays.
    - Hover a label to see a summary of the line (value, rank, change since its
      first period, peak).
    - Click a line or a label to pin it: it stays highlighted (and coloured and
      labelled, even outside the ``top_n``) until clicked again. Click an empty
      area of the chart to clear the pins.
    - The buttons at the top right switch between values and ranks.
    - With ``category``, click a legend entry to hide or show a category,
      double-click it to isolate it; hovering it highlights its lines.
    """
    mode = match_arg(mode, ["value", "rank"], "mode")
    y_scale = match_arg(y_scale, ["linear", "log"], "y_scale")
    agg = match_arg(agg, ["sum", "mean", "max", "min", "last"], "agg")
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for k, nm in (("x", x), ("y", y), ("group", group)):
        if not isinstance(nm, str) or not _r.has_col(df, nm):
            raise ValueError("'" + k + "' must be the name of a column of 'data'")
    if not _r.is_numeric(_r.col(df, y)):
        raise ValueError("'" + y + "' must be a numeric column")
    if _r.kind(_r.col(df, x)) not in ("integer", "double", "date", "datetime", "character", "factor"):
        raise ValueError("'" + x + "' must be a numeric, Date, POSIXct, character or factor column")
    if category is not None and (not isinstance(category, str) or not _r.has_col(df, category)):
        raise ValueError("'category' must be the name of a column of 'data'")
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 categorical colour scheme, e.g. \"Tableau10\"")
    if top_n is not None and (not _r.is_finite(top_n) or top_n < 1):
        raise ValueError("'top_n' must be a positive number")
    if window is not None and (not _r.is_finite(window) or window < 1):
        raise ValueError("'window' must be a number of periods (at least 1)")
    if not _r.is_bool(y_zero):
        raise ValueError("'y_zero' must be TRUE or FALSE")
    if not _r.is_bool(grow):
        raise ValueError("'grow' must be TRUE or FALSE")
    if not _r.is_number(stroke_width) or not stroke_width > 0:
        raise ValueError("'stroke_width' must be a positive number")
    if not _r.is_number(dot_radius) or not dot_radius >= 0:
        raise ValueError("'dot_radius' must be a non-negative number")
    if not isinstance(font, str) or ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if highlight is not None and not is_chr_or_factor(highlight):
        raise ValueError("'highlight' must be a character vector of line names")
    if ease is not None and not isinstance(ease, str):
        raise ValueError("'ease' must be the name of a D3 easing function, e.g. \"Linear\"")
    if y_scale == "log":
        yv = _r.as_numeric(_r.col(df, y))
        bad = np.isfinite(yv) & (yv <= 0)
        if bad.any():
            warnings.warn("%d values that are not positive were dropped (log scale)" % bad.sum())
            df = df.copy()
            df[y] = np.where(bad, np.nan, yv)
    race = race_prepare(df, id=group, time=x, values=[y], group=category, agg=agg,
                        fill_gaps=_r.is_true(fill_gaps))
    race["series"] = {"v": race["series"][y]}
    items = race["items"]
    if not any_finite(race["series"]["v"]):
        raise ValueError("no finite values to plot in '" + y + "'")

    # ---- colours ----
    categories = None
    cat_colors = None
    if category is not None:
        cv = _r.col(df, category)
        cvals = _r.as_character(cv)
        lv = _r.factor_levels(cv) if _r.is_factor(cv) else _r.sort_str(_r.unique(c for c in cvals if c is not None))
        if any(c is None for c in cvals):
            lv = lv + ["(missing)"]
        present = set(race["groups"])
        categories = [c for c in lv if c in present]
        if fill is None and color_category is not None:
            cat_colors = None  # a D3 scheme, picked in the browser
        elif single_unnamed(fill):
            cat_colors = race_colors(categories, None)  # one colour cannot tell categories apart
        else:
            cat_colors = race_colors(categories, fill)
        pos = {c: i for i, c in enumerate(categories)}
        colors = None if cat_colors is None else [cat_colors[pos[g]] if g in pos else None for g in race["groups"]]
    else:
        colors = None if (fill is None and color_category is not None) else race_colors(items, fill)

    # ---- events ----
    ev = None
    if events is not None:
        edf = _r.as_df(events)
        if edf is not None:
            if edf.shape[1] < 2:
                raise ValueError("'events' must have a time column and a label column")
            et = edf.iloc[:, 0].tolist()
            el = _r.as_character(edf.iloc[:, 1])
        else:
            if not isinstance(events, dict):
                raise ValueError("'events' must be a named vector (names = labels, values = times) or a data frame")
            et = list(events.values())
            el = [str(k) for k in events.keys()]
        nf = len(race["frames"])
        idx = list(range(nf))
        pos = _event_pos(et, race["timeType"], race["frames"])
        fn = idx if race["frameNum"] is None else [float(v) for v in race["frameNum"]]
        ok = [math.isfinite(p) and min(fn) <= p <= max(fn) for p in pos]
        if not all(ok):
            warnings.warn("%d events outside the time range were dropped" % sum(1 for o in ok if not o))
        if any(ok):
            pk = [p for p, o in zip(pos, ok) if o]
            lk = [lab for lab, o in zip(el, ok) if o]
            tt = list(np.interp(pk, fn, idx)) if len(fn) > 1 else [0] * len(pk)
            ev = [{"x": p, "t": t, "label": lab} for p, t, lab in zip(pk, tt, lk)]

    hl = None if highlight is None else chr_vec(highlight)
    if hl is not None and not all(h in items for h in hl):
        warnings.warn("'highlight' values not found in '" + group + "': "
                      + ", ".join(h for h in _r.unique(hl) if h not in items))
        hl = [h for h in _r.unique(hl) if h in items]
    player = race_player_options(frame_dur, ease, autoplay, loop, controls, start_frame, time_format)
    player["stateKey"] = paste_key("linerace", x, y, group, "" if category is None else category, len(df))

    return Widget(
        data=None,
        scripts=ddplot_script(["racekit.js", "linerace.js"]),
        width=width,
        height=height,
        name="line_race",
        options={
            "race": race,
            "player": player,
            "stateKey": player["stateKey"],
            "colors": colors,
            "colorCategory": color_category,
            "categories": categories,
            "catColors": cat_colors,
            "catName": category,
            "groupName": group,
            "yName": y,
            "mode": mode,
            "topN": None if top_n is None else int(round(top_n)),
            "highlight": hl,
            "yScale": y_scale,
            "yZero": _r.is_true(y_zero),
            "window": window,
            "grow": _r.is_true(grow),
            "events": ev,
            "labels": _r.is_true(labels),
            "strokeWidth": stroke_width,
            "dotRadius": dot_radius,
            "xtitle": x_title,
            "ytitle": y if y_title is None else y_title,
            "controls": _r.is_true(controls),
            "title": title,
            "titleFontSize": title_font_size,
            "subtitle": subtitle,
            "subtitleFontSize": subtitle_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
            "gridCol": None if grid_col is None or _r.is_na(grid_col) else grid_col,
            "valueFormat": value_format,
            "valuePrefix": value_prefix,
            "valueSuffix": value_suffix,
            "tooltip": _r.is_true(tooltip),
        },
    )
