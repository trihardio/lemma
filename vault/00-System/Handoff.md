---
type: system
tags: [system, handoff]
updated: 2026-12-29
source: claude
---
# Handoff

Where the last closed tab left off, for any new or running Claude tab. Written on Rassam's word "saveall"
([[Trigger Words]]). Newest first; keep the latest five. This note points to the work, and the linked notes hold the
detail. Check the state of a file before relying on a line here.

## 2026-12-29, evening (tab "Scan for setups scroll position persistence")
**Nothing is half done.** Rassam typed "saveall release", so this entry ships with the work below.
- **Done (D-260), scan popup:** Chart rules scrolls up until it fills the window, and the popup opens again at the same place with the same search, filters and open rows (`keep` in `ui/src/chart/Dialog.tsx`). A reload of the app forgets the place.
- **Done (D-260), files:** Pip, the box on Today, every Desk bot, Say your trade and Build a strategy take pictures, PDFs and text files, by paperclip, paste or drop. Start from `ui/src/desk/Attach.tsx` and `src/lemma/core/attachments.py`.
- **Checks to run again after work there:** `ui/tests/look/scan-scroll.js` (in a browser), `tests/test_attachments.py`, `ui/tests/attach.test.ts`.
**Good to know:** the question text carries the file mark, `[Attached: id/name]`. Anything new that shows a question must draw it with `Asked` or `questionLine`, or the raw mark appears.
**Not checked:** a real question with a PDF, a drag from Finder, the installed desktop app, Windows. Excel, Word and HEIC files are refused on purpose. Stored files in `data/cache/attachments/` are never cleaned up.
**Running:** nothing from this tab.

## 2026-12-28, 23:30 (tab "Signals tab and setup scanner")
Rassam gave the word "release" with "saveall", so this entry ships with the work below.
- **Done (D-257):** signals say why, when they leave and how strong they are; the strategies of rounds 19 to 23 open first in the swing and intraday scan; a small line drops from the top of the screen for a new signal. The 46 ideas behind the 78 accounts are in `config/signal_ideas.yaml`, the counting in `src/lemma/forwardtest/signals.py`, the line in `ui/src/components/Pops.tsx`.
- **Done (D-258):** only ideas with a letter A account vote on strength.
- **Tested, no gain:** Strong coins beat Weak ones by 0.19% over 7 days (t 0.65), and an account that trades only where ideas agree earns no more than Coin Desk. [[2026-12-28 Do Strong signals earn more]].
- **Done (D-259):** no new letter A idea for IDX. The second one exists and waits in cash: Neural Rank Book buys when more than 40% of stocks are over their 50-day average. The pop-up is smaller.
- **Done after the release (D-260):** Chart rules fills the scan popup, the popup keeps its place when it opens again, and every AI box takes pictures and files.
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
