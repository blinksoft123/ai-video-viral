#!/usr/bin/env python3
"""
Secure Configuration Manager

Handles secure storage and retrieval of API keys and system settings.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class SecureConfigManager:
    """Configuration manager for API keys and settings"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        self.config_file = self.config_dir / "config.json"
        self.secure_file = self.config_dir / ".secure_keys.json"
    
    def save_api_keys(self, api_keys: Dict[str, Any]) -> bool:
        """Save API keys securely"""
        try:
            # Filter out empty keys
            filtered_keys = {}
            for service, key_data in api_keys.items():
                if isinstance(key_data, dict):
                    # YouTube OAuth credentials
                    if any(v.strip() for v in key_data.values() if isinstance(v, str)):
                        filtered_keys[service] = key_data
                elif isinstance(key_data, str) and key_data.strip():
                    filtered_keys[service] = key_data
            
            # Save to JSON file
            with open(self.secure_file, 'w') as f:
                json.dump(filtered_keys, f, indent=2)
            
            # Set restrictive permissions (Unix systems only)
            try:
                os.chmod(self.secure_file, 0o600)
            except:
                pass  # Windows doesn't support chmod
            
            logger.info(f"Saved {len(filtered_keys)} API key configurations")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save API keys: {e}")
            return False
    
    def load_api_keys(self) -> Dict[str, Any]:
        """Load API keys securely"""
        try:
            if not self.secure_file.exists():
                return {}
            
            with open(self.secure_file, 'r') as f:
                return json.load(f)
            
        except Exception as e:
            logger.error(f"Failed to load API keys: {e}")
            return {}
    
    def save_settings(self, settings: Dict[str, Any]) -> bool:
        """Save general settings (non-sensitive)"""
        try:
            # Load existing config
            config = self.load_config()
            
            # Update settings
            config['settings'] = settings
            
            # Save config
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            return False
    
    def load_config(self) -> Dict[str, Any]:
        """Load complete configuration"""
        try:
            # Load non-sensitive config
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            else:
                config = self._get_default_config()
            
            # Load and merge API keys
            api_keys = self.load_api_keys()
            if api_keys:
                config['api_keys'] = api_keys
            
            return config
            
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "api_keys": {},
            "settings": {
                "output_directory": "output",
                "max_concurrent_requests": 3,
                "video_quality": "1080p",
                "default_language": "en"
            },
            "templates": {
                "business_tips": {
                    "title": "Business Success Tips",
                    "description": "Share actionable business advice and success strategies",
                    "hashtags": ["#BusinessTips", "#Entrepreneur", "#Success", "#BusinessAdvice"],
                    "viral_hooks": [
                        "This business mistake costs millions...",
                        "The secret successful entrepreneurs don't want you to know...",
                        "I wish I knew this before starting my business..."
                    ]
                },
                "life_hacks": {
                    "title": "Life Hacks That Actually Work",
                    "description": "Amazing life hacks that will change your daily routine",
                    "hashtags": ["#LifeHacks", "#Productivity", "#Tips", "#DIY"],
                    "viral_hooks": [
                        "This hack will save you hours every day...",
                        "I can't believe this actually works...",
                        "Why didn't anyone tell me this sooner..."
                    ]
                },
                "tech_reviews": {
                    "title": "Honest Tech Reviews",
                    "description": "No-BS reviews of the latest tech products",
                    "hashtags": ["#TechReview", "#Technology", "#Gadgets", "#Review"],
                    "viral_hooks": [
                        "This product changed everything...",
                        "Don't buy this until you watch this...",
                        "The truth about [product name]..."
                    ]
                }
            }
        }
    
    def get_api_key(self, service: str) -> Optional[str]:
        """Get specific API key"""
        api_keys = self.load_api_keys()
        return api_keys.get(service)
    
    def has_api_key(self, service: str) -> bool:
        """Check if API key exists for service"""
        api_key = self.get_api_key(service)
        if isinstance(api_key, dict):
            # YouTube OAuth - check if both client_id and client_secret exist
            return bool(api_key.get('client_id', '').strip() and api_key.get('client_secret', '').strip())
        return bool(api_key and api_key.strip())
    
    def delete_api_key(self, service: str) -> bool:
        """Delete specific API key"""
        try:
            api_keys = self.load_api_keys()
            if service in api_keys:
                del api_keys[service]
                return self.save_api_keys(api_keys)
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete API key for {service}: {e}")
            return False
    
    def get_status_summary(self) -> Dict[str, bool]:
        """Get status summary of all API keys"""
        return {
            'openai': self.has_api_key('openai'),
            'elevenlabs': self.has_api_key('elevenlabs'),
            'synthesia': self.has_api_key('synthesia'),
            'dalle': self.has_api_key('openai'),  # DALL-E uses OpenAI key
            'youtube': self.has_api_key('youtube'),
        }


# Global config manager instance
config_manager = SecureConfigManager()