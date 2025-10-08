#!/usr/bin/env python3
"""
Viral AI Video Automation - Core Workflow Engine

This is the main orchestration engine that connects all AI services
to create viral videos automatically from topic to published video.
"""

import asyncio
import logging
import time
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowStep(Enum):
    SCRIPT_GENERATION = "script_generation"
    CONTENT_ENHANCEMENT = "content_enhancement"
    VOICE_GENERATION = "voice_generation"
    VIDEO_GENERATION = "video_generation"
    THUMBNAIL_CREATION = "thumbnail_creation"
    SEO_OPTIMIZATION = "seo_optimization"
    YOUTUBE_UPLOAD = "youtube_upload"
    ANALYTICS_SETUP = "analytics_setup"


@dataclass
class VideoConfig:
    """Configuration for video generation"""
    topic: str
    audience: str = "tech-savvy young adults"
    language: str = "french"
    duration_target: str = "2-3 minutes"
    max_words: int = 400
    video_format: str = "16:9"  # or "9:16" for Shorts
    voice_style: str = "conversational"
    thumbnail_style: str = "eye-catching"
    
    # SEO Configuration
    seo_enabled: bool = True
    target_keywords: List[str] = field(default_factory=list)
    viral_optimization: bool = True
    hashtags_count: int = 5
    competition_analysis: bool = True


@dataclass
class WorkflowResult:
    """Result of each workflow step"""
    step: WorkflowStep
    status: WorkflowStatus
    data: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class VideoProject:
    """Complete video project data"""
    id: str
    config: VideoConfig
    status: WorkflowStatus = WorkflowStatus.PENDING
    results: List[WorkflowResult] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    # Generated content
    script: Optional[str] = None
    voice_file: Optional[str] = None
    video_file: Optional[str] = None
    thumbnail_file: Optional[str] = None
    youtube_url: Optional[str] = None
    
    # Metadata
    title: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = field(default_factory=list)


class ViralVideoWorkflowEngine:
    """
    Main workflow engine that orchestrates all AI services
    to create viral videos from topic to publication.
    """
    
    def __init__(self):
        self.projects: Dict[str, VideoProject] = {}
        self.is_running = False
        
        # Import AI service modules (lazy loading)
        self.script_generator = None
        self.voice_generator = None
        self.video_generator = None
        self.thumbnail_generator = None
        self.seo_optimizer = None
        self.youtube_uploader = None
    
    async def create_viral_video(self, config: VideoConfig) -> VideoProject:
        """
        Main entry point: Create a complete viral video from config.
        
        Args:
            config: Video configuration parameters
            
        Returns:
            VideoProject with all generated content
        """
        project_id = f"video_{int(time.time())}"
        project = VideoProject(id=project_id, config=config)
        
        self.projects[project_id] = project
        project.status = WorkflowStatus.RUNNING
        
        logger.info(f"🚀 Starting viral video creation for project {project_id}")
        logger.info(f"📝 Topic: {config.topic}")
        logger.info(f"👥 Audience: {config.audience}")
        
        try:
            # Execute workflow steps in sequence
            workflow_steps = [
                self._generate_script,
                self._enhance_content,
                self._generate_voice,
                self._generate_video,
                self._create_thumbnail,
                self._optimize_seo,
                self._upload_youtube,
                self._setup_analytics
            ]
            
            for step_func in workflow_steps:
                result = await step_func(project)
                project.results.append(result)
                
                if result.status == WorkflowStatus.FAILED:
                    project.status = WorkflowStatus.FAILED
                    logger.error(f"❌ Workflow failed at step: {result.step}")
                    return project
                    
                logger.info(f"✅ Completed step: {result.step} in {result.execution_time:.2f}s")
            
            # Mark as completed
            project.status = WorkflowStatus.SUCCESS
            project.completed_at = datetime.now()
            
            logger.info(f"🎉 Successfully created viral video: {project.youtube_url}")
            
        except Exception as e:
            project.status = WorkflowStatus.FAILED
            logger.error(f"💥 Workflow engine error: {str(e)}")
            
        return project
    
    async def _generate_script(self, project: VideoProject) -> WorkflowResult:
        """Step 1: Generate viral script using AI"""
        start_time = time.time()
        
        try:
            # Import our existing script generator
            if not self.script_generator:
                from ..generators.script_ai import ScriptAI
                self.script_generator = ScriptAI()
            
            logger.info("🧠 Generating viral script...")
            
            script_data = await self.script_generator.generate_viral_script(
                topic=project.config.topic,
                audience=project.config.audience,
                language=project.config.language,
                max_words=project.config.max_words
            )
            
            project.script = script_data['script']
            project.title = script_data['title']
            project.description = script_data['description']
            
            return WorkflowResult(
                step=WorkflowStep.SCRIPT_GENERATION,
                status=WorkflowStatus.SUCCESS,
                data=script_data,
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.SCRIPT_GENERATION,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _enhance_content(self, project: VideoProject) -> WorkflowResult:
        """Step 2: Enhance content with AI optimization"""
        start_time = time.time()
        
        try:
            if not self.content_enhancer:
                from ..enhancers.content_ai import ContentEnhancerAI
                self.content_enhancer = ContentEnhancerAI()
            
            logger.info("✨ Enhancing content for virality...")
            
            enhanced_data = await self.content_enhancer.enhance_for_virality(
                script=project.script,
                title=project.title,
                topic=project.config.topic
            )
            
            # Update project with enhanced content
            project.title = enhanced_data['enhanced_title']
            project.description = enhanced_data['enhanced_description']
            project.tags = enhanced_data['viral_tags']
            
            return WorkflowResult(
                step=WorkflowStep.CONTENT_ENHANCEMENT,
                status=WorkflowStatus.SUCCESS,
                data=enhanced_data,
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.CONTENT_ENHANCEMENT,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _generate_voice(self, project: VideoProject) -> WorkflowResult:
        """Step 3: Generate voice narration using AI"""
        start_time = time.time()
        
        try:
            if not self.voice_generator:
                from ..video_ai.voice_ai import VoiceAI
                self.voice_generator = VoiceAI()
            
            logger.info("🎙️ Generating AI voice narration...")
            
            voice_file = await self.voice_generator.generate_voice(
                script=project.script,
                style=project.config.voice_style,
                language=project.config.language
            )
            
            project.voice_file = voice_file
            
            return WorkflowResult(
                step=WorkflowStep.VOICE_GENERATION,
                status=WorkflowStatus.SUCCESS,
                data={'voice_file': voice_file},
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.VOICE_GENERATION,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _generate_video(self, project: VideoProject) -> WorkflowResult:
        """Step 4: Generate video using AI"""
        start_time = time.time()
        
        try:
            if not self.video_generator:
                from ..video_ai.video_ai import VideoAI
                self.video_generator = VideoAI()
            
            logger.info("🎬 Generating AI video...")
            
            video_file = await self.video_generator.generate_video(
                script=project.script,
                voice_file=project.voice_file,
                format=project.config.video_format,
                topic=project.config.topic
            )
            
            project.video_file = video_file
            
            return WorkflowResult(
                step=WorkflowStep.VIDEO_GENERATION,
                status=WorkflowStatus.SUCCESS,
                data={'video_file': video_file},
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.VIDEO_GENERATION,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _create_thumbnail(self, project: VideoProject) -> WorkflowResult:
        """Step 5: Create viral thumbnail using AI"""
        start_time = time.time()
        
        try:
            if not self.thumbnail_generator:
                from ..enhancers.thumbnail_ai import ThumbnailAI
                self.thumbnail_generator = ThumbnailAI()
            
            logger.info("🖼️ Creating viral thumbnail...")
            
            thumbnail_file = await self.thumbnail_generator.create_viral_thumbnail(
                title=project.title,
                topic=project.config.topic,
                style=project.config.thumbnail_style
            )
            
            project.thumbnail_file = thumbnail_file
            
            return WorkflowResult(
                step=WorkflowStep.THUMBNAIL_CREATION,
                status=WorkflowStatus.SUCCESS,
                data={'thumbnail_file': thumbnail_file},
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.THUMBNAIL_CREATION,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _optimize_seo(self, project: VideoProject) -> WorkflowResult:
        """Step 6: Optimize for YouTube SEO using AI"""
        start_time = time.time()
        
        try:
            # Skip SEO optimization if disabled
            if not project.config.seo_enabled:
                logger.info("⏭️ SEO optimization disabled, skipping...")
                return WorkflowResult(
                    step=WorkflowStep.SEO_OPTIMIZATION,
                    status=WorkflowStatus.SUCCESS,
                    data={'message': 'SEO optimization skipped (disabled)'},
                    execution_time=time.time() - start_time
                )
            
            if not self.seo_optimizer:
                from ..enhancers.seo_ai import SEOAI
                self.seo_optimizer = SEOAI()
            
            logger.info("📊 Optimizing for YouTube SEO...")
            
            seo_data = await self.seo_optimizer.optimize_for_youtube(
                title=project.title,
                description=project.description,
                tags=project.tags,
                topic=project.config.topic,
                target_audience=project.config.audience,
                language=project.config.language
            )
            
            # Update with SEO-optimized content only if viral optimization is enabled
            if project.config.viral_optimization:
                project.title = seo_data['optimized_title']
                project.description = seo_data['optimized_description']
                project.tags = seo_data['optimized_tags']
                logger.info(f"✅ SEO Score: {seo_data['seo_score']}/100")
            else:
                # Just add SEO data without changing original content
                logger.info("📊 SEO analysis completed (viral optimization disabled)")
            
            return WorkflowResult(
                step=WorkflowStep.SEO_OPTIMIZATION,
                status=WorkflowStatus.SUCCESS,
                data=seo_data,
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            logger.warning(f"⚠️ SEO optimization failed, continuing without SEO: {str(e)}")
            return WorkflowResult(
                step=WorkflowStep.SEO_OPTIMIZATION,
                status=WorkflowStatus.SUCCESS,  # Don't fail the entire workflow
                data={'error': str(e), 'message': 'SEO optimization failed but workflow continues'},
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _upload_youtube(self, project: VideoProject) -> WorkflowResult:
        """Step 7: Upload to YouTube automatically"""
        start_time = time.time()
        
        try:
            if not self.youtube_uploader:
                from ..youtube.youtube_api import YouTubeUploader
                self.youtube_uploader = YouTubeUploader()
            
            logger.info("📺 Uploading to YouTube...")
            
            youtube_url = await self.youtube_uploader.upload_video(
                video_file=project.video_file,
                thumbnail_file=project.thumbnail_file,
                title=project.title,
                description=project.description,
                tags=project.tags
            )
            
            project.youtube_url = youtube_url
            
            return WorkflowResult(
                step=WorkflowStep.YOUTUBE_UPLOAD,
                status=WorkflowStatus.SUCCESS,
                data={'youtube_url': youtube_url},
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.YOUTUBE_UPLOAD,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _setup_analytics(self, project: VideoProject) -> WorkflowResult:
        """Step 8: Setup analytics and monitoring"""
        start_time = time.time()
        
        try:
            if not self.analytics_tracker:
                from ..analytics.analytics_ai import AnalyticsAI
                self.analytics_tracker = AnalyticsAI()
            
            logger.info("📈 Setting up analytics tracking...")
            
            analytics_data = await self.analytics_tracker.setup_tracking(
                youtube_url=project.youtube_url,
                project_id=project.id,
                topic=project.config.topic
            )
            
            return WorkflowResult(
                step=WorkflowStep.ANALYTICS_SETUP,
                status=WorkflowStatus.SUCCESS,
                data=analytics_data,
                execution_time=time.time() - start_time
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.ANALYTICS_SETUP,
                status=WorkflowStatus.FAILED,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    def get_project_status(self, project_id: str) -> Optional[VideoProject]:
        """Get the current status of a video project"""
        return self.projects.get(project_id)
    
    def list_projects(self) -> List[VideoProject]:
        """List all video projects"""
        return list(self.projects.values())
    
    async def cancel_project(self, project_id: str) -> bool:
        """Cancel a running project"""
        if project_id in self.projects:
            self.projects[project_id].status = WorkflowStatus.CANCELLED
            logger.info(f"🛑 Cancelled project {project_id}")
            return True
        return False


# Convenience function for simple usage
async def create_viral_video(topic: str, **kwargs) -> VideoProject:
    """
    Simple function to create a viral video from a topic.
    
    Args:
        topic: The main topic for the video
        **kwargs: Additional configuration options
        
    Returns:
        VideoProject with generated content
    """
    config = VideoConfig(topic=topic, **kwargs)
    engine = ViralVideoWorkflowEngine()
    
    return await engine.create_viral_video(config)


if __name__ == "__main__":
    # Example usage
    async def main():
        config = VideoConfig(
            topic="Les secrets des millionnaires crypto",
            audience="investisseurs débutants",
            language="french",
            max_words=500
        )
        
        engine = ViralVideoWorkflowEngine()
        project = await engine.create_viral_video(config)
        
        print(f"Project Status: {project.status}")
        print(f"YouTube URL: {project.youtube_url}")
    
    # asyncio.run(main())