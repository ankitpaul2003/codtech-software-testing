"""
CODTECH Internship - Task 3
Security Testing for Web Applications
Author: [Ankit Paul]
Description: Detects common web vulnerabilities including:
             - SQL Injection (SQLi)
             - Cross-Site Scripting (XSS)
             - Sensitive data exposure in headers
             - Security misconfigurations
             - Insecure redirects
Target: https://testphp.vulnweb.com  (intentionally vulnerable demo app by Acunetix)
        https://xss-game.appspot.com (Google XSS playground)

⚠️  IMPORTANT: Only test applications you own or have written permission to test.
               This script targets intentionally vulnerable demo applications only.
"""

import requests
import urllib.parse
from datetime import datetime

# ─────────────────────────────────────────────
#  Configuration
# ─────────────────────────────────────────────
TARGET_BASE = "https://testphp.vulnweb.com"   # Acunetix intentionally vulnerable site
TIMEOUT     = 10

# SQL Injection payloads
SQLI_PAYLOADS = [
    "' OR '1'='1",
    "' OR '1'='1' --",
    "' OR '1'='1' /*",
    "1' ORDER BY 1--",
    "1' ORDER BY 2--",
    "1' UNION SELECT NULL--",
    "admin'--",
    "' OR 1=1--",
]

# XSS payloads
XSS_PAYLOADS = [
    "<script>alert('XSS')</script>",
    "<img src=x onerror=alert('XSS')>",
    "'\"><script>alert('XSS')</script>",
    "<svg onload=alert('XSS')>",
    "javascript:alert('XSS')",
    "<body onload=alert('XSS')>",
]

# Security headers that should be present
REQUIRED_HEADERS = [
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-XSS-Protection",
    "Referrer-Policy",
]

# Sensitive information patterns to detect in responses
SENSITIVE_PATTERNS = [
    "sql syntax",
    "mysql_fetch",
    "ora-",
    "db2 sql error",
    "warning: mysql",
    "unclosed quotation mark",
    "quoted string not properly terminated",
    "microsoft ole db provider for sql server",
    "odbc microsoft access driver",
    "stack trace",
    "exception in thread",
]

results   = []
findings  = []   # security findings for the report


# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────
def log(tc_id: str, name: str, status: str, detail: str = "", severity: str = ""):
    ts   = datetime.now().strftime("%H:%M:%S")
    icon = "✅" if status == "PASS" else ("⚠️ " if status == "WARN" else "🔴")
    print(f"[{ts}] {icon} {tc_id} – {name}" + (f" | {detail}" if detail else ""))
    results.append({"id": tc_id, "name": name, "status": status, "detail": detail})
    if status in ("FAIL", "WARN") and severity:
        findings.append({"id": tc_id, "name": name, "severity": severity, "detail": detail})


def get(path: str, params: dict = None):
    url = f"{TARGET_BASE}{path}"
    return requests.get(url, params=params, timeout=TIMEOUT, allow_redirects=True)


def post_form(path: str, data: dict):
    url = f"{TARGET_BASE}{path}"
    return requests.post(url, data=data, timeout=TIMEOUT, allow_redirects=True)


def contains_error(text: str) -> str:
    """Return matched sensitive pattern or empty string."""
    tl = text.lower()
    for p in SENSITIVE_PATTERNS:
        if p in tl:
            return p
    return ""


# ─────────────────────────────────────────────
#  TC-01: Security Headers Check
# ─────────────────────────────────────────────
def test_security_headers():
    try:
        r      = requests.get(TARGET_BASE, timeout=TIMEOUT)
        hdrs   = {k.lower(): v for k, v in r.headers.items()}
        missing = []
        for h in REQUIRED_HEADERS:
            if h.lower() not in hdrs:
                missing.append(h)
        if missing:
            log("TC-01", "Security Headers", "WARN",
                f"Missing: {', '.join(missing)}", "MEDIUM")
        else:
            log("TC-01", "Security Headers", "PASS", "All required headers present")
    except Exception as e:
        log("TC-01", "Security Headers", "FAIL", str(e), "LOW")


# ─────────────────────────────────────────────
#  TC-02: SQL Injection – GET Parameter
# ─────────────────────────────────────────────
def test_sqli_get():
    vulnerable = []
    try:
        for payload in SQLI_PAYLOADS[:4]:   # test first 4 payloads
            r     = get("/listproducts.php", params={"cat": payload})
            match = contains_error(r.text)
            if match or r.status_code == 500:
                vulnerable.append(payload[:30])
        if vulnerable:
            log("TC-02", "SQL Injection – GET", "FAIL",
                f"Vulnerable! Triggered errors with: {vulnerable[0]}", "HIGH")
        else:
            log("TC-02", "SQL Injection – GET", "PASS",
                "No SQL errors detected in GET parameters")
    except Exception as e:
        log("TC-02", "SQL Injection – GET", "FAIL", str(e), "HIGH")


# ─────────────────────────────────────────────
#  TC-03: SQL Injection – POST Parameter
# ─────────────────────────────────────────────
def test_sqli_post():
    vulnerable = []
    try:
        for payload in SQLI_PAYLOADS[:4]:
            r     = post_form("/userinfo.php", {"uname": payload, "pass": "anything"})
            match = contains_error(r.text)
            if match:
                vulnerable.append(payload[:30])
        if vulnerable:
            log("TC-03", "SQL Injection – POST", "FAIL",
                f"Vulnerable! DB error leaked: '{vulnerable[0]}'", "HIGH")
        else:
            log("TC-03", "SQL Injection – POST", "PASS",
                "No SQL errors leaked via POST")
    except Exception as e:
        log("TC-03", "SQL Injection – POST", "FAIL", str(e), "HIGH")


# ─────────────────────────────────────────────
#  TC-04: Reflected XSS – GET Parameter
# ─────────────────────────────────────────────
def test_xss_reflected_get():
    vulnerable = []
    try:
        for payload in XSS_PAYLOADS[:3]:
            r = get("/search.php", params={"test": payload})
            # Check if payload is reflected unescaped in response
            if payload in r.text:
                vulnerable.append(payload[:40])
        if vulnerable:
            log("TC-04", "Reflected XSS – GET", "FAIL",
                f"XSS payload reflected unescaped!", "HIGH")
        else:
            log("TC-04", "Reflected XSS – GET", "PASS",
                "Payloads not reflected or properly encoded")
    except Exception as e:
        log("TC-04", "Reflected XSS – GET", "FAIL", str(e), "HIGH")


# ─────────────────────────────────────────────
#  TC-05: Reflected XSS – Search Form
# ─────────────────────────────────────────────
def test_xss_reflected_search():
    vulnerable = []
    try:
        for payload in XSS_PAYLOADS[:3]:
            r = post_form("/search.php", {"searchFor": payload, "goButton": "go"})
            if payload in r.text:
                vulnerable.append(payload[:40])
        if vulnerable:
            log("TC-05", "Reflected XSS – Search", "FAIL",
                f"Unescaped XSS in search results!", "HIGH")
        else:
            log("TC-05", "Reflected XSS – Search", "PASS",
                "Search output appears to encode special chars")
    except Exception as e:
        log("TC-05", "Reflected XSS – Search", "FAIL", str(e), "HIGH")


# ─────────────────────────────────────────────
#  TC-06: Sensitive Data in Response Headers
# ─────────────────────────────────────────────
def test_server_info_exposure():
    try:
        r      = requests.get(TARGET_BASE, timeout=TIMEOUT)
        server = r.headers.get("Server", "")
        x_pow  = r.headers.get("X-Powered-By", "")
        issues = []
        if server:
            issues.append(f"Server: {server}")
        if x_pow:
            issues.append(f"X-Powered-By: {x_pow}")
        if issues:
            log("TC-06", "Server Info Exposure", "WARN",
                "Headers reveal tech stack: " + " | ".join(issues), "LOW")
        else:
            log("TC-06", "Server Info Exposure", "PASS",
                "No sensitive server info in headers")
    except Exception as e:
        log("TC-06", "Server Info Exposure", "FAIL", str(e), "LOW")


# ─────────────────────────────────────────────
#  TC-07: Directory Listing / Path Traversal
# ─────────────────────────────────────────────
def test_directory_listing():
    suspicious_paths = [
        "/images/",
        "/admin/",
        "/../etc/passwd",
        "/../../windows/win.ini",
    ]
    exposed = []
    try:
        for path in suspicious_paths:
            try:
                r = requests.get(f"{TARGET_BASE}{path}", timeout=TIMEOUT)
                if "index of" in r.text.lower() or "parent directory" in r.text.lower():
                    exposed.append(path)
                elif "root:" in r.text.lower() or "[extensions]" in r.text.lower():
                    exposed.append(f"{path} (path traversal!)")
            except Exception:
                pass
        if exposed:
            log("TC-07", "Directory Listing / Path Traversal", "FAIL",
                f"Exposed: {exposed}", "HIGH")
        else:
            log("TC-07", "Directory Listing / Path Traversal", "PASS",
                "No open directory listings found")
    except Exception as e:
        log("TC-07", "Directory Listing / Path Traversal", "FAIL", str(e), "MEDIUM")


# ─────────────────────────────────────────────
#  TC-08: Cookie Security Flags
# ─────────────────────────────────────────────
def test_cookie_security():
    try:
        r = requests.get(f"{TARGET_BASE}/login.php",
                         data={"uname": "admin", "pass": "admin"},
                         timeout=TIMEOUT)
        issues = []
        for cookie in r.cookies:
            if not cookie.secure:
                issues.append(f"{cookie.name}: missing Secure flag")
            if not cookie.has_nonstandard_attr("httponly"):
                issues.append(f"{cookie.name}: missing HttpOnly flag")
        if issues:
            log("TC-08", "Cookie Security Flags", "WARN",
                "; ".join(issues[:2]), "MEDIUM")
        else:
            log("TC-08", "Cookie Security Flags", "PASS",
                "Cookies have Secure and HttpOnly flags")
    except Exception as e:
        log("TC-08", "Cookie Security Flags", "WARN",
            f"Could not check cookies: {e}", "LOW")


# ─────────────────────────────────────────────
#  TC-09: Error Message Information Leakage
# ─────────────────────────────────────────────
def test_error_leakage():
    try:
        # Trigger errors by passing invalid data types
        probes = [
            get("/product.php", {"pic": "99999999"}),
            get("/artists.php",  {"artist": "' DROP TABLE--"}),
        ]
        leaked = []
        for r in probes:
            match = contains_error(r.text)
            if match:
                leaked.append(match)
        if leaked:
            log("TC-09", "Error Message Leakage", "FAIL",
                f"DB error exposed: {leaked[0]}", "HIGH")
        else:
            log("TC-09", "Error Message Leakage", "PASS",
                "No internal error messages detected")
    except Exception as e:
        log("TC-09", "Error Message Leakage", "FAIL", str(e), "MEDIUM")


# ─────────────────────────────────────────────
#  TC-10: Open Redirect
# ─────────────────────────────────────────────
def test_open_redirect():
    evil_url = "https://evil.example.com"
    try:
        r = requests.get(f"{TARGET_BASE}/redirect.php",
                         params={"url": evil_url},
                         timeout=TIMEOUT,
                         allow_redirects=False)
        location = r.headers.get("Location", "")
        if evil_url in location:
            log("TC-10", "Open Redirect", "FAIL",
                f"Redirects to external URL: {location}", "HIGH")
        else:
            log("TC-10", "Open Redirect", "PASS",
                "No open redirect detected")
    except Exception as e:
        log("TC-10", "Open Redirect", "PASS",
            "Redirect endpoint not found or blocked")


# ─────────────────────────────────────────────
#  Security Report
# ─────────────────────────────────────────────
MITIGATION_MAP = {
    "TC-01": "Add security headers via server config or middleware (e.g. helmet.js for Node, SecurityHeaders for Apache/Nginx).",
    "TC-02": "Use parameterized queries / prepared statements. Never concatenate user input into SQL strings.",
    "TC-03": "Use parameterized queries / ORM. Sanitize all POST input.",
    "TC-04": "HTML-encode all user-supplied data before rendering. Use a CSP header.",
    "TC-05": "Sanitize and encode search input. Implement output encoding on the server.",
    "TC-06": "Remove or mask 'Server' and 'X-Powered-By' headers in server configuration.",
    "TC-07": "Disable directory listing in web server config. Validate and sanitize file path inputs.",
    "TC-08": "Set Secure, HttpOnly, and SameSite=Strict flags on all cookies.",
    "TC-09": "Display generic error messages to users. Log detailed errors server-side only.",
    "TC-10": "Whitelist allowed redirect URLs. Never redirect to user-controlled URLs.",
}

def generate_security_report():
    total   = len(results)
    passed  = sum(1 for r in results if r["status"] == "PASS")
    warned  = sum(1 for r in results if r["status"] == "WARN")
    failed  = sum(1 for r in results if r["status"] == "FAIL")
    now     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sev_count = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for f in findings:
        sev_count[f["severity"]] = sev_count.get(f["severity"], 0) + 1

    lines = [
        "=" * 65,
        "    CODTECH INTERNSHIP – TASK 3: SECURITY TESTING REPORT",
        "=" * 65,
        f"  Target     : {TARGET_BASE}",
        f"  Generated  : {now}",
        f"  Total Tests: {total}",
        f"  ✅ Passed  : {passed}",
        f"  ⚠️  Warnings: {warned}",
        f"  🔴 Failed  : {failed}",
        "-" * 65,
        "  VULNERABILITY SUMMARY",
        f"  🔴 HIGH   : {sev_count['HIGH']}",
        f"  🟡 MEDIUM : {sev_count['MEDIUM']}",
        f"  🔵 LOW    : {sev_count['LOW']}",
        "-" * 65,
        "  TEST RESULTS",
        "-" * 65,
    ]

    for r in results:
        icon = "✅" if r["status"] == "PASS" else ("⚠️ " if r["status"] == "WARN" else "🔴")
        lines.append(f"  {icon} {r['id']:6} {r['name']}")
        if r["detail"]:
            lines.append(f"         ↳ {r['detail']}")

    if findings:
        lines += [
            "",
            "=" * 65,
            "  FINDINGS & MITIGATION STRATEGIES",
            "=" * 65,
        ]
        for f in findings:
            sev_icon = "🔴" if f["severity"] == "HIGH" else ("🟡" if f["severity"] == "MEDIUM" else "🔵")
            lines.append(f"\n  {sev_icon} [{f['severity']}] {f['id']} – {f['name']}")
            lines.append(f"  Detail     : {f['detail']}")
            lines.append(f"  Mitigation : {MITIGATION_MAP.get(f['id'], 'Review OWASP guidelines.')}")

    lines += ["", "=" * 65, "  END OF REPORT", "=" * 65]
    report = "\n".join(lines)

    print("\n" + report)
    with open("test_report_task3.txt", "w", encoding="utf-8") as fh:
        fh.write(report)
    print("\n📄 Report saved to test_report_task3.txt")


# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print(f"\n🚀 CODTECH Task-3: Security Testing → {TARGET_BASE}\n")
    print("⚠️  Only testing intentionally vulnerable demo application.\n")

    test_security_headers()
    test_sqli_get()
    test_sqli_post()
    test_xss_reflected_get()
    test_xss_reflected_search()
    test_server_info_exposure()
    test_directory_listing()
    test_cookie_security()
    test_error_leakage()
    test_open_redirect()

    generate_security_report()
