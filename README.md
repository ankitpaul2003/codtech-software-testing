# CODTECH IT Solutions – Software Testing Internship

This repository contains all four tasks for the **Software Testing** internship at CODTECH IT Solutions.

---

## 📁 Repository Structure

```
codtech-software-testing/
├── task1-selenium/          # Test Automation using Selenium WebDriver
│   ├── test_login_navigation.py
│   ├── requirements.txt
│   └── README.md
├── task2-postman/           # API Testing with Postman
│   ├── CODTECH_Task2_API_Testing.postman_collection.json
│   ├── api_tests.py
│   └── README.md
├── task3-security/          # Security Testing for Web Applications
│   ├── security_tests.py
│   └── README.md
└── task4-gatling/           # Load Testing with Gatling
    ├── src/
    │   ├── CODTECHLoadTest.scala
    │   └── users.csv
    ├── load_test.py
    └── README.md
```

---

## 🔧 Tasks Summary

### Task 1 – Test Automation using Selenium WebDriver
- Automates login and navigation testing for a sample web application
- 13 test cases covering valid/invalid login, logout, navigation, dynamic content
- **Deliverable:** Python test script + auto-generated test execution report
- **Target:** https://the-internet.herokuapp.com

### Task 2 – API Testing with Postman
- Tests RESTful APIs for authentication (login, register) and data retrieval (CRUD)
- 13 test cases covering GET, POST, PUT, DELETE with response validation
- **Deliverable:** Postman collection JSON + Python runner + test report
- **APIs:** ReqRes.in + JSONPlaceholder

### Task 3 – Security Testing for Web Applications
- Identifies OWASP Top-10 vulnerabilities: SQLi, XSS, missing headers, info leakage
- 10 security test cases with severity ratings and mitigation strategies
- **Deliverable:** Security report with findings and recommended fixes
- **Target:** https://testphp.vulnweb.com (intentionally vulnerable demo)

### Task 4 – Load Testing with Gatling
- Four load profiles: Ramp-Up, Steady-State, Spike, Soak
- Performance assertions with P95/P99 thresholds and success rate SLAs
- **Deliverable:** Gatling Scala simulation + Python alternative + HTML report
- **Target:** https://the-internet.herokuapp.com

---

## ⚡ Quick Start

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/codtech-software-testing.git
cd codtech-software-testing

# Task 1 – Selenium
cd task1-selenium
pip install -r requirements.txt
python test_login_navigation.py

# Task 2 – API Testing
cd ../task2-postman
pip install requests
python api_tests.py

# Task 3 – Security Testing
cd ../task3-security
pip install requests
python security_tests.py

# Task 4 – Load Testing
cd ../task4-gatling
pip install requests
python load_test.py
```

---

## ⚠️ Ethical Notice
Security testing (Task 3) is performed **only** on intentionally vulnerable demo applications designed for security training. Never test applications without explicit written permission from the owner.

---

*CODTECH IT Solutions Internship – Software Testing Domain*
