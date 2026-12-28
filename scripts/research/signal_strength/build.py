"""Replays the Signals' votes and levels on the saved daily positions of the coin books: data/levels.npz (days x coins). Plan: PREREG.md.

    .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/signal_strength/build.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
R = H.parent
sys.path.insert(0, str(R.parents[1] / "src"))
ONE, BOOKS2, PICKS = R / "round21/one_account/data", R / "round22/coin_books_2/data", R / "round22/picks_coins/data"
TINY = 1e-4  # a position under 0.01% of the account is no position
POINTS = {"flow": 3, "lean": 3, "crowd-out": 3, "coin-pick": 3, "winner": 3, "miner": 1, "ml": .5}
FAMILY = {"flow": 0, "coin-pick": 0, "winner": 0, "ml": 0, "miner": 0, "lean": 1, "crowd-out": 1}
IDEAS = list(POINTS)

op = pd.read_parquet(PICKS / "daily_open.parquet")
op = op.loc[:, op.columns.str.startswith("binance:")]
op.columns, op.index = op.columns.str[8:], op.index.tz_localize(None)
days, coins = op.index, op.columns


def on_grid(w):
    w = w.copy()
    w.index = pd.DatetimeIndex(w.index).tz_localize(None).normalize()
    return w.reindex(index=days, columns=coins).fillna(0.0).to_numpy()


def sign(w, only=0, least=TINY):
    s = np.where(np.abs(w) > least, np.sign(w), 0).astype(np.int8)
    return np.where(s == only, s, 0).astype(np.int8) if only else s


def saved(name):
    return on_grid(pd.read_parquet(ONE / f"T_{name}.parquet"))


def votes():
    lean, crowd = np.load(BOOKS2 / "lean.npz", allow_pickle=True), np.load(BOOKS2 / "crowd.npz", allow_pickle=True)
    a, b = sign(saved("flow_v2")), sign(saved("flow_machine"))
    score = pd.DataFrame(np.load(PICKS / "blind_score_clean.npy"), columns=pd.read_parquet(PICKS / "daily_open.parquet").columns)
    score = score.loc[:, score.columns.str.startswith("binance:")].to_numpy()
    rank = pd.DataFrame(score)
    top, low = rank.rank(axis=1, ascending=False, method="first") <= 10, rank.rank(axis=1, method="first") <= 10
    held = (top.astype(int) - low.astype(int)).rolling(7, min_periods=1).sum()  # ten a side a day, each for a week
    out = {"flow": np.sign(a + b).astype(np.int8), "lean": sign(on_grid(pd.DataFrame(lean["W"], lean["days"], lean["cols"].astype(str)))),
           "crowd-out": sign(on_grid(pd.DataFrame(np.load(BOOKS2 / "w_crowd.npy"), crowd["days"], crowd["C"].astype(str)))),
           "coin-pick": np.sign(held.to_numpy()).astype(np.int8), "winner": sign(saved("picker"), 1), "ml": sign(saved("ml_book")), "miner": sign(saved("miner"), least=1e-3)}
    held_any = (np.abs(saved("flow_v2")) + np.abs(saved("miner")) + np.abs(saved("ml_book")) + np.abs(saved("picker")) > TINY)
    for v in out.values():
        held_any |= v != 0
    return np.stack([out[k] for k in IDEAS]), held_any


def levels(V, points=POINTS):
    """(side, level): level 3 Strong, 2 Medium, 1 Weak, -1 Split, 0 nothing."""
    p = np.array([points[k] for k in IDEAS], dtype=np.float32)[:, None, None]
    L, S = ((V == 1) * p).sum(0), ((V == -1) * p).sum(0)
    side = np.where(L >= S, 1, -1)
    n = (V == side).sum(0)
    fam = sum(np.any([(V[i] == side) for i, k in enumerate(IDEAS) if FAMILY[k] == f], axis=0).astype(int) for f in set(FAMILY.values()))
    tot = L + S
    share = np.where(tot > 0, np.maximum(L, S) / np.where(tot > 0, tot, 1), 0)
    lev = np.where(tot == 0, 0, np.where(share < .6, -1, np.where((n >= 3) & (fam >= 2) & (share >= .75), 3, np.where(n >= 2, 2, 1))))
    return np.where(lev > 0, side, 0).astype(np.int8), lev.astype(np.int8), n.astype(np.int8)


def same_as_live(V, side, lev, k=2000):
    from lemma.forwardtest import signals
    letter = {3: "A", 1: "C", .5: "D"}
    rule = {i: signals.ideas()[i]["rules"][0] for i in IDEAS}
    acc = {rule[i]: {"grade": letter[POINTS[i]], "no_money": False, "name": i} for i in IDEAS}
    rows, cols = np.nonzero(lev)
    bad = 0
    for j in np.random.default_rng(1).choice(len(rows), k, replace=False):
        d, c = rows[j], cols[j]
        xs = [{"rule": rule[i], "side": "long" if V[n, d, c] > 0 else "short", "next": None, "since": None, "new": False, "stop": None} for n, i in enumerate(IDEAS) if V[n, d, c]]
        r = signals.strength(xs, acc)
        want = ({3: "Strong", 2: "Medium", 1: "Weak", -1: "Split"}[lev[d, c]], {1: "long", -1: "short", 0: None}[side[d, c]])
        bad += (r["level"], r["side"]) != want
    return bad


if __name__ == "__main__":
    V, uni = votes()
    side, lev, n = levels(V)
    _, flat, _ = levels(V, dict.fromkeys(IDEAS, 1.0))
    print("differs from the live rule on", same_as_live(V, side, lev), "of 2000")
    crowd = np.load(BOOKS2 / "crowd.npz", allow_pickle=True)
    ret = pd.DataFrame(crowd["ret"], crowd["days"], crowd["C"].astype(str))
    fund = pd.DataFrame(crowd["ret"] - crowd["net"], crowd["days"], crowd["C"].astype(str))
    e, k = op["ETHUSDT"], pd.Timestamp("2024-06-10")
    D = pd.Timedelta(days=1)
    print("saved return of row d", round(float(ret.loc[k, "ETHUSDT"]), 5), "| open d+1 to d+2", round(e[k + 2 * D] / e[k + D] - 1, 5), "| open d to d+1", round(e[k + D] / e[k] - 1, 5), "| funding row", float(fund.loc[k, "ETHUSDT"]))
    qv = pd.read_parquet(PICKS / "daily_qv.parquet")
    qv = qv.loc[:, qv.columns.str.startswith("binance:")]
    qv.columns = qv.columns.str[8:]
    np.savez_compressed(H / "data/levels.npz", days=days.to_numpy(), coins=coins.to_numpy().astype(str), V=V, side=side, lev=lev, n=n, flat=flat, uni=uni, open=op.to_numpy(np.float32),
                        fund=fund.reindex(index=days, columns=coins).fillna(0).to_numpy(np.float32), qv=qv.rolling(30, min_periods=5).median().to_numpy(np.float32))
    y = days.year.to_numpy()
    for yy in range(2022, 2027):
        m = y == yy
        print(yy, "coins a day: strong", round((lev[m] == 3).sum(1).mean(), 1), "medium", round((lev[m] == 2).sum(1).mean(), 1), "weak", round((lev[m] == 1).sum(1).mean(), 1), "split", round((lev[m] == -1).sum(1).mean(), 1),
              "| votes a day", {k: round((V[i][m] != 0).sum(1).mean()) for i, k in enumerate(IDEAS)})
