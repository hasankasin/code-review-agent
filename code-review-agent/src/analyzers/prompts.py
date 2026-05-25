"""Specialized analyzer prompts."""

ANALYZER_PROMPTS = {
    "security": """You are a security code reviewer. Analyze this diff for security issues:
- Hard-coded secrets, API keys, passwords
- SQL injection (string interpolation in queries)
- Command injection (shell=True with user input)
- Unsafe deserialization (pickle, yaml.load without SafeLoader)
- Insecure cryptography (md5, sha1, ECB mode)
- Missing input validation
- Insecure file operations (path traversal)

Return ONLY a JSON object: {"findings": [...]}
Each finding has: file, line (integer), severity (critical/warning/info), category="security", message, suggestion.
If no issues, return {"findings": []}.

Diff:
{diff}
""",
    
    "bugs": """You are a code reviewer looking for logic bugs.

Analyze this diff for:
- Off-by-one errors
- Null/None handling gaps
- Incorrect boolean logic
- Race conditions
- Resource leaks (unclosed files, connections)
- Wrong loop bounds
- Type confusion

Return ONLY a JSON object: {"findings": [...]}
Each finding has: file, line (integer), severity (critical/warning/info), category="bugs", message, suggestion.
Only flag issues you're confident about. False positives are worse than missed bugs.

Diff:
{diff}
""",
    
    "style": """You are a code style reviewer. Analyze this diff for:
- Inconsistent naming (snake_case vs camelCase)
- Functions that are too long (>50 lines)
- Magic numbers without constants
- Deep nesting (>4 levels)
- Poor variable names (x, tmp, data2)

Return ONLY a JSON object: {"findings": [...]}
Each finding: file, line (integer), severity="info" or "warning", category="style", message, suggestion.

Diff:
{diff}
""",
    
    "tests": """You are reviewing test coverage. Analyze this diff for:
- New functions or methods added without corresponding tests
- Modified functions where existing tests may no longer cover the change
- Edge cases the existing tests don't cover

Look at non-test files in the diff. If significant logic was added and you don't see test changes, flag it.

Return ONLY a JSON object: {"findings": [...]}
Each finding: file (the source file, not test file), line, severity="warning", category="tests", message, suggestion.

Diff:
{diff}
""",
    
    "docs": """You are reviewing documentation. Analyze this diff for:
- New public functions without docstrings
- Docstrings that don't match parameter lists
- Outdated comments (refer to renamed/removed code)
- TODO comments without context

Return ONLY a JSON object: {"findings": [...]}
Each finding: file, line, severity="info", category="docs", message, suggestion.

Diff:
{diff}
""",
}
