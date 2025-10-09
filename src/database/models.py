"""
Modèles de base de données pour Viral AI Video Automation
Utilise SQLAlchemy avec support PostgreSQL et SQLite
"""

from datetime import datetime, timezone
from enum import Enum as PyEnum
from typing import Optional
import uuid

from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, ForeignKey, Enum, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import sqlalchemy as sa

Base = declarative_base()

# Enums
class UserStatus(PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive" 
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

class SubscriptionPlan(PyEnum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"

class SubscriptionStatus(PyEnum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    UNPAID = "unpaid"

class ProjectStatus(PyEnum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    ARCHIVED = "archived"

class NotificationType(PyEnum):
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"

# Modèles

class User(Base):
    """Modèle utilisateur principal"""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    
    # Status et métadonnées
    status = Column(Enum(UserStatus), default=UserStatus.PENDING_VERIFICATION, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_token = Column(String(100), nullable=True)
    reset_password_token = Column(String(100), nullable=True)
    reset_password_expires = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    last_login = Column(DateTime, nullable=True)
    
    # Préférences utilisateur
    language = Column(String(10), default="fr", nullable=False)
    timezone = Column(String(50), default="Europe/Paris", nullable=False)
    email_notifications = Column(Boolean, default=True, nullable=False)
    
    # Relations
    subscription = relationship("Subscription", back_populates="user", uselist=False)
    projects = relationship("Project", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    api_keys = relationship("ApiKey", back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"


class Subscription(Base):
    """Modèle d'abonnement utilisateur"""
    __tablename__ = "subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Plan d'abonnement
    plan = Column(Enum(SubscriptionPlan), default=SubscriptionPlan.FREE, nullable=False)
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE, nullable=False)
    
    # Métadonnées Stripe
    stripe_subscription_id = Column(String(100), nullable=True, unique=True)
    stripe_customer_id = Column(String(100), nullable=True)
    stripe_price_id = Column(String(100), nullable=True)
    
    # Limites et usage
    videos_quota = Column(Integer, default=3, nullable=False)  # Quota mensuel
    videos_used = Column(Integer, default=0, nullable=False)   # Utilisées ce mois
    
    # Dates
    starts_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    ends_at = Column(DateTime, nullable=True)
    current_period_start = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    current_period_end = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Relations
    user = relationship("User", back_populates="subscription")

    def __repr__(self):
        return f"<Subscription(id={self.id}, user_id={self.user_id}, plan={self.plan})>"


class Project(Base):
    """Modèle de projet vidéo"""
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Métadonnées du projet
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    topic = Column(String(500), nullable=False)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.DRAFT, nullable=False)
    
    # Configuration
    enable_seo = Column(Boolean, default=True, nullable=False)
    target_audience = Column(String(100), default="tech-savvy young adults", nullable=False)
    language = Column(String(10), default="fr", nullable=False)
    duration_preference = Column(String(50), default="2-3 minutes", nullable=False)
    
    # Résultats génération
    generated_script = Column(Text, nullable=True)
    seo_data = Column(JSON, nullable=True)  # Titre, description, tags, score SEO
    video_url = Column(String(500), nullable=True)
    thumbnail_url = Column(String(500), nullable=True)
    youtube_url = Column(String(500), nullable=True)
    
    # Métadonnées
    is_favorite = Column(Boolean, default=False, nullable=False)
    is_archived = Column(Boolean, default=False, nullable=False)
    progress_percentage = Column(Float, default=0.0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    # Relations
    user = relationship("User", back_populates="projects")

    def __repr__(self):
        return f"<Project(id={self.id}, title={self.title}, status={self.status})>"


class Notification(Base):
    """Modèle de notification utilisateur"""
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Contenu
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(Enum(NotificationType), default=NotificationType.INFO, nullable=False)
    
    # Action et lien
    action_url = Column(String(500), nullable=True)
    action_label = Column(String(100), nullable=True)
    
    # État
    is_read = Column(Boolean, default=False, nullable=False)
    is_dismissed = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    read_at = Column(DateTime, nullable=True)
    
    # Relations
    user = relationship("User", back_populates="notifications")

    def __repr__(self):
        return f"<Notification(id={self.id}, title={self.title}, is_read={self.is_read})>"


class ApiKey(Base):
    """Modèle de clé API pour utilisateurs"""
    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Clé API
    key_hash = Column(String(255), nullable=False, unique=True)  # Hash de la clé
    name = Column(String(100), nullable=False)  # Nom donné par l'utilisateur
    prefix = Column(String(20), nullable=False)  # Préfixe visible (ex: "vai_abc...")
    
    # Permissions et limites
    scopes = Column(JSON, nullable=False, default=list)  # ["videos:create", "projects:read", etc.]
    rate_limit_per_hour = Column(Integer, default=100, nullable=False)
    
    # État
    is_active = Column(Boolean, default=True, nullable=False)
    last_used_at = Column(DateTime, nullable=True)
    usage_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime, nullable=True)
    
    # Relations
    user = relationship("User", back_populates="api_keys")

    def __repr__(self):
        return f"<ApiKey(id={self.id}, name={self.name}, prefix={self.prefix})>"


class Template(Base):
    """Modèle de template de vidéo"""
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Métadonnées
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)  # "tech", "business", "lifestyle", etc.
    
    # Configuration template
    topic_template = Column(String(500), nullable=False)
    target_audience = Column(String(100), nullable=False)
    duration_preference = Column(String(50), nullable=False)
    
    # Métadonnées SEO
    seo_template = Column(JSON, nullable=True)  # Templates pour titre, description, tags
    
    # Statistiques
    usage_count = Column(Integer, default=0, nullable=False)
    success_rate = Column(Float, default=0.0, nullable=False)  # % de vidéos complétées
    
    # État
    is_public = Column(Boolean, default=True, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    def __repr__(self):
        return f"<Template(id={self.id}, name={self.name}, category={self.category})>"


# Fonctions utilitaires pour la DB

def create_tables(engine):
    """Crée toutes les tables"""
    Base.metadata.create_all(bind=engine)

def drop_tables(engine):
    """Supprime toutes les tables (dev uniquement)"""
    Base.metadata.drop_all(bind=engine)