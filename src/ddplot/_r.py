"""Small helpers reproducing the R semantics the chart functions rely on.

The chart functions are line-by-line ports of the R package, so the helpers
here mimic R: ``as.character()`` of numbers, factor levels, ``sort()`` of
text (ICU collation, as R uses on most platforms), ``rep_len()``,
``format()``, ``stats::aggregate()`` and so on.

Python types stand for R types as follows:

========================  =============================================
R                         Python
========================  =============================================
``NULL``                  ``None``
``TRUE`` / ``FALSE``      ``True`` / ``False``
``NA``                    ``None`` (or ``float("nan")`` for numbers)
character vector          ``str`` or a list of ``str``
named vector              ``dict``
data frame                ``pandas.DataFrame``
factor column             ``pandas.Categorical`` column
``Date`` column           dates (``datetime64`` at midnight, or
                          ``datetime.date`` objects)
``POSIXct`` column        date-times (``datetime64`` with a time or a
                          time zone, or ``datetime.datetime`` objects)
========================  =============================================
"""

from __future__ import annotations

import datetime as _dt
import math
import unicodedata

import numpy as np
import pandas as pd


class _Missing:
    def __repr__(self):
        return "<missing>"

    def __bool__(self):
        return False


#: Default value of arguments whose R default depends on ``missing()``.
MISSING = _Missing()


# ---- scalars ---------------------------------------------------------------------

def is_na(v) -> bool:
    """``is.na()`` for one value."""
    if v is None or v is pd.NA or v is pd.NaT:
        return True
    if isinstance(v, (float, np.floating)):
        return math.isnan(v)
    if isinstance(v, np.datetime64):
        return bool(np.isnat(v))
    return False


def is_number(v) -> bool:
    """A single number (not a logical)."""
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))


def is_bool(v) -> bool:
    return isinstance(v, (bool, np.bool_))


def is_true(v) -> bool:
    """``isTRUE()``."""
    return is_bool(v) and bool(v)


def is_false(v) -> bool:
    """``isFALSE()``."""
    return is_bool(v) and not bool(v)


def is_finite(v) -> bool:
    return is_number(v) and math.isfinite(v)


def is_string(v) -> bool:
    return isinstance(v, str)


def as_vec(x) -> list:
    """A value as a list: ``None`` -> ``[]``, a scalar -> ``[x]``."""
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
    if isinstance(x, (str, bytes)):
        return [x]
    if isinstance(x, pd.Series):
        return x.tolist()
    if isinstance(x, (np.ndarray, pd.Index, pd.Categorical)):
        return list(x.tolist())
    if isinstance(x, (list, tuple, range, set)):
        return list(x)
    return [x]


def rlen(x) -> int:
    """``length()``."""
    if x is None:
        return 0
    if isinstance(x, (str, bytes)) or np.isscalar(x) or isinstance(x, (_dt.date,)):
        return 1
    try:
        return len(x)
    except TypeError:
        return 1


def is_numeric_vec(x) -> bool:
    """``is.numeric()`` for an argument (a number, or a list of numbers)."""
    if isinstance(x, dict):
        x = list(x.values())
    if isinstance(x, (pd.Series, np.ndarray)):
        return x.dtype.kind in "iuf"
    if isinstance(x, (list, tuple)):
        return len(x) > 0 and all(is_number(v) or v is None for v in x) and any(is_number(v) for v in x)
    return is_number(x)


def is_character_vec(x) -> bool:
    """``is.character()`` for an argument (a string, or a list of strings)."""
    if isinstance(x, dict):
        x = list(x.values())
    if isinstance(x, str):
        return True
    if isinstance(x, (list, tuple)):
        return len(x) > 0 and all(isinstance(v, str) or v is None for v in x) and any(isinstance(v, str) for v in x)
    if isinstance(x, pd.Series):
        return kind(x) == "character"
    return False


def names_of(x):
    """``names()``: the keys of a dict, else ``None``."""
    if isinstance(x, dict):
        return [str(k) for k in x.keys()]
    if isinstance(x, pd.Series) and not isinstance(x.index, pd.RangeIndex):
        return [str(k) for k in x.index]
    return None


def rep_len(x, n: int) -> list:
    v = as_vec(x)
    if not v or n <= 0:
        return [] if n <= 0 else [None] * n
    return [v[i % len(v)] for i in range(n)]


def num_str(v) -> str:
    """``as.character()`` of a double (15 significant digits)."""
    if is_na(v):
        return None
    v = float(v)
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    if v == 0:
        return "0"
    mant, exp = ("%.14e" % v).split("e")
    exp = int(exp)
    mant = mant.rstrip("0").rstrip(".")
    sig = len(mant.replace("-", "").replace(".", ""))
    sci = mant + "e" + ("-" if exp < 0 else "+") + ("%02d" % abs(exp))
    dec = max(0, sig - 1 - exp)
    fixed = "%.*f" % (dec, float(mant + "e" + str(exp)))
    return sci if len(fixed) > len(sci) else fixed


def r_str(v):
    """``as.character()`` of one value (``None`` for NA)."""
    if is_na(v):
        return None
    if isinstance(v, str):
        return v
    if is_bool(v):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return num_str(v)
    if isinstance(v, (pd.Timestamp, _dt.datetime, np.datetime64)):
        t = pd.Timestamp(v)
        if t.tzinfo is not None:
            t = t.tz_convert("UTC")
        if t.hour == 0 and t.minute == 0 and t.second == 0:
            return t.strftime("%Y-%m-%d")
        return t.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, _dt.date):
        return v.isoformat()
    return str(v)


def format_num(values, digits: int = 7, drop0trailing: bool = True) -> list:
    """``format(x, trim = TRUE, scientific = FALSE, drop0trailing = TRUE)``."""
    vals = [float(v) for v in values]
    rgt = 0
    for v in vals:
        if not math.isfinite(v) or v == 0:
            continue
        mant, exp = ("%.*e" % (digits - 1, v)).split("e")
        exp = int(exp)
        m = mant.replace("-", "").replace(".", "").rstrip("0")
        sig = max(1, len(m))
        rgt = max(rgt, sig - 1 - exp)
    out = []
    for v in vals:
        if math.isnan(v):
            out.append("NA")
            continue
        if math.isinf(v):
            out.append("Inf" if v > 0 else "-Inf")
            continue
        s = "%.*f" % (rgt, v)
        if drop0trailing and "." in s:
            s = s.rstrip("0").rstrip(".")
        if s in ("-0",):
            s = "0"
        out.append(s)
    return out


# ---- collation ---------------------------------------------------------------------

_PUNCT = "_-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$"


def _char_key(c: str):
    if c.isspace():
        return (0, ord(c))
    if c in _PUNCT:
        return (1, _PUNCT.index(c))
    base = unicodedata.normalize("NFD", c)[0]
    if base.isdigit():
        return (3, ord(base))
    if base.isalpha():
        return (4, ord(base.lower()))
    return (2, ord(c))


def sort_key(s: str):
    """An approximation of ICU collation, which R uses to sort text."""
    primary = tuple(_char_key(c) for c in s)
    accents = tuple(len(unicodedata.normalize("NFD", c)) for c in s)
    case = tuple(1 if c.isupper() else 0 for c in s)
    return (primary, accents, case, s)


def sort_str(values) -> list:
    """``sort()`` of a character vector."""
    return sorted(values, key=sort_key)


# ---- columns ---------------------------------------------------------------------------

def as_df(data):
    """The data as a pandas data frame, or ``None`` if it is not one."""
    if isinstance(data, pd.DataFrame):
        return data
    if hasattr(data, "to_pandas") and not isinstance(data, (pd.Series,)):
        try:
            out = data.to_pandas()
            if isinstance(out, pd.DataFrame):
                return out
        except Exception:  # pragma: no cover
            return None
    return None


def has_col(data, name) -> bool:
    """``!is.null(data[[name]])``."""
    return isinstance(name, str) and name in list(data.columns)


def col(data, name):
    """``data[[name]]`` (``None`` when there is no such column)."""
    if name is None or not has_col(data, name):
        return None
    out = data[name]
    if isinstance(out, pd.DataFrame):  # duplicated names: R takes the first one
        out = out.iloc[:, 0]
    return out


def _obj_kind(s: pd.Series) -> str:
    vals = [v for v in s.tolist() if not is_na(v)]
    if not vals:
        return "logical"
    if all(isinstance(v, str) for v in vals):
        return "character"
    if all(is_bool(v) for v in vals):
        return "logical"
    if all(isinstance(v, (pd.Timestamp, _dt.datetime)) for v in vals):
        return "datetime"
    if all(isinstance(v, _dt.date) for v in vals):
        return "date"
    if all(is_number(v) for v in vals):
        return "double"
    return "character"


def kind(s) -> str:
    """The R type of a column: factor, character, logical, integer, double,
    date (R ``Date``) or datetime (R ``POSIXct``)."""
    if s is None:
        return "null"
    if not isinstance(s, pd.Series):
        s = pd.Series(s)
    dt = s.dtype
    if isinstance(dt, pd.CategoricalDtype):
        return "factor"
    if pd.api.types.is_bool_dtype(dt):
        return "logical"
    if pd.api.types.is_integer_dtype(dt):
        return "integer"
    if pd.api.types.is_float_dtype(dt):
        return "double"
    if pd.api.types.is_datetime64_any_dtype(dt):
        if getattr(dt, "tz", None) is not None:
            return "datetime"
        v = s.dropna()
        if len(v) and (v.dt.normalize() == v).all():
            return "date"
        return "datetime"
    if pd.api.types.is_string_dtype(dt) and not dt == object:
        return "character"
    if dt == object:
        return _obj_kind(s)
    return "character"


def is_factor(s) -> bool:
    return kind(s) == "factor"


def is_numeric(s) -> bool:
    """``is.numeric()`` of a column."""
    return kind(s) in ("integer", "double")


def is_date(s) -> bool:
    return kind(s) == "date"


def is_datetime(s) -> bool:
    return kind(s) == "datetime"


def na_mask(s) -> np.ndarray:
    """``is.na()`` of a column."""
    return np.array([is_na(v) for v in s.tolist()], dtype=bool) if len(s) else np.zeros(0, dtype=bool)


def as_numeric(s) -> np.ndarray:
    """``as.numeric()`` of a numeric (or logical) column: NA -> nan."""
    k = kind(s)
    if k in ("integer", "double", "logical"):
        return np.array([np.nan if is_na(v) else float(v) for v in s.tolist()], dtype=float)
    if k in ("date", "datetime"):
        return time_ms(s) / (86400000.0 if k == "date" else 1000.0)
    if k == "factor":
        codes = s.cat.codes.to_numpy()
        return np.where(codes < 0, np.nan, codes + 1).astype(float)
    out = []
    for v in s.tolist():
        try:
            out.append(float(v))
        except (TypeError, ValueError):
            out.append(np.nan)
    return np.array(out, dtype=float)


def time_ms(s) -> np.ndarray:
    """Dates / date-times as milliseconds since 1970 (UTC), NA -> nan."""
    out = []
    for v in s.tolist():
        if is_na(v):
            out.append(np.nan)
            continue
        t = pd.Timestamp(v)
        if t.tzinfo is not None:
            t = t.tz_convert("UTC").tz_localize(None)
        out.append((t - pd.Timestamp(0)) / pd.Timedelta(milliseconds=1))
    return np.array(out, dtype=float)


def as_character(s) -> list:
    """``as.character()`` of a column (``None`` for NA)."""
    k = kind(s)
    vals = s.tolist()
    if k == "date":
        return [None if is_na(v) else pd.Timestamp(v).strftime("%Y-%m-%d") for v in vals]
    if k == "datetime":
        out = []
        for v in vals:
            if is_na(v):
                out.append(None)
                continue
            t = pd.Timestamp(v)
            if t.tzinfo is not None:
                t = t.tz_convert("UTC")
            out.append(t.strftime("%Y-%m-%d %H:%M:%S") if (t.hour or t.minute or t.second) else t.strftime("%Y-%m-%d"))
        return out
    if k == "integer":
        return [None if is_na(v) else str(int(v)) for v in vals]
    if k == "double":
        return [None if is_na(v) else num_str(v) for v in vals]
    return [r_str(v) for v in vals]


def factor_levels(s) -> list:
    """``levels(droplevels(f))``: the levels in use, as text."""
    used = set(v for v in s.tolist() if not is_na(v))
    return [r_str(c) for c in s.cat.categories if c in used]


def all_levels(s) -> list:
    """``levels(f)``."""
    return [r_str(c) for c in s.cat.categories]


def unique(values) -> list:
    """``unique()`` keeping the order of first appearance."""
    seen = set()
    out = []
    for v in values:
        key = ("__NA__",) if is_na(v) else v
        if key not in seen:
            seen.add(key)
            out.append(v)
    return out


def ck_levels(s) -> list:
    """The order of the levels of a column: factor levels, sorted numbers, or
    the order of first appearance for text."""
    if not isinstance(s, pd.Series):
        s = pd.Series(s)
    k = kind(s)
    if k == "factor":
        return factor_levels(s)
    if k in ("integer", "double"):
        vals = sorted(unique(v for v in s.tolist() if not is_na(v)))
        return [str(int(v)) if k == "integer" else num_str(v) for v in vals]
    return unique(v for v in as_character(s) if v is not None)


def match(x, table) -> list:
    """``match()``: 1-based positions, ``None`` when not found."""
    pos = {}
    for i, v in enumerate(table):
        if v not in pos:
            pos[v] = i + 1
    return [pos.get(v) if v is not None else pos.get(None) for v in x]


def order(*keys, decreasing: bool = False) -> list:
    """``order()``: 0-based positions, stable, NA last."""
    n = len(keys[0])

    def k(i):
        out = []
        for key in keys:
            v = key[i]
            na = is_na(v)
            if isinstance(v, str):
                out.append((na, sort_key(v)))
            else:
                out.append((na, 0 if na else v))
        return out

    idx = list(range(n))
    if not decreasing:
        return sorted(idx, key=k)
    # decreasing order, NA still last, ties kept in order
    def kd(i):
        out = []
        for key in keys:
            v = key[i]
            na = is_na(v)
            if isinstance(v, str):
                out.append((na, _Rev(sort_key(v))))
            else:
                out.append((na, 0 if na else -v))
        return out
    return sorted(idx, key=kd)


class _Rev:
    __slots__ = ("v",)

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        return other.v < self.v

    def __eq__(self, other):
        return self.v == other.v


def group_sort_key(values):
    """Sort key used when R turns a vector into a factor (``factor(x)``)."""
    if all(isinstance(v, str) for v in values if v is not None):
        return sort_key
    return lambda v: v


def aggregate(values: dict, by: dict, fun) -> dict:
    """``stats::aggregate(values, by, fun)`` for vectors.

    Rows with a missing grouping value are dropped. Groups are ordered like R
    does: the first grouping variable varies fastest. Returns a dict of
    columns: the grouping columns, then the aggregated ones.
    """
    by_names = list(by.keys())
    by_vals = [list(by[k]) for k in by_names]
    n = len(by_vals[0]) if by_vals else 0
    groups = {}
    for i in range(n):
        key = tuple(bv[i] for bv in by_vals)
        if any(is_na(v) for v in key):
            continue
        groups.setdefault(key, []).append(i)
    keyfuns = [group_sort_key(bv) for bv in by_vals]

    def gkey(key):
        return tuple(keyfuns[j](key[j]) for j in reversed(range(len(key))))

    keys = sorted(groups.keys(), key=gkey)
    out = {name: [key[j] for key in keys] for j, name in enumerate(by_names)}
    for name, vals in values.items():
        vals = list(vals)
        out[name] = [fun([vals[i] for i in groups[key]]) for key in keys]
    return out


def tabulate(bins, nbins: int) -> list:
    out = [0] * nbins
    for b in bins:
        if b is not None and 1 <= b <= nbins:
            out[b - 1] += 1
    return out


# ---- vector helpers used by the chart ports -------------------------------------------------

def finite(s) -> np.ndarray:
    """``is.finite()`` of a column (False for text)."""
    if s is None:
        return np.zeros(0, dtype=bool)
    if not isinstance(s, pd.Series):
        s = pd.Series(list(s) if not np.isscalar(s) else [s])
    k = kind(s)
    if k in ("integer", "double", "logical"):
        return np.isfinite(as_numeric(s))
    return np.zeros(len(s), dtype=bool)


def sub(s, mask):
    """``s[mask]`` for a column, with a fresh index."""
    s = s.reset_index(drop=True)
    return s[np.asarray(mask, dtype=bool)].reset_index(drop=True)


def fsum(x) -> float:
    """``sum()`` (accurate, like R's long double accumulation)."""
    return math.fsum(float(v) for v in x)
