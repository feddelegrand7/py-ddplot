from __future__ import annotations

from .. import _r
from .._utils import ddplot_script
from .._widget import Widget


def animated_histogram(
    x,
    bins=30,
    duration=2000,
    delay=100,
    fill="crimson",
    x_font_size=10,
    y_font_size=10,
    x_ticks=None,
    y_ticks=None,
    x_title=None,
    x_title_font_size=16,
    y_title=None,
    y_title_font_size=16,
    title=None,
    title_font_size=22,
    stroke="crimson",
    stroke_width=None,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="#CAD0D3",
    opacity=1,
    axis_col="black",
    width=None,
    height=None,
) -> Widget:
    """Create an animated histogram.

    Parameters
    ----------
    x
        A list, array or Series of numbers.
    bins
        The number of bins to consider. Defaults to 30.
    duration
        The duration of the bars' transition in milliseconds. Defaults to 2000.
    delay
        The amount of time (in milliseconds) that precedes before triggering
        the appearance of each bar. Defaults to 100.
    fill
        The color of the bars. Defaults to 'crimson'.
    x_font_size
        the font size of the x-axis labels. Defaults to 10.
    y_font_size
        the font size of the y-axis labels. Defaults to 10.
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
    stroke
        The stroke color of the bars. Defaults to 'crimson'.
    stroke_width
        Optional. the stroke width of the bars.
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
        An animated SVG histogram.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.
    """
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    return Widget(
        data=None,
        scripts=ddplot_script("animatedhistogram.js"),
        name="animated_histogram",
        options={
            "x": _r.as_vec(x) if not isinstance(x, (int, float)) else x,
            "bins": bins,
            "fill": fill,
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
            "xFontSize": x_font_size,
            "yFontSize": y_font_size,
            "xtitleFontSize": x_title_font_size,
            "ytitleFontSize": y_title_font_size,
            "titleFontSize": title_font_size,
            "bgcol": bg_col,
            "opacity": opacity,
            "axisCol": axis_col,
            "duration": duration,
            "delay": delay,
        },
    )
