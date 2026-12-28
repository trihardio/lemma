# Do Strong signals earn more than Weak ones? (written 28 December 2026, before any result)

The Signals of the Screener call a coin Strong, Medium, Weak or Split by how many ideas agree (D-257, `strength` in `src/lemma/forwardtest/signals.py`).
The thresholds were a choice. This replays that rule on the saved daily positions of the coin books.

- **Votes:** the sign of each book's saved target after the close of day d. Ideas: flow (Flow Book v2, Flow Machine), lean, crowd-out, coin-pick, winner (longs only),
  ml, miner, and the short books (shorts only): unlock, venue-fade, listing-short, team-exit, failed-bounce. Weights by today's letters, as live.
- **Level:** the live rule, unchanged. The fast copy here must equal the live function on 2,000 random coin-days.
- **Return:** from the open of d+1, in the signal's direction, after funding, less the average of all coins with a signal's universe that day.
- **Main question (one test):** 7 days, 1 January 2023 to the last common day: the daily mean of Strong minus the daily mean of Weak. t from Newey-West with 14 lags.
  Yes = above zero with t over 2, and positive in at least 3 of the 4 years. No = anything else.
- **Also shown, never used to rescue the main answer:** 1, 3 and 14 days; Medium; longs and shorts apart; raw returns; only new signals, as the pop-up rings them,
  after 0.3% costs; entering a day late; only coins trading $5m a day or more.
- **Is it agreement or only better books?** Strong against a lone idea of letter A, and Strong counted without the letters.
- **Known weakness:** the books were chosen on these same years, so the level of every return is flattered. The gap between Strong and Weak is flattered less, not zero.
- **Not testable:** IDX and US. No IDX stock can be Strong on its stock pickers alone, and US symbols have one idea each.

## Changed before any return was looked at (28 December 2026)
- The five short books are left out: their saved trades do not add back to zero, so closed shorts stay open. On today's live signals this changes 2 of 304 readings and none of the 56 Strong ones.
- Miner All counts from 0.1% of the account: below that the saved targets hold dust that the live account does not (315 coins a day against 153).
- Big Money Lean's saved positions begin in November 2023, so in 2023 most Strong readings come from six ideas.
