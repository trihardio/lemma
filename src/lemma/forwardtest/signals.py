"""What every strategy written in code says now, symbol by symbol, for the Screener's Signals and for the chart (D-254).

    view(market)        the table: each symbol with the accounts that hold it, or will trade it next, and which way
    on_symbol(symbol)   the same for one chart symbol, with every change since the log began
    record()            called by the accounts' own thread (books.start): writes each change of side to the log

A signal is what an account does: a position it holds, or an order it has written down. Nothing here places an order, and no bot reads it.
How strong a symbol's signals are (`strength`) counts ideas, not accounts (config/signal_ideas.yaml, D-257): accounts that share an idea have
one vote, and only an account of letter A gives it (D-258). Hedges, accounts that add up others, and orders waiting for a crash have none. It measures agreement, which
did not reliably earn more in the test on coins (vault, 2026-12-28).
The log is `signals/<year>-<month>.jsonl` beside the accounts, one line a change; `signals.json` holds the sides last seen. It began on
2026-12-25: what an account held then has the date from its own file, or none.
"""

from __future__ import annotations

import json
import logging
import time
from collections import defaultdict
from datetime import UTC, date, datetime
from functools import lru_cache
from typing import Any

from lemma.data.symbols import PREFIX_MARKET
from lemma.forwardtest import books, bot

log = logging.getLogger(__name__)
STATE = "signals.json"
EVERY = 120.0  # seconds between two looks for changes; most accounts trade once a day
NEW = 86_400.0
DAY = 86_400.0
VOTES = "A"  # the letter an account needs for a vote (Rassam, 2026-12-28, D-258)
CALLS = 2  # the rule behind `calls`: raise it when `strength` changes, so the first look under the new rule only learns and rings nothing
LEVELS = ("Strong", "Medium", "Weak", "Split")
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


@lru_cache(maxsize=1)
def ideas() -> dict[str, dict[str, Any]]:
    return books._yaml("signal_ideas.yaml")


@lru_cache(maxsize=1)
def _idea_of() -> dict[str, str]:
    return {rule: key for key, x in ideas().items() for rule in x["rules"]}


def _role(x: dict[str, Any], account: dict[str, Any]) -> tuple[str, str | None]:
    """(role, side) of one account's signal. Only a "view" votes."""
    idea, nxt = ideas()[_idea_of()[x["rule"]]], x["next"]
    side = x["side"] or (nxt["side"] if nxt else None)
    if idea.get("copies"):
        return "copy", side
    if account["no_money"]:
        return "stopped", side
    if side not in ("long", "short") or side not in idea:
        return "hedge", side
    if nxt and nxt["does"] == "exit":
        return "leaving", side
    if not x["side"] and str(nxt["at"] or "").startswith("at "):  # an order far under the price, not a purchase
        return "waiting", side
    return "view" if account["grade"] == VOTES else "low", side


def strength(xs: list[dict[str, Any]], accounts: dict[str, Any]) -> dict[str, Any]:
    """What the signals on one symbol add up to: {side, level, for, against, reasons}. One reason an idea, those that vote first."""
    by: dict[str, list[tuple[str, str | None, dict[str, Any]]]] = defaultdict(list)
    for x in xs:
        by[_idea_of()[x["rule"]]].append((*_role(x, accounts[x["rule"]]), x))
    reasons = []
    for key, got in by.items():
        idea = ideas()[key]
        for role in ("view", "low"):  # accounts of letter A speak for the idea; without one, the others say what they see and do not vote
            sides = [side for r, side, _ in got if r == role]
            if sides:
                break
        n = {s: sides.count(s) for s in ("long", "short")}
        lead = max(n, key=lambda s: n[s])
        if not sides:
            role, lead = got[0][0], got[0][1]
        elif n["long"] == n["short"]:  # its own versions disagree: no vote
            role, lead = "split", None
        mine = [x for r, side, x in got if role not in ("view", "low") or (r in ("view", "low") and side == lead)]
        reasons.append({"idea": key, "name": idea["name"], "role": role, "side": lead, "text": idea.get(lead) if role in ("view", "low") else None, "exit": idea["exit"],
                        "grade": min(accounts[x["rule"]]["grade"] for x in mine), "rules": [x["rule"] for x in mine], "since": max(x["since"] or 0 for x in mine) or None,
                        "new": any(x["new"] for x in mine), "stop": next((x["stop"] for x in mine if x.get("stop")), None),
                        "why": next((x["next"]["why"] for x in mine if x["next"] and x["next"]["does"] == "enter" and x["next"]["why"]), None)})
    reasons.sort(key=lambda r: (r["role"] != "view", r["role"] != "low", r["name"]))
    votes = [r for r in reasons if r["role"] == "view"]
    if not votes:
        return {"side": None, "level": None, "for": 0, "against": 0, "reasons": reasons}
    side = "long" if 2 * sum(r["side"] == "long" for r in votes) >= len(votes) else "short"
    ayes = [r for r in votes if r["side"] == side]
    share, families = len(ayes) / len(votes), {ideas()[r["idea"]].get("family", r["idea"]) for r in ayes}
    level = ("Split" if share < 0.6 else "Strong" if len(ayes) >= 3 and len(families) >= 2 and share >= 0.75
             else "Medium" if len(ayes) >= 2 else "Weak")
    return {"side": None if level == "Split" else side, "level": level, "for": len(ayes), "against": len(votes) - len(ayes), "reasons": reasons}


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
        one = {"symbol": k[1], "side": side, "weight": w, "price": p.get("price"), "entry": p.get("entry"), "since": _since(p), "next": None,
               "stop": p["stop"] if p.get("stop") and p["stop"] < 5 * (p.get("entry") or 0) else None}  # a stop written as "never" is a huge price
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
        out.setdefault(k[0], {"symbol": k[1], "side": None, "weight": 0.0, "price": o.get("price"), "entry": None, "since": None, "next": None, "stop": None})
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
    fresh = _calls(seen, now)
    if lines or first or fresh is not None:
        seen["since"] = seen["since"] or now
        d = bot._dir("crypto") / "signals"
        d.mkdir(parents=True, exist_ok=True)
        with (d / f"{datetime.fromtimestamp(now, UTC):%Y-%m}.jsonl").open("a", encoding="utf-8") as fh:
            fh.writelines(json.dumps(x) + "\n" for x in lines)
        bot._write(STATE, seen)
    if fresh:
        from lemma.screener import watch

        watch.push(fresh)
    return len(lines)


def _calls(seen: dict[str, Any], now: float) -> list[dict[str, Any]] | None:
    """The alerts for symbols whose signals just became Medium or Strong on a side (outside crypto: that got a first vote), best first; None when nothing changed.
    `seen["calls"]` keeps the last reading and `seen["told"]` the last alert, so one symbol and side rings once a day at most."""
    accounts, by, _ = _now(seen=seen)
    met, was, told = seen.get("calls_rule") == CALLS, seen.get("calls", {}), seen.get("told", {})
    calls, out = {}, []
    for (market, ticker), xs in by.items():
        read, k = strength(xs, accounts), f"{market}|{ticker}"
        if read["level"] not in (("Strong", "Medium") if market == "crypto" else ("Strong", "Medium", "Weak")):
            continue  # one idea on a coin is common; on a stock it is the most there is today, so it rings
        calls[k] = [read["side"], read["level"]]
        old, ring = was.get(k), f"{k}|{read['side']}|{read['level']}"
        better = not old or old[0] != read["side"] or LEVELS.index(read["level"]) < LEVELS.index(old[1])
        if not met or not better or now - told.get(ring, 0) < DAY:
            continue
        told[ring] = round(now)
        ayes = [r for r in read["reasons"] if r["role"] == "view" and r["side"] == read["side"]]
        hold = "swing" if any(ideas()[r["idea"]]["hold"] == "swing" for r in ayes) else "intraday"
        out.append({"id": f"sig-{ring}-{round(now)}", "type": "signal", "time": now, "market": market, "kind": hold, "ticker": ticker,
                    "symbol": next((x["symbol"] for x in xs if x["symbol"]), None), "side": read["side"], "level": read["level"], "for": read["for"],
                    "against": read["against"], "price": next((x["price"] for x in xs if x["price"]), None),
                    "text": ayes[0]["text"], "read": False})
    seen["told"] = {k: t for k, t in told.items() if now - t < DAY}
    if met and calls == was and not out:
        return None
    seen["calls"], seen["calls_rule"] = calls, CALLS
    return sorted(out, key=lambda x: (LEVELS.index(x["level"]), x["against"] - x["for"]))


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


def _now(want: tuple[str, str] | None = None, seen: dict[str, Any] | None = None) -> tuple[dict[str, Any], dict[tuple[str, str], list[dict[str, Any]]], float | None]:
    """({rule: account}, {(market, ticker): signals}, when the log began)."""
    from lemma.forwardtest import paper_rules

    seen, now = seen or bot._read(STATE, {"since": None, "now": {}}), time.time()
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


def view(market: str, hold: str | None = None) -> dict[str, Any]:
    """The table of a market. With `hold` (intraday or swing): only the ideas held that long, and only symbols where one of them votes."""
    accounts, by, began = _now()
    if hold:
        by = {k: ys for k, xs in by.items() if (ys := [x for x in xs if ideas()[_idea_of()[x["rule"]]]["hold"] == hold])}
    rows = []
    for (m, ticker), xs in by.items():
        if m != market:
            continue
        sides, read = [x["side"] for x in xs], strength(xs, accounts)
        if hold and not read["level"]:
            continue
        rows.append({**read, "price": next((x["price"] for x in xs if x["price"]), None),
                     "ticker": ticker, "symbol": next((x["symbol"] for x in xs if x["symbol"]), None), "long": sides.count("long"), "short": sides.count("short"),
                     "hedged": sides.count("hedged"), "next": sum(bool(x["next"] and x["next"]["does"] != "resize") for x in xs),
                     "new": sum(x["new"] for x in xs), "newest": max((x["since"] or 0 for x in xs), default=0) or None,
                     "signals": sorted(({k: v for k, v in x.items() if k != "symbol"} for x in xs), key=lambda x: (accounts[x["rule"]]["grade"], -x["weight"]))})
    rows.sort(key=lambda r: (LEVELS.index(r["level"]) if r["level"] else len(LEVELS), r["against"] - r["for"], -r["new"], r["ticker"]))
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
    return {"symbol": symbol, **strength(by[(market, ticker)], accounts), "began": began, "accounts": {r: a for r, a in accounts.items() if r in used},
            "now": sorted(now, key=lambda x: (accounts[x["rule"]]["grade"], -x["weight"])), "changes": changes}
