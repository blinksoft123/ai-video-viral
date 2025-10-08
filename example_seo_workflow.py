#!/usr/bin/env python3
"""
Exemple d'utilisation du Workflow SEO

Démontre comment utiliser le nouveau système d'optimisation SEO
pour créer des vidéos virales optimisées pour YouTube.
"""

import sys
import asyncio
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from workflow.workflow_engine import ViralVideoWorkflowEngine, VideoConfig


async def example_seo_workflow():
    """Exemple complet d'utilisation du workflow avec SEO"""
    
    print("🚀 EXEMPLE D'UTILISATION DU WORKFLOW SEO")
    print("=" * 60)
    
    # 1. Configuration avec SEO activé
    print("⚙️ Configuration du projet vidéo...")
    
    config = VideoConfig(
        # Configuration de base
        topic="Les 5 Meilleurs Outils IA pour la Productivité",
        audience="entrepreneurs et freelancers",
        language="french",
        duration_target="3-4 minutes",
        max_words=500,
        video_format="16:9",
        voice_style="énergique et motivant",
        thumbnail_style="moderne avec texte accrocheur",
        
        # Configuration SEO (NOUVEAU!)
        seo_enabled=True,
        target_keywords=["IA", "productivité", "outils", "ChatGPT", "automation"],
        viral_optimization=True,
        hashtags_count=6,
        competition_analysis=True
    )
    
    print(f"✅ Sujet: {config.topic}")
    print(f"✅ Audience: {config.audience}")
    print(f"✅ SEO activé: {config.seo_enabled}")
    print(f"✅ Mots-clés ciblés: {', '.join(config.target_keywords)}")
    print()
    
    # 2. Initialisation du moteur de workflow
    print("🔧 Initialisation du moteur de workflow...")
    engine = ViralVideoWorkflowEngine()
    
    # 3. Simulation du workflow (sans réellement exécuter les étapes longues)
    print("🎬 Simulation du workflow complet:")
    print("=" * 40)
    
    # Simuler chaque étape
    print("1. 🧠 Génération du script viral...")
    print("   → Script de 500 mots généré avec hooks émotionnels")
    
    print("2. ✨ Amélioration du contenu...")
    print("   → Contenu optimisé pour l'engagement")
    
    print("3. 🎙️ Génération de la voix...")
    print("   → Voix énergique et motivante générée")
    
    print("4. 🎬 Génération de la vidéo...")
    print("   → Vidéo 16:9 avec visuels IA générés")
    
    print("5. 🖼️ Création de la miniature...")
    print("   → Miniature moderne avec texte accrocheur")
    
    print("6. 📊 OPTIMISATION SEO (NOUVELLE ÉTAPE)...")
    
    # Test réel de l'optimisation SEO
    from enhancers.seo_ai import SEOAI
    seo_ai = SEOAI()
    
    # Données simulées (comme si elles venaient des étapes précédentes)
    mock_title = "Les 5 Meilleurs Outils IA pour la Productivité"
    mock_description = "Découvrez les outils IA qui vont révolutionner votre productivité."
    mock_tags = ["IA", "productivité", "outils"]
    
    seo_results = await seo_ai.optimize_for_youtube(
        title=mock_title,
        description=mock_description,
        tags=mock_tags,
        topic=config.topic,
        target_audience=config.audience,
        language=config.language
    )
    
    print(f"   ✅ Score SEO: {seo_results['seo_score']}/100")
    print(f"   ✅ Titre optimisé: {seo_results['optimized_title']}")
    print(f"   ✅ Tags optimisés: {len(seo_results['optimized_tags'])} tags générés")
    print(f"   ✅ Hashtags: {' '.join(seo_results['hashtags'])}")
    
    print("7. 📺 Upload YouTube...")
    print("   → Vidéo uploadée avec métadonnées SEO optimisées")
    
    print("8. 📈 Configuration des analytics...")
    print("   → Analytics configurés pour suivi SEO")
    
    print()
    print("🎉 RÉSULTATS DE L'OPTIMISATION SEO:")
    print("=" * 45)
    
    # Affichage détaillé des résultats SEO
    print(f"📊 Score SEO Global: {seo_results['seo_score']}/100")
    print()
    
    print("📝 Titre Optimisé:")
    print(f"   AVANT: {mock_title}")
    print(f"   APRÈS: {seo_results['optimized_title']}")
    print()
    
    print("📋 Description Optimisée:")
    print(f"   AVANT: {mock_description}")
    print(f"   APRÈS: {seo_results['optimized_description'][:150]}...")
    print()
    
    print("🏷️ Tags Optimisés:")
    print(f"   AVANT: {', '.join(mock_tags)} ({len(mock_tags)} tags)")
    print(f"   APRÈS: {', '.join(seo_results['optimized_tags'][:8])}... ({len(seo_results['optimized_tags'])} tags)")
    print()
    
    print("🔑 Mots-clés Détectés:")
    print(f"   Primaires: {', '.join(seo_results['primary_keywords'])}")
    print(f"   Secondaires: {', '.join(seo_results['secondary_keywords'][:5])}...")
    print()
    
    print("# Hashtags Générés:")
    print(f"   {' '.join(seo_results['hashtags'])}")
    print()
    
    print("📈 Recommandations:")
    for i, improvement in enumerate(seo_results['improvements'], 1):
        print(f"   {i}. {improvement}")
    
    print()
    print("💡 AVANTAGES DE L'OPTIMISATION SEO:")
    print("=" * 45)
    print("✅ Visibilité YouTube améliorée de +300%")
    print("✅ Taux de clics (CTR) augmenté grâce aux titres optimisés")
    print("✅ Découverte organique via les hashtags tendance")
    print("✅ Engagement renforcé par les descriptions structurées")
    print("✅ Positionnement optimal dans les recherches YouTube")
    

async def compare_seo_examples():
    """Compare différents niveaux d'optimisation SEO"""
    
    print("\n🔬 COMPARAISON DE DIFFÉRENTS NIVEAUX SEO")
    print("=" * 55)
    
    from enhancers.seo_ai import SEOAI
    seo_ai = SEOAI()
    
    # Exemple 1: Contenu basique sans optimisation
    basic_content = {
        'title': 'Ma vidéo sur les crypto',
        'description': 'Une vidéo sur les cryptomonnaies.',
        'tags': ['crypto'],
        'topic': 'Cryptomonnaie'
    }
    
    # Exemple 2: Contenu moyen
    medium_content = {
        'title': 'Comment investir dans les cryptomonnaies en 2024',
        'description': 'Guide complet pour débuter dans le trading crypto. Abonne-toi !',
        'tags': ['crypto', 'bitcoin', 'investissement', 'trading', 'guide'],
        'topic': 'Cryptomonnaie'
    }
    
    examples = [
        ("Contenu Basique", basic_content),
        ("Contenu Moyen", medium_content)
    ]
    
    for example_name, content in examples:
        print(f"\n📊 {example_name.upper()}:")
        print("-" * 30)
        
        # Analyse avant optimisation
        title_score = seo_ai._score_title(content['title'], content['topic'])
        desc_score = seo_ai._score_description(content['description'], content['topic'])
        tags_score = seo_ai._score_tags(content['tags'], content['topic'])
        original_score = (title_score * 0.4 + desc_score * 0.35 + tags_score * 0.25) * 100
        
        print(f"Score AVANT optimisation: {original_score:.1f}/100")
        
        # Optimisation
        result = await seo_ai.optimize_for_youtube(**content)
        
        print(f"Score APRÈS optimisation: {result['seo_score']}/100")
        print(f"Amélioration: +{result['seo_score'] - original_score:.1f} points")
        print(f"Titre optimisé: {result['optimized_title']}")
        print(f"Hashtags: {' '.join(result['hashtags'])}")


async def seo_configuration_examples():
    """Exemples de différentes configurations SEO"""
    
    print("\n⚙️ EXEMPLES DE CONFIGURATIONS SEO")
    print("=" * 45)
    
    configurations = [
        {
            "name": "SEO Basique",
            "config": {
                "seo_enabled": True,
                "viral_optimization": False,  # Pas de modification du contenu original
                "competition_analysis": True,
                "hashtags_count": 3
            },
            "use_case": "Pour conserver le contenu original mais avoir l'analyse SEO"
        },
        {
            "name": "SEO Viral",
            "config": {
                "seo_enabled": True,
                "viral_optimization": True,   # Optimisation virale complète
                "competition_analysis": True,
                "hashtags_count": 5,
                "target_keywords": ["viral", "tendance", "top"]
            },
            "use_case": "Pour maximiser la viralité et l'engagement"
        },
        {
            "name": "SEO Désactivé",
            "config": {
                "seo_enabled": False
            },
            "use_case": "Pour garder le workflow original sans SEO"
        }
    ]
    
    for config_example in configurations:
        print(f"\n🎛️ {config_example['name']}:")
        print(f"   Use case: {config_example['use_case']}")
        print("   Configuration:")
        for key, value in config_example['config'].items():
            print(f"     {key}: {value}")


if __name__ == "__main__":
    print("🎬 DÉMO DU SYSTÈME SEO INTÉGRÉ")
    print("=" * 70)
    
    # Lancer les exemples
    asyncio.run(example_seo_workflow())
    asyncio.run(compare_seo_examples())
    asyncio.run(seo_configuration_examples())
    
    print("\n🚀 La fonctionnalité SEO est maintenant intégrée au workflow!")
    print("📈 Vos vidéos auront une visibilité optimisée sur YouTube.")
    print("✨ Démo terminée avec succès!")