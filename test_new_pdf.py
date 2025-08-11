#!/usr/bin/env python3
"""
Test script for the new PDF document with improved accuracy
"""

import requests
import json

def test_new_pdf():
    """Test the API with the new PDF document"""
    
    # Test URL
    url = "http://localhost:8000/hackrx/run"
    
    # Headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer 66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
    }
    
    # Test request data with the new PDF
    request_data = {
        "documents": "https://hackrx.blob.core.windows.net/assets/hackrx_6/policies/HDFHLIP23024V072223.pdf?sv=2023-01-03&st=2025-07-30T06%3A46%3A49Z&se=2025-09-01T06%3A46%3A00Z&sr=c&sp=rl&sig=9szykRKdGYj0BVm1skP%2BX8N9%2FRENEn2k7MQPUp33jyQ%3D",
        "questions": [
            "What is the waiting period for pre-existing diseases under this policy?",
            "Are maternity and newborn baby expenses covered? If yes, what are the applicable limits and conditions?",
            "Summarize the 'Hospitalization Expenses' covered under this policy, including inpatient, daycare, domiciliary, and ambulance benefits.",
            "Does the policy provide coverage for dental treatment? Under what conditions would such treatment be eligible?",
            "What are the steps and requirements for obtaining a cashless claim at a network hospital?"
        ]
    }
    
    print("🧪 Testing New PDF with Improved System")
    print("=" * 60)
    print(f"URL: {url}")
    print(f"Document: HDFHLIP23024V072223.pdf")
    print(f"Questions: {len(request_data['questions'])}")
    
    try:
        # First, test if server is running
        health_response = requests.get("http://localhost:8000/health")
        print(f"\n✅ Health Check Status: {health_response.status_code}")
        print(f"Health Response: {health_response.json()}")
        
        # Test the main request
        print(f"\n🚀 Sending request with improved system...")
        print("⏳ This may take a few minutes for the first request...")
        
        response = requests.post(url, headers=headers, json=request_data)
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ Success! Processing complete.")
            result = response.json()
            
            # Display results in a structured way
            print(f"\n📊 RESULTS SUMMARY:")
            print(f"Processing Time: {result.get('processing_time', 0):.2f} seconds")
            print(f"Document Sections: {result.get('document_metadata', {}).get('sections_extracted', 0)}")
            
            print(f"\n📋 DETAILED ANSWERS:")
            for i, result_item in enumerate(result.get('results', []), 1):
                print(f"\n{i}. {result_item['question']}")
                print(f"   Answer: {result_item['answer'][:200]}...")
                print(f"   Confidence: {result_item['confidence']:.2f}")
                print(f"   Sources: {len(result_item['source_sections'])} sections")
                print(f"   Processing Time: {result_item['processing_time']:.2f}s")
            
            # Save results to file
            with open('improved_results.json', 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Results saved to 'improved_results.json'")
            
        elif response.status_code == 422:
            print(f"❌ Validation Error Details:")
            error_details = response.json()
            print(json.dumps(error_details, indent=2))
        else:
            print(f"❌ Error Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Server is not running")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_new_pdf()
