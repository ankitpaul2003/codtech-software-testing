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

*COMPANY*: CODTECH IT SOLUTIONS

*NAME*: ANKIT PAUL

*INTERN ID*: CTIS9606

*DOMAIN*: SOFTWARE TESTING

*DURATION*: 4 WEEKS

*MENTOR*: NEELA SANTHOSH

Task Descriptions

Task 1 – Test Automation Using Selenium WebDriver
This task involves automating browser-based testing using Selenium WebDriver with Python. The script was written in VS Code and targets the public demo site the-internet.herokuapp.com. Selenium's ChromeDriver is used to simulate real user interactions like login, logout, dropdown selection, and checkbox toggling. The test suite contains 10 automated test cases with pass/fail reporting saved as a JSON file. Libraries used include selenium, WebDriverWait, and expected_conditions.

Task 2 – API Testing with Postman
This task uses Postman to test RESTful APIs from ReqRes.in and JSONPlaceholder. The collection was built inside Postman's GUI editor and covers 13 test cases across authentication, GET/POST/PUT/PATCH/DELETE operations, and response validation. JavaScript-based Postman Test Scripts validate status codes, response structure, headers, and response times. The collection is exported as a .json file for easy import and sharing.

Task 3 – Security Testing
This task uses Python (written in VS Code) with the requests library to test for SQL Injection, Reflected XSS, DOM-based XSS, missing HTTP security headers, and sensitive path exposure. The target is demo.testfire.net, a legally provided IBM security demo app. Findings are documented against the OWASP Top 10 standard with severity ratings and mitigation steps.

Task 4 – Load Testing with Gatling
This task uses Gatling (Scala DSL) written in IntelliJ IDEA to simulate four load profiles — Ramp-Up, Spike, Stress, and Soak tests — against the demo application. Gatling's built-in assertions validate response time thresholds and error rate limits. Results are auto-generated as an HTML performance report by Gatling's reporting engine.
