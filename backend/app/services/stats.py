"""Analytics computed ONLY from stored analysis records. Dates are UTC."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.models import Analysis
from ..detection.guidance import CATEGORY_LABELS


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def compute_stats(db: Session, include_demo: bool = False) -> dict:
    q = select(Analysis.id, Analysis.created_at, Analysis.risk_level, Analysis.risk_score, Analysis.category,
               Analysis.input_type, Analysis.source, Analysis.content_preview)
    if not include_demo:
        q = q.where(Analysis.source == "user")
    rows = db.execute(q.order_by(Analysis.created_at.desc())).all()
    total = len(rows)
    levels = Counter(r.risk_level for r in rows)
    cats = Counter(r.category for r in rows if r.category != "none")
    types = Counter(r.input_type for r in rows)
    now = datetime.now(timezone.utc)

    daily = defaultdict(lambda: {"total": 0, "high": 0})
    weekly = defaultdict(lambda: {"total": 0, "high": 0})
    monthly = defaultdict(lambda: {"total": 0, "high": 0})
    for r in rows:
        d = _aware(r.created_at)
        for bucket, key in ((daily, d.date().isoformat()),
                            (weekly, (d - timedelta(days=d.weekday())).date().isoformat()),
                            (monthly, d.strftime("%Y-%m"))):
            bucket[key]["total"] += 1
            if r.risk_level == "high":
                bucket[key]["high"] += 1

    def series(bucket, keys):
        return [{"period": k, "total": bucket[k]["total"] if k in bucket else 0,
                 "high": bucket[k]["high"] if k in bucket else 0} for k in keys]

    day_keys = [(now - timedelta(days=i)).date().isoformat() for i in range(13, -1, -1)]
    week_start = (now - timedelta(days=now.weekday())).date()
    week_keys = [(week_start - timedelta(weeks=i)).isoformat() for i in range(11, -1, -1)]
    month_keys = []
    y, m = now.year, now.month
    for _ in range(12):
        month_keys.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    month_keys.reverse()

    def item(r):
        return {"id": r.id, "created_at": _aware(r.created_at).isoformat(), "risk_level": r.risk_level,
                "risk_score": r.risk_score, "category": r.category,
                "category_label": CATEGORY_LABELS.get(r.category, r.category), "input_type": r.input_type,
                "source": r.source, "content_preview": r.content_preview}

    return {
        "include_demo": include_demo,
        "total": total,
        "high_risk": levels.get("high", 0),
        "medium_risk": levels.get("medium", 0),
        "low_risk": levels.get("low", 0),
        "average_score": round(sum(r.risk_score for r in rows) / total, 1) if total else None,
        "by_type": dict(types),
        "risk_distribution": [{"level": l, "count": levels.get(l, 0)} for l in ("low", "medium", "high")],
        "categories": [{"category": c, "label": CATEGORY_LABELS.get(c, c), "count": n} for c, n in cats.most_common()],
        "trend_daily": series(daily, day_keys),
        "trend_weekly": series(weekly, week_keys),
        "trend_monthly": series(monthly, month_keys),
        "recent": [item(r) for r in rows[:8]],
        "recent_high_risk": [item(r) for r in rows if r.risk_level == "high"][:8],
        "demo_records_present": bool(db.execute(select(Analysis.id).where(Analysis.source == "demo").limit(1)).first()),
    }
