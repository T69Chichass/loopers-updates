#!/usr/bin/env python3
"""
Check what token the server is using
"""

from config.settings import Settings
from services.auth_service import AuthService

def check_token():
    """Check the current token configuration"""
    
    print("🔍 Checking Token Configuration")
    print("=" * 40)
    
    # Check settings
    settings = Settings()
    print(f"Settings API Token: {settings.api_token}")
    print(f"Settings API Token (first 10 chars): {settings.api_token[:10]}...")
    
    # Check auth service
    auth_service = AuthService()
    print(f"Auth Service Token: {auth_service.settings.api_token}")
    print(f"Auth Service Token (first 10 chars): {auth_service.settings.api_token[:10]}...")
    
    # Test token verification
    test_token = "66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"
    print(f"\nTest Token: {test_token[:10]}...")
    
    is_valid = auth_service.verify_token(test_token)
    print(f"Token Valid: {is_valid}")
    
    # Test with Bearer prefix
    bearer_token = f"Bearer {test_token}"
    is_valid_bearer = auth_service.verify_token(bearer_token)
    print(f"Bearer Token Valid: {is_valid_bearer}")

if __name__ == "__main__":
    check_token()
