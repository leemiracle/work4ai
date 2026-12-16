# 🥊 SSF2T Decomp - Super Street Fighter 2 Turbo Decomposition & Engine

> Projet de décomposition et de recréation de Super Street Fighter 2 Turbo (CPS2)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20Android-green.svg)]()

## 📋 Description

**SSF2T Decomp** est un outil complet d'extraction et d'analyse de la ROM *Super Street Fighter 2 Turbo* (Capcom Play System 2). L'objectif est de :

1. **Extraire** tous les assets de la ROM originale (sprites, sons, palettes, code)
2. **Analyser** et documenter les formats de données CPS2
3. **Reconstruire** un moteur de jeu multiplateforme exécutable sur Windows, Linux et Android

## 🏗️ Architecture du Projet

```
ssf2t-decomp/
├── tools/                      # Scripts utilitaires
│   └── extract_rom.py         # Extracteur principal de ROM
├── src/
│   ├── extractor/             # Module d'extraction
│   │   ├── __init__.py
│   │   ├── rom_parser.py      # Analyseur de structure ROM CPS2
│   │   ├── sprite_decoder.py  # Décodeur de sprites
│   │   ├── audio_extractor.py # Extracteur audio (OKI MSM6295, etc.)
│   │   └── palette_parser.py  # Extracteur de palettes de couleurs
│   ├── engine/                # Moteur de jeu
│   │   ├── core/              # Core du moteur
│   │   │   ├── __init__.py
│   │   │   ├── game.py        # Boucle de jeu principale
│   │   │   ├── input.py       # Gestion des entrées
│   │   │   └── config.py      # Configuration
│   │   ├── renderer/          # Rendu graphique
│   │   │   ├── __init__.py
│   │   │   ├── renderer.py    # Abstraction de rendu
│   │   │   └── sprite.py      # Gestion des sprites
│   │   ├── audio/             # Système audio
│   │   │   ├── __init__.py
│   │   │   └── audio_engine.py
│   │   └── game/              # Logique du jeu
│   │       ├── __init__.py
│   │       ├── fighter.py     # Classe combattant
│   │       ├── stage.py       # Classe stage/arène
│   │       └── moves.py       # Système de coups
│   ├── data/                  # Données extraites
│   │   ├── sprites/           # Sprites décodés (PNG)
│   │   ├── sounds/            # Samples audio (WAV/OGG)
│   │   ├── stages/            # Assets de stages
│   │   ├── palettes/          # Palettes de couleurs
│   │   └── fonts/             # Polices de caractères
│   ├── docs/                  # Documentation technique
│   └── tests/                 # Tests unitaires
├── assets/                    # Assets pour le moteur (custom)
├── ssf2t.zip                  # ROM originale (NON INCLUSE dans le repo)
└── ssf2t/                     # ROM extraite (NON INCLUSE dans le repo)
```

## 🚀 Installation

### Prérequis

- Python 3.10 ou supérieur
- Une ROM de Super Street Fighter 2 Turbo (CPS2) au format zip

### Setup

```bash
# Cloner le repository
git clone https://github.com/VOTRE_USERNAME/ssf2t-decomp.git
cd ssf2t-decomp

# Installer les dépendances
pip install -r requirements.txt

# Placer la ROM dans le dossier racine
# Nom attendu: ssf2t.zip

# Lancer l'extraction
python tools/extract_rom.py ssf2t.zip
```

## 🔧 Utilisation

### Extraction de la ROM

```bash
# Extraction complète
python tools/extract_rom.py ssf2t.zip

# Extraction ciblée
python tools/extract_rom.py ssf2t.zip --sprites
python tools/extract_rom.py ssf2t.zip --audio
python tools/extract_rom.py ssf2t.zip --palettes

# Avec output personnalisé
python tools/extract_rom.py ssf2t.zip -o ./mon_output/
```

### Visualiser les données extraites

```bash
# Vue d'ensemble
python tools/rom_viewer.py

# Vue spécifique
python tools/rom_viewer.py -m sprites
python tools/rom_viewer.py -m audio
python tools/rom_viewer.py -m palettes
python tools/rom_viewer.py -m program
python tools/rom_viewer.py -m all
```

### Test du renderer Pygame

```bash
# Test pattern (vérifie que le renderer fonctionne)
python -m src.engine.renderer.pygame_renderer
```

### Lancer le moteur de jeu (WIP)

```bash
python -m src.engine.core.game
```

## 📚 Documentation Technique

### Structure de la ROM CPS2

La ROM SSF2T utilise l'architecture Capcom CPS2 avec plusieurs types de données :

| Fichier ROM | Type | Description |
|-------------|------|-------------|
| `sfx.01`, `sfx.02` | Program ROM | Code principal du jeu (CPU Motorola 68000) |
| `sfx.03` - `sfx.08` | Sound ROM | Samples audio (OKI MSM6295) |
| `sfx.11m` - `sfx.27m` | Graphics ROM | Sprites et tiles graphiques |
| `sfxe.*` | Variant | Version export/internationale |

### Formats de données

- **Sprites**: Encodés en format CPS2 tile-based, 16x16 tiles, 8/16 bits par pixel
- **Palettes**: 256 couleurs, 16-bit RGB (5-5-5)
- **Audio**: Samples ADPCM encodés, 8-bit, diverses fréquences
- **Code**: Motorola 68000 big-endian

### Resources Externes

- [CPS2 Shock Documentation](https://www.code-of-honor.com/cps2/)
- [MAME CPS2 Driver](https://github.com/mamedev/mame/blob/master/src/mame/drivers/cps2.cpp)
- [CPS2 Decryption Info](https://xor.sh/cps2/)

## 🛠️ Roadmap

### Phase 1 - Extraction ✅ (en cours)
- [x] Structure du projet
- [ ] Extraction des sprites
- [ ] Extraction des palettes
- [ ] Extraction audio
- [ ] Décodage du programme 68000

### Phase 2 - Analyse 🚧
- [ ] Documentation complète des formats
- [ ] Reconstruction des sprites complets
- [ ] Conversion audio en WAV
- [ ] Reverse engineering du gameplay

### Phase 3 - Moteur de jeu ⏳
- [ ] Renderer basique (SDL2/Pygame)
- [ ] Affichage de sprites
- [ ] Système d'animation
- [ ] Gestion des inputs

### Phase 4 - Gameplay ⏳
- [ ] Système de combat
- [ ] IA adversaire
- [ ] Stages complets
- [ ] Interface utilisateur

### Phase 5 - Multiplateforme ⏳
- [ ] Port Kivy (mobile)
- [ ] Packaging Android
- [ ] Build Linux natif
- [ ] Build Windows standalone

## 🤝 Contribuer

Les contributions sont les bienvenues ! Voir [CONTRIBUTING.md](CONTRIBUTING.md) pour les guidelines.

## ⚖️ Légal

Ce projet est un exercice de reverse engineering à but éducatif.

- **La ROM originale est protégée par le copyright Capcom**
- Ce projet ne distribue **PAS** la ROM
- Les assets extraits sont pour usage personnel/éducatif uniquement
- La ROM doit être obtenue légalement (dump de votre propre carte CPS2)

## 📜 License

MIT License - voir [LICENSE](LICENSE) pour plus de détails.

## 🙏 Crédits

- **Capcom** - Créateurs originaux de Street Fighter II
- **MAME Team** - Documentation et reverse engineering CPS2
- **CPS2 Shock** - Documentation détaillée du hardware

---

*Projet éducatif - Non affilié avec Capcom Co., Ltd.*
