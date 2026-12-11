from __future__ import annotations

from .._utils import play_flag, play_font, play_level, play_script, play_size, play_target
from .._widget import Widget


def glass_fill(
    fill_level=0.65,
    glass_width=None,
    glass_height=None,
    stroke_color="#555",
    stroke_width=2.5,
    fill_color="#5aa9e6",
    render_fill_label=True,
    label_font_size=None,
    title_text="Fill level",
    label_color="#333",
    title_color="#333",
    title_font_size=14,
    font="Verdana, Geneva, Tahoma, sans-serif",
    target=None,
    ticks=False,
    waves=True,
    bubbles=True,
    draggable=False,
    animate=True,
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Show a level as a glass filling with water

    Draws a glass of water filled up to a level between 0 and 1. The surface of
    the water moves gently, bubbles rise from the base and the water sloshes
    when the mouse moves across the chart. When the chart scrolls into view,
    the water rises from empty to the level while the percentage above the
    glass counts up.

    Parameters
    ----------
    fill_level
        A number between 0 and 1: how full the glass is (values outside are
        clamped). Defaults to 0.65.
    glass_width
        Optional. The width of the glass (at the rim) in pixels. By default it
        is 64 percent of the height of the glass.
    glass_height
        Optional. The height of the glass in pixels. By default the glass fills
        the space available (up to 340 pixels).
    stroke_color
        The colour of the glass. Defaults to "#555".
    stroke_width
        The width of the outline of the glass. Defaults to 2.5.
    fill_color
        The colour of the water. Defaults to "#5aa9e6".
    render_fill_label
        Boolean. Show the percentage above the glass. Defaults to True.
    label_font_size
        Optional. The font size of the percentage, a number or a CSS size such
        as "16px". By default it grows with the glass.
    title_text
        Optional. A caption below the glass. Defaults to "Fill level"; use
        ``None`` to hide it.
    label_color
        The colour of the percentage, the scale and the target label. Defaults
        to "#333".
    title_color
        The colour of the caption. Defaults to "#333".
    title_font_size
        The font size of the caption, a number or a CSS size such as "14px".
        Defaults to 14.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    target
        Optional. A level between 0 and 1 marked with a dashed line and a
        label.
    ticks
        Boolean. Draw a measuring scale (25, 50, 75 and 100 percent) on the
        glass. Defaults to False.
    waves
        Boolean. Animate the surface of the water. Defaults to True.
    bubbles
        Boolean. Show bubbles rising in the water. Defaults to True.
    draggable
        Boolean. Let the viewer change the level by dragging or with the arrow
        keys. Defaults to False.
    animate
        Boolean. Fill the glass from empty when it first comes into view.
        Defaults to True.
    bg_col
        The background colour. Defaults to "white".
    width
        Optional. The width of the chart.
    height
        Optional. The height of the chart.

    Returns
    -------
    ddplot.Widget
        An r2d3 htmlwidget.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Move the mouse across the chart: the water rocks from
    side to side.

    - Click the glass: a drop falls into it and splashes.
    - With ``draggable = True``, drag up or down on the glass to set the level,
      or focus the chart (click it or press Tab) and use the arrow keys (1
      percent per press, 10 with Shift).

    Examples
    --------
    >>> import ddplot
    >>> ddplot.glass_fill(fill_level=0.75)

    >>> ddplot.glass_fill(
    ...   fill_level=0.3,
    ...   target=0.8,
    ...   ticks=True,
    ...   title_text="Water intake today"
    ... )

    >>> ddplot.glass_fill(0.5, fill_color="#efb118", draggable=True, title_text="Drag me")
    """
    fill_level = play_level(fill_level)
    target = play_target(target)
    font = play_font(font)
    return Widget(
        data=None,
        scripts=play_script("glass_fill.js"),
        width=width,
        height=height,
        name="glass_fill",
        options={
            "level": fill_level,
            "glassWidth": play_size(glass_width, "glass_width"),
            "glassHeight": play_size(glass_height, "glass_height"),
            "strokeColor": stroke_color,
            "strokeWidth": stroke_width,
            "fillColor": fill_color,
            "renderFillLabel": play_flag(render_fill_label, "render_fill_label"),
            "labelColor": label_color,
            "labelFontSize": play_size(label_font_size, "label_font_size"),
            "titleText": title_text,
            "titleColor": title_color,
            "titleFontSize": play_size(title_font_size, "title_font_size"),
            "font": font,
            "target": target,
            "ticks": play_flag(ticks, "ticks"),
            "waves": play_flag(waves, "waves"),
            "bubbles": play_flag(bubbles, "bubbles"),
            "draggable": play_flag(draggable, "draggable"),
            "animate": play_flag(animate, "animate"),
            "bgcol": bg_col,
        },
    )
