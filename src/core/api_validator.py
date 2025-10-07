#!/usr/bin/env python3
"""
API Key Validation Service

Tests API keys to ensure they are valid and functional.
"""

import asyncio
import logging
import json
from typing import Dict, Any, Tuple
import httpx

logger = logging.getLogger(__name__)

class APIValidator:
    """Validates API keys for different services"""
    
    def __init__(self):
        self.timeout = 10  # seconds
    
    async def validate_openai_key(self, api_key: str) -> Tuple[bool, str]:
        """Validate OpenAI API key"""
        try:
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    'https://api.openai.com/v1/models',
                    headers=headers
                )
                
                if response.status_code == 200:
                    return True, "OpenAI API key is valid"
                elif response.status_code == 401:
                    return False, "Invalid OpenAI API key"
                else:
                    return False, f"OpenAI API error: {response.status_code}"
                    
        except httpx.TimeoutException:
            return False, "OpenAI API request timeout"
        except Exception as e:
            logger.error(f"OpenAI validation error: {e}")
            return False, f"OpenAI validation failed: {str(e)}"
    
    async def validate_elevenlabs_key(self, api_key: str) -> Tuple[bool, str]:
        """Validate ElevenLabs API key"""
        try:
            headers = {
                'xi-api-key': api_key,
                'Content-Type': 'application/json'
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    'https://api.elevenlabs.io/v1/user',
                    headers=headers
                )
                
                if response.status_code == 200:
                    return True, "ElevenLabs API key is valid"
                elif response.status_code == 401:
                    return False, "Invalid ElevenLabs API key"
                else:
                    return False, f"ElevenLabs API error: {response.status_code}"
                    
        except httpx.TimeoutException:
            return False, "ElevenLabs API request timeout"
        except Exception as e:
            logger.error(f"ElevenLabs validation error: {e}")
            return False, f"ElevenLabs validation failed: {str(e)}"
    
    async def validate_synthesia_key(self, api_key: str) -> Tuple[bool, str]:
        """Validate Synthesia API key"""
        try:
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    'https://api.synthesia.io/v2/account',
                    headers=headers
                )
                
                if response.status_code == 200:
                    return True, "Synthesia API key is valid"
                elif response.status_code == 401:
                    return False, "Invalid Synthesia API key"
                else:
                    return False, f"Synthesia API error: {response.status_code}"
                    
        except httpx.TimeoutException:
            return False, "Synthesia API request timeout"
        except Exception as e:
            logger.error(f"Synthesia validation error: {e}")
            return False, f"Synthesia validation failed: {str(e)}"
    
    async def validate_youtube_credentials(self, client_id: str, client_secret: str) -> Tuple[bool, str]:
        """Validate YouTube OAuth credentials"""
        try:
            # For OAuth credentials, we can only validate the format
            # Actual validation requires the full OAuth flow
            
            if not client_id or not client_secret:
                return False, "Missing client ID or client secret"
            
            if not client_id.endswith('.apps.googleusercontent.com'):
                return False, "Invalid client ID format"
            
            if len(client_secret) < 24:  # Google client secrets are typically longer
                return False, "Client secret appears to be invalid"
            
            # Basic format validation passed
            return True, "YouTube OAuth credentials format is valid (full validation requires OAuth flow)"
            
        except Exception as e:
            logger.error(f"YouTube validation error: {e}")
            return False, f"YouTube validation failed: {str(e)}"
    
    async def validate_api_key(self, service: str, api_key: str) -> Dict[str, Any]:
        """Validate API key for any service"""
        try:
            if service == 'openai':
                valid, message = await self.validate_openai_key(api_key)
            elif service == 'elevenlabs':
                valid, message = await self.validate_elevenlabs_key(api_key)
            elif service == 'synthesia':
                valid, message = await self.validate_synthesia_key(api_key)
            elif service == 'youtube':
                # YouTube requires both client_id and client_secret
                try:
                    credentials = json.loads(api_key)
                    client_id = credentials.get('client_id', '')
                    client_secret = credentials.get('client_secret', '')
                    valid, message = await self.validate_youtube_credentials(client_id, client_secret)
                except json.JSONDecodeError:
                    valid, message = False, "Invalid YouTube credentials format"
            else:
                valid, message = False, f"Unknown service: {service}"
            
            return {
                'valid': valid,
                'message': message,
                'service': service
            }
            
        except Exception as e:
            logger.error(f"API validation error for {service}: {e}")
            return {
                'valid': False,
                'message': f"Validation error: {str(e)}",
                'service': service
            }
    
    async def validate_all_keys(self, api_keys: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Validate all API keys simultaneously"""
        tasks = []
        
        for service, key_data in api_keys.items():
            if service == 'youtube':
                # Convert YouTube credentials to JSON string
                api_key = json.dumps(key_data)
            else:
                api_key = key_data
            
            task = self.validate_api_key(service, api_key)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        validation_results = {}
        for i, result in enumerate(results):
            service = list(api_keys.keys())[i]
            if isinstance(result, Exception):
                validation_results[service] = {
                    'valid': False,
                    'message': f"Validation error: {str(result)}",
                    'service': service
                }
            else:
                validation_results[service] = result
        
        return validation_results


# Global validator instance
api_validator = APIValidator()