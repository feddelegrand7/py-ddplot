from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def pulse_grid(
    data,
    x,
    y,
    value,
    low="#E0FBFC",
    high="#0B525B",
    stroke="white",
    stroke_width=1,
    cell_padding=0.12,
    corner_radius=10,
    pulse=True,
    pulse_strength=0.18,
    show_values=True,
    digits=1,
    value_font_size=12,
    x_font_size=12,
    y_font_size=12,
    title=None,
    title_font_size=22,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="#0F172A",
    label_color="#F8FAFC",
    title_color="#F8FAFC",
    width=None,
    height=None,
) -> Widget:
    """Create a pulse grid.

    `pulse_grid()` creates a tiled grid where each cell color reflects a
    numeric value and the cells gently pulse according to their intensity.

    Parameters
    ----------
    data
        The data frame containing the grid coordinates and values.
    x
        The column name mapped to the grid columns.
    y
        The column name mapped to the grid rows.
    value
        The numeric column name mapped to tile intensity.
    low
        The low end color of the value scale. Defaults to '#E0FBFC'.
    high
        The high end color of the value scale. Defaults to '#0B525B'.
    stroke
        The border color of each tile. Defaults to 'white'.
    stroke_width
        Border width of each tile. Defaults to 1.
    cell_padding
        Space between tiles, from 0 to 0.9. Defaults to 0.12.
    corner_radius
        Corner radius of each tile. Defaults to 10.
    pulse
        Boolean. Whether to animate the tiles. Defaults to `TRUE`.
    pulse_strength
        Numeric multiplier controlling pulse amplitude. Defaults to 0.18.
    show_values
        Boolean. Whether to print values inside tiles. Defaults to `TRUE`.
    digits
        Number of digits used for in-cell labels. Defaults to 1.
    value_font_size
        Font size of in-cell labels. Defaults to 12.
    x_font_size
        Font size of the column labels. Defaults to 12.
    y_font_size
        Font size of the row labels. Defaults to 12.
    title
        Optional. The title of the plot.
    title_font_size
        Font size of the plot title. Defaults to 22.
    font
        The font family used in labels and title. Defaults to 'Verdana, Geneva,
        Tahoma, sans-serif'.
    bg_col
        Background color of the SVG. Defaults to '#0F172A'.
    label_color
        Color of the row and column labels. Defaults to '#F8FAFC'.
    title_color
        Color of the title. Defaults to '#F8FAFC'.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        A SVG pulse grid.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None or not all(_r.has_col(df, c) for c in (x, y, value)):
        raise ValueError("Please check that x, y and value belong to the specified data frame")
    if not _r.is_numeric(_r.col(df, value)):
        raise ValueError("The value column must be numeric")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    if cell_padding < 0 or cell_padding >= 1:
        raise ValueError("cell_padding must be between 0 and 0.99")
    if pulse_strength < 0:
        raise ValueError("pulse_strength must be non-negative")
    return Widget(
        data=df,
        scripts=ddplot_script("pulsegrid.js"),
        name="pulse_grid",
        options={
            "x": x,
            "y": y,
            "value": value,
            "low": low,
            "high": high,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "cellPadding": cell_padding,
            "cornerRadius": corner_radius,
            "pulse": pulse,
            "pulseStrength": pulse_strength,
            "showValues": show_values,
            "digits": digits,
            "valueFontSize": value_font_size,
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "labelColor": label_color,
            "titleColor": title_color,
            "width": width,
            "height": height,
        },
    )
