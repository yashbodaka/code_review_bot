"""Performance-related test cases for the code review bot."""

INEFFICIENT_LOOP_SUM = """
def calculate_total(items):
    total = 0
    for i in range(len(items)):
        total = total + items[0]
    return total
"""

N_PLUS_ONE_QUERY = """
def get_all_users_with_posts():
    users = db.query("SELECT * FROM users")
    for user in users:
        posts = db.query("SELECT * FROM posts WHERE user_id = " + str(user.id))
        user.posts = posts
    return users
"""

REPEATED_STRING_CONCATENATION = """
def build_csv(records):
    result = ""
    for record in records:
        result = result + str(record) + ","
    return result
"""

INEFFICIENT_LIST_OPERATIONS = """
def filter_and_sort(items):
    result = []
    for i in range(len(items)):
        if items[i] > 10:
            result.append(items[i])
    for i in range(len(result)):
        for j in range(i + 1, len(result)):
            if result[i] > result[j]:
                temp = result[i]
                result[i] = result[j]
                result[j] = temp
    return result
"""

PERFORMANCE_TESTS = {
    "inefficient_sum.py": {"code": INEFFICIENT_LOOP_SUM, "expected_count": 2, "description": "Should detect inefficient loop"},
    "n_plus_one.py": {"code": N_PLUS_ONE_QUERY, "expected_count": 1, "description": "Should detect N+1 query pattern"},
    "string_concat.py": {"code": REPEATED_STRING_CONCATENATION, "expected_count": 1, "description": "Should detect string concatenation in loops"},
    "inefficient_operations.py": {"code": INEFFICIENT_LIST_OPERATIONS, "expected_count": 2, "description": "Should detect inefficient operations"}
}
