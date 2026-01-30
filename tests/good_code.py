"""Good code examples that should have minimal issues."""

SECURE_AND_CLEAN = """
import os
from typing import List, Optional

def calculate_total(items: List[int]) -> int:
    if not items:
        return 0
    return sum(items)

def fetch_api_data(endpoint: str) -> Optional[dict]:
    try:
        api_key = os.getenv("API_KEY")
        if not api_key:
            raise ValueError("API_KEY not configured")
        return requests.get(f"https://api.example.com{endpoint}").json()
    except Exception as e:
        print(f"Error: {e}")
        return None
"""

CLEAN_DATABASE_QUERY = """
from typing import Optional

def get_user_by_id(user_id: int) -> Optional[dict]:
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("user_id must be positive")
    
    try:
        query = "SELECT * FROM users WHERE id = ?"
        return db.execute(query, (user_id,)).fetchone()
    except Exception as e:
        print(f"Database error: {e}")
        return None
"""

EFFICIENT_DATA_PROCESSING = """
from typing import List

def filter_and_sort_numbers(numbers: List[int], min_value: int = 0) -> List[int]:
    if not numbers:
        return []
    filtered = [n for n in numbers if n >= min_value]
    return sorted(filtered)
"""

GOOD_CODE_TESTS = {
    "secure_and_clean.py": {"code": SECURE_AND_CLEAN, "expected_count": 0, "description": "Should approve well-written code"},
    "clean_database.py": {"code": CLEAN_DATABASE_QUERY, "expected_count": 0, "description": "Should approve parameterized queries"},
    "efficient_processing.py": {"code": EFFICIENT_DATA_PROCESSING, "expected_count": 0, "description": "Should approve efficient operations"}
}
