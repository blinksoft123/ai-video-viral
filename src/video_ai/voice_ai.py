#!/usr/bin/env python3
"""
ElevenLabs Voice AI Integration

High-quality voice generation for viral video narration using ElevenLabs API.
"""

import asyncio
import aiohttp
import aiofiles
import logging
import os
import time
from typing import Optional, Dict, Any, List
from pathlib import Path
import json

logger = logging.getLogger(__name__)


class VoiceAI:
    """
    ElevenLabs AI voice generation service for creating natural-sounding narration.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize ElevenLabs voice service.
        
        Args:
            api_key: ElevenLabs API key (optional, can use env variable)
        """
        self.api_key = api_key or os.getenv('ELEVENLABS_API_KEY')
        if not self.api_key:
            raise ValueError("ElevenLabs API key is required")
        
        self.base_url = "https://api.elevenlabs.io/v1"
        self.headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        # Voice settings for viral content
        self.voice_settings = {
            "stability": 0.75,
            "similarity_boost": 0.8,
            "style": 0.6,
            "use_speaker_boost": True
        }
        
        # Available voices for different styles
        self.voice_profiles = {
            "conversational": "Rachel",  # Natural, friendly
            "energetic": "Josh",         # Dynamic, engaging
            "professional": "Antoni",    # Clear, authoritative
            "youthful": "Bella",         # Young, trendy
            "dramatic": "Adam",          # Deep, impactful
            "french_female": "Charlotte", # French accent female
            "french_male": "Henri"       # French accent male
        }
        
        # Storage paths
        self.storage_path = Path("storage/voice")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def generate_voice(
        self, 
        script: str, 
        style: str = "conversational",
        language: str = "english",
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate voice narration from script text.
        
        Args:
            script: Text script to convert to speech
            style: Voice style (conversational, energetic, professional, etc.)
            language: Language for voice selection
            output_filename: Optional custom filename
            
        Returns:
            Path to generated audio file
        """
        try:
            logger.info(f"🎙️ Generating voice narration ({style}, {language})")
            logger.info(f"📝 Script length: {len(script)} characters")
            
            # Select appropriate voice
            voice_id = await self._get_voice_id(style, language)
            
            # Generate filename
            if not output_filename:
                timestamp = int(time.time())
                safe_style = style.replace(" ", "_")
                output_filename = f"voice_{safe_style}_{timestamp}.mp3"
            
            output_path = self.storage_path / output_filename
            
            # Prepare request
            tts_url = f"{self.base_url}/text-to-speech/{voice_id}"
            
            data = {
                "text": script,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": self.voice_settings
            }
            
            # Make API request
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    tts_url,
                    json=data,
                    headers=self.headers
                ) as response:
                    
                    if response.status == 200:
                        # Save audio file
                        async with aiofiles.open(output_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(1024):
                                await f.write(chunk)
                        
                        logger.info(f"✅ Voice generated: {output_path}")
                        logger.info(f"📊 File size: {output_path.stat().st_size / 1024:.1f} KB")
                        
                        return str(output_path)
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ ElevenLabs API error: {response.status}")
                        logger.error(f"Error details: {error_text}")
                        raise Exception(f"ElevenLabs API error: {response.status} - {error_text}")
                        
        except Exception as e:
            logger.error(f"💥 Voice generation failed: {str(e)}")
            raise
    
    async def _get_voice_id(self, style: str, language: str) -> str:
        """
        Get appropriate voice ID based on style and language.
        
        Args:
            style: Voice style preference
            language: Target language
            
        Returns:
            Voice ID for ElevenLabs API
        """
        # Language-specific voice selection
        if language.lower() in ["french", "français"]:
            if "female" in style.lower() or style in ["conversational", "youthful"]:
                voice_name = "Charlotte"  # French female
            else:
                voice_name = "Henri"      # French male
        else:
            # English voices
            voice_name = self.voice_profiles.get(style, "Rachel")
        
        # Get voice ID from ElevenLabs
        voice_id = await self._get_voice_id_by_name(voice_name)
        
        if not voice_id:
            logger.warning(f"⚠️ Voice '{voice_name}' not found, using default 'Rachel'")
            voice_id = await self._get_voice_id_by_name("Rachel")
        
        return voice_id
    
    async def _get_voice_id_by_name(self, voice_name: str) -> Optional[str]:
        """
        Get voice ID by voice name from ElevenLabs API.
        
        Args:
            voice_name: Name of the voice
            
        Returns:
            Voice ID or None if not found
        """
        try:
            voices_url = f"{self.base_url}/voices"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    voices_url,
                    headers={"xi-api-key": self.api_key}
                ) as response:
                    
                    if response.status == 200:
                        voices_data = await response.json()
                        
                        for voice in voices_data.get("voices", []):
                            if voice.get("name", "").lower() == voice_name.lower():
                                return voice.get("voice_id")
                    
                    return None
                    
        except Exception as e:
            logger.warning(f"⚠️ Could not fetch voice ID for '{voice_name}': {str(e)}")
            return None
    
    async def get_available_voices(self) -> List[Dict[str, Any]]:
        """
        Get list of available voices from ElevenLabs.
        
        Returns:
            List of voice information dictionaries
        """
        try:
            voices_url = f"{self.base_url}/voices"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    voices_url,
                    headers={"xi-api-key": self.api_key}
                ) as response:
                    
                    if response.status == 200:
                        voices_data = await response.json()
                        return voices_data.get("voices", [])
                    else:
                        logger.error(f"❌ Failed to fetch voices: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"💥 Error fetching voices: {str(e)}")
            return []
    
    async def estimate_cost(self, script: str) -> Dict[str, Any]:
        """
        Estimate cost for voice generation.
        
        Args:
            script: Text script to analyze
            
        Returns:
            Cost estimation details
        """
        char_count = len(script)
        
        # ElevenLabs pricing (approximate)
        # $0.18 per 1000 characters for Creator plan
        cost_per_1k_chars = 0.18
        estimated_cost = (char_count / 1000) * cost_per_1k_chars
        
        # Estimate duration (average speaking rate: 150 words per minute)
        word_count = len(script.split())
        estimated_duration = (word_count / 150) * 60  # seconds
        
        return {
            "character_count": char_count,
            "word_count": word_count,
            "estimated_cost_usd": round(estimated_cost, 3),
            "estimated_duration_seconds": round(estimated_duration, 1),
            "estimated_duration_minutes": round(estimated_duration / 60, 1)
        }
    
    async def clone_voice(
        self, 
        audio_files: List[str], 
        voice_name: str,
        description: str = ""
    ) -> Optional[str]:
        """
        Clone a custom voice from audio samples (Premium feature).
        
        Args:
            audio_files: List of paths to audio files for voice cloning
            voice_name: Name for the cloned voice
            description: Description of the voice
            
        Returns:
            Voice ID of cloned voice or None if failed
        """
        try:
            logger.info(f"🎭 Cloning voice '{voice_name}' from {len(audio_files)} samples")
            
            clone_url = f"{self.base_url}/voices/add"
            
            # Prepare multipart form data
            form_data = aiohttp.FormData()
            form_data.add_field("name", voice_name)
            form_data.add_field("description", description)
            
            # Add audio files
            for i, audio_file in enumerate(audio_files):
                if os.path.exists(audio_file):
                    form_data.add_field(
                        f"files", 
                        open(audio_file, 'rb'),
                        filename=f"sample_{i}.mp3",
                        content_type="audio/mpeg"
                    )
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    clone_url,
                    data=form_data,
                    headers={"xi-api-key": self.api_key}
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        voice_id = result.get("voice_id")
                        logger.info(f"✅ Voice cloned successfully: {voice_id}")
                        return voice_id
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ Voice cloning failed: {response.status}")
                        logger.error(f"Error: {error_text}")
                        return None
                        
        except Exception as e:
            logger.error(f"💥 Voice cloning error: {str(e)}")
            return None


# Convenience function for quick voice generation
async def generate_viral_voice(
    script: str,
    style: str = "energetic",
    language: str = "english"
) -> str:
    """
    Quick function to generate viral voice narration.
    
    Args:
        script: Text script
        style: Voice style for viral content
        language: Target language
        
    Returns:
        Path to generated voice file
    """
    voice_ai = VoiceAI()
    return await voice_ai.generate_voice(script, style, language)


if __name__ == "__main__":
    # Test the voice generation
    async def test_voice_generation():
        # Test script
        test_script = """
        Salut tout le monde ! Aujourd'hui, je vais vous révéler les 3 secrets 
        que les millionnaires en crypto ne veulent PAS que vous sachiez. 
        Restez bien jusqu'à la fin, car le troisième secret va complètement 
        changer votre façon de voir les investissements !
        """
        
        try:
            voice_ai = VoiceAI()
            
            # Test voice generation
            voice_file = await voice_ai.generate_voice(
                script=test_script,
                style="energetic",
                language="french"
            )
            
            print(f"✅ Test voice generated: {voice_file}")
            
            # Test cost estimation
            cost_info = await voice_ai.estimate_cost(test_script)
            print(f"📊 Cost estimation: {cost_info}")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    # asyncio.run(test_voice_generation())