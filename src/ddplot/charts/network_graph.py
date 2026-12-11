from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .. import _r
from .._utils import chart_script, ck_col, ck_colors, ck_df, ck_flag, ck_font, ck_num
from .._widget import Widget


def network_graph(
    data,
    from_=None,
    to=None,
    weight=None,
    nodes=None,
    node_id=None,
    node_group=None,
    node_size=None,
    node_label=None,
    directed=False,
    colors=None,
    node_radius=(5, 18),
    link_col="#a7b0ba",
    show_labels=None,
    label_font_size=10,
    charge=-160,
    link_distance=None,
    zoom=True,
    legend=True,
    legend_font_size=11,
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="#333333",
    width=None,
    height=None,
    **kwargs,
) -> Widget:
    """Create a network graph

    Draws a network (a graph) with a force-directed layout: nodes repel each
    other while the links pull connected nodes together, so that clusters
    appear on their own. The nodes can be coloured by group and sized by a
    value (by default by their number of links).

    Parameters
    ----------
    data
        A data frame of links, one row per link.
    from_
        The names of the columns giving the two ends of each link.
    to
        The names of the columns giving the two ends of each link.
    weight
        Optional. The name of a numeric column giving the strength of each link
        (drawn as its width).
    nodes
        Optional. A data frame of nodes, to give them a group, a size or a
        label (nodes that only appear here are drawn without links).
    node_id
        The name of the column of ``nodes`` that holds the node ids (the values
        used in ``from_`` and ``to``). Defaults to its first column.
    node_group
        Optional. Names of columns of ``nodes`` giving the group (colour), the
        size (a number) and the label of each node.
    node_size
        Optional. Names of columns of ``nodes`` giving the group (colour), the
        size (a number) and the label of each node.
    node_label
        Optional. Names of columns of ``nodes`` giving the group (colour), the
        size (a number) and the label of each node.
    directed
        Boolean. Draw arrows from ``from_`` to ``to``. Defaults to False.
    colors
        Optional. Colours of the groups: one per group or a dict matched to the
        groups.
    node_radius
        The smallest and the largest node radius in pixels. Defaults to ``[5,
        18]``.
    link_col
        The colour of the links. Defaults to "#a7b0ba".
    show_labels
        Boolean. Write the labels next to the nodes. By default every label is
        shown for networks of up to 40 nodes, otherwise only the labels of the
        biggest nodes; hovering a node always shows the labels of its
        neighbours.
    label_font_size
        The font size of the labels. Defaults to 10.
    charge
        How strongly the nodes repel each other (a negative number). Defaults
        to -160.
    link_distance
        Optional. The preferred length of the links in pixels. By default it
        grows with the size of the chart and shrinks with the number of nodes.
    zoom
        Boolean. Let the viewer zoom and pan. Defaults to True.
    legend
        Boolean. Show a legend of the groups. Defaults to True.
    legend_font_size
        The font size of the legend. Defaults to 11.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Let the network settle into place when the chart is drawn
        (otherwise it is drawn already settled). Defaults to True.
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
    **Interactions.** Hover a node to highlight its neighbours and see its
    details; drag a node to move it (the network follows); scroll to zoom and
    drag the background to pan (``zoom``). Click a group in the legend to
    highlight it. The network settles into place when the chart is drawn.
    """
    if "from" in kwargs:
        from_ = kwargs.pop("from")
    if kwargs:
        raise TypeError("network_graph() got an unexpected keyword argument %r" % next(iter(kwargs)))
    data = ck_df(data)
    ck_col(data, from_, "from")
    ck_col(data, to, "to")
    ck_col(data, weight, "weight", numeric=True, null_ok=True)
    for a, val in (("directed", directed), ("zoom", zoom), ("legend", legend), ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    if show_labels is not None:
        ck_flag(show_labels, "show_labels")
    nr = _r.as_vec(node_radius)
    if len(nr) != 2 or not all(_r.is_number(e) for e in nr) or any(e <= 0 for e in nr):
        raise ValueError("'node_radius' must be two positive numbers")
    ck_num(charge, "charge")
    if link_distance is not None:
        ck_num(link_distance, "link_distance", 1)
    ck_num(label_font_size, "label_font_size", 1)
    font = ck_font(font)
    f = _r.as_character(_r.col(data, from_))
    t = _r.as_character(_r.col(data, to))
    w = np.ones(len(data)) if weight is None else _r.as_numeric(_r.col(data, weight))
    keep = [f[i] is not None and t[i] is not None and np.isfinite(w[i]) for i in range(len(f))]
    fk = [f[i] for i in range(len(f)) if keep[i]]
    tk = [t[i] for i in range(len(t)) if keep[i]]
    ids = _r.unique(fk + tk)
    grp = lab = siz = None
    if nodes is not None:
        nodes_df = _r.as_df(nodes)
        if nodes_df is None:
            raise ValueError("'nodes' must be a data frame")
        nodes = nodes_df
        if node_id is None:
            node_id = str(nodes.columns[0])
        ck_col(nodes, node_id, "node_id")
        ck_col(nodes, node_group, "node_group", null_ok=True)
        ck_col(nodes, node_size, "node_size", numeric=True, null_ok=True)
        ck_col(nodes, node_label, "node_label", null_ok=True)
        nid = _r.as_character(_r.col(nodes, node_id))
        ids = _r.unique(ids + [e for e in nid if e is not None])
        k = _r.match(ids, nid)
        if node_group is not None:
            gv = _r.as_character(_r.col(nodes, node_group))
            grp = [None if i is None else gv[i - 1] for i in k]
        if node_size is not None:
            sv = _r.as_numeric(_r.col(nodes, node_size))
            siz = [np.nan if i is None else sv[i - 1] for i in k]
        if node_label is not None:
            lv = _r.as_character(_r.col(nodes, node_label))
            lab = [None if i is None else lv[i - 1] for i in k]
    elif node_group is not None or node_size is not None or node_label is not None:
        raise ValueError("'node_group', 'node_size' and 'node_label' need a 'nodes' data frame")
    if not ids:
        raise ValueError("'data' has no links")
    pos = {e: i for i, e in enumerate(ids)}
    wk = [float(w[i]) for i in range(len(w)) if keep[i]]
    links = pd.DataFrame({"s": [pos[e] for e in fk], "t": [pos[e] for e in tk], "w": wk})
    links = links[links["s"] != links["t"]].reset_index(drop=True)
    if grp is None:
        groups = []
    else:
        gcol = _r.col(nodes, node_group)
        gl = _r.factor_levels(gcol) if _r.is_factor(gcol) else _r.unique(e for e in grp if e is not None)
        if any(e is None for e in grp):
            grp = ["(none)" if e is None else e for e in grp]
            gl = gl + ["(none)"]
        groups = gl
    gpos = {e: i for i, e in enumerate(groups)}
    node_tab = {
        "id": ids,
        "label": ids if lab is None else [i if l is None else l for i, l in zip(ids, lab)],
        "group": None if grp is None else [gpos.get(e) for e in grp],
        "size": None if siz is None else [float(e) if math.isfinite(e) else None for e in siz],
    }

    return Widget(
        data=links,
        scripts=chart_script("networkgraph.js"),
        width=width,
        height=height,
        name="network_graph",
        options={
            "nodes": node_tab,
            "groups": groups,
            "sizeName": node_size,
            "weighted": weight is not None,
            "directed": directed,
            "colors": ck_colors(colors, groups if groups else ["all"]),
            "nodeRadius": nr,
            "linkCol": link_col,
            "showLabels": show_labels,
            "labelFontSize": label_font_size,
            "charge": charge,
            "linkDistance": link_distance,
            "zoom": zoom,
            "legend": legend,
            "legendFontSize": legend_font_size,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
