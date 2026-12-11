from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._r import MISSING
from .._utils import ddplot_script, match_arg
from .._widget import Widget
from ._race import paste_key

_PALETTE = ["#4269d0", "#efb118", "#ff725c", "#6cc5b0", "#3ca951",
            "#ff8ab7", "#a463f2", "#97bbf5", "#9c6b4e", "#9498a0"]


def _lighter(h):
    v = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float)
    return "#%02x%02x%02x" % tuple(int(c) for c in np.round(v * 0.55 + 255 * 0.45))


def pie_chart(
    data,
    value=None,
    label=MISSING,
    color_category=None,
    inner_radius=0,
    outer_radius="auto",
    pad_radius=None,
    pad_angle=None,
    corner_radius=0,
    label_font=None,
    title=None,
    title_font_size=20,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    opacity=1,
    label_height=None,
    width=None,
    height=None,
    fill=None,
    sort=("descending", "ascending", "none"),
    max_slices=None,
    other_label="Other",
    labels=None,
    label_position=("auto", "inside", "outside"),
    legend=True,
    center_label=None,
    highlight=None,
    start_angle=0,
    end_angle=360,
    stroke=None,
    stroke_width=None,
    tooltip=True,
    animate=True,
    value_format=None,
    value_prefix="",
    value_suffix="",
    subtitle=None,
    subtitle_font_size=13,
    axis_col="#333333",
) -> Widget:
    """Create an interactive pie or donut chart

    Draws one slice per category, with its share of the total written on the
    slice or next to it. Rows with the same label are added up, and the value
    can be left empty to count rows. Small slices can be combined into an
    "Other" slice. Set ``inner_radius`` to draw a donut chart, whose centre
    shows the total, or the hovered slice.

    Parameters
    ----------
    data
        The data frame to consider.
    value
        The name of the numeric variable (the size of the slices). When
        ``None``, the rows of each label are counted. Rows with the same label
        are added up; negative and missing values are left out.
    label
        The name of the labelling variable (one slice per value).
    color_category
        Optional. The name of a D3 categorical colour scheme, such as
        "Tableau10", "Set2" or "Paired" (see
        <https://github.com/d3/d3-scale-chromatic#categorical>), used when
        ``fill`` is not given. Defaults to the ddplot palette.
    inner_radius
        The inner radius, for a donut chart: a number below 1 is a fraction of
        the outer radius (e.g. 0.6), a larger number is a radius in pixels.
        Defaults to 0 (a pie).
    outer_radius
        The outer radius in pixels, or "auto" (default) to fill the space
        available.
    pad_radius
        Optional. From the D3 documentation, the pad radius computes the fixed
        linear distance separating adjacent arcs, defined as pad_radius *
        pad_angle. Defaults to the D3 default.
    pad_angle
        Optional. The padding angle between consecutive slices, in radians
        (e.g. 0.02).
    corner_radius
        The radius of the rounded slice corners, in pixels. Defaults to 0.
    label_font
        Optional. The font family of the legend. Defaults to ``font``.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 20.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    opacity
        The opacity of the slices (from 0 to 1). Defaults to 1.
    label_height
        Optional. The font size of the legend, in pixels. Defaults to 12.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.
    fill
        Optional. The colours of the slices: one colour per slice, in the order
        of the slices (recycled), or a dict mapping colours to labels.
    sort
        The order of the slices, clockwise from the top: ``"descending"``
        (default, largest first), ``"ascending"`` or ``"none"`` (the order of
        the data, or of the categories).
    max_slices
        Optional. The maximum number of slices: the smallest categories are
        combined into an "Other" slice so that at most ``max_slices`` slices
        are drawn.
    other_label
        The label of the combined slice. Defaults to "Other".
    labels
        What to write for each slice: any of ``"label"``, ``"value"`` and
        ``"percent"``, or ``"none"``. Defaults to ``"percent"`` with a legend,
        ``["label", "percent"]`` without.
    label_position
        Where the slice labels go: ``"auto"`` (default, inside the slices that
        are large enough, outside with a leader line for the others),
        ``"inside"`` or ``"outside"``.
    legend
        Boolean. Show the legend (on the right when there is room, otherwise
        below). Defaults to ``True``.
    center_label
        For a donut chart, the text shown under the total in the centre:
        ``None`` (default, "Total"), a string, or ``False`` to leave the centre
        empty.
    highlight
        Optional. A list of labels whose slices are pulled out.
    start_angle
        The angles where the pie starts and ends, in degrees, clockwise from
        the top. Defaults to 0 and 360; use -90 and 90 for a half donut.
    end_angle
        The angles where the pie starts and ends, in degrees, clockwise from
        the top. Defaults to 0 and 360; use -90 and 90 for a half donut.
    stroke
        The colour of the lines between the slices. Defaults to the background
        colour.
    stroke_width
        The width of the lines between the slices. Defaults to 1.5 (0 when
        ``pad_angle`` is given).
    tooltip
        Boolean. Show a tooltip when hovering the slices. Defaults to ``True``.
    animate
        Boolean. Sweep the slices in when the chart is first drawn. Defaults to
        ``True``.
    value_format
        Optional. A D3 format string for the values, such as ``",.0f"`` or
        ``".2s"``.
    value_prefix
        Optional. Text added before and after the values, such as ``"$"`` or
        ``" kg"``.
    value_suffix
        Optional. Text added before and after the values, such as ``"$"`` or
        ``" kg"``.
    subtitle
        Optional. A subtitle drawn under the title.
    subtitle_font_size
        The font size of the subtitle. Defaults to 13.
    axis_col
        The colour of the texts. Defaults to "#333333".

    Returns
    -------
    ddplot.Widget
        An interactive SVG pie chart (an r2d3 htmlwidget).
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover a slice (or its legend entry) to pull it out and
    see its value, its share of the total and its rank; the "Other" slice lists
    the categories it contains.

    - Click a legend entry to hide or show a slice (the shares are then
      computed without it), double-click it to keep only that slice.
    - Click a slice to pull it out, click it again to put it back.
    """
    df = _r.as_df(data)
    if (df is None or label is MISSING or not isinstance(label, str) or not _r.has_col(df, label)
            or (value is not None and (not isinstance(value, str) or not _r.has_col(df, value)))):
        raise ValueError("Please check that 'value' and 'label' belongs to the specified data frame")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    sort = match_arg(sort, ["descending", "ascending", "none"], "sort")
    label_position = match_arg(label_position, ["auto", "inside", "outside"], "label_position")
    if not _r.is_number(opacity) or opacity < 0 or opacity > 1:
        raise ValueError("'opacity' must be a number between 0 and 1")
    if not _r.is_number(inner_radius) or inner_radius < 0:
        raise ValueError("'inner_radius' must be a single number, 0 or more")
    if outer_radius != "auto" and (not _r.is_number(outer_radius) or not outer_radius > 0):
        raise ValueError("'outer_radius' must be \"auto\" or a positive number of pixels")
    if max_slices is not None and (not _r.is_number(max_slices) or max_slices < 1):
        raise ValueError("'max_slices' must be a single number, 1 or more")
    if (not _r.is_number(start_angle) or not _r.is_number(end_angle) or end_angle <= start_angle
            or end_angle - start_angle > 360):
        raise ValueError("'start_angle' and 'end_angle' must be angles in degrees, "
                         "with start_angle < end_angle <= start_angle + 360")
    if _r.is_false(labels):
        labels = "none"
    if labels is None:
        labels = "percent" if _r.is_true(legend) else ["label", "percent"]
    if not _r.is_character_vec(labels) or not all(l in ("label", "value", "percent", "none") for l in _r.as_vec(labels)):
        raise ValueError("'labels' must be any of \"label\", \"value\" and \"percent\", or \"none\"")
    labels = list(_r.as_vec(labels))
    if "none" in labels:
        labels = []
    if color_category is not None and not isinstance(color_category, str):
        raise ValueError("'color_category' must be the name of a D3 colour scheme, such as \"Tableau10\"")

    # ---- slices ----
    col = _r.col(df, label)
    lv = _r.as_character(col)
    levels_ = _r.factor_levels(col) if _r.is_factor(col) else _r.unique(v for v in lv if v is not None)
    if any(v is None for v in lv):
        lv = ["(missing)" if v is None else v for v in lv]
        levels_ = levels_ + ["(missing)"]
    if value is None:
        vv = np.ones(len(lv))
    else:
        if not _r.is_numeric(_r.col(df, value)):
            raise ValueError("'" + value + "' must be a numeric column")
        vv = _r.as_numeric(_r.col(df, value))
    fin = np.isfinite(vv)
    ok = fin & (np.nan_to_num(vv) >= 0)
    if np.any(fin & (np.nan_to_num(vv) < 0)):
        warnings.warn("negative values cannot be drawn in a pie chart and were left out")
    groups = {}
    for l, v, k in zip(lv, vv, ok):
        if k:
            groups.setdefault(l, []).append(float(v))
    sums = [(l, _r.fsum(groups[l])) for l in levels_ if l in groups]
    sums = [(l, s) for l, s in sums if s > 0]
    if not sums:
        raise ValueError("there is no positive value to plot")
    n = len(sums)
    slices = pd.DataFrame({"label": [l for l, _ in sums], "value": [s for _, s in sums],
                           "order": np.arange(1, n + 1)})

    # ---- colours (given to the categories before any are combined) ----
    slice_cols = None
    by_size = _r.order([-s for _, s in sums], list(range(n)))
    if fill is not None:
        if isinstance(fill, dict):
            slice_cols = [""] * n
            for i, c in zip(by_size, _r.rep_len(_PALETTE, n)):
                slice_cols[i] = c
            m = {str(k): v for k, v in fill.items()}
            slice_cols = [str(m[l]) if m.get(l) is not None else c for l, c in zip(slices["label"], slice_cols)]
        else:
            slice_cols = [_r.r_str(c) for c in _r.rep_len(fill, n)]
    elif color_category is None:
        # the largest slices get the first colours of the palette
        # (with many slices, lighter shades of the palette follow the palette)
        base = _PALETTE[:9]
        if n > 9:
            base = base + [_lighter(h) for h in base]
        slice_cols = [""] * n
        for i, c in zip(by_size, _r.rep_len(base, n)):
            slice_cols[i] = c
    slices["color"] = [None] * n if slice_cols is None else slice_cols

    # ---- "Other" ----
    other = None
    if max_slices is not None and n > max_slices:
        keep_n = max(1, math.floor(max_slices) - 1)
        keep = sorted(by_size[:keep_n])
        rest = [i for i in range(n) if i not in keep]
        rest = [rest[j] for j in _r.order([-slices["value"][i] for i in rest])]
        other = [{"label": slices["label"][k], "value": slices["value"][k]} for k in rest]
        extra = pd.DataFrame({"label": [other_label], "value": [_r.fsum(slices["value"][rest])],
                              "order": [int(slices["order"].max()) + 1], "color": ["#b8bdc4"]})
        slices = pd.concat([slices.iloc[keep], extra], ignore_index=True)
        slices["other"] = [False] * len(keep) + [True]
    else:
        slices["other"] = False
    if center_label is False:
        center_label = ""
    if center_label is None:
        center_label = "Total"

    return Widget(
        data=slices,
        scripts=ddplot_script("piechart.js"),
        name="pie_chart",
        options={
            "stateKey": paste_key("pie", label, value, max_slices),
            "valueName": "Count" if value is None else value,
            "counted": value is None,
            "otherMembers": other,
            "colorCategory": color_category,
            "sort": sort,
            "innerRadius": inner_radius,
            "outerRadius": outer_radius,
            "padRadius": pad_radius,
            "padAngle": pad_angle,
            "cornerRadius": corner_radius,
            "labels": labels,
            "labelPosition": label_position,
            "legend": _r.is_true(legend),
            "centerLabel": _r.r_str(center_label),
            "highlight": [] if highlight is None else [_r.r_str(h) for h in _r.as_vec(highlight)],
            "startAngle": start_angle,
            "endAngle": end_angle,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "tooltip": _r.is_true(tooltip),
            "animate": _r.is_true(animate),
            "valueFormat": value_format,
            "valuePrefix": value_prefix,
            "valueSuffix": value_suffix,
            "title": title,
            "titleFontSize": title_font_size,
            "subtitle": subtitle,
            "subtitleFontSize": subtitle_font_size,
            "font": font,
            "labelFont": font if label_font is None else label_font,
            "labelHeight": 12 if label_height is None else label_height,
            "bgcol": bg_col,
            "opacity": opacity,
            "axisCol": axis_col,
            "width": width,
            "height": height,
        },
    )
