"""create_flag() and flag_countries(): a waving national flag."""

from __future__ import annotations

import math
import re

import pandas as pd

from .. import _r
from .._r import MISSING
from .._utils import ddplot_script, play_flag, play_font, play_size
from .._widget import Widget

# The countries whose flags create_flag() can draw: ISO 3166-1 alpha-2 code,
# alpha-3 code, name, and other names it accepts (separated by ";"). The
# drawings live in js/flagdata.js, keyed by the alpha-2 code (XK for Kosovo,
# which has no ISO code). Copied from the R package (R/create_flag.R).
_FLAG_COUNTRY_LINES = """
AF|AFG|Afghanistan|
AL|ALB|Albania|
DZ|DZA|Algeria|
AD|AND|Andorra|
AO|AGO|Angola|
AG|ATG|Antigua and Barbuda|antigua
AR|ARG|Argentina|
AM|ARM|Armenia|
AU|AUS|Australia|
AT|AUT|Austria|
AZ|AZE|Azerbaijan|
BS|BHS|Bahamas|the bahamas
BH|BHR|Bahrain|
BD|BGD|Bangladesh|
BB|BRB|Barbados|
BY|BLR|Belarus|
BE|BEL|Belgium|
BZ|BLZ|Belize|
BJ|BEN|Benin|
BT|BTN|Bhutan|
BO|BOL|Bolivia|plurinational state of bolivia
BA|BIH|Bosnia and Herzegovina|bosnia;bosnia herzegovina
BW|BWA|Botswana|
BR|BRA|Brazil|brasil
BN|BRN|Brunei|brunei darussalam
BG|BGR|Bulgaria|
BF|BFA|Burkina Faso|
BI|BDI|Burundi|
CV|CPV|Cabo Verde|cape verde
KH|KHM|Cambodia|
CM|CMR|Cameroon|
CA|CAN|Canada|
CF|CAF|Central African Republic|car
TD|TCD|Chad|
CL|CHL|Chile|
CN|CHN|China|people s republic of china;prc
CO|COL|Colombia|
KM|COM|Comoros|
CG|COG|Congo|republic of the congo;congo brazzaville
CD|COD|Democratic Republic of the Congo|dr congo;drc;congo kinshasa
CR|CRI|Costa Rica|
CI|CIV|Cote d'Ivoire|ivory coast
HR|HRV|Croatia|
CU|CUB|Cuba|
CY|CYP|Cyprus|
CZ|CZE|Czechia|czech republic
DK|DNK|Denmark|
DJ|DJI|Djibouti|
DM|DMA|Dominica|
DO|DOM|Dominican Republic|
EC|ECU|Ecuador|
EG|EGY|Egypt|
SV|SLV|El Salvador|
GQ|GNQ|Equatorial Guinea|
ER|ERI|Eritrea|
EE|EST|Estonia|
SZ|SWZ|Eswatini|swaziland
ET|ETH|Ethiopia|
FJ|FJI|Fiji|
FI|FIN|Finland|
FR|FRA|France|
GA|GAB|Gabon|
GM|GMB|Gambia|the gambia
GE|GEO|Georgia|
DE|DEU|Germany|deutschland
GH|GHA|Ghana|
GR|GRC|Greece|hellas
GD|GRD|Grenada|
GT|GTM|Guatemala|
GN|GIN|Guinea|
GW|GNB|Guinea-Bissau|
GY|GUY|Guyana|
HT|HTI|Haiti|
HN|HND|Honduras|
HU|HUN|Hungary|
IS|ISL|Iceland|
IN|IND|India|
ID|IDN|Indonesia|
IR|IRN|Iran|islamic republic of iran
IQ|IRQ|Iraq|
IE|IRL|Ireland|
IT|ITA|Italy|
JM|JAM|Jamaica|
JP|JPN|Japan|
JO|JOR|Jordan|
KZ|KAZ|Kazakhstan|
KE|KEN|Kenya|
KI|KIR|Kiribati|
XK|XKX|Kosovo|
KW|KWT|Kuwait|
KG|KGZ|Kyrgyzstan|kyrgyz republic
LA|LAO|Laos|lao people s democratic republic;lao pdr
LV|LVA|Latvia|
LB|LBN|Lebanon|
LS|LSO|Lesotho|
LR|LBR|Liberia|
LY|LBY|Libya|
LI|LIE|Liechtenstein|
LT|LTU|Lithuania|
LU|LUX|Luxembourg|
MG|MDG|Madagascar|
MW|MWI|Malawi|
MY|MYS|Malaysia|
MV|MDV|Maldives|
ML|MLI|Mali|
MT|MLT|Malta|
MH|MHL|Marshall Islands|
MR|MRT|Mauritania|
MU|MUS|Mauritius|
MX|MEX|Mexico|
FM|FSM|Micronesia|federated states of micronesia
MD|MDA|Moldova|republic of moldova
MC|MCO|Monaco|
MN|MNG|Mongolia|
ME|MNE|Montenegro|
MA|MAR|Morocco|
MZ|MOZ|Mozambique|
MM|MMR|Myanmar|burma
NA|NAM|Namibia|
NR|NRU|Nauru|
NP|NPL|Nepal|
NL|NLD|Netherlands|holland
NZ|NZL|New Zealand|aotearoa
NI|NIC|Nicaragua|
NE|NER|Niger|
NG|NGA|Nigeria|
KP|PRK|North Korea|democratic people s republic of korea;dprk
MK|MKD|North Macedonia|macedonia
NO|NOR|Norway|
OM|OMN|Oman|
PK|PAK|Pakistan|
PW|PLW|Palau|
PS|PSE|Palestine|state of palestine
PA|PAN|Panama|
PG|PNG|Papua New Guinea|
PY|PRY|Paraguay|
PE|PER|Peru|
PH|PHL|Philippines|
PL|POL|Poland|
PT|PRT|Portugal|
QA|QAT|Qatar|
RO|ROU|Romania|
RU|RUS|Russia|russian federation
RW|RWA|Rwanda|
KN|KNA|Saint Kitts and Nevis|st kitts and nevis;saint kitts;st kitts
LC|LCA|Saint Lucia|st lucia
VC|VCT|Saint Vincent and the Grenadines|st vincent and the grenadines;saint vincent;st vincent
WS|WSM|Samoa|
SM|SMR|San Marino|
ST|STP|Sao Tome and Principe|sao tome
SA|SAU|Saudi Arabia|ksa
SN|SEN|Senegal|
RS|SRB|Serbia|
SC|SYC|Seychelles|
SL|SLE|Sierra Leone|
SG|SGP|Singapore|
SK|SVK|Slovakia|slovak republic
SI|SVN|Slovenia|
SB|SLB|Solomon Islands|
SO|SOM|Somalia|
ZA|ZAF|South Africa|rsa
KR|KOR|South Korea|republic of korea;korea
SS|SSD|South Sudan|
ES|ESP|Spain|espana
LK|LKA|Sri Lanka|
SD|SDN|Sudan|
SR|SUR|Suriname|surinam
SE|SWE|Sweden|
CH|CHE|Switzerland|swiss confederation
SY|SYR|Syria|syrian arab republic
TW|TWN|Taiwan|
TJ|TJK|Tajikistan|
TZ|TZA|Tanzania|united republic of tanzania
TH|THA|Thailand|
TL|TLS|Timor-Leste|east timor
TG|TGO|Togo|
TO|TON|Tonga|
TT|TTO|Trinidad and Tobago|trinidad
TN|TUN|Tunisia|
TR|TUR|Turkiye|turkey
TM|TKM|Turkmenistan|
TV|TUV|Tuvalu|
UG|UGA|Uganda|
UA|UKR|Ukraine|
AE|ARE|United Arab Emirates|uae;emirates
GB|GBR|United Kingdom|uk;great britain;britain;united kingdom of great britain and northern ireland
US|USA|United States|united states of america;america
UY|URY|Uruguay|
UZ|UZB|Uzbekistan|
VU|VUT|Vanuatu|
VA|VAT|Vatican City|holy see;vatican
VE|VEN|Venezuela|
VN|VNM|Vietnam|viet nam
YE|YEM|Yemen|
ZM|ZMB|Zambia|
ZW|ZWE|Zimbabwe|
"""

# Names, codes and accepted spellings that create_flag() refuses.
_FLAG_UNAVAILABLE = ("israel", "il", "isr", "state of israel")

_ACCENTS = str.maketrans(
    "\u00e0\u00e1\u00e2\u00e3\u00e4\u00e5\u00e7\u00e8\u00e9\u00ea\u00eb\u00ec\u00ed"
    "\u00ee\u00ef\u00f1\u00f2\u00f3\u00f4\u00f5\u00f6\u00f9\u00fa\u00fb\u00fc\u00fd",
    "aaaaaaceeeeiiiinooooouuuuy",
)

_PRETTY = {
    "CI": "C\u00f4te d'Ivoire",
    "ST": "S\u00e3o Tom\u00e9 and Pr\u00edncipe",
    "TR": "T\u00fcrkiye",
}


def _flag_key(x: str) -> str:
    """Lower case, accents removed, "&" read as "and", punctuation as spaces."""
    x = str(x).lower().translate(_ACCENTS)
    x = x.replace("&", " and ")
    x = re.sub(r"[^a-z0-9]+", " ", x)
    x = x.strip()
    return re.sub(r"^the ", "", x)


def _flag_table():
    """(rows, keys): rows are dicts with iso2, iso3 and name; keys[i] lists
    the spellings accepted for row i."""
    rows, keys = [], []
    for line in _FLAG_COUNTRY_LINES.strip().split("\n"):
        parts = line.split("|")
        iso2, iso3, name = parts[0], parts[1], parts[2]
        aliases = parts[3].split(";") if len(parts) >= 4 and parts[3] else []
        keys.append(_r.unique(_flag_key(v) for v in [name, iso2, iso3] + aliases))
        rows.append({"iso2": iso2, "iso3": iso3, "name": _PRETTY.get(iso2, name)})
    return rows, keys


def flag_countries() -> pd.DataFrame:
    """List the countries whose flags create_flag() can draw

    Parameters
    ----------

    Returns
    -------
    pandas.DataFrame
        A data frame with one row per country and the columns ``name``,
        ``iso2`` and ``iso3`` (ISO 3166-1 alpha-2 and alpha-3 codes; Kosovo,
        which has none, uses ``"XK"`` and ``"XKX"``), sorted by name.
    """
    rows, _ = _flag_table()
    order = _r.order([_flag_key(r["name"]) for r in rows])
    return pd.DataFrame({
        "name": [rows[i]["name"] for i in order],
        "iso2": [rows[i]["iso2"] for i in order],
        "iso3": [rows[i]["iso3"] for i in order],
    })


def _approx_contains(pattern: str, text: str, k: int) -> bool:
    """agrep(): does some substring of ``text`` lie within Levenshtein
    distance ``k`` of ``pattern``? (Sellers' algorithm.)"""
    m = len(pattern)
    prev = list(range(m + 1))  # column for the empty text prefix
    best = prev[m]
    for ch in text:
        cur = [0]  # a match may start anywhere in the text
        for i in range(1, m + 1):
            cost = 0 if pattern[i - 1] == ch else 1
            cur.append(min(prev[i - 1] + cost, prev[i] + 1, cur[i - 1] + 1))
        prev = cur
        best = min(best, prev[m])
        if best <= k:
            return True
    return best <= k


def _flag_lookup(country_name):
    """The row of a country from a name or a code."""
    if not isinstance(country_name, str) or not country_name.strip():
        raise ValueError("'country_name' must be a single country name, such as \"algeria\"")
    key = _flag_key(country_name)
    if key in _FLAG_UNAVAILABLE:
        raise ValueError("The flag of Israel is not available in ddplot.")
    rows, keys = _flag_table()
    row, hint = _flag_match(key, rows, keys)
    if row is not None:
        return row
    raise ValueError('Unknown country "' + country_name + '".' + hint
                     + " See flag_countries() for the list of countries.")


def _flag_match(key, rows, keys):
    """(row, hint): the row that ``key`` belongs to or, failing that, None and
    a hint with the closest names."""
    hits = [i for i, k in enumerate(keys) if key in k]
    if len(hits) == 1:
        return rows[hits[0]], ""
    all_keys = [k for ks in keys for k in ks]
    owner = [i for i, ks in enumerate(keys) for _ in ks]
    # agrep(key, all_keys, max.distance = 0.15): a fraction of the pattern length
    max_dist = math.ceil(0.15 * len(key))
    near = _r.unique(o for o, k in zip(owner, all_keys) if _approx_contains(key, k, max_dist))
    if not near:
        near = _r.unique(o for o, k in zip(owner, all_keys) if key in k)
    hint = ""
    if near:
        hint = " Did you mean " + ", ".join('"' + rows[i]["name"] + '"' for i in near[:3]) + "?"
    return None, hint


def create_flag(
    country_name=MISSING,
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
    """Draw the flag of a country

    Draws the national flag of a country as an SVG graphic. By default the flag
    waves gently in the wind, with light and shade on its folds, and unfurls
    when it scrolls into view. It can also be drawn still, with a flagpole,
    rounded corners or a border.

    The flags of 196 countries are available: the members of the United
    Nations, its two observer states (the Holy See and Palestine), Kosovo and
    Taiwan. The flag of Israel is not available. Use ``flag_countries()`` to
    list the countries and their codes.

    Flags are drawn with their official proportions and colours. Simple emblems
    (stars, crescents, suns, crosses, the maple leaf, the Union Flag, the
    taegeuk...) are drawn faithfully, while detailed coats of arms and seals
    (Mexico, Spain, Portugal, Ecuador...) are simplified.

    Parameters
    ----------
    country_name
        The country: its name in English (case, accents and punctuation are
        ignored, and common alternatives such as "usa", "uk", "ivory coast" or
        "turkey" are accepted) or its ISO 3166-1 alpha-2 or alpha-3 code (e.g.
        "DZ" or "DZA").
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
        Optional. The caption. Defaults to the name of the country.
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
    >>> ddplot.create_flag("algeria")

    >>> ddplot.create_flag("Japan", wave=False, border_color="#ccc")

    >>> ddplot.create_flag("BR", pole=True, wave_strength=1.5)

    >>> ddplot.create_flag("south korea", flag_width=300, corner_radius=8,
    ...             title_text="Republic of Korea")
    """
    if country_name is MISSING:
        raise ValueError("'country_name' is missing: give a country, such as create_flag(\"algeria\")")
    country = _flag_lookup(country_name)
    return _flag_widget(
        "create_flag",
        scripts=["flagdata.js"],
        code=country["iso2"].lower(),
        label=country["name"],
        clicked={"country": country["name"], "iso2": country["iso2"], "iso3": country["iso3"]},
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


def _flag_widget(fun, scripts, code, label, clicked, flag_width, wave, wave_strength, wave_speed,
                 pole, pole_color, border_color, border_width, corner_radius, shadow, show_title,
                 title_text, title_color, title_font_size, font, animate, bg_col, width, height) -> Widget:
    """The widget behind create_flag() and create_bundesland_flag(). ``scripts``
    are the files that define the drawing ``code``, ``label`` is the default
    caption and ``clicked`` is what Shiny receives when the flag is clicked."""
    font = play_font(font)

    def flag_number(x, name, lo=0):
        if not _r.is_number(x) or _r.is_na(x) or x < lo:
            raise ValueError("'" + name + "' must be a number of at least " + _r.num_str(lo))
        return x

    show_title = play_flag(show_title, "show_title")
    if title_text is not None and not isinstance(title_text, str):
        raise ValueError("'title_text' must be a single string")
    title = None if not show_title else (label if title_text is None else title_text)
    return Widget(
        data=None,
        scripts=ddplot_script(["playkit.js"] + scripts + ["flag.js"]),
        width=width,
        height=height,
        name=fun,
        options={
            "code": code,
            "name": label,
            "clicked": clicked,
            "flagWidth": play_size(flag_width, "flag_width"),
            "wave": play_flag(wave, "wave"),
            "waveStrength": flag_number(wave_strength, "wave_strength"),
            "waveSpeed": flag_number(wave_speed, "wave_speed"),
            "pole": play_flag(pole, "pole"),
            "poleColor": pole_color,
            "borderColor": border_color,
            "borderWidth": flag_number(border_width, "border_width"),
            "cornerRadius": flag_number(corner_radius, "corner_radius"),
            "shadow": play_flag(shadow, "shadow"),
            "titleText": title,
            "titleColor": title_color,
            "titleFontSize": play_size(title_font_size, "title_font_size"),
            "font": font,
            "animate": play_flag(animate, "animate"),
            "bgcol": bg_col,
        },
    )
