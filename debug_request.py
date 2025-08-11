#!/usr/bin/env python3
"""
Debug script to test API request and identify validation issues
"""

import requests
import json

def test_api_request():
    """Test the API request with proper formatting"""
    
    # Test URL
    url = "http://localhost:8000/hackrx/run"
    
    # Headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer 66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
    }
    
    # Test request data
    request_data = {
        "documents": "https://hackrx.blob.core.windows.net/assets/hackrx_6/policies/ICIHLIP22012V012223.pdf?sv=2023-01-03&st=2025-07-30T06%3A46%3A49Z&se=2025-09-01T06%3A46%3A00Z&sr=c&sp=rl&sig=9szykRKdGYj0BVm1skP%2BX8N9%2FRENEn2k7MQPUp33jyQ%3D",
        "questions": [
            "What is the waiting period for pre-existing diseases?",
            "Are expenses for maternity and newborn baby covered, and if so, what are the limits?",
            "Summarize the 'Hospitalization Expenses' that are covered under this policy?",
            "Does this policy cover dental treatment? What are the conditions?",
            "What is the process for making a cashless claim at a network hospital?"
        ]
    }
    
    print("🧪 Testing API Request")
    print("=" * 50)
    print(f"URL: {url}")
    print(f"Headers: {headers}")
    print(f"Request Data: {json.dumps(request_data, indent=2)}")
    
    try:
        # First, test if server is running
        health_response = requests.get("http://localhost:8000/health")
        print(f"\n✅ Health Check Status: {health_response.status_code}")
        print(f"Health Response: {health_response.json()}")
        
        # Test the main request
        print(f"\n🚀 Sending main request...")
        response = requests.post(url, headers=headers, json=request_data)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 422:
            print(f"❌ Validation Error Details:")
            error_details = response.json()
            print(json.dumps(error_details, indent=2))
        elif response.status_code == 200:
            print(f"✅ Success! Response:")
            result = response.json()
            print(json.dumps(result, indent=2))
        else:
            print(f"❌ Error Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Server is not running")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_api_request()
