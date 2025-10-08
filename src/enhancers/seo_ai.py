#!/usr/bin/env python3
"""
SEO AI Module - YouTube SEO Optimization using AI

Optimise automatiquement le titre, la description, les tags et autres éléments SEO
pour maximiser la visibilité et l'engagement des vidéos sur YouTube.
"""

import os
import re
import logging
import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import json

# Configure logging
logger = logging.getLogger(__name__)


@dataclass
class SEOAnalysis:
    """Analyse SEO complète d'une vidéo"""
    title_score: float
    description_score: float
    tags_score: float
    keywords_density: Dict[str, float]
    competition_level: str
    trending_keywords: List[str]
    recommendations: List[str]


@dataclass 
class SEOOptimization:
    """Résultats de l'optimisation SEO"""
    optimized_title: str
    optimized_description: str
    optimized_tags: List[str]
    primary_keywords: List[str]
    secondary_keywords: List[str]
    hashtags: List[str]
    seo_score: float
    improvements: List[str]


class SEOAI:
    """
    Intelligence Artificielle pour l'optimisation SEO YouTube
    
    Utilise des modèles d'IA pour analyser et optimiser:
    - Titres accrocheurs et SEO-friendly
    - Descriptions optimisées avec mots-clés
    - Tags stratégiques pour la découverte
    - Hashtags tendance
    - Analyse de la concurrence
    """
    
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.youtube_api_key = os.getenv('YOUTUBE_API_KEY')
        
        # Mots-clés interdits ou déconseillés
        self.forbidden_keywords = [
            'clickbait', 'fake', 'spam', 'bot', 'hack', 'cheat',
            'illegal', 'piracy', 'crack', 'virus'
        ]
        
        # Templates de titres viraux par catégorie
        self.viral_title_templates = {
            'tech': [
                "Cette {tech} Va Révolutionner {year}",
                "Personne Ne Parle de Cette {tech} Incroyable",
                "{number} Secrets de {tech} Que Personne Ne Connaît",
                "La {tech} Qui Va Remplacer {old_tech}",
                "J'ai Testé {tech} Pendant {time} - Voici Ce Qui S'est Passé"
            ],
            'lifestyle': [
                "Cette Astuce {topic} Va Changer Votre Vie",
                "{number} Habitudes de {topic} Qui Changent Tout",
                "Pourquoi Personne Ne Parle de {topic}",
                "J'ai Fait {action} Pendant {time} - Les Résultats Sont Fous",
                "Le Secret {topic} Que {group} Ne Veulent Pas Que Vous Sachiez"
            ],
            'education': [
                "Tout Ce Qu'on Ne Vous Dit Pas Sur {topic}",
                "{topic} Expliqué en {time} (Très Simple)",
                "La Vérité Sur {topic} Que Personne N'ose Dire",
                "{number} Faits Sur {topic} Qui Vont Vous Choquer",
                "Maîtriser {topic} en {time} - Guide Complet"
            ]
        }
        
        # Mots-clés tendance par secteur (mis à jour régulièrement)
        self.trending_keywords = {
            'tech': ['IA', 'ChatGPT', 'automation', 'crypto', 'blockchain', 'metaverse'],
            'lifestyle': ['productivité', 'minimalisme', 'bien-être', 'développement personnel'],
            'business': ['entrepreneuriat', 'startup', 'investissement', 'side hustle', 'passive income'],
            'education': ['apprentissage', 'formation', 'compétences', 'carrière', 'motivation']
        }

    async def optimize_for_youtube(
        self,
        title: str,
        description: str,
        tags: List[str],
        topic: str,
        target_audience: str = "jeunes adultes",
        language: str = "french"
    ) -> Dict[str, Any]:
        """
        Optimisation SEO complète pour YouTube
        
        Args:
            title: Titre original
            description: Description originale
            tags: Tags originaux
            topic: Sujet principal
            target_audience: Audience cible
            language: Langue du contenu
            
        Returns:
            Dict avec tous les éléments optimisés
        """
        try:
            logger.info("🔍 Analyse SEO en cours...")
            
            # 1. Analyser le contenu existant
            analysis = await self._analyze_seo(title, description, tags, topic)
            
            # 2. Rechercher des mots-clés pertinents
            keywords = await self._research_keywords(topic, target_audience, language)
            
            # 3. Optimiser le titre
            optimized_title = await self._optimize_title(
                title, topic, keywords['primary'], language
            )
            
            # 4. Optimiser la description
            optimized_description = await self._optimize_description(
                description, topic, keywords, language
            )
            
            # 5. Optimiser les tags
            optimized_tags = await self._optimize_tags(
                tags, topic, keywords, language
            )
            
            # 6. Générer des hashtags
            hashtags = await self._generate_hashtags(topic, keywords['primary'], language)
            
            # 7. Calculer le score SEO final
            seo_score = await self._calculate_seo_score(
                optimized_title, optimized_description, optimized_tags
            )
            
            return {
                'optimized_title': optimized_title,
                'optimized_description': optimized_description,
                'optimized_tags': optimized_tags,
                'primary_keywords': keywords['primary'],
                'secondary_keywords': keywords['secondary'],
                'hashtags': hashtags,
                'seo_score': seo_score,
                'analysis': analysis,
                'improvements': self._generate_improvements(analysis, seo_score)
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur optimisation SEO: {str(e)}")
            # Retourner le contenu original en cas d'erreur
            return {
                'optimized_title': title,
                'optimized_description': description,
                'optimized_tags': tags,
                'primary_keywords': [],
                'secondary_keywords': [],
                'hashtags': [],
                'seo_score': 0.5,
                'analysis': None,
                'improvements': ['Optimisation SEO non disponible']
            }

    async def _analyze_seo(
        self,
        title: str,
        description: str,
        tags: List[str],
        topic: str
    ) -> SEOAnalysis:
        """Analyse SEO du contenu existant"""
        
        # Score du titre (longueur, mots-clés, accroche)
        title_score = self._score_title(title, topic)
        
        # Score de la description
        description_score = self._score_description(description, topic)
        
        # Score des tags
        tags_score = self._score_tags(tags, topic)
        
        # Densité des mots-clés
        keywords_density = self._analyze_keywords_density(title + " " + description)
        
        # Niveau de concurrence estimé
        competition_level = self._estimate_competition(topic)
        
        # Mots-clés tendance détectés
        trending_keywords = self._detect_trending_keywords(title + " " + description)
        
        # Recommandations
        recommendations = self._generate_seo_recommendations(
            title_score, description_score, tags_score
        )
        
        return SEOAnalysis(
            title_score=title_score,
            description_score=description_score,
            tags_score=tags_score,
            keywords_density=keywords_density,
            competition_level=competition_level,
            trending_keywords=trending_keywords,
            recommendations=recommendations
        )

    def _score_title(self, title: str, topic: str) -> float:
        """Score le titre selon les critères SEO YouTube"""
        score = 0.0
        max_score = 1.0
        
        # Longueur optimale (40-70 caractères)
        length = len(title)
        if 40 <= length <= 70:
            score += 0.3
        elif 30 <= length < 40 or 70 < length <= 80:
            score += 0.2
        elif length > 100:
            score += 0.05
        else:
            score += 0.1
        
        # Présence du mot-clé principal
        if topic.lower() in title.lower():
            score += 0.25
        
        # Mots déclencheurs d'émotion
        emotional_triggers = [
            'incroyable', 'secret', 'choquant', 'révolutionnaire',
            'personne', 'jamais', 'enfin', 'vraiment', 'absolument'
        ]
        if any(trigger in title.lower() for trigger in emotional_triggers):
            score += 0.2
        
        # Chiffres (performent bien)
        if any(char.isdigit() for char in title):
            score += 0.15
        
        # Éviter les mots interdits
        if any(forbidden in title.lower() for forbidden in self.forbidden_keywords):
            score -= 0.2
        
        # Questions (engagement)
        if '?' in title:
            score += 0.1
        
        return min(score, max_score)

    def _score_description(self, description: str, topic: str) -> float:
        """Score la description selon les critères SEO"""
        score = 0.0
        
        # Longueur optimale (125-200 mots)
        word_count = len(description.split())
        if 125 <= word_count <= 200:
            score += 0.3
        elif 100 <= word_count < 125 or 200 < word_count <= 300:
            score += 0.2
        else:
            score += 0.1
        
        # Mot-clé principal dans les 125 premiers caractères
        if topic.lower() in description[:125].lower():
            score += 0.25
        
        # Appel à l'action
        cta_words = ['abonne', 'like', 'partage', 'commente', 'clique']
        if any(cta in description.lower() for cta in cta_words):
            score += 0.2
        
        # Liens/références
        if 'http' in description or '@' in description:
            score += 0.1
        
        # Timestamps
        if re.search(r'\d{1,2}:\d{2}', description):
            score += 0.15
        
        return min(score, 1.0)

    def _score_tags(self, tags: List[str], topic: str) -> float:
        """Score les tags selon les critères SEO"""
        if not tags:
            return 0.0
        
        score = 0.0
        
        # Nombre optimal de tags (10-15)
        tag_count = len(tags)
        if 10 <= tag_count <= 15:
            score += 0.4
        elif 5 <= tag_count < 10:
            score += 0.3
        elif tag_count > 15:
            score += 0.2
        else:
            score += 0.1
        
        # Mot-clé principal présent
        if any(topic.lower() in tag.lower() for tag in tags):
            score += 0.3
        
        # Variété des tags (pas de répétition)
        unique_ratio = len(set(tags)) / len(tags) if tags else 0
        score += unique_ratio * 0.3
        
        return min(score, 1.0)

    async def _research_keywords(
        self,
        topic: str,
        target_audience: str,
        language: str
    ) -> Dict[str, List[str]]:
        """Recherche de mots-clés pertinents"""
        
        # Simulation de recherche de mots-clés (dans un vrai cas, utiliser des APIs)
        primary_keywords = []
        secondary_keywords = []
        
        # Mots-clés basés sur le sujet
        topic_words = topic.lower().split()
        primary_keywords.extend(topic_words)
        
        # Mots-clés d'audience
        if 'jeune' in target_audience.lower():
            secondary_keywords.extend(['tuto', 'astuce', 'conseil', 'guide'])
        
        # Mots-clés de langue
        if language == 'french':
            secondary_keywords.extend([
                'français', 'france', 'francophone', 'fr'
            ])
        
        # Mots-clés tendance par catégorie
        category = self._detect_category(topic)
        if category in self.trending_keywords:
            secondary_keywords.extend(self.trending_keywords[category])
        
        return {
            'primary': primary_keywords[:5],
            'secondary': secondary_keywords[:10]
        }

    async def _optimize_title(
        self,
        original_title: str,
        topic: str,
        primary_keywords: List[str],
        language: str
    ) -> str:
        """Optimise le titre pour YouTube SEO"""
        
        # Détecter la catégorie pour choisir un template
        category = self._detect_category(topic)
        
        # Si le titre original est déjà bon, l'améliorer légèrement
        if self._score_title(original_title, topic) > 0.7:
            return self._enhance_existing_title(original_title, primary_keywords)
        
        # Sinon, créer un nouveau titre viral
        if category in self.viral_title_templates:
            templates = self.viral_title_templates[category]
            # Choisir un template aléatoirement et le personnaliser
            import random
            template = random.choice(templates)
            
            # Remplacer les placeholders
            optimized_title = template.replace('{topic}', topic.title())
            optimized_title = optimized_title.replace('{year}', '2024')
            optimized_title = optimized_title.replace('{number}', str(random.choice([3, 5, 7, 10])))
            optimized_title = optimized_title.replace('{time}', random.choice(['30 Jours', '1 Semaine', '3 Mois']))
            
            # S'assurer que c'est dans la bonne longueur
            if len(optimized_title) > 70:
                optimized_title = optimized_title[:67] + "..."
                
            return optimized_title
        
        # Fallback: améliorer le titre existant
        return self._enhance_existing_title(original_title, primary_keywords)

    def _enhance_existing_title(self, title: str, keywords: List[str]) -> str:
        """Améliore un titre existant"""
        enhanced = title
        
        # Ajouter des mots déclencheurs si pas présents
        emotional_words = ['Incroyable', 'Secret', 'Enfin', 'Vraiment']
        if not any(word.lower() in title.lower() for word in emotional_words):
            enhanced = f"{emotional_words[0]} {enhanced}"
        
        # Ajouter un chiffre si pas présent
        if not any(char.isdigit() for char in title):
            enhanced = f"5 {enhanced}"
        
        # Limiter la longueur
        if len(enhanced) > 70:
            enhanced = enhanced[:67] + "..."
        
        return enhanced

    async def _optimize_description(
        self,
        original_description: str,
        topic: str,
        keywords: Dict[str, List[str]],
        language: str
    ) -> str:
        """Optimise la description pour YouTube SEO"""
        
        # Structure optimisée pour YouTube
        optimized_parts = []
        
        # Hook initial (importantes premières lignes)
        hook = f"Dans cette vidéo sur {topic}, vous allez découvrir:"
        optimized_parts.append(hook)
        
        # Points clés avec mots-clés
        key_points = [
            f"✅ Tout ce qu'il faut savoir sur {topic}",
            f"✅ Les meilleures {keywords['primary'][0] if keywords['primary'] else 'techniques'}",
            f"✅ Des conseils pratiques et faciles à appliquer",
        ]
        optimized_parts.extend(key_points)
        
        # Appel à l'action
        cta = "\n🔔 N'oubliez pas de VOUS ABONNER et d'activer les notifications !"
        optimized_parts.append(cta)
        
        # Timestamps (si vidéo > 2 min)
        timestamps = "\n⏰ CHAPITRES:\n0:00 Introduction\n1:00 Explication principale\n3:00 Conseils pratiques\n4:30 Conclusion"
        optimized_parts.append(timestamps)
        
        # Hashtags
        hashtags = " ".join([f"#{kw.replace(' ', '')}" for kw in keywords['primary'][:3]])
        optimized_parts.append(f"\n{hashtags}")
        
        # Description originale si elle contient du contenu utile
        if len(original_description) > 50:
            optimized_parts.append(f"\n{original_description}")
        
        return "\n".join(optimized_parts)

    async def _optimize_tags(
        self,
        original_tags: List[str],
        topic: str,
        keywords: Dict[str, List[str]],
        language: str
    ) -> List[str]:
        """Optimise les tags pour YouTube SEO"""
        
        optimized_tags = []
        
        # Tag principal (le sujet exact)
        optimized_tags.append(topic.lower())
        
        # Mots-clés primaires
        optimized_tags.extend([kw.lower() for kw in keywords['primary']])
        
        # Mots-clés secondaires
        optimized_tags.extend([kw.lower() for kw in keywords['secondary'][:5]])
        
        # Tags de langue
        if language == 'french':
            optimized_tags.extend(['français', 'france', 'francophone'])
        
        # Tags génériques populaires
        generic_tags = ['tuto', 'guide', 'conseil', 'astuce', 'facile']
        optimized_tags.extend(generic_tags)
        
        # Garder les bons tags originaux
        for tag in original_tags:
            if (len(tag) > 2 and 
                tag.lower() not in optimized_tags and 
                tag.lower() not in self.forbidden_keywords):
                optimized_tags.append(tag.lower())
        
        # Limiter à 15 tags et enlever les doublons
        unique_tags = list(dict.fromkeys(optimized_tags))
        return unique_tags[:15]

    async def _generate_hashtags(
        self,
        topic: str,
        primary_keywords: List[str],
        language: str
    ) -> List[str]:
        """Génère des hashtags optimisés"""
        
        hashtags = []
        
        # Hashtag principal
        main_hashtag = topic.replace(' ', '').replace('-', '')
        hashtags.append(f"#{main_hashtag}")
        
        # Hashtags des mots-clés
        for keyword in primary_keywords[:3]:
            hashtag = keyword.replace(' ', '').replace('-', '')
            hashtags.append(f"#{hashtag}")
        
        # Hashtags populaires français
        if language == 'french':
            popular_french = ['#TutoFR', '#ConseilsFR', '#France', '#Français']
            hashtags.extend(popular_french[:2])
        
        return hashtags[:5]

    async def _calculate_seo_score(
        self,
        title: str,
        description: str,
        tags: List[str]
    ) -> float:
        """Calcule un score SEO global"""
        
        title_score = self._score_title(title, "")
        desc_score = self._score_description(description, "")
        tags_score = self._score_tags(tags, "")
        
        # Moyenne pondérée
        weighted_score = (title_score * 0.4 + desc_score * 0.35 + tags_score * 0.25)
        
        return round(weighted_score * 100, 1)  # Score sur 100

    def _detect_category(self, topic: str) -> str:
        """Détecte la catégorie du sujet"""
        topic_lower = topic.lower()
        
        tech_keywords = ['ia', 'intelligence artificielle', 'tech', 'technologie', 'app', 'logiciel']
        lifestyle_keywords = ['vie', 'quotidien', 'habitude', 'bien-être', 'santé']
        education_keywords = ['apprendre', 'formation', 'cours', 'tuto', 'guide']
        
        if any(kw in topic_lower for kw in tech_keywords):
            return 'tech'
        elif any(kw in topic_lower for kw in lifestyle_keywords):
            return 'lifestyle'
        elif any(kw in topic_lower for kw in education_keywords):
            return 'education'
        else:
            return 'general'

    def _analyze_keywords_density(self, text: str) -> Dict[str, float]:
        """Analyse la densité des mots-clés"""
        words = text.lower().split()
        word_count = {}
        total_words = len(words)
        
        for word in words:
            if len(word) > 3:  # Ignorer les mots trop courts
                word_count[word] = word_count.get(word, 0) + 1
        
        # Calculer la densité (fréquence / total)
        density = {word: count/total_words for word, count in word_count.items()}
        
        # Retourner les 10 mots les plus fréquents
        return dict(sorted(density.items(), key=lambda x: x[1], reverse=True)[:10])

    def _estimate_competition(self, topic: str) -> str:
        """Estime le niveau de concurrence"""
        # Simulation basique (dans un vrai cas, analyser YouTube Search)
        competitive_topics = ['crypto', 'investissement', 'argent', 'business']
        
        if any(ct in topic.lower() for ct in competitive_topics):
            return 'élevée'
        elif len(topic.split()) <= 2:
            return 'moyenne'
        else:
            return 'faible'

    def _detect_trending_keywords(self, text: str) -> List[str]:
        """Détecte les mots-clés tendance dans le texte"""
        all_trending = []
        for category_trends in self.trending_keywords.values():
            all_trending.extend(category_trends)
        
        detected = [kw for kw in all_trending if kw.lower() in text.lower()]
        return detected

    def _generate_seo_recommendations(
        self,
        title_score: float,
        description_score: float,
        tags_score: float
    ) -> List[str]:
        """Génère des recommandations d'amélioration SEO"""
        
        recommendations = []
        
        if title_score < 0.5:
            recommendations.append("Améliorer le titre: ajouter des mots émotionnels et des chiffres")
        
        if description_score < 0.5:
            recommendations.append("Optimiser la description: ajouter des mots-clés et un appel à l'action")
        
        if tags_score < 0.5:
            recommendations.append("Améliorer les tags: utiliser 10-15 tags pertinents avec mots-clés")
        
        recommendations.extend([
            "Utiliser des hashtags populaires dans la description",
            "Ajouter des timestamps pour améliorer l'engagement",
            "Inclure un appel à l'action clair (abonnement, like)"
        ])
        
        return recommendations

    def _generate_improvements(self, analysis: SEOAnalysis, seo_score: float) -> List[str]:
        """Génère une liste d'améliorations basée sur l'analyse"""
        
        improvements = []
        
        if seo_score < 50:
            improvements.append("Score SEO faible - Optimisation majeure nécessaire")
        elif seo_score < 75:
            improvements.append("Score SEO moyen - Quelques améliorations possibles")
        else:
            improvements.append("Excellent score SEO - Contenu bien optimisé")
        
        if analysis and analysis.competition_level == 'élevée':
            improvements.append("Concurrence élevée détectée - Considérer des mots-clés de niche")
        
        return improvements


# Fonction utilitaire pour tester le module
async def test_seo_optimization():
    """Test du module SEO AI"""
    seo_ai = SEOAI()
    
    test_data = {
        'title': 'Ma vidéo sur la technologie',
        'description': 'Une vidéo intéressante sur la technologie moderne.',
        'tags': ['tech', 'vidéo'],
        'topic': 'Intelligence Artificielle'
    }
    
    result = await seo_ai.optimize_for_youtube(**test_data)
    
    print("🔍 RÉSULTATS D'OPTIMISATION SEO:")
    print(f"Titre optimisé: {result['optimized_title']}")
    print(f"Score SEO: {result['seo_score']}/100")
    print(f"Hashtags: {', '.join(result['hashtags'])}")


if __name__ == "__main__":
    asyncio.run(test_seo_optimization())