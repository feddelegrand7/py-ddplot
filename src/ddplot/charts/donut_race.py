from __future__ import annotations

import math
import warnings

import numpy as np

from .. import _r
from .._utils import ddplot_script, match_arg, race_colors, race_player_options, race_prepare
from .._widget import Widget
from ._race import chr_vec, is_chr_or_factor, paste_key


def donut_race(
    data,
    label,
    value,
    time,
    inner_radius=0.6,
    sort=("value", "fixed"),
    max_slices=None,
    other_label="Other",
    table=True,
    table_rows=None,
    labels=True,
    center_label="Total",
    fill=None,
    color_category=None,
    highlight=None,
    agg=("sum", "mean", "max", "min", "last"),
    fill_gaps=True,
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
    """Create an animated donut race (a share race through time)

    Shows how a total is shared between items (browsers, energy sources,
    continents...) and how the shares change through time. A donut (or a pie)
    whose slices grow, shrink and smoothly slide past each other when the
    ranking changes is paired with a live league table: its rows slide to their
    new position and show the rank, a share bar, the share, the value and a
    green or red arrow when the item gained or lost places since the previous
    period. The centre of the donut shows the period and a total that counts
    smoothly. A player at the bottom plays, pauses and scrubs the animation.

    The data is long: one row per item and period, with the item names in
    ``label``, the values in ``value`` and the periods in ``time`` (numbers
    such as years, dates, or a categorical or string column whose categories
    give the order). Rows with the same item and period are combined with
    ``agg``. Gaps inside an item are interpolated; items missing before their
    first or after their last period grow in from zero and fade out. With
    ``max_slices``, the smallest items of each period are grouped into an
    "Other" slice: items flow into it and out of it smoothly when they cross
    the cut, and the table still ranks every item.

    Parameters
    ----------
    data
        The data frame containing the variables to consider (one row per item
        and period).
    label
        The name of the column giving the items (one slice per value).
    value
        The name of the numeric column giving the size of the slices. Negative,
        zero and missing values are left out (the item fades out).
    time
        The name of the column giving the periods: numeric (e.g. years), dates,
        date-times, or a categorical or string column (in the order of its
        categories, or alphabetical).
    inner_radius
        The inner radius of the donut, as a fraction of the outer radius (from
        0 to 0.9). Defaults to 0.6; 0 draws a pie.
    sort
        The order of the slices, clockwise from the top: ``"value"`` (default,
        the ranking of each period, largest first; the slices slide past each
        other when the ranking changes) or ``"fixed"`` (the order of the data,
        or of the categories, so that each slice stays in place and only grows
        or shrinks). The table is always ranked.
    max_slices
        Optional. The maximum number of slices: in each period, the smallest
        items are grouped into an "Other" slice so that at most ``max_slices``
        slices are drawn.
    other_label
        The label of the grouped slice. Defaults to "Other".
    table
        Boolean. Show the league table next to the donut (or under it when the
        chart is narrow). Defaults to ``True``.
    table_rows
        Optional. The maximum number of rows of the table. Defaults to as many
        as fit.
    labels
        Boolean. Write the share on the slices that are large enough. Defaults
        to ``True``.
    center_label
        The caption under the total in the centre of the donut. Defaults to
        "Total"; ``False`` hides the total.
    fill
        Optional. The colours of the items: a single colour, one colour per
        item (in order of appearance, recycled), or a dict mapping colours to
        items (the palette is used for the others). By default, the first
        colours of the palette go to the largest items.
    color_category
        Optional. The name of a D3 categorical colour scheme, such as
        "Tableau10" or "Set2", used when ``fill`` is not given. Defaults to the
        ddplot palette.
    highlight
        Optional. A list of items pinned from the start.
    agg
        How rows with the same item and period are combined: ``"sum"``
        (default), ``"mean"``, ``"max"``, ``"min"`` or ``"last"``.
    fill_gaps
        Boolean. Interpolate the missing values of an item between two periods
        where it is known. Defaults to ``True``.
    frame_dur
        The duration of one period of the animation, in milliseconds. Defaults
        to 900.
    ease
        The easing used inside each period, the name of a D3 easing function
        without the "ease" prefix, such as "Linear" or "CubicInOut" (default),
        see <https://github.com/d3/d3-ease>.
    autoplay
        Boolean. Start playing when the chart scrolls into view. Defaults to
        ``True``.
    loop
        Boolean. Start again at the end. Defaults to ``False`` (it can be
        switched in the player).
    controls
        Boolean. Show the player (play button, timeline, speed and loop
        buttons). Defaults to ``True``.
    start_frame
        Where the animation starts: ``"first"`` (default), ``"last"`` or a
        period number (1 for the first).
    time_format
        Optional. A D3 time format for date periods, such as ``"%b %Y"``.
        Defaults to a format chosen from the spacing of the periods.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 20.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    font
        The font family of the chart. Defaults to "Verdana, Geneva, Tahoma,
        sans-serif".
    bg_col
        The background colour. Defaults to "white".
    axis_col
        The colour of the texts. Defaults to "#333333".
    value_format
        Optional. A D3 format string for the values, such as ``",.0f"`` or
        ``".2s"``.
    value_prefix
        Optional. Text added before and after the values, such as ``"$"`` or
        ``" TWh"``.
    value_suffix
        Optional. Text added before and after the values, such as ``"$"`` or
        ``" TWh"``.
    tooltip
        Boolean. Show a tooltip when hovering the slices and the rows. Defaults
        to ``True``.
    width
        Optional. The width of the chart.
    height
        Optional. The height of the chart.

    Returns
    -------
    ddplot.Widget
        An interactive, animated SVG donut race (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - The player at the bottom plays and pauses the race
    (also with the space bar), the timeline can be dragged or clicked, the
    arrow keys step one period, Home and End jump to the start and the end. The
    speed button cycles from 0.5x to 4x, the loop button repeats the race.

    - Hover a slice or a table row: both are highlighted (the slice pulls out,
      the row is emphasised, the centre shows the share of the item) and a
      tooltip gives the value, the share, the rank and the change since the
      previous period. The tooltip keeps updating while the race plays.
      Hovering the "Other" slice lists the items it contains.
    - Click a slice or a row to pin it (it stays pulled out and highlighted in
      the table, the other slices are dimmed), click it again to unpin it, or
      click the background to unpin every item. ``highlight`` pins items from
      the start.
    - Alt-click (or shift-click) a row or a slice, or click the small cross at
      the end of a hovered row, to hide an item: the shares and the ranks are
      recomputed without it, and the slices close the gap smoothly. The "Show
      all" button at the top right brings the hidden items back.
    - The buttons at the top right switch the order of the slices between the
      ranking (largest first) and the fixed order of the data.
    """
    sort = match_arg(sort, ["value", "fixed"], "sort")
    agg = match_arg(agg, ["sum", "mean", "max", "min", "last"], "agg")
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for k, nm in (("label", label), ("value", value), ("time", time)):
        if not isinstance(nm, str) or not _r.has_col(df, nm):
            raise ValueError("'" + k + "' must be the name of a column of 'data'")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("'" + value + "' must be a numeric column")
    if not _r.is_finite(inner_radius) or inner_radius < 0 or inner_radius > 0.9:
        raise ValueError("'inner_radius' must be a number between 0 and 0.9")
    if max_slices is not None and (not _r.is_finite(max_slices) or max_slices < 2):
        raise ValueError("'max_slices' must be a single number, 2 or more")
    if table_rows is not None and (not _r.is_finite(table_rows) or table_rows < 1):
        raise ValueError("'table_rows' must be a single number, 1 or more")
    if not isinstance(other_label, str):
        raise ValueError("'other_label' must be a single string")
    if _r.is_false(center_label):
        center_label = ""
    if center_label is None:
        center_label = "Total"
    if not isinstance(center_label, str):
        raise ValueError("'center_label' must be a single string or FALSE")
    for k, v in (("table", table), ("labels", labels), ("fill_gaps", fill_gaps), ("autoplay", autoplay),
                 ("loop", loop), ("controls", controls), ("tooltip", tooltip)):
        if not _r.is_bool(v):
            raise ValueError("'" + k + "' must be TRUE or FALSE")
    if not isinstance(font, str):
        raise ValueError("'font' must be a single string")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, such as \"Tableau10\"")
    if highlight is not None and not is_chr_or_factor(highlight):
        raise ValueError("'highlight' must be a character vector of items")
    if ease is not None and not isinstance(ease, str):
        raise ValueError("'ease' must be the name of a D3 easing function, such as \"CubicInOut\"")
    vv = _r.as_numeric(_r.col(df, value))
    fin = np.isfinite(vv)
    if not np.any(fin & (np.nan_to_num(vv) > 0)):
        raise ValueError("there is no positive value to plot")
    neg = fin & (np.nan_to_num(vv) < 0)
    if neg.any():
        warnings.warn("negative values cannot be drawn in a donut chart and were left out")
        df = df.copy()
        df[value] = np.where(neg, np.nan, vv)
    race = race_prepare(df, id=label, time=time, values=[value], agg=agg, fill_gaps=fill_gaps)
    if not race["items"]:
        raise ValueError("there is no item to plot")
    race["series"] = {"v": race["series"][value]}
    # the first colours go to the largest items (by their total over the periods)
    size = [_r.fsum(v for v in row if v is not None and math.isfinite(v)) for row in race["series"]["v"]]
    size_order = _r.order([-s for s in size], list(range(len(size))))
    size_rank = [0] * len(size)
    for rank, i in enumerate(size_order):
        size_rank[i] = rank
    items = race["items"]
    cols = None
    if fill is None and color_category is None:
        base = race_colors([items[i] for i in size_order])
        cols = [base[r] for r in size_rank]
    elif fill is not None:
        if isinstance(fill, dict):
            base = race_colors([items[i] for i in size_order])
            cols = [base[r] for r in size_rank]
            m = {str(k): v for k, v in fill.items()}
            cols = [str(m[it]) if m.get(it) is not None else c for it, c in zip(items, cols)]
        else:
            cols = race_colors(items, fill)
    player = race_player_options(frame_dur, ease, autoplay, loop, controls, start_frame, time_format)
    player["stateKey"] = paste_key("donutrace", label, value, time, agg, "" if max_slices is None else max_slices)

    return Widget(
        data=None,
        scripts=ddplot_script(["racekit.js", "donutrace.js"]),
        width=width,
        height=height,
        name="donut_race",
        options={
            "race": race,
            "player": player,
            "colors": cols,
            "colorCategory": color_category,
            "sizeOrder": size_rank,
            "valueName": value,
            "innerRadius": inner_radius,
            "sort": sort,
            "maxSlices": None if max_slices is None else math.floor(max_slices),
            "otherLabel": other_label,
            "table": _r.is_true(table),
            "tableRows": None if table_rows is None else math.floor(table_rows),
            "labels": _r.is_true(labels),
            "centerLabel": center_label,
            "highlight": chr_vec(highlight),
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
