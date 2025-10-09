"""
Routes d'authentification pour l'API
Login, signup, verification email, reset password, etc.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, validator
from sqlalchemy.orm import Session

from ..database.connection import get_db
from ..database.models import User, UserStatus
from .jwt_auth import (
    UserService, JWTManager, create_user_token_data,
    require_auth, get_current_user, security
)

logger = logging.getLogger(__name__)

# Router
router = APIRouter(prefix="/auth", tags=["Authentication"])

# Modèles Pydantic

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False

class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Le mot de passe doit contenir au moins 6 caractères')
        return v
    
    @validator('full_name')
    def validate_full_name(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Le nom complet doit contenir au moins 2 caractères')
        return v.strip()

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    
    @validator('new_password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Le mot de passe doit contenir au moins 6 caractères')
        return v

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Le mot de passe doit contenir au moins 6 caractères')
        return v

class VerifyEmailRequest(BaseModel):
    token: str

# Réponses

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    user: dict

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    is_verified: bool
    status: str
    created_at: datetime
    last_login: Optional[datetime]

class MessageResponse(BaseModel):
    message: str
    success: bool = True

# Endpoints

@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Connexion utilisateur avec email/password"""
    
    # Authentifier l'utilisateur
    user = UserService.authenticate_user(db, login_data.email, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    # Créer les tokens JWT
    user_data = create_user_token_data(user)
    tokens = JWTManager.create_token_pair(user_data)
    
    # Préparer la réponse utilisateur
    user_response = {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "is_verified": user.is_verified,
        "status": user.status.value,
        "avatar_url": user.avatar_url,
        "subscription_plan": user.subscription.plan.value if user.subscription else "free"
    }
    
    logger.info(f"Connexion réussie pour: {user.email}")
    
    return TokenResponse(
        **tokens,
        user=user_response
    )


@router.post("/signup", response_model=TokenResponse)
async def signup(
    signup_data: SignupRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Inscription d'un nouvel utilisateur"""
    
    try:
        # Créer l'utilisateur
        user = UserService.create_user(
            db=db,
            email=signup_data.email,
            password=signup_data.password,
            full_name=signup_data.full_name
        )
        
        # Envoyer l'email de vérification (en arrière-plan)
        # background_tasks.add_task(send_verification_email, user.email, user.verification_token)
        
        # Créer les tokens JWT (même pour utilisateur non vérifié)
        user_data = create_user_token_data(user)
        tokens = JWTManager.create_token_pair(user_data)
        
        # Préparer la réponse utilisateur
        user_response = {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "is_verified": user.is_verified,
            "status": user.status.value,
            "avatar_url": user.avatar_url,
            "subscription_plan": user.subscription.plan.value if user.subscription else "free"
        }
        
        logger.info(f"Inscription réussie pour: {user.email}")
        
        return TokenResponse(
            **tokens,
            user=user_response
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'inscription: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la création du compte"
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Rafraîchit les tokens JWT"""
    
    try:
        # Décoder le refresh token
        payload = JWTManager.decode_token(refresh_data.refresh_token)
        
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        
        # Récupérer l'utilisateur
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.status != UserStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Créer de nouveaux tokens
        user_data = create_user_token_data(user)
        tokens = JWTManager.create_token_pair(user_data)
        
        # Préparer la réponse utilisateur
        user_response = {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "is_verified": user.is_verified,
            "status": user.status.value,
            "avatar_url": user.avatar_url,
            "subscription_plan": user.subscription.plan.value if user.subscription else "free"
        }
        
        return TokenResponse(
            **tokens,
            user=user_response
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors du refresh: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(
    verify_data: VerifyEmailRequest,
    db: Session = Depends(get_db)
):
    """Vérifie l'email avec le token de vérification"""
    
    success = UserService.verify_email(db, verify_data.token)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token de vérification invalide ou expiré"
        )
    
    return MessageResponse(
        message="Email vérifié avec succès !"
    )


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    forgot_data: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Initie une réinitialisation de mot de passe"""
    
    reset_token = UserService.initiate_password_reset(db, forgot_data.email)
    
    # Toujours retourner succès pour éviter l'énumération d'emails
    if reset_token:
        # background_tasks.add_task(send_password_reset_email, forgot_data.email, reset_token)
        logger.info(f"Email de reset envoyé pour: {forgot_data.email}")
    
    return MessageResponse(
        message="Si cet email est enregistré, vous recevrez un lien de réinitialisation"
    )


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    reset_data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    """Réinitialise le mot de passe avec un token"""
    
    success = UserService.reset_password(db, reset_data.token, reset_data.new_password)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token de réinitialisation invalide ou expiré"
        )
    
    return MessageResponse(
        message="Mot de passe réinitialisé avec succès !"
    )


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    change_data: ChangePasswordRequest,
    current_user: User = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Change le mot de passe de l'utilisateur connecté"""
    
    # Vérifier le mot de passe actuel
    from .jwt_auth import PasswordManager
    
    if not PasswordManager.verify_password(change_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mot de passe actuel incorrect"
        )
    
    # Changer le mot de passe
    current_user.hashed_password = PasswordManager.hash_password(change_data.new_password)
    db.commit()
    
    logger.info(f"Mot de passe changé pour: {current_user.email}")
    
    return MessageResponse(
        message="Mot de passe changé avec succès !"
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(require_auth)
):
    """Récupère les informations de l'utilisateur connecté"""
    
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        is_verified=current_user.is_verified,
        status=current_user.status.value,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
):
    """Déconnexion (côté client principalement)"""
    
    # En JWT, la déconnexion est principalement côté client
    # On pourrait implémenter une blacklist de tokens ici si nécessaire
    
    return MessageResponse(
        message="Déconnexion réussie"
    )


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification_email(
    current_user: User = Depends(require_auth),
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Renvoie l'email de vérification"""
    
    if current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email déjà vérifié"
        )
    
    # Générer un nouveau token si nécessaire
    if not current_user.verification_token:
        from .jwt_auth import PasswordManager
        current_user.verification_token = PasswordManager.generate_secure_token()
        db.commit()
    
    # background_tasks.add_task(send_verification_email, current_user.email, current_user.verification_token)
    
    return MessageResponse(
        message="Email de vérification renvoyé"
    )


# Fonction utilitaire pour les emails (à implémenter)
async def send_verification_email(email: str, token: str):
    """Envoie l'email de vérification"""
    # TODO: Implémenter l'envoi d'email
    logger.info(f"Email de vérification à envoyer: {email} avec token: {token}")

async def send_password_reset_email(email: str, token: str):
    """Envoie l'email de réinitialisation de mot de passe"""
    # TODO: Implémenter l'envoi d'email
    logger.info(f"Email de reset à envoyer: {email} avec token: {token}")