from __future__ import annotations

import numpy as np

from .. import _r, _stats
from .._utils import ddplot_script
from .._widget import Widget


def bullet_chart(
    value,
    ranges,
    target=None,
    range_colors=None,
    title="",
    subtitle="",
    min=0,
    value_color="#1a1a2e",
    target_color="#e63946",
    tick_count=5,
    font_size=12,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Create a bullet chart.

    A bullet chart displays a single quantitative measure (the actual value)
    against qualitative range bands (e.g. poor / satisfactory / good) and an
    optional target marker. It was designed by Stephen Few as a compact,
    information-dense alternative to gauge charts.

    Parameters
    ----------
    value
        Numeric. The actual value to display (the main bar).
    ranges
        List of upper bounds for each qualitative band, in ascending order
        (e.g. ``[40, 70, 100]``). The lower bound of the first band is ``min``.
    target
        Optional numeric. The target / goal value shown as a short vertical
        marker. Defaults to ``None`` (no marker drawn).
    range_colors
        List of colors for each band, in the same order as ``ranges``. Defaults
        to a sequence of grays from darker (low range) to lighter (high range).
    title
        String. Label displayed to the left of the chart. Defaults to ``""``.
    subtitle
        String. Smaller label displayed below ``title``. Defaults to ``""``.
    min
        Numeric. The minimum value of the scale. Defaults to ``0``.
    value_color
        The color of the actual-value bar. Defaults to ``"#1a1a2e"``.
    target_color
        The color of the target marker. Defaults to ``"#e63946"``.
    tick_count
        Number of axis ticks. Defaults to ``5``.
    font_size
        Base font size in pixels. Defaults to ``12``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        The background color of the SVG. Defaults to ``"white"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG bullet chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Examples
    --------
    >>> import ddplot
    >>> # Sales revenue vs target
    >>> ddplot.bullet_chart(
    ...   value=270,
    ...   target=300,
    ...   ranges=[150, 225, 350],
    ...   title="Revenue",
    ...   subtitle="USD thousands"
    ... )

    >>> # Customer satisfaction score
    >>> ddplot.bullet_chart(
    ...   value=7.4,
    ...   target=8.0,
    ...   ranges=[4, 7, 10],
    ...   title="Satisfaction",
    ...   subtitle="out of 10",
    ...   value_color="steelblue"
    ... )

    >>> # Server response time (lower is better - ranges go poor -> good left to right)
    >>> ddplot.bullet_chart(
    ...   value=320,
    ...   target=250,
    ...   ranges=[200, 500, 1000],
    ...   range_colors=["#f5f5f5", "#e0e0e0", "#c0c0c0"],
    ...   title="Response",
    ...   subtitle="ms",
    ...   min=0
    ... )
    """
    if not _r.is_number(value):
        raise ValueError("'value' must be a single numeric value.")
    rv = _r.as_vec(ranges)
    if not _r.is_numeric_vec(ranges) or len(rv) < 1:
        raise ValueError("'ranges' must be a non-empty numeric vector of upper bounds.")
    if any(b < a for a, b in zip(rv, rv[1:])):
        raise ValueError("'ranges' must be in ascending order.")
    if min >= rv[0]:
        raise ValueError("'min' must be less than the first element of 'ranges'.")
    if range_colors is not None and _r.rlen(range_colors) != len(rv):
        raise ValueError("'range_colors' must have the same length as 'ranges'.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if range_colors is None:
        range_colors = _stats.grey(np.linspace(0.78, 0.94, len(rv)))
    return Widget(
        data=value,
        scripts=ddplot_script("bulletchart.js"),
        width=width,
        height=height,
        name="bullet_chart",
        options={
            "ranges": ranges if isinstance(ranges, (int, float)) else rv,
            "target": target,
            "rangeColors": range_colors,
            "title": title,
            "subtitle": subtitle,
            "min": min,
            "valueColor": value_color,
            "targetColor": target_color,
            "tickCount": tick_count,
            "fontSize": font_size,
            "font": font,
            "bgcol": bg_col,
        },
    )
