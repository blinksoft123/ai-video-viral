#!/usr/bin/env python3
"""
Viral AI Video Automation System - Main CLI

Generate and publish viral YouTube videos automatically using AI workflows.
"""

import argparse
import asyncio
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from workflow.workflow_engine import (
    ViralVideoWorkflowEngine,
    VideoConfig,
    WorkflowStatus,
    create_viral_video
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


def print_banner():
    """Print the application banner"""
    banner = """
🚀 VIRAL AI VIDEO AUTOMATION SYSTEM
====================================
Automated viral video creation using connected AI workflows
From topic to published YouTube video in minutes!
    """
    print(banner)


async def create_video_cli(args):
    """Create a viral video from CLI arguments"""
    
    print_banner()
    
    # Create configuration from arguments
    config = VideoConfig(
        topic=args.topic,
        audience=args.audience,
        language=args.language,
        duration_target=args.duration,
        max_words=args.max_words,
        video_format=args.format,
        voice_style=args.voice_style,
        thumbnail_style=args.thumbnail_style
    )
    
    logger.info(f"🎯 Topic: {config.topic}")
    logger.info(f"👥 Audience: {config.audience}")
    logger.info(f"🌍 Language: {config.language}")
    logger.info(f"⏱️ Target Duration: {config.duration_target}")
    logger.info(f"📐 Format: {config.video_format}")
    
    # Initialize workflow engine
    engine = ViralVideoWorkflowEngine()
    
    try:
        # Create the viral video
        project = await engine.create_viral_video(config)
        
        # Display results
        print("\n" + "="*80)
        print("📊 WORKFLOW RESULTS")
        print("="*80)
        
        print(f"Project ID: {project.id}")
        print(f"Status: {project.status.value}")
        
        if project.completed_at:
            duration = (project.completed_at - project.created_at).total_seconds()
            print(f"Total Time: {duration:.1f} seconds")
        
        print(f"\nGenerated Content:")
        print(f"  📝 Script: {'✅' if project.script else '❌'}")
        print(f"  🎙️ Voice: {'✅' if project.voice_file else '❌'}")
        print(f"  🎬 Video: {'✅' if project.video_file else '❌'}")
        print(f"  🖼️ Thumbnail: {'✅' if project.thumbnail_file else '❌'}")
        print(f"  📺 YouTube: {'✅' if project.youtube_url else '❌'}")
        
        if project.youtube_url:
            print(f"\n🎉 SUCCESS! Video published at:")
            print(f"   {project.youtube_url}")
        
        # Save detailed results if requested
        if args.save_results:
            results_file = f"results_{project.id}.json"
            
            # Create serializable project data
            project_data = {
                "id": project.id,
                "status": project.status.value,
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
                "results": [
                    {
                        "step": result.step.value,
                        "status": result.status.value,
                        "execution_time": result.execution_time,
                        "error": result.error
                    }
                    for result in project.results
                ],
                "generated_content": {
                    "title": project.title,
                    "description": project.description,
                    "tags": project.tags,
                    "script_preview": project.script[:200] + "..." if project.script else None,
                    "voice_file": project.voice_file,
                    "video_file": project.video_file,
                    "thumbnail_file": project.thumbnail_file,
                    "youtube_url": project.youtube_url
                },
                "timestamps": {
                    "created_at": project.created_at.isoformat(),
                    "completed_at": project.completed_at.isoformat() if project.completed_at else None
                }
            }
            
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(project_data, f, indent=2, ensure_ascii=False)
            
            print(f"\n💾 Detailed results saved to: {results_file}")
        
        # Display step-by-step breakdown
        if args.verbose:
            print(f"\n📋 STEP-BY-STEP BREAKDOWN:")
            print("-" * 50)
            
            for result in project.results:
                status_emoji = "✅" if result.status == WorkflowStatus.SUCCESS else "❌"
                print(f"{status_emoji} {result.step.value:<25} {result.execution_time:>6.1f}s")
                
                if result.error:
                    print(f"   Error: {result.error}")
        
        return 0 if project.status == WorkflowStatus.SUCCESS else 1
        
    except KeyboardInterrupt:
        print("\n⏹️ Operation cancelled by user")
        return 130
        
    except Exception as e:
        logger.error(f"💥 Fatal error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Generate viral YouTube videos automatically using AI workflows",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:

  # Basic usage
  python src/main.py --topic "AI Revolution in 2024"
  
  # Advanced configuration
  python src/main.py \\
    --topic "Crypto Secrets" \\
    --audience "young investors" \\
    --language french \\
    --format 9:16 \\
    --save-results
  
  # Quick viral video
  python src/main.py --topic "10 Life Hacks" --voice-style energetic
  
  # YouTube Shorts
  python src/main.py --topic "Tech Tips" --format 9:16 --duration "30-60 seconds"
        """
    )
    
    # Required arguments
    parser.add_argument(
        '--topic', '-t',
        required=True,
        help='Main topic for the viral video'
    )
    
    # Optional configuration
    parser.add_argument(
        '--audience', '-a',
        default='tech-savvy young adults',
        help='Target audience (default: tech-savvy young adults)'
    )
    
    parser.add_argument(
        '--language', '-l',
        choices=['french', 'english'],
        default='french',
        help='Video language (default: french)'
    )
    
    parser.add_argument(
        '--duration', '-d',
        default='2-3 minutes',
        help='Target video duration (default: 2-3 minutes)'
    )
    
    parser.add_argument(
        '--max-words', '-w',
        type=int,
        default=400,
        help='Maximum word count for script (default: 400)'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['16:9', '9:16'],
        default='16:9',
        help='Video format - 16:9 for regular, 9:16 for Shorts (default: 16:9)'
    )
    
    parser.add_argument(
        '--voice-style',
        default='conversational',
        help='Voice style for AI narration (default: conversational)'
    )
    
    parser.add_argument(
        '--thumbnail-style',
        default='eye-catching',
        help='Thumbnail style for AI generation (default: eye-catching)'
    )
    
    # Output options
    parser.add_argument(
        '--save-results',
        action='store_true',
        help='Save detailed results to JSON file'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output with step details'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Run the async workflow
    try:
        exit_code = asyncio.run(create_video_cli(args))
        sys.exit(exit_code)
        
    except KeyboardInterrupt:
        print("\n⏹️ Process interrupted")
        sys.exit(130)


if __name__ == "__main__":
    main()