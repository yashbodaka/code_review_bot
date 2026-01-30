"""Application configuration module.

Loads environment variables and provides centralized settings
for the code review bot application.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application configuration loaded from environment variables."""
    
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    GITHUB_WEBHOOK_SECRET: str = os.getenv("GITHUB_WEBHOOK_SECRET", "")
    
    # LLM Configuration
    MODEL_NAME: str = "gemini-2.5-flash"
    MAX_TOKENS: int = 8192
    TEMPERATURE: float = 0.1
    
    # Review settings
    MAX_FILE_SIZE: int = 50000  # Skip files larger than 50KB
    SUPPORTED_EXTENSIONS: set = {
        ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", 
        ".rs", ".cpp", ".c", ".cs", ".rb", ".php", ".swift", ".kt"
    }


settings = Settings()
