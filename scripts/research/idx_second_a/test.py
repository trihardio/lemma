"""Neural Three, average of six, with the do-not-hold list, the breadth gate, or both. Plan: PREREG.md. The simulator is the round 23 reviewer's (acct.py, n1.py);
only the ranked list and the buying are changed here.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/idx_second_a/test.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
R = H.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(R / "round23/review_costs_stocks"), str(R / "round21/review_vetoes")]
import n1
from i_util import mask
from n1 import NB, NS, POOL, SIX, TK, TR, V20, F, N, O, T, X, acc, days, diff, stat, w0, yr

AD = n1.AD
FLAGS = pd.read_parquet(R / "round21/review_vetoes/data/my_idx_flags.parquet")
PICKS = json.loads((R / "round21/review_vetoes/data/my_idx_picks.json").read_text())["picks"]


def ban(lag=0, flags=FLAGS):
    m = np.zeros((T, N), bool)
    for y, L in PICKS.items():
        m[yr == int(y)] = mask(flags, days, X["names"], [tuple(q) for q in L], lag)[yr == int(y)]
    return m


def breadth():
    f = pd.DataFrame(np.where(np.isfinite(F) & (F > 0), F, np.nan))
    up = (f > f.rolling(50, min_periods=50).mean()).to_numpy()
    return (up & POOL).sum(1) / np.maximum(POOL.sum(1), 1)


def ranks(off, top=60):
    s = np.load(R / "round23/review_costs_stocks/data/score_refit.npy")
    s = np.where(POOL & np.isfinite(s) & ~off, s, -np.inf)
    o = np.argsort(-s, axis=1, kind="stable")[:, :top]
    ok = np.take_along_axis(s, o, 1) > -np.inf
    return [list(a[b]) for a, b in zip(o, ok, strict=True)]


def book(rk, K, E, off, gate, plan, w, cx=1., start=w0, M=4):
    """The reviewer's slot book (n1.book) with a gate on buying. A gate that is always open gives his plan again (checked in main)."""
    q, sell, cash, eq, pend, idle = {}, set(), 1., 1., [], {}
    for t in range(start, T):
        for j in list(sell):
            if TR[t, j] and not NS[t, j]:
                cash += q.pop(j) * (O[t, j] - cx * TK[t, j]) * (1 - .0025 * cx)
                sell.discard(j)
        for j, amt in pend:
            if not TR[t, j] or NB[t, j]:
                continue
            p = O[t, j] + cx * TK[t, j]
            lot = 100 * p / AD[t, j] * eq / 1e8
            x = np.floor(min(amt, cash / (1 + .0015 * cx)) / lot + 1e-9) * lot
            if x > 0:
                q[j] = x / p
                cash -= x * (1 + .0015 * cx)
        pend = []
        for j in list(q):
            idle[j] = 0 if TR[t, j] else idle.get(j, 0) + 1
            if idle[j] >= 60:
                cash += .5 * q.pop(j) * F[t, j]
                sell.discard(j)
        eq = cash + sum(n * F[t, j] for j, n in q.items())
        if (t - w0) % E == off:
            best = rk[t]
            keep = set(best[:M * K])
            sell = {j for j in q if j not in keep}
            room = K - len(q) + len(sell)
            free = cash + sum(q[j] * F[t, j] for j in sell) * .9975
            for j in [j for j in best[:K] if j not in q][:room] if gate[t] else []:
                a = max(min(eq / K, .05 * V20[t, j] * eq / 1e8, free), 0)
                pend.append((j, a))
                free -= a
        for j, n in q.items():
            if j not in sell:
                plan[t, j] += w * n * F[t, j] / eq
        for j, a in pend:
            plan[t, j] += w * a / eq


def plan(off, gate, cx=1., start=w0):
    P, rk = np.zeros((T, N)), ranks(off)
    for K, E, _ in SIX:
        for o in range(E):
            book(rk, K, E, o, gate, P, 1 / len(SIX) / E, cx, start)
    return P


def letter(s, r):
    y = [v for k, v in s["years"].items() if k >= 2011]
    recent = [s["years"][k] for k in (2024, 2025, 2026)]
    a_year = lambda v: (np.prod([1 + x / 100 for x in v]) ** (1 / len(v)) - 1) * 100
    bad = [n for n, ok in (("fall", s["dd"] <= 25), ("sharpe", s["sharpe"] >= 1), ("best year", a_year([*sorted(y)[:-1], 0]) > 0), ("recent", a_year(recent) > 5)) if not ok]
    return ("A" if s["sharpe"] >= 1.5 else "B") if not bad else "not A: " + ", ".join(bad)


if __name__ == "__main__":
    none, open_, br = np.zeros((T, N), bool), np.ones(T, bool), breadth()
    shut = br <= .40
    print("gate shut on", round(100 * shut[yr >= 2011].mean()), "% of days; last ten sessions' breadth", br[-10:].round(2), "| flagged pool stocks a day by year", {y: round(float((ban() & POOL)[yr == y].sum(1).mean()), 1) for y in range(2022, 2027)})
    V = {"unchanged": (none, open_), "list": (ban(), open_), "gate": (none, ~shut), "both": (ban(), ~shut)}
    out = {}
    for cx in (1., 2.):
        for k, (b, g) in V.items():
            P = plan(b, g, cx)
            if k == "unchanged":
                old = np.load(R / f"round23/review_costs_stocks/data/N6_refit_{cx:.0f}.npy")
                print(f"x{cx:.0f} my copy against the reviewer's saved plan: largest difference {np.abs(P - old).max():.6f}")
            for lag in (0, 1) if cx == 1 else (0,):
                r = acc(P, .04, 1, cx=cx, lag=lag)["ret"]
                out[k, cx, lag] = r
                s = stat(r)
                base = out["unchanged", cx, lag]
                i5 = yr >= 2022
                print(f"x{cx:.0f} late {lag} {k:10s} {s['cagr']:5} a year, Sharpe {s['sharpe']:.2f}, fall {s['dd']:4}, without best year {s['ex1']:5} | letter {letter(s, r)} | "
                      + ("" if k == "unchanged" else f"all years {diff(r, base)} | 2022 on {diff(r, base, i5)}"))
                if cx == 1 and lag == 0:
                    dd = 1 - np.cumprod(1 + r[yr >= 2011]) / np.maximum.accumulate(np.cumprod(1 + r[yr >= 2011]))
                    print("     by year", s["years"], "| worst fall on", str(days[yr >= 2011][dd.argmax()])[:10], "| money in stocks now", round(float(P[-1].sum()), 2))
    np.savez_compressed(H / "data/returns.npz", days=days.to_numpy(), **{f"{k}_{c:.0f}_{g}": r for (k, c, g), r in out.items()})
    vote = pd.read_csv(R / "round23/review_costs_stocks/returns_rebuilt_vote_edge.csv", parse_dates=["date"]).set_index("date")["ret"]
    for k in V:
        x = pd.Series(out[k, 1., 0], days).reindex(vote.index)
        j = pd.concat([x, vote], axis=1).dropna()
        wk = ((1 + j).resample("W").prod() - 1)
        print(f"correlation with the Vote Book, {k}: daily {j.corr().iloc[0, 1]:.2f}, weekly {wk.corr().iloc[0, 1]:.2f}")
