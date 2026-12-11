from __future__ import annotations

import warnings

from .. import _r
from .._utils import ddplot_script, match_arg, race_colors, race_player_options, race_prepare
from .._widget import Widget
from ._race import chr_vec, is_chr_or_factor, paste_key


def radial_bar_race(
    data,
    label,
    value,
    time,
    group=None,
    top_n=12,
    layout=("spokes", "rings"),
    inner_radius=0.25,
    scale=("linear", "area"),
    max=None,
    agg=("sum", "mean", "max", "min", "last"),
    fill_gaps=True,
    fill=None,
    color_category=None,
    highlight=None,
    center_value=("total", "average", "none"),
    legend=None,
    layout_buttons=True,
    frame_dur=900,
    ease="CubicInOut",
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
    value_format=None,
    value_prefix="",
    value_suffix="",
    tooltip=True,
    width=None,
    height=None,
) -> Widget:
    """Create an animated radial bar chart race

    A circular bar chart race: at every period, the top ``top_n`` items are
    drawn around a central circle, sorted by value clockwise from the top, and
    they glide to their new place when their rank changes. Two layouts are
    available: ``"spokes"``, where each item is a bar radiating from the inner
    circle (its length is the value), and ``"rings"``, where each item is a
    concentric arc (the outermost ring is the leader, the length of the arc is
    the value). The centre shows the period and the total of the items on show.
    The values are interpolated between periods, so playing and scrubbing are
    smooth; items entering or leaving the top slide in from, or out to, the gap
    at the top of the circle.

    Parameters
    ----------
    data
        A data frame in long format: one row per item and period.
    label
        The name of the column identifying the items (one bar per value).
    value
        The name of the numeric column to race. Negative values are drawn as
        zero.
    time
        The name of the column giving the period: numbers (e.g. years), dates
        (dates or date-times), or a string or categorical column (in order of
        the categories, or sorted).
    group
        Optional. The name of a column grouping the items (e.g. a continent):
        the bars are then coloured by group, with a clickable legend.
    top_n
        The number of items on show at every period. Defaults to 12.
    layout
        The initial layout: ``"spokes"`` (default, bars radiating from the
        centre) or ``"rings"`` (concentric arcs, best with ``top_n`` up to
        about 12). It can be changed from the chart.
    inner_radius
        The radius of the central circle: a number below 1 is a fraction of the
        radius of the chart, a larger number is a radius in pixels. Defaults to
        0.25.
    scale
        How the values are mapped to the length of the spokes: ``"linear"``
        (default, the length from the inner circle is proportional to the
        value) or ``"area"`` (the area of each spoke is proportional to the
        value).
    max
        Optional. A fixed maximum value for the scale (e.g. 100 for
        percentages). By default the scale follows the leader of each period,
        smoothly.
    agg
        How rows with the same item and period are combined: ``"sum"``
        (default), ``"mean"``, ``"max"``, ``"min"`` or ``"last"``.
    fill_gaps
        Boolean. Interpolate the values of an item between the periods where it
        is known. Defaults to ``True``.
    fill
        Optional. The colours: a single colour, a list of colours (recycled),
        or a dict mapping colours to items (or to groups, with ``group``).
        Defaults to the ddplot palette.
    color_category
        Optional. The name of a D3 categorical colour scheme, such as
        "Tableau10", "Set2" or "Paired", used when ``fill`` is not given.
    highlight
        Optional. A list of items to pin from the start.
    center_value
        What the centre shows under the period: ``"total"`` (default, the total
        of the items on show), ``"average"`` (their average, better for rates
        such as a life expectancy) or ``"none"``.
    legend
        Boolean. Show the legend of the groups. When ``None`` (default), it is
        shown when ``group`` is used.
    layout_buttons
        Boolean. Show the Spokes / Rings buttons. Defaults to ``True``.
    frame_dur
        The duration of one period, in milliseconds. Defaults to 900.
    ease
        The easing used within a period, the name of a D3 easing function
        without the "ease" prefix, e.g. ``"CubicInOut"`` (default),
        ``"Linear"`` or ``"QuadInOut"``.
    autoplay
        Boolean. Start playing when the chart scrolls into view. Defaults to
        ``True``.
    loop
        Boolean. Start again at the end. Defaults to ``False``; it can be
        toggled from the player.
    controls
        Boolean. Show the player (play / pause, timeline, speed, loop).
        Defaults to ``True``.
    start_frame
        The period shown first: ``"first"`` (default), ``"last"`` or a period
        number (1 for the first).
    time_format
        Optional. A d3-time-format string for date periods, e.g. ``"%b %Y"``.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 20.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    axis_col
        The colour of the texts, grid and controls. Defaults to "#333333".
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"``, ``".1f"``
        or ``"~s"``.
    value_prefix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        km"``.
    value_suffix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        km"``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    width
        Optional. The width of the chart.
    height
        Optional. The height of the chart.

    Returns
    -------
    ddplot.Widget
        An animated radial bar chart race (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - The player at the bottom plays and pauses the race
    (also with the space bar), the timeline can be dragged or clicked, the
    arrow keys step one period, Home and End jump to the first and last
    periods. The speed (0.5x to 4x) and loop buttons sit on the right.

    - The Spokes / Rings buttons at the top right morph the chart from one
      layout to the other, even while it plays.
    - Hover a bar to highlight it and see a live tooltip with its value, its
      rank, its change since the previous period and its share of the total;
      the centre then shows the hovered item.
    - Click a bar to pin it (click again to unpin): pinned items stay
      highlighted and the centre follows the last pinned item, even when it
      drops out of the top. ``highlight`` pins items from the start.
    - Small arrows next to the labels show the items that just moved up or
      down.
    - With ``group``, click a legend entry to hide or show a group,
      double-click it to keep only that group; hovering an entry highlights its
      items. The ranks are computed without the hidden groups.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for k, nm in (("label", label), ("time", time), ("value", value)):
        if not isinstance(nm, str) or not _r.has_col(df, nm):
            raise ValueError("'" + k + "' must be the name of a column of 'data'")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("'" + value + "' must be a numeric column")
    layout = match_arg(layout, ["spokes", "rings"], "layout")
    scale = match_arg(scale, ["linear", "area"], "scale")
    agg = match_arg(agg, ["sum", "mean", "max", "min", "last"], "agg")
    center_value = match_arg(center_value, ["total", "average", "none"], "center_value")
    if not _r.is_finite(top_n) or top_n < 1:
        raise ValueError("'top_n' must be a positive whole number")
    top_n = int(round(top_n))
    if not _r.is_finite(inner_radius) or inner_radius < 0 or 0.9 <= inner_radius < 1:
        raise ValueError("'inner_radius' must be a fraction below 0.9 or a radius in pixels")
    if max is not None and (not _r.is_finite(max) or max <= 0):
        raise ValueError("'max' must be a positive number")
    if not isinstance(font, str) or ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, such as \"Tableau10\"")
    if highlight is not None and not is_chr_or_factor(highlight):
        raise ValueError("'highlight' must be a character vector of items")
    for k, v in (("title_font_size", title_font_size), ("subtitle_font_size", subtitle_font_size)):
        if not _r.is_number(v) or not v > 0:
            raise ValueError("'" + k + "' must be a positive number")
    race = race_prepare(df, id=label, time=time, values=[value], group=group, agg=agg,
                        fill_gaps=_r.is_true(fill_gaps))
    race["series"] = {"value": race["series"][value]}
    if any(v is not None and v < 0 for row in race["series"]["value"] for v in row):
        warnings.warn("negative values are drawn as zero")
    player = race_player_options(frame_dur, ease, autoplay, loop, controls, start_frame, time_format)
    player["stateKey"] = paste_key("radialbarrace", label, time, value, "" if group is None else group, agg)
    keys = race["items"] if group is None else _r.unique(race["groups"])
    colors = race_colors(keys, fill) if (fill is not None or color_category is None) else None
    if legend is None:
        legend = group is not None

    return Widget(
        data=None,
        scripts=ddplot_script(["racekit.js", "radialbarrace.js"]),
        width=width,
        height=height,
        name="radial_bar_race",
        options={
            "race": race,
            "player": player,
            "groupKeys": None if group is None else keys,
            "colors": colors,
            "colorCategory": color_category,
            "labelName": label,
            "valueName": value,
            "groupName": group,
            "topN": top_n,
            "layout": layout,
            "innerRadius": inner_radius,
            "scale": scale,
            "max": max,
            "highlight": chr_vec(highlight),
            "centerValue": center_value,
            "legend": _r.is_true(legend) and group is not None,
            "layoutButtons": _r.is_true(layout_buttons),
            "title": title,
            "titleFontSize": title_font_size,
            "subtitle": subtitle,
            "subtitleFontSize": subtitle_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
            "valueFormat": value_format,
            "valuePrefix": value_prefix,
            "valueSuffix": value_suffix,
            "tooltip": _r.is_true(tooltip),
        },
    )
