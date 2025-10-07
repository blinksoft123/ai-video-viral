#!/usr/bin/env python3
"""
Database Models for User Management and Billing System

Handles users, credits, subscriptions, usage tracking, and billing.
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import json
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class UserRole(Enum):
    USER = "user"
    ADMIN = "admin"
    PREMIUM = "premium"

class SubscriptionStatus(Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    TRIAL = "trial"

class SubscriptionTier(Enum):
    FREE = "free"
    PRO = "pro"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"

class DatabaseManager:
    """Manages all database operations for the viral video platform"""
    
    def __init__(self, db_path: str = "data/platform.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password_hash VARCHAR(128) NOT NULL,
                    salt VARCHAR(32) NOT NULL,
                    role VARCHAR(20) DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    api_keys_configured BOOLEAN DEFAULT 0,
                    profile_data TEXT DEFAULT '{}'
                )
            """)
            
            # Credits table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS credits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    balance DECIMAL(10,2) DEFAULT 0.00,
                    total_purchased DECIMAL(10,2) DEFAULT 0.00,
                    total_used DECIMAL(10,2) DEFAULT 0.00,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Subscriptions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS subscriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    tier VARCHAR(20) NOT NULL,
                    status VARCHAR(20) NOT NULL,
                    monthly_credits DECIMAL(10,2) DEFAULT 0.00,
                    monthly_price DECIMAL(10,2) DEFAULT 0.00,
                    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_date TIMESTAMP,
                    auto_renew BOOLEAN DEFAULT 1,
                    stripe_subscription_id VARCHAR(100),
                    trial_end_date TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Usage tracking table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usage_tracking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    project_id VARCHAR(100) NOT NULL,
                    video_topic TEXT NOT NULL,
                    cost_breakdown TEXT NOT NULL,  -- JSON with detailed costs
                    total_cost DECIMAL(10,4) NOT NULL,
                    credits_used DECIMAL(10,2) NOT NULL,
                    duration_seconds INTEGER,
                    video_format VARCHAR(10),
                    language VARCHAR(10),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    api_usage_data TEXT,  -- JSON with API call details
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Credit transactions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS credit_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    transaction_type VARCHAR(20) NOT NULL,  -- purchase, usage, refund, bonus
                    amount DECIMAL(10,2) NOT NULL,
                    description TEXT NOT NULL,
                    reference_id VARCHAR(100),  -- project_id for usage, payment_id for purchase
                    balance_after DECIMAL(10,2) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT DEFAULT '{}',  -- JSON for additional data
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Payment history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS payment_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    amount DECIMAL(10,2) NOT NULL,
                    credits_purchased DECIMAL(10,2) NOT NULL,
                    payment_method VARCHAR(50),
                    stripe_payment_id VARCHAR(100),
                    status VARCHAR(20) NOT NULL,  -- pending, completed, failed, refunded
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed_at TIMESTAMP,
                    failure_reason TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # API cost configuration table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS api_costs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    service VARCHAR(50) NOT NULL,
                    cost_type VARCHAR(50) NOT NULL,  -- per_token, per_second, per_request, per_image
                    base_cost DECIMAL(10,6) NOT NULL,
                    multiplier DECIMAL(4,2) DEFAULT 1.2,  -- Our markup (20% by default)
                    effective_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    notes TEXT
                )
            """)
            
            # System settings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_settings (
                    key VARCHAR(100) PRIMARY KEY,
                    value TEXT NOT NULL,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            self._insert_default_data(cursor)
            conn.commit()
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def _insert_default_data(self, cursor):
        """Insert default system data"""
        # Default API costs (based on current pricing + 20% markup)
        default_costs = [
            ('openai', 'gpt4_input_token', 0.000036, 1.2, 'GPT-4 input tokens'),
            ('openai', 'gpt4_output_token', 0.000108, 1.2, 'GPT-4 output tokens'),
            ('openai', 'dalle3_image', 0.048, 1.2, 'DALL-E 3 image generation'),
            ('elevenlabs', 'character', 0.00024, 1.2, 'ElevenLabs per character'),
            ('synthesia', 'video_minute', 3.60, 1.2, 'Synthesia per video minute'),
            ('youtube', 'upload', 0.0, 1.0, 'YouTube API (free)')
        ]
        
        for service, cost_type, base_cost, multiplier, notes in default_costs:
            cursor.execute("""
                INSERT OR IGNORE INTO api_costs 
                (service, cost_type, base_cost, multiplier, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (service, cost_type, base_cost, multiplier, notes))
        
        # Default system settings
        settings = [
            ('free_tier_credits', '10.00', 'Free trial credits for new users'),
            ('min_credit_purchase', '5.00', 'Minimum credit purchase amount'),
            ('credit_to_dollar_ratio', '1.00', 'How many credits per dollar'),
            ('trial_period_days', '7', 'Trial period length'),
            ('pro_monthly_credits', '50.00', 'Pro tier monthly credits'),
            ('pro_monthly_price', '29.00', 'Pro tier monthly price'),
            ('business_monthly_credits', '200.00', 'Business tier monthly credits'),
            ('business_monthly_price', '99.00', 'Business tier monthly price')
        ]
        
        for key, value, description in settings:
            cursor.execute("""
                INSERT OR IGNORE INTO system_settings (key, value, description)
                VALUES (?, ?, ?)
            """, (key, value, description))
    
    def create_user(self, username: str, email: str, password: str) -> Tuple[bool, str, Optional[int]]:
        """Create new user with initial free credits"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Check if user exists
            cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
            if cursor.fetchone():
                return False, "User already exists", None
            
            # Hash password
            salt = secrets.token_hex(16)
            password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            
            # Create user
            cursor.execute("""
                INSERT INTO users (username, email, password_hash, salt)
                VALUES (?, ?, ?, ?)
            """, (username, email, password_hash, salt))
            
            user_id = cursor.lastrowid
            
            # Initialize credits with free tier amount
            free_credits = float(self.get_setting('free_tier_credits', '10.00'))
            cursor.execute("""
                INSERT INTO credits (user_id, balance, total_purchased)
                VALUES (?, ?, ?)
            """, (user_id, free_credits, 0.0))
            
            # Create initial transaction record
            cursor.execute("""
                INSERT INTO credit_transactions 
                (user_id, transaction_type, amount, description, balance_after)
                VALUES (?, 'bonus', ?, 'Welcome bonus credits', ?)
            """, (user_id, free_credits, free_credits))
            
            # Create free trial subscription
            trial_days = int(self.get_setting('trial_period_days', '7'))
            trial_end = datetime.now() + timedelta(days=trial_days)
            
            cursor.execute("""
                INSERT INTO subscriptions 
                (user_id, tier, status, monthly_credits, monthly_price, end_date, trial_end_date)
                VALUES (?, 'free', 'trial', ?, 0.00, ?, ?)
            """, (user_id, free_credits, trial_end, trial_end))
            
            conn.commit()
            return True, "User created successfully", user_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"User creation failed: {e}")
            return False, f"Failed to create user: {str(e)}", None
        finally:
            conn.close()
    
    def authenticate_user(self, username: str, password: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Authenticate user and return user data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id, username, email, password_hash, salt, role, is_active
                FROM users WHERE username = ? OR email = ?
            """, (username, username))
            
            user = cursor.fetchone()
            if not user:
                return False, None
            
            user_id, username, email, stored_hash, salt, role, is_active = user
            
            if not is_active:
                return False, None
            
            # Verify password
            password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            if password_hash != stored_hash:
                return False, None
            
            # Update last login
            cursor.execute("""
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
            """, (user_id,))
            conn.commit()
            
            return True, {
                'id': user_id,
                'username': username,
                'email': email,
                'role': role
            }
            
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False, None
        finally:
            conn.close()
    
    def get_user_credits(self, user_id: int) -> Dict[str, float]:
        """Get user's credit information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT balance, total_purchased, total_used
                FROM credits WHERE user_id = ?
            """, (user_id,))
            
            result = cursor.fetchone()
            if result:
                return {
                    'balance': float(result[0]),
                    'total_purchased': float(result[1]),
                    'total_used': float(result[2])
                }
            else:
                # Initialize credits if not exists
                cursor.execute("""
                    INSERT INTO credits (user_id, balance, total_purchased, total_used)
                    VALUES (?, 0.0, 0.0, 0.0)
                """, (user_id,))
                conn.commit()
                return {'balance': 0.0, 'total_purchased': 0.0, 'total_used': 0.0}
                
        except Exception as e:
            logger.error(f"Failed to get user credits: {e}")
            return {'balance': 0.0, 'total_purchased': 0.0, 'total_used': 0.0}
        finally:
            conn.close()
    
    def deduct_credits(self, user_id: int, amount: float, project_id: str, description: str) -> Tuple[bool, str]:
        """Deduct credits from user balance"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get current balance
            cursor.execute("SELECT balance, total_used FROM credits WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            
            if not result:
                return False, "User credits not found"
            
            current_balance, total_used = float(result[0]), float(result[1])
            
            if current_balance < amount:
                return False, f"Insufficient credits. Required: {amount:.2f}, Available: {current_balance:.2f}"
            
            # Update credits
            new_balance = current_balance - amount
            new_total_used = total_used + amount
            
            cursor.execute("""
                UPDATE credits 
                SET balance = ?, total_used = ?, last_updated = CURRENT_TIMESTAMP
                WHERE user_id = ?
            """, (new_balance, new_total_used, user_id))
            
            # Record transaction
            cursor.execute("""
                INSERT INTO credit_transactions
                (user_id, transaction_type, amount, description, reference_id, balance_after)
                VALUES (?, 'usage', ?, ?, ?, ?)
            """, (user_id, amount, description, project_id, new_balance))
            
            conn.commit()
            return True, f"Credits deducted successfully. New balance: {new_balance:.2f}"
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Credit deduction failed: {e}")
            return False, f"Failed to deduct credits: {str(e)}"
        finally:
            conn.close()
    
    def track_usage(self, user_id: int, project_id: str, video_topic: str, 
                   cost_breakdown: Dict[str, float], total_cost: float, 
                   credits_used: float, metadata: Dict[str, Any] = None) -> bool:
        """Track video generation usage"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO usage_tracking
                (user_id, project_id, video_topic, cost_breakdown, total_cost, 
                 credits_used, duration_seconds, video_format, language, api_usage_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, project_id, video_topic,
                json.dumps(cost_breakdown), total_cost, credits_used,
                metadata.get('duration_seconds') if metadata else None,
                metadata.get('video_format') if metadata else None,
                metadata.get('language') if metadata else None,
                json.dumps(metadata) if metadata else '{}'
            ))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Usage tracking failed: {e}")
            return False
        finally:
            conn.close()
    
    def get_user_usage_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Get user usage statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get usage for the last N days
            cursor.execute("""
                SELECT COUNT(*) as video_count,
                       SUM(total_cost) as total_cost,
                       SUM(credits_used) as credits_used,
                       AVG(total_cost) as avg_cost_per_video
                FROM usage_tracking 
                WHERE user_id = ? AND created_at >= datetime('now', '-{} days')
            """.format(days), (user_id,))
            
            stats = cursor.fetchone()
            
            # Get recent transactions
            cursor.execute("""
                SELECT transaction_type, amount, description, created_at
                FROM credit_transactions
                WHERE user_id = ? 
                ORDER BY created_at DESC LIMIT 10
            """, (user_id,))
            
            recent_transactions = [
                {
                    'type': row[0],
                    'amount': float(row[1]),
                    'description': row[2],
                    'date': row[3]
                }
                for row in cursor.fetchall()
            ]
            
            return {
                'videos_generated': stats[0] if stats[0] else 0,
                'total_cost': float(stats[1]) if stats[1] else 0.0,
                'credits_used': float(stats[2]) if stats[2] else 0.0,
                'avg_cost_per_video': float(stats[3]) if stats[3] else 0.0,
                'recent_transactions': recent_transactions,
                'period_days': days
            }
            
        except Exception as e:
            logger.error(f"Failed to get usage stats: {e}")
            return {}
        finally:
            conn.close()
    
    def get_setting(self, key: str, default: str = '') -> str:
        """Get system setting value"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT value FROM system_settings WHERE key = ?", (key,))
            result = cursor.fetchone()
            return result[0] if result else default
        except Exception as e:
            logger.error(f"Failed to get setting {key}: {e}")
            return default
        finally:
            conn.close()
    
    def get_api_costs(self) -> Dict[str, Dict[str, float]]:
        """Get current API cost configuration"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT service, cost_type, base_cost, multiplier
                FROM api_costs WHERE is_active = 1
            """)
            
            costs = {}
            for service, cost_type, base_cost, multiplier in cursor.fetchall():
                if service not in costs:
                    costs[service] = {}
                costs[service][cost_type] = float(base_cost) * float(multiplier)
            
            return costs
            
        except Exception as e:
            logger.error(f"Failed to get API costs: {e}")
            return {}
        finally:
            conn.close()


# Global database manager instance
db_manager = DatabaseManager()