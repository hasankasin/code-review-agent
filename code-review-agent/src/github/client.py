"""GitHub API client wrapper."""
import os
from typing import List

from github import Github

from src.analyzers.schemas import Finding


def get_pr_diff(repo_full_name: str, pr_number: int) -> str:
    """Fetch the diff of a PR as a unified diff string."""
    gh = Github(os.getenv("GITHUB_TOKEN"))
    repo = gh.get_repo(repo_full_name)
    pr = repo.get_pull(pr_number)
    
    diff_parts = []
    for file in pr.get_files():
        diff_parts.append(f"--- a/{file.filename}")
        diff_parts.append(f"+++ b/{file.filename}")
        diff_parts.append(file.patch or "")
    return "\n".join(diff_parts)


def post_review_comments(
    repo_full_name: str,
    pr_number: int,
    findings: List[Finding],
) -> dict:
    """Post each finding as an inline review comment."""
    gh = Github(os.getenv("GITHUB_TOKEN"))
    repo = gh.get_repo(repo_full_name)
    pr = repo.get_pull(pr_number)
    commit = pr.get_commits().reversed[0]
    
    posted = 0
    failed = 0
    
    for f in findings:
        emoji = {"critical": "🚨", "warning": "⚠️", "info": "💡"}.get(f.severity, "💬")
        body = (
            f"{emoji} **{f.category.title()}** ({f.severity})\n\n"
            f"{f.message}\n\n"
            + (f"**Suggestion:** {f.suggestion}\n" if f.suggestion else "")
            + "\n_— posted by code-review-agent_"
        )
        try:
            pr.create_review_comment(
                body=body,
                commit=commit,
                path=f.file,
                line=f.line,
            )
            posted += 1
        except Exception as e:
            print(f"Failed to post on {f.file}:{f.line}: {e}")
            failed += 1
    
    return {"posted": posted, "failed": failed}
