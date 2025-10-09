"""
Système d'authentification JWT pour Viral AI Video Automation
Gestion complète des tokens, passwords, sessions
"""

import os
import secrets
import string
from datetime import datetime, timedelta, timezone
from typing import Optional, Union
import logging

import bcrypt
import jwt
from fastapi import HTTPException, status, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from ..database.connection import get_db
from ..database.models import User, UserStatus

logger = logging.getLogger(__name__)

# Configuration JWT
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-super-secret-jwt-key-change-in-production")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "30"))

# Security
security = HTTPBearer(auto_error=False)

class AuthenticationError(HTTPException):
    """Exception personnalisée pour les erreurs d'authentification"""
    def __init__(self, detail: str = "Could not validate credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )

class PasswordManager:
    """Gestionnaire de mots de passe avec bcrypt"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash un mot de passe avec bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """Vérifie un mot de passe contre son hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception as e:
            logger.error(f"Erreur vérification password: {str(e)}")
            return False
    
    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """Génère un token sécurisé aléatoire"""
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))


class JWTManager:
    """Gestionnaire de tokens JWT"""
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Crée un token d'accès JWT"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "access"
        })
        
        encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Crée un token de refresh JWT"""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        
        to_encode.update({
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "type": "refresh"
        })
        
        encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def decode_token(token: str) -> dict:
        """Décode et valide un token JWT"""
        try:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token expired")
        except jwt.JWTError:
            raise AuthenticationError("Invalid token")
    
    @staticmethod
    def create_token_pair(user_data: dict) -> dict:
        """Crée une paire de tokens (access + refresh)"""
        access_token = JWTManager.create_access_token(data=user_data)
        refresh_token = JWTManager.create_refresh_token(data=user_data)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }


class UserService:
    """Service de gestion des utilisateurs"""
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """Authentifie un utilisateur avec email/password"""
        user = db.query(User).filter(User.email == email.lower()).first()
        
        if not user:
            return None
        
        if not PasswordManager.verify_password(password, user.hashed_password):
            return None
        
        if user.status not in [UserStatus.ACTIVE, UserStatus.PENDING_VERIFICATION]:
            return None
        
        # Mettre à jour la dernière connexion
        user.last_login = datetime.now(timezone.utc)
        db.commit()
        
        return user
    
    @staticmethod
    def create_user(db: Session, email: str, password: str, full_name: str) -> User:
        """Crée un nouvel utilisateur"""
        # Vérifier si l'email existe déjà
        existing_user = db.query(User).filter(User.email == email.lower()).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Créer l'utilisateur
        hashed_password = PasswordManager.hash_password(password)
        verification_token = PasswordManager.generate_secure_token()
        
        user = User(
            email=email.lower(),
            hashed_password=hashed_password,
            full_name=full_name,
            verification_token=verification_token,
            status=UserStatus.PENDING_VERIFICATION
        )
        
        db.add(user)
        db.flush()  # Pour obtenir l'ID
        
        # Créer l'abonnement gratuit par défaut
        from ..database.models import Subscription, SubscriptionPlan, SubscriptionStatus
        
        subscription = Subscription(
            user_id=user.id,
            plan=SubscriptionPlan.FREE,
            status=SubscriptionStatus.ACTIVE,
            current_period_end=datetime.now(timezone.utc) + timedelta(days=30)
        )
        
        db.add(subscription)
        db.commit()
        
        logger.info(f"Nouvel utilisateur créé: {email}")
        return user
    
    @staticmethod
    def verify_email(db: Session, token: str) -> bool:
        """Vérifie l'email avec le token"""
        user = db.query(User).filter(User.verification_token == token).first()
        
        if not user:
            return False
        
        user.is_verified = True
        user.status = UserStatus.ACTIVE
        user.verification_token = None
        
        db.commit()
        logger.info(f"Email vérifié pour: {user.email}")
        return True
    
    @staticmethod
    def initiate_password_reset(db: Session, email: str) -> Optional[str]:
        """Initie une réinitialisation de mot de passe"""
        user = db.query(User).filter(User.email == email.lower()).first()
        
        if not user:
            return None
        
        reset_token = PasswordManager.generate_secure_token()
        user.reset_password_token = reset_token
        user.reset_password_expires = datetime.now(timezone.utc) + timedelta(hours=24)
        
        db.commit()
        logger.info(f"Reset password initié pour: {email}")
        return reset_token
    
    @staticmethod
    def reset_password(db: Session, token: str, new_password: str) -> bool:
        """Réinitialise le mot de passe avec un token"""
        user = db.query(User).filter(
            User.reset_password_token == token,
            User.reset_password_expires > datetime.now(timezone.utc)
        ).first()
        
        if not user:
            return False
        
        user.hashed_password = PasswordManager.hash_password(new_password)
        user.reset_password_token = None
        user.reset_password_expires = None
        
        db.commit()
        logger.info(f"Mot de passe réinitialisé pour: {user.email}")
        return True


# Dépendances FastAPI

def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Dépendance pour obtenir l'utilisateur actuel depuis le token JWT
    Retourne None si pas authentifié (pour les endpoints optionnels)
    """
    if not credentials:
        return None
    
    try:
        payload = JWTManager.decode_token(credentials.credentials)
        
        if payload.get("type") != "access":
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.status != UserStatus.ACTIVE:
            return None
        
        return user
        
    except AuthenticationError:
        return None


def require_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dépendance qui requiert une authentification obligatoire
    Lève une exception si pas authentifié
    """
    if not credentials:
        raise AuthenticationError("Token missing")
    
    try:
        payload = JWTManager.decode_token(credentials.credentials)
        
        if payload.get("type") != "access":
            raise AuthenticationError("Invalid token type")
        
        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationError("Invalid token payload")
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise AuthenticationError("User not found")
        
        if user.status != UserStatus.ACTIVE:
            raise AuthenticationError("Account not active")
        
        return user
        
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error(f"Erreur authentification: {str(e)}")
        raise AuthenticationError()


def require_verified_user(current_user: User = Depends(require_auth)) -> User:
    """Dépendance qui requiert un utilisateur vérifié"""
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required"
        )
    return current_user


# Utilitaires

def get_user_from_token(token: str, db: Session) -> Optional[User]:
    """Utilitaire pour obtenir un utilisateur depuis un token"""
    try:
        payload = JWTManager.decode_token(token)
        user_id = payload.get("sub")
        
        if user_id:
            return db.query(User).filter(User.id == user_id).first()
        
    except Exception:
        pass
    
    return None


def create_user_token_data(user: User) -> dict:
    """Crée les données utilisateur pour le token JWT"""
    return {
        "sub": str(user.id),
        "email": user.email,
        "name": user.full_name,
        "verified": user.is_verified
    }