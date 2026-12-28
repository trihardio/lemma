---
type: system
tags: [system, handoff]
updated: 2026-12-28
source: claude
---
# Handoff

Where the last closed tab left off, for any new or running Claude tab. Written on Rassam's word "saveall"
([[Trigger Words]]). Newest first; keep the latest five. This note points to the work, and the linked notes hold the
detail. Check the state of a file before relying on a line here.

## 2026-12-28, 15:00 (tab "Screener picks loading visuals")
**Nothing is half done.** Rassam gave the word "release" with "saveall", so this entry ships with the work below and with D-253 and D-254 of the tab "Work week brief written pieces".
- **Done (D-255):** partial take-profits on paper trades: `_check_tps` and `_take_tps` in `src/lemma/forwardtest/broker.py`, the ticket and open trades in `ui/src/components/PaperPanel.tsx`, the lines in `ui/src/chart/PaperLines.tsx`.
- **Done (D-256):** ⌘ or Ctrl snaps before a drawing is placed, and each tool remembers its last preset.
**Good to know:** if every Yahoo price fails with "unable to open database file", the folder `Library/Caches/py-yfinance` was removed while the app ran. `make api-reload` makes it again (seen on 28 December).
**Not checked:** a partial take-profit filling on a live price (only on made-up bars), the order of the price tags on screen when two levels are close, the installed desktop app and Windows.
**Running:** nothing from this tab.
**Waits for Rassam:** nothing.

## 2026-12-25, 22:00 (tab "Work week brief written pieces")
**Nothing is half done, and nothing after `c019707d` is committed.** It waits for Rassam's "release".
- **Done (D-253):** a paper account that hits its stop trades on, marked "no real money" for good. The list of accounts is cut on 31 March 2027, not now.
- **Done (D-254):** every strategy written in code gives its signals in the Screener popup (Signals) and on the chart: a count in the legend, a list in the side panel, arrows. Retired chart rules run in the IDX and US scans as watch only.
**Good to know:** two halves of the test suite may not run at the same time with `test_strategy_editor.py` in one and `test_screener_scan.py` in the other: the first writes a file into `strategies/` for a moment.
**Not checked:** the installed desktop app and Windows.
**Waits for Rassam:** nothing.

## 2026-12-25, 20:50 (tab "Round 23 3 p.m. deadline")
**Nothing is half done.** Rassam gave the word "release" at 20:45, so this entry ships with the round. Round 23 ran from 07:22: 16 labs, 26 claims, all reviewed (15 held, 11 weaker). Results: [[2026-12-25 Strategies round 23]], choices: D-252, log: `scripts/research/round23/STATE.md`.
- **Done:** nine new paper accounts and "The Whole Plan" (adds six of them up, places no orders), a pass line and a drop line on every account, a warning beside IDX stocks with weak quarterly earnings, and repairs to accounts
  that traded late or could not book a day.
- **Changed for tests:** a test of a paper account must patch `bot.DIR` and its cache folder. Once an account is live, the running app holds the same lock and files.
**Next tab, start here:** between 1 and 4 January 2027 run `wire_fix_clock.py` and `wire_small_coin_carry_five.py` (`days`, then `picks`) in `scripts/research/round23/`, set new shares in
`config/round23/whole_plan.json`, and reload the app.
**Not checked:** a real broker's margin for small companies, real opening fills, and the new stock accounts on their first live session (Monday 28 December).
**Known:** Leveraged Engines A and B show about $122 and $70 too much until that session. The LSE Data allowance is used up until 08:00 on 26 December.
**Running:** nothing from this tab.
**Waits for Rassam:** nothing. The two open questions are answered in D-253: a stopped account trades on, marked "no real money", and the list is cut on 31 March 2027, not now.

## 2026-12-25, 07:20 (tab "Rounds 20-22 results and improvements")
**Nothing is half done.** This tab answered questions and wrote notes; it changed no app code.
- **Done:** the results of rounds 20 to 22 told to Rassam, a map of what future rounds could do better ([[2026-12-25 Map of the next rounds]]), and six habits at the top of the `round` skill (D-251).
- **Done:** videos of every loading and waiting animation, in `Lemma animations` in Rassam's Movies folder, not in the repo.
**Next tab, start here:** when Rassam asks for round 23, the `round` skill leads the way. The habits are approved, the themes for rounds 23 to 26 are only a proposal, and nobody has started recording the data the map lists.
**Not checked:** the habits have not been used in a round yet.
**Other tabs:** "Work week brief written pieces" is fixing how bar replay starts and then releases the whole tree. "Coordinating parallel Claude tabs cleanup" tidies up after the others.
**Running:** nothing from this tab.
**Waits for Rassam:** whether the themes for rounds 23 to 26 are the right ones.

## 2026-12-25, 07:30 (tab "Work week brief written pieces")
**Nothing is half done.** Everything this tab built is released: commits `f41d1611` (D-249, D-250) and `9c3e6bd7` (bar replay starts wherever he presses, also on a drawn line; the round habits of D-251). Rebuilt into the app at 07:19. The running app has the same code; 68 paper accounts, none with an error.
- **Done (D-249):** opening Brief > World week writes the thesis of the newest finished week by itself. The mic hears tickers and shows the words while he talks. The Insider's neural core moves.
- **Done (D-250):** all 112 strategies in every drop-down, with search; a picture while the scan runs; about forty faults from two hunts through every screen and two reviews.
**Next tab, start here:**
1. **The first thesis that starts by itself is still to come.** The one of 2026-W51 was started by this tab. The week of 25 December ends at 17:00 New York, 06:00 local on 26 December. When Rassam opens World week after that, the
   page builds the report, then ten bots write for about 12 minutes. Look at it then: one run only, saved as `vault/30-Research/World Week/2026-W52 World week.md`, and shown on the page.
2. Two open lines from this tab are in the Inbox of the [[Dev Board]]: chart tools nobody has searched yet, and the IDX's closed days of 2028.
**Good to know:** a quantity from `risk.plan` is in price units (ounces, not contracts), and the paper accounts multiply it by price moves, so never turn it into contracts there. Read a typed number with `typedNumber`
(`ui/src/lib/format.ts`) and say a size with `sizeWords` (`ui/src/lib/size.ts`). Exchange holidays are in `ui/src/lib/hours.ts`, for the screens only: the bots do not read them.
**Not checked:** his own voice and microphone, the installed desktop app, Windows. Stock analyses saved before 25 December keep the old words until they are refreshed.
**Running:** nothing from this tab.
**Waits for Rassam:** nothing.
