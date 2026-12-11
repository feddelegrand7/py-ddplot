"""Ports of the R ``stats`` routines the chart functions use, so the Python
package computes the same numbers as the R package: ``quantile()`` (type 7),
``density()``, the bandwidth selectors (``bw.nrd0``, ``bw.nrd``, ``bw.ucv``,
``bw.bcv``, ``bw.SJ``), ``optimize()``, ``uniroot()``, ``hclust()`` (complete
linkage) with ``dist()``, ``filter()`` (moving averages), ``lm()`` confidence
bands, ``loess()`` (degree 2, interpolated surface) with standard errors, and
``qt()``.
"""

from __future__ import annotations

import math

import numpy as np

DBL_EPSILON = np.finfo(float).eps


# ---- basics ---------------------------------------------------------------------------

def quantile(x, probs):
    """``quantile(x, probs, type = 7)`` of sorted or unsorted values."""
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    out = []
    for p in np.atleast_1d(probs):
        h = (n - 1) * p
        lo = math.floor(h + 4 * DBL_EPSILON)
        hi = min(lo + 1, n - 1)
        frac = h - lo
        if abs(frac) < 4 * DBL_EPSILON:
            out.append(float(x[lo]))
        else:
            out.append(float((1 - frac) * x[lo] + frac * x[hi]))
    return out


def median(x) -> float:
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0:
        return float("nan")
    h = n // 2
    if n % 2:
        return float(x[h])
    return float((x[h - 1] + x[h]) / 2)


def mean(x) -> float:
    x = np.asarray(x, dtype=float)
    # R computes the mean in long double and then refines it once
    m = math.fsum(x.tolist()) / len(x)
    return float(m + math.fsum((x - m).tolist()) / len(x))


def var(x) -> float:
    x = np.asarray(x, dtype=float)
    return float(np.var(x, ddof=1))


def sd(x) -> float:
    return math.sqrt(var(x))


def iqr(x) -> float:
    q = quantile(x, [0.25, 0.75])
    return q[1] - q[0]


# ---- one-dimensional optimisation and roots ---------------------------------------------

def optimize(f, lower: float, upper: float, tol: float) -> float:
    """``optimize()`` (Brent's fmin, as in R's C code): the minimum's location."""
    c = (3.0 - math.sqrt(5.0)) * 0.5
    eps = math.sqrt(DBL_EPSILON)
    a, b = lower, upper
    v = a + c * (b - a)
    w = x = v
    d = e = 0.0
    fx = f(x)
    fv = fw = fx
    tol3 = tol / 3.0
    while True:
        xm = (a + b) * 0.5
        tol1 = eps * abs(x) + tol3
        t2 = tol1 * 2.0
        if abs(x - xm) <= t2 - (b - a) * 0.5:
            break
        p = q = r = 0.0
        if abs(e) > tol1:
            r = (x - w) * (fx - fv)
            q = (x - v) * (fx - fw)
            p = (x - v) * q - (x - w) * r
            q = (q - r) * 2.0
            if q > 0.0:
                p = -p
            else:
                q = -q
            r = e
            e = d
        if abs(p) >= abs(q * 0.5 * r) or p <= q * (a - x) or p >= q * (b - x):
            e = (b - x) if x < xm else (a - x)
            d = c * e
        else:
            d = p / q
            u = x + d
            if u - a < t2 or b - u < t2:
                d = tol1
                if x >= xm:
                    d = -d
        if abs(d) >= tol1:
            u = x + d
        elif d > 0.0:
            u = x + tol1
        else:
            u = x - tol1
        fu = f(u)
        if fu <= fx:
            if u < x:
                b = x
            else:
                a = x
            v, w, x = w, x, u
            fv, fw, fx = fw, fx, fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v, fv = w, fw
                w, fw = u, fu
            elif fu <= fv or v == x or v == w:
                v, fv = u, fu
    return x


def uniroot(f, lower: float, upper: float, tol: float, maxiter: int = 1000) -> float:
    """``uniroot()`` (Brent's zeroin, as in R's C code): the root."""
    a, b = lower, upper
    fa, fb = f(a), f(b)
    if fa * fb > 0:
        raise ValueError("f() values at end points not of opposite sign")
    c, fc = a, fa
    if fa == 0.0:
        return a
    if fb == 0.0:
        return b
    for _ in range(maxiter + 1):
        prev_step = b - a
        if abs(fc) < abs(fb):
            a, b, c = b, c, b
            fa, fb, fc = fb, fc, fb
        tol_act = 2 * DBL_EPSILON * abs(b) + tol / 2
        new_step = (c - b) / 2
        if abs(new_step) <= tol_act or fb == 0.0:
            return b
        if abs(prev_step) >= tol_act and abs(fa) > abs(fb):
            cb = c - b
            if a == c:
                t1 = fb / fa
                p = cb * t1
                q = 1.0 - t1
            else:
                q = fa / fc
                t1 = fb / fc
                t2 = fb / fa
                p = t2 * (cb * q * (q - t1) - (b - a) * (t1 - 1.0))
                q = (q - 1.0) * (t1 - 1.0) * (t2 - 1.0)
            if p > 0:
                q = -q
            else:
                p = -p
            if p < (0.75 * cb * q - abs(tol_act * q) / 2) and p < abs(prev_step * q / 2):
                new_step = p / q
        if abs(new_step) < tol_act:
            new_step = tol_act if new_step > 0 else -tol_act
        a, fa = b, fb
        b += new_step
        fb = f(b)
        if (fb > 0 and fc > 0) or (fb < 0 and fc < 0):
            c, fc = a, fa
    return b


# ---- bandwidths ------------------------------------------------------------------------------

def bw_nrd0(x) -> float:
    x = np.asarray(x, dtype=float)
    hi = sd(x)
    lo = min(hi, iqr(x) / 1.34)
    if not lo:
        lo = hi or abs(x[0]) or 1.0
    return 0.9 * lo * len(x) ** (-0.2)


def bw_nrd(x) -> float:
    x = np.asarray(x, dtype=float)
    r = quantile(x, [0.25, 0.75])
    h = (r[1] - r[0]) / 1.34
    return 1.06 * min(math.sqrt(var(x)), h) * len(x) ** (-1 / 5)


def _pair_cnts(x, nb: int):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n > nb / 2:
        d = (x.max() - x.min()) * 1.01 / nb
        xx = np.trunc(np.abs(x) / d) * np.sign(x)
        xx = (xx - xx.min() + 1).astype(int)
        xx = xx[(xx >= 1) & (xx <= nb)]
        w = np.bincount(xx - 1, minlength=nb)[:nb].astype(float)
        cnt = np.zeros(nb)
        cnt[0] = np.sum(w * (w - 1.0))
        for ii in range(1, nb):
            if w[ii]:
                cnt[1:ii + 1] += w[ii] * w[ii - 1::-1][:ii]
        cnt[0] *= 0.5
        return d, cnt
    xmin, xmax = x.min(), x.max()
    d = (xmax - xmin) * 1.01 / nb
    idx = (x / d).astype(int)  # C (int) truncation
    cnt = np.zeros(nb)
    for i in range(1, n):
        diffs = np.abs(idx[i] - idx[:i])
        cnt += np.bincount(diffs, minlength=nb)[:nb]
    return d, cnt


def _bw_sum(d, cnt, h, term):
    i = np.arange(len(cnt))
    delta = (i * d / h) ** 2
    ok = delta < 1000
    # R stops at the first delta >= DELMAX; deltas increase with i
    if not ok.all():
        stop = np.argmin(ok)
        ok = i < stop
    return float(np.sum(term(delta[ok]) * cnt[ok]))


def _ucv(n, d, cnt, h):
    s = _bw_sum(d, cnt, h, lambda dl: np.exp(-dl / 4.0) - math.sqrt(8.0) * np.exp(-dl / 2.0))
    return (0.5 + s / n) / (n * h * math.sqrt(math.pi))


def _bcv(n, d, cnt, h):
    s = _bw_sum(d, cnt, h, lambda dl: np.exp(-dl / 4) * (dl * dl - 12 * dl + 12))
    return (1 + s / (32.0 * n)) / (2.0 * n * h * math.sqrt(math.pi))


def _phi4(n, d, cnt, h):
    s = _bw_sum(d, cnt, h, lambda dl: np.exp(-dl / 2.0) * (dl * dl - 6.0 * dl + 3.0))
    s = 2.0 * s + n * 3.0
    return s / (float(n) * (n - 1) * h ** 5.0 * math.sqrt(2 * math.pi))


def _phi6(n, d, cnt, h):
    s = _bw_sum(d, cnt, h, lambda dl: np.exp(-dl / 2) * (dl ** 3 - 15 * dl * dl + 45 * dl - 15))
    s = 2.0 * s - 15.0 * n
    return s / (float(n) * (n - 1) * h ** 7.0 * math.sqrt(2 * math.pi))


def bw_ucv(x, nb: int = 1000) -> float:
    x = np.asarray(x, dtype=float)
    n = len(x)
    hmax = 1.144 * math.sqrt(var(x)) * n ** (-1 / 5)
    lower, upper = 0.1 * hmax, hmax
    d, cnt = _pair_cnts(x, nb)
    return optimize(lambda h: _ucv(n, d, cnt, h), lower, upper, 0.1 * lower)


def bw_bcv(x, nb: int = 1000) -> float:
    x = np.asarray(x, dtype=float)
    n = len(x)
    hmax = 1.144 * math.sqrt(var(x)) * n ** (-1 / 5)
    lower, upper = 0.1 * hmax, hmax
    d, cnt = _pair_cnts(x, nb)
    return optimize(lambda h: _bcv(n, d, cnt, h), lower, upper, 0.1 * lower)


def bw_sj(x, nb: int = 1000) -> float:
    """``bw.SJ(x, method = "ste")``."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    d, cnt = _pair_cnts(x, nb)
    scale = min(sd(x), iqr(x) / 1.349)
    a = 1.24 * scale * n ** (-1 / 7)
    b = 1.23 * scale * n ** (-1 / 9)
    c1 = 1 / (2 * math.sqrt(math.pi) * n)
    td = -_phi6(n, d, cnt, b)
    if not math.isfinite(td) or td <= 0:
        raise ValueError("sample is too sparse to find TD")
    hmax = 1.144 * scale * n ** (-1 / 5)
    lower, upper = 0.1 * hmax, hmax
    tol = 0.1 * lower
    alph2 = 1.357 * (_phi4(n, d, cnt, a) / td) ** (1 / 7)
    if not math.isfinite(alph2):
        raise ValueError("sample is too sparse to find alph2")

    def fsd(h):
        return (c1 / _phi4(n, d, cnt, alph2 * h ** (5 / 7))) ** (1 / 5) - h

    itry = 1
    while fsd(lower) * fsd(upper) > 0:
        if itry > 99:
            raise ValueError("no solution in the specified range of bandwidths")
        if itry % 2:
            upper *= 1.2
        else:
            lower /= 1.2
        itry += 1
    return uniroot(fsd, lower, upper, tol)


def bandwidth(x, bw) -> float:
    if isinstance(bw, str):
        rule = bw.lower()
        if rule == "nrd0":
            return bw_nrd0(x)
        if rule == "nrd":
            return bw_nrd(x)
        if rule == "ucv":
            return bw_ucv(x)
        if rule == "bcv":
            return bw_bcv(x)
        if rule in ("sj", "sj-ste"):
            return bw_sj(x)
        raise ValueError("unknown bandwidth rule")
    return float(bw)


def _bin_dist(x, lo, hi, n):
    y = np.zeros(2 * n)
    w = 1.0 / len(x)
    xdelta = (hi - lo) / (n - 1)
    ixmax = n - 2
    for xi in x:
        if not math.isfinite(xi):
            continue
        xpos = (xi - lo) / xdelta
        ix = math.floor(xpos)
        fx = xpos - ix
        if 0 <= ix <= ixmax:
            y[ix] += w * (1 - fx)
            y[ix + 1] += w * fx
        elif ix == -1:
            y[0] += w * fx
        elif ix == ixmax + 1:
            y[ix] += w * (1 - fx)
    return y


def density(x, bw="nrd0", adjust=1.0, n=512, from_=None, to=None, cut=3.0):
    """``density()`` with a Gaussian kernel (R 4.3 algorithm). Returns
    ``(x, y, bw)``."""
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    n_user = n
    n = max(n, 512)
    if n > 512:
        n = int(2 ** math.ceil(math.log2(n)))
    h = bandwidth(x, bw) * adjust
    if not h > 0:
        raise ValueError("'bw' is not positive.")
    if from_ is None:
        from_ = x.min() - cut * h
    if to is None:
        to = x.max() + cut * h
    lo = from_ - 4 * h
    up = to + 4 * h
    y = _bin_dist(x, lo, up, n)
    kords = np.linspace(0, 2 * (up - lo), 2 * n)
    kords[n + 1:2 * n] = -kords[n - 1:0:-1]
    kords = np.exp(-0.5 * (kords / h) ** 2) / (h * math.sqrt(2 * math.pi))
    conv = np.fft.ifft(np.fft.fft(y) * np.conj(np.fft.fft(kords)))
    kords = np.maximum(0, conv.real[:n])
    xords = np.linspace(lo, up, n)
    xs = np.linspace(from_, to, n_user)
    return xs, np.interp(xs, xords, kords), h


# ---- clustering ---------------------------------------------------------------------------------

def dist(mat) -> np.ndarray:
    """Euclidean distances between the rows of ``mat`` (a full matrix)."""
    m = np.asarray(mat, dtype=float)
    diff = m[:, None, :] - m[None, :, :]
    return np.sqrt(np.sum(diff ** 2, axis=2))


def hclust_order(d) -> list:
    """``hclust(d, "complete")$order`` (0-based), Murtagh's algorithm as in
    R's Fortran code (hclust.f and hcass2)."""
    d = np.array(d, dtype=float)
    n = d.shape[0]
    if n < 2:
        return list(range(n))
    inf = 1e300
    diss = d.copy()
    flag = [True] * (n + 1)
    nn = [0] * (n + 1)
    disnn = [0.0] * (n + 1)
    ia = [0] * (n + 1)
    ib = [0] * (n + 1)

    def D(i, j):
        return diss[i - 1, j - 1]

    def setD(i, j, v):
        diss[i - 1, j - 1] = v
        diss[j - 1, i - 1] = v

    jm = 0
    for i in range(1, n):
        dmin = inf
        for j in range(i + 1, n + 1):
            if dmin > D(i, j):
                dmin = D(i, j)
                jm = j
        nn[i] = jm
        disnn[i] = dmin
    ncl = n
    im = jj = 0
    while ncl > 1:
        dmin = inf
        for i in range(1, n):
            if flag[i] and disnn[i] < dmin:
                dmin = disnn[i]
                im = i
                jm = nn[i]
        ncl -= 1
        i2, j2 = min(im, jm), max(im, jm)
        ia[n - ncl] = i2
        ib[n - ncl] = j2
        flag[j2] = False
        dmin = inf
        for k in range(1, n + 1):
            if flag[k] and k != i2:
                v = max(D(i2, k), D(j2, k))
                setD(i2, k, v)
                if i2 < k:
                    if v < dmin:
                        dmin = v
                        jj = k
                else:
                    if v < disnn[k]:
                        disnn[k] = v
                        nn[k] = i2
        disnn[i2] = dmin
        nn[i2] = jj
        for i in range(1, n):
            if flag[i] and (nn[i] == i2 or nn[i] == j2):
                dmin = inf
                for j in range(i + 1, n + 1):
                    if flag[j] and D(i, j) < dmin:
                        dmin = D(i, j)
                        jj = j
                nn[i] = jj
                disnn[i] = dmin
    # hcass2
    iia = ia[:]
    iib = ib[:]
    for i in range(1, n - 1):
        k = min(ia[i], ib[i])
        for j in range(i + 1, n):
            if ia[j] == k:
                iia[j] = -i
            if ib[j] == k:
                iib[j] = -i
    for i in range(1, n):
        iia[i] = -iia[i]
        iib[i] = -iib[i]
    for i in range(1, n):
        if iia[i] > 0 and iib[i] < 0:
            iia[i], iib[i] = iib[i], iia[i]
        if iia[i] > 0 and iib[i] > 0:
            k1, k2 = min(iia[i], iib[i]), max(iia[i], iib[i])
            iia[i], iib[i] = k1, k2
    iorder = [0] * (n + 2)
    iorder[1] = iia[n - 1]
    iorder[2] = iib[n - 1]
    loc = 2
    for i in range(n - 2, 0, -1):
        for j in range(1, loc + 1):
            if iorder[j] == i:
                iorder[j] = iia[i]
                if j == loc:
                    loc += 1
                    iorder[loc] = iib[i]
                else:
                    loc += 1
                    for k in range(loc, j + 1, -1):
                        iorder[k] = iorder[k - 1]
                    iorder[j + 1] = iib[i]
                break
    return [-iorder[i] - 1 for i in range(1, n + 1)]


# ---- time series ------------------------------------------------------------------------------------

def moving_average(x, k: int) -> list:
    """``stats::filter(x, rep(1 / k, k), sides = 1)``."""
    x = [float(v) for v in x]
    f = 1.0 / k
    out = []
    for i in range(len(x)):
        if i < k - 1:
            out.append(float("nan"))
            continue
        z = 0.0
        bad = False
        for j in range(k):
            v = x[i - j]
            if math.isnan(v):
                bad = True
                break
            z += f * v
        out.append(float("nan") if bad else z)
    return out


# ---- colours ------------------------------------------------------------------------------------------

def grey(levels) -> list:
    """``grey(level)``."""
    out = []
    for lv in levels:
        c = int(255 * lv + 0.5)
        out.append("#%02X%02X%02X" % (c, c, c))
    return out


# ---- Student t -----------------------------------------------------------------------------------------

def _betacf(a, b, x):
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 1000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = tiny if abs(d) < tiny else d
        c = 1.0 + aa / c
        c = tiny if abs(c) < tiny else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = tiny if abs(d) < tiny else d
        c = 1.0 + aa / c
        c = tiny if abs(c) < tiny else c
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-16:
            break
    return h


def _ibeta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1 - x) / b


def pt(t: float, df: float) -> float:
    x = df / (df + t * t)
    p = 0.5 * _ibeta(df / 2.0, 0.5, x)
    return 1 - p if t > 0 else p


def qt(p: float, df: float) -> float:
    """``qt(p, df)`` for 0.5 < p < 1."""
    if df > 1e7:
        df = 1e7
    lo, hi = 0.0, 1.0
    while pt(hi, df) < p:
        hi *= 2
        if hi > 1e300:
            return math.inf
    for _ in range(200):
        mid = (lo + hi) / 2
        if pt(mid, df) < p:
            lo = mid
        else:
            hi = mid
        if hi - lo <= 4 * DBL_EPSILON * hi:
            break
    return (lo + hi) / 2


# ---- linear model ---------------------------------------------------------------------------------------

def lm_band(x, y, grid, level=0.95):
    """``lm(y ~ x)`` and ``predict(interval = "confidence")`` on ``grid``.
    Returns ``(fit, lwr, upr, slope, intercept, r2)``."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    grid = np.asarray(grid, dtype=float)
    n = len(x)
    X = np.column_stack([np.ones(n), x])
    q, r = np.linalg.qr(X)
    coef = np.linalg.solve(r, q.T @ y)
    fitted = X @ coef
    res = y - fitted
    rss = float(np.sum(res ** 2))
    dfres = n - 2
    s2 = rss / dfres if dfres > 0 else float("nan")
    G = np.column_stack([np.ones(len(grid)), grid])
    fit = G @ coef
    rinv = np.linalg.inv(r)
    se = np.sqrt(np.sum((G @ rinv) ** 2, axis=1) * s2)
    tq = qt((1 + level) / 2, dfres) if dfres > 0 else float("nan")
    mss = float(np.sum((fitted - mean(fitted)) ** 2))
    r2 = mss / (mss + rss) if (mss + rss) > 0 else float("nan")
    return fit, fit - tq * se, fit + tq * se, float(coef[1]), float(coef[0]), r2


# ---- loess -------------------------------------------------------------------------------------------------

_EHG141 = [
    .2971620, .3802660, .5886043, .4263766, .3346498, .6271053, .5241198, .3484836, .6687687,
    .6338795, .4076457, .7207693, .1611761, .3091323, .4401023, .2939609, .3580278, .5555741,
    .397239, .4171278, .6293196, .4675173, .469907, .6674802, .2848308, .2254512, .2914126,
    .5393624, .2517230, .3898970, .7603231, .2969113, .4740130, .9664956, .3629838, .5348889,
    .2075670, .2822574, .2369957, .3911566, .2981154, .3623232, .5508869, .3501989, .4371032,
    .7002667, .4291632, .4930370,
]


# ehg176: a fitted correction, interpolated over fixed vertices (value, slope)
_EHG176 = sorted([
    (-0.005, -9.0572e-2, 4.4844), (1.005, -1.0856e-2, -0.7736), (0.3705, -5.3718e-2, -0.3495),
    (0.2017, 2.6152e-2, -0.7286), (0.5591, -5.8387e-2, 0.1611), (0.1204, 9.5807e-2, -0.7978),
    (0.2815, -3.1926e-2, -0.4457), (0.4536, -6.4170e-2, 3.2813e-2), (0.7132, -2.0636e-2, 0.3350),
    (0.8751, 4.0172e-2, -4.1032e-2),
])


def _hermite(z, v0, g0, d0, v1, g1, d1):
    h = (z - v0) / (v1 - v0)
    phi0 = (1 - h) ** 2 * (1 + 2 * h)
    phi1 = h ** 2 * (3 - 2 * h)
    psi0 = h * (1 - h) ** 2
    psi1 = h ** 2 * (h - 1)
    return phi0 * g0 + phi1 * g1 + (psi0 * d0 + psi1 * d1) * (v1 - v0)


def _ehg176(z):
    for (v0, g0, d0), (v1, g1, d1) in zip(_EHG176, _EHG176[1:]):
        if z <= v1:
            return _hermite(z, v0, g0, d0, v1, g1, d1)
    v0, g0, d0 = _EHG176[-2]
    v1, g1, d1 = _EHG176[-1]
    return _hermite(z, v0, g0, d0, v1, g1, d1)


def _ehg141(trl, n, deg=2, k=3, d=1):
    corx = math.sqrt(k / n)
    z = (math.sqrt(k / trl) - corx) / (1 - corx)
    z = min(1.0, max(0.0, z))
    c4 = math.exp(_ehg176(z))
    i = 3 * (min(d, 4) - 1 + 4 * (deg - 1))
    c1, c2, c3 = _EHG141[i:i + 3]
    delta1 = n - trl * math.exp(c1 * z ** c2 * (1 - z) ** c3 * c4)
    i += 24
    c1, c2, c3 = _EHG141[i:i + 3]
    delta2 = n - trl * math.exp(c1 * z ** c2 * (1 - z) ** c3 * c4)
    return delta1, delta2


class _Loess:
    """``loess(y ~ x, span = span)`` (degree 2, Gaussian family, interpolated
    surface, approximate statistics), as computed by R's loess Fortran code
    for one predictor."""

    def __init__(self, x, y, span=0.75, cell=0.2):
        self.x = np.asarray(x, dtype=float)
        self.y = np.asarray(y, dtype=float)
        n = len(self.x)
        self.n = n
        self.span = span
        self.q = int(math.floor(n * span))
        if self.q < 3:
            raise ValueError("span is too small")
        order = np.argsort(self.x, kind="mergesort")
        self.xs = self.x[order]
        fc = int(math.floor(n * span * cell))
        lo, hi = self.xs[0], self.xs[-1]
        mu = 0.005 * max(hi - lo, 1e-10 * max(abs(lo), abs(hi)) + 1e-30)
        self.vertices = [lo - mu, hi + mu]
        self._split(0, n - 1, lo - mu, hi + mu, fc)
        self.vertices = sorted(set(self.vertices))
        vx = np.array(self.vertices)
        self.vval = np.zeros((len(vx), 2))
        self.vop = np.zeros((len(vx), 2, n))
        for j, v in enumerate(vx):
            ops = self._local_operator(v)
            self.vop[j] = ops
            self.vval[j] = ops @ self.y

    def _split(self, l, u, vlo, vhi, fc):
        xs = self.xs
        if u - l + 1 <= fc:
            return
        m = (l + u) // 2
        offset = 0
        while True:
            if m + offset >= u or m + offset < l:
                break
            if xs[m + offset] == xs[m + offset + 1]:
                offset = -offset
                if offset >= 0:
                    offset += 1
            else:
                m = m + offset
                break
        t = xs[m]
        if t == vlo or t == vhi:
            return
        self.vertices.append(t)
        self._split(l, m, vlo, t, fc)
        self._split(m + 1, u, t, vhi, fc)

    def _local_operator(self, x0):
        dist = np.abs(self.x - x0)
        rho = np.sort(dist)[self.q - 1] * max(1.0, self.span)
        if rho <= 0:
            raise ValueError("span too small")
        u = dist / rho
        w = np.where(u < 1, (1 - u ** 3) ** 3, 0.0)
        dx = self.x - x0
        X = np.column_stack([np.ones(self.n), dx, dx ** 2])
        sw = np.sqrt(w)
        Xw = X * sw[:, None]
        pinv = np.linalg.pinv(Xw, rcond=1e-10)
        ops = pinv * sw[None, :]
        return ops[:2]

    def _basis(self, z):
        z = np.atleast_1d(np.asarray(z, dtype=float))
        vx = np.asarray(self.vertices)
        j = np.clip(np.searchsorted(vx, z, side="left"), 1, len(vx) - 1)
        v0, v1 = vx[j - 1], vx[j]
        h = (z - v0) / (v1 - v0)
        phi0 = (1 - h) ** 2 * (1 + 2 * h)
        phi1 = h ** 2 * (3 - 2 * h)
        psi0 = h * (1 - h) ** 2 * (v1 - v0)
        psi1 = h ** 2 * (h - 1) * (v1 - v0)
        return j - 1, j, phi0, phi1, psi0, psi1

    def operator_rows(self, z):
        """Rows of the operator matrix of the surface at ``z`` (len(z) x n)."""
        a, b, p0, p1, s0, s1 = self._basis(z)
        vop = self.vop
        return (p0[:, None] * vop[a, 0] + p1[:, None] * vop[b, 0]
                + s0[:, None] * vop[a, 1] + s1[:, None] * vop[b, 1])

    def predict(self, z):
        a, b, p0, p1, s0, s1 = self._basis(z)
        vv = self.vval
        return p0 * vv[a, 0] + p1 * vv[b, 0] + s0 * vv[a, 1] + s1 * vv[b, 1]

    def fit_stats(self):
        n = self.n
        res = self.y - self.predict(self.x)
        # exact trace of the operator (trace.hat = "exact", R's default)
        a, b, p0, p1, s0, s1 = self._basis(self.x)
        i = np.arange(n)
        vop = self.vop
        trl = float(np.sum(p0 * vop[a, 0, i] + p1 * vop[b, 0, i] + s0 * vop[a, 1, i] + s1 * vop[b, 1, i]))
        one, two = _ehg141(trl, n)
        s = math.sqrt(float(np.sum(res ** 2)) / one)
        return s, one, two, trl


def loess_band(x, y, grid, span=0.75):
    """``predict(loess(y ~ x, span = span), grid, se = TRUE)``.
    Returns ``(fit, se, df)``."""
    m = _Loess(x, y, span)
    s, one, two, _ = m.fit_stats()
    fit = m.predict(grid)
    se = s * np.sqrt(np.sum(m.operator_rows(grid) ** 2, axis=1))
    return fit, se, one * one / two
