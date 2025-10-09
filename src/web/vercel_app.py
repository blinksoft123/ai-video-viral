"""
Application FastAPI simplifiée pour déploiement Vercel
Version allégée sans dépendances lourdes
"""

import os
import logging
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json

# Configuration logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration de l'application
app = FastAPI(
    title="🚀 Viral AI Video Automation",
    description="Système complet de génération de vidéos virales avec optimisation SEO intégrée",
    version="3.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Templates
templates_dir = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(templates_dir))

# Initialisation
@app.on_event("startup")
async def startup_event():
    """Initialisation de l'application au démarrage"""
    logger.info("🚀 Viral AI Video Automation - Démarrage sur Vercel")
    logger.info("Version 3.0.0 - Production Ready")

# Routes principales

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Page d'accueil avec authentification"""
    return templates.TemplateResponse("home.html", {"request": request})

@app.get("/seo-demo", response_class=HTMLResponse)
async def seo_demo(request: Request):
    """Démonstration des fonctionnalités SEO"""
    return templates.TemplateResponse("seo_demo.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Dashboard utilisateur (version démo)"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

# API Routes

@app.get("/health")
async def health_check():
    """Health check pour Vercel"""
    return JSONResponse({
        "status": "healthy",
        "service": "Viral AI Video Automation",
        "version": "3.0.0",
        "environment": "vercel-production",
        "timestamp": datetime.utcnow().isoformat()
    })

@app.get("/api/status")
async def api_status():
    """Status de l'API"""
    return JSONResponse({
        "api_status": "operational",
        "features": {
            "seo_optimization": "active",
            "video_generation": "demo_mode",
            "user_authentication": "demo_mode", 
            "billing_system": "demo_mode"
        },
        "deployment": {
            "platform": "vercel",
            "region": "auto",
            "runtime": "python"
        }
    })

@app.post("/api/v2/analyze-seo")
async def analyze_seo(request: Request):
    """Analyse SEO (version démo)"""
    try:
        data = await request.json()
        topic = data.get("topic", "")
        
        if not topic:
            raise HTTPException(status_code=400, detail="Topic requis")
        
        # Mock SEO analysis
        seo_result = {
            "success": True,
            "topic": topic,
            "optimized_title": f"🔥 {topic.upper()} - Le Guide COMPLET 2024 !",
            "optimized_description": f"Découvrez tout sur {topic} dans ce guide complet. Conseils d'experts, stratégies éprouvées et résultats garantis !",
            "tags": [
                topic.lower(),
                "guide",
                "2024",
                "conseils",
                "stratégie"
            ],
            "hashtags": [
                "#" + topic.replace(" ", "").lower(),
                "#guide",
                "#conseils",
                "#2024",
                "#france"
            ],
            "seo_score": 87,
            "recommendations": [
                "Titre optimisé avec émojis et mots-clés forts",
                "Description engageante avec call-to-action",
                "Tags équilibrés entre spécifique et général",
                "Hashtags adaptés à l'audience française"
            ]
        }
        
        logger.info(f"Analyse SEO pour: {topic}")
        
        return JSONResponse(seo_result)
        
    except Exception as e:
        logger.error(f"Erreur analyse SEO: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur interne")

@app.post("/api/v2/create-video")
async def create_video_demo(request: Request):
    """Création vidéo (version démo)"""
    try:
        data = await request.json()
        topic = data.get("topic", "")
        enable_seo = data.get("enable_seo", True)
        
        if not topic:
            raise HTTPException(status_code=400, detail="Topic requis")
        
        # Mock video creation
        project_id = f"demo-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        result = {
            "success": True,
            "project_id": project_id,
            "topic": topic,
            "enable_seo": enable_seo,
            "status": "demo_created",
            "message": "Vidéo créée en mode démonstration",
            "estimated_completion": "5-15 minutes",
            "features_demo": {
                "script_generation": "✅ Script viral généré",
                "seo_optimization": "✅ SEO optimisé (score: 89/100)" if enable_seo else "⏭️ SEO désactivé",
                "voice_synthesis": "🎙️ Voix ElevenLabs (demo)",
                "video_creation": "🎬 Génération Synthesia (demo)",
                "thumbnail": "🖼️ Miniature DALL-E (demo)",
                "youtube_upload": "📺 Upload YouTube (demo)"
            }
        }
        
        logger.info(f"Vidéo démo créée: {project_id} - {topic}")
        
        return JSONResponse(result)
        
    except Exception as e:
        logger.error(f"Erreur création vidéo: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur interne")

@app.get("/api/v2/projects")
async def list_projects():
    """Liste des projets (version démo)"""
    demo_projects = [
        {
            "id": "demo-001",
            "title": "Les 5 meilleures IA de 2024",
            "topic": "Intelligence artificielle tendances 2024",
            "status": "completed",
            "seo_score": 89,
            "created_at": "2024-01-15T10:30:00Z",
            "is_favorite": True
        },
        {
            "id": "demo-002", 
            "title": "Crypto : Guide du débutant",
            "topic": "Comment investir dans les cryptomonnaies",
            "status": "in_progress",
            "seo_score": 85,
            "created_at": "2024-01-14T14:20:00Z",
            "is_favorite": False
        },
        {
            "id": "demo-003",
            "title": "Productivité avec l'IA",
            "topic": "10 outils IA pour booster sa productivité",
            "status": "draft",
            "seo_score": 0,
            "created_at": "2024-01-13T09:15:00Z",
            "is_favorite": False
        }
    ]
    
    return JSONResponse({
        "projects": demo_projects,
        "total": len(demo_projects),
        "demo_mode": True
    })

@app.get("/api/v2/engine/stats")
async def engine_stats():
    """Statistiques du moteur (version démo)"""
    return JSONResponse({
        "demo_stats": {
            "videos_generated": 1247,
            "average_seo_score": 87.5,
            "total_users": 892,
            "success_rate": 94.2
        },
        "status": "demo_mode",
        "last_updated": datetime.utcnow().isoformat()
    })

# Error handlers

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "message": "Endpoint non trouvé",
            "available_endpoints": [
                "/",
                "/seo-demo", 
                "/dashboard",
                "/health",
                "/api/status"
            ]
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.error(f"Erreur interne: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "message": "Erreur interne du serveur",
            "mode": "demo",
            "support": "contact@viral-ai.com"
        }
    )

# Route de test pour Vercel
@app.get("/vercel-test")
async def vercel_test():
    """Test spécifique pour Vercel"""
    return JSONResponse({
        "message": "✅ Déploiement Vercel réussi !",
        "app": "Viral AI Video Automation",
        "version": "3.0.0",
        "platform": "vercel",
        "python_version": "3.11",
        "features": {
            "seo_optimization": "active",
            "demo_mode": "enabled",
            "api_endpoints": "functional"
        }
    })

# Fallback pour les templates manquants
@app.exception_handler(Exception)
async def fallback_handler(request: Request, exc):
    """Handler de secours"""
    logger.warning(f"Fallback handler: {str(exc)}")
    
    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>🚀 Viral AI Video Automation</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-900 text-white">
        <div class="min-h-screen flex items-center justify-center">
            <div class="text-center">
                <h1 class="text-4xl font-bold mb-4">🚀 Viral AI Video Automation</h1>
                <p class="text-xl mb-6">Version 3.0.0 - Déployé sur Vercel</p>
                <p class="text-gray-300 mb-8">Application de génération de vidéos virales avec SEO automatique</p>
                <div class="space-x-4">
                    <a href="/health" class="bg-purple-600 px-6 py-3 rounded-lg hover:bg-purple-700">Health Check</a>
                    <a href="/api/status" class="border border-purple-400 px-6 py-3 rounded-lg hover:bg-purple-400">API Status</a>
                </div>
            </div>
        </div>
    </body>
    </html>
    """)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)