#!/usr/bin/env python3
"""
Stripe Billing Integration

Handles payment processing, subscription management, and webhooks for the viral video platform.
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
import hashlib
import hmac

# Import stripe if available, otherwise use mock
try:
    import stripe
    STRIPE_AVAILABLE = True
except ImportError:
    STRIPE_AVAILABLE = False
    # Mock stripe for development
    class MockStripe:
        class Customer:
            @staticmethod
            def create(**kwargs):
                return {"id": f"cus_mock_{hash(kwargs.get('email', 'test'))}", **kwargs}
            
            @staticmethod
            def retrieve(customer_id):
                return {"id": customer_id, "email": "test@example.com"}
        
        class PaymentIntent:
            @staticmethod
            def create(**kwargs):
                return {
                    "id": f"pi_mock_{hash(str(kwargs))}",
                    "client_secret": "pi_mock_secret",
                    "status": "succeeded",
                    **kwargs
                }
        
        class Subscription:
            @staticmethod
            def create(**kwargs):
                return {
                    "id": f"sub_mock_{hash(str(kwargs))}",
                    "status": "active",
                    "current_period_end": int((datetime.now() + timedelta(days=30)).timestamp()),
                    **kwargs
                }
            
            @staticmethod
            def cancel(subscription_id, **kwargs):
                return {"id": subscription_id, "status": "canceled"}
        
        class Price:
            @staticmethod
            def create(**kwargs):
                return {
                    "id": f"price_mock_{hash(str(kwargs))}",
                    **kwargs
                }
    
    stripe = MockStripe()

from .database import db_manager

logger = logging.getLogger(__name__)

class StripeBilling:
    """Stripe billing integration manager"""
    
    def __init__(self):
        if STRIPE_AVAILABLE:
            stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_mock_key')
        
        self.webhook_endpoint_secret = os.getenv('STRIPE_WEBHOOK_SECRET', 'whsec_mock_secret')
        
        # Subscription price IDs (set these in Stripe dashboard)
        self.subscription_prices = {
            'pro_monthly': os.getenv('STRIPE_PRO_MONTHLY_PRICE', 'price_mock_pro'),
            'business_monthly': os.getenv('STRIPE_BUSINESS_MONTHLY_PRICE', 'price_mock_business'),
            'enterprise_monthly': os.getenv('STRIPE_ENTERPRISE_MONTHLY_PRICE', 'price_mock_enterprise')
        }
        
        logger.info(f"Stripe billing initialized (Available: {STRIPE_AVAILABLE})")
    
    async def create_customer(self, user_data: Dict[str, Any]) -> Tuple[bool, str, Optional[str]]:
        """Create a Stripe customer for a user"""
        try:
            customer = stripe.Customer.create(
                email=user_data.get('email'),
                name=user_data.get('username'),
                metadata={
                    'user_id': user_data.get('id'),
                    'source': 'viral_video_platform'
                }
            )
            
            logger.info(f"Created Stripe customer: {customer['id']}")
            return True, "Customer created successfully", customer['id']
            
        except Exception as e:
            logger.error(f"Failed to create Stripe customer: {e}")
            return False, str(e), None
    
    async def create_credit_purchase_intent(self, user_id: int, credit_amount: int, 
                                          customer_id: str = None) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Create a payment intent for credit purchase"""
        try:
            # Calculate price (1 credit = $1 by default)
            amount_cents = credit_amount * 100  # Convert to cents
            
            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency='usd',
                customer=customer_id,
                metadata={
                    'type': 'credit_purchase',
                    'user_id': str(user_id),
                    'credits': str(credit_amount)
                },
                description=f'Purchase {credit_amount} video creation credits'
            )
            
            return True, "Payment intent created", {
                'payment_intent_id': intent['id'],
                'client_secret': intent['client_secret'],
                'amount': amount_cents,
                'credits': credit_amount
            }
            
        except Exception as e:
            logger.error(f"Failed to create payment intent: {e}")
            return False, str(e), None
    
    async def create_subscription(self, user_id: int, plan_tier: str, 
                                customer_id: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Create a subscription for a user"""
        try:
            price_id = self.subscription_prices.get(f'{plan_tier}_monthly')
            if not price_id:
                return False, f"Invalid plan tier: {plan_tier}", None
            
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{'price': price_id}],
                metadata={
                    'user_id': str(user_id),
                    'plan_tier': plan_tier
                },
                expand=['latest_invoice.payment_intent']
            )
            
            # Get plan details
            plan_details = self._get_plan_details(plan_tier)
            
            return True, "Subscription created", {
                'subscription_id': subscription['id'],
                'status': subscription['status'],
                'current_period_end': subscription.get('current_period_end'),
                'plan_details': plan_details
            }
            
        except Exception as e:
            logger.error(f"Failed to create subscription: {e}")
            return False, str(e), None
    
    async def cancel_subscription(self, subscription_id: str) -> Tuple[bool, str]:
        """Cancel a user's subscription"""
        try:
            canceled_subscription = stripe.Subscription.cancel(subscription_id)
            
            logger.info(f"Canceled subscription: {subscription_id}")
            return True, "Subscription canceled successfully"
            
        except Exception as e:
            logger.error(f"Failed to cancel subscription: {e}")
            return False, str(e)
    
    async def handle_webhook(self, payload: bytes, signature: str) -> Tuple[bool, str]:
        """Handle Stripe webhook events"""
        try:
            # Verify webhook signature
            if STRIPE_AVAILABLE:
                event = stripe.Webhook.construct_event(
                    payload, signature, self.webhook_endpoint_secret
                )
            else:
                # Mock webhook handling for development
                event = json.loads(payload.decode('utf-8'))
            
            event_type = event['type']
            event_data = event['data']['object']
            
            logger.info(f"Processing webhook event: {event_type}")
            
            # Handle different event types
            if event_type == 'payment_intent.succeeded':
                await self._handle_payment_success(event_data)
            
            elif event_type == 'invoice.payment_succeeded':
                await self._handle_subscription_payment(event_data)
            
            elif event_type == 'customer.subscription.created':
                await self._handle_subscription_created(event_data)
            
            elif event_type == 'customer.subscription.updated':
                await self._handle_subscription_updated(event_data)
            
            elif event_type == 'customer.subscription.deleted':
                await self._handle_subscription_canceled(event_data)
            
            else:
                logger.info(f"Unhandled webhook event type: {event_type}")
            
            return True, f"Successfully processed {event_type}"
            
        except Exception as e:
            logger.error(f"Webhook processing failed: {e}")
            return False, str(e)
    
    async def _handle_payment_success(self, payment_intent: Dict[str, Any]):
        """Handle successful payment for credit purchase"""
        try:
            metadata = payment_intent.get('metadata', {})
            
            if metadata.get('type') == 'credit_purchase':
                user_id = int(metadata.get('user_id'))
                credits = int(metadata.get('credits'))
                amount = payment_intent['amount'] / 100  # Convert from cents
                
                # Add credits to user account
                current_credits = db_manager.get_user_credits(user_id)
                new_balance = current_credits['balance'] + credits
                new_total_purchased = current_credits['total_purchased'] + credits
                
                # Update database
                db_manager.add_credits(user_id, credits, f"Stripe payment: {payment_intent['id']}")
                
                # Record payment history
                db_manager.record_payment(
                    user_id=user_id,
                    amount=amount,
                    credits_purchased=credits,
                    payment_method='stripe',
                    stripe_payment_id=payment_intent['id'],
                    status='completed'
                )
                
                logger.info(f"Added {credits} credits to user {user_id}")
        
        except Exception as e:
            logger.error(f"Failed to handle payment success: {e}")
    
    async def _handle_subscription_payment(self, invoice: Dict[str, Any]):
        """Handle successful subscription payment"""
        try:
            subscription_id = invoice.get('subscription')
            customer_id = invoice.get('customer')
            amount = invoice.get('amount_paid', 0) / 100
            
            # Get user from customer ID
            user_id = self._get_user_from_customer(customer_id)
            if not user_id:
                logger.error(f"User not found for customer: {customer_id}")
                return
            
            # Add monthly credits based on subscription tier
            subscription_data = self._get_subscription_details(subscription_id)
            monthly_credits = subscription_data.get('monthly_credits', 0)
            
            if monthly_credits > 0:
                db_manager.add_credits(
                    user_id, 
                    monthly_credits, 
                    f"Monthly subscription credits: {subscription_id}"
                )
                
                logger.info(f"Added {monthly_credits} monthly credits to user {user_id}")
        
        except Exception as e:
            logger.error(f"Failed to handle subscription payment: {e}")
    
    async def _handle_subscription_created(self, subscription: Dict[str, Any]):
        """Handle subscription creation"""
        try:
            user_id = int(subscription['metadata'].get('user_id'))
            plan_tier = subscription['metadata'].get('plan_tier')
            
            # Update user's subscription in database
            db_manager.create_subscription(
                user_id=user_id,
                tier=plan_tier,
                stripe_subscription_id=subscription['id'],
                status='active'
            )
            
            logger.info(f"Created subscription for user {user_id}: {plan_tier}")
        
        except Exception as e:
            logger.error(f"Failed to handle subscription creation: {e}")
    
    async def _handle_subscription_updated(self, subscription: Dict[str, Any]):
        """Handle subscription updates"""
        try:
            user_id = int(subscription['metadata'].get('user_id'))
            
            # Update subscription status in database
            db_manager.update_subscription_status(
                user_id=user_id,
                stripe_subscription_id=subscription['id'],
                status=subscription['status']
            )
            
            logger.info(f"Updated subscription for user {user_id}")
        
        except Exception as e:
            logger.error(f"Failed to handle subscription update: {e}")
    
    async def _handle_subscription_canceled(self, subscription: Dict[str, Any]):
        """Handle subscription cancellation"""
        try:
            user_id = int(subscription['metadata'].get('user_id'))
            
            # Update subscription status in database
            db_manager.cancel_subscription(
                user_id=user_id,
                stripe_subscription_id=subscription['id']
            )
            
            logger.info(f"Canceled subscription for user {user_id}")
        
        except Exception as e:
            logger.error(f"Failed to handle subscription cancellation: {e}")
    
    def _get_plan_details(self, plan_tier: str) -> Dict[str, Any]:
        """Get plan details by tier"""
        plans = {
            'pro': {
                'monthly_credits': 50,
                'monthly_price': 29.00,
                'features': ['50 Monthly Credits', 'Premium Templates', 'Priority Support']
            },
            'business': {
                'monthly_credits': 200,
                'monthly_price': 99.00,
                'features': ['200 Monthly Credits', 'All Templates', '24/7 Support', 'API Access']
            },
            'enterprise': {
                'monthly_credits': 1000,
                'monthly_price': 299.00,
                'features': ['1000 Monthly Credits', 'White-label', 'Dedicated Support', 'Custom Features']
            }
        }
        
        return plans.get(plan_tier, {})
    
    def _get_user_from_customer(self, customer_id: str) -> Optional[int]:
        """Get user ID from Stripe customer ID"""
        try:
            # In production, store customer_id in user table
            # For now, extract from metadata or use mock logic
            return 1  # Mock user ID
        except Exception as e:
            logger.error(f"Failed to get user from customer: {e}")
            return None
    
    def _get_subscription_details(self, subscription_id: str) -> Dict[str, Any]:
        """Get subscription details"""
        try:
            # Mock subscription details
            return {
                'monthly_credits': 50,
                'tier': 'pro'
            }
        except Exception as e:
            logger.error(f"Failed to get subscription details: {e}")
            return {}
    
    async def get_customer_portal_url(self, customer_id: str, return_url: str) -> Tuple[bool, str, Optional[str]]:
        """Create customer portal URL for subscription management"""
        try:
            if STRIPE_AVAILABLE:
                session = stripe.billing_portal.Session.create(
                    customer=customer_id,
                    return_url=return_url,
                )
                return True, "Portal URL created", session['url']
            else:
                # Mock portal URL
                return True, "Mock portal URL", f"https://mock-stripe-portal.com/{customer_id}"
                
        except Exception as e:
            logger.error(f"Failed to create portal URL: {e}")
            return False, str(e), None
    
    def validate_webhook_signature(self, payload: bytes, signature: str) -> bool:
        """Validate Stripe webhook signature"""
        try:
            if not STRIPE_AVAILABLE:
                return True  # Skip validation in development
            
            # Stripe signature validation
            expected_signature = hmac.new(
                self.webhook_endpoint_secret.encode('utf-8'),
                payload,
                hashlib.sha256
            ).hexdigest()
            
            # Extract signature from header
            elements = signature.split(',')
            signature_hash = None
            
            for element in elements:
                if element.startswith('v1='):
                    signature_hash = element[3:]
                    break
            
            if not signature_hash:
                return False
            
            return hmac.compare_digest(expected_signature, signature_hash)
            
        except Exception as e:
            logger.error(f"Webhook signature validation failed: {e}")
            return False


# Global Stripe billing instance
stripe_billing = StripeBilling()