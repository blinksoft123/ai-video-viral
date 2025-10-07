#!/usr/bin/env python3
"""
Synthesia Video AI Integration

AI video generation using Synthesia API for creating talking head videos
with AI avatars for viral content.
"""

import asyncio
import aiohttp
import aiofiles
import logging
import os
import time
import json
from typing import Optional, Dict, Any, List
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class VideoScene:
    """Represents a video scene for Synthesia"""
    avatar: str
    script: str
    background: str = "green_screen"
    voice: str = "auto"


class VideoAI:
    """
    Synthesia AI video generation service for creating viral videos.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Synthesia video service.
        
        Args:
            api_key: Synthesia API key (optional, can use env variable)
        """
        self.api_key = api_key or os.getenv('SYNTHESIA_API_KEY')
        if not self.api_key:
            raise ValueError("Synthesia API key is required")
        
        self.base_url = "https://api.synthesia.io/v2"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Popular avatars for viral content
        self.viral_avatars = {
            "female_professional": "anna_costume1_cameraA",
            "male_professional": "james_costume1_cameraA",
            "female_casual": "sarah_costume1_cameraA", 
            "male_casual": "michael_costume1_cameraA",
            "female_energetic": "lisa_costume1_cameraA",
            "male_energetic": "david_costume1_cameraA",
            "french_female": "marie_costume1_cameraA",
            "french_male": "pierre_costume1_cameraA"
        }
        
        # Background options for viral videos
        self.backgrounds = {
            "modern_office": "modern_office_1",
            "tech_setup": "tech_background_1",
            "home_studio": "home_studio_1",
            "green_screen": "green_screen",
            "podcast_setup": "podcast_studio_1",
            "crypto_themed": "crypto_background_1"
        }
        
        # Storage paths
        self.storage_path = Path("storage/videos")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def generate_video(
        self,
        script: str,
        voice_file: Optional[str] = None,
        format: str = "16:9",
        topic: str = "",
        avatar_style: str = "professional",
        background: str = "modern_office",
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate AI video from script and optional voice file.
        
        Args:
            script: Video script text
            voice_file: Path to voice audio file (optional)
            format: Video format (16:9 or 9:16 for Shorts)
            topic: Video topic for avatar selection
            avatar_style: Avatar style preference
            background: Background setting
            output_filename: Optional custom filename
            
        Returns:
            Path to generated video file
        """
        try:
            logger.info(f"🎬 Generating AI video ({format}, {avatar_style})")
            logger.info(f"📝 Script length: {len(script)} characters")
            logger.info(f"🎙️ Voice file: {'Yes' if voice_file else 'No'}")
            
            # Select appropriate avatar
            avatar = self._select_avatar(avatar_style, topic)
            background_id = self.backgrounds.get(background, "modern_office_1")
            
            # Create video scenes
            scenes = [VideoScene(
                avatar=avatar,
                script=script,
                background=background_id,
                voice="auto" if not voice_file else "custom"
            )]
            
            # Generate filename
            if not output_filename:
                timestamp = int(time.time())
                safe_topic = topic.replace(" ", "_")[:20] if topic else "video"
                output_filename = f"video_{safe_topic}_{timestamp}.mp4"
            
            output_path = self.storage_path / output_filename
            
            # Create video request
            video_request = await self._create_video_request(
                scenes=scenes,
                voice_file=voice_file,
                format=format,
                title=f"Viral Video - {topic}" if topic else "Viral Video"
            )
            
            # Submit video generation job
            job_id = await self._submit_video_job(video_request)
            
            if not job_id:
                raise Exception("Failed to submit video generation job")
            
            logger.info(f"📋 Video job submitted: {job_id}")
            
            # Wait for video completion and download
            video_url = await self._wait_for_completion(job_id)
            
            if video_url:
                # Download the completed video
                await self._download_video(video_url, output_path)
                logger.info(f"✅ Video generated: {output_path}")
                return str(output_path)
            else:
                raise Exception("Video generation timed out or failed")
                
        except Exception as e:
            logger.error(f"💥 Video generation failed: {str(e)}")
            raise
    
    def _select_avatar(self, style: str, topic: str) -> str:
        """
        Select appropriate avatar based on style and topic.
        
        Args:
            style: Avatar style preference
            topic: Video topic for context
            
        Returns:
            Avatar ID for Synthesia
        """
        # Topic-based avatar selection
        topic_lower = topic.lower()
        
        if "crypto" in topic_lower or "finance" in topic_lower:
            return self.viral_avatars.get("male_professional", "james_costume1_cameraA")
        elif "tech" in topic_lower or "ai" in topic_lower:
            return self.viral_avatars.get("female_professional", "anna_costume1_cameraA")
        elif "lifestyle" in topic_lower or "tips" in topic_lower:
            return self.viral_avatars.get("female_casual", "sarah_costume1_cameraA")
        
        # Style-based selection
        return self.viral_avatars.get(
            f"female_{style}" if "female" in style else f"male_{style}",
            self.viral_avatars["female_professional"]
        )
    
    async def _create_video_request(
        self,
        scenes: List[VideoScene],
        voice_file: Optional[str],
        format: str,
        title: str
    ) -> Dict[str, Any]:
        """
        Create Synthesia video request payload.
        
        Args:
            scenes: List of video scenes
            voice_file: Optional voice file
            format: Video format
            title: Video title
            
        Returns:
            Video request dictionary
        """
        # Determine aspect ratio
        aspect_ratio = "16:9" if format == "16:9" else "9:16"
        
        # Build scenes for Synthesia API
        synthesia_scenes = []
        
        for scene in scenes:
            scene_data = {
                "avatar": scene.avatar,
                "script": scene.script,
                "background": scene.background
            }
            
            # Add voice settings
            if voice_file and os.path.exists(voice_file):
                # Upload voice file and get voice ID
                voice_id = await self._upload_voice_file(voice_file)
                if voice_id:
                    scene_data["voice"] = {"voice_id": voice_id}
            
            synthesia_scenes.append(scene_data)
        
        # Create video request
        video_request = {
            "title": title,
            "description": f"AI-generated viral video - {title}",
            "visibility": "private",  # Keep private initially
            "aspectRatio": aspect_ratio,
            "scenes": synthesia_scenes,
            "settings": {
                "quality": "high",
                "background_music": False,  # We'll add our own
                "subtitles": False          # Can be added later
            }
        }
        
        return video_request
    
    async def _submit_video_job(self, video_request: Dict[str, Any]) -> Optional[str]:
        """
        Submit video generation job to Synthesia.
        
        Args:
            video_request: Video request payload
            
        Returns:
            Job ID or None if failed
        """
        try:
            create_url = f"{self.base_url}/videos"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    create_url,
                    json=video_request,
                    headers=self.headers
                ) as response:
                    
                    if response.status == 201:
                        result = await response.json()
                        return result.get("id")
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ Synthesia API error: {response.status}")
                        logger.error(f"Error details: {error_text}")
                        return None
                        
        except Exception as e:
            logger.error(f"💥 Failed to submit video job: {str(e)}")
            return None
    
    async def _wait_for_completion(
        self,
        job_id: str,
        max_wait_time: int = 1800  # 30 minutes
    ) -> Optional[str]:
        """
        Wait for video generation to complete.
        
        Args:
            job_id: Video generation job ID
            max_wait_time: Maximum wait time in seconds
            
        Returns:
            Download URL of completed video or None
        """
        start_time = time.time()
        check_interval = 30  # Check every 30 seconds
        
        status_url = f"{self.base_url}/videos/{job_id}"
        
        logger.info(f"⏳ Waiting for video completion (max {max_wait_time/60:.0f} minutes)...")
        
        while time.time() - start_time < max_wait_time:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        status_url,
                        headers=self.headers
                    ) as response:
                        
                        if response.status == 200:
                            result = await response.json()
                            status = result.get("status")
                            
                            logger.info(f"📊 Video status: {status}")
                            
                            if status == "complete":
                                download_url = result.get("download")
                                return download_url
                            elif status == "failed":
                                error_msg = result.get("error", "Unknown error")
                                logger.error(f"❌ Video generation failed: {error_msg}")
                                return None
                            
                            # Still processing, wait and check again
                            await asyncio.sleep(check_interval)
                        else:
                            logger.warning(f"⚠️ Status check failed: {response.status}")
                            await asyncio.sleep(check_interval)
                            
            except Exception as e:
                logger.warning(f"⚠️ Error checking video status: {str(e)}")
                await asyncio.sleep(check_interval)
        
        logger.error("⏰ Video generation timed out")
        return None
    
    async def _download_video(self, download_url: str, output_path: Path) -> None:
        """
        Download completed video from Synthesia.
        
        Args:
            download_url: Video download URL
            output_path: Local path to save video
        """
        try:
            logger.info("⬇️ Downloading generated video...")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(download_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(output_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(1024 * 1024):  # 1MB chunks
                                await f.write(chunk)
                        
                        logger.info(f"📊 Video size: {output_path.stat().st_size / (1024*1024):.1f} MB")
                    else:
                        raise Exception(f"Download failed: {response.status}")
                        
        except Exception as e:
            logger.error(f"💥 Video download failed: {str(e)}")
            raise
    
    async def _upload_voice_file(self, voice_file: str) -> Optional[str]:
        """
        Upload voice file to Synthesia for custom voice.
        
        Args:
            voice_file: Path to voice audio file
            
        Returns:
            Voice ID or None if failed
        """
        try:
            if not os.path.exists(voice_file):
                logger.warning(f"⚠️ Voice file not found: {voice_file}")
                return None
            
            upload_url = f"{self.base_url}/voices"
            
            # Prepare multipart upload
            form_data = aiohttp.FormData()
            form_data.add_field(
                'voice_file',
                open(voice_file, 'rb'),
                filename=os.path.basename(voice_file),
                content_type='audio/mpeg'
            )
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    upload_url,
                    data=form_data,
                    headers={"Authorization": self.headers["Authorization"]}
                ) as response:
                    
                    if response.status == 201:
                        result = await response.json()
                        voice_id = result.get("id")
                        logger.info(f"✅ Voice uploaded: {voice_id}")
                        return voice_id
                    else:
                        error_text = await response.text()
                        logger.warning(f"⚠️ Voice upload failed: {response.status} - {error_text}")
                        return None
                        
        except Exception as e:
            logger.warning(f"⚠️ Voice upload error: {str(e)}")
            return None
    
    async def get_available_avatars(self) -> List[Dict[str, Any]]:
        """
        Get list of available avatars from Synthesia.
        
        Returns:
            List of avatar information
        """
        try:
            avatars_url = f"{self.base_url}/avatars"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    avatars_url,
                    headers=self.headers
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        return result.get("avatars", [])
                    else:
                        logger.error(f"❌ Failed to fetch avatars: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"💥 Error fetching avatars: {str(e)}")
            return []
    
    async def estimate_cost(self, script: str, format: str = "16:9") -> Dict[str, Any]:
        """
        Estimate cost for video generation.
        
        Args:
            script: Video script text
            format: Video format
            
        Returns:
            Cost estimation details
        """
        word_count = len(script.split())
        
        # Estimate video duration (150 words per minute average)
        estimated_duration = max(60, (word_count / 150) * 60)  # Minimum 1 minute
        
        # Synthesia pricing (approximate)
        # $30 per minute for premium avatars
        cost_per_minute = 30.0
        estimated_cost = (estimated_duration / 60) * cost_per_minute
        
        # Format adjustment
        if format == "9:16":  # Shorts might be cheaper/faster
            estimated_cost *= 0.8
        
        return {
            "word_count": word_count,
            "estimated_duration_seconds": round(estimated_duration, 1),
            "estimated_duration_minutes": round(estimated_duration / 60, 1),
            "estimated_cost_usd": round(estimated_cost, 2),
            "format": format,
            "notes": "Synthesia pricing varies by plan and avatar tier"
        }
    
    async def create_shorts_video(
        self,
        script: str,
        topic: str = "",
        style: str = "energetic"
    ) -> str:
        """
        Create a YouTube Shorts optimized video (9:16 format).
        
        Args:
            script: Short script for Shorts video
            topic: Video topic
            style: Video style
            
        Returns:
            Path to generated Shorts video
        """
        # Select energetic avatar for Shorts
        avatar_style = "energetic" if style == "energetic" else "casual"
        
        return await self.generate_video(
            script=script,
            format="9:16",
            topic=topic,
            avatar_style=avatar_style,
            background="tech_setup",  # Good for Shorts
            output_filename=f"shorts_{topic.replace(' ', '_')}_{int(time.time())}.mp4"
        )


# Convenience function for quick video generation
async def generate_viral_video(
    script: str,
    topic: str = "",
    format: str = "16:9",
    style: str = "professional"
) -> str:
    """
    Quick function to generate viral video.
    
    Args:
        script: Video script
        topic: Video topic
        format: Video format (16:9 or 9:16)
        style: Video style
        
    Returns:
        Path to generated video file
    """
    video_ai = VideoAI()
    return await video_ai.generate_video(
        script=script,
        format=format,
        topic=topic,
        avatar_style=style
    )


if __name__ == "__main__":
    # Test video generation
    async def test_video_generation():
        test_script = """
        Salut tout le monde ! Aujourd'hui, je vais vous révéler les 3 secrets 
        que les millionnaires en crypto ne veulent PAS que vous sachiez. 
        
        Premier secret : Ils investissent toujours dans la technologie, 
        pas dans les prix. Deuxième secret : Ils diversifient leurs portefeuilles 
        avec des stratégies que personne ne connaît.
        
        Et le troisième secret va vous choquer... Restez jusqu'à la fin !
        """
        
        try:
            video_ai = VideoAI()
            
            # Test cost estimation
            cost_info = await video_ai.estimate_cost(test_script)
            print(f"📊 Cost estimation: {cost_info}")
            
            # Test avatar listing
            avatars = await video_ai.get_available_avatars()
            print(f"🎭 Available avatars: {len(avatars)}")
            
            # Uncomment to test actual video generation
            # video_file = await video_ai.generate_video(
            #     script=test_script,
            #     topic="Crypto Secrets",
            #     avatar_style="professional"
            # )
            # print(f"✅ Test video generated: {video_file}")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    # asyncio.run(test_video_generation())