#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Viral Script Generator

Expert en storytelling et en viralité YouTube.
Crée des scripts vidéo captivants, conçus pour retenir l'attention
et générer beaucoup de vues et d'interactions.
"""

import argparse
import sys
from dataclasses import dataclass
from typing import Dict, Optional
import json


@dataclass
class ScriptConfig:
    """Configuration for script generation"""
    topic: str
    audience: str = "jeunes intéressés par tech / business / divertissement"
    langue: str = "français"
    target_duration: str = "2 à 3 minutes"
    max_words: int = 400


class YouTubeScriptGenerator:
    """Générateur de scripts YouTube viraux"""
    
    def __init__(self):
        self.template = """Tu es un expert en storytelling et en viralité YouTube.
Ta mission est de créer un script vidéo captivant, conçu pour retenir l'attention
et générer beaucoup de vues et d'interactions.

Sujet : {topic}

⚡ Structure obligatoire :
1. 🎯 Hook (accroche choc < 10 secondes) 
   - Utilise une statistique surprenante, une question provocante ou une affirmation choquante.
   - But : capturer immédiatement l'attention.

2. 👀 Teaser (5-10 secondes)
   - Promets une révélation ou une surprise à la fin.
   - Exemple : "Reste bien jusqu'au bout, car tu vas découvrir…"

3. 🧩 Développement (2 à 3 minutes)
   - Décompose le sujet en 3 points simples, clairs et percutants.
   - Utilise un ton accessible, comme si tu expliquais à un ami.
   - Intègre des exemples ou anecdotes pour rendre vivant.

4. 🚀 Conclusion + CTA
   - Résume en 1 phrase forte.
   - Encourage l'action : "Abonne-toi", "Like la vidéo", "Commente ton avis".

⚡ Exigences :
- Durée cible : {target_duration} ({max_words} mots max).
- Style : dynamique, conversationnel, énergique.
- Public visé : {audience}.
- Langue : {langue}.
- Ajouter des effets sonores ou suggestions visuelles entre parenthèses, ex. (🎵 musique dramatique).

Donne le script final bien formaté avec des paragraphes courts et lisibles."""

    def generate_prompt(self, config: ScriptConfig) -> str:
        """Génère le prompt complet basé sur la configuration"""
        return self.template.format(
            topic=config.topic,
            audience=config.audience,
            langue=config.langue,
            target_duration=config.target_duration,
            max_words=config.max_words
        )
    
    def generate_script_structure(self, config: ScriptConfig) -> Dict[str, str]:
        """Génère une structure de script de base"""
        return {
            "sujet": config.topic,
            "audience": config.audience,
            "langue": config.langue,
            "structure": {
                "1_hook": "🎯 HOOK (< 10 secondes) - Accroche choc à définir selon le sujet",
                "2_teaser": "👀 TEASER (5-10 secondes) - Promesse d'une révélation",
                "3_developpement": "🧩 DÉVELOPPEMENT (2-3 minutes) - 3 points clés",
                "4_conclusion_cta": "🚀 CONCLUSION + CTA - Résumé et appel à l'action"
            },
            "prompt_complet": self.generate_prompt(config)
        }
    
    def save_script_config(self, config: ScriptConfig, filepath: str) -> None:
        """Sauvegarde la configuration du script"""
        script_data = self.generate_script_structure(config)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(script_data, f, indent=2, ensure_ascii=False)
        
        print(f"Configuration sauvegardée dans : {filepath}")
    
    def display_prompt(self, config: ScriptConfig) -> None:
        """Affiche le prompt généré"""
        prompt = self.generate_prompt(config)
        print("=" * 80)
        print("🎬 YOUTUBE VIRAL SCRIPT GENERATOR")
        print("=" * 80)
        print(prompt)
        print("=" * 80)


def main():
    """Point d'entrée principal"""
    parser = argparse.ArgumentParser(
        description="Générateur de scripts YouTube viraux",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:

  # Générer un prompt pour un sujet donné
  python script_generator.py --topic "Intelligence Artificielle" --audience "développeurs" --langue "français"
  
  # Sauvegarder la configuration
  python script_generator.py --topic "Crypto monnaies" --save output.json
  
  # Utiliser des paramètres par défaut
  python script_generator.py --topic "Marketing digital"
        """
    )
    
    parser.add_argument(
        '--topic', 
        required=True,
        help="Sujet principal du script YouTube"
    )
    
    parser.add_argument(
        '--audience', 
        default="jeunes intéressés par tech / business / divertissement",
        help="Public cible (défaut: jeunes tech/business)"
    )
    
    parser.add_argument(
        '--langue', 
        choices=['français', 'anglais'],
        default='français',
        help="Langue du script (défaut: français)"
    )
    
    parser.add_argument(
        '--max-words',
        type=int,
        default=400,
        help="Nombre maximum de mots (défaut: 400)"
    )
    
    parser.add_argument(
        '--save',
        help="Fichier où sauvegarder la configuration JSON"
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help="Mode silencieux (n'affiche que les erreurs)"
    )

    args = parser.parse_args()
    
    # Créer la configuration
    config = ScriptConfig(
        topic=args.topic,
        audience=args.audience,
        langue=args.langue,
        max_words=args.max_words
    )
    
    # Initialiser le générateur
    generator = YouTubeScriptGenerator()
    
    try:
        # Afficher le prompt (sauf en mode silencieux)
        if not args.quiet:
            generator.display_prompt(config)
        
        # Sauvegarder si demandé
        if args.save:
            generator.save_script_config(config, args.save)
            if args.quiet:
                print(f"Configuration sauvegardée : {args.save}")
    
    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()