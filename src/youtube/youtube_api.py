#!/usr/bin/env python3
"""
YouTube API Integration

Automated video uploading and management using Google YouTube Data API v3.
"""

import asyncio
import logging
import os
import time
from typing import Optional, Dict, Any, List
from pathlib import Path
import json

# Google API imports
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload
import pickle

logger = logging.getLogger(__name__)


class YouTubeUploader:
    """
    YouTube API service for automated video uploading and management.
    """
    
    def __init__(self, credentials_path: Optional[str] = None):
        """
        Initialize YouTube uploader service.
        
        Args:
            credentials_path: Path to Google OAuth credentials file
        """
        self.credentials_path = credentials_path or "config/youtube_credentials.json"
        self.token_path = "config/youtube_token.pickle"
        self.scopes = ['https://www.googleapis.com/auth/youtube.upload']
        
        self.youtube_service = None
        self.credentials = None
        
        # YouTube video categories
        self.categories = {
            "tech": "28",          # Science & Technology
            "education": "27",     # Education  
            "entertainment": "24", # Entertainment
            "people_blogs": "22",  # People & Blogs
            "howto": "26",         # Howto & Style
            "news": "25",          # News & Politics
            "business": "28"       # Science & Technology (closest match)
        }
        
        # Default upload settings
        self.default_settings = {
            "privacy_status": "public",  # public, private, unlisted
            "category_id": "22",         # People & Blogs
            "default_language": "fr",
            "default_audio_language": "fr",
            "made_for_kids": False,
            "license": "youtube",        # youtube or creativeCommon
            "embeddable": True,
            "public_stats_viewable": True
        }
    
    async def authenticate(self) -> bool:
        """
        Authenticate with YouTube API using OAuth 2.0.
        
        Returns:
            True if authentication successful, False otherwise
        """
        try:
            logger.info("🔐 Authenticating with YouTube API...")
            
            # Load existing token if available
            if os.path.exists(self.token_path):
                with open(self.token_path, 'rb') as token_file:
                    self.credentials = pickle.load(token_file)
            
            # If credentials are not valid, refresh or reauthenticate
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    logger.info("🔄 Refreshing expired credentials...")
                    self.credentials.refresh(Request())
                else:
                    logger.info("🆕 Starting new OAuth flow...")
                    if not os.path.exists(self.credentials_path):
                        raise FileNotFoundError(
                            f"YouTube credentials file not found: {self.credentials_path}\n"
                            "Please download your OAuth 2.0 credentials from Google Cloud Console"
                        )
                    
                    # Start OAuth flow
                    flow = Flow.from_client_secrets_file(
                        self.credentials_path,
                        scopes=self.scopes
                    )
                    flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'  # For desktop apps
                    
                    # Get authorization URL
                    auth_url, _ = flow.authorization_url(prompt='consent')
                    
                    print(f"\n🌐 Please visit this URL to authorize the application:")
                    print(f"{auth_url}")
                    print("\n📋 Enter the authorization code here:")
                    
                    auth_code = input().strip()
                    
                    # Exchange code for credentials
                    flow.fetch_token(code=auth_code)
                    self.credentials = flow.credentials
                
                # Save credentials for future use
                with open(self.token_path, 'wb') as token_file:
                    pickle.dump(self.credentials, token_file)
            
            # Build YouTube service
            self.youtube_service = build('youtube', 'v3', credentials=self.credentials)
            
            logger.info("✅ YouTube API authentication successful")
            return True
            
        except Exception as e:
            logger.error(f"❌ YouTube authentication failed: {str(e)}")
            return False
    
    async def upload_video(
        self,
        video_file: str,
        title: str,
        description: str,
        tags: List[str],
        thumbnail_file: Optional[str] = None,
        category: str = "tech",
        privacy_status: str = "public",
        scheduled_time: Optional[str] = None
    ) -> Optional[str]:
        """
        Upload video to YouTube.
        
        Args:
            video_file: Path to video file
            title: Video title
            description: Video description
            tags: List of video tags
            thumbnail_file: Path to thumbnail file (optional)
            category: Video category
            privacy_status: Privacy setting (public, private, unlisted)
            scheduled_time: ISO 8601 datetime for scheduled publishing
            
        Returns:
            YouTube video URL or None if failed
        """
        try:
            if not self.youtube_service:
                success = await self.authenticate()
                if not success:
                    raise Exception("YouTube authentication failed")
            
            if not os.path.exists(video_file):
                raise FileNotFoundError(f"Video file not found: {video_file}")
            
            logger.info(f"📺 Uploading video to YouTube...")
            logger.info(f"📝 Title: {title}")
            logger.info(f"📊 File: {video_file}")
            logger.info(f"🔒 Privacy: {privacy_status}")
            
            # Prepare video metadata
            video_metadata = {
                'snippet': {
                    'title': title[:100],  # YouTube title limit
                    'description': description[:5000],  # YouTube description limit
                    'tags': tags[:15],  # Maximum 15 tags
                    'categoryId': self.categories.get(category, self.default_settings["category_id"]),
                    'defaultLanguage': self.default_settings["default_language"],
                    'defaultAudioLanguage': self.default_settings["default_audio_language"]
                },
                'status': {
                    'privacyStatus': privacy_status,
                    'madeForKids': self.default_settings["made_for_kids"],
                    'license': self.default_settings["license"],
                    'embeddable': self.default_settings["embeddable"],
                    'publicStatsViewable': self.default_settings["public_stats_viewable"]
                }
            }
            
            # Add scheduled publish time if provided
            if scheduled_time:
                video_metadata['status']['publishAt'] = scheduled_time
                video_metadata['status']['privacyStatus'] = 'private'  # Must be private for scheduled
            
            # Create media upload object
            media = MediaFileUpload(
                video_file,
                chunksize=-1,  # Upload entire file at once
                resumable=True
            )
            
            # Upload video
            logger.info("⏫ Starting video upload...")
            upload_request = self.youtube_service.videos().insert(
                part=','.join(video_metadata.keys()),
                body=video_metadata,
                media_body=media
            )
            
            # Execute upload with progress tracking
            video_id = await self._execute_upload(upload_request)
            
            if video_id:
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                logger.info(f"✅ Video uploaded successfully: {video_url}")
                
                # Upload thumbnail if provided
                if thumbnail_file and os.path.exists(thumbnail_file):
                    await self._upload_thumbnail(video_id, thumbnail_file)
                
                # Set up analytics tracking
                await self._setup_video_analytics(video_id, title)
                
                return video_url
            else:
                raise Exception("Video upload returned no video ID")
                
        except Exception as e:
            logger.error(f"💥 Video upload failed: {str(e)}")
            return None
    
    async def _execute_upload(self, upload_request) -> Optional[str]:
        """
        Execute video upload with retry logic.
        
        Args:
            upload_request: YouTube API upload request
            
        Returns:
            Video ID or None if failed
        """
        try:
            response = None
            error = None
            retry_count = 0
            max_retries = 3
            
            while response is None:
                try:
                    response = upload_request.next_chunk()
                    if response[0]:
                        # Upload in progress
                        progress = response[0].progress() * 100
                        logger.info(f"📊 Upload progress: {progress:.1f}%")
                    
                    if response[1]:
                        # Upload complete
                        video_id = response[1]['id']
                        logger.info(f"🎉 Upload completed! Video ID: {video_id}")
                        return video_id
                        
                except HttpError as e:
                    if e.resp.status in [500, 502, 503, 504]:
                        # Retriable errors
                        retry_count += 1
                        if retry_count > max_retries:
                            logger.error(f"❌ Max retries exceeded")
                            return None
                        
                        wait_time = 2 ** retry_count
                        logger.warning(f"⏳ Retriable error, waiting {wait_time}s...")
                        await asyncio.sleep(wait_time)
                    else:
                        # Non-retriable error
                        logger.error(f"❌ Upload error: {e}")
                        return None
                        
        except Exception as e:
            logger.error(f"💥 Upload execution failed: {str(e)}")
            return None
    
    async def _upload_thumbnail(self, video_id: str, thumbnail_file: str) -> bool:
        """
        Upload custom thumbnail for video.
        
        Args:
            video_id: YouTube video ID
            thumbnail_file: Path to thumbnail file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"🖼️ Uploading thumbnail for video {video_id}...")
            
            if not os.path.exists(thumbnail_file):
                logger.warning(f"⚠️ Thumbnail file not found: {thumbnail_file}")
                return False
            
            # Create thumbnail media upload
            media = MediaFileUpload(
                thumbnail_file,
                mimetype='image/png'
            )
            
            # Upload thumbnail
            self.youtube_service.thumbnails().set(
                videoId=video_id,
                media_body=media
            ).execute()
            
            logger.info("✅ Thumbnail uploaded successfully")
            return True
            
        except Exception as e:
            logger.warning(f"⚠️ Thumbnail upload failed: {str(e)}")
            return False
    
    async def _setup_video_analytics(self, video_id: str, title: str) -> None:
        """
        Set up analytics tracking for uploaded video.
        
        Args:
            video_id: YouTube video ID
            title: Video title
        """
        try:
            # Store video info for analytics
            analytics_data = {
                "video_id": video_id,
                "title": title,
                "upload_time": time.time(),
                "url": f"https://www.youtube.com/watch?v={video_id}"
            }
            
            # Save to analytics tracking file
            analytics_path = Path("storage/analytics")
            analytics_path.mkdir(parents=True, exist_ok=True)
            
            analytics_file = analytics_path / f"video_{video_id}.json"
            
            with open(analytics_file, 'w', encoding='utf-8') as f:
                json.dump(analytics_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📈 Analytics setup complete: {analytics_file}")
            
        except Exception as e:
            logger.warning(f"⚠️ Analytics setup failed: {str(e)}")
    
    async def update_video(
        self,
        video_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        tags: Optional[List[str]] = None,
        privacy_status: Optional[str] = None
    ) -> bool:
        """
        Update existing video metadata.
        
        Args:
            video_id: YouTube video ID
            title: New title (optional)
            description: New description (optional)
            tags: New tags (optional)
            privacy_status: New privacy status (optional)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.youtube_service:
                success = await self.authenticate()
                if not success:
                    return False
            
            logger.info(f"📝 Updating video {video_id}...")
            
            # Get current video details
            video_response = self.youtube_service.videos().list(
                part='snippet,status',
                id=video_id
            ).execute()
            
            if not video_response['items']:
                logger.error(f"❌ Video not found: {video_id}")
                return False
            
            video = video_response['items'][0]
            
            # Update snippet if provided
            if title or description or tags:
                snippet = video['snippet']
                if title:
                    snippet['title'] = title[:100]
                if description:
                    snippet['description'] = description[:5000]
                if tags:
                    snippet['tags'] = tags[:15]
                
                self.youtube_service.videos().update(
                    part='snippet',
                    body={
                        'id': video_id,
                        'snippet': snippet
                    }
                ).execute()
            
            # Update status if provided
            if privacy_status:
                status = video['status']
                status['privacyStatus'] = privacy_status
                
                self.youtube_service.videos().update(
                    part='status',
                    body={
                        'id': video_id,
                        'status': status
                    }
                ).execute()
            
            logger.info("✅ Video updated successfully")
            return True
            
        except Exception as e:
            logger.error(f"💥 Video update failed: {str(e)}")
            return False
    
    async def get_video_stats(self, video_id: str) -> Optional[Dict[str, Any]]:
        """
        Get video statistics from YouTube.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            Video statistics dictionary or None
        """
        try:
            if not self.youtube_service:
                success = await self.authenticate()
                if not success:
                    return None
            
            # Get video statistics
            response = self.youtube_service.videos().list(
                part='statistics,snippet,status',
                id=video_id
            ).execute()
            
            if not response['items']:
                return None
            
            video = response['items'][0]
            stats = video['statistics']
            snippet = video['snippet']
            status = video['status']
            
            return {
                "video_id": video_id,
                "title": snippet.get('title'),
                "published_at": snippet.get('publishedAt'),
                "view_count": int(stats.get('viewCount', 0)),
                "like_count": int(stats.get('likeCount', 0)),
                "comment_count": int(stats.get('commentCount', 0)),
                "privacy_status": status.get('privacyStatus'),
                "upload_status": status.get('uploadStatus'),
                "url": f"https://www.youtube.com/watch?v={video_id}"
            }
            
        except Exception as e:
            logger.error(f"💥 Failed to get video stats: {str(e)}")
            return None
    
    async def schedule_video(
        self,
        video_file: str,
        title: str,
        description: str,
        tags: List[str],
        publish_time: str,
        thumbnail_file: Optional[str] = None
    ) -> Optional[str]:
        """
        Schedule video for future publishing.
        
        Args:
            video_file: Path to video file
            title: Video title
            description: Video description
            tags: Video tags
            publish_time: ISO 8601 datetime string
            thumbnail_file: Optional thumbnail file
            
        Returns:
            YouTube video URL or None if failed
        """
        return await self.upload_video(
            video_file=video_file,
            title=title,
            description=description,
            tags=tags,
            thumbnail_file=thumbnail_file,
            privacy_status="private",
            scheduled_time=publish_time
        )
    
    async def create_playlist(
        self,
        title: str,
        description: str = "",
        privacy_status: str = "public"
    ) -> Optional[str]:
        """
        Create a YouTube playlist.
        
        Args:
            title: Playlist title
            description: Playlist description
            privacy_status: Privacy setting
            
        Returns:
            Playlist ID or None if failed
        """
        try:
            if not self.youtube_service:
                success = await self.authenticate()
                if not success:
                    return None
            
            logger.info(f"📋 Creating playlist: {title}")
            
            playlist_response = self.youtube_service.playlists().insert(
                part='snippet,status',
                body={
                    'snippet': {
                        'title': title,
                        'description': description,
                        'defaultLanguage': 'fr'
                    },
                    'status': {
                        'privacyStatus': privacy_status
                    }
                }
            ).execute()
            
            playlist_id = playlist_response['id']
            logger.info(f"✅ Playlist created: {playlist_id}")
            
            return playlist_id
            
        except Exception as e:
            logger.error(f"💥 Playlist creation failed: {str(e)}")
            return None
    
    async def add_video_to_playlist(
        self,
        playlist_id: str,
        video_id: str
    ) -> bool:
        """
        Add video to playlist.
        
        Args:
            playlist_id: YouTube playlist ID
            video_id: YouTube video ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.youtube_service:
                success = await self.authenticate()
                if not success:
                    return False
            
            self.youtube_service.playlistItems().insert(
                part='snippet',
                body={
                    'snippet': {
                        'playlistId': playlist_id,
                        'resourceId': {
                            'kind': 'youtube#video',
                            'videoId': video_id
                        }
                    }
                }
            ).execute()
            
            logger.info(f"✅ Added video {video_id} to playlist {playlist_id}")
            return True
            
        except Exception as e:
            logger.error(f"💥 Failed to add video to playlist: {str(e)}")
            return False


# Convenience function for quick video upload
async def upload_viral_video(
    video_file: str,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_file: Optional[str] = None
) -> Optional[str]:
    """
    Quick function to upload viral video to YouTube.
    
    Args:
        video_file: Path to video file
        title: Video title
        description: Video description  
        tags: Video tags
        thumbnail_file: Optional thumbnail
        
    Returns:
        YouTube video URL or None if failed
    """
    uploader = YouTubeUploader()
    return await uploader.upload_video(
        video_file=video_file,
        title=title,
        description=description,
        tags=tags,
        thumbnail_file=thumbnail_file
    )


if __name__ == "__main__":
    # Test YouTube integration
    async def test_youtube_integration():
        try:
            uploader = YouTubeUploader()
            
            # Test authentication
            success = await uploader.authenticate()
            print(f"Authentication: {'✅' if success else '❌'}")
            
            if success:
                # Test getting video stats (if you have a video ID)
                # stats = await uploader.get_video_stats("YOUR_VIDEO_ID")
                # print(f"Video stats: {stats}")
                
                print("✅ YouTube integration test completed")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    # asyncio.run(test_youtube_integration())