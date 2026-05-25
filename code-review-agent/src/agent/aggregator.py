"""Deduplicate, rank, and limit findings."""
from typing import List

from src.analyzers.schemas import Finding


SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}


def aggregate(findings: List[Finding], max_comments: int = 10) -> List[Finding]:
    """Dedupe by (file, line, category). Sort by severity. Limit count."""
    seen = set()
    deduped = []
    for f in findings:
        key = (f.file, f.line, f.category)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(f)
    
    deduped.sort(key=lambda f: (SEVERITY_ORDER.get(f.severity, 3), f.file, f.line))
    return deduped[:max_comments]
