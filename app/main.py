"""FastAPI application entry point.

Provides webhook endpoints for GitHub integration and
manual review triggers for testing.
"""

from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import JSONResponse
from typing import Optional
import asyncio

from app.config import settings
from app.github_client import github_client
from app.review_chain import review_multiple_files
from app.models import PRReviewResult

app = FastAPI(
    title="Code Review Bot",
    description="AI-powered code review bot using Gemini 2.5 Flash",
    version="1.0.0"
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "healthy", "service": "code-review-bot"}


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "llm_configured": bool(settings.GOOGLE_API_KEY),
        "github_configured": bool(settings.GITHUB_TOKEN),
    }


@app.post("/webhook")
async def github_webhook(
    request: Request,
    x_hub_signature_256: Optional[str] = Header(None),
    x_github_event: Optional[str] = Header(None),
):
    """
    Handle GitHub webhook events.
    
    Processes pull_request events and triggers code review.
    """
    # Get raw body for signature verification
    body = await request.body()
    
    # Verify webhook signature
    if x_hub_signature_256:
        if not github_client.verify_webhook_signature(body, x_hub_signature_256):
            raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Parse payload
    payload = await request.json()
    
    # Only process pull_request events
    if x_github_event != "pull_request":
        return {"message": f"Ignoring event: {x_github_event}"}
    
    # Only review on opened, synchronize (new commits), or reopened
    action = payload.get("action")
    if action not in ["opened", "synchronize", "reopened"]:
        return {"message": f"Ignoring action: {action}"}
    
    # Extract PR info
    pr_data = payload.get("pull_request", {})
    repo_name = payload.get("repository", {}).get("full_name")
    pr_number = pr_data.get("number")
    
    if not repo_name or not pr_number:
        raise HTTPException(status_code=400, detail="Missing repository or PR number")
    
    # Process review in background (don't block webhook response)
    asyncio.create_task(process_review(repo_name, pr_number))
    
    return {
        "message": "Review started",
        "repo": repo_name,
        "pr": pr_number
    }


async def process_review(repo_name: str, pr_number: int):
    """
    Process a code review for a pull request.
    
    Args:
        repo_name: Full repository name (owner/repo)
        pr_number: Pull request number
    """
    try:
        print(f"Starting review for {repo_name}#{pr_number}")
        
        # Fetch changed files
        files = github_client.get_changed_files(repo_name, pr_number)
        
        if not files:
            print(f"No reviewable files found in {repo_name}#{pr_number}")
            return
        
        print(f"Found {len(files)} files to review")
        
        # Run LLM review on all files
        file_reviews = await review_multiple_files(files)
        
        # Aggregate results
        result = PRReviewResult(
            file_reviews=file_reviews,
            overall_summary=_generate_summary(file_reviews),
            total_issues=sum(len(fr.issues) for fr in file_reviews),
            critical_count=sum(
                1 for fr in file_reviews 
                for issue in fr.issues 
                if issue.severity.lower() == "critical"
            ),
            warning_count=sum(
                1 for fr in file_reviews 
                for issue in fr.issues 
                if issue.severity.lower() == "warning"
            ),
            suggestion_count=sum(
                1 for fr in file_reviews 
                for issue in fr.issues 
                if issue.severity.lower() == "suggestion"
            ),
        )
        
        # Post comment to PR
        github_client.post_review_comment(repo_name, pr_number, result)
        
        print(f"Review completed for {repo_name}#{pr_number}: {result.total_issues} issues found")
        
    except Exception as e:
        print(f"Error reviewing {repo_name}#{pr_number}: {e}")
        raise


def _generate_summary(file_reviews: list) -> str:
    """Generate an overall summary based on file reviews."""
    total_issues = sum(len(fr.issues) for fr in file_reviews)
    
    if total_issues == 0:
        return "No issues found. The code changes look good! ✅"
    
    critical = sum(
        1 for fr in file_reviews 
        for issue in fr.issues 
        if issue.severity.lower() == "critical"
    )
    
    if critical > 0:
        return f"Found {total_issues} issues including {critical} critical. Please address before merging."
    
    return f"Found {total_issues} issues to consider. Review the suggestions below."


# Manual trigger endpoint for testing
@app.post("/review/{owner}/{repo}/{pr_number}")
async def trigger_review(owner: str, repo: str, pr_number: int):
    """
    Manually trigger a review for a specific PR.
    
    Useful for testing without webhooks.
    """
    repo_name = f"{owner}/{repo}"
    
    # Run review synchronously for manual triggers
    await process_review(repo_name, pr_number)
    
    return {"message": "Review completed", "repo": repo_name, "pr": pr_number}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
