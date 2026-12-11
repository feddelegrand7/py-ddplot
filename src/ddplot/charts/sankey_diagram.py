from __future__ import annotations

import numpy as np
import pandas as pd

from .. import _r
from .._utils import (chart_script, ck_col, ck_colors, ck_df, ck_flag, ck_font,
                      ck_num, ck_string, match_arg)
from .._widget import Widget


def sankey_diagram(
    data,
    source,
    target,
    value=None,
    colors=None,
    link_color=("source", "target", "gradient", "grey"),
    align=("justify", "left", "right", "center"),
    node_width=14,
    node_padding=12,
    link_opacity=0.4,
    show_values=True,
    value_format=",.0f",
    label_font_size=11,
    draggable=True,
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    width=None,
    height=None,
) -> Widget:
    """Create a Sankey diagram

    Draws flows between nodes as bands whose width is proportional to their
    value: each node is a bar as tall as the largest of what flows into it and
    out of it, and the nodes are laid out in columns from left to right. Use it
    for budgets, energy balances, user journeys or any process where quantities
    split and merge. The flows must not form a cycle.

    Parameters
    ----------
    data
        A data frame with one row per flow.
    source
        The names of the columns giving the start and the end of each flow.
    target
        The names of the columns giving the start and the end of each flow.
    value
        Optional. The name of a numeric column giving the size of each flow.
        When ``None``, each row counts as 1. Rows with the same source and
        target are added up.
    colors
        Optional. Colours of the nodes: one per node (in order of appearance)
        or a dict matched to the node names.
    link_color
        How to colour the flows: ``"source"`` (the default), ``"target"``,
        ``"gradient"`` (from the source colour to the target colour) or
        ``"grey"``.
    align
        How to place the nodes in columns: ``"justify"`` (the default; the end
        nodes go to the right edge), ``"left"``, ``"right"`` or ``"center"``.
    node_width
        The width of the nodes in pixels. Defaults to 14.
    node_padding
        The vertical gap between nodes in pixels. Defaults to 12.
    link_opacity
        The opacity of the flows. Defaults to 0.4.
    show_values
        Boolean. Write the value of each node under its name. Defaults to True.
    value_format
        A d3 format for the values. Defaults to ",.0f".
    label_font_size
        The font size of the node labels. Defaults to 11.
    draggable
        Boolean. Let the viewer drag the nodes up and down. Defaults to True.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Let the flows run in when the chart is drawn. Defaults to
        True.
    title
        Optional. The title of the chart.
    title_font_size
        The font size of the title. Defaults to 16.
    font
        The font family. Defaults to "Verdana, Geneva, Tahoma, sans-serif".
    bg_col
        The background colour. Defaults to "white".
    text_col
        The colour of the text. Defaults to "#333333".
    width
        Optional. The size of the chart.
    height
        Optional. The size of the chart.

    Returns
    -------
    ddplot.Widget
        An r2d3 htmlwidget.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Interactions.** Hover a flow to see its value and its share of the source
    and the target; hover a node to highlight everything that flows into it and
    out of it. Drag a node up or down to untangle the diagram (``draggable``).
    The flows run from left to right when the chart is drawn.
    """
    data = ck_df(data)
    ck_col(data, source, "source")
    ck_col(data, target, "target")
    ck_col(data, value, "value", numeric=True, null_ok=True)
    link_color = match_arg(link_color, ["source", "target", "gradient", "grey"], "link_color")
    align = match_arg(align, ["justify", "left", "right", "center"], "align")
    ck_num(node_width, "node_width", 1)
    ck_num(node_padding, "node_padding", 0)
    ck_num(link_opacity, "link_opacity", 0, 1)
    ck_num(label_font_size, "label_font_size", 1)
    for a, val in (("show_values", show_values), ("draggable", draggable), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_string(value_format, "value_format", null_ok=False)
    font = ck_font(font)
    src, tgt = _r.col(data, source), _r.col(data, target)
    s = _r.as_character(src)
    t = _r.as_character(tgt)
    v = np.ones(len(data)) if value is None else _r.as_numeric(_r.col(data, value))
    keep = [s[i] is not None and t[i] is not None and np.isfinite(v[i]) and v[i] > 0 for i in range(len(s))]
    sk = [s[i] for i in range(len(s)) if keep[i]]
    tk = [t[i] for i in range(len(t)) if keep[i]]
    vk = [float(v[i]) for i in range(len(v)) if keep[i]]
    loops = [a for a, b in zip(sk, tk) if a == b]
    if loops:
        raise ValueError("A flow cannot go from a node to itself (" + loops[0] + ")")
    if not sk:
        raise ValueError("'data' has no positive flows")
    inter = []
    for a, b in zip(sk, tk):
        inter += [a, b]
    nodes = _r.unique(inter)
    if _r.is_factor(src) and _r.is_factor(tgt):
        lv = _r.unique(_r.all_levels(src) + _r.all_levels(tgt))
        present = set(nodes)
        nodes = [x for x in lv if x in present]
    pos = {nd: i for i, nd in enumerate(nodes)}
    links = _r.aggregate({"v": vk}, {"s": [pos[a] for a in sk], "t": [pos[b] for b in tk]}, _r.fsum)
    # the flows must not form a cycle (Kahn's algorithm)
    indeg = _r.tabulate([x + 1 for x in links["t"]], len(nodes))
    queue = [i + 1 for i, d in enumerate(indeg) if d == 0]
    seen = 0
    while queue:
        n = queue.pop(0)
        seen += 1
        for k in [tt + 1 for ss, tt in zip(links["s"], links["t"]) if ss == n - 1]:
            indeg[k - 1] -= 1
            if indeg[k - 1] == 0:
                queue.append(k)
    if seen < len(nodes):
        raise ValueError("The flows form a cycle: a Sankey diagram needs flows that always move forward")

    return Widget(
        data=pd.DataFrame(links),
        scripts=chart_script("sankeydiagram.js"),
        width=width,
        height=height,
        name="sankey_diagram",
        options={
            "nodes": nodes,
            "colors": ck_colors(colors, nodes),
            "linkColor": link_color,
            "align": align,
            "nodeWidth": node_width,
            "nodePadding": node_padding,
            "linkOpacity": link_opacity,
            "showValues": show_values,
            "valueFormat": value_format,
            "labelFontSize": label_font_size,
            "draggable": draggable,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
