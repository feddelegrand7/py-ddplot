"""Ports of the shared helpers of the R package (R/utils.R, R/chart_utils.R,
R/race_utils.R and R/playful_utils.R)."""

from __future__ import annotations

import math
import re

import numpy as np
import pandas as pd

from . import _r
from ._r import is_na, is_number

# ---- R/utils.R ---------------------------------------------------------------------


def ddplot_script(*files) -> list:
    """The chart's JS files, preceded by ddplotreset.js."""
    out = ["ddplotreset.js"]
    for f in files:
        out.extend(f if isinstance(f, (list, tuple)) else [f])
    return out


# ---- R/chart_utils.R -----------------------------------------------------------------


def chart_script(file: str) -> list:
    return ddplot_script(["playkit.js", "chartkit.js", file])


def ck_df(data) -> pd.DataFrame:
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    if len(df) == 0:
        raise ValueError("'data' has no rows")
    return df


def ck_col(data, nm, arg, numeric=False, null_ok=False):
    """A column name (optionally numeric, optionally None)."""
    if nm is None:
        if null_ok:
            return None
        raise ValueError("'" + arg + "' is required")
    if not isinstance(nm, str) or not _r.has_col(data, nm):
        raise ValueError("'" + arg + "' must be the name of a column of 'data'")
    if numeric and not _r.is_numeric(_r.col(data, nm)):
        raise ValueError("Column '" + nm + "' ('" + arg + "') must be numeric")
    return nm


def ck_flag(v, arg):
    if not _r.is_bool(v):
        raise ValueError("'" + arg + "' must be TRUE or FALSE")
    return bool(v)


def _bound(x) -> str:
    return _r.num_str(float(x)) if not isinstance(x, (int, np.integer)) else str(int(x))


def ck_num(v, arg, min=-math.inf, max=math.inf):
    if not is_number(v) or not math.isfinite(v) or v < min or v > max:
        if math.isfinite(min) and math.isfinite(max):
            rng = " between " + _bound(min) + " and " + _bound(max)
        elif math.isfinite(min):
            rng = " of at least " + _bound(min)
        else:
            rng = ""
        raise ValueError("'" + arg + "' must be a single number" + rng)
    return v


def ck_font(font):
    if not isinstance(font, str):
        raise ValueError("'font' must be a single string")
    if ";" in font:
        raise ValueError("Please remove the ';' character from your font argument.")
    return font


def ck_string(v, arg, null_ok=True):
    if v is None and null_ok:
        return None
    if not isinstance(v, str):
        raise ValueError("'" + arg + "' must be a single string")
    return v


ck_levels = _r.ck_levels


def ck_colors(colors, levels, arg="colors"):
    """One colour per level, or None to use the default palette. A dict is
    matched by keys (unmatched levels get "" = the palette colour); a list
    is recycled."""
    if colors is None:
        return None
    vals = _r.as_vec(colors)
    if not vals or not all(isinstance(c, str) for c in vals):
        raise ValueError("'" + arg + "' must be a character vector of colours")
    if isinstance(colors, dict):
        m = {str(k): v for k, v in colors.items()}
        return [m.get(lv, "") for lv in levels]
    return _r.rep_len(vals, len(levels))


_TIME_FORMATS = [
    re.compile(r"^\s*(\d{1,4})-(\d{1,2})-(\d{1,2})\s*(\d{1,2}):(\d{1,2}):(\d{1,2}(?:\.\d*)?)"),
    re.compile(r"^\s*(\d{1,4})-(\d{1,2})-(\d{1,2})\s*(\d{1,2}):(\d{1,2})"),
    re.compile(r"^\s*(\d{1,4})-(\d{1,2})-(\d{1,2})"),
]


def _parse_time(s: str, fmt) -> float:
    m = fmt.match(s)
    if not m:
        return np.nan
    g = m.groups()
    try:
        y, mo, d = int(g[0]), int(g[1]), int(g[2])
        hh = int(g[3]) if len(g) > 3 else 0
        mi = int(g[4]) if len(g) > 4 else 0
        ss = float(g[5]) if len(g) > 5 else 0.0
        t = pd.Timestamp(year=y, month=mo, day=d, hour=hh, minute=mi)
    except (ValueError, TypeError):
        return np.nan
    return (t - pd.Timestamp(0)) / pd.Timedelta(milliseconds=1) + ss * 1000


def _as_series(v):
    if isinstance(v, pd.Series):
        return v
    return pd.Series(_r.as_vec(v))


def ck_time(v, arg) -> np.ndarray:
    """Dates (dates, date-times or text) as milliseconds since 1970 for JS."""
    s = _as_series(v)
    k = _r.kind(s)
    if k in ("date", "datetime"):
        return _r.time_ms(s)
    if k in ("character", "factor"):
        txt = _r.as_character(s)
        first = next((t for t in txt if t is not None), None)
        fmt = None
        if first is not None:
            for f in _TIME_FORMATS:
                if not np.isnan(_parse_time(first, f)):
                    fmt = f
                    break
        if fmt is None:
            if any(t is not None for t in txt):
                raise ValueError("Column '" + arg + "' could not be read as dates")
            return np.full(len(txt), np.nan)
        out = np.array([np.nan if t is None else _parse_time(t, fmt) for t in txt], dtype=float)
        if np.all(np.isnan(out)) and any(t is not None for t in txt):
            raise ValueError("Column '" + arg + "' could not be read as dates")
        return out
    if k in ("integer", "double"):
        return _r.as_numeric(s) * 86400000
    raise ValueError("Column '" + arg + "' must contain dates")


def ck_is_day(v) -> bool:
    """Is the time column made of whole days (so it is shown without hours)?"""
    s = _as_series(v)
    k = _r.kind(s)
    if k == "date":
        return True
    if k in ("datetime", "integer", "double"):
        return False
    return all(len(t) <= 10 for t in _r.as_character(s) if t is not None)


# ---- R/race_utils.R ---------------------------------------------------------------------


def dd_palette() -> list:
    return ["#4269d0", "#efb118", "#ff725c", "#6cc5b0", "#3ca951",
            "#ff8ab7", "#a463f2", "#97bbf5", "#9c6b4e", "#9498a0"]


def _r_round(x: float) -> int:
    return int(round(x))


def dd_palette_long(n: int) -> list:
    base = dd_palette()[:9]
    if n > 9:
        light = []
        for h in base:
            v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
            light.append("#%02x%02x%02x" % tuple(_r_round(c * 0.55 + 255 * 0.45) for c in v))
        base = base + light
    return _r.rep_len(base, n)


def race_colors(keys, fill=None) -> list:
    n = len(keys)
    out = dd_palette_long(n)
    if fill is not None:
        if isinstance(fill, dict):
            m = {str(k): v for k, v in fill.items()}
            out = [m[k] if k in m and m[k] is not None else o for k, o in zip(keys, out)]
        else:
            out = [str(c) for c in _r.rep_len(fill, n)]
    return [str(c) for c in out]


_AGG = {
    "sum": lambda x: float(np.nansum(x)),
    "mean": lambda x: float(np.nanmean(x)) if np.any(~np.isnan(x)) else np.nan,
    "max": lambda x: float(np.nanmax(x)) if np.any(~np.isnan(x)) else -math.inf,
    "min": lambda x: float(np.nanmin(x)) if np.any(~np.isnan(x)) else math.inf,
    "last": lambda x: float(x[-1]),
}


def match_arg(value, choices, arg):
    """``match.arg()``: the default is the first choice."""
    if value is None:
        return choices[0]
    if isinstance(value, (list, tuple)):
        if list(value) == list(choices):
            return choices[0]
        if len(value) != 1:
            raise ValueError("'arg' must be of length 1")
        value = value[0]
    if not isinstance(value, str):
        raise ValueError("'arg' must be NULL or a character vector")
    if value in choices:
        return value
    hits = [c for c in choices if c.startswith(value)] if value else []
    if len(hits) == 1:
        return hits[0]
    raise ValueError("'arg' should be one of " + ", ".join('“' + c + '”' for c in choices))


def race_prepare(data, id, time, values, group=None, agg="sum", fill_gaps=True) -> dict:
    """Turn long data (one row per item and period) into the arrays used by
    the race scripts (see R/race_utils.R)."""
    agg = match_arg(agg, ["sum", "mean", "max", "min", "last"], "agg")
    df = _r.as_df(data)
    if df is None:
        raise ValueError("'data' must be a data frame")
    for k, nm in (("id", id), ("time", time)):
        if not isinstance(nm, str) or not _r.has_col(df, nm):
            raise ValueError("'" + k + "' must be the name of a column of 'data'")
    for v in values:
        if not isinstance(v, str) or not _r.has_col(df, v):
            raise ValueError("'" + str(v) + "' is not a column of 'data'")
        if not _r.is_numeric(_r.col(df, v)):
            raise ValueError("'" + v + "' must be a numeric column")
    if group is not None and (not isinstance(group, str) or not _r.has_col(df, group)):
        raise ValueError("'group' must be the name of a column of 'data'")

    tv = _r.col(df, time)
    keep = ~_r.na_mask(tv) & ~_r.na_mask(_r.col(df, id))
    df = df.loc[keep]
    tv = _r.col(df, time)
    if len(df) == 0:
        raise ValueError("no rows left with both an id and a time")

    # ---- periods ----
    tk = _r.kind(tv)
    if tk == "datetime":
        num = _r.time_ms(tv) / 1000
        ut = sorted(set(num.tolist()))
        frames = [pd.Timestamp(u, unit="s").strftime("%Y-%m-%dT%H:%M:%SZ") for u in ut]
        frame_num = [u * 1000 for u in ut]
        time_type = "datetime"
        pos = {u: i for i, u in enumerate(ut)}
        tkey = [pos[u] for u in num.tolist()]
    elif tk == "date":
        num = _r.time_ms(tv) / 86400000
        ut = sorted(set(num.tolist()))
        frames = [pd.Timestamp(u * 86400, unit="s").strftime("%Y-%m-%d") for u in ut]
        frame_num = [u * 86400000 for u in ut]
        time_type = "date"
        pos = {u: i for i, u in enumerate(ut)}
        tkey = [pos[u] for u in num.tolist()]
    elif tk in ("integer", "double"):
        num = _r.as_numeric(tv)
        ut = sorted(set(num.tolist()))
        frames = _r.format_num(ut)
        frame_num = [int(u) if tk == "integer" else u for u in ut]
        time_type = "number"
        pos = {u: i for i, u in enumerate(ut)}
        tkey = [pos[u] for u in num.tolist()]
    else:
        if tk == "factor":
            lv = _r.factor_levels(tv)
        else:
            lv = _r.sort_str(_r.unique(_r.as_character(tv)))
        frames = lv
        frame_num = None
        time_type = "category"
        pos = {u: i for i, u in enumerate(lv)}
        tkey = [pos[u] for u in _r.as_character(tv)]
    nf = len(frames)

    # ---- items ----
    iv = _r.col(df, id)
    ichr = _r.as_character(iv)
    items = _r.factor_levels(iv) if _r.is_factor(iv) else _r.unique(ichr)
    ipos = {u: i for i, u in enumerate(items)}
    ikey = [ipos[u] for u in ichr]
    ni = len(items)

    groups = None
    if group is not None:
        gv = ["(missing)" if g is None else g for g in _r.as_character(_r.col(df, group))]
        first = {}
        for r, k in enumerate(ikey):
            if k not in first:
                first[k] = gv[r]
        groups = [first.get(k) for k in range(ni)]

    # ---- values ----
    fun = _AGG[agg]
    xs = list(range(1, nf + 1)) if frame_num is None else frame_num
    series = {}
    for v in values:
        vv = _r.as_numeric(_r.col(df, v))
        cells = {}
        for r in range(len(vv)):
            if math.isfinite(vv[r]):
                cells.setdefault((ikey[r], tkey[r]), []).append(vv[r])
        m = np.full((ni, nf), np.nan)
        for (i, t), vals in cells.items():
            m[i, t] = fun(np.array(vals))
        rows = []
        for k in range(ni):
            r = m[k].copy()
            if fill_gaps:
                known = np.where(np.isfinite(r))[0]
                if len(known) >= 2:
                    inside = np.arange(known.min(), known.max() + 1)
                    xk = np.array(xs, dtype=float)
                    r[inside] = np.interp(xk[inside], xk[known], r[known])
            rows.append([None if not math.isfinite(x) else x for x in r.tolist()])
        series[v] = rows

    return {
        "frames": frames,
        "frameNum": frame_num,
        "timeType": time_type,
        "items": items,
        "groups": groups,
        "series": series,
    }


def race_player_options(frame_dur, ease, autoplay, loop, controls, start_frame, time_format) -> dict:
    if not is_number(frame_dur) or not frame_dur > 0:
        raise ValueError("'frame_dur' must be a positive number of milliseconds")
    if not isinstance(start_frame, str) and not is_number(start_frame):
        raise ValueError("'start_frame' must be \"first\", \"last\" or a frame number")
    return {
        "frameDur": frame_dur,
        "ease": ease,
        "autoplay": _r.is_true(autoplay),
        "loop": _r.is_true(loop),
        "controls": _r.is_true(controls),
        "startFrame": start_frame,
        "timeFormat": time_format,
    }


# ---- R/playful_utils.R ----------------------------------------------------------------------


def play_script(file: str) -> list:
    return ddplot_script(["playkit.js", file])


def play_level(x, name="fill_level"):
    """A level between 0 and 1 (values outside are clamped)."""
    if not is_number(x) or is_na(x):
        raise ValueError("'" + name + "' must be a single number between 0 and 1")
    return min(1, max(0, x))


def play_target(x, name="target"):
    if x is None:
        return None
    return play_level(x, name)


play_font = ck_font


def play_size(x, name):
    """A size: None, a number or a CSS size such as "16px"."""
    if x is None:
        return None
    v = np.nan
    if is_number(x):
        v = float(x)
    elif isinstance(x, str):
        try:
            v = float(re.sub(r"px$", "", x))
        except ValueError:
            v = np.nan
    if np.isnan(v) or v <= 0:
        raise ValueError("'" + name + "' must be a positive number")
    return v


def play_flag(x, name):
    if not _r.is_bool(x):
        raise ValueError("'" + name + "' must be TRUE or FALSE")
    return bool(x)
