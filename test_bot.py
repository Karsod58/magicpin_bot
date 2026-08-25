#!/usr/bin/env python3
"""
Quick bot validation script.
Tests basic endpoint functionality before running the judge.
"""

import json
import requests
import sys
from pathlib import Path

BOT_URL = "http://localhost:8080"

def test_healthz():
    """Test health endpoint."""
    print("Testing /v1/healthz...")
    resp = requests.get(f"{BOT_URL}/v1/healthz", timeout=5)
    if resp.status_code == 200:
        data = resp.json()
        print(f"  ✓ Status: {data['status']}")
        print(f"  ✓ Uptime: {data['uptime_seconds']}s")
        print(f"  ✓ Contexts: {data['contexts_loaded']}")
        return True
    else:
        print(f"  ✗ Failed with status {resp.status_code}")
        return False

def test_metadata():
    """Test metadata endpoint."""
    print("\nTesting /v1/metadata...")
    resp = requests.get(f"{BOT_URL}/v1/metadata", timeout=5)
    if resp.status_code == 200:
        data = resp.json()
        print(f"  ✓ Team: {data['team_name']}")
        print(f"  ✓ Model: {data['model']}")
        print(f"  ✓ Version: {data['version']}")
        return True
    else:
        print(f"  ✗ Failed with status {resp.status_code}")
        return False

def test_context_push():
    """Test context push."""
    print("\nTesting /v1/context...")
    
    # Load a category
    cat_file = Path("dataset/categories/dentists.json")
    if not cat_file.exists():
        print(f"  ⚠ {cat_file} not found. Skipping context test.")
        return True
    
    with open(cat_file) as f:
        cat_data = json.load(f)
    
    payload = {
        "scope": "category",
        "context_id": "dentists",
        "version": 1,
        "payload": cat_data,
        "delivered_at": "2026-04-29T10:00:00Z"
    }
    
    resp = requests.post(f"{BOT_URL}/v1/context", json=payload, timeout=10)
    if resp.status_code == 200:
        data = resp.json()
        if data.get("accepted"):
            print(f"  ✓ Context accepted: {data.get('ack_id')}")
            return True
        else:
            print(f"  ✗ Context rejected: {data}")
            return False
    else:
        print(f"  ✗ Failed with status {resp.status_code}: {resp.text}")
        return False

def test_tick():
    """Test tick endpoint."""
    print("\nTesting /v1/tick...")
    
    payload = {
        "now": "2026-04-29T10:05:00Z",
        "available_triggers": []
    }
    
    resp = requests.post(f"{BOT_URL}/v1/tick", json=payload, timeout=15)
    if resp.status_code == 200:
        data = resp.json()
        print(f"  ✓ Tick returned {len(data.get('actions', []))} actions")
        return True
    else:
        print(f"  ✗ Failed with status {resp.status_code}: {resp.text}")
        return False

def main():
    """Run all tests."""
    print("=" * 60)
    print("Bot Validation Tests")
    print("=" * 60)
    print(f"Testing bot at: {BOT_URL}\n")
    
    tests = [
        ("Health Check", test_healthz),
        ("Metadata", test_metadata),
        ("Context Push", test_context_push),
        ("Tick", test_tick),
    ]
    
    results = []
    for name, test_fn in tests:
        try:
            passed = test_fn()
            results.append((name, passed))
        except requests.exceptions.ConnectionError:
            print(f"  ✗ Connection failed. Is the bot running at {BOT_URL}?")
            results.append((name, False))
        except Exception as e:
            print(f"  ✗ Error: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {name}")
    
    total = len(results)
    passed_count = sum(1 for _, p in results if p)
    print(f"\nPassed: {passed_count}/{total}")
    
    if passed_count == total:
        print("\n🎉 All tests passed! Ready for judge_simulator.py")
        return 0
    else:
        print("\n⚠ Some tests failed. Fix issues before running judge.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
