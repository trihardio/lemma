"""The signals of the strategies written in code, for the Screener and the chart (forwardtest/signals.py)."""
import json

import pytest

from lemma.forwardtest import books, bot, paper_rules, signals

T = 1_798_200_000.0
RULE = "crypto-flow-book-v2"


def account(positions, orders=(), rule=RULE, venue="crypto", error=None):
    return {"rule": rule, "venue": venue, "positions": positions, "orders": list(orders), "error": error, "state": "running",
            "tested": {"sharpe": 2.0, "max_drawdown_pct": 10.0}}


def pos(sym, side="long", **more):
    return {"symbol": sym, "side": side, "weight": 0.1, "price": 2.0, **more}


@pytest.fixture
def live(monkeypatch, tmp_path):
    now = []
    monkeypatch.setattr(bot, "DIR", tmp_path)
    monkeypatch.setattr(books, "statuses", lambda: now)
    monkeypatch.setattr(paper_rules, "view", lambda s: None)
    return now


def test_places_every_way_an_account_writes_a_symbol():
    assert signals.place("BINANCE:SOLUSDT.P", "crypto") == ("crypto", "SOLUSDT", "BINANCE:SOLUSDT.P")
    assert signals.place("BINANCE:SOLUSDT", "") == ("crypto", "SOLUSDT", "BINANCE:SOLUSDT")  # the chart's own symbol: the same coin
    assert signals.place("BSSR.JK", "idx") == signals.place("IDX:BSSR", "") == ("idx", "BSSR", "IDX:BSSR")
    assert signals.place("RGEN", "us") == ("us", "RGEN", "US:RGEN") and signals.place("NASDAQ:RGEN", "")[:2] == ("us", "RGEN")
    assert signals.place("USDJPY", "mixed") == ("other", "USDJPY", "FX:USDJPY")
    assert signals.place("KALSHI:X-1", "us")[2] is None and signals.place("GATE:EVAAUSDT.P", "crypto") == ("crypto", "EVAAUSDT", None)


def test_the_first_look_invents_no_new_signal_and_later_ones_log_each_change(live):
    live.append(account([pos("BINANCE:AUSDT.P"), pos("BINANCE:BUSDT.P", "short"), pos("BINANCE:CUSDT.P", opened=T - 9e5)]))
    assert signals.record(T) == 1  # only the one whose own file says since when
    assert signals.record(T + 60) == 0
    live[0] = account([pos("BINANCE:AUSDT.P", "short"), pos("BINANCE:CUSDT.P", opened=T - 9e5), pos("BINANCE:DUSDT.P")])
    assert signals.record(T + 120) == 3  # A turned, D came, B left
    a = signals.on_symbol("BINANCE:AUSDT")
    assert [(c["t"], c["was"], c["side"]) for c in a["changes"]] == [(T + 120, "long", "short")] and a["now"][0]["since"] == T + 120
    assert [c["side"] for c in signals.on_symbol("BINANCE:BUSDT")["changes"]] == [None]


def test_an_account_whose_file_cannot_be_read_does_not_look_like_a_sale(live):
    live.append(account([pos("BINANCE:AUSDT.P")]))
    signals.record(T)
    live[0] = account([], error=f"{bot.BROKEN}: x")
    assert signals.record(T + 60) == 0


def test_both_legs_of_a_hedge_are_one_signal_and_idle_cash_is_none():
    s = signals.of(account([pos("BINANCE:VUSDT", "long"), pos("BINANCE:VUSDT.P", "short"), pos("BIL")]))
    assert {k: x["side"] for k, x in s.items()} == {("crypto", "VUSDT"): "hedged"}


@pytest.mark.parametrize(("order", "holds", "does"), [
    ({"sym": "X", "to": 0.1, "at": "open"}, False, ("enter", "long")), ({"sym": "X", "to": 0.0, "at": "open"}, True, ("exit", "long")),
    ({"sym": "X", "to": 0.2, "at": "close"}, True, ("resize", "long")), ({"sym": "X", "sell": 1.0, "at": "open"}, True, ("exit", "long")),
    ({"sym": "X", "sell": 1.0, "at": "open"}, False, None), ({"sym": "X", "buy": 0.1, "at": "open"}, False, ("enter", "long")),
    ({"symbol": "X", "side": "buy", "price": 5.0}, False, ("enter", "long")),
])
def test_an_order_says_what_comes_next(order, holds, does):
    s = signals.of(account([pos("X")] if holds else [], [order], venue="us")).get(("us", "X"))
    assert (s and (s["next"]["does"], s["next"]["side"])) == does


def test_the_table_counts_sides_and_names_who_is_idle(live):
    live += [account([pos("BINANCE:AUSDT.P")]), account([pos("BINANCE:AUSDT.P", "short")], rule="crypto-flow-machine"), account([], rule="crypto-ml-book")]
    signals.record(T)
    v = signals.view("crypto")
    assert [(r["ticker"], r["long"], r["short"], r["new"]) for r in v["rows"]] == [("AUSDT", 1, 1, 0)] and v["idle"] == ["crypto-ml-book"]
    json.dumps(v)


def test_every_live_account_fits(live, monkeypatch):
    """Every rule of the catalog has a grade the table can show."""
    for rule in books.catalog():
        live.append(account([pos("BINANCE:AUSDT.P")], rule=rule))
    assert signals.view("crypto")["rows"][0]["long"] == len(books.catalog())


# ── how strong: ideas vote, not accounts (config/signal_ideas.yaml, D-257), and only by their letter A accounts (D-258) ──
@pytest.fixture(autouse=True)
def letters(monkeypatch):
    low = {"crypto-miner-all": "C", "crypto-ml-book": "D", "crypto-venue-fade": "D"}
    real, names = books.grade, {id(c["years"]): low.get(r, "A") for r, c in books.catalog().items()}
    monkeypatch.setattr(books, "grade", lambda review, tested, years: real(review, tested, years) | {"grade": names[id(years)]})


def test_every_account_is_in_exactly_one_idea():
    rules = [r for x in signals.ideas().values() for r in x["rules"]]
    assert sorted(rules) == sorted(books.catalog())
    assert {x["hold"] for x in signals.ideas().values()} == {"swing", "intraday"} and all(x["name"] and x["exit"] for x in signals.ideas().values())


def coin(side="long", rule=RULE, **more):
    return account([pos("BINANCE:AUSDT.P", side, **more)], rule=rule)


def test_twins_hedges_and_copies_do_not_add_votes(live):
    live += [coin(), coin(rule="crypto-flow-machine"), coin(rule="crypto-unlock-jump-short"), coin(rule="crypto-coin-desk")]
    [r] = signals.view("crypto")["rows"]
    assert (r["side"], r["level"], r["for"], r["against"]) == ("long", "Weak", 1, 0)
    assert [x["role"] for x in r["reasons"]] == ["view", "copy", "hedge"] and r["reasons"][0]["text"].startswith("Buyers are strong")


def test_strong_needs_three_ideas_from_two_families_and_a_split_has_no_side(live):
    live += [coin(), coin(rule="crypto-coin-pick-book"), coin(rule="crypto-winner-picker")]
    assert signals.view("crypto")["rows"][0]["level"] == "Medium"  # three ways to rank the same facts
    live.append(coin(rule="crypto-big-money-lean"))
    assert signals.view("crypto")["rows"][0]["level"] == "Strong"
    live[:] = [coin(), coin("short", "crypto-big-money-lean")]
    r = signals.view("crypto")["rows"][0]
    assert (r["level"], r["side"]) == ("Split", None)


def test_an_order_waiting_for_a_crash_and_a_position_on_its_way_out_do_not_vote(live):
    live.append(account([], [{"symbol": "BINANCE:AUSDT.P", "side": "buy", "price": 1.0}], rule="crypto-crash-net"))
    live.append(account([pos("BINANCE:AUSDT.P")], [{"symbol": "BINANCE:AUSDT.P", "to": 0}]))
    assert {x["role"] for x in signals.view("crypto")["rows"][0]["reasons"]} == {"waiting", "leaving"}
    assert signals.view("crypto", "swing")["rows"] == []


def test_the_scan_lists_show_only_ideas_held_that_long(live):
    live += [coin(), coin("short", "crypto-kickoff-short")]
    assert [signals.view("crypto", h)["rows"][0]["side"] for h in ("swing", "intraday")] == ["long", "short"]


def test_the_bell_rings_once_when_a_reading_gets_stronger(live, monkeypatch):
    from lemma.screener import watch
    rung = []
    monkeypatch.setattr(watch, "push", rung.extend)
    live += [coin(), coin(rule="crypto-big-money-lean")]
    signals.record(T)
    assert not rung  # the first look only learns what is there
    live.append(coin(rule="crypto-coin-pick-book"))
    signals.record(T + 120)
    assert [(n["ticker"], n["side"], n["level"], n["for"]) for n in rung] == [("AUSDT", "long", "Strong", 3)] and rung[0]["text"]
    gone = live.pop()
    signals.record(T + 240)
    live.append(gone)
    signals.record(T + 360)
    assert len(rung) == 1  # the same reading back within a day


def test_only_letter_a_votes_and_the_others_still_say_what_they_see(live):
    live += [coin("short", "crypto-miner-all"), coin("short", "crypto-ml-book")]
    r = signals.view("crypto")["rows"][0]
    assert (r["level"], r["side"], r["for"]) == (None, None, 0) and signals.view("crypto", "swing")["rows"] == []
    assert [(x["role"], x["side"]) for x in r["reasons"]] == [("low", "short")] * 2 and all(x["text"] for x in r["reasons"])
    live.append(coin())
    r = signals.view("crypto")["rows"][0]
    assert (r["level"], r["side"], r["for"], r["against"]) == ("Weak", "long", 1, 0)


def test_a_lower_twin_does_not_outvote_the_a_version(live):
    live += [coin("short", "crypto-venue-fade-all"), coin("short", "crypto-venue-fade")]
    [x] = signals.view("crypto")["rows"][0]["reasons"]
    assert (x["role"], x["grade"], len(x["rules"])) == ("view", "A", 2)


def test_a_changed_rule_learns_first_and_rings_nothing(live, monkeypatch):
    from lemma.screener import watch
    rung = []
    monkeypatch.setattr(watch, "push", rung.extend)
    live += [coin(), coin(rule="crypto-big-money-lean")]
    signals.record(T)
    live.append(coin(rule="crypto-coin-pick-book"))
    monkeypatch.setattr(signals, "CALLS", signals.CALLS + 1)
    signals.record(T + 120)
    assert not rung


def test_one_a_idea_rings_for_a_stock_but_not_for_a_coin(live, monkeypatch):
    from lemma.screener import watch
    rung = []
    monkeypatch.setattr(watch, "push", rung.extend)
    signals.record(T)
    live += [coin(), account([], [{"sym": "BSSR.JK", "to": 0.1, "at": "open"}], rule="idx-vote-early", venue="idx")]
    signals.record(T + 120)
    assert [(n["ticker"], n["level"]) for n in rung] == [("BSSR", "Weak")]
