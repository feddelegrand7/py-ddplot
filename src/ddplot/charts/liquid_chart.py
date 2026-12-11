from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def liquid_chart(
    value,
    label=None,
    fill_color="steelblue",
    circle_color=None,
    circle_thickness=0.05,
    text_color=None,
    wave_text_color="white",
    text_size=0.38,
    wave_amplitude=0.09,
    wave_count=2,
    wave_speed=1,
    title=None,
    title_font_size=14,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Create a liquid fill gauge chart.

    A liquid fill gauge represents a single value as a circle filled with an
    animated liquid up to the corresponding level. The fill rises smoothly on
    load, two wave layers give the water a natural depth, and the label text
    changes color at the water surface - appearing in ``text_color`` above the
    water and in ``wave_text_color`` below it.

    Parameters
    ----------
    value
        Numeric. The fill level, between 0 and 1 (0 = empty, 1 = full).
    label
        String. Text displayed in the center of the gauge. Defaults to
        ``value`` formatted as a percentage (e.g. ``"55%"``).
    fill_color
        The color of the liquid. Defaults to ``"steelblue"``.
    circle_color
        The color of the outer ring. Defaults to ``fill_color``.
    circle_thickness
        Thickness of the outer ring as a fraction of the circle radius.
        Defaults to ``0.05``.
    text_color
        Color of the label text above the water surface. Defaults to
        ``fill_color``.
    wave_text_color
        Color of the label text below (inside) the water surface. Defaults to
        ``"white"``.
    text_size
        Font size of the label as a fraction of the circle radius. Defaults to
        ``0.38``.
    wave_amplitude
        Height of the wave as a fraction of the circle radius. Defaults to
        ``0.09``.
    wave_count
        Number of full wave cycles visible across the circle. Defaults to
        ``2``.
    wave_speed
        Speed of the horizontal wave animation. Higher values are faster.
        Defaults to ``1``.
    title
        Optional. A label displayed below the circle.
    title_font_size
        Font size of the title in pixels. Defaults to ``14``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An animated SVG liquid fill gauge.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Examples
    --------
    >>> import ddplot
    >>> # Basic usage - 55% fill
    >>> ddplot.liquid_chart(value=0.55)

    >>> # Custom color and label
    >>> ddplot.liquid_chart(
    ...   value=0.72,
    ...   label="72%",
    ...   fill_color="#e67e22",
    ...   title="Disk usage"
    ... )

    >>> # Low fill with a raw value label
    >>> ddplot.liquid_chart(
    ...   value=0.28,
    ...   label="28%",
    ...   fill_color="tomato",
    ...   circle_color="tomato",
    ...   text_color="tomato",
    ...   wave_text_color="white"
    ... )
    """
    if not _r.is_number(value):
        raise ValueError("'value' must be a single numeric value between 0 and 1.")
    value = min(max(value, 0), 1)
    if label is None:
        label = _r.num_str(round(value * 100, 1)) + "%"
    if circle_color is None:
        circle_color = fill_color
    if text_color is None:
        text_color = fill_color
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=value,
        scripts=ddplot_script("liquidchart.js"),
        width=width,
        height=height,
        name="liquid_chart",
        options={
            "label": label,
            "fillColor": fill_color,
            "circleColor": circle_color,
            "circleThickness": circle_thickness,
            "textColor": text_color,
            "waveTextColor": wave_text_color,
            "textSize": text_size,
            "waveAmplitude": wave_amplitude,
            "waveCount": wave_count,
            "waveSpeed": wave_speed,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
        },
    )
