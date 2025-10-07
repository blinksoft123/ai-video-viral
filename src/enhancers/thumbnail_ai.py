#!/usr/bin/env python3
"""
DALL-E Thumbnail AI Integration

AI thumbnail generation using OpenAI DALL-E for creating eye-catching
viral YouTube thumbnails.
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
import base64
from PIL import Image
import io

logger = logging.getLogger(__name__)


class ThumbnailAI:
    """
    DALL-E AI thumbnail generation service for creating viral YouTube thumbnails.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize DALL-E thumbnail service.
        
        Args:
            api_key: OpenAI API key (optional, can use env variable)
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.base_url = "https://api.openai.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # YouTube thumbnail specifications
        self.thumbnail_specs = {
            "standard": {
                "size": "1792x1024",  # 16:9 ratio, HD
                "quality": "hd",
                "format": "png"
            },
            "shorts": {
                "size": "1024x1792",  # 9:16 ratio for Shorts
                "quality": "hd", 
                "format": "png"
            }
        }
        
        # Viral thumbnail styles and elements
        self.viral_styles = {
            "eye_catching": "bold colors, dramatic lighting, shocked expression, exclamation marks, money symbols",
            "clickbait": "bright red arrows, surprised face, bold text overlay, contrasting colors",
            "professional": "clean design, modern typography, professional appearance, subtle gradients",
            "tech": "futuristic elements, neon colors, digital backgrounds, tech icons",
            "crypto": "gold and bitcoin symbols, charts, money, luxury lifestyle elements",
            "lifestyle": "bright vibrant colors, happy expressions, lifestyle imagery",
            "educational": "clean layout, infographic elements, clear visual hierarchy"
        }
        
        # Color schemes for viral content
        self.viral_colors = {
            "high_energy": "bright red, electric blue, neon yellow",
            "money": "gold, green, black, luxury tones",
            "tech": "blue, purple, cyan, dark backgrounds",
            "attention": "red, orange, bright yellow",
            "trustworthy": "blue, white, professional tones"
        }
        
        # Storage paths
        self.storage_path = Path("storage/thumbnails")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def create_viral_thumbnail(
        self,
        title: str,
        topic: str,
        style: str = "eye_catching",
        format: str = "standard",
        custom_prompt: Optional[str] = None,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Create a viral thumbnail for YouTube video.
        
        Args:
            title: Video title for thumbnail
            topic: Video topic for context
            style: Thumbnail style (eye_catching, clickbait, professional, etc.)
            format: Thumbnail format (standard 16:9 or shorts 9:16)
            custom_prompt: Custom DALL-E prompt override
            output_filename: Optional custom filename
            
        Returns:
            Path to generated thumbnail file
        """
        try:
            logger.info(f"🖼️ Creating viral thumbnail ({style}, {format})")
            logger.info(f"📝 Title: {title}")
            logger.info(f"🎯 Topic: {topic}")
            
            # Generate DALL-E prompt
            if custom_prompt:
                prompt = custom_prompt
            else:
                prompt = self._create_thumbnail_prompt(title, topic, style)
            
            logger.info(f"🎨 Prompt: {prompt[:100]}...")
            
            # Generate filename
            if not output_filename:
                timestamp = int(time.time())
                safe_title = title.replace(" ", "_")[:30]
                safe_title = "".join(c for c in safe_title if c.isalnum() or c in ['_', '-'])
                output_filename = f"thumbnail_{safe_title}_{timestamp}.png"
            
            output_path = self.storage_path / output_filename
            
            # Get thumbnail specs
            specs = self.thumbnail_specs[format]
            
            # Generate thumbnail with DALL-E
            image_url = await self._generate_with_dalle(prompt, specs)
            
            if image_url:
                # Download and save thumbnail
                await self._download_thumbnail(image_url, output_path)
                
                # Optimize thumbnail for YouTube
                await self._optimize_thumbnail(output_path, format)
                
                logger.info(f"✅ Thumbnail created: {output_path}")
                logger.info(f"📊 File size: {output_path.stat().st_size / 1024:.1f} KB")
                
                return str(output_path)
            else:
                raise Exception("Failed to generate thumbnail with DALL-E")
                
        except Exception as e:
            logger.error(f"💥 Thumbnail creation failed: {str(e)}")
            raise
    
    def _create_thumbnail_prompt(self, title: str, topic: str, style: str) -> str:
        """
        Create optimized DALL-E prompt for viral thumbnail.
        
        Args:
            title: Video title
            topic: Video topic
            style: Thumbnail style
            
        Returns:
            Optimized DALL-E prompt
        """
        # Get style elements
        style_elements = self.viral_styles.get(style, self.viral_styles["eye_catching"])
        
        # Determine color scheme based on topic
        if "crypto" in topic.lower() or "money" in topic.lower():
            colors = self.viral_colors["money"]
        elif "tech" in topic.lower() or "ai" in topic.lower():
            colors = self.viral_colors["tech"]
        elif "secret" in title.lower() or "shock" in title.lower():
            colors = self.viral_colors["attention"]
        else:
            colors = self.viral_colors["high_energy"]
        
        # Build viral thumbnail prompt
        prompt_parts = [
            "Create a viral YouTube thumbnail that will get maximum clicks.",
            f"Topic: {topic}",
            f"Title reference: {title}",
            f"Style: {style_elements}",
            f"Colors: {colors}",
            "Include: expressive face showing surprise or excitement,",
            "bold typography space for title overlay,",
            "high contrast elements,",
            "professional photography quality,",
            "trending YouTube thumbnail style,",
            "eye-catching composition that stands out in search results.",
            "Avoid: small text, cluttered design, dark or dull colors,",
            "copyrighted characters or logos."
        ]
        
        prompt = " ".join(prompt_parts)
        
        # Ensure prompt is within DALL-E limits (1000 characters max)
        if len(prompt) > 1000:
            prompt = prompt[:997] + "..."
        
        return prompt
    
    async def _generate_with_dalle(
        self, 
        prompt: str, 
        specs: Dict[str, str]
    ) -> Optional[str]:
        """
        Generate image with DALL-E API.
        
        Args:
            prompt: Image generation prompt
            specs: Image specifications
            
        Returns:
            Image URL or None if failed
        """
        try:
            dalle_url = f"{self.base_url}/images/generations"
            
            # Prepare request
            request_data = {
                "model": "dall-e-3",
                "prompt": prompt,
                "n": 1,
                "size": specs["size"],
                "quality": specs["quality"],
                "response_format": "url"  # Get URL instead of base64
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    dalle_url,
                    json=request_data,
                    headers=self.headers
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        image_url = result["data"][0]["url"]
                        return image_url
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ DALL-E API error: {response.status}")
                        logger.error(f"Error details: {error_text}")
                        return None
                        
        except Exception as e:
            logger.error(f"💥 DALL-E generation failed: {str(e)}")
            return None
    
    async def _download_thumbnail(self, image_url: str, output_path: Path) -> None:
        """
        Download thumbnail from DALL-E URL.
        
        Args:
            image_url: DALL-E generated image URL
            output_path: Local path to save thumbnail
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as response:
                    if response.status == 200:
                        async with aiofiles.open(output_path, 'wb') as f:
                            async for chunk in response.content.iter_chunked(1024):
                                await f.write(chunk)
                    else:
                        raise Exception(f"Download failed: {response.status}")
                        
        except Exception as e:
            logger.error(f"💥 Thumbnail download failed: {str(e)}")
            raise
    
    async def _optimize_thumbnail(self, image_path: Path, format: str) -> None:
        """
        Optimize thumbnail for YouTube specifications.
        
        Args:
            image_path: Path to thumbnail image
            format: Thumbnail format (standard or shorts)
        """
        try:
            # Load image
            with Image.open(image_path) as img:
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Ensure correct dimensions
                target_size = (1280, 720) if format == "standard" else (720, 1280)
                
                # Resize if needed (maintaining aspect ratio)
                img.thumbnail(target_size, Image.Resampling.LANCZOS)
                
                # Create a new image with exact dimensions and center the thumbnail
                optimized = Image.new('RGB', target_size, (255, 255, 255))
                
                # Center the image
                x = (target_size[0] - img.width) // 2
                y = (target_size[1] - img.height) // 2
                optimized.paste(img, (x, y))
                
                # Save optimized version
                optimized.save(
                    image_path,
                    'PNG',
                    optimize=True,
                    quality=95
                )
                
        except Exception as e:
            logger.warning(f"⚠️ Thumbnail optimization failed: {str(e)}")
            # Continue with original image if optimization fails
    
    async def create_thumbnail_variations(
        self,
        title: str,
        topic: str,
        count: int = 3,
        styles: Optional[List[str]] = None
    ) -> List[str]:
        """
        Create multiple thumbnail variations for A/B testing.
        
        Args:
            title: Video title
            topic: Video topic
            count: Number of variations to create
            styles: List of styles to use (optional)
            
        Returns:
            List of paths to generated thumbnails
        """
        if not styles:
            styles = ["eye_catching", "clickbait", "professional"]
        
        thumbnails = []
        
        for i in range(count):
            style = styles[i % len(styles)]
            
            try:
                thumbnail_path = await self.create_viral_thumbnail(
                    title=title,
                    topic=topic,
                    style=style,
                    output_filename=f"thumbnail_var_{i+1}_{int(time.time())}.png"
                )
                thumbnails.append(thumbnail_path)
                
            except Exception as e:
                logger.warning(f"⚠️ Failed to create thumbnail variation {i+1}: {str(e)}")
        
        return thumbnails
    
    async def add_text_overlay(
        self,
        image_path: str,
        title: str,
        style: str = "bold"
    ) -> str:
        """
        Add text overlay to existing thumbnail.
        
        Args:
            image_path: Path to existing thumbnail
            title: Text to overlay
            style: Text style
            
        Returns:
            Path to thumbnail with text overlay
        """
        try:
            from PIL import ImageDraw, ImageFont
            
            # Load image
            with Image.open(image_path) as img:
                draw = ImageDraw.Draw(img)
                
                # Try to load a bold font
                try:
                    # Try system fonts
                    font_size = max(40, img.width // 20)
                    font = ImageFont.truetype("Arial-Bold", font_size)
                except:
                    # Fallback to default font
                    font = ImageFont.load_default()
                
                # Calculate text position
                text_bbox = draw.textbbox((0, 0), title, font=font)
                text_width = text_bbox[2] - text_bbox[0]
                text_height = text_bbox[3] - text_bbox[1]
                
                x = (img.width - text_width) // 2
                y = img.height - text_height - 50  # 50px from bottom
                
                # Add text with outline for visibility
                outline_width = 3
                
                # Draw outline
                for adj in range(-outline_width, outline_width + 1):
                    for adj2 in range(-outline_width, outline_width + 1):
                        draw.text((x + adj, y + adj2), title, font=font, fill='black')
                
                # Draw main text
                draw.text((x, y), title, font=font, fill='white')
                
                # Save with overlay
                overlay_path = image_path.replace('.png', '_overlay.png')
                img.save(overlay_path, 'PNG')
                
                return overlay_path
                
        except Exception as e:
            logger.warning(f"⚠️ Text overlay failed: {str(e)}")
            return image_path  # Return original if overlay fails
    
    async def estimate_cost(self, count: int = 1) -> Dict[str, Any]:
        """
        Estimate cost for thumbnail generation.
        
        Args:
            count: Number of thumbnails to generate
            
        Returns:
            Cost estimation details
        """
        # DALL-E 3 pricing (as of 2024)
        cost_per_image = 0.04  # Standard resolution
        hd_cost_per_image = 0.08  # HD resolution
        
        # We use HD for thumbnails
        total_cost = count * hd_cost_per_image
        
        return {
            "thumbnail_count": count,
            "cost_per_thumbnail_usd": hd_cost_per_image,
            "total_cost_usd": round(total_cost, 3),
            "resolution": "HD (1792x1024)",
            "model": "DALL-E 3"
        }
    
    async def analyze_thumbnail_performance(
        self,
        thumbnail_paths: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze thumbnail for viral potential (basic image analysis).
        
        Args:
            thumbnail_paths: Paths to thumbnails to analyze
            
        Returns:
            Analysis results
        """
        try:
            analysis_results = {}
            
            for thumbnail_path in thumbnail_paths:
                if os.path.exists(thumbnail_path):
                    with Image.open(thumbnail_path) as img:
                        # Basic image analysis
                        # Convert to RGB for analysis
                        rgb_img = img.convert('RGB')
                        
                        # Get dominant colors
                        colors = rgb_img.getcolors(maxcolors=256*256*256)
                        if colors:
                            dominant_color = max(colors, key=lambda item: item[0])[1]
                            
                            # Calculate brightness
                            brightness = sum(dominant_color) / 3
                            
                            # Calculate contrast (simplified)
                            pixels = list(rgb_img.getdata())
                            avg_brightness = sum(sum(pixel) for pixel in pixels) / (len(pixels) * 3)
                            
                            analysis_results[thumbnail_path] = {
                                "dominant_color": dominant_color,
                                "brightness": brightness,
                                "avg_brightness": avg_brightness,
                                "contrast_score": abs(brightness - avg_brightness),
                                "viral_potential": self._calculate_viral_score(brightness, abs(brightness - avg_brightness))
                            }
            
            return analysis_results
            
        except Exception as e:
            logger.error(f"💥 Thumbnail analysis failed: {str(e)}")
            return {}
    
    def _calculate_viral_score(self, brightness: float, contrast: float) -> float:
        """
        Calculate viral potential score based on image characteristics.
        
        Args:
            brightness: Average brightness
            contrast: Contrast level
            
        Returns:
            Viral score (0-1)
        """
        # Viral thumbnails typically have:
        # - High contrast (attention-grabbing)
        # - Moderate to high brightness (visibility)
        
        contrast_score = min(contrast / 100, 1.0)  # Normalize contrast
        brightness_score = min(brightness / 255, 1.0)  # Normalize brightness
        
        # Optimal brightness is around 0.6-0.8 range
        brightness_optimality = 1.0 - abs(brightness_score - 0.7) / 0.3
        
        # Combine factors
        viral_score = (contrast_score * 0.6) + (brightness_optimality * 0.4)
        
        return round(viral_score, 2)


# Convenience function for quick thumbnail generation
async def create_viral_thumbnail(
    title: str,
    topic: str,
    style: str = "eye_catching"
) -> str:
    """
    Quick function to create viral thumbnail.
    
    Args:
        title: Video title
        topic: Video topic
        style: Thumbnail style
        
    Returns:
        Path to generated thumbnail
    """
    thumbnail_ai = ThumbnailAI()
    return await thumbnail_ai.create_viral_thumbnail(title, topic, style)


if __name__ == "__main__":
    # Test thumbnail generation
    async def test_thumbnail_generation():
        test_title = "Les 3 Secrets des Millionnaires Crypto"
        test_topic = "Cryptocurrency Investment Secrets"
        
        try:
            thumbnail_ai = ThumbnailAI()
            
            # Test cost estimation
            cost_info = await thumbnail_ai.estimate_cost(3)
            print(f"📊 Cost estimation: {cost_info}")
            
            # Uncomment to test actual thumbnail generation
            # thumbnail_path = await thumbnail_ai.create_viral_thumbnail(
            #     title=test_title,
            #     topic=test_topic,
            #     style="eye_catching"
            # )
            # print(f"✅ Test thumbnail created: {thumbnail_path}")
            
            # # Test variations
            # variations = await thumbnail_ai.create_thumbnail_variations(
            #     title=test_title,
            #     topic=test_topic,
            #     count=3
            # )
            # print(f"🎨 Thumbnail variations: {variations}")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    # asyncio.run(test_thumbnail_generation())