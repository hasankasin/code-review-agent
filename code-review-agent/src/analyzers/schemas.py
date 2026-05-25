"""Pydantic models for findings."""
from typing import List, Literal

from pydantic import BaseModel, Field


class Finding(BaseModel):
    file: str
    line: int
    severity: Literal["critical", "warning", "info"]
    category: str
    message: str
    suggestion: str = ""


class AnalyzerOutput(BaseModel):
    findings: List[Finding] = Field(default_factory=list)
