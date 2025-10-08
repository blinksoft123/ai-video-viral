#!/usr/bin/env python3
"""
FastAPI Web Interface

User-friendly web interface for creating viral videos without technical knowledge.
"""

import asyncio
import logging
import os
import sys
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any
import json
import uuid

# FastAPI imports
from fastapi import FastAPI, HTTPException, BackgroundTasks, Request, Form, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import our workflow system
from workflow.workflow_engine import (
    ViralVideoWorkflowEngine,
    VideoConfig,
    WorkflowStatus,
    VideoProject
)
from core.config_manager import config_manager
from core.api_validator import api_validator
from core.database import db_manager
from core.cost_calculator import cost_calculator
from core.stripe_billing import stripe_billing

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Viral AI Video Automation",
    description="Create viral YouTube videos automatically using AI workflows",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
templates_dir = Path(__file__).parent / "templates"
static_dir = Path(__file__).parent / "static"

# Create directories if they don't exist
templates_dir.mkdir(exist_ok=True)
static_dir.mkdir(exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Templates
templates = Jinja2Templates(directory=templates_dir)

# Global workflow engine
workflow_engine = ViralVideoWorkflowEngine()

# In-memory project storage (use database in production)
active_projects: Dict[str, VideoProject] = {}

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'platform.db')


# Pydantic models for API
class VideoRequest(BaseModel):
    topic: str = Field(..., min_length=5, max_length=200, description="Video topic")
    audience: str = Field(default="tech-savvy young adults", max_length=100, description="Target audience")
    language: str = Field(default="french", pattern="^(french|english)$", description="Video language")
    duration: str = Field(default="2-3 minutes", max_length=50, description="Target duration")
    max_words: int = Field(default=400, ge=100, le=1000, description="Maximum word count")
    format: str = Field(default="16:9", pattern="^(16:9|9:16)$", description="Video format")
    voice_style: str = Field(default="conversational", max_length=50, description="Voice style")
    thumbnail_style: str = Field(default="eye-catching", max_length=50, description="Thumbnail style")
    
    # SEO Parameters
    seo_enabled: bool = Field(default=True, description="Enable SEO optimization")
    target_keywords: List[str] = Field(default=[], description="Target keywords for SEO")
    viral_optimization: bool = Field(default=True, description="Enable viral optimization")
    hashtags_count: int = Field(default=5, ge=1, le=10, description="Number of hashtags to generate")
    competition_analysis: bool = Field(default=True, description="Enable competition analysis")


class ProjectStatus(BaseModel):
    project_id: str
    status: str
    progress: float
    current_step: str
    estimated_time_remaining: int
    created_at: datetime
    results_summary: Dict[str, Any]


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - landing page for non-connected users, dashboard for connected users"""
    # For now, always show landing page (add authentication logic later)
    return templates.TemplateResponse("landing_page.html", {"request": request})


@app.get("/app", response_class=HTMLResponse)
async def app_home(request: Request):
    """App home page with video creation form (for authenticated users)"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse) 
async def dashboard(request: Request):
    """Project dashboard"""
    projects = list(active_projects.values())
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "projects": projects
    })


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """User login page"""
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """User registration page"""
    return templates.TemplateResponse("register.html", {"request": request})


@app.post("/api/create-video")
async def create_video(
    video_request: VideoRequest,
    background_tasks: BackgroundTasks
):
    """
    Create a new viral video project
    """
    try:
        # Generate unique project ID
        project_id = str(uuid.uuid4())
        
        logger.info(f"🚀 Creating new video project: {project_id}")
        logger.info(f"📝 Topic: {video_request.topic}")
        
        # Create video configuration
        config = VideoConfig(
            topic=video_request.topic,
            audience=video_request.audience,
            language=video_request.language,
            duration_target=video_request.duration,
            max_words=video_request.max_words,
            video_format=video_request.format,
            voice_style=video_request.voice_style,
            thumbnail_style=video_request.thumbnail_style,
            # SEO Configuration
            seo_enabled=video_request.seo_enabled,
            target_keywords=video_request.target_keywords,
            viral_optimization=video_request.viral_optimization,
            hashtags_count=video_request.hashtags_count,
            competition_analysis=video_request.competition_analysis
        )
        
        # Start video creation in background
        background_tasks.add_task(process_video_creation, project_id, config)
        
        return {
            "success": True,
            "project_id": project_id,
            "message": "Video creation started successfully",
            "estimated_time": "5-15 minutes",
            "status_url": f"/api/status/{project_id}"
        }
        
    except Exception as e:
        logger.error(f"💥 Video creation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status/{project_id}")
async def get_project_status(project_id: str):
    """
    Get status of video creation project
    """
    try:
        if project_id not in active_projects:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = active_projects[project_id]
        
        # Calculate progress
        progress = calculate_progress(project)
        current_step = get_current_step(project)
        time_remaining = estimate_time_remaining(project)
        
        # Create results summary
        results_summary = {
            "title": project.title,
            "script_ready": bool(project.script),
            "voice_ready": bool(project.voice_file),
            "video_ready": bool(project.video_file),
            "thumbnail_ready": bool(project.thumbnail_file),
            "youtube_url": project.youtube_url,
            "steps_completed": len([r for r in project.results if r.status == WorkflowStatus.SUCCESS]),
            "total_steps": 8
        }
        
        return ProjectStatus(
            project_id=project_id,
            status=project.status.value,
            progress=progress,
            current_step=current_step,
            estimated_time_remaining=time_remaining,
            created_at=project.created_at,
            results_summary=results_summary
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 Status check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/projects")
async def list_projects():
    """
    List all projects
    """
    try:
        projects_list = []
        
        for project in active_projects.values():
            projects_list.append({
                "project_id": project.id,
                "topic": project.config.topic,
                "status": project.status.value,
                "created_at": project.created_at.isoformat(),
                "youtube_url": project.youtube_url,
                "progress": calculate_progress(project)
            })
        
        return {
            "projects": projects_list,
            "total_count": len(projects_list)
        }
        
    except Exception as e:
        logger.error(f"💥 Projects list failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/project/{project_id}/details")
async def get_project_details(project_id: str):
    """
    Get detailed project information
    """
    try:
        if project_id not in active_projects:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = active_projects[project_id]
        
        # Build detailed response
        details = {
            "project_id": project.id,
            "config": {
                "topic": project.config.topic,
                "audience": project.config.audience,
                "language": project.config.language,
                "duration_target": project.config.duration_target,
                "max_words": project.config.max_words,
                "video_format": project.config.video_format,
                "voice_style": project.config.voice_style,
                "thumbnail_style": project.config.thumbnail_style
            },
            "status": project.status.value,
            "created_at": project.created_at.isoformat(),
            "completed_at": project.completed_at.isoformat() if project.completed_at else None,
            "generated_content": {
                "title": project.title,
                "description": project.description[:200] + "..." if project.description else None,
                "tags": project.tags,
                "script_preview": project.script[:500] + "..." if project.script else None,
                "voice_file": project.voice_file,
                "video_file": project.video_file,
                "thumbnail_file": project.thumbnail_file,
                "youtube_url": project.youtube_url
            },
            "workflow_steps": [
                {
                    "step": result.step.value,
                    "status": result.status.value,
                    "execution_time": result.execution_time,
                    "timestamp": result.timestamp.isoformat(),
                    "error": result.error
                }
                for result in project.results
            ]
        }
        
        return details
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 Project details failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/project/{project_id}")
async def delete_project(project_id: str):
    """
    Delete a project
    """
    try:
        if project_id not in active_projects:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Remove project from memory
        del active_projects[project_id]
        
        return {
            "success": True,
            "message": "Project deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 Project deletion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{project_id}/{file_type}")
async def download_file(project_id: str, file_type: str):
    """
    Download generated files (video, thumbnail, etc.)
    """
    try:
        if project_id not in active_projects:
            raise HTTPException(status_code=404, detail="Project not found")
        
        project = active_projects[project_id]
        
        # Get file path based on type
        file_path = None
        if file_type == "video" and project.video_file:
            file_path = project.video_file
        elif file_type == "thumbnail" and project.thumbnail_file:
            file_path = project.thumbnail_file
        elif file_type == "voice" and project.voice_file:
            file_path = project.voice_file
        
        if not file_path or not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(file_path)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"💥 File download failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_projects": len(active_projects),
        "version": "1.0.0"
    }


# Settings API endpoints
@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    """Settings page for API configuration"""
    return templates.TemplateResponse("settings.html", {"request": request})


@app.get("/api/settings")
async def get_settings():
    """
    Get current settings and API key status
    """
    try:
        config = config_manager.load_config()
        
        # Don't return actual API keys, only their status
        api_status = config_manager.get_status_summary()
        
        return {
            "api_keys_status": api_status,
            "settings": config.get("settings", {}),
            "templates": config.get("templates", {})
        }
        
    except Exception as e:
        logger.error(f"Failed to get settings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/settings")
async def save_settings(request: Request):
    """
    Save API keys and settings
    """
    try:
        data = await request.json()
        
        # Save API keys
        if "api_keys" in data:
            success = config_manager.save_api_keys(data["api_keys"])
            if not success:
                raise HTTPException(status_code=500, detail="Failed to save API keys")
        
        # Save general settings
        if "settings" in data:
            success = config_manager.save_settings(data["settings"])
            if not success:
                raise HTTPException(status_code=500, detail="Failed to save settings")
        
        return {
            "success": True,
            "message": "Configuration saved successfully",
            "api_status": config_manager.get_status_summary()
        }
        
    except Exception as e:
        logger.error(f"Failed to save settings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/test-api-key")
async def test_api_key(request: Request):
    """
    Test validity of API key for a service
    """
    try:
        data = await request.json()
        service = data.get("service")
        api_key = data.get("api_key")
        
        if not service or not api_key:
            raise HTTPException(status_code=400, detail="Missing service or API key")
        
        # Validate the API key
        result = await api_validator.validate_api_key(service, api_key)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API key validation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status-summary")
async def get_status_summary():
    """
    Get API key status summary
    """
    try:
        return {
            "api_status": config_manager.get_status_summary(),
            "system_ready": all(config_manager.get_status_summary().values())
        }
        
    except Exception as e:
        logger.error(f"Failed to get status summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Billing Dashboard and API endpoints
@app.get("/billing", response_class=HTMLResponse)
async def billing_dashboard(request: Request):
    """Billing dashboard page"""
    return templates.TemplateResponse("billing_dashboard.html", {"request": request})


@app.post("/api/calculate-cost")
async def calculate_video_cost(request: Request):
    """
    Calculate estimated cost for video generation
    """
    try:
        config = await request.json()
        estimate = cost_calculator.calculate_video_cost(config)
        
        return {
            "openai_cost": estimate.openai_cost,
            "elevenlabs_cost": estimate.elevenlabs_cost,
            "synthesia_cost": estimate.synthesia_cost,
            "dalle_cost": estimate.dalle_cost,
            "youtube_cost": estimate.youtube_cost,
            "total_cost": estimate.total_cost,
            "credits_required": estimate.credits_required,
            "estimated_duration": estimate.estimated_duration,
            "breakdown": estimate.breakdown,
            "warnings": estimate.warnings
        }
        
    except Exception as e:
        logger.error(f"Cost calculation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/user/credits")
async def get_user_credits():
    """
    Get user's current credit balance
    """
    try:
        # For demo purposes, using a default user ID
        # In production, get this from session/auth
        user_id = 1
        credits = db_manager.get_user_credits(user_id)
        return credits
        
    except Exception as e:
        logger.error(f"Failed to get user credits: {e}")
        return {"balance": 10.0, "total_purchased": 10.0, "total_used": 0.0}


# SEO Analysis API endpoints
class SEOAnalysisRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Video title")
    description: str = Field(default="", max_length=2000, description="Video description")
    tags: List[str] = Field(default=[], description="Video tags")
    topic: str = Field(..., min_length=1, max_length=100, description="Video topic")
    target_audience: str = Field(default="jeunes adultes", description="Target audience")
    language: str = Field(default="french", pattern="^(french|english)$", description="Content language")


@app.post("/api/analyze-seo")
async def analyze_seo(seo_request: SEOAnalysisRequest):
    """
    Analyze SEO of video content and provide optimization suggestions
    """
    try:
        logger.info(f"🔍 Starting SEO analysis for: {seo_request.title}")
        
        # Import SEO AI module
        from enhancers.seo_ai import SEOAI
        seo_ai = SEOAI()
        
        # Perform SEO optimization
        seo_results = await seo_ai.optimize_for_youtube(
            title=seo_request.title,
            description=seo_request.description,
            tags=seo_request.tags,
            topic=seo_request.topic,
            target_audience=seo_request.target_audience,
            language=seo_request.language
        )
        
        return {
            "success": True,
            "analysis": {
                "seo_score": seo_results['seo_score'],
                "primary_keywords": seo_results['primary_keywords'],
                "secondary_keywords": seo_results['secondary_keywords'],
                "hashtags": seo_results['hashtags'],
                "improvements": seo_results['improvements']
            },
            "optimized_content": {
                "title": seo_results['optimized_title'],
                "description": seo_results['optimized_description'],
                "tags": seo_results['optimized_tags']
            },
            "original_content": {
                "title": seo_request.title,
                "description": seo_request.description,
                "tags": seo_request.tags
            }
        }
        
    except Exception as e:
        logger.error(f"💥 SEO analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"SEO analysis failed: {str(e)}")


@app.get("/api/user/usage-stats")
async def get_user_usage_stats(days: int = 30):
    """
    Get user's usage statistics
    """
    try:
        # For demo purposes, using a default user ID
        user_id = 1
        stats = db_manager.get_user_usage_stats(user_id, days)
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get usage stats: {e}")
        return {
            "videos_generated": 0,
            "total_cost": 0.0,
            "credits_used": 0.0,
            "avg_cost_per_video": 0.0,
            "recent_transactions": []
        }


@app.get("/api/user/transactions")
async def get_user_transactions(limit: int = 20):
    """
    Get user's recent transactions
    """
    try:
        # For demo purposes, return mock data
        # In production, fetch from database
        mock_transactions = [
            {
                "type": "bonus",
                "amount": 10.0,
                "description": "Welcome bonus credits",
                "date": "2024-10-02T08:00:00Z",
                "balance_after": 10.0
            }
        ]
        return mock_transactions
        
    except Exception as e:
        logger.error(f"Failed to get transactions: {e}")
        return []


@app.post("/api/purchase-credits")
async def purchase_credits(request: Request):
    """
    Purchase credits (mock implementation)
    """
    try:
        data = await request.json()
        amount = data.get("amount", 10)
        
        # In production, integrate with Stripe or other payment processor
        logger.info(f"Mock credit purchase: {amount} credits")
        
        # For demo, just return success
        return {
            "success": True,
            "message": f"Successfully purchased {amount} credits",
            "credits_added": amount,
            "transaction_id": "mock_transaction_123"
        }
        
    except Exception as e:
        logger.error(f"Credit purchase failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/pricing-info")
async def get_pricing_info():
    """
    Get current pricing information
    """
    try:
        pricing = cost_calculator.get_pricing_info()
        return pricing
        
    except Exception as e:
        logger.error(f"Failed to get pricing info: {e}")
        return {}


@app.get("/api/templates")
async def get_video_templates():
    """
    Get pre-defined video templates
    """
    templates_data = [
        {
            "id": "crypto_secrets",
            "name": "Crypto Secrets",
            "description": "Reveal cryptocurrency investment secrets",
            "topic": "Les 3 secrets des millionnaires crypto",
            "audience": "jeunes investisseurs",
            "thumbnail_style": "crypto",
            "estimated_views": "50K-200K"
        },
        {
            "id": "tech_trends",
            "name": "Tech Trends 2024",
            "description": "Latest technology trends and predictions",
            "topic": "10 technologies qui vont changer 2024",
            "audience": "tech enthusiasts",
            "thumbnail_style": "tech",
            "estimated_views": "30K-150K"
        },
        {
            "id": "business_tips",
            "name": "Business Success Tips",
            "description": "Essential business and startup advice",
            "topic": "5 erreurs à éviter en entrepreneuriat",
            "audience": "entrepreneurs débutants",
            "thumbnail_style": "professional",
            "estimated_views": "25K-100K"
        },
        {
            "id": "productivity_hacks",
            "name": "Productivity Hacks",
            "description": "Life-changing productivity techniques",
            "topic": "7 techniques pour doubler sa productivité",
            "audience": "jeunes professionnels",
            "thumbnail_style": "lifestyle",
            "estimated_views": "40K-180K"
        }
    ]
    
    return {"templates": templates_data}


@app.get("/pricing")
def get_pricing():
    """Get current pricing structure for billing"""
    return {
        "video_generation_cost_per_minute": 0.50,
        "voice_synthesis_cost_per_minute": 0.10,
        "api_usage_multiplier": 1.2,
        "credit_packages": [
            {"credits": 10, "price": 9.99, "bonus_credits": 0},
            {"credits": 50, "price": 39.99, "bonus_credits": 5},
            {"credits": 100, "price": 69.99, "bonus_credits": 15},
            {"credits": 500, "price": 299.99, "bonus_credits": 100}
        ]
    }


# Admin endpoints
@app.get("/admin/login")
def admin_login_page(request: Request):
    """Render admin login page"""
    return templates.TemplateResponse("admin_login.html", {"request": request})


@app.post("/admin/login")
async def admin_login(credentials: dict):
    """Admin authentication endpoint"""
    username = credentials.get("username")
    password = credentials.get("password")
    
    # Simple admin auth (in production, use proper password hashing)
    if username == "admin" and password == "admin123":
        return {"success": True, "token": "admin_token_placeholder"}
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")


@app.get("/admin/dashboard")
def admin_dashboard(request: Request):
    """Render admin dashboard page"""
    return templates.TemplateResponse("admin_dashboard.html", {"request": request})


@app.get("/admin/stats")
def get_admin_stats():
    """Get platform statistics for admin dashboard"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Get user stats
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE date(created_at) = date('now')")
        new_users_today = cursor.fetchone()[0]
        
        # Get video stats
        cursor.execute("SELECT COUNT(*) FROM usage_tracking")
        total_videos = cursor.fetchone()[0]
        
        cursor.execute(
            "SELECT COUNT(*) FROM usage_tracking WHERE date(created_at) = date('now')"
        )
        videos_today = cursor.fetchone()[0]
        
        # Get revenue stats
        cursor.execute("SELECT SUM(amount) FROM payment_history WHERE status = 'completed'")
        total_revenue = cursor.fetchone()[0] or 0
        
        cursor.execute(
            "SELECT SUM(amount) FROM payment_history WHERE status = 'completed' AND date(created_at) = date('now')"
        )
        revenue_today = cursor.fetchone()[0] or 0
        
        return {
            "platform_overview": {
                "total_users": total_users,
                "new_users_today": new_users_today,
                "total_videos": total_videos,
                "videos_today": videos_today,
                "total_revenue": total_revenue,
                "revenue_today": revenue_today,
                "active_subscriptions": 0  # Placeholder
            }
        }
    finally:
        conn.close()


@app.get("/admin/users")
def get_admin_users(page: int = 1, limit: int = 50):
    """Get users with pagination for admin dashboard"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        offset = (page - 1) * limit
        
        cursor.execute(
            "SELECT id, email, username, credits, created_at FROM users ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset)
        )
        users = cursor.fetchall()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        return {
            "users": [
                {
                    "id": user[0],
                    "email": user[1],
                    "username": user[2],
                    "credits": user[3],
                    "created_at": user[4],
                    "status": "active"  # Placeholder
                }
                for user in users
            ],
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total_users,
                "pages": (total_users + limit - 1) // limit
            }
        }
    finally:
        conn.close()


@app.post("/admin/users/{user_id}/update")
async def update_user(user_id: int, user_data: dict):
    """Update user details (admin only)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Update user credits if provided
        if "credits" in user_data:
            cursor.execute(
                "UPDATE users SET credits = ? WHERE id = ?",
                (user_data["credits"], user_id)
            )
        
        conn.commit()
        return {"success": True, "message": "User updated successfully"}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        conn.close()


@app.get("/admin/analytics")
def get_admin_analytics():
    """Get analytics data for admin dashboard"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Get usage over time (last 7 days)
        cursor.execute(
            """
            SELECT date(created_at) as date, COUNT(*) as count
            FROM usage_tracking 
            WHERE created_at >= datetime('now', '-7 days')
            GROUP BY date(created_at)
            ORDER BY date
            """
        )
        usage_data = cursor.fetchall()
        
        # Get revenue over time (last 7 days)
        cursor.execute(
            """
            SELECT date(created_at) as date, SUM(amount) as revenue
            FROM payment_history 
            WHERE status = 'completed' AND created_at >= datetime('now', '-7 days')
            GROUP BY date(created_at)
            ORDER BY date
            """
        )
        revenue_data = cursor.fetchall()
        
        return {
            "usage_chart": {
                "labels": [row[0] for row in usage_data],
                "data": [row[1] for row in usage_data]
            },
            "revenue_chart": {
                "labels": [row[0] for row in revenue_data],
                "data": [row[1] for row in revenue_data]
            }
        }
    finally:
        conn.close()


# Stripe webhook endpoint
@app.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    try:
        payload = await request.body()
        sig_header = request.headers.get('stripe-signature')
        
        event = stripe_billing.handle_webhook(payload, sig_header)
        
        if event['type'] == 'payment_intent.succeeded':
            # Handle successful payment
            payment_intent = event['data']['object']
            customer_id = payment_intent.get('customer')
            amount = payment_intent.get('amount', 0) / 100  # Convert from cents
            
            # Add credits to user account
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            try:
                # Find user by Stripe customer ID (you'd need to store this mapping)
                # For now, using a placeholder user ID
                user_id = 1
                
                # Calculate credits based on amount (assuming $1 = 1 credit)
                credits_to_add = int(amount)
                
                cursor.execute(
                    "UPDATE users SET credits = credits + ? WHERE id = ?",
                    (credits_to_add, user_id)
                )
                
                # Record transaction
                cursor.execute(
                    "INSERT INTO payment_history (user_id, amount, credits_purchased, payment_method, stripe_payment_id, status, created_at, completed_at) VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))",
                    (user_id, amount, credits_to_add, 'stripe', payment_intent['id'], 'completed')
                )
                
                conn.commit()
            finally:
                conn.close()
        
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Helper functions
async def process_video_creation(project_id: str, config: VideoConfig):
    """
    Background task to process video creation with usage tracking and billing
    """
    try:
        logger.info(f"🔄 Processing video creation for project {project_id}")
        
        # Calculate estimated cost first
        config_dict = {
            'topic': config.topic,
            'max_words': config.max_words,
            'language': config.language,
            'duration': config.duration_target,
            'format': config.video_format,
            'voice_style': config.voice_style,
            'thumbnail_style': config.thumbnail_style
        }
        
        cost_estimate = cost_calculator.calculate_video_cost(config_dict)
        
        # For demo purposes, using default user ID
        # In production, get from session/auth
        user_id = 1
        
        # Check if user has sufficient credits
        try:
            user_credits = db_manager.get_user_credits(user_id)
            if user_credits['balance'] < cost_estimate.credits_required:
                logger.error(f"Insufficient credits for project {project_id}")
                raise Exception(f"Insufficient credits. Required: {cost_estimate.credits_required:.2f}, Available: {user_credits['balance']:.2f}")
            
            # Deduct credits upfront
            success, message = db_manager.deduct_credits(
                user_id, 
                cost_estimate.credits_required, 
                project_id, 
                f"Video generation: {config.topic[:50]}..."
            )
            
            if not success:
                logger.error(f"Credit deduction failed: {message}")
                raise Exception(f"Credit deduction failed: {message}")
                
            logger.info(f"💳 Deducted {cost_estimate.credits_required:.2f} credits for project {project_id}")
            
        except Exception as credit_error:
            logger.error(f"Billing error: {credit_error}")
            # Continue without billing for demo purposes
        
        # Create video project using workflow engine
        project = await workflow_engine.create_viral_video(config)
        
        # Store in active projects with our project ID
        project.id = project_id
        active_projects[project_id] = project
        
        # Track usage after successful completion
        try:
            metadata = {
                'duration_seconds': 150,  # Estimated from duration_target
                'video_format': config.video_format,
                'language': config.language
            }
            
            db_manager.track_usage(
                user_id=user_id,
                project_id=project_id,
                video_topic=config.topic,
                cost_breakdown={
                    'script': cost_estimate.openai_cost,
                    'voice': cost_estimate.elevenlabs_cost,
                    'video': cost_estimate.synthesia_cost,
                    'thumbnail': cost_estimate.dalle_cost
                },
                total_cost=cost_estimate.total_cost,
                credits_used=cost_estimate.credits_required,
                metadata=metadata
            )
            
            logger.info(f"📊 Usage tracked for project {project_id}")
            
        except Exception as tracking_error:
            logger.error(f"Usage tracking error: {tracking_error}")
        
        logger.info(f"✅ Video creation completed for project {project_id}")
        logger.info(f"💰 Total cost: ${cost_estimate.total_cost:.2f}")
        
    except Exception as e:
        logger.error(f"💥 Video creation failed for project {project_id}: {str(e)}")
        
        # Create failed project entry
        from workflow.workflow_engine import VideoProject
        failed_project = VideoProject(
            id=project_id,
            config=config,
            status=WorkflowStatus.FAILED
        )
        active_projects[project_id] = failed_project


def calculate_progress(project: VideoProject) -> float:
    """Calculate project progress percentage"""
    if project.status == WorkflowStatus.SUCCESS:
        return 100.0
    elif project.status == WorkflowStatus.FAILED:
        return 0.0
    
    # Calculate based on completed steps
    total_steps = 8
    completed_steps = len([r for r in project.results if r.status == WorkflowStatus.SUCCESS])
    
    return (completed_steps / total_steps) * 100.0


def get_current_step(project: VideoProject) -> str:
    """Get current workflow step"""
    if project.status == WorkflowStatus.SUCCESS:
        return "Completed"
    elif project.status == WorkflowStatus.FAILED:
        return "Failed"
    elif project.status == WorkflowStatus.PENDING:
        return "Initializing"
    
    # Get last completed step
    if project.results:
        last_result = project.results[-1]
        return last_result.step.value.replace("_", " ").title()
    
    return "Starting"


def estimate_time_remaining(project: VideoProject) -> int:
    """Estimate remaining time in seconds"""
    if project.status in [WorkflowStatus.SUCCESS, WorkflowStatus.FAILED]:
        return 0
    
    total_steps = 8
    completed_steps = len([r for r in project.results if r.status == WorkflowStatus.SUCCESS])
    remaining_steps = total_steps - completed_steps
    
    # Average 90 seconds per step
    return remaining_steps * 90


if __name__ == "__main__":
    import uvicorn
    
    logger.info("🚀 Starting Viral AI Video Automation Web Interface")
    
    # Run the FastAPI server
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )