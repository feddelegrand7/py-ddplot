from __future__ import annotations

from .._utils import play_flag, play_font, play_level, play_script, play_size, play_target
from .._widget import Widget


def nose_growth(
    fill_level=0.5,
    skin_color="#f3c9a8",
    hair_color="#c0622f",
    shirt_color="#27365c",
    panel_color="#e3f1ea",
    render_fill_label=True,
    label_color="#333",
    label_font_size=None,
    title_text="Nose growth",
    title_color="#333",
    title_font_size=14,
    font="Verdana, Geneva, Tahoma, sans-serif",
    target=None,
    leaves=True,
    bird=True,
    sway=True,
    draggable=False,
    animate=True,
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Show a level as a nose that grows longer and longer

    Draws a person in profile whose nose grows with a level between 0 and 1,
    like the nose of a teller of tall tales: a small nose at 0 and a nose that
    reaches across the chart at 1. A twig with leaves sprouts from a long nose
    and a bird lands on the longest one, while the person looks more and more
    nervous (a wavy mouth, raised brows, a blush and a drop of sweat). When the
    chart scrolls into view, the nose grows from its smallest size to the level
    while the percentage above the portrait counts up and the current stage
    ("Honest", "Little fib", "White lie", "Tall tale", "Whopper", "Pants on
    fire") is written under it.

    Parameters
    ----------
    fill_level
        A number between 0 and 1: how long the nose is (values outside are
        clamped). Defaults to 0.5.
    skin_color
        The colour of the skin. Defaults to "#f3c9a8".
    hair_color
        The colour of the hair and the eyebrow. Defaults to "#c0622f".
    shirt_color
        The colour of the stripes of the top. Defaults to "#27365c".
    panel_color
        The colour of the card behind the portrait. Defaults to "#e3f1ea"; use
        ``None`` for no card.
    render_fill_label
        Boolean. Show the percentage and the stage above the portrait. Defaults
        to True.
    label_color
        The colour of the percentage, the stage, the target and the speech
        bubble. Defaults to "#333".
    label_font_size
        Optional. The font size of the percentage, a number or a CSS size such
        as "16px". By default it grows with the chart.
    title_text
        Optional. A caption below the portrait. Defaults to "Nose growth"; use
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
        nose at that length, with a label above its tip.
    leaves
        Boolean. Let a twig with leaves sprout from the nose above 62 percent.
        Defaults to True.
    bird
        Boolean. Let a bird land on the nose above 92 percent. Defaults to
        True.
    sway
        Boolean. Let the ponytail, the twig and the bird move gently and the
        person breathe and blink. Defaults to True.
    draggable
        Boolean. Let the viewer change the level by dragging or with the arrow
        keys. Defaults to False.
    animate
        Boolean. Grow the nose when the chart first comes into view. Defaults
        to True.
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
    **Interactions.** - Move the mouse across the chart: the eye follows it.

    - Hover the portrait: the nose twitches.
    - Click the portrait: the nose wobbles, the ponytail swings, the bird hops
      and the person protests in a speech bubble.
    - With ``draggable = True``, drag right to grow the nose and left to shrink
      it (the tip follows the mouse), or focus the chart (click it or press
      Tab) and use the arrow keys (1 percent per press, 10 with Shift).

    Examples
    --------
    >>> import ddplot
    >>> ddplot.nose_growth(fill_level=1)

    >>> ddplot.nose_growth(0.3, target=0.7, title_text="Claims not yet fact-checked")

    >>> ddplot.nose_growth(
    ...   fill_level=0.55,
    ...   skin_color="#8d5a3b",
    ...   hair_color="#1f1a17",
    ...   shirt_color="#c0392b",
    ...   panel_color="#fdf1e3",
    ...   draggable=True,
    ...   title_text="Drag the nose"
    ... )
    """
    fill_level = play_level(fill_level)
    target = play_target(target)
    font = play_font(font)
    for nm, v in (("skin_color", skin_color), ("hair_color", hair_color), ("shirt_color", shirt_color)):
        if not isinstance(v, str):
            raise ValueError("'" + nm + "' must be a single colour")
    if panel_color is not None and not isinstance(panel_color, str):
        raise ValueError("'panel_color' must be a single colour or NULL")
    return Widget(
        data=None,
        scripts=play_script("nosegrowth.js"),
        width=width,
        height=height,
        name="nose_growth",
        options={
            "level": fill_level,
            "skinColor": skin_color,
            "hairColor": hair_color,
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
            "leaves": play_flag(leaves, "leaves"),
            "bird": play_flag(bird, "bird"),
            "sway": play_flag(sway, "sway"),
            "draggable": play_flag(draggable, "draggable"),
            "animate": play_flag(animate, "animate"),
            "bgcol": bg_col,
        },
    )
