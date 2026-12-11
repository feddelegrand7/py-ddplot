from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from .. import _r, _stats
from .._utils import match_arg, ddplot_script
from .._widget import Widget
from .line_chart import _DATE_FORMATS, _strptime


def _as_days(raw, date):
    """The date column as days since 1970 (nan when missing or invalid)."""
    k = _r.kind(raw)
    if k == "date":
        return np.floor(_r.time_ms(raw) / 86400000)
    if k == "datetime":
        # as.Date(format(x, "%Y-%m-%d")): the calendar day in the column's time zone
        s = pd.Series(raw).reset_index(drop=True)
        days = s.dt.tz_localize(None) if s.dt.tz is not None else s
        days = days.dt.normalize()
        return np.array([np.nan if pd.isna(d) else float((d - pd.Timestamp(0)).days) for d in days])
    if k in ("character", "factor") or (k == "logical" and _r.na_mask(raw).all()):
        txt = _r.as_character(raw)
        return np.array([np.nan if t is None else _strptime(t, _DATE_FORMATS[0]) / 86400000 for t in txt])
    raise ValueError("Column '" + date + "' must be of class Date, POSIXct, or a "
                     "character vector in 'YYYY-MM-DD' format.")


def calendar_heatmap(
    data,
    date,
    value=None,
    aggregate=("sum", "mean", "max", "min", "count"),
    week_start=("sunday", "monday"),
    colors=("#c0ddf9", "#73b3f3", "#3886e1", "#17459e"),
    empty_col="#ebedf0",
    cell_radius=2,
    cell_gap=3,
    value_label=None,
    value_format=",.2~f",
    date_format="%a %b %-d, %Y",
    show_year_label=True,
    show_month_labels=True,
    show_weekday_labels=True,
    label_font_size=10,
    legend=True,
    legend_labels=("Less", "More"),
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    axis_col="#555555",
    width=None,
    height=None,
) -> Widget:
    """Create a calendar heatmap.

    A calendar heatmap lays out one rounded square per day on a grid where each
    column is a week and each row is a day of the week, so a whole year fits in
    a single compact band. Each square is colored by the value recorded on that
    day using a sequential palette, which makes weekly rhythms, seasonal
    patterns, streaks and gaps easy to spot. The layout was popularised by
    GitHub's contribution graph and is the signature chart of the Frappe Charts
    library.

    Month labels are drawn above the grid, weekday labels on its left, and a
    "Less ... More" legend underneath. When the data span several years, one
    panel is stacked per year. Days without data (and, when all values are
    non-negative, days with a value of zero) are drawn in ``empty_col``.
    Hovering over a day shows a tooltip with its value and date, and hovering
    over a legend square highlights the days that fall in that color bucket.

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    date
        The name of the column holding the dates. It can be of class dates,
        date-times or strings in ``"YYYY-MM-DD"`` format.
    value
        Optional. The name of the numeric column holding the value of each day.
        When ``None`` (default), the number of rows per day is used, which is
        handy for event logs (one row per event).
    aggregate
        How to combine several rows that share the same date. One of ``"sum"``
        (default), ``"mean"``, ``"max"``, ``"min"`` or ``"count"``. Ignored
        (always ``"count"``) when ``value`` is ``None``.
    week_start
        The first day of the week, i.e. the top row of the grid. Either
        ``"sunday"`` (default) or ``"monday"``.
    colors
        A list of colors, from low to high, used to fill days that have a
        value. Values are split into ``length(colors)`` equal-width buckets.
        Defaults to a Frappe-like blue ramp ``["#c0ddf9", "#73b3f3", "#3886e1",
        "#17459e"]``.
    empty_col
        Fill color of days without data (or with a value of zero when all
        values are non-negative). Defaults to ``"#ebedf0"``.
    cell_radius
        Corner radius of the day squares in pixels. Defaults to ``2``.
    cell_gap
        Gap between day squares in pixels. Defaults to ``3``.
    value_label
        Optional. The unit shown after the value in the tooltip and year totals
        (e.g. ``"commits"``). Defaults to the name of the ``value`` column, or
        ``"events"`` when ``value`` is ``None``.
    value_format
        A d3-format specifier used to display values (e.g. ``",.0f"``,
        ``"$,.2s"``). Defaults to ``",.2~f"``.
    date_format
        A d3-time-format specifier used to display dates in the tooltip.
        Defaults to ``"%a %b %-d, %Y"`` (e.g. "Wed Jan 7, 2026").
    show_year_label
        Whether to print the year and its total above each panel. Defaults to
        ``True``.
    show_month_labels
        Whether to print month labels above the grid. Defaults to ``True``.
    show_weekday_labels
        Whether to print weekday labels (Mon, Wed, Fri) on the left of the
        grid. Defaults to ``True``.
    label_font_size
        Font size of the month, weekday, year and legend labels. Defaults to
        ``10``.
    legend
        Whether to display the "Less ... More" legend. Defaults to ``True``.
    legend_labels
        A list of 2 strings giving the text drawn on each side of the legend.
        Defaults to ``["Less", "More"]``.
    hover
        Whether to highlight the hovered day and show a tooltip. Defaults to
        ``True``.
    animate
        Whether the day squares fade in with a staggered animation on first
        render. Defaults to ``True``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    axis_col
        Color of the title and of the month, weekday, year and legend labels.
        Defaults to ``"#555555"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output. Defaults to a height that fits
        the number of years displayed.

    Returns
    -------
    ddplot.Widget
        An SVG calendar heatmap.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame.")
    if not isinstance(date, str):
        raise ValueError("'date' must be a single column name.")
    if not _r.has_col(df, date):
        raise ValueError("Column '" + date + "' not found in data.")
    if value is not None:
        if not isinstance(value, str):
            raise ValueError("'value' must be NULL or a single column name.")
        if not _r.has_col(df, value):
            raise ValueError("Column '" + value + "' not found in data.")
        if not _r.is_numeric(_r.col(df, value)):
            raise ValueError("Column '" + value + "' must be numeric.")
    aggregate = match_arg(aggregate, ["sum", "mean", "max", "min", "count"], "aggregate")
    week_start = match_arg(week_start, ["sunday", "monday"], "week_start")
    days = _as_days(_r.col(df, date), date)
    if np.all(np.isnan(days)):
        raise ValueError("Column '" + date + "' could not be converted to dates. Use class "
                         "Date, POSIXct, or 'YYYY-MM-DD' strings.")
    values = np.ones(len(days)) if value is None else _r.as_numeric(_r.col(df, value))
    if value is None:
        aggregate = "count"
    keep = ~np.isnan(days) & ((aggregate == "count") | np.isfinite(values))
    if np.isnan(days).any():
        warnings.warn("%d row(s) with a missing or invalid date were dropped." % np.isnan(days).sum())
    if not keep.any():
        raise ValueError("No rows with a valid date and a finite value.")
    days, values = days[keep], values[keep]
    agg_fun = {"sum": _r.fsum, "mean": _stats.mean, "max": max, "min": min, "count": len}[aggregate]
    groups = {}
    for d, v in zip(days, values):
        groups.setdefault(d, []).append(float(v))
    order = sorted(groups)
    daily = pd.DataFrame({
        "date": [pd.Timestamp(d * 86400000, unit="ms").strftime("%Y-%m-%d") for d in order],
        "value": [float(agg_fun(groups[d])) for d in order],
    })
    if not _r.is_character_vec(colors) or _r.rlen(colors) < 1:
        raise ValueError("'colors' must be a character vector of at least one color.")
    if not isinstance(empty_col, str):
        raise ValueError("'empty_col' must be a single color.")
    if not _r.is_number(cell_radius) or cell_radius < 0:
        raise ValueError("'cell_radius' must be a single non-negative number.")
    if not _r.is_number(cell_gap) or cell_gap < 0:
        raise ValueError("'cell_gap' must be a single non-negative number.")
    if not _r.is_character_vec(legend_labels) or _r.rlen(legend_labels) != 2:
        raise ValueError("'legend_labels' must be a character vector of length 2.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if not isinstance(date_format, str):
        raise ValueError("'date_format' must be a single d3-time-format string.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if value_label is None:
        value_label = "events" if value is None else value
    # Default height: fits the stacked year panels
    if height is None:
        y0 = pd.Timestamp(order[0] * 86400000, unit="ms").year
        y1 = pd.Timestamp(order[-1] * 86400000, unit="ms").year
        n_years = y1 - y0 + 1
        height = (title_font_size + 18 if title is not None else 0) + n_years * 160 + (34 if _r.is_true(legend) else 6)
    return Widget(
        data=daily,
        scripts=ddplot_script("calendarheatmap.js"),
        width=width,
        height=height,
        name="calendar_heatmap",
        options={
            "weekStart": week_start,
            "colors": colors if isinstance(colors, dict) else list(_r.as_vec(colors)),
            "emptyCol": empty_col,
            "cellRadius": cell_radius,
            "cellGap": cell_gap,
            "valueLabel": value_label,
            "valueFormat": value_format,
            "dateFormat": date_format,
            "showYearLabel": show_year_label,
            "showMonthLabels": show_month_labels,
            "showWeekdayLabels": show_weekday_labels,
            "labelFontSize": label_font_size,
            "legend": legend,
            "legendLabels": list(_r.as_vec(legend_labels)),
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "axisCol": axis_col,
        },
    )
