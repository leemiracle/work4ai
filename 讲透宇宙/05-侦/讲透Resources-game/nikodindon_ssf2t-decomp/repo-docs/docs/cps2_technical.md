# Documentation Technique CPS2

## Table des matières

1. [Architecture Hardware CPS2](#architecture-hardware-cps2)
2. [Format des ROMs](#format-des-roms)
3. [Graphics ROM et Sprites](#graphics-rom-et-sprites)
4. [Audio CPS2](#audio-cps2)
5. [Décryption CPS2](#décryption-cps2)
6. [Structure du Code 68000](#structure-du-code-68000)
7. [Ressources Externes](#ressources-externes)

---

## Architecture Hardware CPS2

Le **CP System II** (CPS2) est une carte d'arcade développée par Capcom, successeur du CPS1.

### Spécifications Techniques

| Composant | Spécification |
|-----------|---------------|
| **CPU** | Motorola 68000 @ 16 MHz (16/32-bit) |
| **Sound** | Z80 + QSound @ 8 MHz |
| **Audio Chips** | Capcom DL-1425 (QSound), OKI MSM6295 |
| **Graphics** | Custom CPS2 chipset |
| **Resolution** | 384×224 pixels |
| **Couleurs** | 16-bit RGB (5-5-5), 4096 couleurs |
| **Palettes** | 256 couleurs simultanées |
| **Sprites** | Jusqu'à 256 sprites, 16×16 tiles |
| **Layers** | 2 scrolling layers + sprite layer |

### Structure de la Carte

La carte CPS2 est divisée en deux boards :

```
┌─────────────────────────────────────┐
│           A-Board (Main)            │
│  ┌─────────────┐  ┌──────────────┐  │
│  │  68000 CPU  │  │  Custom CPS2 │  │
│  │  @ 16 MHz   │  │  Chipset     │  │
│  └─────────────┘  └──────────────┘  │
│  ┌─────────────┐  ┌──────────────┐  │
│  │ Program ROM │  │ Graphics ROM │  │
│  │  (2 chips)  │  │  (6 chips)   │  │
│  └─────────────┘  └──────────────┘  │
└─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────┐
│           B-Board (Daughter)        │
│  ┌─────────────┐  ┌──────────────┐  │
│  │  Sound ROM  │  │  Battery     │  │
│  │  (6 chips)  │  │  SRAM (keys) │  │
│  └─────────────┘  └──────────────┘  │
└─────────────────────────────────────┘
```

**A-Board** : Contient le CPU principal, les ROMs de programme et graphiques.

**B-Board** : Contient les ROMs audio et la SRAM avec batterie contenant les **clés de décryption**.

---

## Format des ROMs

### Layout des Fichiers SSF2T

```
ssf2t/
├── sfx.01      # Program ROM 68000 (Even bytes) - 1MB
├── sfx.02      # Program ROM 68000 (Odd bytes)  - 1MB
├── sfx.11m     # Graphics ROM - Layer 1 Tiles   - 2MB
├── sfx.12m     # Graphics ROM - Layer 2 Tiles   - 2MB
├── sfx.21m     # Graphics ROM - Layer 3 Tiles   - 1MB
├── sfx.23m     # Graphics ROM - Sprites Group 1 - 1MB
├── sfx.25m     # Graphics ROM - Sprites Group 2 - 1MB
├── sfx.27m     # Graphics ROM - Sprites Group 3 - 1MB
├── sfx.03c     # Sound ROM - ADPCM Samples 1    - 512KB
├── sfx.04a     # Sound ROM - ADPCM Samples 2    - 512KB
├── sfx.05      # Sound ROM - ADPCM Samples 3    - 512KB
├── sfx.06a     # Sound ROM - ADPCM Samples 4    - 512KB
├── sfx.07      # Sound ROM - ADPCM Samples 5    - 512KB
└── sfx.08      # Sound ROM - ADPCM Samples 6    - 512KB
```

**Total** : ~13 MB de données ROM

### Endianness

Le Motorola 68000 utilise le **big-endian** :

```python
# Lire un mot 16-bit big-endian
def read_word_be(data: bytes, offset: int) -> int:
    return (data[offset] << 8) | data[offset + 1]

# Lire un long 32-bit big-endian
def read_long_be(data: bytes, offset: int) -> int:
    return (data[offset] << 24) | (data[offset+1] << 16) | \
           (data[offset+2] << 8) | data[offset+3]
```

---

## Graphics ROM et Sprites

### Format des Tiles

Les graphiques CPS2 sont organisés en **tiles de 16×16 pixels** :

```
┌─────────────────┐
│                 │
│    16 pixels    │
│                 │
│    ┌─────────┐  │
│ 16 │  Tile   │  │  8bpp (256 couleurs)
│    │  Data   │  │  256 bytes par tile
│    └─────────┘  │
│                 │
└─────────────────┘
```

**Bytes par tile** : 16 × 16 = 256 bytes (8 bits par pixel)

### Organisation des Sprites

Les personnages sont composés de multiples tiles assemblés :

```
Sprite (exemple: Ryu idle)
┌────┬────┬────┬────┐
│ T0 │ T1 │ T2 │ T3 │  ← Head/upper body
├────┼────┼────┼────┤
│ T4 │ T5 │ T6 │ T7 │  ← Torso
├────┼────┼────┼────┤
│ T8 │ T9 │T10 │T11 │  ← Legs
└────┴────┴────┴────┘
```

### Palettes de Couleurs

```
Format CPS2 Palette (16-bit):
┌──┬─────┬─────┬─────┐
│ X│  R  │  G  │  B  │
└──┴─────┴─────┴─────┘
15  14-10  9-5   4-0

X = Unused (toujours 0)
R = Red (5 bits: 0-31)
G = Green (5 bits: 0-31)
B = Blue (5 bits: 0-31)
```

**Conversion vers 8-bit** :

```python
def convert_5bit_to_8bit(value_5bit: int) -> int:
    """Convert 5-bit color (0-31) to 8-bit (0-255)."""
    return int(value_5bit * 255 / 31)

def parse_cps2_color(word: int) -> tuple:
    """Parse 16-bit CPS2 color to RGB888."""
    r = (word >> 10) & 0x1F
    g = (word >> 5) & 0x1F
    b = word & 0x1F
    return (
        convert_5bit_to_8bit(r),
        convert_5bit_to_8bit(g),
        convert_5bit_to_8bit(b),
    )
```

---

## Audio CPS2

### QSound System

CPS2 utilise le système audio propriétaire **QSound** de Capcom :

- **Chip** : Capcom DL-1425 (QSound)
- **Fréquence** : 8 MHz
- **Canaux** : 16 canaux PCM
- **Échantillons** : 16-bit, jusqu'à 44.1 kHz
- **Effets** : Panning spatial (QSound)

### OKI MSM6295

Les samples de voix/utilisation sont sur le chip OKI :

- **Type** : ADPCM 4-bit
- **Fréquence** : 7.5 kHz ou 15 kHz
- **Canaux** : 4 voix indépendantes
- **Mémoire** : 512KB par ROM (6 ROMs = 3MB total)

### Conversion ADPCM → PCM

```python
def decode_oki_adpcm(adpcm_data: bytes, sample_rate: int = 7500) -> bytes:
    """
    Decode OKI MSM6295 ADPCM to PCM.
    
    Note: This is a simplified decoder. The actual ADPCM
    uses a more complex step table and predictor.
    """
    # ADPCM step table (OKI MSM6295)
    STEP_TABLE = [
        16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66,
        73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279
    ]
    
    pcm_data = bytearray()
    predictor = 0
    step_index = 0
    
    for byte in adpcm_data:
        for nibble in [(byte >> 4) & 0x0F, byte & 0x0F]:
            # Extract delta
            delta = nibble
            
            # Calculate difference
            diff = STEP_TABLE[step_index] // 8
            if delta & 1: diff += STEP_TABLE[step_index] // 4
            if delta & 2: diff += STEP_TABLE[step_index] // 2
            if delta & 4: diff += STEP_TABLE[step_index]
            if delta & 8: diff = -diff
            
            # Update predictor
            predictor = max(-2048, min(2047, predictor + diff))
            
            # Output 8-bit sample
            pcm_data.append((predictor + 2048) >> 4)
            
            # Update step index
            step_index += [-1, 0, 1, 2][delta & 3]
            step_index = max(0, min(30, step_index))
    
    return bytes(pcm_data)
```

---

## Décryption CPS2

### Le Problème

La majorité des ROMs CPS2 sont **cryptées**. Le système utilise :

1. **Clé de jeu** stockée dans la SRAM de la B-Board (avec batterie)
2. **XOR tables** de 128KB pour la décryption graphics
3. **Réseau de Feistel** pour la génération de sous-clés

### Architecture de Décryption

```
Address (16-bit)
    │
    ▼
┌──────────────┐
│ Key Seed     │  ← Feistel-like network (4 rounds suspected)
│ Generator    │
└──────────────┘
    │
    ▼ (16-bit seed)
┌──────────────┐
│ Subkey       │  ← 96-bit subkey via XOR operations
│ Generator    │
└──────────────┘
    │
    ▼ (96-bit subkey)
┌──────────────┐
│ XOR Decrypt  │  ← Encrypted data XOR subkey = Plaintext
└──────────────┘
```

### État Actuel

Les tables de décryption complètes ont été reverse-engineered par :
- **CPS2 Shock** team (2001-2007)
- **MAME** developers
- **Nicola Salmoria** (MAME author)

**Ressources clés** :
- Tables XOR : https://gbatemp.net/download/cps2converter-english-xor-decryption-tables.11192/
- Documentation : http://xor.sh/cps2/
- Code MAME : https://github.com/mamedev/mame/blob/master/src/mame/drivers/cps2.cpp

### Notre Implémentation

Notre module `src/extractor/cps2_decrypt.py` fournit :
- ✅ Framework de décryption modulaire
- ✅ Décodeur de tiles fonctionnel (données brutes)
- ✅ Infrastructure pour charger les tables XOR externes
- ⏳ Décryption complète (nécessite les tables XOR)

---

## Structure du Code 68000

### Organisation de la Program ROM

```
sfx.01 + sfx.02 = Complete 68000 Program
┌─────────────────────────────────────┐
│  Reset Vector (offset 0)            │  → Points to main code
│  Interrupt Vectors                  │
├─────────────────────────────────────┤
│  Main Code                          │
│  ├── Game initialization            │
│  ├── Input handling                 │
│  ├── Game logic                     │
│  ├── Rendering                      │
│  └── Audio control                  │
├─────────────────────────────────────┤
│  Data Tables                        │
│  ├── Sprite tables                  │
│  ├── Animation data                 │
│  ├── Move data                      │
│  └── Palette data                   │
└─────────────────────────────────────┘
```

### Extraction de Strings

Notre extracteur trouve ~2700 strings dans le code :

```bash
# Voir les strings extraites
cat data/program/sfx.01_strings.txt
```

Ces strings incluent :
- Noms de personnages
- Noms de stages
- Messages système
- Données de debug

---

## Ressources Externes

### Documentation Officielle et Communautaire

| Ressource | URL | Description |
|-----------|-----|-------------|
| CPS2 Shock | http://xor.sh/cps2/ | Info décryption CPS2 |
| MAME CPS2 Driver | https://github.com/mamedev/mame/blob/master/src/mame/drivers/cps2.cpp | Code source complet |
| CPS2 Modding Wiki | https://moddingwiki.shikadi.net/wiki/Capcom_Play_System_II | Documentation format |
| GBAtemp CPS2 Tools | https://gbatemp.net/download/cps2converter-english-xor-decryption-tables.11192/ | Tables XOR + outils |
| Arcade Hacker Forum | http://forum.arcadecontrols.com/ | Discussions techniques |

### Outils Recommandés

| Outil | Usage |
|-------|-------|
| **MAME** | Émulation + extraction |
| **CPS2Converter** | Décryption ROMs |
| **Tile Layer Pro** | Édition de tiles |
| **YY-CHR** | Éditeur de graphiques |
| **Audacity** | Édition audio |

---

## Glossaire

| Terme | Définition |
|-------|------------|
| **Tile** | Bloc graphique de 16×16 pixels |
| **Sprite** | Objet graphique composé de tiles |
| **Palette** | Table de 256 couleurs |
| **Hitbox** | Zone de collision d'une attaque |
| **Hurtbox** | Zone où un personnage peut être touché |
| **Pushbox** | Zone de collision physique |
| **Frame Data** | Données temporelles d'un coup |
| **ADPCM** | Adaptive Differential PCM (compression audio) |
| **XOR** | Exclusive OR (opération de décryption) |
| **B-Board** | Daughter board CPS2 avec clés de décryption |

---

*Document en cours de rédaction - Dernière mise à jour: Avril 2025*
