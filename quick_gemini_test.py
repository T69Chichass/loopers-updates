#!/usr/bin/env python3
"""
Quick Gemini Test
Simple script to quickly verify if Gemini is working.
"""

import google.generativeai as genai
from config.api_keys import GEMINI_API_KEY

def quick_test():
    """Quick test to verify Gemini is working"""
    print("🔍 Quick Gemini Test")
    print("=" * 30)
    
    # Configure Gemini
    genai.configure(api_key=GEMINI_API_KEY)
    
    try:
        # Test model loading
        model = genai.GenerativeModel("gemini-1.5-flash")
        print("✅ Model loaded successfully")
        
        # Test simple generation
        response = model.generate_content("Say 'Hello from Gemini!' if you're working correctly.")
        print(f"✅ Response received: {response.text}")
        
        print("\n🎉 Gemini is working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    quick_test()
