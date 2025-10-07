#!/usr/bin/env python3
"""
Cost Calculator for Viral Video Generation

Provides real-time cost estimation based on user configuration and current API pricing.
"""

import json
import logging
from typing import Dict, Any, Tuple
from dataclasses import dataclass
from .database import db_manager

logger = logging.getLogger(__name__)

@dataclass
class CostEstimate:
    """Data class for cost estimates"""
    openai_cost: float = 0.0
    elevenlabs_cost: float = 0.0
    synthesia_cost: float = 0.0
    dalle_cost: float = 0.0
    youtube_cost: float = 0.0
    total_cost: float = 0.0
    breakdown: Dict[str, float] = None
    credits_required: float = 0.0
    estimated_duration: str = ""
    warnings: list = None

    def __post_init__(self):
        if self.breakdown is None:
            self.breakdown = {}
        if self.warnings is None:
            self.warnings = []

class CostCalculator:
    """Calculates estimated costs for viral video generation"""
    
    def __init__(self):
        self.api_costs = {}
        self.load_current_pricing()
    
    def load_current_pricing(self):
        """Load current API pricing from database"""
        try:
            self.api_costs = db_manager.get_api_costs()
            logger.info(f"Loaded pricing for {len(self.api_costs)} services")
        except Exception as e:
            logger.error(f"Failed to load API costs: {e}")
            self._use_default_pricing()
    
    def _use_default_pricing(self):
        """Fallback to default pricing if database fails"""
        self.api_costs = {
            'openai': {
                'gpt4_input_token': 0.000043,   # $0.03/1K * 1.2 markup
                'gpt4_output_token': 0.000130,  # $0.09/1K * 1.2 markup  
                'dalle3_image': 0.058           # $0.04 * 1.2 markup
            },
            'elevenlabs': {
                'character': 0.00029            # ~$0.24/1K * 1.2 markup
            },
            'synthesia': {
                'video_minute': 4.32            # ~$3.60/min * 1.2 markup
            },
            'youtube': {
                'upload': 0.0                   # Free
            }
        }
    
    def estimate_script_cost(self, topic: str, max_words: int, language: str) -> Tuple[float, Dict[str, Any]]:
        """Estimate cost for script generation"""
        try:
            # Estimate tokens based on content
            estimated_input_tokens = len(topic.split()) * 2 + 200  # Prompt + context
            estimated_output_tokens = max_words * 1.3  # Words to tokens ratio
            
            input_cost = estimated_input_tokens * self.api_costs.get('openai', {}).get('gpt4_input_token', 0.000043)
            output_cost = estimated_output_tokens * self.api_costs.get('openai', {}).get('gpt4_output_token', 0.000130)
            
            total_cost = input_cost + output_cost
            
            details = {
                'input_tokens': estimated_input_tokens,
                'output_tokens': estimated_output_tokens,
                'input_cost': input_cost,
                'output_cost': output_cost,
                'language': language,
                'max_words': max_words
            }
            
            return total_cost, details
            
        except Exception as e:
            logger.error(f"Script cost estimation failed: {e}")
            return 0.05, {'error': str(e)}  # Default fallback
    
    def estimate_voice_cost(self, script_length: int, language: str, voice_style: str) -> Tuple[float, Dict[str, Any]]:
        """Estimate cost for voice generation"""
        try:
            # Estimate characters (including punctuation and spaces)
            estimated_characters = script_length * 5.5  # Average characters per word
            
            character_cost = self.api_costs.get('elevenlabs', {}).get('character', 0.00029)
            total_cost = estimated_characters * character_cost
            
            # Apply voice style multiplier
            style_multipliers = {
                'conversational': 1.0,
                'energetic': 1.1,
                'professional': 1.0,
                'dramatic': 1.2
            }
            
            multiplier = style_multipliers.get(voice_style, 1.0)
            total_cost *= multiplier
            
            details = {
                'estimated_characters': estimated_characters,
                'character_cost': character_cost,
                'voice_style': voice_style,
                'style_multiplier': multiplier,
                'language': language
            }
            
            return total_cost, details
            
        except Exception as e:
            logger.error(f"Voice cost estimation failed: {e}")
            return 0.30, {'error': str(e)}  # Default fallback
    
    def estimate_video_cost(self, duration_target: str, video_format: str) -> Tuple[float, Dict[str, Any]]:
        """Estimate cost for video generation"""
        try:
            # Parse duration to minutes
            duration_minutes = self._parse_duration(duration_target)
            
            minute_cost = self.api_costs.get('synthesia', {}).get('video_minute', 4.32)
            base_cost = duration_minutes * minute_cost
            
            # Apply format multiplier
            format_multipliers = {
                '16:9': 1.0,
                '9:16': 1.1  # Shorts might be slightly more expensive
            }
            
            multiplier = format_multipliers.get(video_format, 1.0)
            total_cost = base_cost * multiplier
            
            details = {
                'duration_minutes': duration_minutes,
                'minute_cost': minute_cost,
                'video_format': video_format,
                'format_multiplier': multiplier
            }
            
            return total_cost, details
            
        except Exception as e:
            logger.error(f"Video cost estimation failed: {e}")
            return 2.50, {'error': str(e)}  # Default fallback
    
    def estimate_thumbnail_cost(self, thumbnail_style: str) -> Tuple[float, Dict[str, Any]]:
        """Estimate cost for thumbnail generation"""
        try:
            base_cost = self.api_costs.get('openai', {}).get('dalle3_image', 0.058)
            
            # Style complexity multiplier
            style_multipliers = {
                'simple': 1.0,
                'eye-catching': 1.0,
                'professional': 1.0,
                'viral': 1.1,  # Might need more iterations
                'custom': 1.2
            }
            
            multiplier = style_multipliers.get(thumbnail_style, 1.0)
            total_cost = base_cost * multiplier
            
            details = {
                'base_cost': base_cost,
                'thumbnail_style': thumbnail_style,
                'style_multiplier': multiplier
            }
            
            return total_cost, details
            
        except Exception as e:
            logger.error(f"Thumbnail cost estimation failed: {e}")
            return 0.06, {'error': str(e)}  # Default fallback
    
    def _parse_duration(self, duration_target: str) -> float:
        """Parse duration string to minutes"""
        duration_map = {
            '30-60 seconds': 0.75,
            '1-2 minutes': 1.5,
            '2-3 minutes': 2.5,
            '3-5 minutes': 4.0,
            '5-10 minutes': 7.5
        }
        
        return duration_map.get(duration_target, 2.5)  # Default to 2.5 minutes
    
    def calculate_video_cost(self, config: Dict[str, Any]) -> CostEstimate:
        """Calculate complete cost estimate for video generation"""
        try:
            estimate = CostEstimate()
            
            # Extract configuration
            topic = config.get('topic', '')
            max_words = config.get('max_words', 400)
            language = config.get('language', 'english')
            duration_target = config.get('duration', '2-3 minutes')
            video_format = config.get('format', '16:9')
            voice_style = config.get('voice_style', 'conversational')
            thumbnail_style = config.get('thumbnail_style', 'eye-catching')
            
            # Calculate individual components
            script_cost, script_details = self.estimate_script_cost(topic, max_words, language)
            voice_cost, voice_details = self.estimate_voice_cost(max_words, language, voice_style)
            video_cost, video_details = self.estimate_video_cost(duration_target, video_format)
            thumbnail_cost, thumbnail_details = self.estimate_thumbnail_cost(thumbnail_style)
            
            # Set costs
            estimate.openai_cost = script_cost
            estimate.elevenlabs_cost = voice_cost
            estimate.synthesia_cost = video_cost
            estimate.dalle_cost = thumbnail_cost
            estimate.youtube_cost = 0.0  # Free
            estimate.total_cost = script_cost + voice_cost + video_cost + thumbnail_cost
            
            # Credits required (1:1 ratio with dollars by default)
            credit_ratio = float(db_manager.get_setting('credit_to_dollar_ratio', '1.00'))
            estimate.credits_required = estimate.total_cost * credit_ratio
            
            # Detailed breakdown
            estimate.breakdown = {
                'script_generation': {
                    'cost': script_cost,
                    'details': script_details
                },
                'voice_synthesis': {
                    'cost': voice_cost,
                    'details': voice_details
                },
                'video_creation': {
                    'cost': video_cost,
                    'details': video_details
                },
                'thumbnail_creation': {
                    'cost': thumbnail_cost,
                    'details': thumbnail_details
                },
                'youtube_upload': {
                    'cost': 0.0,
                    'details': {'note': 'YouTube API is free'}
                }
            }
            
            estimate.estimated_duration = duration_target
            
            # Add warnings for high costs
            if estimate.total_cost > 5.0:
                estimate.warnings.append("High estimated cost - consider shorter duration or simpler options")
            
            if video_details.get('duration_minutes', 0) > 5:
                estimate.warnings.append("Long videos are significantly more expensive")
            
            if estimate.credits_required > 10:
                estimate.warnings.append("This video will use a significant amount of credits")
            
            return estimate
            
        except Exception as e:
            logger.error(f"Cost calculation failed: {e}")
            # Return safe fallback estimate
            return CostEstimate(
                total_cost=3.0,
                credits_required=3.0,
                warnings=["Cost calculation failed - using estimate"]
            )
    
    def get_pricing_info(self) -> Dict[str, Any]:
        """Get current pricing information for display"""
        try:
            return {
                'api_costs': self.api_costs,
                'credit_ratio': float(db_manager.get_setting('credit_to_dollar_ratio', '1.00')),
                'min_purchase': float(db_manager.get_setting('min_credit_purchase', '5.00')),
                'currency': 'USD',
                'last_updated': 'Current pricing as of today'
            }
        except Exception as e:
            logger.error(f"Failed to get pricing info: {e}")
            return {}
    
    def estimate_monthly_usage(self, videos_per_month: int, avg_config: Dict[str, Any]) -> Dict[str, float]:
        """Estimate monthly usage costs"""
        try:
            single_video_cost = self.calculate_video_cost(avg_config)
            
            monthly_cost = single_video_cost.total_cost * videos_per_month
            monthly_credits = single_video_cost.credits_required * videos_per_month
            
            return {
                'videos_per_month': videos_per_month,
                'cost_per_video': single_video_cost.total_cost,
                'monthly_cost': monthly_cost,
                'monthly_credits_needed': monthly_credits,
                'recommended_plan': self._recommend_plan(monthly_credits)
            }
            
        except Exception as e:
            logger.error(f"Monthly usage estimation failed: {e}")
            return {}
    
    def _recommend_plan(self, monthly_credits_needed: float) -> str:
        """Recommend subscription plan based on usage"""
        try:
            pro_credits = float(db_manager.get_setting('pro_monthly_credits', '50.00'))
            business_credits = float(db_manager.get_setting('business_monthly_credits', '200.00'))
            
            if monthly_credits_needed <= 10:
                return 'free'
            elif monthly_credits_needed <= pro_credits:
                return 'pro'
            elif monthly_credits_needed <= business_credits:
                return 'business'
            else:
                return 'enterprise'
                
        except Exception as e:
            logger.error(f"Plan recommendation failed: {e}")
            return 'pro'  # Safe default


# Global cost calculator instance
cost_calculator = CostCalculator()