"""Security-related test cases for the code review bot."""

HARDCODED_API_KEY = """
import requests
API_KEY = "sk-1234567890abcdefghijklmnop"
def fetch_data():
    return requests.get("https://api.example.com")
"""

HARDCODED_DATABASE_PASSWORD = """
import psycopg2
def connect_to_db():
    conn = psycopg2.connect(password="MySecurePassword123!")
    return conn
"""

SQL_INJECTION = """
def get_user_by_name(username):
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchall()
"""

SQL_INJECTION_STRING_FORMAT = """
def search_products(search_term):
    query = "SELECT * FROM products WHERE name LIKE '%{}%'".format(search_term)
    db.execute(query)
    return db.fetchall()
"""

INSECURE_PICKLE = """
import pickle
def load_user_data(data):
    return pickle.loads(data)
"""

HARDCODED_AWS_CREDENTIALS = """
import boto3
aws_access_key = "AKIAIOSFODNN7EXAMPLE"
aws_secret_key = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
"""

SECURITY_TESTS = {
    "hardcoded_api_key.py": {"code": HARDCODED_API_KEY, "expected_count": 1, "description": "Should detect hardcoded API key"},
    "db_password.py": {"code": HARDCODED_DATABASE_PASSWORD, "expected_count": 1, "description": "Should detect hardcoded password"},
    "sql_injection_concat.py": {"code": SQL_INJECTION, "expected_count": 1, "description": "Should detect SQL injection"},
    "sql_injection_format.py": {"code": SQL_INJECTION_STRING_FORMAT, "expected_count": 1, "description": "Should detect SQL injection"},
    "insecure_pickle.py": {"code": INSECURE_PICKLE, "expected_count": 1, "description": "Should detect insecure pickle"},
    "aws_credentials.py": {"code": HARDCODED_AWS_CREDENTIALS, "expected_count": 2, "description": "Should detect AWS credentials"}
}
