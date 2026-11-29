"""Reviewer's suggested fix: used only to prove test_review.py is correct (not part of the PR).

Changes vs fix.py, each matching a review finding:
  1. None last_contact no longer crashes; never-contacted deals sort first (assumption, see open questions).
  2. Sort on the parsed UTC datetime, not the raw string.
  3. Compare the full timedelta (> 14 days), not the floored .days.
"""
from datetime import datetime, timedelta, timezone

STALE_AFTER = timedelta(days=14)


def deals_needing_followup(deals, today=None):
    """Return names of open deals with no contact in the last 14 days, most stale first.
    Never-contacted deals (last_contact None) come first. Timestamps are compared in UTC."""
    today = today or datetime.now(timezone.utc)
    stale = []
    for deal in deals:
        if deal["stage"].startswith("Closed"):
            continue
        if deal["last_contact"] is None:
            stale.append(((0,), deal["name"]))
            continue
        last = datetime.fromisoformat(deal["last_contact"]).astimezone(timezone.utc)
        if today - last > STALE_AFTER:
            stale.append(((1, last), deal["name"]))
    stale.sort(key=lambda item: item[0])
    return [name for _, name in stale]
