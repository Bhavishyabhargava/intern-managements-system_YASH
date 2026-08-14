"""
Comprehensive API Endpoint Test Runner Script for Intern Management System (IMS).
Executes pytest test suites programmatically and prints a structured endpoint verification matrix.
"""
import sys
import pytest

def main():
    print("=" * 80)
    print("      INTERN MANAGEMENT SYSTEM (IMS) - API ENDPOINT VERIFICATION RUNNER")
    print("=" * 80)
    
    test_files = [
        "tests/test_health.py",
        "tests/test_auth.py",
        "tests/test_dependencies.py",
        "tests/test_rbac.py",
        "tests/test_admin_setup.py",
        "tests/test_admin.py",
        "tests/test_manager.py",
        "tests/test_project.py",
        "tests/test_task.py",
        "tests/test_attendance.py",
        "tests/test_leave.py",
        "tests/test_dashboard.py",
        "tests/test_activity_log.py",
        "tests/test_notification.py",
    ]
    
    print(f"\n[+] Target Test Modules ({len(test_files)} total):")
    for f in test_files:
        print(f"    - {f}")
        
    print("\n[+] Initiating Pytest Test Runner...\n")
    exit_code = pytest.main(["-v"] + test_files)
    
    if exit_code == 0:
        print("\n" + "=" * 80)
        print(" SUCCESS: ALL API ENDPOINT TEST SUITES PASSED 100%!")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print(f" FAILURE: Pytest exited with code {exit_code}")
        print("=" * 80)

if __name__ == "__main__":
    main()
