"""
Service d'intégration Stripe pour les paiements et abonnements
Gestion complète des plans, webhooks, facturation
"""

import os
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
import json

import stripe
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..database.models import User, Subscription, SubscriptionPlan, SubscriptionStatus
from ..database.connection import get_db

logger = logging.getLogger(__name__)

# Configuration Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_...")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY", "pk_test_...")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "whsec_...")

# Configuration des prix (à mettre dans les variables d'environnement)
PRICE_CONFIG = {
    SubscriptionPlan.FREE: {
        "stripe_price_id": None,
        "price": 0,
        "videos_quota": 3,
        "features": ["3 vidéos/mois", "SEO de base", "Templates standards"]
    },
    SubscriptionPlan.PRO: {
        "stripe_price_id": os.getenv("STRIPE_PRICE_PRO", "price_pro_monthly"),
        "price": 29,
        "videos_quota": 50,
        "features": ["50 vidéos/mois", "SEO avancé + score", "Avatars IA premium", "Voix ElevenLabs"]
    },
    SubscriptionPlan.ENTERPRISE: {
        "stripe_price_id": os.getenv("STRIPE_PRICE_ENTERPRISE", "price_enterprise_monthly"),
        "price": 99,
        "videos_quota": -1,  # Illimité
        "features": ["Vidéos illimitées", "IA personnalisée", "Support prioritaire", "API dédiée"]
    }
}

class StripeService:
    """Service principal d'intégration Stripe"""
    
    @staticmethod
    def create_customer(user: User) -> str:
        """Crée un customer Stripe pour l'utilisateur"""
        
        try:
            customer = stripe.Customer.create(
                email=user.email,
                name=user.full_name,
                metadata={
                    "user_id": str(user.id),
                    "environment": os.getenv("ENVIRONMENT", "development")
                }
            )
            
            logger.info(f"Customer Stripe créé: {customer.id} pour {user.email}")
            return customer.id
            
        except stripe.error.StripeError as e:
            logger.error(f"Erreur création customer Stripe: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erreur lors de la création du profil de paiement"
            )
    
    @staticmethod
    def create_checkout_session(
        db: Session,
        user: User,
        plan: SubscriptionPlan,
        success_url: str,
        cancel_url: str
    ) -> Dict[str, Any]:
        """Crée une session de checkout Stripe"""
        
        if plan == SubscriptionPlan.FREE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Le plan gratuit ne nécessite pas de paiement"
            )
        
        # Créer ou récupérer le customer Stripe
        subscription = user.subscription
        customer_id = subscription.stripe_customer_id if subscription else None
        
        if not customer_id:
            customer_id = StripeService.create_customer(user)
            
            # Mettre à jour l'abonnement avec le customer_id
            if subscription:
                subscription.stripe_customer_id = customer_id
                db.commit()
        
        # Configuration du plan
        plan_config = PRICE_CONFIG[plan]
        
        try:
            checkout_session = stripe.checkout.Session.create(
                customer=customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price': plan_config["stripe_price_id"],
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
                cancel_url=cancel_url,
                metadata={
                    "user_id": str(user.id),
                    "plan": plan.value,
                    "environment": os.getenv("ENVIRONMENT", "development")
                },
                subscription_data={
                    "metadata": {
                        "user_id": str(user.id),
                        "plan": plan.value
                    }
                },
                allow_promotion_codes=True,
                billing_address_collection='required'
            )
            
            logger.info(f"Session checkout créée: {checkout_session.id} pour {user.email}")
            
            return {
                "session_id": checkout_session.id,
                "session_url": checkout_session.url,
                "publishable_key": STRIPE_PUBLISHABLE_KEY
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Erreur création checkout: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erreur lors de la création de la session de paiement"
            )
    
    @staticmethod
    def create_portal_session(user: User, return_url: str) -> str:
        """Crée une session du portail client Stripe"""
        
        subscription = user.subscription
        if not subscription or not subscription.stripe_customer_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Aucun profil de paiement trouvé"
            )
        
        try:
            portal_session = stripe.billing_portal.Session.create(
                customer=subscription.stripe_customer_id,
                return_url=return_url,
            )
            
            logger.info(f"Session portail créée pour: {user.email}")
            
            return portal_session.url
            
        except stripe.error.StripeError as e:
            logger.error(f"Erreur création portail: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erreur lors de l'accès au portail de facturation"
            )
    
    @staticmethod
    def get_subscription_details(subscription_id: str) -> Optional[Dict[str, Any]]:
        """Récupère les détails d'un abonnement Stripe"""
        
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            
            return {
                "id": subscription.id,
                "status": subscription.status,
                "current_period_start": datetime.fromtimestamp(subscription.current_period_start, timezone.utc),
                "current_period_end": datetime.fromtimestamp(subscription.current_period_end, timezone.utc),
                "cancel_at_period_end": subscription.cancel_at_period_end,
                "canceled_at": datetime.fromtimestamp(subscription.canceled_at, timezone.utc) if subscription.canceled_at else None,
                "customer_id": subscription.customer,
                "price_id": subscription.items.data[0].price.id if subscription.items.data else None
            }
            
        except stripe.error.StripeError as e:
            logger.error(f"Erreur récupération abonnement: {str(e)}")
            return None
    
    @staticmethod
    def cancel_subscription(subscription_id: str, at_period_end: bool = True) -> bool:
        """Annule un abonnement Stripe"""
        
        try:
            if at_period_end:
                # Annulation à la fin de la période
                stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True
                )
            else:
                # Annulation immédiate
                stripe.Subscription.delete(subscription_id)
            
            logger.info(f"Abonnement annulé: {subscription_id}")
            return True
            
        except stripe.error.StripeError as e:
            logger.error(f"Erreur annulation abonnement: {str(e)}")
            return False
    
    @staticmethod
    def get_usage_based_pricing(videos_used: int, plan: SubscriptionPlan) -> Dict[str, Any]:
        """Calcule la tarification basée sur l'usage"""
        
        plan_config = PRICE_CONFIG[plan]
        quota = plan_config["videos_quota"]
        
        if quota == -1:  # Illimité
            return {
                "quota_exceeded": False,
                "overage_cost": 0,
                "next_quota_reset": None
            }
        
        overage = max(0, videos_used - quota)
        overage_cost = overage * 2  # 2€ par vidéo supplémentaire
        
        return {
            "quota_exceeded": overage > 0,
            "overage_videos": overage,
            "overage_cost": overage_cost,
            "cost_per_extra_video": 2
        }


class StripeWebhookHandler:
    """Gestionnaire des webhooks Stripe"""
    
    @staticmethod
    def handle_webhook(payload: bytes, sig_header: str, db: Session) -> Dict[str, Any]:
        """Traite un webhook Stripe"""
        
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            logger.error("Payload webhook invalide")
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe.error.SignatureVerificationError:
            logger.error("Signature webhook invalide")
            raise HTTPException(status_code=400, detail="Invalid signature")
        
        # Traiter l'événement
        event_type = event['type']
        data = event['data']['object']
        
        logger.info(f"Webhook reçu: {event_type}")
        
        if event_type == 'checkout.session.completed':
            return StripeWebhookHandler._handle_checkout_completed(data, db)
        elif event_type == 'customer.subscription.created':
            return StripeWebhookHandler._handle_subscription_created(data, db)
        elif event_type == 'customer.subscription.updated':
            return StripeWebhookHandler._handle_subscription_updated(data, db)
        elif event_type == 'customer.subscription.deleted':
            return StripeWebhookHandler._handle_subscription_deleted(data, db)
        elif event_type == 'invoice.payment_succeeded':
            return StripeWebhookHandler._handle_payment_succeeded(data, db)
        elif event_type == 'invoice.payment_failed':
            return StripeWebhookHandler._handle_payment_failed(data, db)
        else:
            logger.info(f"Événement webhook non traité: {event_type}")
            return {"status": "ignored"}
    
    @staticmethod
    def _handle_checkout_completed(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Traite la completion d'un checkout"""
        
        user_id = data.get('metadata', {}).get('user_id')
        plan_name = data.get('metadata', {}).get('plan')
        
        if not user_id or not plan_name:
            logger.error("Métadonnées manquantes dans le checkout")
            return {"status": "error", "message": "Missing metadata"}
        
        # Récupérer l'utilisateur
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.error(f"Utilisateur non trouvé: {user_id}")
            return {"status": "error", "message": "User not found"}
        
        # Mettre à jour l'abonnement
        subscription = user.subscription
        if subscription:
            try:
                plan = SubscriptionPlan(plan_name)
                plan_config = PRICE_CONFIG[plan]
                
                subscription.plan = plan
                subscription.status = SubscriptionStatus.ACTIVE
                subscription.stripe_customer_id = data.get('customer')
                subscription.stripe_subscription_id = data.get('subscription')
                subscription.videos_quota = plan_config["videos_quota"]
                subscription.videos_used = 0  # Reset du compteur
                
                db.commit()
                
                logger.info(f"Abonnement mis à jour après checkout: {user.email} -> {plan.value}")
                
            except Exception as e:
                logger.error(f"Erreur mise à jour abonnement: {str(e)}")
                db.rollback()
                return {"status": "error", "message": str(e)}
        
        return {"status": "success"}
    
    @staticmethod
    def _handle_subscription_created(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Traite la création d'un abonnement"""
        
        user_id = data.get('metadata', {}).get('user_id')
        if not user_id:
            return {"status": "ignored"}
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.subscription:
            return {"status": "error", "message": "User or subscription not found"}
        
        subscription = user.subscription
        subscription.stripe_subscription_id = data['id']
        subscription.current_period_start = datetime.fromtimestamp(data['current_period_start'], timezone.utc)
        subscription.current_period_end = datetime.fromtimestamp(data['current_period_end'], timezone.utc)
        
        db.commit()
        
        logger.info(f"Abonnement Stripe créé: {data['id']}")
        
        return {"status": "success"}
    
    @staticmethod
    def _handle_subscription_updated(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Traite la mise à jour d'un abonnement"""
        
        subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == data['id']
        ).first()
        
        if not subscription:
            return {"status": "ignored"}
        
        # Mapper le statut Stripe vers notre enum
        stripe_status = data['status']
        if stripe_status == 'active':
            subscription.status = SubscriptionStatus.ACTIVE
        elif stripe_status == 'canceled':
            subscription.status = SubscriptionStatus.CANCELED
        elif stripe_status == 'past_due':
            subscription.status = SubscriptionStatus.PAST_DUE
        elif stripe_status == 'unpaid':
            subscription.status = SubscriptionStatus.UNPAID
        
        subscription.current_period_start = datetime.fromtimestamp(data['current_period_start'], timezone.utc)
        subscription.current_period_end = datetime.fromtimestamp(data['current_period_end'], timezone.utc)
        
        db.commit()
        
        logger.info(f"Abonnement mis à jour: {data['id']} -> {stripe_status}")
        
        return {"status": "success"}
    
    @staticmethod
    def _handle_subscription_deleted(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Traite la suppression d'un abonnement"""
        
        subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == data['id']
        ).first()
        
        if not subscription:
            return {"status": "ignored"}
        
        # Rétrograde vers le plan gratuit
        subscription.plan = SubscriptionPlan.FREE
        subscription.status = SubscriptionStatus.CANCELED
        subscription.videos_quota = PRICE_CONFIG[SubscriptionPlan.FREE]["videos_quota"]
        subscription.stripe_subscription_id = None
        subscription.ends_at = datetime.now(timezone.utc)
        
        db.commit()
        
        logger.info(f"Abonnement supprimé, rétrogradé vers FREE: {subscription.user_id}")
        
        return {"status": "success"}
    
    @staticmethod
    def _handle_payment_succeeded(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Traite un paiement réussi"""
        
        subscription_id = data.get('subscription')
        if not subscription_id:
            return {"status": "ignored"}
        
        subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if subscription:
            # Reset du compteur de vidéos si c'est un nouveau cycle
            period_start = datetime.fromtimestamp(data['period_start'], timezone.utc)
            if period_start > subscription.current_period_start:
                subscription.videos_used = 0
                subscription.current_period_start = period_start
                subscription.current_period_end = datetime.fromtimestamp(data['period_end'], timezone.utc)
                
                db.commit()
                
                logger.info(f"Nouveau cycle de facturation: {subscription_id}")
        
        return {"status": "success"}
    
    @staticmethod
    def _handle_payment_failed(data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Traite un échec de paiement"""
        
        subscription_id = data.get('subscription')
        if not subscription_id:
            return {"status": "ignored"}
        
        subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if subscription:
            subscription.status = SubscriptionStatus.PAST_DUE
            db.commit()
            
            logger.warning(f"Paiement échoué pour: {subscription_id}")
            
            # TODO: Envoyer notification à l'utilisateur
        
        return {"status": "success"}


class BillingService:
    """Service de facturation et gestion des quotas"""
    
    @staticmethod
    def get_user_billing_info(user: User) -> Dict[str, Any]:
        """Récupère les informations de facturation d'un utilisateur"""
        
        subscription = user.subscription
        if not subscription:
            return {"error": "No subscription found"}
        
        plan_config = PRICE_CONFIG[subscription.plan]
        
        # Calculer l'usage
        usage_info = StripeService.get_usage_based_pricing(
            subscription.videos_used, 
            subscription.plan
        )
        
        return {
            "plan": subscription.plan.value,
            "status": subscription.status.value,
            "videos_quota": subscription.videos_quota,
            "videos_used": subscription.videos_used,
            "videos_remaining": max(0, subscription.videos_quota - subscription.videos_used) if subscription.videos_quota > 0 else -1,
            "quota_percentage": (subscription.videos_used / subscription.videos_quota * 100) if subscription.videos_quota > 0 else 0,
            "current_period_start": subscription.current_period_start.isoformat() if subscription.current_period_start else None,
            "current_period_end": subscription.current_period_end.isoformat() if subscription.current_period_end else None,
            "stripe_customer_id": subscription.stripe_customer_id,
            "features": plan_config["features"],
            "monthly_price": plan_config["price"],
            **usage_info
        }
    
    @staticmethod
    def get_available_plans() -> List[Dict[str, Any]]:
        """Récupère la liste des plans disponibles"""
        
        plans = []
        for plan, config in PRICE_CONFIG.items():
            plans.append({
                "plan": plan.value,
                "name": plan.value.title(),
                "price": config["price"],
                "videos_quota": config["videos_quota"],
                "features": config["features"],
                "stripe_price_id": config["stripe_price_id"],
                "is_popular": plan == SubscriptionPlan.PRO
            })
        
        return plans
    
    @staticmethod
    def can_create_video(user: User) -> Dict[str, Any]:
        """Vérifie si un utilisateur peut créer une nouvelle vidéo"""
        
        subscription = user.subscription
        if not subscription:
            return {"allowed": False, "reason": "No subscription"}
        
        if subscription.status != SubscriptionStatus.ACTIVE:
            return {"allowed": False, "reason": "Subscription not active"}
        
        if subscription.videos_quota == -1:  # Illimité
            return {"allowed": True}
        
        if subscription.videos_used >= subscription.videos_quota:
            return {
                "allowed": False,
                "reason": "Quota exceeded",
                "videos_used": subscription.videos_used,
                "videos_quota": subscription.videos_quota
            }
        
        return {
            "allowed": True,
            "videos_remaining": subscription.videos_quota - subscription.videos_used
        }