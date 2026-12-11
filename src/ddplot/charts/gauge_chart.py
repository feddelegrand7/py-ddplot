from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def gauge_chart(
    value,
    min=0,
    max=100,
    title="",
    warning_zone=None,
    warning_color="orange",
    danger_zone=None,
    danger_color="red",
    arc_bg_color="#ddd",
    needle_color="crimson",
    pivot_color="steelblue",
    title_font_size=16,
    value_font_size=14,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    animate=True,
    animation_duration=1500,
    width=None,
    height=None,
) -> Widget:
    """Create a gauge (speedometer) chart.

    A gauge (speedometer) chart displays a single quantitative measure against
    colored zones (warning and danger) with a needle indicator. By default the
    needle animates on load, sweeping up from the minimum to the value and
    settling with a small wobble, like a car dashboard.

    Parameters
    ----------
    value
        Numeric. The current value to display on the gauge.
    min
        Numeric. The minimum value of the gauge. Defaults to 0.
    max
        Numeric. The maximum value of the gauge. Defaults to 100.
    title
        String. Label shown inside the gauge. Defaults to "".
    warning_zone
        Numeric. The value at which the warning (first) arc begins. Defaults to
        75% of max.
    warning_color
        The color of the warning zone arc. Defaults to "orange".
    danger_zone
        Numeric. The value at which the danger (second, critical) arc begins.
        Defaults to 90% of max.
    danger_color
        The color of the danger zone arc. Defaults to "red".
    arc_bg_color
        The background color of the gauge arc track. Defaults to "#ddd".
    needle_color
        The color of the needle. Defaults to "crimson".
    pivot_color
        The color of the center pivot circle. Defaults to "steelblue".
    title_font_size
        The font size of the gauge title. Defaults to 16.
    value_font_size
        The font size of the current value label. Defaults to 14.
    font
        The font family used for all text. Defaults to "Verdana, Geneva,
        Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "white".
    animate
        Boolean. When ``True`` (default), the needle sweeps from the minimum up
        to the value on load and settles with a small wobble. Set to ``False``
        to draw the needle at the value immediately with no animation.
    animation_duration
        Numeric. Duration of the needle sweep in milliseconds. Defaults to
        1500.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG gauge chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Examples
    --------
    >>> import ddplot
    >>> # Basic usage
    >>> ddplot.gauge_chart(value=8, title="Memory")

    >>> # Custom warning and danger thresholds
    >>> ddplot.gauge_chart(
    ...   value=72,
    ...   min=0,
    ...   max=100,
    ...   title="CPU Load",
    ...   warning_zone=60,
    ...   warning_color="orange",
    ...   danger_zone=80,
    ...   danger_color="red"
    ... )

    >>> # Non-percentage range (response time in ms)
    >>> ddplot.gauge_chart(
    ...   value=530,
    ...   min=0,
    ...   max=1000,
    ...   title="Response (ms)",
    ...   warning_zone=400,
    ...   danger_zone=700
    ... )
    """
    if not _r.is_number(value):
        raise ValueError("'value' must be a single numeric value.")
    if min >= max:
        raise ValueError("'min' must be less than 'max'.")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if warning_zone is None:
        warning_zone = min + 0.75 * (max - min)
    if danger_zone is None:
        danger_zone = min + 0.90 * (max - min)
    return Widget(
        data=value,
        scripts=ddplot_script("gaugechart.js"),
        width=width,
        height=height,
        name="gauge_chart",
        options={
            "min": min,
            "max": max,
            "title": title,
            "warningZone": warning_zone,
            "warningColor": warning_color,
            "dangerZone": danger_zone,
            "dangerColor": danger_color,
            "arcBgColor": arc_bg_color,
            "needleColor": needle_color,
            "pivotColor": pivot_color,
            "titleFontSize": title_font_size,
            "valueFontSize": value_font_size,
            "font": font,
            "bgcol": bg_col,
            "animate": animate,
            "animationDuration": animation_duration,
        },
    )
