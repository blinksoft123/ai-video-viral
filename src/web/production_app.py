#!/usr/bin/env python3
"""
Production Web Application - Viral AI Video Automation

Interface web optimisée pour la production avec:
- Interface moderne et responsive
- Démonstration en temps réel des fonctionnalités SEO
- Monitoring des performances
- API complète pour intégration
"""

import asyncio
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import json
import uuid

# FastAPI imports
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import production workflow engine
from workflow.production_engine import (
    ProductionWorkflowEngine,
    VideoConfig,
    WorkflowStatus,
    create_production_engine
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Viral AI Video Automation - Production",
    description="Système de génération automatique de vidéos virales avec optimisation SEO",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global workflow engine
workflow_engine = create_production_engine()

# WebSocket connections for real-time updates
websocket_connections: Dict[str, WebSocket] = {}

# Static files and templates
templates_dir = Path(__file__).parent / "templates"
static_dir = Path(__file__).parent / "static"

templates_dir.mkdir(exist_ok=True)
static_dir.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)


# Pydantic models
class ProductionVideoRequest(BaseModel):
    """Requête de génération vidéo pour production"""
    # Configuration de base
    topic: str = Field(..., min_length=3, max_length=200, description="Sujet de la vidéo")
    audience: str = Field(default="tech-savvy young adults", max_length=100)
    language: str = Field(default="french", pattern="^(french|english)$")
    duration_target: str = Field(default="2-3 minutes", max_length=50)
    max_words: int = Field(default=400, ge=50, le=2000)
    video_format: str = Field(default="16:9", pattern="^(16:9|9:16|1:1)$")
    voice_style: str = Field(default="conversational", max_length=50)
    thumbnail_style: str = Field(default="eye-catching", max_length=50)
    
    # Configuration SEO
    seo_enabled: bool = Field(default=True, description="Activer l'optimisation SEO")
    target_keywords: List[str] = Field(default=[], description="Mots-clés ciblés")
    viral_optimization: bool = Field(default=True, description="Optimisation virale")
    hashtags_count: int = Field(default=5, ge=1, le=10)
    competition_analysis: bool = Field(default=True)
    
    # Configuration avancée
    quality_mode: str = Field(default="balanced", pattern="^(economy|balanced|premium)$")
    retry_failed_steps: bool = Field(default=True)
    max_retries: int = Field(default=3, ge=0, le=10)
    timeout_per_step: int = Field(default=300, ge=60, le=1800)


class ProjectStatusResponse(BaseModel):
    """Réponse de statut de projet"""
    id: str
    status: str
    progress: float
    current_step: str
    execution_time: float
    seo_score: float
    total_cost: float
    api_calls: int
    youtube_url: Optional[str]
    created_at: str
    optimized_metadata: Dict[str, Any] = {}
    results: List[Dict[str, Any]] = []


# Routes principales

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Page d'accueil principale avec authentification"""
    return templates.TemplateResponse("home.html", {"request": request})

@app.get("/create-video", response_class=HTMLResponse)
async def create_video_page(request: Request):
    """Page de création de vidéo (ancienne interface)"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Dashboard de monitoring des projets"""
    return HTMLResponse(content=get_dashboard_html())


@app.get("/seo-demo", response_class=HTMLResponse)
async def seo_demo(request: Request):
    """Page de démonstration SEO interactive"""
    return HTMLResponse(content=get_seo_demo_html())


# API Routes

@app.post("/api/v2/create-video", response_model=Dict[str, Any])
async def create_video_v2(
    video_request: ProductionVideoRequest,
    background_tasks: BackgroundTasks
):
    """
    Créer une vidéo virale avec le moteur de production optimisé
    """
    try:
        # Générer ID de projet
        project_id = str(uuid.uuid4())
        
        logger.info(f"🚀 Creating video project {project_id}")
        logger.info(f"📝 Topic: {video_request.topic}")
        logger.info(f"🎯 SEO enabled: {video_request.seo_enabled}")
        
        # Créer la configuration
        config = VideoConfig(
            topic=video_request.topic,
            audience=video_request.audience,
            language=video_request.language,
            duration_target=video_request.duration_target,
            max_words=video_request.max_words,
            video_format=video_request.video_format,
            voice_style=video_request.voice_style,
            thumbnail_style=video_request.thumbnail_style,
            # SEO
            seo_enabled=video_request.seo_enabled,
            target_keywords=video_request.target_keywords,
            viral_optimization=video_request.viral_optimization,
            hashtags_count=video_request.hashtags_count,
            competition_analysis=video_request.competition_analysis,
            # Avancé
            quality_mode=video_request.quality_mode,
            retry_failed_steps=video_request.retry_failed_steps,
            max_retries=video_request.max_retries,
            timeout_per_step=video_request.timeout_per_step
        )
        
        # Lancer la création en arrière-plan avec WebSocket updates
        background_tasks.add_task(process_video_with_updates, project_id, config)
        
        return {
            "success": True,
            "project_id": project_id,
            "message": "Création de vidéo lancée avec optimisation SEO",
            "estimated_time": f"{config.timeout_per_step * 10 // 60}-{config.timeout_per_step * 10 // 60 + 5} minutes",
            "status_url": f"/api/v2/projects/{project_id}",
            "websocket_url": f"ws://localhost:8000/ws/{project_id}"
        }
        
    except Exception as e:
        logger.error(f"💥 Failed to create video project: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v2/projects/{project_id}", response_model=ProjectStatusResponse)
async def get_project_v2(project_id: str):
    """Récupérer le statut d'un projet"""
    try:
        status = workflow_engine.get_project_status(project_id)
        if not status:
            raise HTTPException(status_code=404, detail="Projet non trouvé")
        
        return ProjectStatusResponse(**status)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 Failed to get project status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v2/analyze-seo")
async def analyze_seo_v2(request: Dict[str, Any]):
    """Analyser et optimiser le SEO d'un contenu"""
    try:
        # Import SEO AI
        from enhancers.seo_ai import SEOAI
        seo_ai = SEOAI()
        
        # Validation des paramètres
        required_fields = ['title', 'topic']
        for field in required_fields:
            if field not in request:
                raise HTTPException(status_code=400, detail=f"Champ requis manquant: {field}")
        
        # Optimisation SEO
        seo_results = await seo_ai.optimize_for_youtube(
            title=request['title'],
            description=request.get('description', ''),
            tags=request.get('tags', []),
            topic=request['topic'],
            target_audience=request.get('target_audience', 'audience francophone'),
            language=request.get('language', 'french')
        )
        
        return {
            "success": True,
            "original_content": {
                "title": request['title'],
                "description": request.get('description', ''),
                "tags": request.get('tags', [])
            },
            "optimized_content": {
                "title": seo_results['optimized_title'],
                "description": seo_results['optimized_description'],
                "tags": seo_results['optimized_tags']
            },
            "seo_analysis": {
                "score": seo_results['seo_score'],
                "primary_keywords": seo_results['primary_keywords'],
                "secondary_keywords": seo_results['secondary_keywords'],
                "hashtags": seo_results['hashtags'],
                "improvements": seo_results['improvements']
            }
        }
        
    except Exception as e:
        logger.error(f"💥 SEO analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Échec de l'analyse SEO: {str(e)}")


@app.get("/api/v2/engine/stats")
async def get_engine_stats():
    """Statistiques du moteur de production"""
    return workflow_engine.get_engine_stats()


@app.get("/api/v2/projects")
async def list_projects(limit: int = 10, offset: int = 0):
    """Lister les projets récents"""
    projects = []
    for project_id, project in list(workflow_engine.projects.items())[offset:offset + limit]:
        status = workflow_engine.get_project_status(project_id)
        if status:
            projects.append({
                "id": project_id,
                "topic": project.config.topic,
                "status": status['status'],
                "progress": status['progress'],
                "seo_score": status['seo_score'],
                "created_at": status['created_at']
            })
    
    return {
        "projects": projects,
        "total": len(workflow_engine.projects),
        "limit": limit,
        "offset": offset
    }


# WebSocket pour updates en temps réel

@app.websocket("/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    """WebSocket pour updates en temps réel du projet"""
    await websocket.accept()
    websocket_connections[project_id] = websocket
    
    try:
        # Envoyer le statut initial
        initial_status = workflow_engine.get_project_status(project_id)
        if initial_status:
            await websocket.send_json({
                "type": "status_update",
                "data": initial_status
            })
        
        # Maintenir la connexion
        while True:
            try:
                # Ping pour maintenir la connexion
                await websocket.receive_text()
            except WebSocketDisconnect:
                break
                
    except Exception as e:
        logger.error(f"WebSocket error for project {project_id}: {str(e)}")
    finally:
        if project_id in websocket_connections:
            del websocket_connections[project_id]


# Background task pour traitement avec WebSocket updates

async def process_video_with_updates(project_id: str, config: VideoConfig):
    """Traiter une vidéo avec updates WebSocket en temps réel"""
    try:
        # Créer la vidéo avec le moteur de production
        project = await workflow_engine.create_viral_video(config)
        
        # Envoyer des updates via WebSocket pendant le traitement
        if project_id in websocket_connections:
            websocket = websocket_connections[project_id]
            
            try:
                # Update final
                final_status = workflow_engine.get_project_status(project.id)
                await websocket.send_json({
                    "type": "completion",
                    "data": final_status
                })
            except Exception as e:
                logger.error(f"Failed to send WebSocket update: {str(e)}")
    
    except Exception as e:
        logger.error(f"Failed to process video {project_id}: {str(e)}")
        
        # Envoyer erreur via WebSocket
        if project_id in websocket_connections:
            try:
                await websocket_connections[project_id].send_json({
                    "type": "error",
                    "data": {"error": str(e)}
                })
            except:
                pass


# HTML Templates

def get_home_page_html() -> str:
    """Page d'accueil avec démo interactive"""
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Viral AI Video Automation - Production</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js" defer></script>
        <style>
            .gradient-bg { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
            .glass { backdrop-filter: blur(10px); background: rgba(255, 255, 255, 0.1); }
        </style>
    </head>
    <body class="gradient-bg min-h-screen">
        <div class="container mx-auto px-4 py-8" x-data="videoApp()">
            <!-- Header -->
            <div class="text-center mb-12">
                <h1 class="text-5xl font-bold text-white mb-4">🚀 Viral AI Video Automation</h1>
                <p class="text-xl text-white/80 mb-2">Génération automatique de vidéos virales avec optimisation SEO</p>
                <p class="text-lg text-white/60">Version Production - Powered by AI</p>
            </div>

            <!-- Main Form -->
            <div class="max-w-4xl mx-auto glass rounded-3xl p-8 mb-8">
                <form @submit.prevent="createVideo()" class="space-y-6">
                    <!-- Topic -->
                    <div>
                        <label class="block text-white font-semibold mb-2">📝 Sujet de la vidéo</label>
                        <input 
                            x-model="form.topic" 
                            type="text" 
                            placeholder="Ex: Les 5 meilleures stratégies d'IA pour 2024"
                            class="w-full p-4 rounded-xl bg-white/20 text-white placeholder-white/60 border-2 border-white/30 focus:border-white/60 focus:outline-none"
                            required
                        >
                    </div>

                    <!-- Configuration Grid -->
                    <div class="grid md:grid-cols-2 gap-6">
                        <div>
                            <label class="block text-white font-semibold mb-2">👥 Audience cible</label>
                            <input 
                                x-model="form.audience"
                                type="text" 
                                placeholder="Ex: jeunes entrepreneurs"
                                class="w-full p-3 rounded-lg bg-white/20 text-white placeholder-white/60 border border-white/30"
                            >
                        </div>
                        <div>
                            <label class="block text-white font-semibold mb-2">🎨 Mode qualité</label>
                            <select 
                                x-model="form.quality_mode"
                                class="w-full p-3 rounded-lg bg-white/20 text-white border border-white/30"
                            >
                                <option value="economy">Economy (Stock footage)</option>
                                <option value="balanced">Balanced (Mix IA/Stock)</option>
                                <option value="premium">Premium (Full IA)</option>
                            </select>
                        </div>
                    </div>

                    <!-- SEO Section -->
                    <div class="bg-white/10 rounded-xl p-6">
                        <h3 class="text-white font-bold text-lg mb-4">📊 Configuration SEO</h3>
                        <div class="grid md:grid-cols-2 gap-4">
                            <div>
                                <label class="flex items-center text-white">
                                    <input 
                                        x-model="form.seo_enabled" 
                                        type="checkbox" 
                                        class="mr-2 rounded"
                                    >
                                    Optimisation SEO automatique
                                </label>
                            </div>
                            <div>
                                <label class="flex items-center text-white">
                                    <input 
                                        x-model="form.viral_optimization" 
                                        type="checkbox" 
                                        class="mr-2 rounded"
                                    >
                                    Optimisation virale
                                </label>
                            </div>
                        </div>
                        <div class="mt-4">
                            <label class="block text-white font-semibold mb-2">🔑 Mots-clés ciblés (optionnel)</label>
                            <input 
                                x-model="form.keywords_input"
                                type="text" 
                                placeholder="Ex: IA, productivité, automation (séparés par des virgules)"
                                class="w-full p-3 rounded-lg bg-white/20 text-white placeholder-white/60 border border-white/30"
                            >
                        </div>
                    </div>

                    <!-- Submit Button -->
                    <button 
                        type="submit" 
                        :disabled="isLoading"
                        class="w-full py-4 px-8 bg-gradient-to-r from-purple-600 to-pink-600 text-white font-bold rounded-xl hover:from-purple-700 hover:to-pink-700 transition-all duration-300 disabled:opacity-50"
                    >
                        <span x-show="!isLoading">🎬 Créer ma vidéo virale avec SEO</span>
                        <span x-show="isLoading">⏳ Génération en cours...</span>
                    </button>
                </form>
            </div>

            <!-- Results Section -->
            <div x-show="project" class="max-w-4xl mx-auto">
                <!-- Progress -->
                <div x-show="project && project.status === 'running'" class="glass rounded-xl p-6 mb-6">
                    <h3 class="text-white font-bold text-lg mb-4">📊 Progression du projet</h3>
                    <div class="bg-white/20 rounded-full h-4 mb-2">
                        <div 
                            class="bg-gradient-to-r from-green-400 to-blue-500 h-4 rounded-full transition-all duration-500" 
                            :style="`width: ${project.progress || 0}%`"
                        ></div>
                    </div>
                    <p class="text-white/80">
                        <span x-text="`${Math.round(project.progress || 0)}%`"></span> - 
                        <span x-text="project.current_step || 'Initialisation'"></span>
                    </p>
                </div>

                <!-- SEO Results -->
                <div x-show="project && project.seo_score > 0" class="glass rounded-xl p-6 mb-6">
                    <h3 class="text-white font-bold text-lg mb-4">🎯 Résultats SEO</h3>
                    <div class="grid md:grid-cols-3 gap-4">
                        <div class="text-center">
                            <div class="text-3xl font-bold text-green-400" x-text="`${project.seo_score}/100`"></div>
                            <div class="text-white/60">Score SEO</div>
                        </div>
                        <div class="text-center">
                            <div class="text-3xl font-bold text-blue-400" x-text="`$${project.total_cost?.toFixed(2) || '0.00'}`"></div>
                            <div class="text-white/60">Coût total</div>
                        </div>
                        <div class="text-center">
                            <div class="text-3xl font-bold text-purple-400" x-text="`${Math.round(project.execution_time || 0)}s`"></div>
                            <div class="text-white/60">Temps d'exécution</div>
                        </div>
                    </div>
                </div>

                <!-- Final Results -->
                <div x-show="project && project.status === 'success'" class="glass rounded-xl p-6">
                    <h3 class="text-white font-bold text-lg mb-4">🎉 Vidéo créée avec succès !</h3>
                    <div x-show="project.youtube_url" class="mb-4">
                        <a :href="project.youtube_url" target="_blank" class="inline-block bg-red-600 text-white px-6 py-3 rounded-lg hover:bg-red-700 transition-colors">
                            📺 Voir sur YouTube
                        </a>
                    </div>
                    <div class="text-white/80">
                        <p>✅ Optimisation SEO appliquée</p>
                        <p>✅ Contenu viral généré</p>
                        <p>✅ Upload YouTube automatique</p>
                    </div>
                </div>
            </div>
        </div>

        <script>
            function videoApp() {
                return {
                    isLoading: false,
                    project: null,
                    websocket: null,
                    form: {
                        topic: '',
                        audience: 'jeunes entrepreneurs',
                        quality_mode: 'balanced',
                        seo_enabled: true,
                        viral_optimization: true,
                        keywords_input: ''
                    },

                    async createVideo() {
                        this.isLoading = true;
                        try {
                            const target_keywords = this.form.keywords_input 
                                ? this.form.keywords_input.split(',').map(k => k.trim())
                                : [];

                            const response = await fetch('/api/v2/create-video', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                    ...this.form,
                                    target_keywords
                                })
                            });

                            const result = await response.json();
                            
                            if (result.success) {
                                this.connectWebSocket(result.project_id);
                                this.pollStatus(result.project_id);
                            } else {
                                alert('Erreur: ' + result.message);
                            }
                        } catch (error) {
                            alert('Erreur: ' + error.message);
                        } finally {
                            this.isLoading = false;
                        }
                    },

                    connectWebSocket(projectId) {
                        const wsUrl = `ws://localhost:8000/ws/${projectId}`;
                        this.websocket = new WebSocket(wsUrl);
                        
                        this.websocket.onmessage = (event) => {
                            const message = JSON.parse(event.data);
                            if (message.type === 'status_update' || message.type === 'completion') {
                                this.project = message.data;
                            }
                        };
                    },

                    async pollStatus(projectId) {
                        const poll = async () => {
                            try {
                                const response = await fetch(`/api/v2/projects/${projectId}`);
                                const project = await response.json();
                                this.project = project;
                                
                                if (project.status === 'running') {
                                    setTimeout(poll, 2000);
                                }
                            } catch (error) {
                                console.error('Polling error:', error);
                            }
                        };
                        poll();
                    }
                }
            }
        </script>
    </body>
    </html>
    """


def get_seo_demo_html() -> str:
    """Page de démonstration SEO"""
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>SEO Demo - Viral AI Video Automation</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js" defer></script>
    </head>
    <body class="bg-gray-100">
        <div class="container mx-auto px-4 py-8" x-data="seoDemo()">
            <h1 class="text-4xl font-bold text-center mb-8">📊 Démonstration SEO Interactive</h1>
            
            <!-- SEO Analyzer -->
            <div class="max-w-4xl mx-auto bg-white rounded-lg shadow-lg p-6">
                <h2 class="text-2xl font-semibold mb-4">🔍 Analyseur SEO YouTube</h2>
                
                <form @submit.prevent="analyzeSEO()" class="space-y-4">
                    <div>
                        <label class="block font-semibold mb-2">Titre de la vidéo</label>
                        <input 
                            x-model="seoForm.title"
                            type="text" 
                            placeholder="Comment gagner de l'argent avec l'IA"
                            class="w-full p-3 border rounded-lg"
                            required
                        >
                    </div>
                    
                    <div>
                        <label class="block font-semibold mb-2">Sujet principal</label>
                        <input 
                            x-model="seoForm.topic"
                            type="text" 
                            placeholder="Intelligence Artificielle et Monétisation"
                            class="w-full p-3 border rounded-lg"
                            required
                        >
                    </div>
                    
                    <div>
                        <label class="block font-semibold mb-2">Description (optionnel)</label>
                        <textarea 
                            x-model="seoForm.description"
                            placeholder="Une vidéo sur les stratégies de monétisation avec l'IA"
                            class="w-full p-3 border rounded-lg h-24"
                        ></textarea>
                    </div>
                    
                    <button 
                        type="submit"
                        :disabled="seoLoading"
                        class="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50"
                    >
                        <span x-show="!seoLoading">🚀 Analyser et Optimiser SEO</span>
                        <span x-show="seoLoading">⏳ Analyse en cours...</span>
                    </button>
                </form>
            </div>
            
            <!-- Results -->
            <div x-show="seoResults" class="max-w-4xl mx-auto mt-8 space-y-6">
                <!-- Score -->
                <div class="bg-white rounded-lg shadow-lg p-6">
                    <h3 class="text-xl font-semibold mb-4">📊 Score SEO</h3>
                    <div class="flex items-center justify-center">
                        <div class="text-4xl font-bold" 
                             :class="seoResults?.seo_analysis?.score >= 80 ? 'text-green-600' : seoResults?.seo_analysis?.score >= 60 ? 'text-yellow-600' : 'text-red-600'"
                             x-text="`${seoResults?.seo_analysis?.score || 0}/100`">
                        </div>
                    </div>
                </div>
                
                <!-- Comparison -->
                <div class="bg-white rounded-lg shadow-lg p-6">
                    <h3 class="text-xl font-semibold mb-4">🔄 Avant / Après Optimisation</h3>
                    <div class="grid md:grid-cols-2 gap-6">
                        <div>
                            <h4 class="font-semibold text-red-600 mb-2">❌ Avant</h4>
                            <div class="bg-red-50 p-4 rounded-lg">
                                <p class="font-medium" x-text="seoResults?.original_content?.title"></p>
                                <p class="text-sm text-gray-600 mt-2" x-text="seoResults?.original_content?.description"></p>
                            </div>
                        </div>
                        <div>
                            <h4 class="font-semibold text-green-600 mb-2">✅ Après</h4>
                            <div class="bg-green-50 p-4 rounded-lg">
                                <p class="font-medium" x-text="seoResults?.optimized_content?.title"></p>
                                <p class="text-sm text-gray-600 mt-2" x-text="seoResults?.optimized_content?.description?.substring(0, 150) + '...'"></p>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Keywords & Hashtags -->
                <div class="bg-white rounded-lg shadow-lg p-6">
                    <h3 class="text-xl font-semibold mb-4">🔑 Mots-clés et Hashtags</h3>
                    <div class="grid md:grid-cols-2 gap-6">
                        <div>
                            <h4 class="font-semibold mb-2">Mots-clés primaires</h4>
                            <div class="flex flex-wrap gap-2">
                                <template x-for="keyword in seoResults?.seo_analysis?.primary_keywords || []">
                                    <span class="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm" x-text="keyword"></span>
                                </template>
                            </div>
                        </div>
                        <div>
                            <h4 class="font-semibold mb-2">Hashtags</h4>
                            <div class="flex flex-wrap gap-2">
                                <template x-for="hashtag in seoResults?.seo_analysis?.hashtags || []">
                                    <span class="bg-purple-100 text-purple-800 px-3 py-1 rounded-full text-sm" x-text="hashtag"></span>
                                </template>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            function seoDemo() {
                return {
                    seoLoading: false,
                    seoResults: null,
                    seoForm: {
                        title: '',
                        topic: '',
                        description: '',
                        target_audience: 'jeunes entrepreneurs',
                        language: 'french'
                    },

                    async analyzeSEO() {
                        this.seoLoading = true;
                        try {
                            const response = await fetch('/api/v2/analyze-seo', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify(this.seoForm)
                            });

                            this.seoResults = await response.json();
                        } catch (error) {
                            alert('Erreur: ' + error.message);
                        } finally {
                            this.seoLoading = false;
                        }
                    }
                }
            }
        </script>
    </body>
    </html>
    """


def get_dashboard_html() -> str:
    """Dashboard de monitoring"""
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard - Viral AI Video Automation</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <script src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js" defer></script>
    </head>
    <body class="bg-gray-100" x-data="dashboard()" x-init="loadDashboard()">
        <div class="container mx-auto px-4 py-8">
            <h1 class="text-4xl font-bold text-center mb-8">📊 Dashboard Production</h1>
            
            <!-- Stats Cards -->
            <div class="grid md:grid-cols-4 gap-6 mb-8">
                <div class="bg-white rounded-lg shadow-lg p-6 text-center">
                    <div class="text-2xl font-bold text-blue-600" x-text="stats.total_projects || 0"></div>
                    <div class="text-gray-600">Projets totaux</div>
                </div>
                <div class="bg-white rounded-lg shadow-lg p-6 text-center">
                    <div class="text-2xl font-bold text-green-600" x-text="stats.active_projects || 0"></div>
                    <div class="text-gray-600">Projets actifs</div>
                </div>
                <div class="bg-white rounded-lg shadow-lg p-6 text-center">
                    <div class="text-2xl font-bold text-purple-600" x-text="`${Math.round(stats.success_rate || 0)}%`"></div>
                    <div class="text-gray-600">Taux de succès</div>
                </div>
                <div class="bg-white rounded-lg shadow-lg p-6 text-center">
                    <div class="text-2xl font-bold text-orange-600" x-text="`${Math.round(stats.average_processing_time || 0)}s`"></div>
                    <div class="text-gray-600">Temps moyen</div>
                </div>
            </div>
            
            <!-- Recent Projects -->
            <div class="bg-white rounded-lg shadow-lg p-6">
                <h2 class="text-xl font-semibold mb-4">📹 Projets récents</h2>
                <div class="overflow-x-auto">
                    <table class="w-full">
                        <thead>
                            <tr class="border-b">
                                <th class="text-left p-2">Sujet</th>
                                <th class="text-left p-2">Statut</th>
                                <th class="text-left p-2">Progression</th>
                                <th class="text-left p-2">Score SEO</th>
                                <th class="text-left p-2">Créé le</th>
                            </tr>
                        </thead>
                        <tbody>
                            <template x-for="project in projects">
                                <tr class="border-b">
                                    <td class="p-2" x-text="project.topic"></td>
                                    <td class="p-2">
                                        <span 
                                            class="px-2 py-1 rounded-full text-xs"
                                            :class="project.status === 'success' ? 'bg-green-100 text-green-800' : project.status === 'running' ? 'bg-blue-100 text-blue-800' : 'bg-red-100 text-red-800'"
                                            x-text="project.status"
                                        ></span>
                                    </td>
                                    <td class="p-2">
                                        <div class="w-full bg-gray-200 rounded-full h-2">
                                            <div 
                                                class="bg-blue-600 h-2 rounded-full" 
                                                :style="`width: ${project.progress}%`"
                                            ></div>
                                        </div>
                                    </td>
                                    <td class="p-2" x-text="`${project.seo_score}/100`"></td>
                                    <td class="p-2" x-text="new Date(project.created_at).toLocaleDateString()"></td>
                                </tr>
                            </template>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <script>
            function dashboard() {
                return {
                    stats: {},
                    projects: [],

                    async loadDashboard() {
                        try {
                            // Load stats
                            const statsResponse = await fetch('/api/v2/engine/stats');
                            this.stats = await statsResponse.json();

                            // Load projects
                            const projectsResponse = await fetch('/api/v2/projects?limit=10');
                            const projectsData = await projectsResponse.json();
                            this.projects = projectsData.projects;
                        } catch (error) {
                            console.error('Failed to load dashboard:', error);
                        }
                    }
                }
            }
        </script>
    </body>
    </html>
    """


# Health check and startup
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "engine_stats": workflow_engine.get_engine_stats(),
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Production Viral AI Video Automation Server")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)