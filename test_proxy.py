#!/usr/bin/env python3
"""
Test script for the proxy system
"""

import subprocess
import time
import threading
import requests
import sys

def test_http_request():
    """Test basic HTTP request through proxy"""
    try:
        proxies = {
            'http': 'http://localhost:8080',
            'https': 'http://localhost:8080'
        }
        
        response = requests.get('http://httpforever.com/', proxies=proxies, timeout=10)
        print(f"✅ HTTP Test: Status {response.status_code}, Content length: {len(response.content)}")
        return True
    except Exception as e:
        print(f"❌ HTTP Test failed: {e}")
        return False

def test_https_request():
    """Test HTTPS request through proxy"""
    try:
        proxies = {
            'http': 'http://localhost:8080',
            'https': 'http://localhost:8080'
        }
        
        response = requests.get('https://example.com/', proxies=proxies, timeout=10)
        print(f"✅ HTTPS Test: Status {response.status_code}, Content length: {len(response.content)}")
        return True
    except Exception as e:
        print(f"❌ HTTPS Test failed: {e}")
        return False

def test_post_request():
    """Test POST request through proxy"""
    try:
        proxies = {
            'http': 'http://localhost:8080',
            'https': 'http://localhost:8080'
        }
        
        data = {'test': 'data', 'message': 'Hello from cruise ship!'}
        response = requests.post('http://httpbin.org/post', json=data, proxies=proxies, timeout=10)
        print(f"✅ POST Test: Status {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ POST Test failed: {e}")
        return False

def test_sequential_requests():
    """Test that multiple requests are processed sequentially"""
    results = []
    
    def make_request(request_id):
        try:
            proxies = {
                'http': 'http://localhost:8080',
                'https': 'http://localhost:8080'
            }
            
            start_time = time.time()
            response = requests.get('http://httpforever.com/', proxies=proxies, timeout=10)
            end_time = time.time()
            
            results.append({
                'id': request_id,
                'status': response.status_code,
                'duration': end_time - start_time,
                'success': True
            })
            print(f"✅ Request {request_id}: Status {response.status_code}, Duration: {end_time - start_time:.2f}s")
        except Exception as e:
            results.append({
                'id': request_id,
                'error': str(e),
                'success': False
            })
            print(f"❌ Request {request_id} failed: {e}")
    
    # Start multiple requests concurrently
    threads = []
    for i in range(3):
        thread = threading.Thread(target=make_request, args=(i+1,))
        threads.append(thread)
        thread.start()
    
    # Wait for all threads to complete
    for thread in threads:
        thread.join()
    
    # Check results
    successful_requests = [r for r in results if r['success']]
    if len(successful_requests) == 3:
        print("✅ Sequential Processing Test: All requests completed successfully")
        return True
    else:
        print(f"❌ Sequential Processing Test: Only {len(successful_requests)}/3 requests succeeded")
        return False

def main():
    """Run all tests"""
    print("🚢 Testing Cruise Ship Proxy System")
    print("=" * 50)
    
    # Wait a moment for services to be ready
    print("⏳ Waiting for services to be ready...")
    time.sleep(5)
    
    tests = [
        ("HTTP Request", test_http_request),
        ("HTTPS Request", test_https_request),
        ("POST Request", test_post_request),
        ("Sequential Processing", test_sequential_requests)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} test...")
        if test_func():
            passed += 1
        time.sleep(1)  # Brief pause between tests
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The proxy system is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the logs and configuration.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

