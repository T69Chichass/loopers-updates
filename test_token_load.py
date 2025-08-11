#!/usr/bin/env python3
"""
Test token loading
"""

import sys
import os

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
print(f"Current directory: {current_dir}")
print(f"Python path: {sys.path[:3]}")

try:
    from config.api_keys import API_TOKEN
    print(f"API_TOKEN from api_keys.py: {API_TOKEN}")
except ImportError as e:
    print(f"Error importing from api_keys.py: {e}")

try:
    from config.settings import Settings
    settings = Settings()
    print(f"API_TOKEN from settings: {settings.api_token}")
except Exception as e:
    print(f"Error importing from settings: {e}")

# Test the exact token you're using
your_token = "66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
print(f"Your token: {your_token}")

# Check if they match
try:
    if settings.api_token == your_token:
        print("✅ Tokens match!")
    else:
        print("❌ Tokens don't match!")
        print(f"Expected: {your_token}")
        print(f"Got: {settings.api_token}")
except:
    print("❌ Could not compare tokens")
