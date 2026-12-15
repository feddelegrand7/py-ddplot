"""ddplot: create D3 based SVG graphics.

Every chart function returns a
:class:`~ddplot.Widget`, displayed automatically in Jupyter; use
``widget.show()`` to open it in a browser or ``widget.save("chart.html")`` to
write a standalone HTML file.
"""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

from ._widget import Widget

if TYPE_CHECKING:  # for IDEs and type checkers; at run time they load lazily
    from .charts.anim_line_chart import anim_line_chart as anim_line_chart
    from .charts.animated_histogram import animated_histogram as animated_histogram
    from .charts.area_band import area_band as area_band
    from .charts.area_chart import area_chart as area_chart
    from .charts.bar_chart import bar_chart as bar_chart
    from .charts.bar_chart_race import bar_chart_race as bar_chart_race
    from .charts.beeswarm_plot import beeswarm_plot as beeswarm_plot
    from .charts.box_plot import box_plot as box_plot
    from .charts.bubble_race import bubble_race as bubble_race
    from .charts.bullet_chart import bullet_chart as bullet_chart
    from .charts.bump_chart import bump_chart as bump_chart
    from .charts.calendar_heatmap import calendar_heatmap as calendar_heatmap
    from .charts.candlestick_chart import candlestick_chart as candlestick_chart
    from .charts.chord_diagram import chord_diagram as chord_diagram
    from .charts.circle_packing import circle_packing as circle_packing
    from .charts.create_bundesland_flag import create_bundesland_flag as create_bundesland_flag
    from .charts.create_flag import create_flag as create_flag
    from .charts.crowd_chart import crowd_chart as crowd_chart
    from .charts.density_plot import density_plot as density_plot
    from .charts.donut_race import donut_race as donut_race
    from .charts.dumbbell_chart import dumbbell_chart as dumbbell_chart
    from .charts.create_bundesland_flag import flag_bundeslaender as flag_bundeslaender
    from .charts.create_flag import flag_countries as flag_countries
    from .charts.flame import flame as flame
    from .charts.flower import flower as flower
    from .charts.funnel_chart import funnel_chart as funnel_chart
    from .charts.gantt_chart import gantt_chart as gantt_chart
    from .charts.gauge_chart import gauge_chart as gauge_chart
    from .charts.glass_fill import glass_fill as glass_fill
    from .charts.hair_growth import hair_growth as hair_growth
    from .charts.heart_fill import heart_fill as heart_fill
    from .charts.heatmap_chart import heatmap_chart as heatmap_chart
    from .charts.hexbin_plot import hexbin_plot as hexbin_plot
    from .charts.histogram import histogram as histogram
    from .charts.horz_bar_chart import horz_bar_chart as horz_bar_chart
    from .charts.horz_lollipop import horz_lollipop as horz_lollipop
    from .charts.likert_chart import likert_chart as likert_chart
    from .charts.line_chart import line_chart as line_chart
    from .charts.line_race import line_race as line_race
    from .charts.liquid_chart import liquid_chart as liquid_chart
    from .charts.lollipop_chart import lollipop_chart as lollipop_chart
    from .charts.mosaic_chart import mosaic_chart as mosaic_chart
    from .charts.muscle_growth import muscle_growth as muscle_growth
    from .charts.network_graph import network_graph as network_graph
    from .charts.nose_growth import nose_growth as nose_growth
    from .charts.parliament_chart import parliament_chart as parliament_chart
    from .charts.pie_chart import pie_chart as pie_chart
    from .charts.plant_growth import plant_growth as plant_growth
    from .charts.pulse_grid import pulse_grid as pulse_grid
    from .charts.radar_chart import radar_chart as radar_chart
    from .charts.radial_bar_chart import radial_bar_chart as radial_bar_chart
    from .charts.radial_bar_race import radial_bar_race as radial_bar_race
    from .charts.ridgeline_plot import ridgeline_plot as ridgeline_plot
    from .charts.rose_chart import rose_chart as rose_chart
    from .charts.sankey_diagram import sankey_diagram as sankey_diagram
    from .charts.scatter_plot import scatter_plot as scatter_plot
    from .charts.slope_chart import slope_chart as slope_chart
    from .charts.stacked_area_chart import stacked_area_chart as stacked_area_chart
    from .charts.streamgraph import streamgraph as streamgraph
    from .charts.sunburst_chart import sunburst_chart as sunburst_chart
    from .charts.treemap_chart import treemap_chart as treemap_chart
    from .charts.treemap_race import treemap_race as treemap_race
    from .charts.violin_plot import violin_plot as violin_plot
    from .charts.waffle_chart import waffle_chart as waffle_chart
    from .charts.waterfall_chart import waterfall_chart as waterfall_chart

__version__ = "1.0.1"

# function -> module of ddplot.charts
_FUNCTIONS = {
    "anim_line_chart": "anim_line_chart",
    "animated_histogram": "animated_histogram",
    "area_band": "area_band",
    "area_chart": "area_chart",
    "bar_chart": "bar_chart",
    "bar_chart_race": "bar_chart_race",
    "beeswarm_plot": "beeswarm_plot",
    "box_plot": "box_plot",
    "bubble_race": "bubble_race",
    "bullet_chart": "bullet_chart",
    "bump_chart": "bump_chart",
    "calendar_heatmap": "calendar_heatmap",
    "candlestick_chart": "candlestick_chart",
    "chord_diagram": "chord_diagram",
    "circle_packing": "circle_packing",
    "create_bundesland_flag": "create_bundesland_flag",
    "create_flag": "create_flag",
    "crowd_chart": "crowd_chart",
    "density_plot": "density_plot",
    "donut_race": "donut_race",
    "dumbbell_chart": "dumbbell_chart",
    "flag_bundeslaender": "create_bundesland_flag",
    "flag_countries": "create_flag",
    "flame": "flame",
    "flower": "flower",
    "funnel_chart": "funnel_chart",
    "gantt_chart": "gantt_chart",
    "gauge_chart": "gauge_chart",
    "glass_fill": "glass_fill",
    "hair_growth": "hair_growth",
    "heart_fill": "heart_fill",
    "heatmap_chart": "heatmap_chart",
    "hexbin_plot": "hexbin_plot",
    "histogram": "histogram",
    "horz_bar_chart": "horz_bar_chart",
    "horz_lollipop": "horz_lollipop",
    "likert_chart": "likert_chart",
    "line_chart": "line_chart",
    "line_race": "line_race",
    "liquid_chart": "liquid_chart",
    "lollipop_chart": "lollipop_chart",
    "mosaic_chart": "mosaic_chart",
    "muscle_growth": "muscle_growth",
    "network_graph": "network_graph",
    "nose_growth": "nose_growth",
    "parliament_chart": "parliament_chart",
    "pie_chart": "pie_chart",
    "plant_growth": "plant_growth",
    "pulse_grid": "pulse_grid",
    "radar_chart": "radar_chart",
    "radial_bar_chart": "radial_bar_chart",
    "radial_bar_race": "radial_bar_race",
    "ridgeline_plot": "ridgeline_plot",
    "rose_chart": "rose_chart",
    "sankey_diagram": "sankey_diagram",
    "scatter_plot": "scatter_plot",
    "slope_chart": "slope_chart",
    "stacked_area_chart": "stacked_area_chart",
    "streamgraph": "streamgraph",
    "sunburst_chart": "sunburst_chart",
    "treemap_chart": "treemap_chart",
    "treemap_race": "treemap_race",
    "violin_plot": "violin_plot",
    "waffle_chart": "waffle_chart",
    "waterfall_chart": "waterfall_chart",
}

__all__ = ["Widget", *sorted(_FUNCTIONS)]


def __getattr__(name):
    module = _FUNCTIONS.get(name)
    if module is None:
        raise AttributeError("module 'ddplot' has no attribute %r" % name)
    fun = getattr(importlib.import_module("ddplot.charts." + module), name)
    globals()[name] = fun
    return fun


def __dir__():
    return sorted(set(globals()) | set(__all__))
