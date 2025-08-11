#!/usr/bin/env python3
"""
API Keys Setup Script
This script helps you set up your API keys for the LLM Query System
"""

import os
import secrets
import shutil

def setup_api_keys():
    """Set up API keys configuration"""
    
    print("🚀 LLM Query System - API Keys Setup")
    print("=" * 50)
    
    # Check if api_keys.py already exists
    api_keys_path = "config/api_keys.py"
    template_path = "config/api_keys_template.py"
    
    if os.path.exists(api_keys_path):
        print(f"⚠️  {api_keys_path} already exists!")
        response = input("Do you want to overwrite it? (y/N): ").lower()
        if response != 'y':
            print("Setup cancelled.")
            return
    
    # Copy template if it doesn't exist
    if not os.path.exists(api_keys_path):
        if os.path.exists(template_path):
            shutil.copy(template_path, api_keys_path)
            print(f"✅ Created {api_keys_path} from template")
        else:
            print(f"❌ Template file {template_path} not found!")
            return
    
    # Get Gemini API Key
    print("\n🔑 Gemini API Key Setup:")
    print("1. Go to: https://makersuite.google.com/app/apikey")
    print("2. Create a new API key")
    print("3. Copy the key below")
    
    gemini_key = input("Enter your Gemini API Key: ").strip()
    
    if not gemini_key:
        print("⚠️  No Gemini API key provided. LLM features will be limited.")
        gemini_key = "your-gemini-api-key-here"
    
    # Generate or get API Token
    print("\n🔐 API Token Setup:")
    response = input("Generate a new API token? (Y/n): ").lower()
    
    if response != 'n':
        api_token = secrets.token_hex(32)
        print(f"✅ Generated new API token: {api_token}")
    else:
        api_token = input("Enter your API token: ").strip()
        if not api_token:
            api_token = secrets.token_hex(32)
            print(f"✅ Generated new API token: {api_token}")
    
    # Update the api_keys.py file
    try:
        with open(api_keys_path, 'r') as f:
            content = f.read()
        
        # Replace placeholders
        content = content.replace("your-gemini-api-key-here", gemini_key)
        content = content.replace("your-api-token-here", api_token)
        
        with open(api_keys_path, 'w') as f:
            f.write(content)
        
        print(f"\n✅ Successfully updated {api_keys_path}")
        print(f"🔑 Gemini API Key: {gemini_key[:10]}...")
        print(f"🔐 API Token: {api_token[:10]}...")
        
        print("\n📝 Next Steps:")
        print("1. Restart your server: python main.py")
        print("2. Test the API with your new token")
        print("3. Keep your API keys secure and never commit them to version control")
        
    except Exception as e:
        print(f"❌ Error updating {api_keys_path}: {str(e)}")

def test_configuration():
    """Test the current configuration"""
    print("\n🧪 Testing Configuration...")
    
    try:
        from config.settings import Settings
        settings = Settings()
        
        print(f"✅ API Token: {settings.api_token[:10]}...")
        
        if settings.gemini_api_key and settings.gemini_api_key != "your-gemini-api-key-here":
            print(f"✅ Gemini API Key: {settings.gemini_api_key[:10]}...")
        else:
            print("⚠️  Gemini API Key not configured")
            
    except Exception as e:
        print(f"❌ Configuration test failed: {str(e)}")

if __name__ == "__main__":
    setup_api_keys()
    test_configuration()
