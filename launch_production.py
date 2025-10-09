#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Production Launcher - Viral AI Video Automation

Lanceur optimise pour la production avec:
- Configuration automatique
- Verifications de dependances
- Monitoring integre
- Interface moderne
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
import asyncio

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

class ProductionLauncher:
    """Lanceur de production avec vérifications et configuration"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.src_dir = self.project_root / "src"
        
    def print_banner(self):
        """Affiche la bannière de démarrage"""
        banner = """
🚀 VIRAL AI VIDEO AUTOMATION - PRODUCTION
==========================================
Version 2.0.0 - Production Ready
Système complet de génération de vidéos virales avec SEO
        """
        print(banner)
        
    def check_dependencies(self):
        """Verifie les dependances Python"""
        logger.info("🔍 Verification des dependances...")
        
        required_packages = [
            'fastapi',
            'uvicorn',
            'pydantic',
            'asyncio'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
                logger.info(f"✅ {package} - OK")
            except ImportError:
                missing_packages.append(package)
                logger.warning(f"❌ {package} - MANQUANT")
        
        if missing_packages:
            logger.error(f"📦 Packages manquants: {', '.join(missing_packages)}")
            logger.info("💡 Installation automatique...")
            self.install_dependencies()
        else:
            logger.info("✅ Toutes les dependances sont installees")
    
    def install_dependencies(self):
        """Installe les dependances manquantes"""
        try:
            # Check if requirements.txt exists
            requirements_file = self.project_root / "requirements.txt"
            if requirements_file.exists():
                logger.info("📦 Installation via requirements.txt...")
                result = subprocess.run([
                    sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    logger.info("✅ Dependances installees avec succes")
                else:
                    logger.error(f"❌ Echec installation: {result.stderr}")
            else:
                # Install minimal dependencies
                logger.info("📦 Installation des dependances minimales...")
                minimal_deps = ['fastapi', 'uvicorn[standard]', 'pydantic']
                for dep in minimal_deps:
                    subprocess.run([sys.executable, "-m", "pip", "install", dep])
                
        except Exception as e:
            logger.error(f"❌ Erreur installation dependances: {str(e)}")
    
    def setup_environment(self):
        """Configure l'environnement de production"""
        logger.info("⚙️ Configuration de l'environnement...")
        
        # Add src to Python path
        if str(self.src_dir) not in sys.path:
            sys.path.insert(0, str(self.src_dir))
            logger.info(f"✅ Ajoute au Python path: {self.src_dir}")
        
        # Set environment variables
        os.environ.setdefault('PYTHONPATH', str(self.src_dir))
        os.environ.setdefault('ENV', 'production')
        
        logger.info("✅ Environnement configure")
    
    def check_ports(self):
        """Verifie la disponibilite des ports"""
        logger.info("🔌 Verification des ports...")
        
        import socket
        port = 8000
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            result = s.connect_ex(('localhost', port))
            if result == 0:
                logger.warning(f"⚠️ Port {port} deja utilise")
                return False
            else:
                logger.info(f"✅ Port {port} disponible")
                return True
    
    def launch_server(self):
        """Lance le serveur de production"""
        logger.info("🚀 Lancement du serveur de production...")
        
        try:
            # Import the production app
            production_app_path = self.src_dir / "web" / "production_app.py"
            
            if not production_app_path.exists():
                logger.error(f"❌ Application non trouvee: {production_app_path}")
                return False
            
            # Launch with uvicorn
            import uvicorn
            
            logger.info("🌐 Serveur disponible sur:")
            logger.info("   • Interface principale: http://localhost:8000")
            logger.info("   • Démo SEO: http://localhost:8000/seo-demo") 
            logger.info("   • Dashboard: http://localhost:8000/dashboard")
            logger.info("   • API Docs: http://localhost:8000/api/docs")
            logger.info("   • Health Check: http://localhost:8000/health")
            
            print("\n" + "="*60)
            print("🎬 VIRAL AI VIDEO AUTOMATION - SERVEUR LANCÉ")
            print("="*60)
            print("✨ Fonctionnalités disponibles:")
            print("   🧠 Génération automatique de scripts viraux")
            print("   🎙️ Synthèse vocale IA (ElevenLabs)")
            print("   🎬 Génération vidéo (Synthesia + Stock)")
            print("   🖼️ Miniatures optimisées (DALL-E)")
            print("   📊 OPTIMISATION SEO AUTOMATIQUE")
            print("   📺 Upload YouTube automatique")
            print("   📈 Analytics et monitoring")
            print()
            print("🔥 Nouvelle fonctionnalité SEO:")
            print("   • Titres viraux générés automatiquement")
            print("   • Descriptions optimisées avec mots-clés")
            print("   • Tags stratégiques pour la découverte")
            print("   • Hashtags populaires français")
            print("   • Score SEO 0-100 avec recommandations")
            print()
            print("💡 Testez dès maintenant:")
            print("   1. Ouvrez http://localhost:8000")
            print("   2. Entrez un sujet (ex: 'Les 5 meilleures IA de 2024')")
            print("   3. Activez l'optimisation SEO")
            print("   4. Regardez la magie opérer !")
            print("="*60)
            
            # Run the server
            uvicorn.run(
                "web.production_app:app",
                host="0.0.0.0",
                port=8000,
                reload=False,
                log_level="info",
                access_log=True
            )
            
            return True
            
        except ImportError as e:
            logger.error(f"❌ Module manquant: {str(e)}")
            logger.info("💡 Tentative d'installation...")
            subprocess.run([sys.executable, "-m", "pip", "install", "uvicorn[standard]"])
            return self.launch_server()
            
        except Exception as e:
            logger.error(f"❌ Erreur de lancement: {str(e)}")
            return False
    
    def run(self):
        """Lance l'application complète"""
        try:
            self.print_banner()
            
            # Vérifications préliminaires
            self.check_dependencies()
            self.setup_environment()
            
            if not self.check_ports():
                logger.warning("⚠️ Port 8000 occupe, tentative de lancement quand meme...")
            
            # Lancement du serveur
            success = self.launch_server()
            
            if not success:
                logger.error("❌ Echec du lancement du serveur")
                return 1
                
            return 0
            
        except KeyboardInterrupt:
            logger.info("
👋 Arret du serveur par l'utilisateur")
            return 0
        except Exception as e:
            logger.error(f"❌ Erreur critique: {str(e)}")
            return 1

def main():
    """Point d'entrée principal"""
    launcher = ProductionLauncher()
    exit_code = launcher.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()