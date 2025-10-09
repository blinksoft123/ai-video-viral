#!/usr/bin/env python3
"""
Production Workflow Engine - Viral AI Video Automation

Version optimisée pour la production avec:
- Gestion d'erreurs robuste
- Retry logic intelligent
- Monitoring des performances
- Logging professionnel
- Circuit breaker pattern
"""

import asyncio
import logging
import time
import traceback
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import json
import uuid
from pathlib import Path

# Configure professional logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class WorkflowStatus(Enum):
    """Status des étapes du workflow"""
    PENDING = "pending"
    RUNNING = "running" 
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"
    SKIPPED = "skipped"


class WorkflowStep(Enum):
    """Étapes du workflow de génération vidéo"""
    VALIDATION = "validation"
    SCRIPT_GENERATION = "script_generation"
    CONTENT_ENHANCEMENT = "content_enhancement"
    VOICE_GENERATION = "voice_generation"
    VIDEO_GENERATION = "video_generation"
    THUMBNAIL_CREATION = "thumbnail_creation"
    SEO_OPTIMIZATION = "seo_optimization"
    YOUTUBE_UPLOAD = "youtube_upload"
    ANALYTICS_SETUP = "analytics_setup"
    CLEANUP = "cleanup"


@dataclass
class VideoConfig:
    """Configuration complète pour la génération vidéo"""
    # Configuration de base
    topic: str
    audience: str = "tech-savvy young adults"
    language: str = "french"
    duration_target: str = "2-3 minutes"
    max_words: int = 400
    video_format: str = "16:9"
    voice_style: str = "conversational"
    thumbnail_style: str = "eye-catching"
    
    # Configuration SEO
    seo_enabled: bool = True
    target_keywords: List[str] = field(default_factory=list)
    viral_optimization: bool = True
    hashtags_count: int = 5
    competition_analysis: bool = True
    
    # Configuration avancée
    quality_mode: str = "balanced"  # economy, balanced, premium
    retry_failed_steps: bool = True
    max_retries: int = 3
    timeout_per_step: int = 300  # 5 minutes par étape
    
    def __post_init__(self):
        """Validation de la configuration"""
        if not self.topic or len(self.topic.strip()) < 3:
            raise ValueError("Le sujet doit contenir au moins 3 caractères")
        
        if self.max_words < 50 or self.max_words > 2000:
            raise ValueError("Le nombre de mots doit être entre 50 et 2000")
        
        if self.video_format not in ["16:9", "9:16", "1:1"]:
            raise ValueError("Format vidéo non supporté")


@dataclass
class WorkflowResult:
    """Résultat d'une étape du workflow"""
    step: WorkflowStep
    status: WorkflowStatus
    data: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    execution_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)
    retry_count: int = 0
    memory_usage: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Sérialise le résultat en dictionnaire"""
        return {
            'step': self.step.value,
            'status': self.status.value,
            'data': self.data,
            'error': self.error,
            'execution_time': self.execution_time,
            'timestamp': self.timestamp.isoformat(),
            'retry_count': self.retry_count,
            'memory_usage': self.memory_usage
        }


@dataclass
class VideoProject:
    """Projet vidéo complet avec métadonnées étendues"""
    id: str
    config: VideoConfig
    status: WorkflowStatus = WorkflowStatus.PENDING
    results: List[WorkflowResult] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Contenu généré
    script: Optional[str] = None
    voice_file: Optional[str] = None
    video_file: Optional[str] = None
    thumbnail_file: Optional[str] = None
    youtube_url: Optional[str] = None
    
    # Métadonnées SEO
    title: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    seo_score: float = 0.0
    optimized_metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Métriques de performance
    total_execution_time: float = 0.0
    peak_memory_usage: float = 0.0
    api_calls_count: int = 0
    total_cost: float = 0.0
    
    def get_progress(self) -> float:
        """Calcule le pourcentage de progression"""
        if not self.results:
            return 0.0
        
        completed_steps = sum(1 for r in self.results if r.status == WorkflowStatus.SUCCESS)
        total_steps = len(WorkflowStep)
        return (completed_steps / total_steps) * 100
    
    def get_current_step(self) -> Optional[str]:
        """Retourne l'étape en cours"""
        if not self.results:
            return WorkflowStep.VALIDATION.value
        
        last_result = self.results[-1]
        if last_result.status in [WorkflowStatus.RUNNING, WorkflowStatus.RETRYING]:
            return last_result.step.value
        elif last_result.status == WorkflowStatus.SUCCESS:
            # Prochaine étape
            steps = list(WorkflowStep)
            try:
                current_index = steps.index(last_result.step)
                if current_index + 1 < len(steps):
                    return steps[current_index + 1].value
            except (ValueError, IndexError):
                pass
        
        return "completed" if self.status == WorkflowStatus.SUCCESS else "unknown"


class CircuitBreaker:
    """Pattern Circuit Breaker pour éviter les cascades d'erreurs"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half-open
    
    def can_execute(self) -> bool:
        """Vérifie si on peut exécuter une opération"""
        if self.state == "closed":
            return True
        elif self.state == "open":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "half-open"
                return True
            return False
        else:  # half-open
            return True
    
    def record_success(self):
        """Enregistre un succès"""
        self.failure_count = 0
        self.state = "closed"
    
    def record_failure(self):
        """Enregistre un échec"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "open"


class ProductionWorkflowEngine:
    """
    Moteur de workflow optimisé pour la production
    
    Fonctionnalités:
    - Gestion d'erreurs robuste avec retry logic
    - Circuit breaker pour éviter les cascades d'erreurs
    - Monitoring des performances et coûts
    - Logging professionnel
    - Nettoyage automatique des ressources
    """
    
    def __init__(self):
        self.projects: Dict[str, VideoProject] = {}
        self.is_running = False
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        
        # Services IA (lazy loading)
        self._script_generator = None
        self._voice_generator = None
        self._video_generator = None
        self._thumbnail_generator = None
        self._seo_optimizer = None
        self._youtube_uploader = None
        
        # Métriques globales
        self.total_projects_processed = 0
        self.total_errors = 0
        self.average_processing_time = 0.0
        
        logger.info("Production Workflow Engine initialized")
    
    async def create_viral_video(self, config: VideoConfig) -> VideoProject:
        """
        Point d'entrée principal pour créer une vidéo virale
        """
        project_id = str(uuid.uuid4())
        project = VideoProject(id=project_id, config=config)
        
        self.projects[project_id] = project
        project.status = WorkflowStatus.RUNNING
        project.started_at = datetime.now()
        
        logger.info(f"🚀 Starting viral video creation for project {project_id}")
        logger.info(f"📝 Topic: {config.topic}")
        logger.info(f"🎯 SEO enabled: {config.seo_enabled}")
        
        try:
            # Définir les étapes du workflow
            workflow_steps = [
                (WorkflowStep.VALIDATION, self._validate_config),
                (WorkflowStep.SCRIPT_GENERATION, self._generate_script),
                (WorkflowStep.CONTENT_ENHANCEMENT, self._enhance_content),
                (WorkflowStep.VOICE_GENERATION, self._generate_voice),
                (WorkflowStep.VIDEO_GENERATION, self._generate_video),
                (WorkflowStep.THUMBNAIL_CREATION, self._create_thumbnail),
                (WorkflowStep.SEO_OPTIMIZATION, self._optimize_seo),
                (WorkflowStep.YOUTUBE_UPLOAD, self._upload_youtube),
                (WorkflowStep.ANALYTICS_SETUP, self._setup_analytics),
                (WorkflowStep.CLEANUP, self._cleanup_resources)
            ]
            
            # Exécuter chaque étape avec retry logic
            for step, step_func in workflow_steps:
                result = await self._execute_step_with_retry(project, step, step_func)
                project.results.append(result)
                
                if result.status == WorkflowStatus.FAILED:
                    project.status = WorkflowStatus.FAILED
                    logger.error(f"❌ Workflow failed at step: {step.value}")
                    break
                elif result.status == WorkflowStatus.SKIPPED:
                    logger.info(f"⏭️ Skipped step: {step.value}")
                else:
                    logger.info(f"✅ Completed step: {step.value} in {result.execution_time:.2f}s")
            
            # Finaliser le projet
            if project.status == WorkflowStatus.RUNNING:
                project.status = WorkflowStatus.SUCCESS
                project.completed_at = datetime.now()
                project.total_execution_time = (project.completed_at - project.started_at).total_seconds()
                
                logger.info(f"🎉 Successfully created viral video: {project.youtube_url}")
                logger.info(f"⏱️ Total execution time: {project.total_execution_time:.1f}s")
                logger.info(f"📊 SEO Score: {project.seo_score}/100")
        
        except Exception as e:
            project.status = WorkflowStatus.FAILED
            logger.error(f"💥 Critical workflow error: {str(e)}")
            logger.error(traceback.format_exc())
        
        finally:
            self.total_projects_processed += 1
            if project.status == WorkflowStatus.FAILED:
                self.total_errors += 1
        
        return project
    
    async def _execute_step_with_retry(
        self, 
        project: VideoProject, 
        step: WorkflowStep, 
        step_func: Callable
    ) -> WorkflowResult:
        """
        Exécute une étape avec logic de retry et circuit breaker
        """
        max_retries = project.config.max_retries if project.config.retry_failed_steps else 0
        retry_count = 0
        
        # Vérifier le circuit breaker
        breaker_key = step.value
        if breaker_key not in self.circuit_breakers:
            self.circuit_breakers[breaker_key] = CircuitBreaker()
        
        circuit_breaker = self.circuit_breakers[breaker_key]
        
        while retry_count <= max_retries:
            if not circuit_breaker.can_execute():
                logger.warning(f"🔌 Circuit breaker open for step {step.value}, skipping")
                return WorkflowResult(
                    step=step,
                    status=WorkflowStatus.SKIPPED,
                    error="Circuit breaker open",
                    retry_count=retry_count
                )
            
            start_time = time.time()
            
            try:
                logger.info(f"🔄 Executing step {step.value} (attempt {retry_count + 1})")
                
                if retry_count > 0:
                    project.results.append(WorkflowResult(
                        step=step,
                        status=WorkflowStatus.RETRYING,
                        retry_count=retry_count
                    ))
                
                # Exécuter l'étape avec timeout
                result = await asyncio.wait_for(
                    step_func(project),
                    timeout=project.config.timeout_per_step
                )
                
                result.execution_time = time.time() - start_time
                result.retry_count = retry_count
                
                circuit_breaker.record_success()
                return result
                
            except asyncio.TimeoutError:
                error_msg = f"Timeout after {project.config.timeout_per_step}s"
                logger.error(f"⏰ Step {step.value} timed out")
                
            except Exception as e:
                error_msg = str(e)
                logger.error(f"❌ Step {step.value} failed: {error_msg}")
                if retry_count == 0:  # Log détaillé seulement au premier échec
                    logger.error(traceback.format_exc())
            
            retry_count += 1
            circuit_breaker.record_failure()
            
            if retry_count <= max_retries:
                backoff_time = min(2 ** retry_count, 60)  # Exponential backoff, max 60s
                logger.info(f"🔁 Retrying step {step.value} in {backoff_time}s...")
                await asyncio.sleep(backoff_time)
        
        # Tous les retries ont échoué
        return WorkflowResult(
            step=step,
            status=WorkflowStatus.FAILED,
            error=error_msg,
            execution_time=time.time() - start_time,
            retry_count=retry_count - 1
        )
    
    # Étapes du workflow optimisées pour la production
    
    async def _validate_config(self, project: VideoProject) -> WorkflowResult:
        """Validation de la configuration"""
        try:
            config = project.config
            
            # Validations de base déjà faites dans __post_init__
            
            # Validations avancées
            if config.quality_mode not in ["economy", "balanced", "premium"]:
                raise ValueError("Quality mode must be: economy, balanced, or premium")
            
            # Vérifier les APIs disponibles selon le mode qualité
            required_apis = []
            if config.quality_mode in ["balanced", "premium"]:
                required_apis.extend(["openai", "elevenlabs"])
            if config.quality_mode == "premium":
                required_apis.append("synthesia")
            
            # Validation SEO
            if config.seo_enabled and not config.topic:
                raise ValueError("SEO optimization requires a valid topic")
            
            return WorkflowResult(
                step=WorkflowStep.VALIDATION,
                status=WorkflowStatus.SUCCESS,
                data={
                    "validated_config": {
                        "topic": config.topic,
                        "quality_mode": config.quality_mode,
                        "seo_enabled": config.seo_enabled,
                        "required_apis": required_apis
                    }
                }
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.VALIDATION,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _generate_script(self, project: VideoProject) -> WorkflowResult:
        """Génération du script viral"""
        try:
            # Import et initialisation lazy
            if not self._script_generator:
                try:
                    from ..generators.script_ai import ScriptAI
                    self._script_generator = ScriptAI()
                except ImportError:
                    # Fallback pour demo sans APIs
                    logger.warning("ScriptAI not available, using mock generator")
                    self._script_generator = self._create_mock_script_generator()
            
            logger.info("🧠 Generating viral script...")
            
            script_data = await self._script_generator.generate_viral_script(
                topic=project.config.topic,
                audience=project.config.audience,
                language=project.config.language,
                max_words=project.config.max_words
            )
            
            # Mise à jour du projet
            project.script = script_data.get('script', f"Script viral sur {project.config.topic}")
            project.title = script_data.get('title', f"Découvrez {project.config.topic}")
            project.description = script_data.get('description', f"Une vidéo passionnante sur {project.config.topic}")
            
            project.api_calls_count += 1
            project.total_cost += script_data.get('cost', 0.05)
            
            return WorkflowResult(
                step=WorkflowStep.SCRIPT_GENERATION,
                status=WorkflowStatus.SUCCESS,
                data=script_data
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.SCRIPT_GENERATION,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _enhance_content(self, project: VideoProject) -> WorkflowResult:
        """Amélioration du contenu pour la viralité"""
        try:
            if not self._content_enhancer:
                try:
                    from ..enhancers.content_ai import ContentEnhancerAI
                    self._content_enhancer = ContentEnhancerAI()
                except ImportError:
                    logger.warning("ContentEnhancerAI not available, using mock enhancer")
                    self._content_enhancer = self._create_mock_content_enhancer()
            
            logger.info("✨ Enhancing content for virality...")
            
            enhanced_data = await self._content_enhancer.enhance_for_virality(
                script=project.script,
                title=project.title,
                topic=project.config.topic
            )
            
            # Mise à jour avec contenu amélioré
            project.title = enhanced_data.get('enhanced_title', project.title)
            project.description = enhanced_data.get('enhanced_description', project.description)
            project.tags = enhanced_data.get('viral_tags', [])
            
            project.api_calls_count += 1
            project.total_cost += enhanced_data.get('cost', 0.01)
            
            return WorkflowResult(
                step=WorkflowStep.CONTENT_ENHANCEMENT,
                status=WorkflowStatus.SUCCESS,
                data=enhanced_data
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.CONTENT_ENHANCEMENT,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _generate_voice(self, project: VideoProject) -> WorkflowResult:
        """Génération de la narration vocale"""
        try:
            if not self._voice_generator:
                try:
                    from ..video_ai.voice_ai import VoiceAI
                    self._voice_generator = VoiceAI()
                except ImportError:
                    logger.warning("VoiceAI not available, using mock generator")
                    self._voice_generator = self._create_mock_voice_generator()
            
            logger.info("🎙️ Generating AI voice narration...")
            
            voice_file = await self._voice_generator.generate_voice(
                script=project.script,
                style=project.config.voice_style,
                language=project.config.language
            )
            
            project.voice_file = voice_file
            project.api_calls_count += 1
            project.total_cost += 0.58  # ElevenLabs approximate cost
            
            return WorkflowResult(
                step=WorkflowStep.VOICE_GENERATION,
                status=WorkflowStatus.SUCCESS,
                data={'voice_file': voice_file}
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.VOICE_GENERATION,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _generate_video(self, project: VideoProject) -> WorkflowResult:
        """Génération de la vidéo"""
        try:
            if not self._video_generator:
                try:
                    from ..video_ai.video_ai import VideoAI
                    self._video_generator = VideoAI()
                except ImportError:
                    logger.warning("VideoAI not available, using mock generator")
                    self._video_generator = self._create_mock_video_generator()
            
            logger.info("🎬 Generating AI video...")
            
            video_file = await self._video_generator.generate_video(
                script=project.script,
                voice_file=project.voice_file,
                format=project.config.video_format,
                topic=project.config.topic,
                quality_mode=project.config.quality_mode
            )
            
            project.video_file = video_file
            project.api_calls_count += 1
            
            # Coût variable selon la qualité
            cost_map = {"economy": 6.0, "balanced": 30.0, "premium": 90.0}
            project.total_cost += cost_map.get(project.config.quality_mode, 30.0)
            
            return WorkflowResult(
                step=WorkflowStep.VIDEO_GENERATION,
                status=WorkflowStatus.SUCCESS,
                data={'video_file': video_file, 'quality': project.config.quality_mode}
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.VIDEO_GENERATION,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _create_thumbnail(self, project: VideoProject) -> WorkflowResult:
        """Création de la miniature virale"""
        try:
            if not self._thumbnail_generator:
                try:
                    from ..enhancers.thumbnail_ai import ThumbnailAI
                    self._thumbnail_generator = ThumbnailAI()
                except ImportError:
                    logger.warning("ThumbnailAI not available, using mock generator")
                    self._thumbnail_generator = self._create_mock_thumbnail_generator()
            
            logger.info("🖼️ Creating viral thumbnail...")
            
            thumbnail_file = await self._thumbnail_generator.create_viral_thumbnail(
                title=project.title,
                topic=project.config.topic,
                style=project.config.thumbnail_style
            )
            
            project.thumbnail_file = thumbnail_file
            project.api_calls_count += 1
            project.total_cost += 0.04  # DALL-E cost
            
            return WorkflowResult(
                step=WorkflowStep.THUMBNAIL_CREATION,
                status=WorkflowStatus.SUCCESS,
                data={'thumbnail_file': thumbnail_file}
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.THUMBNAIL_CREATION,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _optimize_seo(self, project: VideoProject) -> WorkflowResult:
        """Optimisation SEO - NOUVELLE ÉTAPE CLÉE"""
        try:
            # Skip si SEO désactivé
            if not project.config.seo_enabled:
                logger.info("⏭️ SEO optimization disabled, skipping...")
                return WorkflowResult(
                    step=WorkflowStep.SEO_OPTIMIZATION,
                    status=WorkflowStatus.SKIPPED,
                    data={'message': 'SEO optimization disabled'}
                )
            
            if not self._seo_optimizer:
                from ..enhancers.seo_ai import SEOAI
                self._seo_optimizer = SEOAI()
            
            logger.info("📊 Optimizing for YouTube SEO...")
            
            seo_data = await self._seo_optimizer.optimize_for_youtube(
                title=project.title,
                description=project.description,
                tags=project.tags,
                topic=project.config.topic,
                target_audience=project.config.audience,
                language=project.config.language
            )
            
            # Mise à jour avec contenu SEO optimisé
            if project.config.viral_optimization:
                project.title = seo_data['optimized_title']
                project.description = seo_data['optimized_description']
                project.tags = seo_data['optimized_tags']
                logger.info(f"✅ SEO Score: {seo_data['seo_score']}/100")
            else:
                logger.info("📊 SEO analysis completed (viral optimization disabled)")
            
            # Stocker les métriques SEO
            project.seo_score = seo_data['seo_score']
            project.optimized_metadata = {
                'primary_keywords': seo_data['primary_keywords'],
                'secondary_keywords': seo_data['secondary_keywords'],
                'hashtags': seo_data['hashtags'],
                'improvements': seo_data['improvements']
            }
            
            project.api_calls_count += 1
            project.total_cost += 0.02  # Coût processing SEO
            
            return WorkflowResult(
                step=WorkflowStep.SEO_OPTIMIZATION,
                status=WorkflowStatus.SUCCESS,
                data=seo_data
            )
            
        except Exception as e:
            logger.warning(f"⚠️ SEO optimization failed, continuing without SEO: {str(e)}")
            return WorkflowResult(
                step=WorkflowStep.SEO_OPTIMIZATION,
                status=WorkflowStatus.SUCCESS,  # Ne pas faire échouer le workflow
                data={'error': str(e), 'message': 'SEO optimization failed but workflow continues'},
                error=str(e)
            )
    
    async def _upload_youtube(self, project: VideoProject) -> WorkflowResult:
        """Upload vers YouTube"""
        try:
            if not self._youtube_uploader:
                try:
                    from ..youtube.youtube_api import YouTubeUploader
                    self._youtube_uploader = YouTubeUploader()
                except ImportError:
                    logger.warning("YouTubeUploader not available, using mock uploader")
                    self._youtube_uploader = self._create_mock_youtube_uploader()
            
            logger.info("📺 Uploading to YouTube...")
            
            youtube_url = await self._youtube_uploader.upload_video(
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
                data={'youtube_url': youtube_url}
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.YOUTUBE_UPLOAD,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _setup_analytics(self, project: VideoProject) -> WorkflowResult:
        """Configuration des analytics"""
        try:
            logger.info("📈 Setting up analytics...")
            
            # Mock analytics setup
            analytics_data = {
                'tracking_enabled': True,
                'seo_metrics': {
                    'title_optimization': project.seo_score,
                    'keywords': project.optimized_metadata.get('primary_keywords', []),
                    'hashtags': project.optimized_metadata.get('hashtags', [])
                },
                'performance_metrics': {
                    'execution_time': project.total_execution_time,
                    'api_calls': project.api_calls_count,
                    'total_cost': project.total_cost
                }
            }
            
            return WorkflowResult(
                step=WorkflowStep.ANALYTICS_SETUP,
                status=WorkflowStatus.SUCCESS,
                data=analytics_data
            )
            
        except Exception as e:
            return WorkflowResult(
                step=WorkflowStep.ANALYTICS_SETUP,
                status=WorkflowStatus.FAILED,
                error=str(e)
            )
    
    async def _cleanup_resources(self, project: VideoProject) -> WorkflowResult:
        """Nettoyage des ressources temporaires"""
        try:
            logger.info("🧹 Cleaning up temporary resources...")
            
            cleanup_data = {
                'temp_files_cleaned': 0,
                'memory_freed': 0,
                'final_project_size': 0
            }
            
            # TODO: Implémenter le nettoyage réel des fichiers temporaires
            
            return WorkflowResult(
                step=WorkflowStep.CLEANUP,
                status=WorkflowStatus.SUCCESS,
                data=cleanup_data
            )
            
        except Exception as e:
            # Le cleanup ne doit jamais faire échouer le workflow
            logger.warning(f"⚠️ Cleanup failed: {str(e)}")
            return WorkflowResult(
                step=WorkflowStep.CLEANUP,
                status=WorkflowStatus.SUCCESS,
                data={'error': str(e)},
                error=str(e)
            )
    
    # Mock generators pour la démo
    
    def _create_mock_script_generator(self):
        """Générateur de script mock pour demo"""
        class MockScriptAI:
            async def generate_viral_script(self, topic, audience, language, max_words):
                await asyncio.sleep(1)  # Simulate API call
                return {
                    'script': f"Dans cette vidéo incroyable sur {topic}, vous allez découvrir des secrets que personne ne connaît ! Abonnez-vous pour plus de contenu exclusif sur {topic}.",
                    'title': f"Cette Astuce {topic} Va Changer Votre Vie",
                    'description': f"Découvrez les secrets de {topic} dans cette vidéo exclusive !",
                    'cost': 0.05
                }
        return MockScriptAI()
    
    def _create_mock_content_enhancer(self):
        """Enhancer de contenu mock"""
        class MockContentEnhancer:
            async def enhance_for_virality(self, script, title, topic):
                await asyncio.sleep(0.5)
                return {
                    'enhanced_title': f"5 Secrets de {topic} Que Personne Ne Connaît",
                    'enhanced_description': f"🔥 Découvrez les secrets cachés de {topic} ! Cette vidéo va changer votre vision...",
                    'viral_tags': [topic.lower(), 'secrets', 'astuce', 'viral', 'français'],
                    'cost': 0.01
                }
        return MockContentEnhancer()
    
    def _create_mock_voice_generator(self):
        """Générateur de voix mock"""
        class MockVoiceAI:
            async def generate_voice(self, script, style, language):
                await asyncio.sleep(2)
                return f"mock_voice_{int(time.time())}.mp3"
        return MockVoiceAI()
    
    def _create_mock_video_generator(self):
        """Générateur de vidéo mock"""
        class MockVideoAI:
            async def generate_video(self, script, voice_file, format, topic, quality_mode="balanced"):
                await asyncio.sleep(3)
                return f"mock_video_{quality_mode}_{int(time.time())}.mp4"
        return MockVideoAI()
    
    def _create_mock_thumbnail_generator(self):
        """Générateur de miniature mock"""
        class MockThumbnailAI:
            async def create_viral_thumbnail(self, title, topic, style):
                await asyncio.sleep(1)
                return f"mock_thumbnail_{int(time.time())}.jpg"
        return MockThumbnailAI()
    
    def _create_mock_youtube_uploader(self):
        """Uploader YouTube mock"""
        class MockYouTubeUploader:
            async def upload_video(self, video_file, thumbnail_file, title, description, tags):
                await asyncio.sleep(2)
                return f"https://youtube.com/watch?v=mock_video_{int(time.time())}"
        return MockYouTubeUploader()
    
    def get_project_status(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Récupère le statut d'un projet"""
        project = self.projects.get(project_id)
        if not project:
            return None
        
        return {
            'id': project.id,
            'status': project.status.value,
            'progress': project.get_progress(),
            'current_step': project.get_current_step(),
            'execution_time': project.total_execution_time,
            'seo_score': project.seo_score,
            'total_cost': project.total_cost,
            'api_calls': project.api_calls_count,
            'youtube_url': project.youtube_url,
            'created_at': project.created_at.isoformat(),
            'results': [r.to_dict() for r in project.results]
        }
    
    def get_engine_stats(self) -> Dict[str, Any]:
        """Statistiques du moteur"""
        return {
            'total_projects': self.total_projects_processed,
            'active_projects': len([p for p in self.projects.values() if p.status == WorkflowStatus.RUNNING]),
            'success_rate': (self.total_projects_processed - self.total_errors) / max(self.total_projects_processed, 1) * 100,
            'average_processing_time': self.average_processing_time,
            'circuit_breaker_status': {k: v.state for k, v in self.circuit_breakers.items()}
        }


# Factory function pour créer le moteur
def create_production_engine() -> ProductionWorkflowEngine:
    """Crée une instance du moteur de production"""
    return ProductionWorkflowEngine()