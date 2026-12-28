"""Checks on compare.py: new signals counted by hand, a placebo that swaps the coins, and the gap by number of letter A ideas (looked at after the result)."""
import numpy as np
from compare import K, S, W, daily, lev, line, nA, r7, side, signed

n = sum(1 for d in np.flatnonzero(W)[:400] for c in np.flatnonzero(S[d]) if not (S[d - 1, c] and side[d - 1, c] == side[d, c]))
print("new Strong signals a day, counted by hand over the first 400 days:", n / 400)
q = np.isfinite(r7)
print("strong coin-days in the window", int((S & W[:, None]).sum()), "of them with a price", int((S & q & W[:, None]).sum()))
raw = signed(7) * np.where(side == 0, 1, side)  # back to the coin's own return against the average coin
rng, d0 = np.random.default_rng(7), np.where(W, daily(S, r7) - daily(K, r7), np.nan)
real, out = np.nanmean(d0), []
live = np.flatnonzero((lev != 0).any(0))
for _ in range(200):
    p = np.arange(lev.shape[1])
    p[live] = rng.permutation(live)
    r = raw * side[:, p]
    out.append(np.nanmean(np.where(W, daily(S[:, p], r) - daily(K[:, p], r), np.nan)))
out = np.array(out)
print(f"gap {real:+.2f}; with coins swapped {out.mean():+.2f}, spread {out.std():.2f}; {100 * (out >= real).mean():.0f}% of the swaps do as well")
e = d0[np.isfinite(d0)]
b = np.array([np.mean([e[s:s + 30].mean() for s in rng.integers(0, len(e) - 30, len(e) // 30)]) for _ in range(4000)])
print("gap, 95% range from 30-day blocks", np.round(np.quantile(b, [.025, .975]), 2))
print("\nfound afterwards, not part of the plan")
line("three or more A ideas against one", (nA >= 3) & (lev > 0), (nA == 1) & (lev > 0), r7, 7, True)
line("two or more A ideas against one", (nA >= 2) & (lev > 0), (nA == 1) & (lev > 0), r7, 7, True)
line("one or more A ideas against none", (nA >= 1) & (lev > 0), (nA == 0) & (lev > 0), r7, 7, True)
