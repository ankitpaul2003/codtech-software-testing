"""
CODTECH Internship - Task 4
Load Testing with Python (locust-compatible / standalone)
Author: [Ankit Paul]
Description: Simulates load testing scenarios:
             - Ramp-up test
             - Steady-state test
             - Spike test
             - Soak test
             Generates an HTML report with performance metrics.

Run:   python load_test.py
       OR with Locust: locust -f load_test_locust.py
"""

import threading
import time
import requests
import statistics
from datetime import datetime
from collections import defaultdict

# ─────────────────────────────────────────────
#  Configuration
# ─────────────────────────────────────────────
BASE_URL   = "https://the-internet.herokuapp.com"
TIMEOUT    = 10

# Endpoints to test
ENDPOINTS = [
    {"name": "Homepage",          "path": "/",               "method": "GET"},
    {"name": "Login Page",        "path": "/login",          "method": "GET"},
    {"name": "Checkboxes",        "path": "/checkboxes",     "method": "GET"},
    {"name": "Dropdown",          "path": "/dropdown",       "method": "GET"},
    {"name": "Dynamic Loading",   "path": "/dynamic_loading/1", "method": "GET"},
    {"name": "Tables",            "path": "/tables",         "method": "GET"},
]

# ─────────────────────────────────────────────
#  Metrics Store (thread-safe)
# ─────────────────────────────────────────────
lock         = threading.Lock()
metrics      = defaultdict(lambda: {"times": [], "success": 0, "failure": 0, "status_codes": []})
errors       = []


def record(name: str, elapsed_ms: float, status: int, ok: bool):
    with lock:
        metrics[name]["times"].append(elapsed_ms)
        metrics[name]["status_codes"].append(status)
        if ok:
            metrics[name]["success"] += 1
        else:
            metrics[name]["failure"] += 1


# ─────────────────────────────────────────────
#  Virtual User Task
# ─────────────────────────────────────────────
def virtual_user(user_id: int, duration_sec: int):
    """Simulate a single user browsing the app for `duration_sec` seconds."""
    session   = requests.Session()
    deadline  = time.time() + duration_sec
    ep_index  = user_id % len(ENDPOINTS)

    while time.time() < deadline:
        ep = ENDPOINTS[ep_index % len(ENDPOINTS)]
        try:
            start  = time.time()
            r      = session.request(ep["method"], f"{BASE_URL}{ep['path']}", timeout=TIMEOUT)
            elapsed = (time.time() - start) * 1000   # ms
            ok     = r.status_code < 400
            record(ep["name"], elapsed, r.status_code, ok)
        except Exception as exc:
            elapsed = (time.time() - start) * 1000
            record(ep["name"], elapsed, 0, False)
            with lock:
                errors.append(str(exc))
        ep_index += 1
        time.sleep(0.5)   # think time between requests


# ─────────────────────────────────────────────
#  Load Profiles
# ─────────────────────────────────────────────
def run_profile(name: str, users: int, duration_sec: int, ramp_sec: int = 0):
    """Launch `users` threads, optionally ramping up over `ramp_sec` seconds."""
    print(f"\n{'─'*55}")
    print(f"  🚀 {name}")
    print(f"     Users: {users} | Duration: {duration_sec}s | Ramp: {ramp_sec}s")
    print(f"{'─'*55}")

    threads = []
    interval = ramp_sec / max(users, 1)

    for i in range(users):
        t = threading.Thread(target=virtual_user, args=(i, duration_sec), daemon=True)
        threads.append(t)
        t.start()
        if ramp_sec > 0:
            time.sleep(interval)

    # Wait for all threads
    for t in threads:
        t.join(timeout=duration_sec + 10)

    return snapshot_metrics()


def snapshot_metrics() -> dict:
    """Compute summary stats from current metrics."""
    summary = {}
    with lock:
        for name, data in metrics.items():
            times = data["times"]
            if not times:
                continue
            total = data["success"] + data["failure"]
            summary[name] = {
                "total_requests": total,
                "success":        data["success"],
                "failure":        data["failure"],
                "success_rate":   round(data["success"] / total * 100, 1) if total else 0,
                "min_ms":         round(min(times), 1),
                "max_ms":         round(max(times), 1),
                "mean_ms":        round(statistics.mean(times), 1),
                "median_ms":      round(statistics.median(times), 1),
                "p95_ms":         round(sorted(times)[int(len(times) * 0.95)], 1),
                "p99_ms":         round(sorted(times)[int(len(times) * 0.99)], 1),
                "status_codes":   dict_count(data["status_codes"]),
            }
    return summary


def dict_count(lst):
    d = {}
    for v in lst:
        d[v] = d.get(v, 0) + 1
    return d


def reset_metrics():
    global metrics, errors
    with lock:
        metrics = defaultdict(lambda: {"times": [], "success": 0, "failure": 0, "status_codes": []})
        errors  = []


# ─────────────────────────────────────────────
#  HTML Report Generator
# ─────────────────────────────────────────────
def generate_html_report(all_profiles: list[dict]):
    now  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = ""

    for profile_data in all_profiles:
        profile_name = profile_data["profile"]
        summary      = profile_data["summary"]
        rows += f"""
        <tr class="profile-header">
          <td colspan="10">📊 {profile_name}</td>
        </tr>"""
        for ep_name, s in summary.items():
            color = "green" if s["success_rate"] >= 95 else ("orange" if s["success_rate"] >= 80 else "red")
            rows += f"""
        <tr>
          <td>{ep_name}</td>
          <td>{s['total_requests']}</td>
          <td style="color:{color};font-weight:bold">{s['success_rate']}%</td>
          <td>{s['min_ms']}</td>
          <td>{s['mean_ms']}</td>
          <td>{s['median_ms']}</td>
          <td>{s['p95_ms']}</td>
          <td>{s['p99_ms']}</td>
          <td>{s['max_ms']}</td>
          <td>{'✅' if s['success_rate'] >= 95 else '❌'}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>CODTECH Task-4 – Load Test Report</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', sans-serif; background: #0f1117; color: #e2e8f0; padding: 2rem; }}
    h1 {{ color: #f97316; margin-bottom: 0.25rem; font-size: 1.8rem; }}
    .subtitle {{ color: #94a3b8; margin-bottom: 2rem; font-size: 0.9rem; }}
    .meta {{ display: flex; gap: 2rem; margin-bottom: 2rem; }}
    .card {{ background: #1e2130; border-radius: 10px; padding: 1.25rem 1.5rem;
             border-left: 4px solid #f97316; }}
    .card h3 {{ color: #f97316; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; }}
    .card p  {{ font-size: 1.5rem; font-weight: bold; color: #fff; margin-top: 0.25rem; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 1.5rem;
             background: #1e2130; border-radius: 10px; overflow: hidden; }}
    th {{ background: #f97316; color: #fff; padding: 0.75rem 1rem; text-align: left;
          font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; }}
    td {{ padding: 0.6rem 1rem; border-bottom: 1px solid #2d3148; font-size: 0.88rem; }}
    tr:hover td {{ background: #252840; }}
    .profile-header td {{ background: #252840; color: #f97316; font-weight: bold;
                          font-size: 0.95rem; padding: 0.75rem 1rem; }}
    .thresholds {{ margin-top: 2rem; background: #1e2130; border-radius: 10px; padding: 1.5rem; }}
    .thresholds h2 {{ color: #f97316; margin-bottom: 1rem; }}
    .threshold-row {{ display: flex; justify-content: space-between; padding: 0.5rem 0;
                      border-bottom: 1px solid #2d3148; font-size: 0.88rem; }}
    footer {{ margin-top: 2rem; color: #475569; font-size: 0.8rem; text-align: center; }}
  </style>
</head>
<body>
  <h1>CODTECH Internship – Task 4</h1>
  <p class="subtitle">Load Testing Report &nbsp;|&nbsp; Generated: {now}</p>

  <div class="meta">
    <div class="card"><h3>Target</h3><p style="font-size:1rem">{BASE_URL}</p></div>
    <div class="card"><h3>Profiles Run</h3><p>{len(all_profiles)}</p></div>
    <div class="card"><h3>Tool</h3><p style="font-size:1rem">Python Threading</p></div>
  </div>

  <table>
    <thead>
      <tr>
        <th>Endpoint</th>
        <th>Requests</th>
        <th>Success %</th>
        <th>Min (ms)</th>
        <th>Mean (ms)</th>
        <th>Median (ms)</th>
        <th>P95 (ms)</th>
        <th>P99 (ms)</th>
        <th>Max (ms)</th>
        <th>SLA</th>
      </tr>
    </thead>
    <tbody>
      {rows}
    </tbody>
  </table>

  <div class="thresholds">
    <h2>Performance Thresholds (SLA)</h2>
    <div class="threshold-row"><span>P99 Response Time</span><span>&lt; 5,000 ms</span></div>
    <div class="threshold-row"><span>P95 Response Time</span><span>&lt; 3,000 ms</span></div>
    <div class="threshold-row"><span>Mean Response Time</span><span>&lt; 1,500 ms</span></div>
    <div class="threshold-row"><span>Success Rate</span><span>≥ 95%</span></div>
  </div>

  <footer>CODTECH IT Solutions Internship – Software Testing – Task 4</footer>
</body>
</html>"""

    with open("load_test_report.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("\n📊 HTML report saved to load_test_report.html")


# ─────────────────────────────────────────────
#  Main – Run All Load Profiles
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 CODTECH Task-4: Load Testing")
    print(f"   Target: {BASE_URL}\n")

    all_profiles = []

    # ── Profile 1: Ramp-Up ──────────────────
    reset_metrics()
    run_profile("Ramp-Up Test", users=10, duration_sec=60, ramp_sec=30)
    all_profiles.append({"profile": "Ramp-Up Test (10 users, 60s, 30s ramp)", "summary": snapshot_metrics()})

    # ── Profile 2: Steady State ─────────────
    reset_metrics()
    run_profile("Steady-State Test", users=15, duration_sec=90, ramp_sec=15)
    all_profiles.append({"profile": "Steady-State Test (15 users, 90s)", "summary": snapshot_metrics()})

    # ── Profile 3: Spike ────────────────────
    reset_metrics()
    run_profile("Spike Test", users=40, duration_sec=30, ramp_sec=0)
    all_profiles.append({"profile": "Spike Test (40 users, instant)", "summary": snapshot_metrics()})

    # ── Profile 4: Soak ─────────────────────
    reset_metrics()
    run_profile("Soak Test", users=8, duration_sec=120, ramp_sec=20)
    all_profiles.append({"profile": "Soak Test (8 users, 120s)", "summary": snapshot_metrics()})

    generate_html_report(all_profiles)
    print("\n✅ All load test profiles completed.")
