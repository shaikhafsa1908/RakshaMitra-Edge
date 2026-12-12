"""Downloadable reports. Only masked content is ever included."""
from __future__ import annotations

import csv
import io

from ..db.models import Analysis
from ..detection.guidance import CATEGORY_LABELS
from .analysis_service import ai_label


def _csv_safe(value) -> str:
    """Neutralize spreadsheet formula injection."""
    s = "" if value is None else str(value)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def analysis_markdown(a: Analysis) -> str:
    lines = [
        "# RakshaMitra Edge - Analysis Report", "",
        f"- **Analysis date (UTC):** {a.created_at.isoformat()}",
        f"- **Record type:** {'DEMO (fictional example)' if a.source == 'demo' else 'User analysis'}",
        f"- **Input type:** {a.input_type}",
        f"- **Risk score:** {a.risk_score}/100 ({a.risk_level.upper()})",
        f"- **Detection category:** {CATEGORY_LABELS.get(a.category, a.category)}",
        f"- **Confidence:** {a.confidence}",
        f"- **AI provider requested / used:** {a.provider_requested} / {a.provider_used}",
        f"- **Explanation source:** {ai_label(a)}",
        f"- **Processing:** on this device; cloud processing: {'yes' if a.cloud_processing else 'no'}",
        "", "## Submitted content (sensitive values masked)", "", "```text", a.content_masked, "```", "",
        "## Evidence", "",
    ]
    if a.evidence:
        for e in a.evidence:
            ex = f' - matched: "{e["excerpt"]}"' if e.get("excerpt") else ""
            lines.append(f"- **{e['label']}** (weight {e['weight']}){ex}  \n  {e['detail']}")
    else:
        lines.append("- No warning signs matched the rules.")
    lines += ["", "## Explanation", "", a.explanation, ""]
    if a.ai_summary:
        lines += ["### Provider explanation", "", a.ai_summary, "", a.ai_explanation, ""]
    lines += ["## Recommended actions", ""] + [f"- {x}" for x in a.recommended_actions]
    lines += ["", "## Things to avoid", ""] + [f"- {x}" for x in a.things_to_avoid]
    lines += ["", "## Limitations", ""] + [f"- {x}" for x in a.limitations]
    lines += ["", "---", "RakshaMitra Edge - project owner: HAFSA SHAIK. This report is a heuristic screening aid, "
              "not proof of fraud."]
    return "\n".join(lines) + "\n"


def history_csv(rows: list[Analysis]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "created_at_utc", "record_type", "input_type", "risk_score", "risk_level", "category",
                "provider_used", "content_preview_masked"])
    for a in rows:
        w.writerow([a.id, a.created_at.isoformat(), a.source, a.input_type, a.risk_score, a.risk_level,
                    CATEGORY_LABELS.get(a.category, a.category), a.provider_used, _csv_safe(a.content_preview)])
    return buf.getvalue()
