from __future__ import annotations

import datetime as _dt
import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._utils import (chart_script, ck_col, ck_colors, ck_df, ck_flag, ck_font,
                      ck_is_day, ck_levels, ck_num, ck_string, ck_time, match_arg)
from .._widget import Widget


def gantt_chart(
    data,
    task,
    start,
    end,
    group=None,
    progress=None,
    depends_on=None,
    today=None,
    sort=("none", "start", "group"),
    colors=None,
    bar_height=0.6,
    date_format=None,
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
    """Create a Gantt chart

    Draws tasks as bars along a time axis, one row per task, from their start
    to their end. Tasks can be coloured by group, show how far along they are
    (``progress``), depend on other tasks (drawn as arrows) and be compared
    with today's date. A task that starts and ends on the same date is drawn as
    a milestone (a diamond).

    Parameters
    ----------
    data
        A data frame with one row per task.
    task
        The name of the column with the task names.
    start
        The names of the columns with the start and end dates (dates,
        date-times, or text such as "2025-03-14").
    end
        The names of the columns with the start and end dates (dates,
        date-times, or text such as "2025-03-14").
    group
        Optional. The name of a column to colour the tasks by (a team, a phase,
        ...).
    progress
        Optional. The name of a numeric column with the share of each task that
        is done, between 0 and 1.
    depends_on
        Optional. The name of a column with, for each task, the name of the
        task(s) it depends on (several names separated by commas).
    today
        Optional. A date to mark with a vertical line, or ``True`` for today's
        date.
    sort
        How to order the tasks: ``"none"`` (the order of the rows, the
        default), ``"start"`` (by start date) or ``"group"`` (by group, then by
        start date).
    colors
        Optional. Colours of the groups: one per group or a dict matched to the
        groups.
    bar_height
        The height of the bars as a share of each row. Defaults to 0.6.
    date_format
        Optional. A d3 time format for the dates in the tooltip, such as
        "%d/%m/%Y". Defaults to "%b %-d, %Y" (with the time when the dates have
        one).
    label_font_size
        The font size of the task names. Defaults to 11.
    zoom
        Boolean. Let the viewer zoom and pan in time. Defaults to True.
    legend
        Boolean. Show a legend of the groups. Defaults to True.
    legend_font_size
        The font size of the legend. Defaults to 11.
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
    **Interactions.** Hover a task to see its dates, duration and progress, and
    to highlight the tasks it depends on and the ones that depend on it. Scroll
    to zoom in time and drag to pan (``zoom``); double-click to reset. The bars
    grow from their start when the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, task, "task")
    ck_col(data, start, "start")
    ck_col(data, end, "end")
    ck_col(data, group, "group", null_ok=True)
    ck_col(data, progress, "progress", numeric=True, null_ok=True)
    ck_col(data, depends_on, "depends_on", null_ok=True)
    sort = match_arg(sort, ["none", "start", "group"], "sort")
    ck_num(bar_height, "bar_height", 0.1, 1)
    for a, val in (("zoom", zoom), ("legend", legend), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_string(date_format, "date_format")
    font = ck_font(font)
    s = ck_time(_r.col(data, start), start)
    e = ck_time(_r.col(data, end), end)
    keep = ~_r.na_mask(_r.col(data, task)) & np.isfinite(s) & np.isfinite(e)
    if not keep.any():
        raise ValueError("'data' has no task with a start and an end")
    if np.any(e[keep] < s[keep]):
        raise ValueError("Some tasks end before they start")
    day = ck_is_day(_r.col(data, start)) and ck_is_day(_r.col(data, end))
    names = [n for n, k in zip(_r.as_character(_r.col(data, task)), keep) if k]
    ts = s[keep]
    te = e[keep] + (86400000 if day else 0)
    milestone = s[keep] == e[keep]
    te = np.where(milestone, ts, te)
    tasks = {"name": names, "s": list(ts), "e": list(te), "milestone": [bool(m) for m in milestone]}
    groups = []
    if group is not None:
        gv = _r.sub(_r.col(data, group), keep)
        groups = ck_levels(gv)
        gpos = {g: i for i, g in enumerate(groups)}
        tasks["g"] = [gpos.get(g, -1) if g is not None else -1 for g in _r.as_character(gv)]
    if progress is not None:
        p = _r.as_numeric(_r.col(data, progress))[keep]
        tasks["p"] = [min(1.0, max(0.0, x)) if np.isfinite(x) else -1 for x in p]
    n = len(names)
    if sort == "none":
        ord_ = list(range(n))
    elif sort == "start" or group is None:
        ord_ = _r.order(tasks["s"], tasks["e"])
    else:
        ord_ = _r.order(tasks["g"], tasks["s"], tasks["e"])
    tasks = {k: [vs[i] for i in ord_] for k, vs in tasks.items()}
    deps = None
    if depends_on is not None:
        dall = [d for d, k in zip(_r.as_character(_r.col(data, depends_on)), keep) if k]
        dv = [dall[i] for i in ord_]
        deps = []
        for d in dv:
            if d is None or not d.strip():
                deps.append([])
                continue
            nm = [x.strip() for x in d.split(",")]
            k = _r.match(nm, tasks["name"])
            if any(i is None for i in k):
                warnings.warn("Unknown task(s) in '" + depends_on + "': "
                              + ", ".join(a for a, i in zip(nm, k) if i is None))
            deps.append([i - 1 for i in k if i is not None])
    if _r.is_true(today):
        today = _dt.date.today()
    today_ms = None if today is None or _r.is_false(today) else float(ck_time(today, "today")[0])

    return Widget(
        data=pd.DataFrame(tasks),
        scripts=chart_script("ganttchart.js"),
        width=width,
        height=height,
        name="gantt_chart",
        options={
            "groups": groups,
            "deps": deps,
            "today": today_ms,
            "day": day,
            "colors": ck_colors(colors, groups if groups else ["all"]),
            "hasProgress": progress is not None,
            "barHeight": bar_height,
            "dateFormat": date_format,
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
