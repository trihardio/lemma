"""Does agreement make a coin account earn more? Plan: PREREG_BOOK.md. Needs data/levels.npz (build.py).

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/signal_strength/book.py
"""
import numpy as np
import pandas as pd
from build import BOOKS2, PICKS, days, on_grid, saved
from compare import filled, fund, op, uni

A5 = ("flow", "lean", "crowd-out", "coin-pick", "winner")
a, b = days.searchsorted(pd.Timestamp("2023-12-01")), days.searchsorted(pd.Timestamp("2026-11-29"))


def books():
    lean, crowd = np.load(BOOKS2 / "lean.npz", allow_pickle=True), np.load(BOOKS2 / "crowd.npz", allow_pickle=True)
    s = pd.DataFrame(np.load(PICKS / "blind_score_clean.npy"), columns=pd.read_parquet(PICKS / "daily_open.parquet").columns)
    s = pd.DataFrame(s.loc[:, s.columns.str.startswith("binance:")].to_numpy())
    pick = ((s.rank(axis=1, ascending=False, method="first") <= 10).astype(float) - (s.rank(axis=1, method="first") <= 10).astype(float)).rolling(7, min_periods=1).sum().to_numpy() / 140
    return {"flow": saved("flow_v2"), "lean": on_grid(pd.DataFrame(lean["W"], lean["days"], lean["cols"].astype(str))),
            "crowd-out": on_grid(pd.DataFrame(np.load(BOOKS2 / "w_crowd.npy"), crowd["days"], crowd["C"].astype(str))), "coin-pick": pick, "winner": saved("picker")}


def gross1(w):
    g = np.abs(w).sum(1, keepdims=True)
    return np.where(g > 0, w / np.where(g > 0, g, 1), 0)


def pnl(w, cost=.0015, late=0):
    """Daily return of targets w: row d is traded at the open of d+1+late and held to the next open."""
    w = np.where(op > 0, w, 0)  # nothing is opened in a coin without a price
    r = np.zeros_like(filled)
    r[:-1] = np.nan_to_num(filled[1:] / np.where(filled[:-1] > 0, filled[:-1], np.nan) - 1)  # open of row to the next open
    s = 1 + late
    out = np.full(len(w), np.nan)
    n = len(w) - s - 1
    earn = (w[:n] * (np.clip(r[s:s + n], -1, 5) - np.nan_to_num(fund[s - 1:s - 1 + n]))).sum(1)
    turn = np.abs(np.diff(w, axis=0, prepend=np.zeros((1, w.shape[1])))).sum(1)[:n]
    out[:n] = earn - cost * turn
    return out[a:b], turn[a:b].mean()


def stats(x):
    eq = np.cumprod(1 + x)
    return (eq[-1] ** (365 / len(x)) - 1) * 100, x.mean() / x.std() * 365 ** .5, (1 - eq / np.maximum.accumulate(eq)).max() * 100


if __name__ == "__main__":
    B = books()
    votes = {k: np.where(np.abs(w) > 1e-4, np.sign(w), 0) for k, w in B.items()}
    votes["winner"] = np.maximum(votes["winner"], 0)  # its shorts are the hundred biggest coins, a hedge
    net = sum(votes.values())
    desk = .56 * B["flow"] + .44 * B["lean"]
    vote = np.where(np.abs(net) >= 2, net, 0)
    up, dn = np.maximum(vote, 0), np.maximum(-vote, 0)
    vote = up / np.maximum(up.sum(1, keepdims=True), 1) - dn / np.maximum(dn.sum(1, keepdims=True), 1)
    ways = {"Desk": desk, "Mix": sum(gross1(w) for w in B.values()), "Agreed desk": np.where(np.sign(desk) * net < 0, 0, desk), "Vote book": vote}
    ways = {k: gross1(w) for k, w in ways.items()} | {f"({k} alone)": gross1(w) for k, w in B.items()}
    year = np.minimum((np.arange(b - a)) // 365, 2)
    base = {}
    for name, cost, late in (("0.15% a side", .0015, 0), ("0.30% a side", .003, 0), ("a day late", .0015, 1)):
        print(f"\n{name}: % a year, Sharpe, worst fall, traded a day | at the Desk's swings, by year | Sharpe over the Desk (95% range)")
        P = {k: pnl(w, cost, late) for k, w in ways.items()}
        d = P["Desk"][0]
        rng = np.random.default_rng(3)
        idx = [np.concatenate([np.arange(s, s + 20) for s in rng.integers(0, len(d) - 20, len(d) // 20)]) for _ in range(2000)]
        for k, (x, turn) in P.items():
            if name != "0.15% a side" and k.startswith("("):
                continue
            y = x * d.std() / x.std()
            gap = [x[i].mean() / x[i].std() * 365 ** .5 - d[i].mean() / d[i].std() * 365 ** .5 for i in idx]
            r, sh, fall = stats(x)
            print(f"  {k:18s} {r:6.1f} {sh:5.2f} {fall:5.1f} {turn:5.2f} | " + " ".join(f"{(np.prod(1 + y[year == q]) - 1) * 100:6.1f}" for q in range(3))
                  + f" | {sh - stats(d)[1]:+.2f} ({np.quantile(gap, .025):+.2f} to {np.quantile(gap, .975):+.2f})")
            base[k] = x
    c = pd.DataFrame({k: base[k] for k in ways if not k.startswith("(")}).corr().round(2)
    print("\ncorrelation with the Desk:", c["Desk"].to_dict(), "| coins a day in the vote book", round(float((vote[a:b] != 0).sum(1).mean())), "| universe", int(uni[a:b].sum(1).mean()))
