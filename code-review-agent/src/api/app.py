"""FastAPI webhook listener for GitHub PR events."""
import hashlib
import hmac
import os

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, Request

from src.agent.aggregator import aggregate
from src.analyzers.runner import run_all_analyzers
from src.github.client import get_pr_diff, post_review_comments

app = FastAPI(title="Code Review Agent", version="1.0.0")


def verify_signature(body: bytes, signature: str) -> bool:
    """Verify GitHub HMAC signature."""
    secret = os.getenv("GITHUB_WEBHOOK_SECRET", "").encode()
    if not secret or not signature:
        return False
    
    expected = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def process_pr(repo_full_name: str, pr_number: int) -> None:
    """Run the full review pipeline asynchronously."""
    print(f"Reviewing {repo_full_name}#{pr_number}")
    try:
        diff = get_pr_diff(repo_full_name, pr_number)
        if not diff.strip():
            print("Empty diff, skipping")
            return
        
        findings = run_all_analyzers(diff)
        findings = aggregate(findings, max_comments=10)
        
        if not findings:
            print("No issues found")
            return
        
        result = post_review_comments(repo_full_name, pr_number, findings)
        print(f"Posted {result['posted']} comments ({result['failed']} failed)")
    except Exception as e:
        print(f"Review failed: {e}")


@app.get("/")
def root():
    return {"status": "ok", "service": "code-review-agent"}


@app.post("/webhook")
async def webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_hub_signature_256: str = Header(None),
    x_github_event: str = Header(None),
):
    body = await request.body()
    
    if not verify_signature(body, x_hub_signature_256):
        raise HTTPException(401, "Invalid signature")
    
    if x_github_event != "pull_request":
        return {"ignored": "not a pull_request event"}
    
    payload = await request.json()
    action = payload.get("action")
    if action not in ("opened", "synchronize", "reopened"):
        return {"ignored": f"action={action}"}
    
    repo = payload["repository"]["full_name"]
    pr_number = payload["pull_request"]["number"]
    
    background_tasks.add_task(process_pr, repo, pr_number)
    return {"queued": True, "repo": repo, "pr": pr_number}
