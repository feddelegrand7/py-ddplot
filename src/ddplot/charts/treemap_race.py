from __future__ import annotations

import math
import warnings

import numpy as np

from .. import _r, _stats
from .._utils import ddplot_script, match_arg, race_colors, race_player_options, race_prepare
from .._widget import Widget
from ._race import chr_vec, paste_key, single_unnamed


def treemap_race(
    data,
    label,
    value,
    time,
    group=None,
    tile=("resquarify", "squarify", "binary", "slice", "dice", "sliceDice"),
    fill=None,
    color_category=None,
    color_by=("group", "growth"),
    highlight=None,
    labels=True,
    label_mode=("value", "share", "growth"),
    padding=2,
    max_label_size=26,
    legend=None,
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
    """Create an animated, interactive treemap race.

    Draws one tile per item (countries, products, companies...) with an area
    proportional to its value, and animates the treemap through time: the tiles
    grow, shrink and reflow smoothly as the values change, items that enter
    fade and grow in from nothing, and leaving ones shrink away. Think "share
    of the world population" or "market capitalisation" through the years. A
    player at the bottom plays, pauses and scrubs the animation and a big
    period label sits in the top right corner.

    The data is long: one row per item and period, with the item names in
    ``label``, the values in ``value`` and the periods in ``time`` (numbers
    such as years, dates, or a categorical or string column whose categories
    give the order). Gaps inside an item are interpolated; items missing before
    their first or after their last period enter and leave the treemap. With
    ``group``, the treemap has two levels (e.g. continent and country): each
    group gets a frame and a header with its total, and its tiles are drawn in
    shades of the group colour.

    With the default ``tile = "resquarify"``, the layout keeps the same rows of
    tiles while the values change, so the tiles glide instead of jumping. When
    a row gets too stretched, the treemap is re-squarified, with a short morph
    from the old layout to the new one.

    Parameters
    ----------
    data
        The data frame containing the variables to consider (one row per item
        and period).
    label
        The name of the column giving the items (one tile per value).
    value
        The name of the numeric column giving the area of the tiles. Negative
        values cannot be drawn and are treated as missing.
    time
        The name of the column giving the periods: numeric (e.g. years), dates,
        date-times, or a categorical or string column (categories, or the
        sorted values, give the order).
    group
        Optional. The name of a column grouping the items (e.g. the continent
        of each country). The treemap then has two levels: each group gets a
        frame, a header and a colour, and the legend can hide groups.
    tile
        The tiling algorithm: ``"resquarify"`` (default, squarified tiles that
        keep their place while the values change), ``"squarify"`` (the best
        squarified layout of every period, morphed from one period to the
        next), ``"binary"`` (the same with a balanced binary split),
        ``"slice"`` (vertical strips), ``"dice"`` (horizontal strips) or
        ``"sliceDice"`` (strips alternating with the depth). The strips keep
        the order of the items by average value.
    fill
        Optional. The colours of the tiles. With ``group``, one colour per
        group (recycled, or a dict mapping colours to groups); the items are
        drawn in shades of their group colour. Without ``group``, one colour
        per item (recycled, or a dict mapping colours to items). Defaults to
        the ddplot palette, the largest groups or items getting the first
        colours.
    color_category
        Optional. The name of a D3 categorical colour scheme (e.g.
        ``"Tableau10"``, ``"Set2"``), see
        <https://github.com/d3/d3-scale-chromatic#categorical>, used when
        ``fill`` is not given.
    color_by
        How the tiles are coloured at first: ``"group"`` (default, the palette:
        by group, or by item without ``group``) or ``"growth"`` (a heat map of
        the growth since the previous period, red for shrinking items, green
        for growing ones). It can be changed from the chart when ``controls =
        True``.
    highlight
        Optional. A list of items pinned from the start (outlined, the other
        tiles dimmed).
    labels
        Boolean. Write the names and values in the tiles (labels that do not
        fit are hidden, their font size follows the tile size). Defaults to
        ``True``.
    label_mode
        What the labels show under the names at first: ``"value"`` (default),
        ``"share"`` (share of the total, or of the group when zoomed in) or
        ``"growth"`` (change since the previous period). It can be changed from
        the chart when ``controls = True``.
    padding
        The space between tiles, in pixels. Defaults to 2.
    max_label_size
        The largest font size of the tile labels, in pixels. Defaults to 26.
    legend
        Boolean. Show the legend of the groups. When ``None`` (default), it is
        shown when ``group`` is used.
    agg
        How rows with the same item and period are combined: ``"sum"``
        (default), ``"mean"``, ``"max"``, ``"min"`` or ``"last"``.
    fill_gaps
        Boolean. Interpolate the value of an item between the periods where it
        is known. Defaults to ``True``; when ``False``, the tile shrinks away
        during the missing periods.
    frame_dur
        The duration of one period, in milliseconds, at 1x speed. Defaults to
        900.
    ease
        The easing used within each period, a d3-ease name such as ``"Linear"``
        (a steady animation) or ``"CubicInOut"`` (default, slows down on every
        period). See <https://github.com/d3/d3-ease>.
    autoplay
        Boolean. Start playing when the chart scrolls into view. Defaults to
        ``True``.
    loop
        Boolean. Start again from the first period at the end. Defaults to
        ``False`` (it can be changed from the player).
    controls
        Boolean. Show the player at the bottom and the label and colour buttons
        at the top. Defaults to ``True``.
    start_frame
        The period shown first: ``"first"`` (default), ``"last"`` or a period
        number (1 for the first one).
    time_format
        Optional. A d3-time-format string used for dates, e.g. ``"%b %Y"``.
        Chosen from the spacing of the periods when ``None``.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    font
        The font family to consider for all the text. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background colour of the SVG. Defaults to "white".
    axis_col
        The colour of the titles, headers and controls. Defaults to "#333333".
    value_format
        Optional. A d3-format string for the values, e.g. ``",.0f"``, ``".1f"``
        or ``".3~s"``. Compact values ("1.23M") are used when ``None``.
    value_prefix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        t"``.
    value_suffix
        Optional. Text added before or after every value, e.g. ``"$"`` or ``"
        t"``.
    tooltip
        Boolean. Show a tooltip on hover. Defaults to ``True``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An animated SVG treemap (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - The player at the bottom plays and pauses the animation
    (also with the space bar), the timeline can be dragged or clicked, the
    arrow keys step one period, Home and End jump to the start and the end. The
    speed button cycles from 0.5x to 4x, the loop button repeats the animation.

    - Hover a tile to see its value, its share of the total and of its group,
      its rank and its change since the previous period. The tooltip keeps
      updating while the animation plays. Hover a group header to see the group
      total and its largest items.
    - Click a group header to zoom into the group: its treemap fills the chart
      and keeps playing. Click "All" in the header (or press Escape) to zoom
      out.
    - Click a tile to pin it: it gets an outline and the other tiles are
      dimmed. Click it again to unpin it. ``highlight`` pins items from the
      start.
    - The buttons at the top switch the tile labels between the value, the
      share of the total and the growth since the previous period, and the
      colours between the palette and a growth heat map (red for items that
      shrink, green for items that grow).
    - With ``group``, click a legend entry to hide or show a group (the treemap
      is recomputed without it), double-click it to isolate it, hover it to
      highlight its tiles.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for k, nm in (("label", label), ("value", value), ("time", time)):
        if not isinstance(nm, str) or not _r.has_col(df, nm):
            raise ValueError("'" + k + "' must be the name of a column of 'data'")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("'" + value + "' must be a numeric column")
    if group is not None and (not isinstance(group, str) or not _r.has_col(df, group)):
        raise ValueError("'group' must be the name of a column of 'data'")
    tile = match_arg(tile, ["resquarify", "squarify", "binary", "slice", "dice", "sliceDice"], "tile")
    color_by = match_arg(color_by, ["group", "growth"], "color_by")
    label_mode = match_arg(label_mode, ["value", "share", "growth"], "label_mode")
    agg = match_arg(agg, ["sum", "mean", "max", "min", "last"], "agg")
    if not isinstance(font, str) or ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if not _r.is_finite(padding) or padding < 0:
        raise ValueError("'padding' must be a non-negative number of pixels")
    if not _r.is_number(max_label_size) or not max_label_size >= 8:
        raise ValueError("'max_label_size' must be a number of pixels (8 or more)")
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, such as \"Tableau10\"")
    if highlight is not None and isinstance(highlight, dict):
        raise ValueError("'highlight' must be a character vector of items")
    if ease is not None and not isinstance(ease, str):
        raise ValueError("'ease' must be the name of a d3-ease function, such as \"CubicInOut\"")
    vv = _r.as_numeric(_r.col(df, value))
    neg = np.isfinite(vv) & (np.nan_to_num(vv) < 0)
    if neg.any():
        warnings.warn("negative values cannot be drawn in a treemap and were treated as missing")
        vv = np.where(neg, np.nan, vv)
    df = df.copy()
    df[value] = vv
    race = race_prepare(df, label, time, [value], group=group, agg=agg, fill_gaps=_r.is_true(fill_gaps))
    race["series"] = {"v": race["series"][value]}
    if not any(v is not None and math.isfinite(v) and v > 0 for row in race["series"]["v"] for v in row):
        raise ValueError("there is no positive value to plot")

    # ---- colours: the largest groups (or items) get the first colours ----
    mean_val = []
    for row in race["series"]["v"]:
        s = [v for v in row if v is not None and math.isfinite(v)]
        mean_val.append(_stats.mean(s) if s else 0)
    group_levels = group_colors = item_colors = None
    if group is not None:
        gv = _r.col(df, group)
        firsts = _r.unique(race["groups"])
        totals = {g: _r.fsum(m for m, gg in zip(mean_val, race["groups"]) if gg == g) for g in firsts}
        by_size = [firsts[i] for i in _r.order([totals[g] for g in firsts], decreasing=True)]
        if _r.is_factor(gv):
            group_levels = [g for g in _r.factor_levels(gv) if g in race["groups"]]
            if "(missing)" in race["groups"]:
                group_levels = group_levels + ["(missing)"]
        else:
            group_levels = by_size
        if fill is not None or color_category is None:
            cols = race_colors(by_size, None if single_unnamed(fill) else fill)
            pos = {g: i for i, g in enumerate(by_size)}
            group_colors = [cols[pos[g]] if g in pos else None for g in group_levels]
    elif fill is not None or color_category is None:
        by_size = _r.order([-m for m in mean_val])
        cols = race_colors([race["items"][i] for i in by_size], fill)
        item_colors = [""] * len(race["items"])
        for i, c in zip(by_size, cols):
            item_colors[i] = c
    if legend is None:
        legend = group is not None
    player = race_player_options(frame_dur, ease, autoplay, loop, controls, start_frame, time_format)
    player["stateKey"] = paste_key("treemaprace", label, value, time, group)

    return Widget(
        data=None,
        scripts=ddplot_script(["racekit.js", "treemaprace.js"]),
        width=width,
        height=height,
        name="treemap_race",
        options={
            "race": race,
            "player": player,
            "stateKey": paste_key("treemaprace", label, value, time, group, tile),
            "valueName": value,
            "groupName": group,
            "groupLevels": group_levels,
            "groupColors": group_colors,
            "itemColors": item_colors,
            "meanValues": mean_val,
            "colorCategory": color_category,
            "tile": tile,
            "colorBy": color_by,
            "highlight": chr_vec(highlight),
            "labels": _r.is_true(labels),
            "labelMode": label_mode,
            "padding": padding,
            "maxLabelSize": max_label_size,
            "legend": _r.is_true(legend) and group is not None,
            "controls": _r.is_true(controls),
            "tooltip": _r.is_true(tooltip),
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
        },
    )
