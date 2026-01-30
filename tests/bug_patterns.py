"""Bug pattern test cases for the code review bot."""

MISSING_ERROR_HANDLING = """
def read_config(filename):
    file = open(filename)
    data = json.loads(file.read())
    return data
"""

UNINITIALIZED_VARIABLE = """
def process_data(items):
    for item in items:
        if item > threshold:
            result.append(item)
    return result
"""

OFF_BY_ONE_ERROR = """
def get_last_n_items(items, n):
    return items[len(items)-n:len(items)-1]
"""

TYPE_CHECKING_MISSING = """
def divide(a, b):
    return a / b
"""

NULL_CHECK_MISSING = """
def get_user_email(user):
    return user.email
"""

RESOURCE_LEAK = """
def process_file(filename):
    file = open(filename)
    lines = file.readlines()
    return lines
"""

EXCEPTION_HANDLING_TOO_BROAD = """
def save_data(data):
    try:
        write_to_database(data)
    except:
        print("Error")
"""

BUG_TESTS = {
    "missing_error_handling.py": {"code": MISSING_ERROR_HANDLING, "expected_count": 1, "description": "Should detect missing file handling"},
    "uninitialized_variable.py": {"code": UNINITIALIZED_VARIABLE, "expected_count": 1, "description": "Should detect uninitialized variable"},
    "off_by_one.py": {"code": OFF_BY_ONE_ERROR, "expected_count": 1, "description": "Should detect off-by-one error"},
    "missing_validation.py": {"code": TYPE_CHECKING_MISSING, "expected_count": 1, "description": "Should detect missing validation"},
    "null_pointer.py": {"code": NULL_CHECK_MISSING, "expected_count": 1, "description": "Should detect missing null checks"},
    "resource_leak.py": {"code": RESOURCE_LEAK, "expected_count": 1, "description": "Should detect unclosed file"},
    "broad_exception.py": {"code": EXCEPTION_HANDLING_TOO_BROAD, "expected_count": 1, "description": "Should detect broad exception handling"}
}
