#!/usr/bin/env python3
"""
Simple Gemini Pro Test Script
"""

import asyncio
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

def test_gemini_simple():
    """Simple test for Gemini 1.5 Pro"""
    print("🧪 Simple Gemini 1.5 Pro Test")
    print("=" * 40)
    
    try:
        # Test 1: Check settings
        print("1. Testing settings...")
        from config.settings import Settings
        settings = Settings()
        
        print(f"   ✅ Model: {settings.gemini_model}")
        print(f"   ✅ Temperature: {settings.gemini_temperature}")
        print(f"   ✅ Max Tokens: {settings.gemini_max_tokens}")
        
        # Test 2: Check API key
        print("\n2. Testing API key...")
        if not settings.gemini_api_key or settings.gemini_api_key == "your-gemini-api-key-here":
            print("   ❌ Gemini API key not configured")
            return False
        
        print(f"   ✅ API Key: {settings.gemini_api_key[:10]}...")
        
        # Test 3: Test basic Gemini import
        print("\n3. Testing Gemini imports...")
        try:
            import google.generativeai as genai
            from langchain_google_genai import ChatGoogleGenerativeAI
            print("   ✅ Gemini libraries imported successfully")
        except ImportError as e:
            print(f"   ❌ Import error: {e}")
            return False
        
        # Test 4: Test Gemini configuration
        print("\n4. Testing Gemini configuration...")
        try:
            genai.configure(api_key=settings.gemini_api_key)
            model = genai.GenerativeModel(settings.gemini_model)
            print("   ✅ Gemini model configured successfully")
        except Exception as e:
            print(f"   ❌ Configuration error: {e}")
            return False
        
        # Test 5: Test simple generation
        print("\n5. Testing simple generation...")
        try:
            response = model.generate_content("Hello! Please respond with 'Gemini Pro is working!'")
            if response.text:
                print(f"   ✅ Response: {response.text}")
                return True
            else:
                print("   ❌ No response generated")
                return False
        except Exception as e:
            print(f"   ❌ Generation error: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_gemini_simple()
    if success:
        print("\n🎉 Gemini 1.5 Pro test passed!")
    else:
        print("\n❌ Gemini 1.5 Pro test failed!")
        sys.exit(1)
