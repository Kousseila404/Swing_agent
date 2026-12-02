"""Critères d'arrêt ADR-022 (audit 2026-12-02) — données synthétiques."""
from __future__ import annotations

from datetime import date, timedelta

from modules import adr022_monitor as m
from modules import core_satellite as cs


def _days(n: int, start: date = date(2025, 1, 1)) -> list[str]:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def _panel(n: int = 420, sat_drift: float = 0.0):
    days = _days(n)
    series = {
        "RSP": (days, [100 * 1.0003 ** i for i in range(n)]),
        "SPY": (days, [100 * 1.0005 ** i for i in range(n)]),  # haussier → régime bull
    }
    sectors = {}
    for k in range(40):
        t = f"S{k:02d}"
        g = 1.0003 + sat_drift + (k - 20) * 1e-7
        series[t] = (days, [50 * g ** i for i in range(n)])
        sectors[t] = f"Sec{k % 10}"
    return series, sectors, days


def test_rebalance_dates_first_session_of_each_month():
    days = ["2026-01-02", "2026-01-05", "2026-02-02", "2026-02-03", "2026-03-02"]
    assert m.rebalance_dates(days, "2026-01-03") == ["2026-01-05", "2026-02-02", "2026-03-02"]


def test_simulation_neutral_when_satellite_tracks_rsp():
    series, sectors, days = _panel()
    r = m.simulate(series, sectors, start=days[300])
    assert r["n_days"] == 120
    assert r["satellite"] and len(r["satellite"]) <= cs.SAT_N
    assert abs(r["excess_cum"]) < 0.02


def test_relative_drawdown_breach_triggers_stop():
    series, sectors, days = _panel(sat_drift=-0.004)  # satellite s'effondre vs RSP
    r = m.simulate(series, sectors, start=days[300])
    breaches = m.evaluate(r, None, date.fromisoformat(days[-1]))
    assert r["worst_rel_drawdown"] < m.REL_DD_STOP
    assert any(b["critere"] == "drawdown_relatif" for b in breaches)


def test_initial_deployment_is_not_rotation():
    series, sectors, days = _panel()
    r = m.simulate(series, sectors, start=days[300])
    assert r["avg_turnover_month"] is not None and r["avg_turnover_month"] < 0.31
    assert m.evaluate(r, None, date.fromisoformat(days[-1])) == []


def test_excess_12m_only_after_12_months():
    r = {"start": "2026-01-01", "worst_rel_drawdown": -0.05, "excess_cum": -0.10,
         "avg_turnover_month": 0.1, "costs_bps_per_year": 20.0, "n_rebalances": 5}
    assert m.evaluate(r, None, date(2026, 6, 1)) == []
    assert [b["critere"] for b in m.evaluate(r, None, date(2027, 1, 5))] == ["exces_12m"]


def test_weight_drift():
    snap = {"totals": {"cash": 0.0}, "direct": [{"symbol": "RSP", "value": 500.0}, {"symbol": "MU", "value": 500.0}]}
    targets = {"weights": {"RSP": 0.7, "MU": 0.3}, "cash_share": 0.0}
    d = m.weight_drift(snap, targets)
    assert d["max_gap_pts"] == 20.0
    r = {"start": "2026-11-20", "worst_rel_drawdown": 0.0, "excess_cum": 0.0,
         "avg_turnover_month": None, "costs_bps_per_year": 0.0, "n_rebalances": 0}
    assert [b["critere"] for b in m.evaluate(r, d, date(2026, 12, 2))] == ["ecart_poids"]
    assert m.weight_drift(snap, None) is None
