# Section C: Review of `deals_needing_followup`

<!-- prose ≤200 words, code excluded -->
## 1. Problems, by severity
1. **High:** `last_contact=None` raises `TypeError` (naive `datetime.min` minus aware `today`), crashing the whole call; the spec says real data has these.
2. **High:** sorts by the raw string, not UTC: `13:00+08:00` lands after `12:00+05:30` though it's earlier.
3. **Medium:** `.days > 14` floors, so a deal 14 days 23 hours stale is missed.
4. **Medium:** docstring claims UTC normalisation; nothing normalises.
5. **Medium:** tests give false confidence: the mixed-offset test passes only because its dates are a day apart; nothing covers `None`, "Closed - Lost", a fresh deal or the boundary.
6. **Low:** two tests use the real clock; `test_no_shared_state` tests nothing (no state exists).
7. **Low:** naive timestamps or a naive `today` also raise `TypeError`.

## 2. Decision: merge with changes (blocking)
Small fixes, but #1 crashes on data we know exists. Fix 1–4, then remove the `xfail` markers.

## 3. Tests
`test_review.py` (below): 5 `xfail(strict=True)` tests expose bugs 1–3; 4 guard correct behaviour. All 9 pass against a reference fix.

## 4. Open questions
- Exactly 14 days: stale?
- `None` deals: first, last, or separate?
- Naive timestamps: assume UTC or reject?
- Tie order?

## Added tests (`test_review.py`)
```python
"""Reviewer's added tests for deals_needing_followup (the PR's fix.py / test_fix.py are left untouched).

Tests marked xfail(strict=True) expose bugs in the PR as submitted: they are EXPECTED to fail against fix.py,
and pytest reports an error if one starts passing unnoticed. Once fixed, delete the xfail marker.

    cd section_C && ../.venv/bin/python -m pytest -q                      # PR as submitted: 8 passed, 5 xfailed
    FIX_MODULE=reference_fix ../.venv/bin/python -m pytest -q --runxfail test_review.py   # proves the tests are right
"""
import importlib
import os
from datetime import datetime, timedelta, timezone

import pytest

deals_needing_followup = importlib.import_module(os.environ.get("FIX_MODULE", "fix")).deals_needing_followup

TODAY = datetime(2026, 11, 1, tzinfo=timezone.utc)  # fixed clock: no test depends on the real date


def deal(name, last_contact, stage="Sourcing"):
    return {"name": name, "stage": stage, "last_contact": last_contact}


# ---- Bugs in the PR (expected to fail until fixed) ---------------------------------------------------------

@pytest.mark.xfail(strict=True, raises=TypeError,
                   reason="BUG 1: None -> naive datetime.min minus aware today raises TypeError")
def test_never_contacted_deal_is_returned():
    assert deals_needing_followup([deal("Never", None)], today=TODAY) == ["Never"]


@pytest.mark.xfail(strict=True, raises=TypeError, reason="BUG 1: one None deal crashes the whole call")
def test_never_contacted_sorts_first_among_dated_deals():
    # Assumption (open question): never contacted = most stale, so it comes first.
    deals = [deal("Dated", "2026-10-01T09:00:00+08:00"), deal("Never", None)]
    assert deals_needing_followup(deals, today=TODAY) == ["Never", "Dated"]


@pytest.mark.xfail(strict=True, reason="BUG 2: sorts by the raw string, not the UTC instant")
def test_sort_uses_utc_not_local_clock_time():
    # Same calendar day. India 12:00+05:30 = 06:30 UTC; Singapore 13:00+08:00 = 05:00 UTC (more stale).
    deals = [deal("India", "2026-10-01T12:00:00+05:30"),
             deal("Singapore", "2026-10-01T13:00:00+08:00")]
    assert deals_needing_followup(deals, today=TODAY) == ["Singapore", "India"]


@pytest.mark.xfail(strict=True, reason="BUG 3: timedelta.days floors, so 14 days 23 hours counts as 14")
def test_fourteen_days_twenty_three_hours_is_stale():
    last = (TODAY - timedelta(days=14, hours=23)).isoformat()
    assert deals_needing_followup([deal("X", last)], today=TODAY) == ["X"]


# ---- Behaviour the PR gets right (regression guards the PR's tests don't cover) ------------------------------

def test_recent_deal_is_not_returned():
    last = (TODAY - timedelta(days=13)).isoformat()
    assert deals_needing_followup([deal("Fresh", last)], today=TODAY) == []


def test_closed_lost_is_excluded():
    deals = [deal("Lost", "2026-09-01T09:00:00+08:00", stage="Closed - Lost")]
    assert deals_needing_followup(deals, today=TODAY) == []


def test_offset_is_respected_for_staleness_whole_days():
    # 06:00+08:00 on 17 Oct = 22:00 UTC on 16 Oct: 15 d 2 h before TODAY, so stale.
    # Guards the PR's day-count logic: reading the local time as UTC gives 14 d 18 h, which `.days > 14` drops.
    # Limitation: once BUG 3 is fixed (full timedelta), 14 d 18 h is also stale, so this test alone no longer
    # catches dropped offsets. The xfail test below covers that case.
    deals = [deal("SG", "2026-10-17T06:00:00+08:00")]
    assert deals_needing_followup(deals, today=TODAY) == ["SG"]


@pytest.mark.xfail(strict=True, reason="BUG 3: 14 d 2 h floors to 14 days, so the PR drops this stale deal")
def test_offset_is_respected_near_the_14_day_boundary():
    # 06:00+08:00 on 18 Oct = 22:00 UTC on 17 Oct: 14 d 2 h before TODAY, so stale.
    # Reading the local time as UTC gives 13 d 18 h (not stale), so this fails if offsets are dropped,
    # even after BUG 3 is fixed.
    deals = [deal("SG", "2026-10-18T06:00:00+08:00")]
    assert deals_needing_followup(deals, today=TODAY) == ["SG"]


def test_only_open_stale_deals_in_mixed_pipeline():
    deals = [deal("Won", "2026-09-01T09:00:00+08:00", stage="Closed - Won"),
             deal("Stale", "2026-09-01T09:00:00+05:30", stage="Diligence"),
             deal("Fresh", "2026-10-30T09:00:00+08:00")]
    assert deals_needing_followup(deals, today=TODAY) == ["Stale"]
```
