#!/usr/bin/env python3
"""
Content Enhancement AI Integration

AI-powered content enhancement for viral optimization including titles,
descriptions, tags, and SEO optimization.
"""

import asyncio
import aiohttp
import logging
import os
import time
import re
from typing import Optional, Dict, Any, List, Tuple
import json
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ViralContent:
    """Enhanced content for viral videos"""
    title: str
    description: str
    tags: List[str]
    hashtags: List[str]
    thumbnail_suggestions: List[str]
    viral_score: float


class ContentEnhancerAI:
    """
    AI service for enhancing content to maximize viral potential.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize content enhancement service.
        
        Args:
            api_key: OpenAI API key (optional, can use env variable)
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.base_url = "https://api.openai.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Viral optimization patterns
        self.viral_patterns = {
            "hooks": [
                "secrets", "hidden", "shocking", "revealed", "exposed",
                "truth", "reality", "exposed", "behind the scenes"
            ],
            "numbers": ["3", "5", "7", "10", "15", "20"],
            "emotions": [
                "amazing", "incredible", "shocking", "unbelievable",
                "mind-blowing", "life-changing", "game-changing"
            ],
            "urgency": [
                "now", "today", "immediately", "urgent", "breaking",
                "latest", "new", "fresh", "update"
            ]
        }
        
        # SEO keyword categories
        self.seo_categories = {
            "tech": ["technology", "AI", "artificial intelligence", "innovation", "digital"],
            "crypto": ["cryptocurrency", "bitcoin", "blockchain", "crypto", "trading"],
            "business": ["business", "entrepreneur", "startup", "money", "success"],
            "lifestyle": ["lifestyle", "tips", "hacks", "productivity", "personal"],
            "education": ["learn", "tutorial", "guide", "how to", "education"]
        }
    
    async def enhance_for_virality(
        self,
        script: str,
        title: str,
        topic: str,
        target_audience: str = "young adults"
    ) -> Dict[str, Any]:
        """
        Enhance content for maximum viral potential.
        
        Args:
            script: Original video script
            title: Original title
            topic: Video topic
            target_audience: Target audience
            
        Returns:
            Enhanced content dictionary
        """
        try:
            logger.info(f"✨ Enhancing content for virality...")
            logger.info(f"📝 Topic: {topic}")
            logger.info(f"👥 Audience: {target_audience}")
            
            # Generate viral title variations
            viral_titles = await self._generate_viral_titles(title, topic)
            
            # Create optimized description
            description = await self._create_viral_description(script, topic, target_audience)
            
            # Generate strategic tags
            tags = await self._generate_viral_tags(topic, title)
            
            # Create hashtags for social sharing
            hashtags = await self._generate_hashtags(topic, target_audience)
            
            # Suggest thumbnail concepts
            thumbnail_suggestions = await self._suggest_thumbnails(title, topic)
            
            # Calculate viral potential score
            viral_score = await self._calculate_viral_score(
                viral_titles[0] if viral_titles else title,
                description,
                tags,
                topic
            )
            
            enhanced_content = {
                "enhanced_title": viral_titles[0] if viral_titles else title,
                "title_variations": viral_titles,
                "enhanced_description": description,
                "viral_tags": tags,
                "hashtags": hashtags,
                "thumbnail_suggestions": thumbnail_suggestions,
                "viral_score": viral_score,
                "optimization_notes": await self._generate_optimization_notes(topic, viral_score)
            }
            
            logger.info(f"✅ Content enhanced (Viral Score: {viral_score}/10)")
            
            return enhanced_content
            
        except Exception as e:
            logger.error(f"💥 Content enhancement failed: {str(e)}")
            raise
    
    async def _generate_viral_titles(self, original_title: str, topic: str) -> List[str]:
        """
        Generate viral title variations using AI.
        
        Args:
            original_title: Original video title
            topic: Video topic
            
        Returns:
            List of viral title variations
        """
        try:
            prompt = f"""
            Create 5 viral YouTube titles based on this topic and original title:
            
            Original: {original_title}
            Topic: {topic}
            
            Rules for viral titles:
            - Use numbers (3, 5, 7, 10 work best)
            - Include emotional hooks (secrets, shocking, revealed)
            - Add urgency (now, today, latest)
            - Keep under 60 characters
            - Make them clickable but not misleading
            - Target French YouTube audience
            
            Return only the titles, one per line.
            """
            
            response = await self._call_openai(prompt, max_tokens=300)
            
            if response:
                titles = [line.strip() for line in response.split('\n') if line.strip()]
                return titles[:5]  # Return top 5
            
            return [original_title]  # Fallback
            
        except Exception as e:
            logger.warning(f"⚠️ Title generation failed: {str(e)}")
            return [original_title]
    
    async def _create_viral_description(
        self,
        script: str,
        topic: str,
        target_audience: str
    ) -> str:
        """
        Create optimized video description for viral potential.
        
        Args:
            script: Video script content
            topic: Video topic
            target_audience: Target audience
            
        Returns:
            Optimized video description
        """
        try:
            # Extract key points from script
            key_points = await self._extract_key_points(script)
            
            prompt = f"""
            Create a viral YouTube video description based on:
            
            Topic: {topic}
            Target Audience: {target_audience}
            Key Points: {', '.join(key_points)}
            
            Structure:
            1. Hook line that captures attention
            2. Brief overview of what viewers will learn
            3. Timestamps for key sections (estimated)
            4. Call-to-action for engagement
            5. Social media handles/links placeholder
            6. Relevant hashtags
            
            Keep it under 5000 characters.
            Make it engaging and clickable.
            Use French language.
            """
            
            description = await self._call_openai(prompt, max_tokens=800)
            
            return description or f"Découvrez {topic} dans cette vidéo exclusive !"
            
        except Exception as e:
            logger.warning(f"⚠️ Description generation failed: {str(e)}")
            return f"Découvrez tout sur {topic} dans cette vidéo !"
    
    async def _generate_viral_tags(self, topic: str, title: str) -> List[str]:
        """
        Generate strategic tags for viral reach.
        
        Args:
            topic: Video topic
            title: Video title
            
        Returns:
            List of strategic tags
        """
        try:
            # Base tags from topic analysis
            base_tags = self._extract_topic_tags(topic)
            
            # Generate additional AI tags
            prompt = f"""
            Generate 15 strategic YouTube tags for maximum reach:
            
            Topic: {topic}
            Title: {title}
            
            Include:
            - Primary keywords
            - Long-tail keywords  
            - Trending terms
            - Audience-specific terms
            - French language tags
            
            Return comma-separated list.
            """
            
            ai_tags_response = await self._call_openai(prompt, max_tokens=200)
            
            if ai_tags_response:
                ai_tags = [tag.strip().lower() for tag in ai_tags_response.split(',')]
                all_tags = list(set(base_tags + ai_tags))  # Remove duplicates
                return all_tags[:15]  # YouTube limit
            
            return base_tags
            
        except Exception as e:
            logger.warning(f"⚠️ Tag generation failed: {str(e)}")
            return self._extract_topic_tags(topic)
    
    async def _generate_hashtags(self, topic: str, target_audience: str) -> List[str]:
        """
        Generate hashtags for social media sharing.
        
        Args:
            topic: Video topic
            target_audience: Target audience
            
        Returns:
            List of relevant hashtags
        """
        try:
            hashtags = []
            
            # Topic-based hashtags
            topic_words = topic.lower().split()
            for word in topic_words:
                if len(word) > 3:  # Skip short words
                    hashtags.append(f"#{word}")
            
            # Audience-based hashtags
            if "young" in target_audience.lower():
                hashtags.extend(["#jeunes", "#tendance", "#viral"])
            
            if "tech" in topic.lower():
                hashtags.extend(["#tech", "#innovation", "#futur"])
            
            if "crypto" in topic.lower():
                hashtags.extend(["#crypto", "#bitcoin", "#investissement"])
            
            # General viral hashtags
            hashtags.extend([
                "#youtube", "#pourtoi", "#viral", "#france",
                "#contenu", "#education", "#inspiration"
            ])
            
            return list(set(hashtags))[:10]  # Remove duplicates, limit to 10
            
        except Exception as e:
            logger.warning(f"⚠️ Hashtag generation failed: {str(e)}")
            return ["#youtube", "#viral", "#france"]
    
    async def _suggest_thumbnails(self, title: str, topic: str) -> List[str]:
        """
        Suggest thumbnail concepts for viral appeal.
        
        Args:
            title: Video title
            topic: Video topic
            
        Returns:
            List of thumbnail suggestions
        """
        try:
            suggestions = []
            
            # Emotion-based thumbnails
            if any(word in title.lower() for word in ["secret", "choc", "révélé"]):
                suggestions.append("Personne avec expression choquée, flèche rouge pointant vers l'élément clé")
            
            # Number-based thumbnails
            numbers = re.findall(r'\d+', title)
            if numbers:
                suggestions.append(f"Grande police avec le chiffre {numbers[0]} en évidence, couleurs contrastées")
            
            # Topic-specific suggestions
            if "crypto" in topic.lower():
                suggestions.append("Symboles Bitcoin/crypto, graphiques montants, couleurs or et vert")
            elif "tech" in topic.lower():
                suggestions.append("Éléments futuristes, couleurs bleu/cyan, icônes technologiques")
            elif "business" in topic.lower():
                suggestions.append("Personne en costume, éléments de réussite, couleurs professionnelles")
            
            # General viral elements
            suggestions.append("Visage expressif avec émotions fortes, texte en gras, couleurs vives")
            suggestions.append("Composition avec contraste élevé, éléments graphiques modernes")
            
            return suggestions[:5]
            
        except Exception as e:
            logger.warning(f"⚠️ Thumbnail suggestion failed: {str(e)}")
            return ["Thumbnail avec expression surprise et couleurs vives"]
    
    async def _calculate_viral_score(
        self,
        title: str,
        description: str,
        tags: List[str],
        topic: str
    ) -> float:
        """
        Calculate viral potential score (0-10).
        
        Args:
            title: Video title
            description: Video description
            tags: Video tags
            topic: Video topic
            
        Returns:
            Viral score (0-10)
        """
        try:
            score = 0.0
            
            # Title analysis (30% weight)
            title_score = self._analyze_title_virality(title)
            score += title_score * 0.3
            
            # Tags analysis (25% weight)
            tags_score = self._analyze_tags_quality(tags, topic)
            score += tags_score * 0.25
            
            # Description analysis (20% weight)
            desc_score = self._analyze_description_quality(description)
            score += desc_score * 0.2
            
            # Topic trending potential (25% weight)
            trend_score = self._analyze_trend_potential(topic)
            score += trend_score * 0.25
            
            return round(min(score, 10.0), 1)  # Cap at 10.0
            
        except Exception as e:
            logger.warning(f"⚠️ Viral score calculation failed: {str(e)}")
            return 5.0  # Default neutral score
    
    def _analyze_title_virality(self, title: str) -> float:
        """Analyze title for viral potential (0-10)"""
        score = 0.0
        title_lower = title.lower()
        
        # Check for numbers
        if any(num in title for num in self.viral_patterns["numbers"]):
            score += 2.0
        
        # Check for viral hooks
        hook_count = sum(1 for hook in self.viral_patterns["hooks"] if hook in title_lower)
        score += min(hook_count * 1.5, 3.0)
        
        # Check for emotional words
        emotion_count = sum(1 for emotion in self.viral_patterns["emotions"] if emotion in title_lower)
        score += min(emotion_count * 1.0, 2.0)
        
        # Check length (optimal 30-60 characters)
        if 30 <= len(title) <= 60:
            score += 2.0
        elif len(title) < 30 or len(title) > 70:
            score -= 1.0
        
        # Check for urgency words
        urgency_count = sum(1 for word in self.viral_patterns["urgency"] if word in title_lower)
        score += min(urgency_count * 1.0, 1.0)
        
        return min(score, 10.0)
    
    def _analyze_tags_quality(self, tags: List[str], topic: str) -> float:
        """Analyze tags quality for SEO (0-10)"""
        if not tags:
            return 0.0
        
        score = 0.0
        
        # Check tag count (optimal 10-15)
        if 10 <= len(tags) <= 15:
            score += 3.0
        elif 5 <= len(tags) < 10:
            score += 2.0
        else:
            score += 1.0
        
        # Check for topic relevance
        topic_words = topic.lower().split()
        relevant_tags = sum(1 for tag in tags if any(word in tag.lower() for word in topic_words))
        score += min(relevant_tags * 0.5, 3.0)
        
        # Check for variety (short and long-tail)
        short_tags = [tag for tag in tags if len(tag.split()) == 1]
        long_tags = [tag for tag in tags if len(tag.split()) > 1]
        
        if short_tags and long_tags:
            score += 2.0
        elif short_tags or long_tags:
            score += 1.0
        
        # Check for trending keywords
        trending_score = self._check_trending_keywords(tags)
        score += trending_score
        
        return min(score, 10.0)
    
    def _analyze_description_quality(self, description: str) -> float:
        """Analyze description quality (0-10)"""
        if not description:
            return 0.0
        
        score = 0.0
        
        # Check length (optimal 125-500 characters)
        if 125 <= len(description) <= 500:
            score += 3.0
        elif 50 <= len(description) < 125:
            score += 2.0
        else:
            score += 1.0
        
        # Check for call-to-action
        cta_words = ["abonne", "like", "partage", "commente", "clique"]
        if any(word in description.lower() for word in cta_words):
            score += 2.0
        
        # Check for timestamps or structure
        if ":" in description or any(word in description.lower() for word in ["chapitres", "timestamps"]):
            score += 2.0
        
        # Check for engagement hooks
        hook_words = ["découvre", "apprends", "secrets", "révélé"]
        hook_count = sum(1 for word in hook_words if word in description.lower())
        score += min(hook_count * 0.5, 3.0)
        
        return min(score, 10.0)
    
    def _analyze_trend_potential(self, topic: str) -> float:
        """Analyze topic trending potential (0-10)"""
        score = 5.0  # Base neutral score
        topic_lower = topic.lower()
        
        # High-trending topics
        high_trend = ["ai", "crypto", "bitcoin", "tiktok", "viral", "argent", "business"]
        if any(word in topic_lower for word in high_trend):
            score += 3.0
        
        # Medium-trending topics  
        med_trend = ["tech", "productivité", "startup", "marketing", "lifestyle"]
        elif any(word in topic_lower for word in med_trend):
            score += 1.5
        
        # Evergreen topics
        evergreen = ["education", "tutoriel", "guide", "conseils"]
        if any(word in topic_lower for word in evergreen):
            score += 1.0
        
        return min(score, 10.0)
    
    def _check_trending_keywords(self, tags: List[str]) -> float:
        """Check for trending keywords in tags"""
        trending_keywords = [
            "2024", "nouveau", "tendance", "viral", "populaire",
            "ai", "ia", "crypto", "bitcoin", "tech", "innovation"
        ]
        
        trend_count = sum(1 for tag in tags if any(keyword in tag.lower() for keyword in trending_keywords))
        return min(trend_count * 0.5, 2.0)
    
    def _extract_topic_tags(self, topic: str) -> List[str]:
        """Extract base tags from topic"""
        tags = []
        topic_lower = topic.lower()
        
        # Add topic words as tags
        words = topic.split()
        tags.extend([word.lower() for word in words if len(word) > 2])
        
        # Add category tags
        for category, keywords in self.seo_categories.items():
            if any(keyword in topic_lower for keyword in keywords):
                tags.extend(keywords[:3])  # Add top 3 keywords
        
        # Add French variations
        if tags:
            french_variations = {
                "crypto": ["cryptomonnaie", "monnaie numérique"],
                "business": ["affaires", "entreprise"],
                "tech": ["technologie", "numérique"],
                "money": ["argent", "finances"]
            }
            
            for tag in tags[:]:
                if tag in french_variations:
                    tags.extend(french_variations[tag])
        
        return list(set(tags))  # Remove duplicates
    
    async def _extract_key_points(self, script: str) -> List[str]:
        """Extract key points from script"""
        try:
            # Simple extraction - look for numbered points or important sentences
            lines = script.split('\n')
            key_points = []
            
            for line in lines:
                line = line.strip()
                # Look for numbered points
                if re.match(r'^\d+\.', line) or 'secret' in line.lower() or 'point' in line.lower():
                    key_points.append(line[:100])  # Limit length
                
            # If no structured points found, extract first few sentences
            if not key_points:
                sentences = script.split('. ')
                key_points = sentences[:3]
            
            return key_points[:5]  # Limit to 5 key points
            
        except Exception as e:
            logger.warning(f"⚠️ Key point extraction failed: {str(e)}")
            return ["Points clés du contenu vidéo"]
    
    async def _generate_optimization_notes(self, topic: str, viral_score: float) -> List[str]:
        """Generate optimization recommendations"""
        notes = []
        
        if viral_score < 6.0:
            notes.append("⚠️ Score viral faible - considérez améliorer le titre avec des chiffres ou des mots-clés émotionnels")
            notes.append("💡 Ajoutez plus de tags pertinents et de hashtags tendances")
        elif viral_score < 8.0:
            notes.append("✅ Bon potentiel viral - petites améliorations possibles")
            notes.append("💡 Testez plusieurs variations de thumbnail pour optimiser le CTR")
        else:
            notes.append("🚀 Excellent potentiel viral - contenu optimisé !")
            notes.append("🎯 Prêt pour publication avec fort potentiel de viralité")
        
        # Topic-specific recommendations
        if "crypto" in topic.lower():
            notes.append("💰 Sujet crypto très tendance - publiez quand les marchés sont actifs")
        elif "tech" in topic.lower():
            notes.append("🔧 Sujet tech populaire - ajoutez des références aux dernières innovations")
        
        return notes
    
    async def _call_openai(self, prompt: str, max_tokens: int = 500) -> Optional[str]:
        """Make API call to OpenAI"""
        try:
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    json=data,
                    headers=self.headers
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        return result["choices"][0]["message"]["content"].strip()
                    else:
                        logger.warning(f"⚠️ OpenAI API error: {response.status}")
                        return None
                        
        except Exception as e:
            logger.warning(f"⚠️ OpenAI API call failed: {str(e)}")
            return None


# Convenience function for quick content enhancement
async def enhance_viral_content(
    script: str,
    title: str, 
    topic: str,
    target_audience: str = "young adults"
) -> Dict[str, Any]:
    """
    Quick function to enhance content for virality.
    
    Args:
        script: Video script
        title: Original title
        topic: Video topic
        target_audience: Target audience
        
    Returns:
        Enhanced content dictionary
    """
    enhancer = ContentEnhancerAI()
    return await enhancer.enhance_for_virality(script, title, topic, target_audience)


if __name__ == "__main__":
    # Test content enhancement
    async def test_content_enhancement():
        test_script = """
        Salut tout le monde ! Aujourd'hui, je vais vous révéler les 3 secrets 
        que les millionnaires en crypto ne veulent PAS que vous sachiez.
        
        Premier secret : Ils investissent toujours dans la technologie, pas dans les prix.
        Deuxième secret : Ils diversifient leurs portefeuilles avec des stratégies avancées.
        Troisième secret : Ils utilisent la psychologie du marché à leur avantage.
        """
        
        try:
            enhancer = ContentEnhancerAI()
            
            enhanced = await enhancer.enhance_for_virality(
                script=test_script,
                title="Secrets des millionnaires crypto",
                topic="Cryptocurrency investment strategies",
                target_audience="young investors"
            )
            
            print("✅ Content enhancement test:")
            print(f"Enhanced title: {enhanced['enhanced_title']}")
            print(f"Tags: {enhanced['viral_tags']}")
            print(f"Viral score: {enhanced['viral_score']}/10")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    # asyncio.run(test_content_enhancement())