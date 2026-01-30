"""LLM-powered code review module.

Uses Google's Gemini model via LangChain to analyze code
for security vulnerabilities, bugs, and best practice violations.
"""

from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.config import settings
from app.models import FileReview


# Initialize Gemini 2.5 Flash
llm = ChatGoogleGenerativeAI(
    model=settings.MODEL_NAME,
    google_api_key=settings.GOOGLE_API_KEY,
    temperature=settings.TEMPERATURE,
    max_tokens=settings.MAX_TOKENS,
)

# Output parser for structured JSON
parser = JsonOutputParser(pydantic_object=FileReview)

# Code review prompt template
REVIEW_PROMPT = """You are an expert code reviewer. Analyze the following code file and identify issues.

**File:** {filename}
**Language:** {language}

```{language}
{code}
```

Review this code for:
1. **Security Issues**: Hardcoded secrets, API keys, passwords, SQL injection, XSS.
2. **Bugs**: Logic errors, off-by-one errors, uncaught exceptions, resource leaks.
3. **Performance**: Inefficient algorithms, memory leaks, unnecessary loops.
4. **Best Practices**: Missing error handling, poor naming, code duplication.

Be specific and actionable.

{format_instructions}
"""

prompt = ChatPromptTemplate.from_template(REVIEW_PROMPT)

# Create the review chain
review_chain = prompt | llm | parser


def get_language_from_extension(filename: str) -> str:
    """Map file extension to language name."""
    extension_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".jsx": "javascript",
        ".tsx": "typescript",
        ".java": "java",
        ".go": "go",
        ".rs": "rust",
        ".cpp": "cpp",
        ".c": "c",
        ".cs": "csharp",
        ".rb": "ruby",
        ".php": "php",
        ".swift": "swift",
        ".kt": "kotlin",
    }
    for ext, lang in extension_map.items():
        if filename.endswith(ext):
            return lang
    return "text"


async def review_file(filename: str, code: str) -> FileReview:
    """
    Review a single file using Gemini LLM.
    
    Args:
        filename: Name of the file to review
        code: Source code content of the file
        
    Returns:
        FileReview object containing identified issues and summary
    """
    language = get_language_from_extension(filename)
    
    try:
        if not code.strip():
            return FileReview(filename=filename, issues=[], summary="File is empty")

        result = await review_chain.ainvoke({
            "filename": filename,
            "language": language,
            "code": code,
            "format_instructions": parser.get_format_instructions(),
        })
        
        if isinstance(result, dict):
            return FileReview(**result)
        return result
        
    except Exception as e:
        return FileReview(
            filename=filename,
            issues=[],
            summary=f"Error during review: {str(e)}"
        )


async def review_multiple_files(files: List[dict]) -> List[FileReview]:
    """
    Review multiple files.
    
    Args:
        files: List of dicts with 'filename' and 'content' keys
        
    Returns:
        List of FileReview objects
    """
    reviews = []
    for file_data in files:
        review = await review_file(
            filename=file_data["filename"],
            code=file_data["content"]
        )
        reviews.append(review)
    return reviews
