from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget

_COLORS = ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f",
           "#edc948", "#b07aa1", "#ff9da7", "#9c755f", "#bab0ac"]


def waffle_chart(
    data,
    category,
    value,
    rows=10,
    cols=10,
    total=None,
    colors=None,
    empty_col="#e5e5e5",
    cell_padding=2,
    cell_radius=2,
    direction="row",
    legend=True,
    legend_font_size=12,
    hover=True,
    animate=True,
    animation_duration=1200,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create a waffle chart.

    A waffle chart is a grid of squares (by default 10 x 10 = 100 cells) in
    which each category fills a number of cells proportional to its share of
    the whole. Each cell therefore reads as "one percent" (or one unit of the
    total), which makes part-to-whole comparisons far easier to read than a pie
    chart. The format is a staple of Pew Research Center, FiveThirtyEight, The
    Economist and the Washington Post.

    Cells are allocated with the largest-remainder method, so the cell counts
    always add up exactly to ``rows * cols``. Unlike ``parliament_chart``,
    which draws individual seats along a hemicycle, a waffle chart uses a
    rectangular grid to show proportions of a whole rather than absolute
    counts.

    Parameters
    ----------
    data
        The data frame containing the variables to consider. It should contain
        one row per category.
    category
        The name of the categorical column used as labels.
    value
        The name of the numeric (non-negative) column holding each category's
        value.
    rows
        Number of rows in the grid. Defaults to ``10``.
    cols
        Number of columns in the grid. Defaults to ``10``. The total number of
        cells is ``rows * cols``.
    total
        Optional. The value represented by the whole grid. Defaults to the sum
        of ``value``. When larger than that sum, the remaining cells are left
        unfilled and drawn with ``empty_col``.
    colors
        Optional. A list of colors, one per category (recycled if shorter).
        Defaults to a Tableau-10 style palette.
    empty_col
        Color of the unfilled cells. Defaults to ``"#e5e5e5"``.
    cell_padding
        Gap between cells in pixels. Defaults to ``2``.
    cell_radius
        Corner radius of each cell in pixels. Defaults to ``2``. Use ``0`` for
        sharp squares.
    direction
        Fill direction. ``"row"`` (default) fills row by row starting from the
        bottom-left corner (the Pew Research style), ``"col"`` fills column by
        column starting from the bottom-left corner.
    legend
        Whether to display a legend showing each category and its percentage.
        Defaults to ``True``.
    legend_font_size
        Font size of the legend text. Defaults to ``12``.
    hover
        Whether hovering a cell or a legend entry highlights that category and
        shows a label with its value and percentage. Defaults to ``True``.
    animate
        Whether the cells pop in sequentially when the chart loads. Defaults to
        ``True``.
    animation_duration
        Total duration of the load animation in milliseconds. Defaults to
        ``1200``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    text_col
        Color of the title and legend text. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG waffle chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    if not _r.has_col(df, category):
        raise ValueError("Column '" + str(category) + "' not found in data.")
    if not _r.has_col(df, value):
        raise ValueError("Column '" + str(value) + "' not found in data.")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("Column '" + value + "' must be numeric.")
    vals = _r.as_numeric(_r.col(df, value))
    if np.any(vals[~np.isnan(vals)] < 0):
        raise ValueError("Column '" + value + "' must not contain negative values.")

    def is_count(v):
        return _r.is_number(v) and not _r.is_na(v) and v >= 1 and v == round(v)

    if not is_count(rows):
        raise ValueError("'rows' must be a single positive whole number.")
    if not is_count(cols):
        raise ValueError("'cols' must be a single positive whole number.")
    if direction not in ("row", "col"):
        raise ValueError("'direction' must be one of 'row' or 'col'.")
    value_sum = _r.fsum(vals[~np.isnan(vals)])
    if total is not None:
        if not _r.is_number(total) or _r.is_na(total) or total <= 0:
            raise ValueError("'total' must be a single positive number.")
        if total < value_sum:
            raise ValueError("'total' (" + _r.num_str(total) + ") must be greater than or equal to the sum of '"
                             + value + "' (" + _r.num_str(value_sum) + ").")
    if not _r.is_number(animation_duration) or animation_duration < 0:
        raise ValueError("'animation_duration' must be a non-negative number.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if colors is None:
        colors = _COLORS
    n_cat = len(df)
    colors = _r.rep_len(colors, n_cat) if n_cat > 0 else (colors if isinstance(colors, dict) else _r.as_vec(colors))
    plot_data = pd.DataFrame({
        "category": _r.as_character(_r.col(df, category)),
        "value": _r.col(df, value).reset_index(drop=True),
    })
    return Widget(
        data=plot_data,
        scripts=ddplot_script("wafflechart.js"),
        width=width,
        height=height,
        name="waffle_chart",
        options={
            "rows": rows,
            "cols": cols,
            "total": total,
            "colors": colors,
            "emptyCol": empty_col,
            "cellPadding": cell_padding,
            "cellRadius": cell_radius,
            "direction": direction,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "hover": hover,
            "animate": animate,
            "animationDuration": animation_duration,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
