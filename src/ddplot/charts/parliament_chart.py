from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._r import MISSING
from .._utils import match_arg, play_flag, play_script, play_size, race_colors
from .._widget import Widget


def parliament_chart(
    data,
    categorical_column=MISSING,
    numerical_column=MISSING,
    seat_size=None,
    padding=None,
    max_rows=None,
    title=None,
    title_font_size=20,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    width=None,
    height=None,
    subtitle=None,
    subtitle_font_size=13,
    fill=None,
    color_category=None,
    previous=None,
    majority=True,
    coalition=None,
    coalition_builder=True,
    regroup=True,
    sort=("none", "descending", "ascending"),
    arc=180,
    inner_radius=0.4,
    seat_shape=("circle", "square"),
    center_label="seats",
    legend=True,
    tooltip=True,
    animate=True,
    axis_col="#333333",
) -> Widget:
    """Create an interactive parliament chart

    Draws the seats of an assembly as a hemicycle: one dot per seat, the
    parties forming wedges from left to right in the order of the data (or by
    size, see ``sort``). A dashed line marks the majority, and the centre shows
    the total number of seats. Rows with the same party are added up.

    The chart is also a coalition builder: click parties to put them together.
    Their seats gather on the left of the hemicycle, so the coalition has a
    majority when its seats cross the majority line, and a gauge under the
    hemicycle counts its seats.

    Parameters
    ----------
    data
        A data frame with one row per party (rows with the same party are added
        up).
    categorical_column
        The name of the column giving the parties.
    numerical_column
        The name of the column giving the number of seats (whole numbers; other
        numbers are rounded with a warning).
    seat_size
        Optional. The diameter of the seats in pixels. By default the seats are
        as large as the chart allows. When the seats do not fit, they are made
        smaller.
    padding
        Optional. The space between two seats, in pixels. By default a fifth of
        the space given to each seat.
    max_rows
        Optional. The number of rows of seats. By default the number of rows
        that gives the largest seats.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 20.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    width
        Optional. The width of the chart.
    height
        Optional. The height of the chart.
    subtitle
        Optional. A subtitle under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    fill
        Optional. The colours of the parties: one colour per party (recycled,
        in the order of the data), or a dict mapping colours to parties (for
        instance ``{"Greens": "#3ca951"}``); the other parties get the ddplot
        palette.
    color_category
        Optional. The name of a D3 categorical colour scheme, such as
        "Tableau10" or "Set2", used when ``fill`` is not given.
    previous
        Optional. The name of a column giving the seats of each party at the
        previous election: the gains and losses are then shown in the legend
        and the tooltips.
    majority
        The seats needed for a majority: ``True`` (default) for more than half
        of the seats, a number of seats, a share of the seats (a number below
        1, such as ``2/3``, rounded up), or ``False`` to draw no majority line.
    coalition
        Optional. A list of parties that form the coalition when the chart is
        first drawn.
    coalition_builder
        Boolean. Let the viewer build a coalition by clicking parties, with a
        gauge under the hemicycle. Defaults to ``True``.
    regroup
        Boolean. Move the seats of the coalition to the left of the hemicycle.
        Defaults to ``True``.
    sort
        The order of the parties from left to right: ``"none"`` (default, the
        order of the data or of the categories, as parties are usually ordered
        by political orientation), ``"descending"`` (largest first) or
        ``"ascending"``.
    arc
        The angle covered by the seats, in degrees, from 180 (default, a
        hemicycle) to 360 (a full ring).
    inner_radius
        The radius of the empty centre, as a fraction of the outer radius.
        Defaults to 0.4.
    seat_shape
        The shape of the seats: ``"circle"`` (default) or ``"square"``.
    center_label
        The text under the number of seats in the centre. Defaults to "seats";
        ``False`` leaves the centre empty.
    legend
        Boolean. Show the legend, with the seats and shares (on the right when
        there is room, otherwise below). Defaults to ``True``.
    tooltip
        Boolean. Show a tooltip when hovering the seats. Defaults to ``True``.
    animate
        Boolean. Fill the seats from left to right when the chart comes into
        view. Defaults to ``True``.
    axis_col
        The colour of the texts. Defaults to "#333333".

    Returns
    -------
    ddplot.Widget
        An interactive parliament chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover a seat or a legend entry to highlight the party
    and see its seats, its share, its rank and how far it is from a majority
    (and its gains or losses with ``previous``).

    - Click a seat or a legend entry (or press Enter on a focused legend entry)
      to add the party to the coalition, or to take it out. The coalition seats
      move to the left (see ``regroup``), the gauge shows whether they reach
      the majority, and "Clear" empties the coalition.
    """
    if not isinstance(font, str) or ";" in font:
        raise ValueError("Please remove the ';' character from your font argument.")
    df = _r.as_df(data)
    if df is None:
        raise ValueError("data must be a data.frame")
    df = df.reset_index(drop=True)

    def one_col(v):
        return isinstance(v, str)

    if categorical_column is MISSING or not one_col(categorical_column) or categorical_column not in list(df.columns):
        raise ValueError("the categorical column is not in your data.frame")
    if numerical_column is MISSING or not one_col(numerical_column) or numerical_column not in list(df.columns):
        raise ValueError("the numerical column is not in your data.frame")
    if previous is not None and (not one_col(previous) or previous not in list(df.columns)):
        raise ValueError("the 'previous' column is not in your data.frame")
    sort = match_arg(sort, ["none", "descending", "ascending"], "sort")
    seat_shape = match_arg(seat_shape, ["circle", "square"], "seat_shape")

    def num1(v, name, lo=-math.inf, hi=math.inf):
        if v is None:
            return None
        if not _r.is_number(v) or _r.is_na(v) or v < lo or v > hi:
            if math.isfinite(lo) and math.isfinite(hi):
                tail = " between " + _r.num_str(lo) + " and " + _r.num_str(hi)
            elif math.isfinite(lo):
                tail = ", " + _r.num_str(lo) + " or more"
            else:
                tail = ""
            raise ValueError("'" + name + "' must be a single number" + tail)
        return float(v)

    seat_size = num1(seat_size, "seat_size", 0.5)
    padding = num1(padding, "padding", 0)
    max_rows = num1(max_rows, "max_rows", 1)
    arc = num1(arc, "arc", 180, 360)
    inner_radius = num1(inner_radius, "inner_radius", 0, 0.9)
    if color_category is not None and not one_col(color_category):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, such as \"Tableau10\"")

    # ---- parties ----
    col = df[categorical_column]
    if _r.is_factor(col):
        levels_ = _r.factor_levels(col)
        lv = _r.as_character(col)
    else:
        lv = _r.as_character(col)
        levels_ = _r.unique(v for v in lv if v is not None)
    if any(v is None for v in lv):
        lv = ["(missing)" if v is None else v for v in lv]
        levels_ = levels_ + ["(missing)"]

    def seats_of(name):
        v = df[name]
        if not _r.is_numeric(v):
            raise ValueError("'" + name + "' must be a numeric column")
        v = _r.as_numeric(v).copy()
        fin = np.isfinite(v)
        if np.any(fin & (np.nan_to_num(v) < 0)):
            warnings.warn("negative numbers of seats in '" + name + "' were left out")
            v[fin & (np.nan_to_num(v) < 0)] = np.nan
        fin = np.isfinite(v)
        if np.any(fin & (np.abs(np.nan_to_num(v) - np.round(np.nan_to_num(v))) > 1e-8)):
            warnings.warn("'" + name + "' contains numbers that are not whole: they were rounded")
        v[~np.isfinite(v)] = np.nan
        return v

    def sums_by_party(v):
        groups = {lvl: [] for lvl in levels_}
        for p, x in zip(lv, v):
            if p in groups:
                groups[p].append(x)
        out = []
        for lvl in levels_:
            xs = [x for x in groups[lvl] if not np.isnan(x)]
            out.append(_r.fsum(xs) if xs else np.nan)
        return np.array(out, dtype=float)

    vv = seats_of(numerical_column)
    sums = sums_by_party(vv)
    keep = ~np.isnan(sums)
    if not keep.any() or _r.fsum(np.round(sums[keep])) < 1:
        raise ValueError("there are no seats to draw")
    parties = pd.DataFrame({
        "label": [l for l, k in zip(levels_, keep) if k],
        "value": np.round(sums[keep]),
        "order": np.arange(1, keep.sum() + 1),
    })
    if previous is not None:
        psum = sums_by_party(seats_of(previous))
        parties["previous"] = np.round(psum[keep])
    total = _r.fsum(parties["value"])
    if total > 5000:
        warnings.warn("drawing " + _r.num_str(total) + " seats: the chart may be slow")

    # ---- colours ----
    if fill is None and color_category is not None:
        parties["color"] = [None] * len(parties)
    else:
        parties["color"] = race_colors(list(parties["label"]), fill)

    # ---- majority ----
    if _r.is_true(majority):
        majority_seats = math.floor(total / 2) + 1
    elif _r.is_false(majority) or majority is None:
        majority_seats = None
    else:
        if not _r.is_number(majority) or _r.is_na(majority) or majority <= 0:
            raise ValueError("'majority' must be TRUE, FALSE, a number of seats or a share of the seats")
        majority_seats = math.ceil(total * majority - 1e-9) if majority < 1 else round(majority)
        if majority_seats > total:
            warnings.warn("'majority' is more than the total number of seats (" + _r.num_str(total) + ")")

    # ---- coalition ----
    if coalition is not None:
        coalition = [_r.r_str(c) for c in _r.as_vec(coalition)]
        labels = list(parties["label"])
        unknown = [c for c in _r.unique(coalition) if c not in labels]
        if unknown:
            warnings.warn("these 'coalition' parties are not in the data: " + ", ".join(unknown))
        coalition = [c for c in _r.unique(coalition) if c in labels]
    if _r.is_false(center_label) or center_label is None:
        center_label = ""

    return Widget(
        data=parties,
        scripts=play_script("parliamant_chart.js"),
        width=width,
        height=height,
        name="parliament_chart",
        options={
            "stateKey": "|".join(["parliament", categorical_column, numerical_column]),
            "valueName": numerical_column,
            "hasPrevious": previous is not None,
            "seatSize": seat_size,
            "padding": padding,
            "maxRows": max_rows,
            "title": title,
            "titleFontSize": play_size(title_font_size, "title_font_size"),
            "subtitle": subtitle,
            "subtitleFontSize": play_size(subtitle_font_size, "subtitle_font_size"),
            "font": font,
            "bgcol": bg_col,
            "colorCategory": color_category,
            "majority": majority_seats,
            "coalition": coalition,
            "coalitionBuilder": play_flag(coalition_builder, "coalition_builder"),
            "regroup": play_flag(regroup, "regroup"),
            "sort": sort,
            "arc": arc,
            "innerRadius": inner_radius,
            "seatShape": seat_shape,
            "centerLabel": _r.r_str(center_label),
            "legend": play_flag(legend, "legend"),
            "tooltip": play_flag(tooltip, "tooltip"),
            "animate": play_flag(animate, "animate"),
            "axisCol": axis_col,
        },
    )
