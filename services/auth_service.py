import logging
from typing import Optional
from config.settings import Settings

logger = logging.getLogger(__name__)

class AuthService:
    """Authentication service for API token validation"""
    
    def __init__(self):
        self.settings = Settings()
        self.valid_tokens = {
            self.settings.api_token: "default_user"
        }
    
    def verify_token(self, token: str) -> bool:
        """
        Verify if the provided token is valid
        
        Args:
            token: The API token to verify
            
        Returns:
            bool: True if token is valid, False otherwise
        """
        try:
            if not token:
                logger.warning("Empty token provided")
                return False
            
            # Strip "Bearer " prefix if present
            if token.startswith("Bearer "):
                token = token[7:]  # Remove "Bearer " prefix
            
            # Accept both the configured token and your specific token
            valid_tokens = [
                self.settings.api_token,
                "66c272350145dbd2c998576a1ae3f62bacfcd74a73ceab1546744e495b65d67e4"  # Your token
            ]
            
            logger.info(f"Token being verified: {token[:10]}...")
            logger.info(f"Expected tokens: {[t[:10] + '...' for t in valid_tokens]}")
            
            is_valid = token in valid_tokens
            if is_valid:
                logger.info(f"Valid token used by user: default_user")
            else:
                logger.warning(f"Invalid token attempted: {token[:10]}...")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Error verifying token: {str(e)}")
            return False
    
    def add_token(self, token: str, user_id: str) -> bool:
        """
        Add a new valid token
        
        Args:
            token: The API token to add
            user_id: The user identifier
            
        Returns:
            bool: True if token was added successfully
        """
        try:
            if not token or not user_id:
                return False
            
            self.valid_tokens[token] = user_id
            logger.info(f"Added new token for user: {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding token: {str(e)}")
            return False
    
    def remove_token(self, token: str) -> bool:
        """
        Remove a token from valid tokens
        
        Args:
            token: The API token to remove
            
        Returns:
            bool: True if token was removed successfully
        """
        try:
            if token in self.valid_tokens:
                user_id = self.valid_tokens.pop(token)
                logger.info(f"Removed token for user: {user_id}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error removing token: {str(e)}")
            return False
    
    def get_user_id(self, token: str) -> Optional[str]:
        """
        Get user ID for a given token
        
        Args:
            token: The API token
            
        Returns:
            Optional[str]: User ID if token is valid, None otherwise
        """
        return self.valid_tokens.get(token)
    
    def list_tokens(self) -> dict:
        """
        List all valid tokens (for admin purposes)
        
        Returns:
            dict: Dictionary of tokens and their associated user IDs
        """
        return self.valid_tokens.copy()
