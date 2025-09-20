#!/usr/bin/env python3
"""
Simple test to verify the proxy system works
"""

import subprocess
import time
import sys
import os

def test_with_requests():
    """Test using Python requests library"""
    try:
        import requests
        
        proxies = {
            'http': 'http://localhost:8080',
            'https': 'http://localhost:8080'
        }
        
        print("Testing HTTP request...")
        response = requests.get('http://httpforever.com/', proxies=proxies, timeout=10)
        print(f"✅ HTTP Test: Status {response.status_code}")
        print(f"Response length: {len(response.content)} bytes")
        return True
        
    except ImportError:
        print("❌ requests library not available")
        return False
    except Exception as e:
        print(f"❌ HTTP Test failed: {e}")
        return False

def test_with_urllib():
    """Test using urllib (built-in)"""
    try:
        import urllib.request
        import urllib.parse
        
        # Create proxy handler
        proxy_handler = urllib.request.ProxyHandler({
            'http': 'http://localhost:8080',
            'https': 'http://localhost:8080'
        })
        opener = urllib.request.build_opener(proxy_handler)
        
        print("Testing HTTP request with urllib...")
        response = opener.open('http://httpforever.com/', timeout=10)
        print(f"✅ HTTP Test: Status {response.status}")
        print(f"Response length: {len(response.read())} bytes")
        return True
        
    except Exception as e:
        print(f"❌ HTTP Test failed: {e}")
        return False

def main():
    print("🧪 Testing Cruise Ship Proxy System")
    print("=" * 40)
    
    # Test with requests if available
    if test_with_requests():
        print("✅ Proxy system is working correctly!")
        return 0
    
    # Fallback to urllib
    if test_with_urllib():
        print("✅ Proxy system is working correctly!")
        return 0
    
    print("❌ All tests failed")
    return 1

if __name__ == "__main__":
    sys.exit(main())

