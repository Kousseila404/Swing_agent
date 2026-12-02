"""Garde-fou pré-trade eToro (audit 2026-12-02, Phase 1) — sans réseau."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from modules import etoro_pretrade as ept

NOW = datetime(2026, 12, 2, 21, 0, tzinfo=UTC)


def _snap(age_h: float = 1.0, cash: float = 1000.0) -> dict:
    direct = [
        {"symbol": "PSX", "value": 300.0},
        {"symbol": "EQT", "value": 220.0},
        {"symbol": "NEM", "value": 225.0},
        {"symbol": "SAGE CVR", "value": 0.01},
    ]
    return {
        "as_of": (NOW - timedelta(hours=age_h)).isoformat(),
        "totals": {"total_value": 10_000.0, "cash": cash},
        "direct": direct,
        "copy": [],
    }


@pytest.fixture(autouse=True)
def _no_thesis(monkeypatch):
    from modules import my_portfolio_thesis as mpt
    monkeypatch.setattr(mpt, "get_thesis", lambda t: {"sell_signals": [{"statut": "intact"}], "updated_at": "x"})
    monkeypatch.setattr(ept, "_universe_sectors", lambda: {"PSX": "Energy", "EQT": "Energy", "NEM": "Basic Materials",
                                                          "XOM": "Energy", "AAPL": "Technology"})


def _check(*a, **k):
    k.setdefault("now", NOW)
    k.setdefault("network", False)
    return ept.check_order(*a, **k)


def test_stale_snapshot_blocks():
    r = _check("AAPL", "BUY", 100, snapshot=_snap(age_h=30))
    assert r.verdict == ept.BLOCK
    assert any(x.name == "snapshot" and x.status == ept.BLOCK for x in r.rules)


def test_missing_snapshot_blocks():
    r = ept.check_order("AAPL", "BUY", 100, snapshot={}, now=NOW, network=False)
    assert r.verdict == ept.BLOCK


def test_leverage_and_short_block():
    assert _check("AAPL", "BUY", 100, leverage=2, snapshot=_snap()).verdict == ept.BLOCK
    assert _check("AAPL", "SHORT", 100, snapshot=_snap()).verdict == ept.BLOCK


def test_insufficient_cash_blocks():
    r = _check("AAPL", "BUY", 1500, snapshot=_snap(cash=1000))
    assert any(x.name == "cash" and x.status == ept.BLOCK for x in r.rules)


def test_small_buy_is_go_except_unverified_earnings():
    r = _check("AAPL", "BUY", 200, snapshot=_snap())
    by = {x.name: x.status for x in r.rules}
    assert by["poids_ligne"] == ept.GO and by["secteur"] == ept.GO and by["cash"] == ept.GO
    assert by["resultats"] == ept.WARN  # hors réseau → non vérifié, jamais GO silencieux


def test_single_stock_caps():
    assert {x.name: x.status for x in _check("AAPL", "BUY", 600, snapshot=_snap()).rules}["poids_ligne"] == ept.WARN
    assert _check("AAPL", "BUY", 900, snapshot=_snap()).verdict == ept.BLOCK


def test_sector_cap_counts_existing_lines():
    # Energy : 300 + 220 + 700 = 1220 $ = 12,2 % → WARN ; 7 % sur la ligne → WARN aussi
    r = _check("XOM", "BUY", 700, snapshot=_snap())
    assert {x.name: x.status for x in r.rules}["secteur"] == ept.WARN
    assert r.context["sector_pct_after"] == pytest.approx(12.2)


def test_broad_etf_exempt_from_stock_and_sector_caps():
    r = _check("RSP", "BUY", 950, snapshot=_snap(cash=1000))
    by = {x.name: x.status for x in r.rules}
    assert by["poids_ligne"] == ept.GO
    assert "secteur" not in by


def test_sell_requires_position():
    assert _check("AAPL", "SELL", 50, snapshot=_snap()).verdict == ept.BLOCK
    assert _check("NEM", "SELL", 500, snapshot=_snap()).verdict == ept.BLOCK
    assert _check("NEM", "SELL", 225, snapshot=_snap()).verdict == ept.GO


def test_fired_sell_signal_warns_on_reinforcement(monkeypatch):
    from modules import my_portfolio_thesis as mpt
    monkeypatch.setattr(mpt, "get_thesis", lambda t: {"sell_signals": [{"statut": "declenche", "libelle": "X"}]})
    r = _check("EQT", "BUY", 50, snapshot=_snap())
    assert {x.name: x.status for x in r.rules}["these"] == ept.WARN


def test_pretrade_endpoint(monkeypatch):
    from fastapi.testclient import TestClient

    import api
    real = ept.check_order
    monkeypatch.setattr(ept, "check_order",
                        lambda *a, **k: real(*a, **{**k, "snapshot": _snap(age_h=0.5), "now": NOW, "network": False}))
    c = TestClient(api.app)
    r = c.post("/api/etoro/pretrade", json={"ticker": "AAPL", "side": "BUY", "amount_usd": 100})
    assert r.status_code == 200
    assert r.json()["verdict"] in ("GO", "WARN")
    assert c.post("/api/etoro/pretrade", json={"ticker": "AAPL"}).status_code == 422
