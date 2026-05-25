"""Run multiple analyzers in parallel on a diff."""
import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

import anthropic

from src.analyzers.prompts import ANALYZER_PROMPTS
from src.analyzers.schemas import AnalyzerOutput, Finding


def run_one_analyzer(diff: str, analyzer_name: str) -> List[Finding]:
    """Run a single analyzer on the diff."""
    prompt_template = ANALYZER_PROMPTS.get(analyzer_name)
    if not prompt_template:
        return []
    
    prompt = prompt_template.format(diff=diff[:15000])  # truncate huge diffs
    
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    response = client.messages.create(
        model=os.getenv("LLM_MODEL", "claude-3-5-sonnet-20241022"),
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    
    text = response.content[0].text.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    
    try:
        data = json.loads(text)
        output = AnalyzerOutput(**data)
        return output.findings
    except Exception as e:
        print(f"[{analyzer_name}] Parse failed: {e}")
        return []


def run_all_analyzers(diff: str, analyzers: List[str] = None) -> List[Finding]:
    """Run all analyzers in parallel and return combined findings."""
    if analyzers is None:
        analyzers = list(ANALYZER_PROMPTS.keys())
    
    all_findings = []
    with ThreadPoolExecutor(max_workers=len(analyzers)) as executor:
        futures = {
            executor.submit(run_one_analyzer, diff, name): name
            for name in analyzers
        }
        for future in as_completed(futures):
            name = futures[future]
            try:
                findings = future.result()
                print(f"[{name}] {len(findings)} findings")
                all_findings.extend(findings)
            except Exception as e:
                print(f"[{name}] ERROR: {e}")
    
    return all_findings
