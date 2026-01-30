"""Pydantic data models for the code review bot.

Defines structured schemas for code issues, file reviews,
and pull request review results.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class CodeIssue(BaseModel):
    """Represents a single issue found in the code."""
    
    line_number: int = Field(description="Line number where the issue is found")
    severity: str = Field(description="Issue severity: 'critical', 'warning', or 'suggestion'")
    category: str = Field(description="Category: 'security', 'performance', 'bug', 'style', 'best_practice'")
    message: str = Field(description="Clear description of the issue")
    suggestion: Optional[str] = Field(default=None, description="Suggested fix or improvement")


class FileReview(BaseModel):
    """Review results for a single file."""
    
    filename: str = Field(description="Name of the reviewed file")
    issues: List[CodeIssue] = Field(default_factory=list, description="List of issues found")
    summary: str = Field(description="Brief summary of the file's code quality")


class PRReviewResult(BaseModel):
    """Complete review results for a Pull Request."""
    
    file_reviews: List[FileReview] = Field(default_factory=list)
    overall_summary: str = Field(default="", description="Overall PR summary")
    total_issues: int = Field(default=0)
    critical_count: int = Field(default=0)
    warning_count: int = Field(default=0)
    suggestion_count: int = Field(default=0)
