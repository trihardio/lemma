"""What every strategy written in code says now, symbol by symbol, for the Screener's Signals and for the chart (D-254).

    view(market)        the table: each symbol with the accounts that hold it, or will trade it next, and which way
    on_symbol(symbol)   the same for one chart symbol, with every change since the log began
    record()            called by the accounts' own thread (books.start): writes each change of side to the log

A signal is what an account does: a position it holds, or an order it has written down. Nothing here places an order, and no bot reads it.
The log is `signals/<year>-<month>.jsonl` beside the accounts, one line a change; `signals.json` holds the sides last seen. It began on
2026-12-25: what an account held then has the date from its own file, or none.
"""

from __future__ import annotations

import json
import logging
import time
from collections import defaultdict
from datetime import UTC, date, datetime
from typing import Any

from lemma.data.symbols import PREFIX_MARKET
from lemma.forwardtest import books, bot

log = logging.getLogger(__name__)
STATE = "signals.json"
EVERY = 120.0  # seconds between two looks for changes; most accounts trade once a day
NEW = 86_400.0
CASH = {"BIL", "SGOV"}  # Treasury bills, where a stock account keeps idle money: not a view on anything
_next = 0.0


def place(symbol: str, venue: str) -> tuple[str, str, str | None]:
    """(market, ticker, chart symbol) of a symbol as an account writes it. No chart symbol: the chart has no prices for it."""
    prefix, _, t = symbol.rpartition(":")
    if t.endswith(".JK") or prefix == "IDX" or (not prefix and venue == "idx"):
        t = t.removesuffix(".JK")
        return "idx", t, f"IDX:{t}"
    if PREFIX_MARKET.get(prefix) == "crypto" or (not prefix and venue == "crypto"):
        return "crypto", t.removesuffix(".P"), f"{prefix or 'BINANCE'}:{t}"
    if prefix in ("DERIBIT", "HYPERLIQUID"):
        return "crypto", f"{t} ({prefix.title()})", None
    if prefix in ("GATE", "OKX", "BITGET", "MEXC", "KUCOIN"):
        return "crypto", t.removesuffix(".P"), None
    if PREFIX_MARKET.get(prefix) == "us" or (not prefix and venue == "us"):
        return "us", t, f"{prefix or 'US'}:{t}"
    if not prefix and len(t) == 6 and t.isalpha() and t.isupper():
        return "other", t, f"FX:{t}"
    return "other", t, symbol if PREFIX_MARKET.get(prefix) else None


def _side(p: dict[str, Any]) -> str:
    return p.get("side") or ("short" if (p.get("qty") or 0) < 0 else "long")


def _since(p: dict[str, Any]) -> float | None:
    """When it was opened, if the account's file says so: seconds, or a date."""
    t = p.get("opened") or p.get("day")
    if isinstance(t, str):
        try:
            return datetime.combine(date.fromisoformat(t[:10]), datetime.min.time(), UTC).timestamp()
        except ValueError:
            return None
    return float(t) if t else None


def of(s: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    """One account's signals, {(market, ticker): signal}, from its status(). Both legs of a hedge on one symbol are one signal, "hedged"."""
    out: dict[tuple[str, str], dict[str, Any]] = {}

    def at(x: dict[str, Any]) -> tuple[tuple[str, str], str | None] | None:
        sym = x.get("symbol") or x.get("sym")
        if not sym or sym in CASH:
            return None
        market, ticker, chart = place(sym, x.get("market") or s["venue"])
        return (market, ticker), chart

    for p in s["positions"]:
        if (k := at(p)) is None:
            continue
        side, w = _side(p), abs(p.get("weight") or 0.0)
        one = {"symbol": k[1], "side": side, "weight": w, "price": p.get("price"), "entry": p.get("entry"), "since": _since(p), "next": None}
        have = out.setdefault(k[0], one)
        if have is not one:
            if have["side"] == side:
                have["weight"] += w
            else:
                have["side"], have["weight"] = "hedged", max(have["weight"], w)
    for o in s.get("orders") or []:
        if (k := at(o)) is None:
            continue
        have = out.get(k[0])
        sells = o.get("side") in ("sell", "short") or bool(o.get("sell")) or o.get("to") == 0
        if have and (sells or o.get("to")):  # `to`: the share it goes to, so on a symbol it holds only 0 is a way out
            does = "exit" if o.get("to") == 0 or o.get("sell") == 1 else "resize"
        elif sells and o.get("side") not in ("sell", "short"):
            continue  # leaves something it no longer holds
        else:
            does = "enter"
        side = have["side"] if have else "short" if sells else "long"
        when = o.get("at") or (f"at {o['price']:g} or lower" if o.get("price") and not sells else None)
        note = {"does": does, "side": side, "at": when, "why": o.get("why"), "weight": abs(o.get("to") or o.get("buy") or o.get("weight") or 0.0)}
        out.setdefault(k[0], {"symbol": k[1], "side": None, "weight": 0.0, "price": o.get("price"), "entry": None, "since": None, "next": None})
        if not out[k[0]]["next"]:
            out[k[0]]["next"] = note
    return out


def _good(s: dict[str, Any]) -> bool:
    return not (s["error"] or "").startswith(bot.BROKEN)  # an unreadable file is shown as an empty account: not a sale of everything


def record(now: float | None = None) -> int:
    """Write what changed since the last look. Returns how many changes."""
    now = now or time.time()
    seen = bot._read(STATE, {"since": None, "now": {}})
    first, lines = seen["since"] is None, []
    for s in filter(_good, books.statuses()):
        rule, new = s["rule"], {f"{m}|{t}": x for (m, t), x in of(s).items() if x["side"]}
        met = rule in seen["now"]  # an account seen for the first time: only its own file knows since when it holds what it holds
        old = seen["now"].setdefault(rule, {})
        for k, x in new.items():
            was = old.get(k)
            if was and was[0] == x["side"]:
                continue
            t = now if met else x["since"]
            old[k] = [x["side"], t]
            if t:
                lines.append({"t": round(t), "rule": rule, "k": k, "side": x["side"], "was": was[0] if was else None, "price": x["price"] or x["entry"]})
        for k in [k for k in old if k not in new]:
            lines.append({"t": round(now), "rule": rule, "k": k, "side": None, "was": old.pop(k)[0], "price": None})
    if lines or first:
        seen["since"] = seen["since"] or now
        d = bot._dir("crypto") / "signals"
        d.mkdir(parents=True, exist_ok=True)
        with (d / f"{datetime.fromtimestamp(now, UTC):%Y-%m}.jsonl").open("a", encoding="utf-8") as fh:
            fh.writelines(json.dumps(x) + "\n" for x in lines)
        bot._write(STATE, seen)
    return len(lines)


def tick() -> None:
    """For the accounts' thread: a look every EVERY seconds, and a failure is logged, never raised."""
    global _next
    if time.monotonic() < _next:
        return
    _next = time.monotonic() + EVERY
    try:
        record()
    except Exception:
        log.exception("the signals log could not be written")


def _now(want: tuple[str, str] | None = None) -> tuple[dict[str, Any], dict[tuple[str, str], list[dict[str, Any]]], float | None]:
    """({rule: account}, {(market, ticker): signals}, when the log began)."""
    from lemma.forwardtest import paper_rules

    seen, now = bot._read(STATE, {"since": None, "now": {}}), time.time()
    accounts: dict[str, Any] = {}
    by: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for s in filter(_good, books.statuses()):
        c, plan = books.catalog()[s["rule"]], paper_rules.view(s)
        accounts[s["rule"]] = {"name": c["name"], "grade": books.grade(c["review"], s["tested"], c["years"])["grade"], "market": s["venue"],
                               "no_money": s["state"] == "killed" or bool(plan and plan["state"] == "ended")}
        for k, x in of(s).items():
            if want and k != want:
                continue
            mark = seen["now"].get(s["rule"], {}).get("|".join(k))
            since = (mark[1] if mark and mark[0] == x["side"] else None) or x["since"]
            by[k].append({"rule": s["rule"], **x, "weight": round(x["weight"], 4), "since": since, "new": bool(since and now - since < NEW)})
    return accounts, by, seen["since"]


def view(market: str) -> dict[str, Any]:
    accounts, by, began = _now()
    rows = []
    for (m, ticker), xs in by.items():
        if m != market:
            continue
        sides = [x["side"] for x in xs]
        rows.append({"ticker": ticker, "symbol": next((x["symbol"] for x in xs if x["symbol"]), None), "long": sides.count("long"), "short": sides.count("short"),
                     "hedged": sides.count("hedged"), "next": sum(bool(x["next"] and x["next"]["does"] != "resize") for x in xs),
                     "new": sum(x["new"] for x in xs), "newest": max((x["since"] or 0 for x in xs), default=0) or None,
                     "signals": sorted(({k: v for k, v in x.items() if k != "symbol"} for x in xs), key=lambda x: (accounts[x["rule"]]["grade"], -x["weight"]))})
    rows.sort(key=lambda r: (-r["next"], -r["new"], -abs(r["long"] - r["short"]), r["ticker"]))
    used = {x["rule"] for r in rows for x in r["signals"]}
    idle = [r for r, a in accounts.items() if r not in used and a["market"] == ("mixed" if market == "other" else market)]
    return {"market": market, "began": began, "accounts": accounts, "rows": rows, "idle": idle}


def _lines(k: str) -> list[dict[str, Any]]:
    out = []
    for f in sorted((bot._dir("crypto") / "signals").glob("*.jsonl")):
        needle = json.dumps(k)
        out += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if needle in x]
    return sorted(out, key=lambda x: x["t"])


def on_symbol(symbol: str) -> dict[str, Any]:
    market, ticker, _ = place(symbol, "")
    accounts, by, began = _now((market, ticker))
    changes = [{"t": x["t"], "rule": x["rule"], "side": x["side"], "was": x["was"], "price": x["price"]} for x in _lines(f"{market}|{ticker}") if x["rule"] in accounts]
    now = [{k: v for k, v in x.items() if k != "symbol"} for x in by[(market, ticker)]]
    used = {x["rule"] for x in now + changes}
    return {"symbol": symbol, "began": began, "accounts": {r: a for r, a in accounts.items() if r in used},
            "now": sorted(now, key=lambda x: (accounts[x["rule"]]["grade"], -x["weight"])), "changes": changes}
