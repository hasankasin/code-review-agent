"""Tests for the aggregator."""
from src.agent.aggregator import aggregate
from src.analyzers.schemas import Finding


def test_dedupes_same_file_line_category():
    findings = [
        Finding(file="a.py", line=10, severity="warning", category="bugs", message="x"),
        Finding(file="a.py", line=10, severity="warning", category="bugs", message="y"),  # dupe
        Finding(file="a.py", line=10, severity="warning", category="style", message="z"),
    ]
    result = aggregate(findings)
    assert len(result) == 2


def test_sorts_by_severity():
    findings = [
        Finding(file="a.py", line=1, severity="info", category="x", message="m"),
        Finding(file="a.py", line=2, severity="critical", category="x", message="m"),
        Finding(file="a.py", line=3, severity="warning", category="x", message="m"),
    ]
    result = aggregate(findings)
    assert result[0].severity == "critical"
    assert result[-1].severity == "info"


def test_limits_comment_count():
    findings = [
        Finding(file="a.py", line=i, severity="info", category="x", message="m")
        for i in range(20)
    ]
    result = aggregate(findings, max_comments=5)
    assert len(result) == 5
