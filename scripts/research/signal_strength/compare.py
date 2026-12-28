"""Do Strong signals earn more than Weak ones? Reads data/levels.npz (build.py), answers the questions of PREREG.md. Returns in % after funding, less the day's average coin."""
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
z = np.load(H / "data/levels.npz")
days, V, side, lev, flat, uni, op, fund, qv = pd.DatetimeIndex(z["days"]), z["V"], z["side"], z["lev"], z["flat"], z["uni"], z["open"].astype(float), z["fund"], z["qv"]
last = np.flatnonzero((V != 0).any(2).all(0))[-1]  # the last day on which every idea has a position
a, yr = days.searchsorted(pd.Timestamp("2023-01-01")), days.year.to_numpy()
filled = pd.DataFrame(op).ffill(limit=20).to_numpy()  # a coin that is delisted keeps its last price: the loss counts
cumf = np.cumsum(np.nan_to_num(fund), 0)


def forward(h, late=0):
    out = np.full(op.shape, np.nan)
    s = 1 + late
    n = len(op) - s - h
    out[:n] = filled[s + h:s + h + n] / np.where(op[s:s + n] > 0, op[s:s + n], np.nan) - 1 - (cumf[s + h - 1:s + h - 1 + n] - cumf[s - 1:s - 1 + n])
    return np.clip(out, -1, 5)  # a loss on a short stays a loss of up to 5 times


def nw(x, lags):
    x = x[np.isfinite(x)]
    e, n = x - x.mean(), len(x)
    v = e @ e / n + 2 * sum((1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, lags + 1))
    return x.mean() / np.sqrt(v / n)


def daily(mask, r):
    m = mask & np.isfinite(r)
    n = m.sum(1)
    return np.where(n >= 3, np.where(m, r, 0).sum(1) / np.maximum(n, 1), np.nan)


def signed(h, late=0, raw=False):
    f = forward(h, late)
    if not raw:
        u = uni & np.isfinite(f)
        f = f - (np.where(u, f, 0).sum(1) / np.maximum(u.sum(1), 1))[:, None]
    return f * side * 100


W = np.zeros(len(days), bool)
W[a:last + 1] = True


def line(name, A, B, r, h, by_year=False):
    x, y = daily(A, r), daily(B, r)
    d = np.where(W, x - y, np.nan)
    ok = np.isfinite(d)
    txt = f"{name:44s} {np.nanmean(x[ok]):+6.2f} {np.nanmean(y[ok]):+6.2f}  gap {np.nanmean(d):+6.2f}  t {nw(d, max(2 * h, 3)):+5.2f}  days {ok.sum()}"
    if by_year:
        txt += "  " + " ".join(f"{q}: {np.nanmean(d[yr == q]):+.2f}" for q in range(2023, 2027))
    print(txt)


S, M, K, X = lev == 3, lev == 2, lev == 1, lev == -1
r7 = signed(7)
A = np.isin(np.arange(len(V)), [0, 1, 2, 3, 4])  # flow, lean, crowd-out, coin-pick, winner: letter A
nA = ((V[A] == side) & (side != 0)).sum(0)
if __name__ == "__main__":
    print("window", days[a].date(), "to", days[last].date(), "| coin-days", {k: int((m & W[:, None]).sum()) for k, m in (("strong", S), ("medium", M), ("weak", K), ("split", X))})
    print("\nMAIN, 7 days, % a signal")
    line("Strong against Weak", S, K, r7, 7, True)
    print("\nbeside it")
    line("Strong against Medium", S, M, r7, 7, True)
    line("Medium against Weak", M, K, r7, 7, True)
    for h in (1, 3, 14):
        line(f"Strong against Weak, {h} days", S, K, signed(h), h, True)
    line("longs only", S & (side == 1), K & (side == 1), r7, 7, True)
    line("shorts only", S & (side == -1), K & (side == -1), r7, 7, True)
    line("raw, not against the average coin", S, K, signed(7, raw=True), 7, True)
    line("a day late", S, K, signed(7, 1), 7, True)
    big = qv >= 5e6
    line("coins over $5m a day", S & big, K & big, r7, 7, True)
    print("\nagreement or better books?")
    lone = K & ((V[A] != 0).sum(0) == 1) & ((V != 0).sum(0) == 1)
    line("Strong against one lone A idea", S, lone, r7, 7, True)
    line("Weak: a lone A idea against a lone C or D", lone, K & ((V[A] != 0).sum(0) == 0), r7, 7, True)
    print("\nby how many A ideas are on the signal's side (7 days, % a signal, t against zero)")
    for k in range(6):
        d = np.where(W, daily((nA == k) & (lev > 0), r7), np.nan)
        if np.isfinite(d).sum() > 200:
            print(f"  {k}: {np.nanmean(d):+.2f}  t {nw(d, 14):+.2f}  coins a day {((nA == k) & (lev > 0))[W].sum(1).mean():.0f}  days {np.isfinite(d).sum()}  " + " ".join(f"{q}: {np.nanmean(d[yr == q]):+.2f}" for q in range(2023, 2027)))
    line("letters ignored: Strong against Weak", (flat == 3) & (side != 0), (flat == 1) & (side != 0), r7, 7, True)
    print("\nnew signals only (not that level and side the day before), after 0.3% costs, against the average coin")
    new = lambda m: m & ~(np.r_[np.zeros((1, m.shape[1]), bool), m[:-1]] & np.r_[np.zeros((1, m.shape[1]), bool), side[1:] == side[:-1]])
    for name, m in (("Strong", S), ("Medium", M), ("Weak", K)):
        for h in (3, 7):
            r = signed(h)
            d = np.where(W, daily(new(m), r), np.nan) - .3
            q = r[new(m) & W[:, None]]
            q = q[np.isfinite(q)] - .3
            print(f"  {name:7s} {h} days: {np.nanmean(d):+.2f}  t {nw(d, 2 * h):+.2f}  won {100 * (q > 0).mean():.0f}%  middle {np.median(q):+.2f}  signals a day {new(m)[W].sum(1).mean():.0f}  " + " ".join(f"{y}: {np.nanmean(d[yr == y]):+.2f}" for y in range(2023, 2027)))
