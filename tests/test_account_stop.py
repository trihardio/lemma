"""A paper account that falls past its stop trades on, marked for good as not for real money (D-253)."""
import inspect
import re
from pathlib import Path

import pytest

from lemma.forwardtest import bot, paper_rules

HERE = Path(inspect.getfile(bot)).parent


@pytest.fixture
def real(monkeypatch):
    monkeypatch.setattr(bot, "CLOSE_FALL", 90.0)


def test_only_an_account_that_lost_nearly_everything_closes(real):
    L = {"peak": 100_000}
    assert not bot.closes(L, 86_000, 15) and "no_money" not in L
    assert not bot.closes(L, 80_000, 15) and L["no_money"]  # past its own stop: marked, and it trades on
    assert not bot.closes(L, 99_000, 15) and L["no_money"]  # the mark stays after a recovery
    assert bot.closes(L, 9_999, 15) and bot.closes(L, -5_000, 15)
    assert not bot.closes(L, 9_000, 95)  # a stop further away than the shared one counts


def test_every_account_asks_the_shared_rule():
    """No module compares the fall with its own stop by itself."""
    own = [f.name for f in HERE.glob("*.py") if f.name != "bot.py" and re.search(r'<= *L\["peak"\] *\* *\(1 - ', f.read_text(encoding="utf-8"))]
    assert own == []


@pytest.mark.parametrize(("worst", "ledger", "state"), [(15.2, {}, "ended"), (3.0, {"no_money": True}, "ended"), (3.0, {}, "early")])
def test_the_card_shows_the_mark(monkeypatch, worst, ledger, state):
    monkeypatch.setattr(bot, "_read", lambda *a: ledger)
    rule = next(r for r, x in paper_rules.rules().items() if x["fall_pct"] == 15.0)
    s = {"rule": rule, "error": None, "since": 1_766_000_000.0, "state": "running", "venue": "crypto", "closed": 0,
         "days": [{"day": "2026-12-26", "equity": 140_000.0, "ret_pct": 1.0}], "max_drawdown_pct": worst}
    assert paper_rules.view(s)["state"] == state
