"""Small helpers shared by the race chart ports."""

from __future__ import annotations

import math

from .. import _r


def any_finite(rows) -> bool:
    return any(v is not None and math.isfinite(v) for r in rows for v in r)


def is_chr_or_factor(x) -> bool:
    if isinstance(x, str):
        return True
    if isinstance(x, (list, tuple)):
        return all(isinstance(v, str) for v in x)
    import pandas as pd
    if isinstance(x, pd.Series):
        return _r.kind(x) in ("character", "factor")
    return False


def chr_vec(x) -> list:
    return [_r.r_str(v) for v in _r.as_vec(x)]


def single_unnamed(fill) -> bool:
    """``length(fill) == 1 && is.null(names(fill))``."""
    return fill is not None and not isinstance(fill, dict) and len(_r.as_vec(fill)) == 1


def paste_key(*parts) -> str:
    """``paste(..., sep = "|")`` where NULL parts become empty fields."""
    return "|".join("" if p is None else (_r.r_str(p) if not isinstance(p, str) else p) for p in parts)
