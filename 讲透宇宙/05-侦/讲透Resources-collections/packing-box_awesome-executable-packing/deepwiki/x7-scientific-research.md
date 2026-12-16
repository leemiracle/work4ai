<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Scientific Research · fetched 2026-11-16 -->

# Scientific Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **Scientific Research** subsection of the Literature section in `README.md`. It covers academic papers and research articles catalogued in the list, explains how entries are formatted and rated, and describes the major research themes represented. For documentation resources (format specs, blog posts, tool docs), see page [1.2.1](). For a general introduction to the Literature section, see page [1.2]().

---

## Entry Format

Each entry in the Scientific Research section of `README.md` follows a standardized format that includes a type icon, the title (linked to the source), the publication date, and an optional star rating.

```
- <type_icon> [Title](URL) (Month YYYY)  <star_rating>
```

The components are defined as follows:

| Component | Purpose | Examples from Codebase |
|---|---|---|
| `type_icon` | Publication venue type | `:newspaper:`, `:notebook:`, `:mortar_board:` |
| `(Month YYYY)` | Publication date | `(May 2015)`, `(Dec 2024)` |
| `star_rating` | Importance ranking | `:star:`, `:star: :star:`, `:star2: :star2: :star2:` |

Sources: [README.md:131-459]()

---

## Publication Type Legend

The emoji prefix on each entry indicates the publication venue or format. This helps researchers quickly filter for peer-reviewed journal articles versus preprints or theses.

**Figure: README.md Scientific Research entry type indicators**

```mermaid
graph LR
    N[":newspaper:"] --> NL["Journal article"]
    NB[":notebook:"] --> NBL["Conference paper"]
    MT[":mortar_board:"] --> MTL["Master's or doctoral thesis"]
    BM[":bookmark:"] --> BML["Preprint or arXiv report"]
    PF[":page_facing_up:"] --> PFL["Workshop paper or tech report"]
    CB[":closed_book:"] --> CBL["Book chapter"]
    GB[":green_book:"] --> GBL["Book"]
    SC[":scroll:"] --> SCL["Technical report or whitepaper"]
```

Sources: [README.md:133-458]()

---

## Star-Based Importance Ranking

The list uses an inline star notation to indicate editorial importance. Entries with no stars are general interest; entries with stars are considered particularly relevant to practitioners or researchers in the field.

**Figure: Star rating tier mapping in README.md**

```mermaid
graph TD
    T0["No star suffix\n(unrated)"] --> D0["Included for completeness\nor historical reference"]
    T1[":star:"] --> D1["Notable paper with clear\nrelevance to packing/detection"]
    T2[":star: :star:"] --> D2["Highly significant\n(widely cited or foundational)"]
    T3[":star2: :star2: :star2:"] --> D3["Exceptional importance\n(canonical reference in the field)"]
```

| Tier | Notation | Example Paper |
|---|---|---|
| Unrated | *(none)* | "Anti-emulation trends in modern packers" [README.md:154]() |
| Notable | `:star:` | "Entropy analysis to classify unknown packing algorithms" [README.md:238]() |
| Highly significant | `:star: :star:` | "EMBER: An open dataset for training static PE malware machine learning models" [README.md:237]() |
| Exceptional | `:star2: :star2: :star2:` | "Effective, efficient, and robust packing detection and classification" [README.md:229]() |

Sources: [README.md:154](), [README.md:229](), [README.md:237](), [README.md:238]()

---

## Research Themes

The research section is organized chronologically but covers several distinct technical domains.

**Figure: Major research themes in the Scientific Research section**

```mermaid
graph TD
    SR["Scientific Research\n(README.md lines 131-459)"]

    SR --> PD["Packer Detection\n& Identification"]
    SR --> MU["Malware Unpacking\n& Deobfuscation"]
    SR --> MC["Malware Classification\n& Analysis"]
    SR --> AA["Adversarial Attacks\non ML Detectors"]
    SR --> SV["Survey &\nLongitudinal Studies"]

    PD --> PD1["Signature-based\ne.g. PackGenome, YARA"]
    PD --> PD2["Entropy-based\ne.g. ESCAPE, BinStat"]
    PD --> PD3["ML-based\ne.g. SVM, DNN, GNN"]

    MU --> MU1["Generic unpacking\ne.g. PolyUnpack, OmniUnpack"]
    MU --> MU2["Virtualization-based\ne.g. VMAttack, UnThemida"]
    MU --> MU3["Android/DEX unpacking\ne.g. DexHunter, AppSpear"]

    AA --> AA1["White-box (Gradient)"]
    AA --> AA2["Black-box (Query-based)"]
    AA --> AA3["Reinforcement Learning\ne.g. MAB-Malware"]
```

Sources: [README.md:131-459]()

---

### Packer Detection and Identification

This theme focuses on the binary classification problem (Packed vs. Not Packed) and the multi-class problem (Identifying the specific packer).

| Method | Key Research | Notes |
|---|---|---|
| **Signature/YARA** | "PackGenome: Automatically generating robust YARA rules" [README.md:359]() ⭐ | Focuses on automating signature generation for detection tools. |
| **Entropy** | "Packer detection for multi-layer executables using entropy analysis" [README.md:360]() ⭐ | Analyzes the randomness of sections to detect compression/encryption. |
| **ML/Deep Learning** | "Effective, efficient, and robust packing detection and classification" [README.md:229]() ⭐⭐⭐ | Uses deep learning to identify packers across multiple formats. |
| **Graph-based** | "Original entry point detection based on graph similarity" [README.md:344]() ⭐ | Uses Control Flow Graphs (CFG) to find the OEP. |

Sources: [README.md:229](), [README.md:344](), [README.md:359](), [README.md:360]()

---

### Adversarial Attacks on Detectors

A critical area of study involves how attackers can bypass detection by modifying packed files without breaking their functionality.

**Figure: Mapping Adversarial Research to Detection Evasion**

```mermaid
graph TD
    subgraph "Adversarial Techniques"
        RL["Reinforcement Learning\ne.g. gym-malware [README.md:256]"]
        GAN["GAN-based Generation\ne.g. MaliCage [README.md:311]"]
        MAB["Multi-Armed Bandits\ne.g. MAB-Malware [README.md:297]"]
    end

    subgraph "Target Systems"
        ML["ML Classifiers\n(EMBER/SOREL)"]
        SD["Static Detectors\n(PEiD/YARA)"]
    end

    RL --> ML
    GAN --> ML
    MAB --> ML
    RL --> SD
```

Key papers in this domain include:
- "Adversarial learning on static detection techniques for executable packing" [README.md:141]() ⭐
- "Evading packing detection: Breaking heuristic-based static detectors" [README.md:251]() ⭐
- "Malware makeover: Breaking ML-based static analysis by modifying executable bytes" [README.md:311]() ⭐

Sources: [README.md:141](), [README.md:251](), [README.md:256](), [README.md:297](), [README.md:311]()

---

### Dynamic Unpacking and Virtualization

Research into "generic unpacking" aims to find the Original Entry Point (OEP) and dump the memory regardless of the packer used.

- **Virtualization Obfuscation**: Papers like "SoK: Automatic deobfuscation of virtualization-protected applications" [README.md:404]() ⭐ examine "virtualization-based" packers like VMProtect and Themida.
- **Android Specifics**: "DexHunter: Toward extracting hidden code from packed Android apps" [README.md:223]() focuses on the DEX format and Dalvik/ART runtime unpacking.
- **Hardware Assistance**: "Ether: Malware analysis via hardware virtualization extensions" (referenced in survey [README.md:147]()) discusses using Intel VT-x for transparent unpacking.

Sources: [README.md:147](), [README.md:223](), [README.md:404]()

---

### Longitudinal and Survey Studies

These entries provide a high-level view of how packing has evolved over decades.

- **Survey**: "File packing from the malware perspective: Techniques, analysis approaches, and directions" [README.md:263]() ⭐⭐.
- **Longitudinal**: "SoK: Deep packer inspection: A longitudinal study of the complexity of run-time packers" [README.md:405]() ⭐. This paper tracks the increasing complexity of packer stubs over time.

Sources: [README.md:263](), [README.md:405]()

---

