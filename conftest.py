import json
import sys
import time


_results = {}
_session_start = None


def pytest_sessionstart(session):
    global _session_start
    _results.clear()
    _session_start = time.perf_counter()


def pytest_runtest_logreport(report):
    if report.when == 'call' or (report.when == 'setup' and report.failed):
        name = report.nodeid.split('::')[-1]
        duration_ms = max(1, int(round(report.duration * 1000)))
        if report.passed:
            _results[name] = {
                'Status': 'passed',
                'Execution time': f'{duration_ms}ms',
            }
        elif report.failed:
            err_msg = str(report.longrepr).splitlines()[-1] if report.longrepr else 'Test failed'
            _results[name] = {
                'Status': 'failed',
                'Execution time': f'{duration_ms}ms',
                'Error': err_msg,
            }


def pytest_sessionfinish(session, exitstatus):
    total_ms = max(1, int(round((time.perf_counter() - _session_start) * 1000)))
    passed = sum(1 for v in _results.values() if v['Status'] == 'passed')
    failed = sum(1 for v in _results.values() if v['Status'] == 'failed')
    payload = dict(_results)
    payload['Passed'] = passed
    payload['Failed'] = failed
    payload['Total bugs'] = passed + failed
    payload['Total Execution time'] = f'{total_ms}ms'
    sys.stdout.write(json.dumps(payload, indent=2) + '\n')
    sys.stdout.flush()
