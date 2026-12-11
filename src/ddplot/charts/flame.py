from __future__ import annotations

from .._r import as_vec, is_na, is_number
from .._utils import match_arg, play_flag, play_font, play_script, play_size
from .._widget import Widget


def flame(
    intensity=50,
    flame_gradient_colors=("#fffbe6", "#ffc233", "#e8452c"),
    flame_outline=None,
    bg_col="white",
    width=None,
    height=None,
    max_intensity=100,
    base=("none", "candle", "logs"),
    show_value=False,
    value_suffix="",
    title_text=None,
    title_color=None,
    title_font_size=14,
    label_color=None,
    label_font_size=None,
    font="Verdana, Geneva, Tahoma, sans-serif",
    flicker=True,
    sparks=True,
    draggable=False,
    animate=True,
) -> Widget:
    """Show an intensity as a flickering flame

    Draws a flame whose height follows an intensity: the higher the intensity,
    the taller the flame, the faster it flickers and the more sparks it throws.
    The flame is made of three layers (outer, middle and core) with a warm glow
    behind it, and can burn on its own, on a candle or on logs. Useful to show
    the state of a critical number, such as the number of errors in a process.
    When the chart scrolls into view, the flame ignites and grows to its height
    while the value (with ``show_value = True``) counts up.

    Parameters
    ----------
    intensity
        A non-negative number: the intensity of the flame. The height of the
        flame grows linearly with it up to ``max_intensity``, where the flame
        reaches the top of the chart. Defaults to 50.
    flame_gradient_colors
        A list of 3 colours, from the core of the flame outwards. Defaults to
        ``["#fffbe6", "#ffc233", "#e8452c"]``.
    flame_outline
        Optional. The colour of an outline drawn around the flame. By default
        the flame has no outline.
    bg_col
        The background colour. Defaults to "white". The flame glows more on
        dark backgrounds.
    width
        Optional. The width of the chart.
    height
        Optional. The height of the chart.
    max_intensity
        The intensity at which the flame reaches its full height. Defaults to
        100. Higher intensities do not make the flame taller.
    base
        What the flame burns on: "none" (the default), "candle" or "logs".
    show_value
        Boolean. Write the intensity below the flame. Defaults to False.
    value_suffix
        A text added after the value, such as " errors". Defaults to "".
    title_text
        Optional. A caption below the flame.
    title_color
        Optional. The colour of the caption. Defaults to ``label_color``.
    title_font_size
        The font size of the caption. Defaults to 14.
    label_color
        Optional. The colour of the value. Defaults to dark grey on light
        backgrounds and light grey on dark ones.
    label_font_size
        Optional. The font size of the value. By default it depends on the size
        of the chart.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    flicker
        Boolean. Animate the flame. Defaults to True.
    sparks
        Boolean. Show sparks rising from the flame. Defaults to True.
    draggable
        Boolean. Let the viewer change the intensity by dragging or with the
        arrow keys. Defaults to False.
    animate
        Boolean. Ignite the flame when it first comes into view. Defaults to
        True.

    Returns
    -------
    ddplot.Widget
        An r2d3 htmlwidget.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Move the mouse near the flame: it leans away, as if you
    were blowing on it.

    - Click the flame: it flares up and throws a burst of sparks.
    - With ``draggable = True``, drag up or down on the flame to set the
      intensity, or focus the chart (click it or press Tab) and use the arrow
      keys.

    Examples
    --------
    >>> import ddplot
    >>> ddplot.flame(intensity=20)

    >>> ddplot.flame(
    ...   intensity=80,
    ...   flame_gradient_colors=["#e0f7ff", "#5ac8fa", "#1d4ed8"],
    ...   bg_col="#111111",
    ...   base="logs"
    ... )

    >>> ddplot.flame(
    ...   intensity=35,
    ...   base="candle",
    ...   show_value=True,
    ...   value_suffix=" errors",
    ...   title_text="Failed jobs today"
    ... )
    """
    cols = as_vec(flame_gradient_colors)
    if len(cols) != 3:
        raise ValueError("flame_gradient_colors must be a length-3 vector of colors")
    if not is_number(intensity) or is_na(intensity) or intensity < 0:
        raise ValueError("'intensity' must be a single non-negative number")
    if not is_number(max_intensity) or is_na(max_intensity) or max_intensity <= 0:
        raise ValueError("'max_intensity' must be a positive number")
    base = match_arg(base, ["none", "candle", "logs"], "base")
    font = play_font(font)
    return Widget(
        data=None,
        scripts=play_script("flame.js"),
        width=width,
        height=height,
        name="flame",
        options={
            "intensity": intensity,
            "flameColor0": cols[0],
            "flameColor1": cols[1],
            "flameColor2": cols[2],
            "flameOutline": flame_outline,
            "bgcol": bg_col,
            "maxIntensity": max_intensity,
            "base": base,
            "showValue": play_flag(show_value, "show_value"),
            "valueSuffix": value_suffix,
            "titleText": title_text,
            "titleColor": title_color,
            "titleFontSize": play_size(title_font_size, "title_font_size"),
            "labelColor": label_color,
            "labelFontSize": play_size(label_font_size, "label_font_size"),
            "font": font,
            "flicker": play_flag(flicker, "flicker"),
            "sparks": play_flag(sparks, "sparks"),
            "draggable": play_flag(draggable, "draggable"),
            "animate": play_flag(animate, "animate"),
        },
    )
