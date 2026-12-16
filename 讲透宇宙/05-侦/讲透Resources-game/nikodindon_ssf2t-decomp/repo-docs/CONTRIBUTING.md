# Guide de Contribution

Merci de votre intérêt pour SSF2T Decomp ! 🥊

## 📋 Table des matières

- [Code de conduite](#code-de-conduite)
- [Comment contribuer](#comment-contribuer)
- [Standards de code](#standards-de-code)
- [Processus de PR](#processus-de-pr)
- [Setup de développement](#setup-de-développement)

## Code de conduite

- Soyez respectueux envers tous les contributeurs
- Ce projet est éducatif - gardez un esprit d'apprentissage
- Ne distribuez PAS de ROMs ou assets copyrighted

## Comment contribuer

### Types de contributions bienvenues

1. **Documentation** 📚
   - Améliorer la documentation technique
   - Traduire des documents
   - Ajouter des exemples

2. **Extraction de données** 🔧
   - Améliorer les décodeurs de sprites
   - Support audio ADPCM complet
   - Décodage de palettes

3. **Moteur de jeu** 🎮
   - Renderer
   - Système audio
   - Logique de gameplay

4. **Tests** 🧪
   - Tests unitaires
   - Tests d'intégration
   - Benchmarks

5. **Bug fixes** 🐛
   - Corriger des issues
   - Optimiser le code

## Standards de code

### Python

- **Version minimale**: Python 3.10
- **Style**: Suivre PEP 8
- **Type hints**: Encouragés pour les nouvelles fonctions
- **Linting**: `ruff` (configuré dans `pyproject.toml`)
- **Tests**: `pytest`

### Conventions de nommage

```python
# Classes: PascalCase
class SpriteDecoder:
    pass

# Fonctions/variables: snake_case
def decode_tiles(data: bytes) -> list:
    pass

# Constantes: UPPER_SNAKE_CASE
MAX_SPRITE_SIZE = 256

# Privé: préfixe underscore
def _internal_helper():
    pass
```

### Commits

Utiliser le format [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add ADPCM audio decoder
fix: correct tile decoding for layer 2
docs: update README with usage examples
test: add sprite decoder tests
refactor: simplify palette extraction
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## Processus de PR

1. **Fork** le repository
2. **Créer une branche** depuis `main`
   ```bash
   git checkout -b feat/ma-feature
   ```
3. **Coder** avec des commits clairs
4. **Tests** - s'assurer que tout passe
   ```bash
   pytest
   ruff check .
   ```
5. **Push** et créer une Pull Request
6. **Documentation** - mettre à jour si nécessaire

### Template de PR

```markdown
## Description
Qu'est-ce que cette PR fait ?

## Type de changement
- [ ] Bug fix
- [ ] Nouvelle feature
- [ ] Documentation
- [ ] Refactoring

## Tests
Comment tester cette PR ?

## Screenshots (si applicable)
...
```

## Setup de développement

```bash
# Cloner votre fork
git clone https://github.com/VOTRE_USERNAME/ssf2t-decomp.git
cd ssf2t-decomp

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Installer les dépendances dev
pip install -e ".[dev,engine]"

# Installer les pre-commit hooks (optionnel)
# Voir .pre-commit-config.yaml

# Lancer les tests
pytest

# Linter
ruff check .

# Formater (si nécessaire)
ruff format .
```

## 🎯 Bonnes premières issues

Cherchez les issues avec le label:
- `good first issue` - Parfait pour débuter
- `help wanted` - Besoin d'aide
- `documentation` - Améliorer la docs

## 📞 Questions

- Ouvrir une issue pour les questions techniques
- Utiliser les Discussions GitHub pour les idées

---

Merci de contribuer ! 🙏
