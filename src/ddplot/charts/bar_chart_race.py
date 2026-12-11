from __future__ import annotations

import math

import numpy as np

from .. import _r
from .._utils import ddplot_script, match_arg, race_colors, race_player_options, race_prepare
from .._widget import Widget
from ._race import any_finite, chr_vec, paste_key, single_unnamed

_TIME_LABEL_DEFAULT = {"size": None, "prefix": "", "suffix": "", "xOffset": 0, "yOffset": 0}


def bar_chart_race(
    data,
    x,
    y,
    time,
    ease="Linear",
    frame_dur=0,
    transition_dur=1000,
    color_category=None,
    sort="descending",
    padding_width=0.2,
    x_font_size=10,
    y_font_size=12,
    x_ticks=None,
    x_title=None,
    x_title_font_size=12,
    y_title=None,
    y_title_font_size=12,
    title=None,
    title_font_size=20,
    stroke=None,
    stroke_width=None,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    panel_col=None,
    x_grid_line_col=None,
    opacity=1,
    time_label=True,
    time_label_opts=None,
    width=None,
    height=None,
    top_n=10,
    group=None,
    fill=None,
    highlight=None,
    labels=True,
    name_position=("left", "inside"),
    total=False,
    rank_flash=True,
    agg=("sum", "mean", "max", "min", "last"),
    corner_radius=3,
    controls=True,
    autoplay=True,
    loop=False,
    start_frame="first",
    time_format=None,
    subtitle=None,
    subtitle_font_size=13,
    value_format=None,
    value_prefix="",
    value_suffix="",
    tooltip=True,
    axis_col="#333333",
) -> Widget:
    """Create an animated, interactive bar chart race.

    Ranks items (countries, products, teams...) by a value and animates the
    ranking through time: the bars glide past each other when they overtake,
    new items slide up from below the cut and leaving ones sink and fade, the
    value labels count smoothly, the axis follows the leader and a big period
    label sits in the corner. A player at the bottom plays, pauses and scrubs
    the animation.

    The data is long: one row per item and period, with the item names in
    ``y``, the values in ``x`` and the periods in ``time`` (numbers such as
    years, dates, or a categorical or string column whose categories give the
    order). Gaps inside an item are interpolated; items missing before their
    first or after their last period enter and leave the race.

    Parameters
    ----------
    data
        The data frame containing the variables to consider (one row per item
        and period).
    x
        The name of the numeric column giving the length of the bars.
    y
        The name of the column giving the items (one bar per value).
    time
        The name of the column giving the periods: numeric (e.g. years), dates,
        date-times, or a categorical or string column (categories, or the
        sorted values, give the order).
    ease
        The easing used within each period, a d3-ease name such as ``"Linear"``
        (default, a steady race), ``"CubicInOut"`` (slows down on every period)
        or ``"BackInOut"`` (a little bounce). See
        <https://github.com/d3/d3-ease>.
    frame_dur
        The time, in milliseconds, the race pauses on each period before moving
        to the next one. Defaults to 0 (no pause). Each period lasts
        ``frame_dur + transition_dur`` milliseconds at 1x speed: the bars rest
        for ``frame_dur``, then move for ``transition_dur``.
    transition_dur
        The time, in milliseconds, spent moving from one period to the next.
        Defaults to 1000.
    color_category
        Optional. The name of a D3 categorical colour scheme (e.g.
        ``"Accent"``, ``"Tableau10"``, ``"Set2"``), see
        <https://github.com/d3/d3-scale-chromatic#categorical>. When ``None``
        (default), the ddplot palette is used. ``fill`` takes precedence.
    sort
        How the bars are ranked: ``"descending"`` (default, the largest value
        on top), ``"ascending"`` (the smallest value on top) or ``"none"`` (the
        bars keep the order of the data, or of the categories of ``y``, and
        only the first ``top_n`` items are shown).
    padding_width
        The space between bars, as a share of the row height, from 0 to 0.99.
        Defaults to 0.2.
    x_font_size
        The font size of the value axis labels. Defaults to 10.
    y_font_size
        The font size of the item names (shrunk when the bars are thin).
        Defaults to 12.
    x_ticks
        Optional. The approximate number of value axis ticks.
    x_title
        Optional. The title of the value axis, drawn above it. It is also used
        as the name of the value in the tooltip.
    x_title_font_size
        The font size of the value axis title. Defaults to 12.
    y_title
        Optional. The title of the item names, drawn above them.
    y_title_font_size
        The font size of the item axis title. Defaults to 12.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    stroke
        Optional. The stroke colour of the bars.
    stroke_width
        Optional. The stroke width of the bars (1 when only ``stroke`` is
        given).
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background colour of the SVG. Defaults to "white".
    panel_col
        Optional. The background colour of the panel behind the bars (none by
        default).
    x_grid_line_col
        The colour of the vertical grid lines. When ``None`` (default), a light
        grey, or white when ``panel_col`` is given. Use ``None`` to hide them.
    opacity
        The opacity of the bars (from 0 to 1). Defaults to 1.
    time_label
        Boolean. Show the big period label in the bottom right corner. Defaults
        to ``True``.
    time_label_opts
        A list of options for the period label: ``size`` (font size in pixels,
        chosen from the chart size when ``None``), ``prefix`` and ``suffix``
        (text around the period), ``xOffset`` and ``yOffset`` (shifts to the
        left and upwards, as a share of the width and height of the label, from
        the bottom right corner of the panel; both default to 0). Missing
        entries keep their defaults.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    top_n
        The number of bars shown. Defaults to 10 (or the number of items, when
        there are fewer).
    group
        Optional. The name of a column grouping the items (e.g. the continent
        of each country). The bars are coloured by group, with a clickable
        legend.
    fill
        Optional. The colours of the bars: a single colour, a list (recycled
        over the items, or the groups with ``group``), or a dict mapping items
        (or groups) to colours, the others taking the palette.
    highlight
        Optional. A list of items followed from the start (the other bars are
        dimmed, see Interactions).
    labels
        Boolean. Show the value at the end of each bar, counting smoothly
        between periods. Defaults to ``True``.
    name_position
        Where the item names go: ``"left"`` (default, in a column left of the
        bars) or ``"inside"`` (inside the end of the bar, or just after it when
        the bar is too short).
    total
        Show the total of all the items under the period label, and the share
        of the total in the tooltip: ``False`` (default), ``True`` or a label
        such as ``"World"``. Only meaningful for values that add up.
    rank_flash
        Boolean. Flash a small arrow next to a bar that overtakes another one.
        Defaults to ``True``.
    agg
        How rows with the same item and period are combined: ``"sum"``
        (default), ``"mean"``, ``"max"``, ``"min"`` or ``"last"``.
    corner_radius
        The radius of the rounded bar ends, in pixels. Defaults to 3; use 0 for
        square bars.
    controls
        Boolean. Show the player (play / pause, timeline, speed, loop) and the
        ranking length buttons. Defaults to ``True``.
    autoplay
        Boolean. Start playing when the chart scrolls into view. Defaults to
        ``True``.
    loop
        Boolean. Start again at the end. Defaults to ``False``; it can be
        toggled from the player.
    start_frame
        The period shown first: ``"first"`` (default), ``"last"`` or a period
        number.
    time_format
        Optional. A d3-time-format string for date periods, e.g. ``"%b %Y"``.
        Chosen from the spacing of the dates when ``None``.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"``, ``".1f"``
        or ``".3~s"``.
    value_prefix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        years"``.
    value_suffix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        years"``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    axis_col
        The colour of the axes, labels and titles. Defaults to "#333333".

    Returns
    -------
    ddplot.Widget
        An animated, interactive SVG bar chart race (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - The player at the bottom plays and pauses the race
    (also with the space bar), the timeline can be dragged or clicked, the
    arrow keys step one period, Home and End jump to the start and the end. The
    speed button cycles from 0.5x to 4x, the loop button repeats the race.

    - Hover a bar to see its value, its rank, its change over the last period
      and (with ``total``) its share of the total. The tooltip keeps updating
      while the race plays.
    - Click a bar to follow it: it stays highlighted, the others are dimmed,
      and when it falls out of the top ``top_n`` it is still shown under the
      cut with its rank. Click it again, or press Escape, to stop following.
      ``highlight`` follows items from the start.
    - With ``group``, click a legend entry to hide or show a group (the ranks
      are recomputed without it), double-click it to isolate it, hover it to
      highlight its bars.
    - When there are more items than ``top_n``, the buttons at the top right
      switch between the top ``top_n`` and a longer ranking.
    - A small green arrow flashes next to a bar that overtakes another
      (``rank_flash``).
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    if not isinstance(x, str) or not _r.has_col(df, x) or not isinstance(y, str) or not _r.has_col(df, y):
        raise ValueError("Please check that x and y belong to the specified data frame")
    if not isinstance(time, str) or not _r.has_col(df, time):
        raise ValueError("'time' must be the name of a column of 'data'")
    if not _r.is_numeric(_r.col(df, x)):
        raise ValueError("'" + x + "' (x) must be a numeric column")
    if not isinstance(sort, str) or sort not in ("none", "ascending", "descending"):
        raise ValueError("\n    the sort parameter can only take the following values:\n"
                         "    'none', 'ascending' or 'descending'\n       ")
    if not isinstance(font, str) or ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if not isinstance(ease, str):
        raise ValueError("'ease' must be the name of a d3 easing, e.g. \"Linear\" or \"CubicInOut\"")

    def num1(v, nm, lo=-math.inf):
        if not _r.is_finite(v) or v < lo:
            raise ValueError("'" + nm + "' must be a number" + ("" if lo == -math.inf else " >= " + _r.r_str(lo)))

    num1(frame_dur, "frame_dur", 0)
    num1(transition_dur, "transition_dur", 0)
    if frame_dur + transition_dur <= 0:
        raise ValueError("'frame_dur' + 'transition_dur' must be positive")
    if not _r.is_finite(top_n) or top_n < 1:
        raise ValueError("'top_n' must be a whole number >= 1")
    if not _r.is_number(padding_width) or padding_width < 0 or padding_width > 0.99:
        raise ValueError("'padding_width' must be a number between 0 and 0.99")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a number between 0 and 1")
    num1(corner_radius, "corner_radius", 0)
    for nm, v in (("x_font_size", x_font_size), ("y_font_size", y_font_size),
                  ("x_title_font_size", x_title_font_size), ("y_title_font_size", y_title_font_size),
                  ("title_font_size", title_font_size), ("subtitle_font_size", subtitle_font_size)):
        num1(v, nm, 1)
    if x_ticks is not None:
        num1(x_ticks, "x_ticks", 1)
    if stroke_width is not None:
        num1(stroke_width, "stroke_width", 0)
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, e.g. \"Accent\"")
    if not (_r.is_bool(total) or isinstance(total, str)):
        raise ValueError("'total' must be TRUE, FALSE or a label")
    name_position = match_arg(name_position, ["left", "inside"], "name_position")
    agg = match_arg(agg, ["sum", "mean", "max", "min", "last"], "agg")
    if time_label_opts is None:
        time_label_opts = dict(_TIME_LABEL_DEFAULT)
    if not isinstance(time_label_opts, dict):
        raise ValueError("'time_label_opts' must be a list")
    opts = dict(_TIME_LABEL_DEFAULT)
    for k, v in time_label_opts.items():  # utils::modifyList(): NULL removes
        if v is None:
            opts.pop(k, None)
        else:
            opts[k] = v
    race = race_prepare(df, id=y, time=time, values=[x], group=group, agg=agg)
    if not any_finite(race["series"][x]):
        raise ValueError("'" + x + "' has no finite value")
    race["series"] = {"v": race["series"][x]}
    xv = _r.as_numeric(_r.col(df, x))
    xv = xv[np.isfinite(xv)]
    items = race["items"]
    groups = None if group is None else _r.unique(race["groups"])
    if group is not None and _r.is_factor(_r.col(df, group)):
        lv = _r.all_levels(_r.col(df, group))
        groups = [g for g in lv if g in groups] + [g for g in groups if g not in lv]
    keys = items if group is None else groups
    use_fill = fill is not None and not (single_unnamed(fill) and group is not None)
    colors = race_colors(keys, fill if use_fill else None) if (fill is not None or color_category is None) else None
    player = race_player_options(frame_dur + transition_dur, ease, autoplay, loop, controls,
                                 start_frame, time_format)
    player["stateKey"] = paste_key("barrace", y, time, x, "" if group is None else group)
    if x_grid_line_col is None:
        x_grid_line_col = "#e9e9e9" if panel_col is None else "white"

    return Widget(
        data=None,
        scripts=ddplot_script(["racekit.js", "barchartrace.js"]),
        width=width,
        height=height,
        name="bar_chart_race",
        options={
            "race": race,
            "player": player,
            "stateKey": player["stateKey"],
            "groupKeys": groups,
            "colors": colors,
            "colorCategory": color_category,
            "groupName": group,
            "valName": x if x_title is None else x_title,
            "intValues": bool(np.all(np.abs(xv - np.round(xv)) < 1e-9)),
            "hold": frame_dur / (frame_dur + transition_dur),
            "transitionDur": transition_dur,
            "ease": ease,
            "sort": sort,
            "topN": int(round(top_n)),
            "paddingWidth": padding_width,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "xticks": x_ticks,
            "xtitle": x_title,
            "xtitleFontSize": x_title_font_size,
            "ytitle": y_title,
            "ytitleFontSize": y_title_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "subtitle": subtitle,
            "subtitleFontSize": subtitle_font_size,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "font": font,
            "bgcol": bg_col,
            "panelcol": panel_col,
            "gridCol": None if x_grid_line_col is None or _r.is_na(x_grid_line_col) else x_grid_line_col,
            "opacity": opacity,
            "timeLabel": _r.is_true(time_label),
            "timeLabelOpts": opts,
            "highlight": chr_vec(highlight),
            "labels": _r.is_true(labels),
            "namePosition": name_position,
            "total": "Total" if _r.is_true(total) else (total if isinstance(total, str) else None),
            "rankFlash": _r.is_true(rank_flash),
            "cornerRadius": corner_radius,
            "controls": _r.is_true(controls),
            "tooltip": _r.is_true(tooltip),
            "valueFormat": value_format,
            "valuePrefix": value_prefix,
            "valueSuffix": value_suffix,
            "axisCol": axis_col,
        },
    )
