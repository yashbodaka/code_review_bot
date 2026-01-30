"""GitHub API client module.

Handles all interactions with GitHub including webhook verification,
fetching PR files, and posting review comments.
"""

import hashlib
import hmac
from typing import List, Optional
from github import Github, GithubException
from github.PullRequest import PullRequest

from app.config import settings
from app.models import PRReviewResult, FileReview


class GitHubClient:
    """Client for interacting with GitHub API."""
    
    def __init__(self):
        self.github = Github(settings.GITHUB_TOKEN)
    
    def verify_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """
        Verify GitHub webhook signature.
        
        Args:
            payload: Raw request body
            signature: X-Hub-Signature-256 header value
            
        Returns:
            True if signature is valid
        """
        if not settings.GITHUB_WEBHOOK_SECRET:
            return True  # Skip verification if no secret configured
            
        expected = "sha256=" + hmac.new(
            settings.GITHUB_WEBHOOK_SECRET.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(expected, signature)
    
    def get_pull_request(self, repo_name: str, pr_number: int) -> PullRequest:
        """
        Get a pull request by repo and number.
        
        Args:
            repo_name: Full repo name (owner/repo)
            pr_number: Pull request number
            
        Returns:
            PullRequest object
        """
        repo = self.github.get_repo(repo_name)
        return repo.get_pull(pr_number)
    
    def get_changed_files(self, repo_name: str, pr_number: int) -> List[dict]:
        """
        Get list of changed files in a PR with their content.
        
        Args:
            repo_name: Full repo name (owner/repo)
            pr_number: Pull request number
            
        Returns:
            List of dicts with filename and content
        """
        pr = self.get_pull_request(repo_name, pr_number)
        repo = self.github.get_repo(repo_name)
        files = []
        
        for file in pr.get_files():
            # Skip deleted files and large files
            if file.status == "removed":
                continue
            if file.changes > settings.MAX_FILE_SIZE:
                continue
                
            # Check if file extension is supported
            ext = "." + file.filename.split(".")[-1] if "." in file.filename else ""
            if ext not in settings.SUPPORTED_EXTENSIONS:
                continue
            
            try:
                # Get file content from the PR head branch
                content_file = repo.get_contents(file.filename, ref=pr.head.sha)
                if content_file.encoding == "base64":
                    content = content_file.decoded_content.decode("utf-8")
                else:
                    content = content_file.content
                    
                files.append({
                    "filename": file.filename,
                    "content": content,
                    "patch": file.patch or "",
                    "additions": file.additions,
                    "deletions": file.deletions,
                })
            except GithubException as e:
                print(f"Error fetching {file.filename}: {e}")
                continue
                
        return files
    
    def post_review_comment(
        self, 
        repo_name: str, 
        pr_number: int, 
        review_result: PRReviewResult
    ) -> None:
        """
        Post a review comment on the PR.
        
        Args:
            repo_name: Full repo name (owner/repo)
            pr_number: Pull request number
            review_result: The review results to post
        """
        pr = self.get_pull_request(repo_name, pr_number)
        
        # Build the comment body
        comment_body = self._format_review_comment(review_result)
        
        # Post as a PR comment
        pr.create_issue_comment(comment_body)
    
    def _format_review_comment(self, result: PRReviewResult) -> str:
        """Format the review result as a markdown comment."""
        lines = [
            "## 🤖 AI Code Review",
            "",
            f"**Summary:** {result.overall_summary}",
            "",
            f"| 🔴 Critical | ⚠️ Warnings | 💡 Suggestions |",
            f"|:-----------:|:-----------:|:--------------:|",
            f"| {result.critical_count} | {result.warning_count} | {result.suggestion_count} |",
            "",
        ]
        
        # Add file-by-file breakdown
        for file_review in result.file_reviews:
            if file_review.issues:
                lines.append(f"### 📄 `{file_review.filename}`")
                lines.append("")
                
                for issue in file_review.issues:
                    icon = self._get_severity_icon(issue.severity)
                    lines.append(f"- {icon} **Line {issue.line_number}** [{issue.category}]: {issue.message}")
                    if issue.suggestion:
                        lines.append(f"  - 💡 *Suggestion:* {issue.suggestion}")
                lines.append("")
        
        if not any(fr.issues for fr in result.file_reviews):
            lines.append("✅ **No issues found!** The code looks good.")
        
        return "\n".join(lines)
    
    def _get_severity_icon(self, severity: str) -> str:
        """Get emoji icon for severity level."""
        icons = {
            "critical": "🔴",
            "warning": "⚠️",
            "suggestion": "💡",
        }
        return icons.get(severity.lower(), "ℹ️")


# Singleton instance
github_client = GitHubClient()
