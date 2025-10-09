"""
Configuration et gestion des connexions à la base de données
Support PostgreSQL (production) et SQLite (développement)
"""

import os
import logging
from typing import Generator, Optional

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from .models import Base, create_tables

logger = logging.getLogger(__name__)

class DatabaseConfig:
    """Configuration de la base de données"""
    
    def __init__(self):
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.database_url = self._get_database_url()
        self.echo_sql = os.getenv("DEBUG", "false").lower() == "true"
        
    def _get_database_url(self) -> str:
        """Génère l'URL de connexion selon l'environnement"""
        
        if self.environment == "production":
            # PostgreSQL en production
            host = os.getenv("DB_HOST", "localhost")
            port = os.getenv("DB_PORT", "5432")
            name = os.getenv("DB_NAME", "viral_ai")
            user = os.getenv("DB_USER", "postgres")
            password = os.getenv("DB_PASSWORD", "")
            
            if not password:
                raise ValueError("DB_PASSWORD must be set in production")
                
            return f"postgresql://{user}:{password}@{host}:{port}/{name}"
            
        elif self.environment == "test":
            # SQLite en mémoire pour les tests
            return "sqlite:///:memory:"
            
        else:
            # SQLite en développement
            db_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                "data", 
                "viral_ai.db"
            )
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            return f"sqlite:///{db_path}"

# Configuration globale
config = DatabaseConfig()

# Création de l'engine
if config.database_url.startswith("sqlite"):
    # Configuration SQLite
    engine = create_engine(
        config.database_url,
        echo=config.echo_sql,
        poolclass=StaticPool,
        connect_args={
            "check_same_thread": False,
            "timeout": 20
        }
    )
    
    # Enable foreign keys for SQLite
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
        
else:
    # Configuration PostgreSQL
    engine = create_engine(
        config.database_url,
        echo=config.echo_sql,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=10,
        max_overflow=20
    )

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_database():
    """Initialise la base de données et crée les tables"""
    try:
        logger.info(f"Initialisation de la base de données: {config.environment}")
        logger.info(f"Database URL: {config.database_url.split('://')[0]}://...")
        
        # Créer les tables
        create_tables(engine)
        logger.info("✅ Tables créées avec succès")
        
        # Seed des données de base si nécessaire
        if config.environment in ["development", "test"]:
            seed_initial_data()
            
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'initialisation de la DB: {str(e)}")
        raise


def get_db() -> Generator[Session, None, None]:
    """
    Générateur de session de base de données
    À utiliser comme dépendance FastAPI
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Erreur de session DB: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


def get_db_session() -> Session:
    """
    Retourne une session de base de données
    À utiliser dans les scripts ou fonctions utilitaires
    """
    return SessionLocal()


def seed_initial_data():
    """Ajoute les données initiales pour le développement"""
    try:
        from .seeds import create_initial_templates, create_demo_user
        
        db = get_db_session()
        
        # Créer les templates de base
        create_initial_templates(db)
        
        # Créer un utilisateur de démo
        if config.environment == "development":
            create_demo_user(db)
            
        db.commit()
        logger.info("✅ Données initiales créées")
        
    except Exception as e:
        logger.error(f"❌ Erreur lors du seed des données: {str(e)}")
        db.rollback()
    finally:
        db.close()


def reset_database():
    """
    Recrée complètement la base de données
    ATTENTION: Supprime toutes les données !
    """
    if config.environment == "production":
        raise ValueError("❌ Cannot reset production database!")
        
    logger.warning("⚠️ Réinitialisation complète de la base de données...")
    
    try:
        # Supprimer toutes les tables
        from .models import drop_tables
        drop_tables(engine)
        logger.info("🗑️ Tables supprimées")
        
        # Recréer les tables
        create_tables(engine)
        logger.info("✅ Tables recréées")
        
        # Seed des données
        seed_initial_data()
        
        logger.info("✅ Base de données réinitialisée avec succès")
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de la réinitialisation: {str(e)}")
        raise


# Health check de la DB
def check_database_health() -> dict:
    """Vérifie l'état de la base de données"""
    try:
        db = get_db_session()
        
        # Test de connexion simple
        result = db.execute("SELECT 1").fetchone()
        
        # Compter les utilisateurs
        from .models import User
        user_count = db.query(User).count()
        
        db.close()
        
        return {
            "status": "healthy",
            "environment": config.environment,
            "database_type": "postgresql" if config.database_url.startswith("postgresql") else "sqlite",
            "users_count": user_count,
            "connection": "ok"
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "environment": config.environment
        }