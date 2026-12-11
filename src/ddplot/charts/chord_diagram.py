from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

from .. import _r
from .._utils import ddplot_script, match_arg
from .._widget import Widget


def _as_matrix(data, from_):
    """(values, rownames, colnames) when ``data`` stands for an R matrix, else None.

    A 2-D numpy array, or a pandas data frame whose columns are all numeric
    and that has no ``from_`` column (its index and columns are the dimnames),
    is a flow matrix; any other data frame is an edge list.
    """
    if isinstance(data, np.ndarray) and data.ndim == 2:
        return data, None, None
    if isinstance(data, pd.DataFrame) and data.shape[1] > 0 and from_ not in data.columns \
            and all(_r.is_numeric(data[c]) for c in data.columns):
        idx = data.index
        rn = None if isinstance(idx, pd.RangeIndex) else [str(v) for v in idx]
        cn = [str(c) for c in data.columns]
        return data.to_numpy(), rn, cn
    return None


def _is_symmetric(m):
    """isSymmetric(): all.equal(m, t(m)) with tolerance 100 * eps."""
    if m.shape[0] != m.shape[1]:
        return False
    target = np.abs(m).sum()
    diff = np.abs(m - m.T).sum()
    if diff == 0:
        return True
    rel = diff / target if target > 0 else diff
    return rel < 100 * np.finfo(float).eps


def chord_diagram(
    data,
    from_="from",
    to="to",
    value="value",
    directed=True,
    colors=None,
    color_palette="Tableau10",
    ribbon_color=("source", "target", "gradient"),
    sort_groups=("none", "descending", "ascending"),
    pad_angle=0.03,
    inner_radius_ratio=0.92,
    arc_opacity=1,
    ribbon_opacity=0.6,
    fade_opacity=0.1,
    stroke_width=0.5,
    show_labels=True,
    rotate_labels=False,
    label_font_size=11,
    label_offset=10,
    value_format=",~f",
    hover=True,
    animate=True,
    title=None,
    title_font_size=16,
    font="Verdana, Geneva, Tahoma, sans-serif",
    bg_col="white",
    text_col="black",
    width=None,
    height=None,
    **kwargs,
) -> Widget:
    """Create a chord diagram.

    A chord diagram shows the flows (or connections) between a set of entities
    arranged around a circle. Each entity is drawn as an outer arc whose length
    is proportional to the total flow it is involved in, and each pair of
    entities is linked by a ribbon whose width at either end is proportional to
    the flow in that direction. Chord diagrams are a compact way to display
    migration, trade, transitions between states, or any other square matrix of
    flows.

    The look and feel are inspired by the chord chart of the Nivo visualization
    library, reimplemented in plain D3. The chart is interactive: hovering an
    arc (or its label) keeps the ribbons connected to that entity and fades out
    all the others, while a tooltip lists the entity's totals and its largest
    flows. Hovering a ribbon isolates it and shows the flow in both directions.
    Clicking an arc pins its highlight; clicking it again, or clicking the
    background, releases it.

    Parameters
    ----------
    data
        Either a data frame in edge-list format (one row per flow, with the
        columns named by ``from_``, ``to`` and ``value``), or a square numeric
        matrix of flows with row and/or column names, where ``data[i, j]`` is
        the flow from entity ``i`` to entity ``j``. Duplicated edges are
        summed. Self-flows (``from == to``) are allowed.
    from_
        The name of the column holding the origin of each flow. Only used when
        ``data`` is a data frame. Defaults to ``"from"``.
    to
        The name of the column holding the destination of each flow. Only used
        when ``data`` is a data frame. Defaults to ``"to"``.
    value
        The name of the numeric (non-negative) column holding the size of each
        flow. Use ``None`` to count rows (every row counts as 1). Only used
        when ``data`` is a data frame. Defaults to ``"value"``.
    directed
        Whether flows are directed. When ``True`` (default), ``A -> B`` and ``B
        -> A`` are kept apart, so a ribbon can be wider at one end than at the
        other. When ``False``, flows are treated as undirected links: in an
        edge list, both directions are summed; a symmetric matrix is used as
        is, and a non-symmetric one is symmetrized by adding its transpose (the
        diagonal is left unchanged).
    colors
        Optional. A list of colors for the entities, recycled if needed. A dict
        maps colors to entity names (unnamed entities fall back to
        ``color_palette``). Defaults to ``None``.
    color_palette
        D3 categorical color scheme used when ``colors`` is ``None`` (e.g.
        ``"Tableau10"``, ``"Category10"``, ``"Set2"``, ``"Dark2"``,
        ``"Paired"``). Defaults to ``"Tableau10"``.
    ribbon_color
        How ribbons are colored: ``"source"`` (default, the color of the entity
        with the larger outgoing flow of the pair), ``"target"``, or
        ``"gradient"`` (a gradient from one entity's color to the other's).
    sort_groups
        Order of the arcs around the circle: ``"none"`` (default, the order of
        first appearance in the edge list, the categories, or the matrix
        order), ``"descending"`` or ``"ascending"`` (by total flow).
    pad_angle
        Gap between adjacent arcs, in radians. Defaults to ``0.03``.
    inner_radius_ratio
        Inner radius of the arcs as a fraction of their outer radius (between
        0.5 and 0.99). Larger values give thinner arcs. Defaults to ``0.92``.
    arc_opacity
        Fill opacity of the arcs (0 to 1). Defaults to ``1``.
    ribbon_opacity
        Fill opacity of the ribbons (0 to 1). Defaults to ``0.6``.
    fade_opacity
        Opacity of the ribbons and arcs that are faded out while another
        element is hovered (0 to 1). Defaults to ``0.1``.
    stroke_width
        Width of the arc and ribbon borders in pixels (the border uses a darker
        shade of the fill). Defaults to ``0.5``.
    show_labels
        Whether to display the entity names outside the arcs. Labels of arcs
        too small to hold them are hidden. Defaults to ``True``.
    rotate_labels
        Whether to orient the labels along the radius of the circle (useful
        with many entities). When ``False`` (default), labels are horizontal.
    label_font_size
        Font size of the labels. Defaults to ``11``.
    label_offset
        Distance in pixels between the arcs and their labels. Defaults to
        ``10``.
    value_format
        A d3-format specifier used to display values in the tooltip (e.g.
        ``",.0f"``, ``".2s"``, ``"$,.1f"``). Defaults to ``",~f"``.
    hover
        Whether hovering highlights arcs and ribbons and shows a tooltip, and
        clicking an arc pins its highlight. Defaults to ``True``.
    animate
        Whether the arcs sweep in and the ribbons fade in on first render.
        Defaults to ``True``.
    title
        Optional. Title of the chart.
    title_font_size
        Font size of the chart title. Defaults to ``16``.
    font
        The font family used for all text. Defaults to ``"Verdana, Geneva,
        Tahoma, sans-serif"``.
    bg_col
        Background color of the SVG. Defaults to ``"white"``.
    text_col
        Color of the title and the labels. Defaults to ``"black"``.
    width
        Optional. The width of the SVG output.
    height
        Optional. The height of the SVG output.

    Returns
    -------
    ddplot.Widget
        An SVG chord diagram.
        It shows itself in Jupyter; ``.save(path)`` writes a standalone HTML
        file, ``.show()`` opens it in a browser and ``.to_html()`` returns the
        HTML.

    Notes
    -----
    **Python.** The column of origins is ``from_`` (``from`` is a Python
    keyword; ``**{"from": ...}`` works too). A flow matrix is a data frame
    whose columns are all numeric, with the entity names as its index and its
    columns.
    """
    if "from" in kwargs:
        from_ = kwargs.pop("from")
    if kwargs:
        raise TypeError("chord_diagram() got an unexpected keyword argument '" + next(iter(kwargs)) + "'")

    def is_num1(v):
        return _r.is_number(v) and not _r.is_na(v)

    if not _r.is_bool(directed):
        raise ValueError("'directed' must be TRUE or FALSE.")
    mat = _as_matrix(data, from_)
    # ---- the square flow matrix ----
    if mat is not None:
        m, rn, cn = mat
        if not np.issubdtype(np.asarray(m).dtype, np.number) and not np.asarray(m).dtype == bool:
            raise ValueError("The matrix 'data' must be numeric.")
        if m.shape[0] != m.shape[1]:
            raise ValueError("The matrix 'data' must be square (got %d x %d)." % m.shape)
        if m.shape[0] == 0:
            raise ValueError("The matrix 'data' is empty.")
        if rn is None and cn is None:
            raise ValueError("The matrix 'data' must have row and/or column names (the entity labels).")
        if rn is not None and cn is not None and rn != cn:
            raise ValueError("The row and column names of the matrix 'data' must be identical "
                             "(the same entities in the same order).")
        entities = rn if rn is not None else cn
        if len(set(entities)) != len(entities):
            raise ValueError("The row/column names of the matrix 'data' must be unique and not missing.")
        m = np.array(m, dtype=float)
        if np.isnan(m).any():
            warnings.warn("Missing values in 'data' were treated as 0.")
            m[np.isnan(m)] = 0
        if not np.isfinite(m).all():
            raise ValueError("The matrix 'data' must contain finite values.")
        if (m < 0).any():
            raise ValueError("The matrix 'data' must contain non-negative values only.")
        if not directed and not _is_symmetric(m):
            d = np.diag(m).copy()
            m = m + m.T
            np.fill_diagonal(m, d)
    elif isinstance(data, pd.DataFrame) or _r.as_df(data) is not None:
        df = _r.as_df(data)
        if not isinstance(from_, str):
            raise ValueError("'from' must be a single column name.")
        if not isinstance(to, str):
            raise ValueError("'to' must be a single column name.")
        if not _r.has_col(df, from_):
            raise ValueError("Column '" + from_ + "' not found in data.")
        if not _r.has_col(df, to):
            raise ValueError("Column '" + to + "' not found in data.")
        if value is None:
            vals = np.ones(len(df))
        else:
            if not isinstance(value, str):
                raise ValueError("'value' must be NULL or a single column name.")
            if not _r.has_col(df, value):
                raise ValueError("Column '" + value + "' not found in data.")
            if not _r.is_numeric(_r.col(df, value)):
                raise ValueError("Column '" + value + "' must be numeric.")
            vals = _r.as_numeric(_r.col(df, value))
            if np.any(vals[~np.isnan(vals)] < 0):
                raise ValueError("Column '" + value + "' must contain non-negative values only.")
        src, tgt = _r.col(df, from_), _r.col(df, to)
        # Entity order: factor levels if both columns are factors, otherwise
        # the order of first appearance
        if _r.is_factor(src) and _r.is_factor(tgt):
            entities = _r.unique(_r.all_levels(src) + _r.all_levels(tgt))
        else:
            entities = _r.unique(_r.as_character(src) + _r.as_character(tgt))
        entities = [e for e in entities if e is not None]
        src, tgt = _r.as_character(src), _r.as_character(tgt)
        keep = [s is not None and t is not None and np.isfinite(v) for s, t, v in zip(src, tgt, vals)]
        if not all(keep):
            warnings.warn("%d row(s) with missing 'from', 'to' or 'value' were dropped." % keep.count(False))
        src = [s for s, k in zip(src, keep) if k]
        tgt = [t for t, k in zip(tgt, keep) if k]
        vals = [float(v) for v, k in zip(vals, keep) if k]
        if not entities or not vals:
            raise ValueError("'data' contains no usable flows.")
        k = len(entities)
        m = np.zeros((k, k))
        pos = {e: i for i, e in enumerate(entities)}
        for s, t, v in zip(src, tgt, vals):
            m[pos[s], pos[t]] += v
        if not directed:
            d = np.diag(m).copy()
            m = m + m.T
            np.fill_diagonal(m, d)
    else:
        raise ValueError("'data' must be a data frame (edge list) or a square numeric matrix with dimnames.")
    if m.sum() <= 0:
        raise ValueError("'data' must contain at least one positive flow.")
    entities = [str(e) for e in entities]
    # Entities without any flow would only leave an empty gap on the circle
    empty = (m.sum(axis=1) + m.sum(axis=0)) == 0
    if empty.any():
        print("Dropping entities with no flows: " + ", ".join(e for e, x in zip(entities, empty) if x),
              file=sys.stderr)
        entities = [e for e, x in zip(entities, empty) if not x]
        m = m[~empty][:, ~empty]

    # ---- other arguments ----
    ribbon_color = match_arg(ribbon_color, ["source", "target", "gradient"], "ribbon_color")
    sort_groups = match_arg(sort_groups, ["none", "descending", "ascending"], "sort_groups")
    if not is_num1(pad_angle) or pad_angle < 0 or pad_angle >= 1:
        raise ValueError("'pad_angle' must be a single number in [0, 1) (radians).")
    if not is_num1(inner_radius_ratio) or inner_radius_ratio < 0.5 or inner_radius_ratio > 0.99:
        raise ValueError("'inner_radius_ratio' must be a single number between 0.5 and 0.99.")
    for arg, v in (("arc_opacity", arc_opacity), ("ribbon_opacity", ribbon_opacity), ("fade_opacity", fade_opacity)):
        if not is_num1(v) or v < 0 or v > 1:
            raise ValueError("'" + arg + "' must be a single number between 0 and 1.")
    if not is_num1(stroke_width) or stroke_width < 0:
        raise ValueError("'stroke_width' must be a single non-negative number.")
    if not is_num1(label_font_size) or label_font_size <= 0:
        raise ValueError("'label_font_size' must be a single positive number.")
    if not is_num1(label_offset) or label_offset < 0:
        raise ValueError("'label_offset' must be a single non-negative number.")
    for arg, v in (("show_labels", show_labels), ("rotate_labels", rotate_labels), ("hover", hover),
                   ("animate", animate)):
        if not _r.is_bool(v):
            raise ValueError("'" + arg + "' must be TRUE or FALSE.")
    if not isinstance(value_format, str):
        raise ValueError("'value_format' must be a single d3-format string, e.g. ',.0f'.")
    if not isinstance(color_palette, str):
        raise ValueError("'color_palette' must be a single D3 scheme name, e.g. 'Tableau10'.")
    # Resolve user colors to one color per entity ("" = use the palette)
    entity_colors = None
    if colors is not None:
        if not _r.is_character_vec(colors) or _r.rlen(colors) == 0:
            raise ValueError("'colors' must be a character vector of colors.")
        if isinstance(colors, dict) and any(str(k) != "" for k in colors):
            cm = {str(k): v for k, v in colors.items()}
            entity_colors = [cm.get(e) for e in entities]
            if all(c is None for c in entity_colors):
                warnings.warn("None of the names of 'colors' match the entities; using 'color_palette' instead.")
        else:
            entity_colors = _r.rep_len(colors, len(entities))
        entity_colors = ["" if c is None else c for c in entity_colors]
    if ";" in font:
        raise ValueError("please remove the ';' character from your font argument")
    # Non-zero cells as a long edge table (0-based indices, column-major like which())
    cols_, rows_ = np.nonzero(m.T > 0)
    edges = pd.DataFrame({"source": rows_, "target": cols_, "value": m[rows_, cols_]})

    return Widget(
        data=edges,
        scripts=ddplot_script("chorddiagram.js"),
        width=width,
        height=height,
        name="chord_diagram",
        options={
            "names": entities,
            "directed": directed,
            "colors": entity_colors,
            "colorPalette": color_palette,
            "ribbonColor": ribbon_color,
            "sortGroups": sort_groups,
            "padAngle": pad_angle,
            "innerRadiusRatio": inner_radius_ratio,
            "arcOpacity": arc_opacity,
            "ribbonOpacity": ribbon_opacity,
            "fadeOpacity": fade_opacity,
            "strokeWidth": stroke_width,
            "showLabels": show_labels,
            "rotateLabels": rotate_labels,
            "labelFontSize": label_font_size,
            "labelOffset": label_offset,
            "valueFormat": value_format,
            "hover": hover,
            "animate": animate,
            "title": title,
            "titleFontSize": title_font_size,
            "font": font,
            "bgcol": bg_col,
            "textCol": text_col,
        },
    )
