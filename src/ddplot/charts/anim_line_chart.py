from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def anim_line_chart(
    data,
    x,
    y,
    curve="curveLinear",
    duration=5000,
    stroke="crimson",
    stroke_width=1.5,
    x_ticks=None,
    y_ticks=None,
    x_title=None,
    x_title_font_size=16,
    y_title=None,
    y_title_font_size=16,
    title=None,
    title_font_size=22,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="#CAD0D3",
    opacity=1,
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create an animated line chart

    Parameters
    ----------
    data
        The data frame containing the variables to consider.
    x
        The x-variable to consider. Must be a date variable in 'yyyy-mm-dd'
        format.
    y
        The y-variable to consider.
    curve
        Optional. The line's curve type to render. A complete list can be found
        here <https://github.com/d3/d3-shape#curves>. Defaults to
        'curveLinear'.
    duration
        The duration in Milliseconds of the animation. Defaults to 5000.
    stroke
        The color of the line. Defaults to 'crimson'.
    stroke_width
        The width of the line. Defaults to 1.5.
    x_ticks
        Optional. the number of x-axis ticks to consider.
    y_ticks
        Optional. The number of y-axis ticks to consider.
    x_title
        Optional. The title of the x-axis.
    x_title_font_size
        The font size of the x-axis title. Defaults to 16.
    y_title
        Optional. The title of the y-axis.
    y_title_font_size
        The font size of the y-axis title. Defaults to 16.
    title
        Optional. The title of the plot.
    title_font_size
        The font size of the plot title. Defaults to 22.
    font
        The font family to consider for the titles. Defaults to "Verdana,
        Geneva, Tahoma, sans-serif".
    bg_col
        The background color of the SVG. Defaults to "#CAD0D3" HEX color.
    opacity
        The color opacity of the bars (from 0 to 1). Defaults to 1.
    axis_col
        the color of the x and y axis. It includes the ticks, the labels and
        titles. Defaults to 'black'.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An animated SVG line chart.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    df = _r.as_df(data)
    if df is None or not _r.has_col(df, x) or not _r.has_col(df, y):
        raise ValueError("Please check that x and y belong to the specified data frame")
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=df,
        scripts=ddplot_script("animatedlinechart.js"),
        name="anim_line_chart",
        options={
            "x": x,
            "y": y,
            "curve": curve,
            "duration": duration,
            "xticks": x_ticks,
            "yticks": y_ticks,
            "xtitle": x_title,
            "ytitle": y_title,
            "title": title,
            "font": font,
            "stroke": stroke,
            "strokeWidth": stroke_width,
            "width": width,
            "height": height,
            "xtitleFontSize": x_title_font_size,
            "ytitleFontSize": y_title_font_size,
            "titleFontSize": title_font_size,
            "bgcol": bg_col,
            "opacity": opacity,
            "axisCol": axis_col,
        },
    )
