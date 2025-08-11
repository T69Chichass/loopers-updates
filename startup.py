#!/usr/bin/env python3
"""
LLM Query System - Startup Script
This script automatically configures API keys and starts the main application
"""

import os
import sys
import subprocess
import time
import shutil
import secrets
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'fastapi', 'uvicorn', 'pydantic', 'google-generativeai', 
        'langchain', 'faiss-cpu', 'sentence-transformers', 'PyPDF2'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("📦 Installing missing packages...")
        
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
            print("✅ Dependencies installed successfully")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies. Please run: pip install -r requirements.txt")
            return False
    
    print("✅ All dependencies are installed")
    return True

def setup_api_keys():
    """Set up API keys configuration"""
    print("\n🔑 Setting up API keys...")
    
    api_keys_path = Path("config/api_keys.py")
    template_path = Path("config/api_keys_template.py")
    
    # Check if api_keys.py exists and has valid keys
    if api_keys_path.exists():
        try:
            with open(api_keys_path, 'r') as f:
                content = f.read()
            
            # Check if keys are properly configured
            if "your-gemini-api-key-here" not in content and "your-api-token-here" not in content:
                print("✅ API keys are already configured")
                return True
        except Exception:
            pass
    
    # Create config directory if it doesn't exist
    api_keys_path.parent.mkdir(exist_ok=True)
    
    # Copy template if it doesn't exist
    if not api_keys_path.exists():
        if template_path.exists():
            shutil.copy(template_path, api_keys_path)
            print(f"✅ Created {api_keys_path} from template")
        else:
            print(f"❌ Template file {template_path} not found!")
            return False
    
    # Get Gemini API Key
    print("\n🔑 Gemini 1.5 Pro API Key Setup:")
    print("1. Go to: https://makersuite.google.com/app/apikey")
    print("2. Create a new API key")
    print("3. Copy the key below")
    print("Note: This system uses Gemini 1.5 Pro for advanced document analysis")
    
    gemini_key = input("Enter your Gemini API Key (or press Enter to skip): ").strip()
    
    if not gemini_key:
        print("⚠️  No Gemini API key provided. LLM features will be limited.")
        gemini_key = "your-gemini-api-key-here"
    
    # Generate API Token
    print("\n🔐 API Token Setup:")
    response = input("Generate a new API token? (Y/n): ").lower()
    
    if response != 'n':
        api_token = secrets.token_hex(32)
        print(f"✅ Generated new API token: {api_token}")
    else:
        api_token = input("Enter your API token (or press Enter to generate): ").strip()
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
        
        print(f"\n✅ Successfully configured API keys")
        print(f"🔑 Gemini API Key: {gemini_key[:10]}...")
        print(f"🔐 API Token: {api_token[:10]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error configuring API keys: {str(e)}")
        return False

def test_configuration():
    """Test the current configuration"""
    print("\n🧪 Testing configuration...")
    
    try:
        from config.settings import Settings
        settings = Settings()
        
        print(f"✅ API Token: {settings.api_token[:10]}...")
        
        if settings.gemini_api_key and settings.gemini_api_key != "your-gemini-api-key-here":
            print(f"✅ Gemini API Key: {settings.gemini_api_key[:10]}...")
            return True
        else:
            print("⚠️  Gemini API Key not configured - LLM features will be limited")
            return True
            
    except Exception as e:
        print(f"❌ Configuration test failed: {str(e)}")
        return False

def start_server():
    """Start the FastAPI server"""
    print("\n🚀 Starting LLM Query System...")
    
    # Check if main.py exists
    if not Path("main.py").exists():
        print("❌ main.py not found!")
        return False
    
    try:
        # Start the server
        print("🌐 Server starting on http://localhost:8000")
        print("📖 API Documentation: http://localhost:8000/docs")
        print("🔍 Health Check: http://localhost:8000/health")
        print("\n⏹️  Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Start the server using subprocess
        process = subprocess.Popen([sys.executable, "main.py"])
        
        # Wait for the process to complete
        process.wait()
        
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
        if 'process' in locals():
            process.terminate()
        return True
    except Exception as e:
        print(f"❌ Error starting server: {str(e)}")
        return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating necessary directories...")
    
    directories = [
        "temp",
        "models", 
        "embeddings",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✅ Directories created")

def main():
    """Main startup function"""
    print("🚀 LLM-Powered Intelligent Query–Retrieval System")
    print("=" * 60)
    
    # Step 1: Check dependencies
    if not check_dependencies():
        return
    
    # Step 2: Create directories
    create_directories()
    
    # Step 3: Setup API keys
    if not setup_api_keys():
        print("❌ Failed to setup API keys")
        return
    
    # Step 4: Test configuration
    if not test_configuration():
        print("❌ Configuration test failed")
        return
    
    # Step 5: Test Gemini 1.5 Pro (optional)
    print("\n🧪 Testing Gemini 1.5 Pro integration...")
    try:
        # Check if simple test file exists
        if Path("test_gemini_simple.py").exists():
            from test_gemini_simple import test_gemini_simple
            success = test_gemini_simple()
            if success:
                print("✅ Gemini 1.5 Pro test passed!")
            else:
                print("⚠️  Gemini 1.5 Pro test failed - continuing anyway")
        else:
            print("⚠️  Test file not found - skipping Gemini test")
    except Exception as e:
        print(f"⚠️  Could not test Gemini 1.5 Pro: {str(e)}")
        print("   Continuing with server startup...")
    
    # Step 6: Start server
    start_server()

if __name__ == "__main__":
    main()
