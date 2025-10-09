#!/usr/bin/env python3
"""
Démonstration Interactive SEO - Viral AI Video Automation

Démonstration complète des fonctionnalités SEO avec interface utilisateur
pour voir l'optimisation en temps réel.
"""

import sys
import asyncio
from pathlib import Path
import json

# Ajouter src au path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from enhancers.seo_ai import SEOAI


class SEODemo:
    """Classe de démonstration SEO interactive"""
    
    def __init__(self):
        self.seo_ai = SEOAI()
        self.examples = [
            {
                'name': 'YouTubeur Tech Français',
                'data': {
                    'title': 'Comment installer Linux',
                    'description': 'Un tutoriel sur Linux.',
                    'tags': ['linux', 'tech'],
                    'topic': 'Installation Linux Ubuntu',
                    'target_audience': 'débutants en informatique',
                    'language': 'french'
                }
            },
            {
                'name': 'Créateur Business',
                'data': {
                    'title': 'Gagner de l\'argent sur internet',
                    'description': 'Des conseils pour l\'entrepreneuriat.',
                    'tags': ['business', 'argent'],
                    'topic': 'Entrepreneuriat Digital',
                    'target_audience': 'jeunes entrepreneurs',
                    'language': 'french'
                }
            },
            {
                'name': 'Influenceur Lifestyle',
                'data': {
                    'title': 'Ma routine matinale',
                    'description': 'Comment je commence mes journées.',
                    'tags': ['lifestyle', 'routine'],
                    'topic': 'Routine Matinale Productive',
                    'target_audience': 'jeunes actifs',
                    'language': 'french'
                }
            },
            {
                'name': 'Chaîne Éducative',
                'data': {
                    'title': 'Les bases de la physique quantique',
                    'description': 'Explication simple de la physique quantique.',
                    'tags': ['science', 'physique'],
                    'topic': 'Physique Quantique',
                    'target_audience': 'étudiants et curieux',
                    'language': 'french'
                }
            }
        ]
    
    def print_header(self):
        """Affiche l'en-tête de la démo"""
        print("🚀 DÉMONSTRATION INTERACTIVE SEO")
        print("=" * 60)
        print("💡 Découvrez comment l'IA optimise automatiquement vos vidéos YouTube")
        print("📈 Augmentez votre visibilité avec des titres, descriptions et tags optimisés")
        print()

    def print_separator(self, title=""):
        """Affiche un séparateur avec titre optionnel"""
        if title:
            print(f"\n🔸 {title}")
            print("-" * 50)
        else:
            print("\n" + "=" * 60)

    async def demo_seo_analysis(self, example_data, example_name):
        """Démontre l'analyse SEO pour un exemple"""
        
        self.print_separator(f"EXEMPLE: {example_name}")
        
        print("📝 CONTENU ORIGINAL:")
        print(f"   Titre: {example_data['title']}")
        print(f"   Description: {example_data['description']}")
        print(f"   Tags: {', '.join(example_data['tags'])}")
        print(f"   Sujet: {example_data['topic']}")
        print(f"   Audience: {example_data['target_audience']}")
        print()
        
        # Calculer scores originaux
        original_title_score = self.seo_ai._score_title(example_data['title'], example_data['topic'])
        original_desc_score = self.seo_ai._score_description(example_data['description'], example_data['topic'])
        original_tags_score = self.seo_ai._score_tags(example_data['tags'], example_data['topic'])
        original_total = (original_title_score * 0.4 + original_desc_score * 0.35 + original_tags_score * 0.25) * 100
        
        print("📊 SCORES SEO ORIGINAUX:")
        print(f"   • Titre: {original_title_score:.2f}/1.0 ({original_title_score*100:.0f}%)")
        print(f"   • Description: {original_desc_score:.2f}/1.0 ({original_desc_score*100:.0f}%)")
        print(f"   • Tags: {original_tags_score:.2f}/1.0 ({original_tags_score*100:.0f}%)")
        print(f"   ➤ SCORE GLOBAL: {original_total:.1f}/100")
        print()
        
        print("🔄 OPTIMISATION EN COURS...")
        
        # Optimisation SEO
        try:
            seo_results = await self.seo_ai.optimize_for_youtube(**example_data)
            
            print("✅ OPTIMISATION TERMINÉE!")
            print()
            
            # Afficher les résultats optimisés
            print("🎯 CONTENU OPTIMISÉ:")
            print(f"   Titre: {seo_results['optimized_title']}")
            print(f"   Score: {seo_results['seo_score']}/100 (+{seo_results['seo_score'] - original_total:.1f} points)")
            print()
            
            print("📋 Description optimisée:")
            desc_preview = seo_results['optimized_description']
            if len(desc_preview) > 200:
                desc_preview = desc_preview[:200] + "..."
            print(f"   {desc_preview}")
            print()
            
            print("🏷️ Tags optimisés:")
            print(f"   {', '.join(seo_results['optimized_tags'][:10])}...")
            print(f"   Total: {len(seo_results['optimized_tags'])} tags (+{len(seo_results['optimized_tags']) - len(example_data['tags'])})")
            print()
            
            print("🔑 Mots-clés détectés:")
            print(f"   Primaires: {', '.join(seo_results['primary_keywords'])}")
            print(f"   Secondaires: {', '.join(seo_results['secondary_keywords'][:5])}...")
            print()
            
            print("# Hashtags générés:")
            print(f"   {' '.join(seo_results['hashtags'])}")
            print()
            
            if seo_results.get('improvements'):
                print("📈 Recommandations:")
                for i, improvement in enumerate(seo_results['improvements'], 1):
                    print(f"   {i}. {improvement}")
            
            return seo_results
            
        except Exception as e:
            print(f"❌ Erreur lors de l'optimisation: {str(e)}")
            return None

    async def demo_comparison(self):
        """Démontre la comparaison avant/après"""
        
        self.print_separator("COMPARAISON AVANT/APRÈS")
        
        print("🔬 Analysons l'impact de l'optimisation SEO sur différents types de contenu:")
        print()
        
        results = []
        
        for example in self.examples:
            result = await self.demo_seo_analysis(example['data'], example['name'])
            if result:
                results.append({
                    'name': example['name'],
                    'original_title': example['data']['title'],
                    'optimized_title': result['optimized_title'],
                    'score_improvement': result['seo_score'] - (
                        (self.seo_ai._score_title(example['data']['title'], example['data']['topic']) * 0.4 +
                         self.seo_ai._score_description(example['data']['description'], example['data']['topic']) * 0.35 +
                         self.seo_ai._score_tags(example['data']['tags'], example['data']['topic']) * 0.25) * 100
                    ),
                    'seo_score': result['seo_score']
                })
            
            # Pause pour la lisibilité
            await asyncio.sleep(1)
        
        return results

    def demo_seo_features(self):
        """Démontre les fonctionnalités SEO spécifiques"""
        
        self.print_separator("FONCTIONNALITÉS SEO AVANCÉES")
        
        print("🧠 L'IA SEO analyse et optimise:")
        print()
        
        print("1. 📝 TITRES VIRAUX:")
        print("   • Détection de catégorie (tech, lifestyle, business)")
        print("   • Application de templates éprouvés")
        print("   • Intégration de déclencheurs émotionnels")
        print("   • Optimisation de la longueur (40-70 caractères)")
        print("   • Inclusion de chiffres et questions")
        print()
        
        print("2. 📋 DESCRIPTIONS STRUCTURÉES:")
        print("   • Hook dans les 125 premiers caractères")
        print("   • Points clés avec bullets")
        print("   • Appels à l'action optimisés")
        print("   • Timestamps pour l'engagement")
        print("   • Intégration de hashtags")
        print()
        
        print("3. 🏷️ TAGS STRATÉGIQUES:")
        print("   • 10-15 tags optimaux")
        print("   • Mix mots-clés primaires/secondaires")
        print("   • Tags spécifiques au français")
        print("   • Évitement de mots interdits")
        print("   • Variété pour maximiser la découverte")
        print()
        
        print("4. 🔍 ANALYSE CONCURRENTIELLE:")
        print("   • Détection du niveau de concurrence")
        print("   • Suggestions de niches")
        print("   • Mots-clés tendance par secteur")
        print("   • Optimisation pour le marché français")
        print()
        
        print("5. 📊 SCORING INTELLIGENT:")
        print("   • Score global 0-100")
        print("   • Détail par composant")
        print("   • Recommandations personnalisées")
        print("   • Suivi des améliorations")

    def demo_templates_viraux(self):
        """Démontre les templates de titres viraux"""
        
        self.print_separator("TEMPLATES DE TITRES VIRAUX")
        
        print("🔥 L'IA utilise des templates éprouvés par catégorie:")
        print()
        
        categories = {
            'Technologie': [
                "Cette {tech} Va Révolutionner 2024",
                "Personne Ne Parle de Cette {tech} Incroyable",
                "{number} Secrets de {tech} Que Personne Ne Connaît",
                "J'ai Testé {tech} Pendant {time} - Voici Ce Qui S'est Passé"
            ],
            'Lifestyle': [
                "Cette Astuce {topic} Va Changer Votre Vie",
                "{number} Habitudes de {topic} Qui Changent Tout",
                "Le Secret {topic} Que {group} Ne Veulent Pas Que Vous Sachiez",
                "J'ai Fait {action} Pendant {time} - Les Résultats Sont Fous"
            ],
            'Éducation': [
                "Tout Ce Qu'on Ne Vous Dit Pas Sur {topic}",
                "{topic} Expliqué en {time} (Très Simple)",
                "La Vérité Sur {topic} Que Personne N'ose Dire",
                "Maîtriser {topic} en {time} - Guide Complet"
            ]
        }
        
        for category, templates in categories.items():
            print(f"📂 {category}:")
            for template in templates:
                print(f"   • {template}")
            print()

    async def interactive_demo(self):
        """Lance la démonstration interactive complète"""
        
        self.print_header()
        
        # 1. Fonctionnalités SEO
        self.demo_seo_features()
        
        input("\n⏸️  Appuyez sur Entrée pour voir les templates viraux...")
        
        # 2. Templates viraux
        self.demo_templates_viraux()
        
        input("\n⏸️  Appuyez sur Entrée pour voir les exemples d'optimisation...")
        
        # 3. Démonstration avec exemples
        results = await self.demo_comparison()
        
        # 4. Résumé final
        self.print_separator("RÉSUMÉ DE LA DÉMONSTRATION")
        
        if results:
            print("📊 RÉSULTATS DE L'OPTIMISATION:")
            print()
            
            total_improvement = 0
            for result in results:
                print(f"   • {result['name']}: +{result['score_improvement']:.1f} points (Score final: {result['seo_score']}/100)")
                total_improvement += result['score_improvement']
            
            avg_improvement = total_improvement / len(results)
            print()
            print(f"🚀 AMÉLIORATION MOYENNE: +{avg_improvement:.1f} points SEO")
            print(f"📈 IMPACT: +{(avg_improvement/100)*300:.0f}% de visibilité potentielle sur YouTube")
        
        print()
        print("✨ AVANTAGES DE L'OPTIMISATION SEO AUTOMATIQUE:")
        print("   🎯 Titres viraux générés selon des templates éprouvés")
        print("   📝 Descriptions structurées avec mots-clés stratégiques")
        print("   🏷️ Tags optimisés pour la découverte YouTube")
        print("   🔍 Analyse de concurrence et recommandations")
        print("   📊 Scoring précis pour suivre les améliorations")
        print("   🇫🇷 Optimisé spécifiquement pour le marché français")
        print()
        print("🎉 Vos vidéos auront une visibilité maximale sur YouTube !")

    async def run_single_example(self, topic: str, description: str = ""):
        """Lance l'optimisation pour un exemple unique"""
        
        if not description:
            description = f"Une vidéo sur {topic}."
        
        example_data = {
            'title': topic,
            'description': description,
            'tags': topic.lower().split()[:3],
            'topic': topic,
            'target_audience': 'audience francophone',
            'language': 'french'
        }
        
        print("🔍 OPTIMISATION SEO EN TEMPS RÉEL")
        print("=" * 50)
        
        await self.demo_seo_analysis(example_data, "Votre Contenu")


async def main():
    """Fonction principale"""
    
    demo = SEODemo()
    
    print("🎬 DÉMONSTRATION SEO - VIRAL AI VIDEO AUTOMATION")
    print("=" * 70)
    print()
    print("Choisissez le type de démonstration:")
    print("1. 🎯 Démonstration complète interactive")
    print("2. ⚡ Test rapide avec votre contenu")
    print("3. 📊 Exemples prédéfinis")
    print()
    
    try:
        choice = input("Votre choix (1/2/3): ").strip()
        
        if choice == "1":
            await demo.interactive_demo()
        
        elif choice == "2":
            topic = input("\n📝 Entrez le sujet de votre vidéo: ").strip()
            if topic:
                description = input("📋 Description courte (optionnel): ").strip()
                await demo.run_single_example(topic, description)
            else:
                print("❌ Sujet requis pour l'optimisation")
        
        elif choice == "3":
            await demo.demo_comparison()
        
        else:
            print("❌ Choix invalide")
            
    except KeyboardInterrupt:
        print("\n👋 Démonstration interrompue par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur: {str(e)}")


if __name__ == "__main__":
    asyncio.run(main())