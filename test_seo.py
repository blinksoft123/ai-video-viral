#!/usr/bin/env python3
"""
Test du Module SEO AI

Script pour tester l'optimisation SEO des vidéos virales
"""

import sys
import asyncio
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from enhancers.seo_ai import SEOAI


async def test_seo_module():
    """Test complet du module SEO AI"""
    
    print("🧪 TEST DU MODULE SEO AI")
    print("=" * 50)
    
    # Initialiser le module SEO
    seo_ai = SEOAI()
    
    # Données de test
    test_data = {
        'title': 'Comment utiliser ChatGPT efficacement',
        'description': 'Une vidéo sur l\'utilisation de ChatGPT.',
        'tags': ['chatgpt', 'ai'],
        'topic': 'Intelligence Artificielle',
        'target_audience': 'jeunes entrepreneurs',
        'language': 'french'
    }
    
    print(f"📝 Titre original: {test_data['title']}")
    print(f"📋 Description originale: {test_data['description']}")
    print(f"🏷️ Tags originaux: {test_data['tags']}")
    print(f"🎯 Sujet: {test_data['topic']}")
    print()
    
    try:
        # Lancer l'optimisation SEO
        print("🔍 Lancement de l'analyse SEO...")
        results = await seo_ai.optimize_for_youtube(**test_data)
        
        # Afficher les résultats
        print("✅ RÉSULTATS DE L'OPTIMISATION SEO:")
        print("-" * 40)
        
        print(f"📊 Score SEO: {results['seo_score']}/100")
        print()
        
        print(f"📝 Titre optimisé:")
        print(f"   {results['optimized_title']}")
        print()
        
        print(f"📋 Description optimisée:")
        print(f"   {results['optimized_description'][:200]}...")
        print()
        
        print(f"🏷️ Tags optimisés:")
        print(f"   {', '.join(results['optimized_tags'][:10])}")
        print()
        
        print(f"🔑 Mots-clés primaires:")
        print(f"   {', '.join(results['primary_keywords'])}")
        print()
        
        print(f"🔗 Mots-clés secondaires:")
        print(f"   {', '.join(results['secondary_keywords'])}")
        print()
        
        print(f"# Hashtags:")
        print(f"   {' '.join(results['hashtags'])}")
        print()
        
        print("📈 Améliorations suggérées:")
        for improvement in results['improvements']:
            print(f"   • {improvement}")
        print()
        
        # Test avec différents sujets
        print("🧪 TEST AVEC DIFFÉRENTS SUJETS:")
        print("-" * 40)
        
        test_topics = [
            {
                'title': 'Crypto trading pour débutants',
                'topic': 'Cryptomonnaie',
                'description': 'Guide trading crypto'
            },
            {
                'title': 'Recette healthy facile',
                'topic': 'Cuisine santé',
                'description': 'Recettes saines et rapides'
            },
            {
                'title': 'Apprendre Python rapidement',
                'topic': 'Programmation',
                'description': 'Tutoriel Python pour débutants'
            }
        ]
        
        for test_topic in test_topics:
            print(f"\n🎯 Test: {test_topic['topic']}")
            topic_results = await seo_ai.optimize_for_youtube(
                title=test_topic['title'],
                description=test_topic['description'],
                tags=[],
                topic=test_topic['topic']
            )
            
            print(f"   Score SEO: {topic_results['seo_score']}/100")
            print(f"   Titre optimisé: {topic_results['optimized_title']}")
            print(f"   Hashtags: {' '.join(topic_results['hashtags'])}")
        
        print("\n🎉 Tous les tests SEO ont réussi!")
        
    except Exception as e:
        print(f"❌ Erreur lors du test SEO: {str(e)}")
        import traceback
        traceback.print_exc()


async def test_seo_scoring():
    """Test des fonctions de scoring SEO"""
    
    print("\n🧪 TEST DES FONCTIONS DE SCORING")
    print("=" * 50)
    
    seo_ai = SEOAI()
    
    # Test des titres
    test_titles = [
        ("Ma vidéo", "tech"),
        ("5 Secrets d'IA Que Personne Ne Connaît - Révolutionnaire 2024", "Intelligence Artificielle"),
        ("Comment Gagner de l'Argent avec l'IA en 30 Jours", "Intelligence Artificielle"),
        ("Tutorial", "programming"),
        ("Cette Astuce IA Va Changer Votre Vie", "Intelligence Artificielle")
    ]
    
    print("📝 SCORES DES TITRES:")
    for title, topic in test_titles:
        score = seo_ai._score_title(title, topic)
        print(f"   '{title}' → {score:.2f}/1.0")
    
    # Test des descriptions
    print("\n📋 SCORES DES DESCRIPTIONS:")
    test_descriptions = [
        ("Courte description", "tech"),
        ("Dans cette vidéo sur l'Intelligence Artificielle, vous allez découvrir les meilleures techniques pour utiliser ChatGPT efficacement. N'oubliez pas de vous ABONNER ! 0:00 Introduction 1:30 Techniques avancées 3:00 Exemples pratiques", "Intelligence Artificielle"),
        ("Description très courte", "topic")
    ]
    
    for desc, topic in test_descriptions:
        score = seo_ai._score_description(desc, topic)
        print(f"   {len(desc)} caractères → {score:.2f}/1.0")
    
    # Test des tags
    print("\n🏷️ SCORES DES TAGS:")
    test_tags_sets = [
        ([], "topic"),
        (["tech", "ai", "tutorial"], "Intelligence Artificielle"),
        (["ai", "chatgpt", "tutorial", "guide", "tech", "artificial intelligence", "machine learning", "python", "coding", "programming", "automation", "future"], "Intelligence Artificielle"),
        (["très", "peu", "tags"], "topic")
    ]
    
    for tags, topic in test_tags_sets:
        score = seo_ai._score_tags(tags, topic)
        print(f"   {len(tags)} tags → {score:.2f}/1.0")


if __name__ == "__main__":
    print("🚀 DÉMARRAGE DES TESTS SEO")
    print("=" * 60)
    
    asyncio.run(test_seo_module())
    asyncio.run(test_seo_scoring())
    
    print("\n✨ Tests terminés!")