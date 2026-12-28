# A second letter A idea for IDX (written 28 December 2026, before any result)

Letter A in the app: the reviewer's rebuild agrees, worst fall within 25%, Sharpe 1.5 or better, earns without its best year, over 5% a year in the last three years.
IDX has the vote books (A). The neural ranking has one A account (ten names, waits while fewer than 40% of stocks are over their 50-day average) and one that is
always in the market (Neural Three, average of six: 42.8% a year, Sharpe 1.85, fall 25.2%: letter C by 0.2 points).

**Looked at and refused, from the records:** Report Vote Book (Sharpe 1.38, fall 27.5%, 2025 and two stocks), IDX Opening Range Break v4 (a random hour does nearly as well,
its average entry day without the five best loses, no hourly bars for 2023-24), Rescue + Events + Opener in one account (a bundle of letters C, C and D is not one idea).

**Tested here:** the average of six with a rule that already runs in another account, nothing newly tuned, on the reviewer's simulator (`round23/review_costs_stocks`, n1.py):
1. **List:** never holds a stock on the do-not-hold list (directors sold, index changes), each year's list as the round 21 reviewer picked it from earlier years, 2022 on.
2. **Gate:** buys only while over 40% of liquid stocks are above their 50-day average, as Neural Rank does. A shut gate forces no sale.
3. **Both.**

**A version is worth an account when all of these hold:** letter A by the app's rule; Sharpe above the unchanged book at 1x and at 2x costs; still so one session late;
the gain is there in more years than not; for the list, it beats 90% of 60 twins (the same flags dealt to other liquid stocks on the same days).
A fall of 24.9% instead of 25.2% alone is not a gain. Three versions are tried. Someone else then checks it before it goes on paper.

## Result (28 December 2026): no version is worth an account
Reviewer's simulator, my copy gives his saved plan exactly. 2011 to 21 December 2026; the 4% band is used in every year (his 42.8 / 1.85 / 25.2 picks the band each January).

| | A year | Sharpe | Fall | Fall, one session late | Sharpe at 2x costs | Against unchanged, equal swings |
|---|---|---|---|---|---|---|
| Unchanged | 42.7% | 1.87 | 23.8 | 25.5 | 1.55 | |
| List | 43.3% | 1.88 | 23.6 | 25.5 | 1.56 | +0.3 a year, t 0.6, 4 of 16 years |
| Gate | 35.6% | 1.71 | 23.4 | 22.3 | 1.41 | -3.5 a year, t -2.3, 3 of 16 years |
| Both | 35.8% | 1.72 | 23.7 | 22.5 | 1.42 | -3.2 a year, t -2.1, 3 of 16 years |

- The list fails "better in more years than not" (2 of 5 since it exists), so the twins were not run. The gate loses.
- The fall of the average of six is 23.8 to 25.5 whatever is done: its letter C is a matter of a day. The letter stays, because picking the kinder number is not a finding.
- **Recovery Leaders** (letter B): Sharpe 1.45 on paper, 1.88 in the review. The gap is interest on idle money (about 80% of it), not stock picking: over bills the review has 1.35.
- **Already there:** Neural Rank Book has letter A (Sharpe 1.5, fall 24.3) and waits in cash: 27% of stocks are over their 50-day average, it buys above 40%.
