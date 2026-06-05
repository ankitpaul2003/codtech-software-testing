"""
CODTECH Internship - Task 2
API Testing with Python requests (mirrors the Postman collection)
Author: [Ankit Paul]
Description: Tests RESTful APIs for Authentication and Data Retrieval.
             Can be run standalone without Postman.
APIs Used:
  • ReqRes     – https://reqres.in       (authentication, CRUD)
  • JSONPlaceholder – https://jsonplaceholder.typicode.com (posts, comments)
"""

import requests
from datetime import datetime

# ─────────────────────────────────────────────
#  Config
# ─────────────────────────────────────────────
REQRES_BASE      = "https://reqres.in/api"
PLACEHOLDER_BASE = "https://jsonplaceholder.typicode.com"
TIMEOUT          = 10   # seconds per request

results = []


# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────
def check(condition: bool, msg: str) -> bool:
    if not condition:
        raise AssertionError(msg)
    return True


def run_test(tc_id: str, name: str, fn):
    """Execute a test function and record pass/fail."""
    try:
        fn()
        status = "PASS"
        detail = ""
    except AssertionError as e:
        status = "FAIL"
        detail = str(e)
    except Exception as e:
        status = "FAIL"
        detail = f"Exception: {e}"

    ts   = datetime.now().strftime("%H:%M:%S")
    icon = "✅" if status == "PASS" else "❌"
    print(f"[{ts}] {icon} {tc_id} – {name}" + (f" | {detail}" if detail else ""))
    results.append({"id": tc_id, "name": name, "status": status, "detail": detail})


# ─────────────────────────────────────────────
#  ── Authentication Tests ─────────────────────
# ─────────────────────────────────────────────
auth_token = {}   # mutable container so nested functions can write to it

def tc01_login_valid():
    """Valid login should return 200 with a token."""
    r = requests.post(f"{REQRES_BASE}/login",
                      json={"email": "eve.holt@reqres.in", "password": "cityslicka"},
                      timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    body = r.json()
    check("token" in body, "Response missing 'token' field")
    auth_token["value"] = body["token"]   # save for later tests
    check(r.elapsed.total_seconds() < 3, "Response too slow (>3s)")

def tc02_login_missing_password():
    """Login without password should return 400 with error message."""
    r = requests.post(f"{REQRES_BASE}/login",
                      json={"email": "eve.holt@reqres.in"},
                      timeout=TIMEOUT)
    check(r.status_code == 400, f"Expected 400, got {r.status_code}")
    check("error" in r.json(), "Response missing 'error' field")

def tc03_register_valid():
    """Valid registration should return 200 with id and token."""
    r = requests.post(f"{REQRES_BASE}/register",
                      json={"email": "eve.holt@reqres.in", "password": "pistol"},
                      timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    body = r.json()
    check("id"    in body, "Response missing 'id'")
    check("token" in body, "Response missing 'token'")

def tc04_register_missing_email():
    """Registration without email should return 400."""
    r = requests.post(f"{REQRES_BASE}/register",
                      json={"password": "pistol"},
                      timeout=TIMEOUT)
    check(r.status_code == 400, f"Expected 400, got {r.status_code}")
    check("error" in r.json(), "Response missing 'error'")


# ─────────────────────────────────────────────
#  ── Data Retrieval – Users ───────────────────
# ─────────────────────────────────────────────
def tc05_get_all_users():
    """GET /users should return a list of users with required fields."""
    r = requests.get(f"{REQRES_BASE}/users", params={"page": 1}, timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    body = r.json()
    check("data" in body, "Response missing 'data' array")
    check(len(body["data"]) > 0, "Users list is empty")
    required = {"id", "email", "first_name", "last_name", "avatar"}
    for user in body["data"]:
        missing = required - set(user.keys())
        check(not missing, f"User missing fields: {missing}")
    ct = r.headers.get("Content-Type", "")
    check("application/json" in ct, f"Content-Type not JSON: {ct}")

def tc06_get_single_user():
    """GET /users/2 should return user with id 2."""
    r = requests.get(f"{REQRES_BASE}/users/2", timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    body = r.json()
    check(body["data"]["id"] == 2, "User id should be 2")
    check("support" in body, "Response missing 'support' object")

def tc07_get_user_not_found():
    """GET /users/9999 should return 404."""
    r = requests.get(f"{REQRES_BASE}/users/9999", timeout=TIMEOUT)
    check(r.status_code == 404, f"Expected 404, got {r.status_code}")
    check(r.json() == {}, "Body should be empty object {}")

def tc08_create_user():
    """POST /users should create a user and return 201 with id and createdAt."""
    r = requests.post(f"{REQRES_BASE}/users",
                      json={"name": "John Doe", "job": "QA Engineer"},
                      timeout=TIMEOUT)
    check(r.status_code == 201, f"Expected 201, got {r.status_code}")
    body = r.json()
    check("id"        in body, "Response missing 'id'")
    check("createdAt" in body, "Response missing 'createdAt'")
    check(body["name"] == "John Doe", f"Name mismatch: {body.get('name')}")

def tc09_update_user():
    """PUT /users/2 should update and return 200 with updatedAt."""
    r = requests.put(f"{REQRES_BASE}/users/2",
                     json={"name": "John Doe", "job": "Senior QA Engineer"},
                     timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    body = r.json()
    check("updatedAt" in body, "Response missing 'updatedAt'")
    check(body["job"] == "Senior QA Engineer", f"Job mismatch: {body.get('job')}")

def tc10_delete_user():
    """DELETE /users/2 should return 204 No Content."""
    r = requests.delete(f"{REQRES_BASE}/users/2", timeout=TIMEOUT)
    check(r.status_code == 204, f"Expected 204, got {r.status_code}")
    check(r.text == "", "Body should be empty")


# ─────────────────────────────────────────────
#  ── Data Retrieval – Posts ───────────────────
# ─────────────────────────────────────────────
def tc11_get_all_posts():
    """GET /posts should return 100 posts with required fields."""
    r = requests.get(f"{PLACEHOLDER_BASE}/posts", timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    posts = r.json()
    check(len(posts) == 100, f"Expected 100 posts, got {len(posts)}")
    required = {"userId", "id", "title", "body"}
    for post in posts[:5]:   # spot-check first 5
        missing = required - set(post.keys())
        check(not missing, f"Post missing fields: {missing}")

def tc12_get_post_by_id():
    """GET /posts/1 should return post with id 1."""
    r = requests.get(f"{PLACEHOLDER_BASE}/posts/1", timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    check(r.json()["id"] == 1, "Post id should be 1")

def tc13_get_comments_for_post():
    """GET /posts/1/comments should return non-empty list with email field."""
    r = requests.get(f"{PLACEHOLDER_BASE}/posts/1/comments", timeout=TIMEOUT)
    check(r.status_code == 200, f"Expected 200, got {r.status_code}")
    comments = r.json()
    check(len(comments) > 0, "Comments list is empty")
    for c in comments:
        check("email" in c, f"Comment missing 'email' field")


# ─────────────────────────────────────────────
#  Report
# ─────────────────────────────────────────────
def generate_report():
    total  = len(results)
    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = total - passed
    now    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "=" * 62,
        "    CODTECH INTERNSHIP – TASK 2: API TESTING REPORT",
        "=" * 62,
        f"  Generated : {now}",
        f"  Total     : {total}",
        f"  Passed    : {passed}",
        f"  Failed    : {failed}",
        "-" * 62,
    ]
    for r in results:
        icon = "✅ PASS" if r["status"] == "PASS" else "❌ FAIL"
        line = f"  {icon}  {r['id']:6} {r['name']}"
        if r["detail"]:
            line += f"\n         ↳ {r['detail']}"
        lines.append(line)
    lines.append("=" * 62)

    report = "\n".join(lines)
    print("\n" + report)

    with open("test_report_task2.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("\n📄 Report saved to test_report_task2.txt")


# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 CODTECH Task-2: API Testing\n")

    auth_tests = [
        ("TC-01", "Login – Valid Credentials",         tc01_login_valid),
        ("TC-02", "Login – Missing Password (400)",    tc02_login_missing_password),
        ("TC-03", "Register – Valid User",             tc03_register_valid),
        ("TC-04", "Register – Missing Email (400)",    tc04_register_missing_email),
    ]
    user_tests = [
        ("TC-05", "GET All Users",                     tc05_get_all_users),
        ("TC-06", "GET Single User",                   tc06_get_single_user),
        ("TC-07", "GET User – Not Found (404)",        tc07_get_user_not_found),
        ("TC-08", "POST Create User",                  tc08_create_user),
        ("TC-09", "PUT Update User",                   tc09_update_user),
        ("TC-10", "DELETE User",                       tc10_delete_user),
    ]
    post_tests = [
        ("TC-11", "GET All Posts",                     tc11_get_all_posts),
        ("TC-12", "GET Post by ID",                    tc12_get_post_by_id),
        ("TC-13", "GET Comments for Post",             tc13_get_comments_for_post),
    ]

    print("── Authentication Tests ──")
    for args in auth_tests:
        run_test(*args)

    print("\n── User Data Retrieval Tests ──")
    for args in user_tests:
        run_test(*args)

    print("\n── Post Data Retrieval Tests ──")
    for args in post_tests:
        run_test(*args)

    generate_report()
