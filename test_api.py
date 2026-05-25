import requests
import json

try:
    # Test backend API
    url = "http://127.0.0.1:8000/api/v1/monitoring/system/heartbeat"
    print(f"Testing {url}...")
    response = requests.get(url, timeout=10)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    # Test another endpoint
    url2 = "http://127.0.0.1:8000/api/v1/announcements/list"
    print(f"\nTesting {url2}...")
    response2 = requests.get(url2, timeout=10)
    print(f"Status: {response2.status_code}")
    print(f"Response: {json.dumps(response2.json(), indent=2, ensure_ascii=False)}")
    
except Exception as e:
    print(f"Error: {str(e)}")
    import traceback
    traceback.print_exc()
