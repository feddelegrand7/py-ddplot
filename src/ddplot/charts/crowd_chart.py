from __future__ import annotations

import pandas as pd

from .. import _r
from .._utils import (chart_script, ck_col, ck_df, ck_flag, ck_font, ck_levels,
                      ck_num, ck_string)
from .._widget import Widget


def crowd_chart(
    data,
    groups,
    color_by=None,
    label=None,
    start=1,
    all_label="Everyone",
    direction="auto",
    sort_groups=False,
    colors=None,
    figure_size=None,
    max_figure_size=44,
    vary_figures=True,
    show_counts="both",
    legend=True,
    hover=True,
    animate=True,
    animation_duration=1000,
    autoplay=0,
    na_label="Missing",
    title=None,
    subtitle=None,
    title_font_size=18,
    label_font_size=12,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    accent_col="#4269d0",
    width=None,
    height=None,
) -> Widget:
    """Create an interactive crowd chart

    A crowd chart draws one little figure per row of the data: one person, one
    figure. Buttons at the top of the chart regroup the crowd by one of several
    categorical columns (for example gender, age band or region), and the
    figures walk to their new group, so readers see the same people sorted in
    different ways. Each group stacks its figures into a column (or a row), so
    the groups also read as the bars of a bar chart.

    The figures are neutral people (short hair, trousers) that differ by their
    pose (waving, hands on hips, walking...) or by what they carry or wear (a
    cap, headphones, a bag, a coffee cup), never by gender cues, and in their
    height, so the crowd looks like a crowd. Each person keeps the same figure
    when the crowd is regrouped.

    Parameters
    ----------
    data
        A data frame with one row per person (at most 5000 rows).
    groups
        The names of the categorical columns to group the crowd by, one button
        each: a column name, a list of column names, or a dict that maps the
        labels of the buttons to the columns, as in
        ``{"Gender": "gender", "Age": "age_band"}``. The groups follow the
        categories of a categorical column, the sorted values of a numeric
        column, or the order of first appearance otherwise.
    color_by
        Optional. The name of a categorical column that colours the figures in
        every grouping (with a legend), so that a grouping by age can show the
        gender of each person, for instance. By default the figures take the
        colour of their group.
    label
        Optional. The name of a column with a name or label for each person,
        shown in the tooltip.
    start
        Which grouping to show first: its position in ``groups`` (from 1), its
        label or its column name. ``0`` starts with the whole crowd together
        (``all_label``). Defaults to 1.
    all_label
        The label of the button that gathers the whole crowd in one group.
        Defaults to "Everyone". ``None`` removes it. The crowd also gathers
        there before it splits into the first grouping when the chart comes
        into view.
    direction
        "auto" (default), "vertical" (one column per group, growing up from a
        baseline) or "horizontal" (one row per group, growing to the right).
        "auto" picks, for each grouping, the direction that gives the largest
        figures: columns for a few groups, rows for many.
    sort_groups
        Boolean. Order the groups from the largest to the smallest instead of
        the order of the levels. Defaults to False.
    colors
        Optional. Colours: a dict matches the names to the groups (or to the
        levels of ``color_by``); a list is recycled. A single colour paints the
        whole crowd. Defaults to the ddplot palette.
    figure_size
        Optional. The height of a figure in pixels. By default the figures are
        as large as the chart allows (up to ``max_figure_size``), for every
        grouping.
    max_figure_size
        The largest height of a figure, in pixels, when ``figure_size`` is not
        given. Defaults to 44.
    vary_figures
        Boolean. Draw figures in several poses, with several objects and
        heights (True, default) or all alike (False).
    show_counts
        What to show above each group: "both" (default, the number of people
        and the share), "count", "percent" or "none".
    legend
        Boolean. Show the legend of ``color_by``. Defaults to True.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. The figures walk to their groups. Defaults to True. The chart
        stays still for visitors who prefer reduced motion.
    animation_duration
        The duration of a walk in milliseconds. Defaults to 1000.
    autoplay
        The number of seconds between two groupings to cycle through them on
        their own, until the reader clicks a button. Defaults to 0 (off).
    na_label
        The label of the group of missing values, drawn in grey unless
        ``colors`` names it. Defaults to "Missing".
    title
        Optional. The title of the chart.
    subtitle
        Optional. A subtitle under the title.
    title_font_size
        The font size of the title in pixels. Defaults to 18.
    label_font_size
        The font size of the group labels, the counts and the buttons in
        pixels. Defaults to 12.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    text_col
        The colour of the text. Defaults to "#333333".
    accent_col
        The colour of the selected button and of the ring of the followed
        figures. Defaults to "#4269d0".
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
    **Interactions.** Click a button (or press the left and right arrow keys
    on the focused chart) to regroup the crowd: the figures walk to their new
    group and the counts tick up as they arrive. Hover a figure to see who it
    is (``label``) and every category it belongs to. Hover a group to
    highlight its members and see its size and share, and, with ``color_by``,
    how it splits by that column. Click a figure to follow it: a ring marks it
    and stays on it while the crowd is regrouped. With ``color_by``, click a
    legend entry to highlight those people in every grouping. Escape clears
    the highlight and the followed figures.

    **Shiny.** In Shiny for R, ``input$<id>_view`` is the label of the
    grouping shown and ``input$<id>_clicked`` the clicked figure (``row``,
    ``label`` and ``following``).

    Examples
    --------
    >>> import numpy as np
    >>> import pandas as pd
    >>> import ddplot
    >>> rng = np.random.default_rng(42)
    >>> team = pd.DataFrame({
    ...     "name": ["Person %d" % i for i in range(1, 61)],
    ...     "role": rng.choice(["Engineering", "Design", "Sales", "Support"], 60,
    ...                        p=[0.4, 0.15, 0.25, 0.2]),
    ...     "age_band": pd.cut(rng.integers(22, 65, 60), bins=[20, 30, 40, 50, 65],
    ...                        labels=["20s", "30s", "40s", "50 and over"]),
    ...     "site": rng.choice(["Office", "Remote", "Hybrid"], 60),
    ... })
    >>> ddplot.crowd_chart(
    ...     team,
    ...     groups={"Role": "role", "Age": "age_band", "Site": "site"},
    ...     label="name",
    ...     title="Who is on the team?",
    ... )  # doctest: +SKIP
    >>> ddplot.crowd_chart(
    ...     team,
    ...     groups={"Age": "age_band", "Role": "role"},
    ...     color_by="site",
    ...     colors={"Office": "#4269d0", "Remote": "#efb118", "Hybrid": "#3ca951"},
    ...     all_label=None,
    ...     direction="horizontal",
    ... )  # doctest: +SKIP
    """
    data = ck_df(data)
    if len(data) > 5000:
        raise ValueError(
            "'data' has %d rows: crowd_chart() draws one figure per row and accepts "
            "at most 5000. Sample or aggregate the data first." % len(data))

    if isinstance(groups, dict):
        group_labels = [str(k) for k in groups]
        group_cols = list(groups.values())
    else:
        group_cols = _r.as_vec(groups)
        group_labels = list(group_cols)
    if not group_cols or not all(isinstance(g, str) for g in group_cols):
        raise ValueError("'groups' must be a character vector of column names")
    for g in group_cols:
        ck_col(data, g, "groups")
    group_labels = [lab if lab != "" else col for lab, col in zip(group_labels, group_cols)]

    ck_col(data, color_by, "color_by", null_ok=True)
    ck_col(data, label, "label", null_ok=True)

    all_label = ck_string(all_label, "all_label")
    na_label = ck_string(na_label, "na_label", null_ok=False)

    if direction not in ("auto", "vertical", "horizontal"):
        raise ValueError("'direction' must be one of 'auto', 'vertical' or 'horizontal'")
    if show_counts not in ("both", "count", "percent", "none"):
        raise ValueError("'show_counts' must be one of 'both', 'count', 'percent' or 'none'")

    for a, val in (("sort_groups", sort_groups), ("vary_figures", vary_figures),
                   ("legend", legend), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    if figure_size is not None:
        ck_num(figure_size, "figure_size", 4)
    ck_num(max_figure_size, "max_figure_size", 4)
    ck_num(animation_duration, "animation_duration", 0)
    ck_num(autoplay, "autoplay", 0)
    ck_num(title_font_size, "title_font_size", 1)
    ck_num(label_font_size, "label_font_size", 1)
    title = ck_string(title, "title")
    subtitle = ck_string(subtitle, "subtitle")
    font = ck_font(font)

    # the views: the whole crowd (optional), then one per grouping column
    n_all = 0 if all_label is None else 1
    n_groups = len(group_cols)
    if _r.is_number(start):
        if start != round(start) or start < 1 - n_all or start > n_groups:
            if 1 - n_all == n_groups:
                raise ValueError("'start' must be %d" % n_groups)
            raise ValueError("'start' must be a whole number from %d to %d" % (1 - n_all, n_groups))
        start_index = int(start) - 1 + n_all
    elif isinstance(start, str):
        if all_label is not None and start == all_label:
            start_index = 0
        else:
            hit = [k for k in range(n_groups) if group_labels[k] == start or group_cols[k] == start]
            if not hit:
                raise ValueError("'start' must be one of the labels or columns of 'groups'")
            start_index = hit[0] + n_all
    else:
        raise ValueError("'start' must be a number or a label of 'groups'")

    def levels_of(s):
        lv = ck_levels(s)
        x = _r.as_character(s)
        if any(v is None for v in x):
            x = [na_label if v is None else v for v in x]
            lv = [v for v in lv if v != na_label] + [na_label]
        return x, lv

    plot_data = {"row": list(range(1, len(data) + 1))}
    if label is not None:
        plot_data["label"] = ["" if v is None else v for v in _r.as_character(_r.col(data, label))]

    views = []
    for k, col in enumerate(group_cols):
        values, levels = levels_of(_r.col(data, col))
        key = "g%d" % (k + 1)
        plot_data[key] = values
        views.append({"label": group_labels[k], "column": col, "key": key, "levels": levels})

    color_info = None
    if color_by is not None:
        values, levels = levels_of(_r.col(data, color_by))
        plot_data["color"] = values
        color_info = {"label": color_by, "levels": levels}

    color_names = None
    if colors is not None:
        vals = _r.as_vec(colors)
        if not vals or not all(isinstance(c, str) for c in vals):
            raise ValueError("'colors' must be a character vector of colours")
        if isinstance(colors, dict):
            color_names = [str(k) for k in colors]
        colors = vals

    return Widget(
        data=pd.DataFrame(plot_data),
        scripts=chart_script("crowdchart.js"),
        width=width,
        height=height,
        name="crowd_chart",
        options={
            "views": views,
            "allLabel": all_label,
            "start": start_index,
            "colorBy": color_info,
            "direction": direction,
            "sortGroups": sort_groups,
            "colors": colors,
            "colorNames": color_names,
            "figureSize": figure_size,
            "maxFigureSize": max_figure_size,
            "varyFigures": vary_figures,
            "showCounts": show_counts,
            "legend": legend,
            "hover": hover,
            "animate": animate,
            "animationDuration": animation_duration,
            "autoplay": autoplay,
            "naLabel": na_label,
            "title": title,
            "subtitle": subtitle,
            "titleFontSize": title_font_size,
            "labelFontSize": label_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
            "accentCol": accent_col,
        },
    )
