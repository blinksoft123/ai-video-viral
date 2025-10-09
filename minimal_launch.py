#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
from pathlib import Path

def main():
    print("=" * 60)
    print("VIRAL AI VIDEO AUTOMATION - PRODUCTION")
    print("Version 2.0.0 - Production Ready")
    print("Systeme complet de generation de videos virales avec SEO")
    print("=" * 60)
    
    # Setup paths
    project_root = Path(__file__).parent
    src_dir = project_root / "src"
    
    # Add src to Python path
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
        print("[INFO] Ajoute au Python path: " + str(src_dir))
    
    # Set environment variables
    os.environ.setdefault('PYTHONPATH', str(src_dir))
    
    try:
        # Install dependencies if needed
        try:
            import fastapi
            import uvicorn
            print("[INFO] Dependances FastAPI detectees")
        except ImportError:
            print("[INFO] Installation des dependances...")
            subprocess.run([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn[standard]"])
            import fastapi
            import uvicorn
        
        # Import uvicorn
        import uvicorn
        
        print("")
        print("Serveur disponible sur:")
        print("  • Interface principale: http://localhost:8000")
        print("  • Demo SEO: http://localhost:8000/seo-demo") 
        print("  • Dashboard: http://localhost:8000/dashboard")
        print("  • API Docs: http://localhost:8000/api/docs")
        print("")
        
        print("=" * 60)
        print("VIRAL AI VIDEO AUTOMATION - SERVEUR LANCE")
        print("=" * 60)
        print("Fonctionnalites disponibles:")
        print("   • Generation automatique de scripts viraux")
        print("   • Synthese vocale IA (ElevenLabs)")
        print("   • Generation video (Synthesia + Stock)")
        print("   • Miniatures optimisees (DALL-E)")
        print("   • OPTIMISATION SEO AUTOMATIQUE")
        print("   • Upload YouTube automatique")
        print("   • Analytics et monitoring")
        print("")
        print("Nouvelle fonctionnalite SEO:")
        print("   • Titres viraux generes automatiquement")
        print("   • Descriptions optimisees avec mots-cles")
        print("   • Tags strategiques pour la decouverte")
        print("   • Hashtags populaires francais")
        print("   • Score SEO 0-100 avec recommandations")
        print("")
        print("Testez des maintenant:")
        print("   1. Ouvrez http://localhost:8000")
        print("   2. Entrez un sujet (ex: 'Les 5 meilleures IA de 2024')")
        print("   3. Activez l'optimisation SEO")
        print("   4. Regardez la magie operer !")
        print("=" * 60)
        print("")
        
        # Run the server
        uvicorn.run(
            "web.production_app:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
        
    except Exception as e:
        print("[ERROR] Erreur: " + str(e))
        print("Verifiez que tous les fichiers sont presents dans src/web/")

if __name__ == "__main__":
    main()