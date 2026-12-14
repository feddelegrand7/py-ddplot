"""create_bundesland_flag() and flag_bundeslaender(): the flags of the German states."""

from __future__ import annotations

import pandas as pd

from .. import _r
from .._r import MISSING
from .._widget import Widget
from .create_flag import _flag_key, _flag_match, _flag_widget

# The German Laender whose flags create_bundesland_flag() can draw: the second
# part of their ISO 3166-2 code, name, name in English, and other names it
# accepts (separated by ";"). The drawings live in js/bundeslandflags.js, keyed
# "de-" + code. Copied from the R package (R/create_bundesland_flag.R).
_BUNDESLAND_LINES = """
BW|Baden-Wuerttemberg|Baden-Wuerttemberg|bawue;bawu;land baden wuerttemberg;land baden wurttemberg
BY|Bayern|Bavaria|freistaat bayern;free state of bavaria
BE|Berlin|Berlin|land berlin
BB|Brandenburg|Brandenburg|land brandenburg
HB|Bremen|Bremen|freie hansestadt bremen;land bremen
HH|Hamburg|Hamburg|freie und hansestadt hamburg;hansestadt hamburg
HE|Hessen|Hesse|land hessen
MV|Mecklenburg-Vorpommern|Mecklenburg-Western Pomerania|mecklenburg west pomerania;meck pomm;meckpomm;land mecklenburg vorpommern
NI|Niedersachsen|Lower Saxony|nds;land niedersachsen
NW|Nordrhein-Westfalen|North Rhine-Westphalia|nrw;land nordrhein westfalen
RP|Rheinland-Pfalz|Rhineland-Palatinate|rlp;land rheinland pfalz
SL|Saarland|Saarland|
SN|Sachsen|Saxony|freistaat sachsen;free state of saxony
ST|Sachsen-Anhalt|Saxony-Anhalt|lsa;land sachsen anhalt
SH|Schleswig-Holstein|Schleswig-Holstein|land schleswig holstein
TH|Thueringen|Thuringia|freistaat thueringen;freistaat thuringen;free state of thuringia
"""

_PRETTY = {"Baden-Wuerttemberg": "Baden-W\u00fcrttemberg", "Thueringen": "Th\u00fcringen"}


def _bundesland_table():
    """(rows, keys): rows are dicts with name, name_en and iso; keys[i] lists
    the spellings accepted for row i."""
    rows, keys = [], []
    for line in _BUNDESLAND_LINES.strip().split("\n"):
        code, ascii_name, name_en, aliases = line.split("|")
        name, iso = _PRETTY.get(ascii_name, ascii_name), "DE-" + code
        name_en = _PRETTY.get(name_en, name_en)
        # _flag_key() drops the umlauts, so "ue", "u" and the umlaut all match
        spellings = [name, ascii_name, name_en, code, iso] + [a for a in aliases.split(";") if a]
        keys.append(_r.unique(_flag_key(v) for v in spellings))
        rows.append({"name": name, "name_en": name_en, "iso": iso})
    return rows, keys


def flag_bundeslaender() -> pd.DataFrame:
    """List the German states whose flags create_bundesland_flag() can draw

    Parameters
    ----------

    Returns
    -------
    pandas.DataFrame
        A data frame with one row per state (Bundesland) and the columns
        ``name`` (in German), ``name_en`` (in English) and ``iso`` (the ISO
        3166-2 code, such as ``"DE-HH"``), sorted by name.
    """
    rows, _ = _bundesland_table()
    order = _r.order([_flag_key(r["name"]) for r in rows])
    return pd.DataFrame([rows[i] for i in order], columns=["name", "name_en", "iso"])


def _bundesland_lookup(bundesland):
    """The row of a state from a name or a code."""
    if not isinstance(bundesland, str) or not bundesland.strip():
        raise ValueError("'bundesland' must be the name of a single German state, such as \"Hamburg\"")
    row, hint = _flag_match(_flag_key(bundesland), *_bundesland_table())
    if row is not None:
        return row
    raise ValueError('Unknown Bundesland "' + bundesland + '".' + hint
                     + " See flag_bundeslaender() for the list of German states.")


def create_bundesland_flag(
    bundesland=MISSING,
    flag_width=None,
    wave=True,
    wave_strength=1,
    wave_speed=1,
    pole=False,
    pole_color="#8a8f98",
    border_color=None,
    border_width=1,
    corner_radius=0,
    shadow=True,
    show_title=True,
    title_text=None,
    title_color="#333",
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    animate=True,
    bg_col="white",
    width=None,
    height=None,
) -> Widget:
    """Draw the flag of a German state

    Draws the flag of a German state (Bundesland) as an SVG graphic, in the
    same way as ``create_flag()`` does for countries: the flag waves gently in
    the wind and unfurls when it scrolls into view, and it can be drawn still,
    with a flagpole, rounded corners or a border.

    The flags of the 16 states are available. Use ``flag_bundeslaender()`` to
    list them with their codes.

    The flag is the state flag for general use (Landesflagge), not the one
    reserved for the authorities (Landesdienstflagge). It carries the coat of
    arms or an emblem only where the Landesflagge does: in Berlin, Brandenburg,
    Hamburg, Niedersachsen, Rheinland-Pfalz, Saarland and Sachsen-Anhalt.
    Bayern has two flags of equal rank, and the one with the white and blue
    lozenges is drawn. The flags have their usual proportions, and the outlines
    of the arms are slightly simplified.

    Parameters
    ----------
    bundesland
        The state: its name in German or in English (case, umlauts and
        punctuation are ignored, and common alternatives such as "NRW",
        "Meck-Pomm" or "Freistaat Bayern" are accepted) or its ISO 3166-2 code,
        with or without the country (e.g. "DE-HH" or "HH").
    flag_width
        Optional. The width of the flag in pixels. By default the flag fills
        the space available (up to 640 pixels).
    wave
        Boolean. Make the flag wave in the wind. Defaults to True.
    wave_strength
        How strongly the flag waves: 1 is a breeze, 2 a strong wind, 0 no
        waving. Defaults to 1.
    wave_speed
        The speed of the waves. Defaults to 1.
    pole
        Boolean. Hang the flag on a flagpole; when the flag comes into view it
        is raised to the top. Defaults to False.
    pole_color
        The colour of the flagpole. Defaults to "#8a8f98".
    border_color
        Optional. The colour of a border around the flag.
    border_width
        The width of the border, in pixels. Defaults to 1.
    corner_radius
        The radius of the corners of the flag, in pixels. Defaults to 0.
    shadow
        Boolean. Draw a soft shadow under the flag. Defaults to True.
    show_title
        Boolean. Write a caption below the flag. Defaults to True.
    title_text
        Optional. The caption. Defaults to the German name of the state.
    title_color
        The colour of the caption. Defaults to "#333".
    title_font_size
        The font size of the caption, a number or a CSS size such as "16px".
        Defaults to 16.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    animate
        Boolean. Unfurl the flag (or raise it, with ``pole = True``) when it
        first comes into view. Defaults to True.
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
    **Interactions.** - Hover the flag: the wind picks up.

    - Click the flag: a gust of wind.

    Examples
    --------
    >>> import ddplot
    >>> ddplot.create_bundesland_flag("Hamburg")

    >>> ddplot.create_bundesland_flag("Niedersachsen", pole=True)

    >>> ddplot.create_bundesland_flag("NRW", wave=False, border_color="#ccc")

    >>> ddplot.create_bundesland_flag("Bavaria", flag_width=300, title_text="Servus!")
    """
    if bundesland is MISSING:
        raise ValueError("'bundesland' is missing: give a German state, such as "
                         "create_bundesland_flag(\"Hamburg\")")
    state = _bundesland_lookup(bundesland)
    return _flag_widget(
        "create_bundesland_flag",
        scripts=["flagdata.js", "bundeslandflags.js"],
        code=state["iso"].lower(),
        label=state["name"],
        clicked={"bundesland": state["name"], "name_en": state["name_en"], "iso": state["iso"]},
        flag_width=flag_width,
        wave=wave,
        wave_strength=wave_strength,
        wave_speed=wave_speed,
        pole=pole,
        pole_color=pole_color,
        border_color=border_color,
        border_width=border_width,
        corner_radius=corner_radius,
        shadow=shadow,
        show_title=show_title,
        title_text=title_text,
        title_color=title_color,
        title_font_size=title_font_size,
        font=font,
        animate=animate,
        bg_col=bg_col,
        width=width,
        height=height,
    )
