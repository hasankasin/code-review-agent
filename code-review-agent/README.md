# Code Review Agent

> A webhook-triggered AI agent that reviews GitHub pull requests automatically. Analyzes diffs across multiple dimensions (style, security, bugs, tests, docs), then posts inline review comments. Built with FastAPI, Claude, and the GitHub API.

![Architecture](docs/images/architecture.png)

---

## What This Project Demonstrates

The most production-relevant agent pattern for engineering teams. Demonstrates:

- **Webhook-driven architecture** — agent triggered by external events, not user prompts
- **Multi-analyzer pattern** — parallel specialized agents, results aggregated
- **Diff-aware prompting** — agent sees only what changed, not the whole codebase
- **Structured outputs** — findings as JSON, mapped back to file/line numbers
- **GitHub API integration** — posts comments where developers actually work
- **Signature verification** — webhook security done right
- **Severity ranking** — surface critical issues first, suppress noise

## The Business Problem

Code review is the highest-leverage activity in engineering, and the most neglected. Senior engineers spend hours per week reviewing junior PRs and catching the same issues:

- Missing tests
- Logic bugs in edge cases
- Style inconsistencies
- Missing error handling
- Insecure patterns (hard-coded secrets, SQL injection)
- Unclear naming

An AI code reviewer catches the **mechanical 80%** of these issues, freeing humans to focus on architecture, design, and business logic.

## Why an Agent (Not Just a Linter)?

Linters (ruff, eslint, black) catch syntax-level issues with rule-based logic. They're fast and deterministic. Use them.

An AI code reviewer adds what linters can't:

- **Semantic bugs** — "this loop has an off-by-one error"
- **Missing tests** — "this new function has no test"
- **Contextual style** — "this function name doesn't match your project conventions"
- **Documentation gaps** — "the docstring is out of sync with the parameters"
- **Cross-file impact** — "this change might affect callers in module X"

Use both. Linters in CI, AI agent on PRs.

## Tool Selection

### FastAPI — Webhook Listener

Receives GitHub webhook events, verifies signatures, enqueues work.

**Why not GitHub Actions?** Actions are great for CI but harder to share across many repos and slower to iterate on. A standalone service is more reusable.

### Anthropic Claude — Code Analysis

Best model for code understanding in 2026. Claude reads diffs naturally, returns structured JSON reliably, and is conservative about flagging false positives.

**Why Claude over GPT-4?** For code tasks, Claude tends to produce more actionable feedback with fewer hallucinated bugs. GPT-4 is also great; the project supports both via env var.

### Multiple Analyzers (parallel)

Instead of one giant prompt asking "review this code," we use **specialized analyzers**:

| Analyzer | Looks for |
|----------|-----------|
| `style` | Naming conventions, formatting, structure |
| `security` | Hard-coded secrets, SQL injection, unsafe deserialization |
| `bugs` | Logic errors, edge cases, null handling |
| `tests` | Missing or weak test coverage on new code |
| `docs` | Outdated/missing docstrings and comments |
| `performance` | Obvious inefficiencies (N+1 queries, unnecessary loops) |

Each runs as a separate LLM call with a focused prompt. Better signal, easier to debug.

### GitHub API — Output

Posts findings as inline review comments on the PR. Developers see them in the same UI they use for code review.

## Architecture Walkthrough

![Architecture](docs/images/architecture.png)

When a PR opens or updates:

1. GitHub fires a webhook → FastAPI endpoint
2. Signature verified using `X-Hub-Signature-256` header
3. PR Fetcher pulls the diff + changed files via GitHub API
4. For each analyzer, the agent loop:
   - Builds analyzer-specific prompt with the diff
   - Calls Claude
   - Parses JSON response into findings
5. Aggregator merges all findings, deduplicates, ranks by severity
6. For each finding, posts an inline comment via GitHub API

## Finding Schema

The agent returns findings as structured data:

```python
class Finding(BaseModel):
    file: str                    # "src/payments.py"
    line: int                    # 42
    severity: Literal["critical", "warning", "info"]
    category: str                # "security"
    message: str                 # "API key appears to be hard-coded..."
    suggestion: str              # "Move to environment variable..."
```

This structure lets the aggregator:
- Drop duplicates (same file+line+category)
- Sort by severity (critical first)
- Limit total comments (e.g., max 10 per PR to avoid noise)

## How to Run It

```bash
git clone https://github.com/YOUR_USERNAME/code-review-agent.git
cd code-review-agent
cp .env.example .env
# Set: ANTHROPIC_API_KEY, GITHUB_TOKEN, GITHUB_WEBHOOK_SECRET

docker compose up -d

# Test on a sample diff (no GitHub needed)
docker compose exec api python -m src.agent.review \
  --diff-file examples/sample_diff.py
```

To use on real PRs:

1. Create a GitHub personal access token with `repo` scope
2. In your repo's Settings → Webhooks, add:
   - URL: `https://your-server.com/webhook`
   - Content type: `application/json`
   - Secret: same value as `GITHUB_WEBHOOK_SECRET`
   - Events: Pull requests
3. Open a PR — review comments appear within 30 seconds

## Example: A Real Finding

For this diff:
```python
+ def get_user(user_id):
+     query = f"SELECT * FROM users WHERE id = {user_id}"
+     return db.execute(query)
```

The security analyzer returns:
```json
{
  "file": "src/auth.py",
  "line": 24,
  "severity": "critical",
  "category": "security",
  "message": "SQL injection vulnerability: user_id is interpolated directly into the query string.",
  "suggestion": "Use parameterized query: db.execute('SELECT * FROM users WHERE id = %s', (user_id,))"
}
```

Posted as an inline GitHub comment on line 24.

## What Would Be Different in Production

- **Background queue** — webhooks return 200 immediately, work runs in Celery/RQ
- **Project conventions** — load `.github/agent-config.yml` per repo (style rules, ignored patterns)
- **Diff size limits** — for huge PRs, sample changed files
- **Cost controls** — daily token budgets per repo, opt-out on draft PRs
- **Caching** — same commit reviewed twice? Return cached findings
- **A/B testing** — compare agent versions on real PRs (developer reactions)
- **Feedback loop** — track which comments developers resolve vs. dismiss
- **Multi-LLM ensemble** — Claude + GPT-4 both review, only post agreements

## License

MIT.

---

**Built by Hasan · Part of a 5-project AI Agent portfolio.**
