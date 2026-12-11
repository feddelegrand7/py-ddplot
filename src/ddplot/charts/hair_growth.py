from __future__ import annotations

from .._utils import play_flag, play_font, play_level, play_script, play_size, play_target
from .._widget import Widget


def hair_growth(
    fill_level=0.5,
    hair_color="#2e2530",
    skin_color="#a86b4f",
    shirt_color="#3f51b5",
    panel_color="#dde7ec",
    render_fill_label=True,
    label_color="#333",
    label_font_size=None,
    title_text="Hair growth",
    title_color="#333",
    title_font_size=14,
    font="Verdana, Geneva, Tahoma, sans-serif",
    target=None,
    sway=True,
    draggable=False,
    animate=True,
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Show a level as hair growing into a big afro

    Draws a portrait whose hair grows with a level between 0 and 1: the person
    is bald at 0 (with a shiny head), gets stubble, a buzz cut, short curls and
    curly hair, and has a big afro, with an afro pick, at 1. The face smiles
    more as the hair grows. When the chart scrolls into view, the hair grows
    from nothing to the level while the percentage above the portrait counts up
    and the current stage is written under it.

    Parameters
    ----------
    fill_level
        A number between 0 and 1: how much hair the person has (values outside
        are clamped). 0 is bald and 1 is a big afro. Defaults to 0.5.
    hair_color
        The colour of the hair and the eyebrows. Defaults to "#2e2530".
    skin_color
        The colour of the skin. Defaults to "#a86b4f".
    shirt_color
        The colour of the turtleneck. Defaults to "#3f51b5".
    panel_color
        The colour of the card behind the portrait. Defaults to "#dde7ec"; use
        ``None`` for no card.
    render_fill_label
        Boolean. Show the percentage and the stage above the portrait. Defaults
        to True.
    label_color
        The colour of the percentage, the stage and the target. Defaults to
        "#333".
    label_font_size
        Optional. The font size of the percentage, a number or a CSS size such
        as "16px". By default it grows with the chart.
    title_text
        Optional. A caption below the portrait. Defaults to "Hair growth"; use
        ``None`` to hide it.
    title_color
        The colour of the caption. Defaults to "#333".
    title_font_size
        The font size of the caption, a number or a CSS size such as "14px".
        Defaults to 14.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    target
        Optional. A level between 0 and 1, drawn as a dashed outline of the
        hair at that level and written in the top right corner.
    sway
        Boolean. Let the hair move gently, the person breathe and blink.
        Defaults to True.
    draggable
        Boolean. Let the viewer change the level by dragging or with the arrow
        keys. Defaults to False.
    animate
        Boolean. Grow the hair from nothing when the chart first comes into
        view. Defaults to True.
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
    **Interactions.** - Move the mouse across the chart: the eyes follow it.

    - Hover the portrait: the hair bounces a little.
    - Click the portrait: the hair bounces and the person winks (a bald head
      shines).
    - With ``draggable = True``, drag up or down on the portrait to grow or cut
      the hair, or focus the chart (click it or press Tab) and use the arrow
      keys (1 percent per press, 10 with Shift).

    Examples
    --------
    >>> import ddplot
    >>> ddplot.hair_growth(fill_level=1)

    >>> ddplot.hair_growth(0.35, target=0.8, title_text="Fundraising goal")

    >>> ddplot.hair_growth(
    ...   fill_level=0.6,
    ...   hair_color="#6b3e26",
    ...   skin_color="#f1c7a5",
    ...   shirt_color="#3ca951",
    ...   panel_color="#fdf1e3",
    ...   draggable=True,
    ...   title_text="Drag up to grow the hair"
    ... )
    """
    fill_level = play_level(fill_level)
    target = play_target(target)
    font = play_font(font)
    for nm, v in (("hair_color", hair_color), ("skin_color", skin_color), ("shirt_color", shirt_color)):
        if not isinstance(v, str):
            raise ValueError("'" + nm + "' must be a single colour")
    if panel_color is not None and not isinstance(panel_color, str):
        raise ValueError("'panel_color' must be a single colour or NULL")
    return Widget(
        data=None,
        scripts=play_script("hairgrowth.js"),
        width=width,
        height=height,
        name="hair_growth",
        options={
            "level": fill_level,
            "hairColor": hair_color,
            "skinColor": skin_color,
            "shirtColor": shirt_color,
            "panelColor": panel_color,
            "renderFillLabel": play_flag(render_fill_label, "render_fill_label"),
            "labelColor": label_color,
            "labelFontSize": play_size(label_font_size, "label_font_size"),
            "titleText": title_text,
            "titleColor": title_color,
            "titleFontSize": play_size(title_font_size, "title_font_size"),
            "font": font,
            "target": target,
            "sway": play_flag(sway, "sway"),
            "draggable": play_flag(draggable, "draggable"),
            "animate": play_flag(animate, "animate"),
            "bgcol": bg_col,
        },
    )
