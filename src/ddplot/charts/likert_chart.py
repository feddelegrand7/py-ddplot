from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .. import _r
from .._utils import chart_script, ck_col, ck_df, ck_flag, ck_font, ck_levels, ck_num, match_arg
from .._widget import Widget


def likert_chart(
    data,
    question,
    response,
    value=None,
    levels=None,
    colors=None,
    sort=("none", "positive", "negative"),
    show_values=True,
    show_totals=True,
    bar_height=0.7,
    label_font_size=11,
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
) -> Widget:
    """Create a Likert chart

    Draws the answers to survey questions on an ordered scale (from "Strongly
    disagree" to "Strongly agree", from "Very bad" to "Very good", ...) as
    diverging stacked bars: the negative answers go to the left of a centre
    line and the positive ones to the right, with a neutral answer (the middle
    level of an odd scale) split across the line. The share of negative and
    positive answers is written at both ends of each bar.

    Parameters
    ----------
    data
        A data frame, with one row per answer (or one row per question and
        answer with a ``value`` column of counts).
    question
        The name of the column with the questions (or items).
    response
        The name of the column with the answers.
    value
        Optional. The name of a numeric column of counts. When ``None``, each
        row counts as one answer.
    levels
        Optional. The answers in order, from the most negative to the most
        positive. Defaults to the categories of ``response``, or to the order
        of appearance.
    colors
        Optional. One colour per level. By default a red - grey - blue scale.
    sort
        How to order the questions: ``"none"`` (the default), ``"positive"``
        (the most positive at the top) or ``"negative"``.
    show_values
        Boolean. Write the share of each answer in its segment when it fits.
        Defaults to True.
    show_totals
        Boolean. Write the share of negative and positive answers at the ends
        of each bar. Defaults to True.
    bar_height
        The height of the bars as a share of the space of each question.
        Defaults to 0.7.
    label_font_size
        The font size of the questions. Defaults to 11.
    legend
        Boolean. Show the legend. Defaults to True.
    legend_font_size
        The font size of the legend. Defaults to 11.
    hover
        Boolean. Show tooltips and highlight on hover. Defaults to True.
    animate
        Boolean. Grow the bars when the chart is drawn. Defaults to True.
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
    **Interactions.** Hover a segment to see its share and count, while the
    same answer is highlighted for every question; hover the legend to
    highlight an answer. The bars grow from the centre line when the chart is
    drawn.
    """
    data = ck_df(data)
    ck_col(data, question, "question")
    ck_col(data, response, "response")
    ck_col(data, value, "value", numeric=True, null_ok=True)
    sort = match_arg(sort, ["none", "positive", "negative"], "sort")
    for a, val in (("show_values", show_values), ("show_totals", show_totals), ("legend", legend),
                   ("hover", hover), ("animate", animate)):
        ck_flag(val, a)
    ck_num(bar_height, "bar_height", 0.1, 1)
    font = ck_font(font)
    q = _r.col(data, question)
    r = _r.col(data, response)
    v = np.ones(len(data)) if value is None else _r.as_numeric(_r.col(data, value))
    if levels is None:
        levels = ck_levels(r)
    levels = [_r.r_str(e) for e in _r.as_vec(levels)]
    if len(set(levels)) != len(levels):
        raise ValueError("'levels' must not contain duplicates")
    rc = _r.as_character(r)
    unknown = [e for e in _r.unique(e for e in rc if e is not None) if e not in levels]
    if unknown:
        raise ValueError("Answers not found in 'levels': " + ", ".join(unknown))
    if len(levels) < 2:
        raise ValueError("A Likert chart needs at least two levels")
    questions = ck_levels(q)
    qc = _r.as_character(q)
    keep = [qc[i] is not None and rc[i] is not None and np.isfinite(v[i]) and v[i] >= 0 for i in range(len(qc))]
    qpos = {e: i + 1 for i, e in enumerate(questions)}
    lpos = {e: i + 1 for i, e in enumerate(levels)}
    counts = _r.aggregate(
        {"n": [float(v[i]) for i in range(len(v)) if keep[i]]},
        {"q": [qpos.get(qc[i]) for i in range(len(qc)) if keep[i]],
         "r": [lpos.get(rc[i]) for i in range(len(rc)) if keep[i]]},
        _r.fsum)
    totals = {}
    for cq, cn in zip(counts["q"], counts["n"]):
        totals.setdefault(cq, []).append(cn)
    totals = {k: _r.fsum(vs) for k, vs in totals.items()}
    counts["p"] = [cn / totals[cq] for cq, cn in zip(counts["q"], counts["n"])]
    k = len(levels)
    neg = set(range(1, k // 2 + 1))
    pos = set(range(math.ceil(k / 2) + 1, k + 1))

    def share(sel):
        return [_r.fsum(p for cq, cr, p in zip(counts["q"], counts["r"], counts["p"]) if cq == i and cr in sel)
                for i in range(1, len(questions) + 1)]

    if sort != "none":
        o = _r.order([-s for s in (share(pos) if sort == "positive" else share(neg))])
        rank = {qi + 1: j + 1 for j, qi in enumerate(o)}
        counts["q"] = [rank[cq] for cq in counts["q"]]
        questions = [questions[i] for i in o]
    counts["q"] = [cq - 1 for cq in counts["q"]]
    counts["r"] = [cr - 1 for cr in counts["r"]]
    cols = None if colors is None else _r.as_vec(colors)
    if cols is not None and len(cols) != k:
        raise ValueError("'colors' must have one colour per level (" + str(k) + ")")

    return Widget(
        data=pd.DataFrame({"q": counts["q"], "r": counts["r"], "n": counts["n"], "p": counts["p"]}),
        scripts=chart_script("likertchart.js"),
        width=width,
        height=height,
        name="likert_chart",
        options={
            "questions": questions,
            "levels": levels,
            "colors": cols,
            "showValues": show_values,
            "showTotals": show_totals,
            "barHeight": bar_height,
            "labelFontSize": label_font_size,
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
