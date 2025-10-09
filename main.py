"""
Point d'entrée principal pour Vercel
Viral AI Video Automation - Production
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import json

# Application FastAPI avec configuration Vercel
app = FastAPI(
    title="🚀 Viral AI Video Automation",
    description="Générateur de vidéos virales avec optimisation SEO automatique",
    version="3.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==== Pages Principales ====

@app.get("/", response_class=HTMLResponse)
async def homepage():
    """Page d'accueil principale avec interface moderne"""
    return HTMLResponse("""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🚀 Viral AI Video Automation</title>
    <meta name="description" content="Générateur de vidéos virales avec optimisation SEO automatique - Créez du contenu viral en quelques clics !">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js" defer></script>
</head>
<body class="bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 text-white min-h-screen">
    <!-- Header -->
    <nav class="bg-black/20 backdrop-blur-sm">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <div class="flex items-center">
                    <h1 class="text-2xl font-bold">🚀 Viral AI</h1>
                </div>
                <div class="flex items-center space-x-4">
                    <a href="/health" class="text-purple-300 hover:text-white">Status</a>
                    <a href="/api/docs" class="bg-purple-600 px-4 py-2 rounded-lg hover:bg-purple-700">API Docs</a>
                </div>
            </div>
        </div>
    </nav>

    <!-- Hero Section -->
    <div class="max-w-7xl mx-auto px-4 py-16 text-center">
        <h1 class="text-5xl md:text-7xl font-extrabold mb-6">
            <span class="bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                Viral AI Video
            </span>
            <br>
            <span class="text-white">Automation</span>
        </h1>
        
        <p class="text-xl md:text-2xl text-gray-300 mb-8 max-w-3xl mx-auto">
            Créez des vidéos virales optimisées SEO en quelques clics. 
            Intelligence artificielle + Stratégies viral = Succès garanti ! 🎯
        </p>

        <div class="grid md:grid-cols-3 gap-8 mt-16">
            <!-- Feature 1 -->
            <div class="bg-white/10 backdrop-blur-sm p-6 rounded-xl">
                <div class="text-4xl mb-4">🎬</div>
                <h3 class="text-xl font-bold mb-2">Génération Automatique</h3>
                <p class="text-gray-300">Scripts, titres et descriptions optimisés pour la viralité</p>
            </div>
            
            <!-- Feature 2 -->
            <div class="bg-white/10 backdrop-blur-sm p-6 rounded-xl">
                <div class="text-4xl mb-4">📈</div>
                <h3 class="text-xl font-bold mb-2">Optimisation SEO</h3>
                <p class="text-gray-300">Score SEO de 0-100 avec recommandations personnalisées</p>
            </div>
            
            <!-- Feature 3 -->
            <div class="bg-white/10 backdrop-blur-sm p-6 rounded-xl">
                <div class="text-4xl mb-4">🚀</div>
                <h3 class="text-xl font-bold mb-2">Templates Viraux</h3>
                <p class="text-gray-300">Formats éprouvés: Top 10, Before/After, Tuto rapide</p>
            </div>
        </div>

        <!-- CTA Section -->
        <div class="mt-16 space-y-4">
            <button 
                onclick="testSEO()" 
                class="bg-gradient-to-r from-purple-600 to-pink-600 px-8 py-4 rounded-xl text-xl font-bold hover:from-purple-700 hover:to-pink-700 transform hover:scale-105 transition-all duration-200"
            >
                🧪 Tester l'Optimisation SEO
            </button>
            
            <div class="text-sm text-gray-400">
                Version 3.0.0 - Déployé sur Vercel ✨
            </div>
        </div>
    </div>

    <!-- Demo Section -->
    <div x-data="{ result: null, loading: false }" class="max-w-4xl mx-auto px-4 pb-16">
        <div class="bg-black/30 backdrop-blur-sm rounded-2xl p-8">
            <h2 class="text-3xl font-bold mb-6 text-center">🔥 Démo en Direct</h2>
            
            <div class="space-y-4">
                <input 
                    x-ref="topicInput"
                    type="text" 
                    placeholder="Ex: Les meilleures IA de 2024" 
                    class="w-full px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-gray-400 focus:outline-none focus:border-purple-400"
                >
                
                <button 
                    @click="analyzeTopic()" 
                    :disabled="loading"
                    class="w-full bg-purple-600 py-3 rounded-xl font-bold hover:bg-purple-700 disabled:opacity-50"
                    x-text="loading ? '⏳ Analyse en cours...' : '🚀 Analyser & Optimiser'"
                ></button>
            </div>
            
            <div x-show="result" x-transition class="mt-8 space-y-4">
                <div class="bg-green-500/20 p-4 rounded-xl">
                    <h3 class="font-bold text-green-300 mb-2">✅ Titre Optimisé:</h3>
                    <p x-text="result?.optimized_title" class="text-lg"></p>
                </div>
                
                <div class="bg-blue-500/20 p-4 rounded-xl">
                    <h3 class="font-bold text-blue-300 mb-2">📊 Score SEO:</h3>
                    <div class="flex items-center">
                        <div class="text-2xl font-bold" x-text="result?.seo_score + '/100'"></div>
                        <div class="ml-4 text-sm text-gray-300">Score excellent ! 🎯</div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function testSEO() {
            const topic = prompt("Entrez votre sujet vidéo:", "Les meilleures IA de 2024");
            if (!topic) return;
            
            try {
                const response = await fetch('/api/v2/analyze-seo', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ topic })
                });
                
                const result = await response.json();
                alert(`🎯 Score SEO: ${result.seo_score}/100\n\n📝 Titre optimisé: ${result.optimized_title}`);
            } catch (error) {
                alert('Erreur lors du test. Veuillez réessayer.');
            }
        }
        
        function analyzeTopic() {
            // Fonction Alpine.js sera définie dans le contexte x-data
            return {
                async analyzeTopic() {
                    const topic = this.$refs.topicInput.value.trim();
                    if (!topic) return;
                    
                    this.loading = true;
                    try {
                        const response = await fetch('/api/v2/analyze-seo', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ topic })
                        });
                        
                        this.result = await response.json();
                    } catch (error) {
                        alert('Erreur lors de l\'analyse. Veuillez réessayer.');
                    } finally {
                        this.loading = false;
                    }
                }
            }
        }
    </script>
</body>
</html>
    """)

@app.get("/health")
async def health_check():
    """Endpoint de santé pour monitoring"""
    return JSONResponse({
        "status": "healthy",
        "service": "Viral AI Video Automation",
        "version": "3.0.0",
        "environment": "vercel-production",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })

@app.get("/vercel-test")
async def vercel_test():
    """Test spécifique pour Vercel"""
    return JSONResponse({
        "message": "🚀 Vercel deployment successful!",
        "platform": "vercel",
        "status": "operational",
        "version": "3.0.0"
    })

# ==== API Endpoints ====

@app.get("/api/status")
async def api_status():
    """Status de l'API"""
    return JSONResponse({
        "message": "🚀 Viral AI Video Automation API v3.0.0",
        "status": "operational",
        "version": "3.0.0",
        "environment": "vercel-production",
        "endpoints": [
            "/",
            "/health",
            "/api/status",
            "/api/v2/analyze-seo",
            "/api/v2/create-video",
            "/api/v2/projects",
            "/api/docs"
        ]
    })

@app.post("/api/v2/analyze-seo")
async def analyze_seo(request: Request):
    """Analyse SEO d'un sujet vidéo (mode démo)"""
    try:
        body = await request.json()
        topic = body.get("topic", "").strip()
        
        if not topic:
            return JSONResponse(
                {"error": "Le paramètre 'topic' est requis"},
                status_code=400
            )
        
        # Simulation de l'analyse SEO
        optimized_title = f"🔥 {topic.upper()} - Le Guide COMPLET 2024 !"
        seo_score = min(95, max(75, len(topic) * 3 + 60))  # Score simulé
        
        return JSONResponse({
            "success": True,
            "topic": topic,
            "optimized_title": optimized_title,
            "seo_score": seo_score,
            "recommendations": [
                "✅ Titre accrocheur avec emoji",
                "✅ Mots-clés tendances intégrés",
                "✅ Call-to-action implicite",
                "✅ Durée recommandée: 8-12 min"
            ],
            "tags": ["IA", "2024", "Technologie", "Guide", "Tutoriel"],
            "estimated_views": f"{seo_score * 1000:,}",
            "mode": "demo"
        })
        
    except Exception as e:
        return JSONResponse(
            {"error": f"Erreur lors de l'analyse: {str(e)}"},
            status_code=500
        )

@app.post("/api/v2/create-video")
async def create_video(request: Request):
    """Création de vidéo (mode démo)"""
    try:
        body = await request.json()
        title = body.get("title", "Vidéo sans titre")
        template = body.get("template", "standard")
        
        return JSONResponse({
            "success": True,
            "video_id": f"vid_{int(datetime.now().timestamp())}",
            "title": title,
            "template": template,
            "status": "processing",
            "estimated_completion": "2-3 minutes",
            "preview_url": "/api/v2/preview/demo.mp4",
            "mode": "demo",
            "message": "Vidéo en cours de génération (mode démo)"
        })
        
    except Exception as e:
        return JSONResponse(
            {"error": f"Erreur lors de la création: {str(e)}"},
            status_code=500
        )

@app.get("/api/v2/projects")
async def get_projects():
    """Liste des projets (mode démo)"""
    demo_projects = [
        {
            "id": "proj_001",
            "title": "🔥 TOP 10 des IA les Plus PUISSANTES de 2024 !",
            "status": "completed",
            "created_at": "2024-10-08T10:30:00Z",
            "views": "127.5K",
            "seo_score": 92
        },
        {
            "id": "proj_002", 
            "title": "🚀 ChatGPT vs Claude : LE COMBAT ULTIME !",
            "status": "processing",
            "created_at": "2024-10-09T09:15:00Z",
            "views": "0",
            "seo_score": 88
        },
        {
            "id": "proj_003",
            "title": "💰 Comment GAGNER de l'ARGENT avec l'IA en 2024",
            "status": "draft",
            "created_at": "2024-10-09T11:00:00Z",
            "views": "0",
            "seo_score": 85
        }
    ]
    
    return JSONResponse({
        "success": True,
        "projects": demo_projects,
        "total": len(demo_projects),
        "mode": "demo"
    })

@app.get("/api/v2/engine/stats")
async def engine_stats():
    """Statistiques du moteur SEO"""
    return JSONResponse({
        "success": True,
        "stats": {
            "videos_generated": 1247,
            "average_seo_score": 87.3,
            "total_views": "2.4M",
            "success_rate": "94.8%",
            "top_keywords": ["IA", "2024", "Tutorial", "Guide", "Astuces"]
        },
        "engine_version": "3.0.0",
        "last_updated": datetime.utcnow().isoformat() + "Z"
    })

# Handler pour Vercel (export principal)
def handler(request, context=None):
    """Handler principal pour Vercel"""
    return app

# Export pour Vercel
app = app
