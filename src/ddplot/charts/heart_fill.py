from __future__ import annotations

from .._utils import play_flag, play_font, play_level, play_script, play_size, play_target
from .._r import is_number, is_na
from .._widget import Widget


def heart_fill(
    fill_level=0.65,
    heart_size=None,
    stroke_color="#b5172b",
    stroke_width=3,
    fill_color="#e63950",
    render_fill_label=True,
    label_color="#333",
    label_font_size=None,
    title_text="Fill level",
    title_color="#333",
    title_font_size=14,
    font="Verdana, Geneva, Tahoma, sans-serif",
    target=None,
    waves=True,
    beat=True,
    bpm=60,
    draggable=False,
    animate=True,
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Show a level as a beating heart filling with liquid

    Draws a heart filled from the bottom up to a level between 0 and 1. The
    liquid has a gently moving wavy surface and the heart beats. When the chart
    scrolls into view, the liquid rises from empty to the level and the
    percentage counts up with it. The percentage is written inside the heart,
    in white where the liquid covers it.

    Parameters
    ----------
    fill_level
        A number between 0 and 1: how full the heart is (values outside are
        clamped). Defaults to 0.65.
    heart_size
        Optional. The width of the heart in pixels. By default the heart fills
        the space available (up to 360 pixels).
    stroke_color
        The colour of the outline. Defaults to "#b5172b".
    stroke_width
        The width of the outline. Defaults to 3.
    fill_color
        The colour of the liquid. Defaults to "#e63950". The empty part of the
        heart is a pale shade of it.
    render_fill_label
        Boolean. Show the percentage inside the heart. Defaults to True.
    label_color
        The colour of the percentage (where the liquid does not cover it) and
        of the target label. Defaults to "#333".
    label_font_size
        Optional. The font size of the percentage, a number or a CSS size such
        as "16px". By default it grows with the heart.
    title_text
        Optional. A caption below the heart. Defaults to "Fill level"; use
        ``None`` to hide it.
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
    waves
        Boolean. Animate the surface of the liquid. Defaults to True.
    beat
        Boolean. Make the heart beat. Defaults to True.
    bpm
        The heart rate, in beats per minute. Defaults to 60.
    draggable
        Boolean. Let the viewer change the level by dragging or with the arrow
        keys. Defaults to False.
    animate
        Boolean. Fill the heart from empty when it first comes into view.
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
    **Interactions.** - Hover the heart: it beats faster.

    - Click the heart: small hearts float up from where you clicked.
    - With ``draggable = True``, drag up or down on the heart to set the level,
      or focus the chart (click it or press Tab) and use the arrow keys (1
      percent per press, 10 with Shift).

    Examples
    --------
    >>> import ddplot
    >>> ddplot.heart_fill(fill_level=0.9)

    >>> ddplot.heart_fill(
    ...   fill_level=0.4,
    ...   target=0.75,
    ...   fill_color="#ff8ab7",
    ...   stroke_color="#c2185b",
    ...   title_text="Daily activity goal"
    ... )

    >>> ddplot.heart_fill(0.55, draggable=True, title_text="Drag me")
    """
    fill_level = play_level(fill_level)
    target = play_target(target)
    font = play_font(font)
    if not is_number(bpm) or is_na(bpm) or bpm <= 0:
        raise ValueError("'bpm' must be a positive number")
    return Widget(
        data=None,
        scripts=play_script("heart_fill.js"),
        width=width,
        height=height,
        name="heart_fill",
        options={
            "level": fill_level,
            "heartSize": play_size(heart_size, "heart_size"),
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
            "waves": play_flag(waves, "waves"),
            "beat": play_flag(beat, "beat"),
            "bpm": bpm,
            "draggable": play_flag(draggable, "draggable"),
            "animate": play_flag(animate, "animate"),
            "bgcol": bg_col,
        },
    )
