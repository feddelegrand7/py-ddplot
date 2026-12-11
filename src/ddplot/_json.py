"""JSON encoding of widget payloads.

Mirrors what htmlwidgets does for r2d3 widgets in R (``jsonlite::toJSON`` with
``dataframe = "columns"``, ``na = "null"``, ``digits = 16``, ``POSIXt =
"ISO8601"``, ``UTC = TRUE``): data frames are sent column by column (the
browser turns them into rows with ``HTMLWidgets.dataframeToD3``), missing and
non-finite numbers become ``null``, dates become ``"YYYY-MM-DD"`` and times
``"YYYY-MM-DDTHH:MM:SSZ"``, and numbers keep 16 significant digits.
"""

from __future__ import annotations

import datetime as _dt
import json
import math

import numpy as np
import pandas as pd

__all__ = ["clean", "dumps", "frame_columns"]


def _num(v: float):
    if not math.isfinite(v):
        return None
    if v == int(v) and abs(v) < 1e15:
        return int(v)
    return float("%.16g" % v)


def _scalar(v):
    if v is None or v is pd.NA or v is pd.NaT:
        return None
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return _num(float(v))
    if isinstance(v, str):
        return v
    if isinstance(v, pd.Timestamp):
        if v.tzinfo is not None:
            v = v.tz_convert("UTC").tz_localize(None)
        return v.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(v, np.datetime64):
        return _scalar(pd.Timestamp(v))
    if isinstance(v, _dt.datetime):
        return _scalar(pd.Timestamp(v))
    if isinstance(v, _dt.date):
        return v.isoformat()
    return v


def frame_columns(df: pd.DataFrame) -> dict:
    """A data frame as ``{column: [values]}`` (jsonlite's "columns" layout)."""
    from ._r import kind  # local import: _r does not depend on this module

    out = {}
    for name in df.columns:
        col = df[name]
        if kind(col) == "date":  # an R Date column: "yyyy-mm-dd"
            out[str(name)] = [None if pd.isna(v) else v.strftime("%Y-%m-%d") for v in col.tolist()]
        else:
            out[str(name)] = [clean(v) for v in col.tolist()]
    return out


def clean(obj):
    """Convert ``obj`` to plain JSON-able Python values."""
    if isinstance(obj, pd.DataFrame):
        return frame_columns(obj)
    if isinstance(obj, pd.Series):
        return [clean(v) for v in obj.tolist()]
    if isinstance(obj, np.ndarray):
        return [clean(v) for v in obj.tolist()]
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    return _scalar(obj)


def dumps(obj) -> str:
    """Serialise ``obj`` to JSON that is safe inside a ``<script>`` element."""
    text = json.dumps(clean(obj), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return text.replace("</", "<\\/").replace("<!--", "<\\!--")
