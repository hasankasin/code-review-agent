"""Review entry point — orchestrates analyzers + posting."""
import argparse
from pathlib import Path

from src.agent.aggregator import aggregate
from src.analyzers.runner import run_all_analyzers


def review_diff(diff: str) -> list:
    """Run all analyzers and aggregate findings."""
    findings = run_all_analyzers(diff)
    return aggregate(findings, max_comments=10)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--diff-file", help="Path to a diff file to review")
    args = parser.parse_args()
    
    diff = Path(args.diff_file).read_text()
    findings = review_diff(diff)
    
    print(f"\n=== {len(findings)} findings ===\n")
    for f in findings:
        emoji = {"critical": "🚨", "warning": "⚠️", "info": "💡"}.get(f.severity, "•")
        print(f"{emoji} [{f.category}] {f.file}:{f.line}")
        print(f"   {f.message}")
        if f.suggestion:
            print(f"   → {f.suggestion}")
        print()


if __name__ == "__main__":
    main()
