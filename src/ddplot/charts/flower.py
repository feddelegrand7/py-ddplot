from __future__ import annotations

from .._r import MISSING, as_vec, is_na, is_number, r_str
from .._utils import dd_palette_long, play_flag, play_font, play_script, play_size
from .._widget import Widget


def flower(
    petal_count=6,
    petal_length=None,
    petal_width=None,
    petal_color=MISSING,
    petal_stroke=None,
    center_radius=None,
    center_color="#f6c445",
    center_stroke="#e09a1a",
    center_text=None,
    center_text_size=16,
    center_text_color="#222",
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    rotation_speed=MISSING,
    width=None,
    height=None,
    petal_values=None,
    petal_labels=None,
    value_suffix="",
    layers=2,
    stamens=True,
    pluck=True,
    bloom=True,
    title_text=None,
    title_color=None,
    title_font_size=14,
) -> Widget:
    """Draw a blooming flower, or a flower chart

    Draws a flower that blooms when it scrolls into view (the petals unfold one
    after the other) and then turns slowly. The petals have soft gradients, a
    second ring of petals sits behind them and the centre is covered with
    stamens laid out on a golden-angle spiral. Petals can be plucked: "loves
    me, loves me not".

    With ``petal_values``, the flower becomes a small chart: there is one petal
    per value, its length is proportional to the value, the petals are labelled
    with ``petal_labels`` and hovering a petal shows its value and share of the
    total.

    Parameters
    ----------
    petal_count
        The number of petals. Defaults to 6. Ignored when ``petal_values`` is
        given.
    petal_length
        Optional. The length of the petals (the longest one with
        ``petal_values``) in pixels. By default the flower fills the space
        available.
    petal_width
        Optional. The width of the petals in pixels. By default it depends on
        their length and number.
    petal_color
        The colour of the petals: one colour, or one per petal (recycled).
        Defaults to "#ff8ab7", or to the ddplot palette with ``petal_values``.
    petal_stroke
        Optional. The outline colour of the petals. By default a darker shade
        of each petal colour is used.
    center_radius
        Optional. The radius of the centre in pixels. By default it is a fifth
        of the petal length.
    center_color
        The colour of the centre. Defaults to "#f6c445".
    center_stroke
        The outline colour of the centre (and the colour of the stamens).
        Defaults to "#e09a1a".
    center_text
        Optional. A text written in the centre (e.g. a number).
    center_text_size
        The font size of the centre text. Defaults to 16.
    center_text_color
        The colour of the centre text. Defaults to "#222".
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    rotation_speed
        The speed of rotation, in degrees per 20 milliseconds (0 to stop it).
        Defaults to 0.5, or to 0 with ``petal_values``.
    width
        Optional. The width of the chart.
    height
        Optional. The height of the chart.
    petal_values
        Optional. A list of numbers: one petal per value, with a length
        proportional to the value.
    petal_labels
        Optional. A list of labels for the petals (with ``petal_values``),
        written at their tips and in the tooltips.
    value_suffix
        A text added after the values in the tooltips, such as " pts". Defaults
        to "".
    layers
        The number of rings of petals: 1, or 2 (the default) for a second,
        darker ring behind the first. Ignored with ``petal_values``.
    stamens
        Boolean. Draw the stamens on the centre. Defaults to True.
    pluck
        Boolean. Let the viewer pluck the petals by clicking them. Defaults to
        True.
    bloom
        Boolean. Unfold the petals when the flower first comes into view.
        Defaults to True.
    title_text
        Optional. A caption below the flower.
    title_color
        Optional. The colour of the caption.
    title_font_size
        The font size of the caption. Defaults to 14.

    Returns
    -------
    ddplot.Widget
        An r2d3 htmlwidget.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** - Hover the flower: it stops turning and the petal under
    the mouse grows slightly (with ``petal_values``, a tooltip shows its value
    and share).

    - Click a petal to pluck it: it falls to the ground and the flower says
      "loves me" or "loves me not". When the last petal is plucked, the verdict
      is shown and the flower grows back. Click the centre to make every petal
      grow back. With ``petal_values``, clicking a petal highlights it instead
      (click it again to clear).

    Examples
    --------
    >>> import ddplot
    >>> ddplot.flower(
    ...   petal_count=5,
    ...   petal_color="plum",
    ...   rotation_speed=1.5
    ... )

    >>> ddplot.flower(petal_count=12, petal_color="#efb118", center_color="#5b3a29",
    ...   center_stroke="#3b2416", center_text="12", center_text_color="white")

    >>> ddplot.flower(
    ...   petal_values=[8, 6, 9, 4, 7],
    ...   petal_labels=["Speed", "Power", "Skill", "Luck", "Focus"],
    ...   title_text="Player profile"
    ... )
    """
    font = play_font(font)
    if petal_values is not None:
        vals = as_vec(petal_values)
        if not vals or not all(is_number(v) and not is_na(v) for v in vals) or any(v < 0 for v in vals):
            raise ValueError("'petal_values' must be a vector of non-negative numbers")
        if petal_labels is not None and len(as_vec(petal_labels)) != len(vals):
            raise ValueError("'petal_labels' must have one label per value of 'petal_values'")
        if petal_color is MISSING:
            petal_color = dd_palette_long(len(vals))
        if rotation_speed is MISSING:
            rotation_speed = 0
    elif not is_number(petal_count) or is_na(petal_count) or petal_count < 1:
        raise ValueError("'petal_count' must be a positive number")
    if petal_color is MISSING:
        petal_color = "#ff8ab7"
    if rotation_speed is MISSING:
        rotation_speed = 0.5
    if not is_number(rotation_speed) or is_na(rotation_speed):
        raise ValueError("'rotation_speed' must be a number")
    return Widget(
        data=None,
        scripts=play_script("flower.js"),
        width=width,
        height=height,
        name="flower",
        options={
            "petalCount": petal_count,
            "petalLength": play_size(petal_length, "petal_length"),
            "petalWidth": play_size(petal_width, "petal_width"),
            "petalColor": [r_str(c) for c in as_vec(petal_color)],
            "petalStroke": petal_stroke,
            "centerRadius": play_size(center_radius, "center_radius"),
            "centerColor": center_color,
            "centerStroke": center_stroke,
            "centerText": None if center_text is None else r_str(center_text),
            "centerTextSize": play_size(center_text_size, "center_text_size"),
            "centerTextColor": center_text_color,
            "font": font,
            "bgcol": bg_col,
            "rotationSpeed": rotation_speed,
            "petalValues": None if petal_values is None else [float(v) for v in as_vec(petal_values)],
            "petalLabels": None if petal_labels is None else [r_str(v) for v in as_vec(petal_labels)],
            "valueSuffix": value_suffix,
            "layers": layers,
            "stamens": play_flag(stamens, "stamens"),
            "pluck": play_flag(pluck, "pluck"),
            "bloom": play_flag(bloom, "bloom"),
            "titleText": title_text,
            "titleColor": title_color,
            "titleFontSize": play_size(title_font_size, "title_font_size"),
        },
    )
