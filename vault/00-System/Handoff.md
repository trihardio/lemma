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

## 2026-12-28, 23:30 (tab "Signals tab and setup scanner")
**One thing is open, the scan popup's Chart rules part (below).** Rassam gave the word "release" with "saveall", so this entry ships with the work below.
- **Done (D-257):** signals say why, when they leave and how strong they are; the strategies of rounds 19 to 23 open first in the swing and intraday scan; a small line drops from the top of the screen for a new signal. The 46 ideas behind the 78 accounts are in `config/signal_ideas.yaml`, the counting in `src/lemma/forwardtest/signals.py`, the line in `ui/src/components/Pops.tsx`.
- **Done (D-258):** only ideas with a letter A account vote on strength.
- **Tested, no gain:** Strong coins beat Weak ones by 0.19% over 7 days (t 0.65), and an account that trades only where ideas agree earns no more than Coin Desk. [[2026-12-28 Do Strong signals earn more]].
- **Done (D-259):** no new letter A idea for IDX. The second one exists and waits in cash: Neural Rank Book buys when more than 40% of stocks are over their 50-day average. The pop-up is smaller.
- **Open:** the scan popup scrolls as one page now (D-259), but its Chart rules part is shorter than the popup, so its heading stops about 320 px below the top and never fills the window, which Rassam wants. The tab "Scan for setups scroll position persistence" fixes that and keeps the scroll place when the popup opens again.
**Good to know:** a new paper account needs a line in `config/signal_ideas.yaml`, or a test fails. In a style file use `transform` alone, never beside `translate`: the build merges the two (a guard test refuses it).
**Not checked:** a pop-up from a real new signal (only simulated ones were seen in the running app), the installed desktop app and Windows.
**Running:** nothing from this tab.
**Waits for Rassam:** should idle rupiah in the IDX paper accounts earn interest? Recovery Leaders would then probably be an A, for the interest and not for better picks.

## 2026-12-28, 15:00 (tab "Screener picks loading visuals")
**Nothing is half done.** Rassam gave the word "release" with "saveall", so this entry ships with the work below and with D-253 and D-254 of the tab "Work week brief written pieces".
- **Done (D-255):** partial take-profits on paper trades: `_check_tps` and `_take_tps` in `src/lemma/forwardtest/broker.py`, the ticket and open trades in `ui/src/components/PaperPanel.tsx`, the lines in `ui/src/chart/PaperLines.tsx`.
- **Done (D-256):** ⌘ or Ctrl snaps before a drawing is placed, and each tool remembers its last preset.
**Good to know:** if every Yahoo price fails with "unable to open database file", the folder `Library/Caches/py-yfinance` was removed while the app ran. `make api-reload` makes it again (seen on 28 December).
**Not checked:** a partial take-profit filling on a live price (only on made-up bars), the order of the price tags on screen when two levels are close, the installed desktop app and Windows.
**Running:** nothing from this tab.
**Waits for Rassam:** nothing.

## 2026-12-25, 22:00 (tab "Work week brief written pieces")
**Nothing is half done.** Everything here is released in commit `1e043d48` (28 December).
- **Done (D-253):** a paper account that hits its stop trades on, marked "no real money" for good. The list of accounts is cut on 31 March 2027, not now.
- **Done (D-254):** every strategy written in code gives its signals in the Screener popup (Signals) and on the chart: a count in the legend, a list in the side panel, arrows. Retired chart rules run in the IDX and US scans as watch only.
- **Changed since (28 December, tab "Signals tab and setup scanner"):** how signals count and where they show is now D-257 and D-258 in the [[Decision Log]]. A new account also needs its line in `config/signal_ideas.yaml`.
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
