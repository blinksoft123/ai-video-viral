"""
Données de seed pour initialiser la base de données
Utilisé en développement et test
"""

import logging
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session

from .models import (
    User, Subscription, Project, Template, Notification,
    UserStatus, SubscriptionPlan, SubscriptionStatus, 
    ProjectStatus, NotificationType
)

logger = logging.getLogger(__name__)

def create_demo_user(db: Session):
    """Crée un utilisateur de démonstration pour le développement"""
    
    # Vérifier si l'utilisateur existe déjà
    existing_user = db.query(User).filter(User.email == "demo@viral-ai.com").first()
    if existing_user:
        return existing_user
    
    # Créer l'utilisateur de démo
    demo_user = User(
        email="demo@viral-ai.com",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKe8FvvAD9nXP1q",  # "demo123"
        full_name="Utilisateur Démo",
        status=UserStatus.ACTIVE,
        is_verified=True,
        language="fr",
        timezone="Europe/Paris"
    )
    
    db.add(demo_user)
    db.flush()  # Pour obtenir l'ID
    
    # Créer son abonnement gratuit
    subscription = Subscription(
        user_id=demo_user.id,
        plan=SubscriptionPlan.FREE,
        status=SubscriptionStatus.ACTIVE,
        videos_quota=3,
        videos_used=1,
        current_period_end=datetime.now(timezone.utc) + timedelta(days=30)
    )
    
    db.add(subscription)
    db.flush()
    
    # Créer quelques projets de démonstration
    projects = [
        Project(
            user_id=demo_user.id,
            title="Les 5 meilleures IA de 2024",
            description="Vidéo sur les tendances IA actuelles",
            topic="Les 5 meilleures IA de 2024",
            status=ProjectStatus.COMPLETED,
            enable_seo=True,
            target_audience="tech-savvy young adults",
            generated_script="Voici le top 5 des IA révolutionnaires...",
            seo_data={
                "optimized_title": "🤖 TOP 5 des IA qui vont RÉVOLUTIONNER 2024 !",
                "optimized_description": "Découvrez les 5 intelligences artificielles les plus puissantes de 2024...",
                "tags": ["intelligence artificielle", "IA 2024", "technologie"],
                "hashtags": ["#IA", "#tech", "#innovation"],
                "seo_score": 87
            },
            progress_percentage=100.0,
            completed_at=datetime.now(timezone.utc) - timedelta(days=2),
            is_favorite=True
        ),
        Project(
            user_id=demo_user.id,
            title="Crypto : Le guide du débutant",
            description="Introduction aux cryptomonnaies",
            topic="Comment investir dans les crypto en 2024",
            status=ProjectStatus.IN_PROGRESS,
            enable_seo=True,
            target_audience="jeunes investisseurs",
            generated_script="Les cryptomonnaies sont l'avenir de la finance...",
            progress_percentage=65.0
        ),
        Project(
            user_id=demo_user.id,
            title="Productivité avec l'IA",
            description="Outils IA pour être plus productif",
            topic="10 outils IA pour booster sa productivité",
            status=ProjectStatus.DRAFT,
            enable_seo=True,
            target_audience="entrepreneurs débutants",
            progress_percentage=15.0
        )
    ]
    
    for project in projects:
        db.add(project)
    
    # Créer quelques notifications
    notifications = [
        Notification(
            user_id=demo_user.id,
            title="Bienvenue sur Viral AI !",
            message="Félicitations ! Votre compte a été créé avec succès. Commencez par créer votre première vidéo.",
            type=NotificationType.SUCCESS,
            action_url="/create-video",
            action_label="Créer une vidéo"
        ),
        Notification(
            user_id=demo_user.id,
            title="Vidéo terminée !",
            message="Votre vidéo 'Les 5 meilleures IA de 2024' a été créée avec succès avec un score SEO de 87/100.",
            type=NotificationType.SUCCESS,
            action_url="/projects",
            action_label="Voir le projet",
            is_read=True,
            read_at=datetime.now(timezone.utc) - timedelta(hours=2)
        ),
        Notification(
            user_id=demo_user.id,
            title="Quota bientôt atteint",
            message="Vous avez utilisé 1/3 de vos vidéos gratuites ce mois-ci. Passez au plan Pro pour plus de créations !",
            type=NotificationType.WARNING,
            action_url="/billing",
            action_label="Upgrader"
        )
    ]
    
    for notification in notifications:
        db.add(notification)
    
    logger.info("✅ Utilisateur de démo créé: demo@viral-ai.com (mot de passe: demo123)")
    return demo_user


def create_initial_templates(db: Session):
    """Crée les templates de vidéo initiaux"""
    
    # Vérifier si des templates existent déjà
    existing_count = db.query(Template).count()
    if existing_count > 0:
        return
    
    templates = [
        Template(
            name="Top 5 Tech Trends",
            description="Template pour créer des vidéos sur les tendances technologiques",
            category="tech",
            topic_template="Les {nombre} meilleures {technologie} de {année}",
            target_audience="tech-savvy young adults",
            duration_preference="2-3 minutes",
            seo_template={
                "title_patterns": [
                    "🔥 TOP {nombre} {technologie} qui vont RÉVOLUTIONNER {année} !",
                    "✨ {nombre} {technologie} INCROYABLES à découvrir en {année}",
                    "🚀 Ces {nombre} {technologie} vont changer votre vie en {année}"
                ],
                "description_template": "Découvrez les {nombre} {technologie} les plus révolutionnaires de {année} ! Dans cette vidéo, je vous présente les innovations qui vont transformer notre façon de {action}...",
                "default_tags": ["technologie", "innovation", "tech", "tendances"],
                "default_hashtags": ["#tech", "#innovation", "#futur"]
            },
            is_featured=True
        ),
        
        Template(
            name="Crypto Investment Guide",
            description="Template pour les guides d'investissement crypto",
            category="finance",
            topic_template="Comment investir dans {crypto} en {année} - Guide {niveau}",
            target_audience="jeunes investisseurs",
            duration_preference="3-5 minutes",
            seo_template={
                "title_patterns": [
                    "💰 Comment GAGNER de l'argent avec {crypto} en {année} ?",
                    "🚀 {crypto}: La stratégie SECRÈTE des pros en {année}",
                    "💸 Investir dans {crypto}: Mon guide COMPLET {année}"
                ],
                "description_template": "Vous voulez investir dans {crypto} en {année} ? Voici MA stratégie complète pour débuter sans risque...",
                "default_tags": ["crypto", "investissement", "bitcoin", "finance"],
                "default_hashtags": ["#crypto", "#investissement", "#bitcoin"]
            },
            is_featured=True
        ),
        
        Template(
            name="Productivity Hacks",
            description="Template pour les astuces productivité",
            category="lifestyle",
            topic_template="{nombre} astuces pour être plus productif avec {outil}",
            target_audience="entrepreneurs débutants",
            duration_preference="2-3 minutes",
            seo_template={
                "title_patterns": [
                    "⚡ {nombre} ASTUCES pour être 10x plus PRODUCTIF !",
                    "🎯 Comment j'ai DOUBLÉ ma productivité avec {outil}",
                    "💪 {nombre} habitudes qui vont CHANGER votre vie"
                ],
                "description_template": "Découvrez mes {nombre} meilleures astuces pour booster votre productivité avec {outil}...",
                "default_tags": ["productivité", "motivation", "entrepreneur", "lifestyle"],
                "default_hashtags": ["#productivité", "#motivation", "#entrepreneur"]
            }
        ),
        
        Template(
            name="Business Tips",
            description="Template pour les conseils business et entrepreneuriat",
            category="business",
            topic_template="{nombre} erreurs à éviter quand on lance son {business}",
            target_audience="entrepreneurs débutants",
            duration_preference="3-5 minutes",
            seo_template={
                "title_patterns": [
                    "❌ {nombre} ERREURS qui tuent votre {business} !",
                    "💡 Ce que j'aurais aimé savoir avant de lancer mon {business}",
                    "🚨 {nombre} pièges à éviter absolument en {business}"
                ],
                "description_template": "Vous voulez lancer votre {business} ? Évitez ces {nombre} erreurs fatales que font 90% des débutants...",
                "default_tags": ["business", "entrepreneur", "startup", "conseils"],
                "default_hashtags": ["#business", "#entrepreneur", "#startup"]
            }
        ),
        
        Template(
            name="AI Tools Review",
            description="Template pour les revues d'outils IA",
            category="tech",
            topic_template="Test complet de {outil_ia} - Ça vaut le coup ?",
            target_audience="tech-savvy young adults",
            duration_preference="2-3 minutes",
            seo_template={
                "title_patterns": [
                    "🤖 J'ai testé {outil_ia} pendant {durée} - Mon avis HONEST !",
                    "💸 {outil_ia} : Ça vaut vraiment {prix}€/mois ?",
                    "🔥 {outil_ia} - L'outil IA qui va vous faire GAGNER du temps !"
                ],
                "description_template": "J'ai testé {outil_ia} pendant {durée} et voici mon retour d'expérience complet...",
                "default_tags": ["IA", "outils", "productivité", "test", "review"],
                "default_hashtags": ["#IA", "#outils", "#tech", "#productivité"]
            }
        )
    ]
    
    for template in templates:
        db.add(template)
    
    logger.info(f"✅ {len(templates)} templates créés")


def create_pro_demo_user(db: Session):
    """Crée un utilisateur Pro pour tester les fonctionnalités premium"""
    
    # Vérifier si l'utilisateur existe déjà
    existing_user = db.query(User).filter(User.email == "pro@viral-ai.com").first()
    if existing_user:
        return existing_user
    
    # Créer l'utilisateur Pro
    pro_user = User(
        email="pro@viral-ai.com",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKe8FvvAD9nXP1q",  # "demo123"
        full_name="Pro User",
        status=UserStatus.ACTIVE,
        is_verified=True,
        language="fr",
        timezone="Europe/Paris"
    )
    
    db.add(pro_user)
    db.flush()
    
    # Créer son abonnement Pro
    subscription = Subscription(
        user_id=pro_user.id,
        plan=SubscriptionPlan.PRO,
        status=SubscriptionStatus.ACTIVE,
        videos_quota=50,
        videos_used=12,
        stripe_customer_id="cus_demo_pro",
        stripe_subscription_id="sub_demo_pro",
        current_period_end=datetime.now(timezone.utc) + timedelta(days=30)
    )
    
    db.add(subscription)
    
    logger.info("✅ Utilisateur Pro créé: pro@viral-ai.com")
    return pro_user


def reset_demo_data(db: Session):
    """Recrée les données de démo (utilisateur + projets)"""
    
    # Supprimer l'utilisateur démo existant et ses données
    demo_user = db.query(User).filter(User.email == "demo@viral-ai.com").first()
    if demo_user:
        db.delete(demo_user)
        db.commit()
    
    # Recréer les données
    create_demo_user(db)
    logger.info("✅ Données de démo réinitialisées")