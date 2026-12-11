"""Snapshot tests: what each chart function sends to the browser.

tests/fixtures/<function>.json lists calls of a ddplot function (the
documented examples and more): the arguments, and the payload the widget must
send to the browser (data, options, scripts). Each test makes the calls again
and compares the payloads, numbers to a relative precision of 1e-8.

Run with pytest, or directly:

    python3 tests/test_payloads.py [function ...]           # compare
    python3 tests/test_payloads.py --update [function ...]  # re-record

Re-record only after a change of output that is intended, and review the
diff of tests/fixtures.
"""

from __future__ import annotations

import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

import ddplot  # noqa: E402
from ddplot import _json  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures")

# Paths (prefix match) left out of the comparison: they hold random numbers
# (density_plot() samples the rug of large data sets).
RANDOM = {
    "density_plot": ["options.rug"],
}


# ---- decoding the recorded arguments ------------------------------------------------------

def _num(v):
    if v is None:
        return np.nan
    if v == "NaN":
        return np.nan
    if v == "Inf":
        return np.inf
    if v == "-Inf":
        return -np.inf
    return float(v)


def decode_column(c):
    kind, vals = c["kind"], c["values"]
    if kind == "factor":
        return pd.Categorical(vals, categories=c["levels"])
    if kind == "double":
        return np.array([_num(v) for v in vals], dtype=float)
    if kind == "integer":
        if any(v is None for v in vals):
            return pd.array(vals, dtype="Int64")
        return np.array(vals, dtype="int64")
    if kind == "logical":
        if any(v is None for v in vals):
            return pd.array(vals, dtype="boolean")
        return np.array(vals, dtype=bool)
    if kind == "date":
        return pd.to_datetime(pd.Series(vals, dtype=object))
    if kind == "datetime":
        return pd.to_datetime(pd.Series([None if v is None else v for v in vals], dtype=float), unit="ms", utc=True)
    return np.array(vals, dtype=object)


def decode_series(t):
    """A time series: a pandas Series (no ``columns``) or data frame indexed by dates."""
    idx = pd.DatetimeIndex(pd.to_datetime(t["index"]))
    rows = [[_num(e) for e in (r if isinstance(r, list) else [r])] for r in t["values"]]
    if t["columns"] is None:
        return pd.Series([r[0] for r in rows], index=idx, dtype=float)
    return pd.DataFrame(rows, index=idx, columns=t["columns"], dtype=float)


def decode(v):
    if isinstance(v, dict):
        if "__df__" in v:
            cols = v["__df__"]
            if isinstance(cols, dict):
                cols = list(cols.values())
            return pd.DataFrame({c["name"]: decode_column(c) for c in cols})
        if "__named__" in v:
            n = v["__named__"]
            return dict(zip(n["names"], n["values"]))
        if "__vector__" in v:
            return list(v["__vector__"])
        if "__series__" in v:
            return decode_series(v["__series__"])
        if "__matrix__" in v:
            m = v["__matrix__"]
            return pd.DataFrame(m["rows"], index=m["rownames"], columns=m["colnames"])
        return {k: decode(x) for k, x in v.items()}
    if isinstance(v, list):
        return [decode(x) for x in v]
    return v


KEYWORDS = {"from": "from_"}


def call(fun, args):
    kwargs = {KEYWORDS.get(k, k): decode(v) for k, v in args.items()}
    return getattr(ddplot, fun)(**kwargs)


# ---- the payload, as the browser sees it ----------------------------------------

def payload(w):
    x = json.loads(_json.dumps(w.x))
    if x["type"] == "data.frame" and x["data"]:
        cols = list(x["data"].keys())
        n = len(x["data"][cols[0]])
        x["data"] = [{c: x["data"][c][i] for c in cols} for i in range(n)]
    elif x["type"] == "data.frame":
        x["data"] = []
    return {
        "data": x["data"],
        "type": x["type"],
        "container": x["container"],
        "options": x["options"],
        "version": x["version"],
        "scripts": w.scripts,
        "width": w.width,
        "height": w.height,
    }


# ---- comparison ----------------------------------------------------------------------------

def _close(a, b, rel=1e-8):
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    a, b = float(a), float(b)
    return a == b or abs(a - b) <= max(rel * max(abs(a), abs(b)), 1e-12)


def compare(r, p, path="", out=None, skip=()):
    """Differences between the expected value ``r`` and the value ``p`` got."""
    if out is None:
        out = []
    if any(path.startswith(s) for s in skip):
        return out
    # jsonlite writes empty named lists as [] and length-1 arrays as scalars
    if isinstance(r, list) and isinstance(p, dict) and not r and not p:
        return out
    if isinstance(r, dict) and isinstance(p, list) and not r and not p:
        return out
    if isinstance(r, dict) and isinstance(p, dict):
        for k in sorted(set(r) | set(p)):
            if k not in p:
                if r[k] is not None and r[k] != [] and r[k] != {}:
                    out.append("%s.%s: missing (expected %s)" % (path, k, _short(r[k])))
            elif k not in r:
                if p[k] is not None:
                    out.append("%s.%s: not expected (%s)" % (path, k, _short(p[k])))
            else:
                compare(r[k], p[k], path + "." + k if path else k, out, skip)
        return out
    if isinstance(r, list) and isinstance(p, list):
        if len(r) != len(p):
            out.append("%s: length expected %d, got %d" % (path, len(r), len(p)))
            return out
        for i, (a, b) in enumerate(zip(r, p)):
            compare(a, b, "%s[%d]" % (path, i), out, skip)
        return out
    num = (int, float)
    if isinstance(r, num) and isinstance(p, num) and not isinstance(r, bool) and not isinstance(p, bool):
        if not _close(r, p):
            out.append("%s: expected %r, got %r" % (path, r, p))
        return out
    if r != p:
        out.append("%s: expected %s, got %s" % (path, _short(r), _short(p)))
    return out


def _short(v):
    s = json.dumps(v)
    return s if len(s) < 120 else s[:117] + "..."


def topics():
    return sorted(f[:-5] for f in os.listdir(FIXTURES) if f.endswith(".json"))


def check_topic(topic):
    with open(os.path.join(FIXTURES, topic + ".json")) as fh:
        calls = json.load(fh)
    problems = []
    for i, c in enumerate(calls):
        fun = c["fun"]
        try:
            w = call(fun, c["args"])
        except Exception as e:  # pragma: no cover - reported
            problems.append("%s #%d: %s: %s" % (fun, i + 1, type(e).__name__, e))
            continue
        diffs = compare(c["payload"], payload(w), skip=RANDOM.get(fun, ()))
        for d in diffs[:15]:
            problems.append("%s #%d: %s" % (fun, i + 1, d))
        if len(diffs) > 15:
            problems.append("%s #%d: ... %d more" % (fun, i + 1, len(diffs) - 15))
    return problems


try:
    import pytest

    @pytest.mark.parametrize("topic", topics())
    def test_payloads(topic):
        problems = check_topic(topic)
        assert not problems, "\n".join(problems)
except ImportError:  # pragma: no cover
    pass


def update_topic(topic):
    """Re-record the payloads of a fixture file from the current code."""
    path = os.path.join(FIXTURES, topic + ".json")
    with open(path) as fh:
        calls = json.load(fh)
    for c in calls:
        c["payload"] = payload(call(c["fun"], c["args"]))
    with open(path, "w") as fh:
        json.dump(calls, fh, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--update" in args:
        args.remove("--update")
        for t in args or topics():
            update_topic(t)
            print("%-22s re-recorded" % t)
        sys.exit(0)
    wanted = args or topics()
    bad = 0
    for t in wanted:
        probs = check_topic(t)
        if probs:
            bad += 1
            print("%-22s FAIL" % t)
            for p in probs:
                print("    " + p)
        else:
            print("%-22s ok" % t)
    sys.exit(1 if bad else 0)
