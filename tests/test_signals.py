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
