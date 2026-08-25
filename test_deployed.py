#!/usr/bin/env python3
"""
Test deployed bot endpoints.
"""

import requests
import json
import sys

# Your deployed URL
BOT_URL = "https://buildwatch-a3fsecdtbvhbeufv.centralindia-01.azurewebsites.net"

def test_endpoint(name, method, path, data=None, timeout=10):
    """Test a single endpoint."""
    url = f"{BOT_URL}{path}"
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"URL: {url}")
    print(f"Method: {method}")
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=timeout)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=timeout)
        else:
            print(f"❌ Unknown method: {method}")
            return False
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"Response: {json.dumps(result, indent=2)[:500]}")
                print(f"✅ PASS - {name}")
                return True
            except:
                print(f"Response: {response.text[:500]}")
                print(f"✅ PASS - {name}")
                return True
        else:
            print(f"Response: {response.text[:500]}")
            print(f"❌ FAIL - {name}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ TIMEOUT - {name}")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"❌ CONNECTION ERROR - {name}")
        print(f"   {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR - {name}")
        print(f"   {e}")
        return False

def main():
    """Run all endpoint tests."""
    print("="*60)
    print("Testing Deployed Vera Bot")
    print("="*60)
    print(f"URL: {BOT_URL}")
    print()
    
    results = []
    
    # Test 1: Healthz
    results.append(test_endpoint(
        "Health Check",
        "GET",
        "/v1/healthz",
        timeout=15
    ))
    
    # Test 2: Metadata
    results.append(test_endpoint(
        "Metadata",
        "GET",
        "/v1/metadata",
        timeout=15
    ))
    
    # Test 3: Context Push
    category_data = {
        "scope": "category",
        "context_id": "test_category",
        "version": 1,
        "payload": {
            "slug": "test",
            "voice": {"tone": "professional"},
            "offer_catalog": [],
            "peer_stats": {},
            "digest": [],
            "patient_content_library": [],
            "seasonal_beats": [],
            "trend_signals": []
        },
        "delivered_at": "2026-04-29T12:00:00Z"
    }
    results.append(test_endpoint(
        "Context Push",
        "POST",
        "/v1/context",
        data=category_data,
        timeout=15
    ))
    
    # Test 4: Tick
    tick_data = {
        "now": "2026-04-29T12:05:00Z",
        "available_triggers": []
    }
    results.append(test_endpoint(
        "Tick",
        "POST",
        "/v1/tick",
        data=tick_data,
        timeout=30
    ))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    test_names = ["Health Check", "Metadata", "Context Push", "Tick"]
    for name, passed in zip(test_names, results):
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
    
    passed_count = sum(results)
    total = len(results)
    
    print(f"\nPassed: {passed_count}/{total}")
    
    if passed_count == total:
        print("\n🎉 All tests passed! Bot is ready for submission!")
        print(f"\nSubmit this URL: {BOT_URL}")
        return 0
    else:
        print("\n⚠️ Some tests failed. Check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
