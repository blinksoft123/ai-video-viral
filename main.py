"""
Point d'entrée principal pour Vercel
Viral AI Video Automation - Production
"""

import os
import sys
from pathlib import Path

# Ajouter le répertoire src au Python path
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

# Configuration pour Vercel
os.environ.setdefault("ENVIRONMENT", "production")
os.environ.setdefault("PYTHONPATH", str(src_dir))

# Import de l'application FastAPI optimisée pour Vercel
try:
    from web.vercel_app import app
    
    # Export pour Vercel
    handler = app
    
    # Pour le développement local
    if __name__ == "__main__":
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=8000)
        
except ImportError as e:
    # Fallback simple si les modules ne sont pas disponibles
    print(f"Erreur d'import: {e}")
    
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse, HTMLResponse
    
    app = FastAPI(title="Viral AI Video Automation")
    
    @app.get("/", response_class=HTMLResponse)
    async def root():
        return HTMLResponse("""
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
    
    @app.get("/health")
    async def health():
        return JSONResponse({"status": "healthy", "mode": "fallback"})
    
    @app.get("/api/status")
    async def status():
        return JSONResponse({
            "message": "🚀 Viral AI Video Automation - Fallback Mode",
            "status": "deployed",
            "version": "3.0.0",
            "mode": "fallback",
            "error": f"Module import error: {str(e)}"
        })
    
    handler = app
