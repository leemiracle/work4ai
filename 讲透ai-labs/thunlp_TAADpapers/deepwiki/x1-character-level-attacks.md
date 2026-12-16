<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · extra page Character-level Attacks · fetched 2026-11-19 -->

# Character-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers character-level adversarial attacks in natural language processing, focusing on techniques that manipulate individual characters, punctuation, and visual representations of text to fool NLP models. Character-level attacks represent the finest granularity of textual perturbations in the adversarial attack taxonomy.

For attacks operating at higher granularities, see [Word-level Attacks](#2.3.2) and [Sentence-level Attacks](#2.3.1). For attacks combining multiple perturbation levels, see [Multi-level Attacks](#2.3.4).

## Attack Mechanism Overview

Character-level attacks exploit the character-based processing vulnerabilities in NLP models by introducing minimal modifications at the character level while preserving semantic meaning. These attacks are particularly effective against models that process text at the character or subword level.

```mermaid
graph TD
    Input["Original Text Input"] --> CharAnalysis["Character-level Analysis"]
    CharAnalysis --> AttackType{"Attack Type Selection"}
    
    AttackType --> Substitution["Character Substitution"]
    AttackType --> Insertion["Character Insertion"] 
    AttackType --> Deletion["Character Deletion"]
    AttackType --> Visual["Visual Similarity"]
    AttackType --> Punctuation["Punctuation Manipulation"]
    
    Substitution --> CharmerImpl["Charmer Implementation"]
    Visual --> VisualAttack["Visual Attack Framework"]
    Punctuation --> PunctAttack["Punctuation Attack Tools"]
    Insertion --> DeepWordBug["deepWordBug Framework"]
    Deletion --> DeepWordBug
    
    CharmerImpl --> AdvText["Adversarial Text Output"]
    VisualAttack --> AdvText
    PunctAttack --> AdvText
    DeepWordBug --> AdvText
```

**Character-level Attack Architecture**

Sources: [README.md:113-131]()

## Attack Technique Taxonomy

Character-level attacks can be categorized by their manipulation strategies and the specific character-level transformations they employ.

### Character Manipulation Types

| Attack Type | Technique | Example Transformation | Implementation |
|-------------|-----------|----------------------|----------------|
| **Character Substitution** | Replace characters with visually similar ones | `a` → `à`, `o` → `0` | `Charmer`, `adversarial-nmt` |
| **Character Insertion** | Add characters to create typos | `word` → `woord` | `deepWordBug` |
| **Character Deletion** | Remove characters | `word` → `wrd` | `deepWordBug` |
| **Punctuation Manipulation** | Insert/modify punctuation | `Hello world` → `Hello, world.` | `EmpiricalPunctuationInsertionAttacks` |
| **Visual Similarity** | Use Unicode lookalikes | `e` → `е` (Cyrillic) | `naacl2019-like-humans-visual-attacks` |

Sources: [README.md:113-131]()

### Research Timeline and Evolution

```mermaid
timeline
    title Character-level Attack Research Evolution
    
    2016 : MILCOM 2016
         : "Crafting Adversarial Input Sequences For Recurrent Neural Networks"
         : gradient attacks on RNNs
    
    2018 : ICLR 2018
         : "Synthetic and Natural Noise Both Break Neural Machine Translation"
         : charNMT-noise framework
         : COLING 2018
         : "On Adversarial Examples for Character-Level Neural Machine Translation"
         : adversarial-nmt implementation
         : IEEE SPW 2018
         : "Black-box Generation of Adversarial Text Sequences"
         : deepWordBug toolkit
    
    2019 : NAACL-HLT 2019
         : "Text Processing Like Humans Do: Visually Attacking and Shielding NLP Systems"
         : naacl2019-like-humans-visual-attacks
         : "White-to-Black: Efficient Distillation of Black-Box Adversarial Attacks"
         : white-2-black transfer methods
    
    2021 : NAACL-HLT 2021
         : "Model Extraction and Adversarial Transferability, Your BERT is Vulnerable!"
         : extract_and_transfer framework
    
    2023 : NeurIPS 2023
         : "Punctuation-level Attack: Single-shot and Single Punctuation Can Fool Text Models"
         : Single punctuation attacks
         : EACL Findings 2023
         : "Using Punctuation as an Adversarial Attack"
         : EmpiricalPunctuationInsertionAttacks
    
    2024 : ICML 2024
         : "Revisiting Character-level Adversarial Attacks for Language Models"
         : Charmer framework
         : NAACL 2024
         : "VertAttack: Taking advantage of Text Classifiers' horizontal vision"
         : Vertical text manipulation
```

Sources: [README.md:113-131]()

## Knowledge Level Classification

Character-level attacks are classified by the amount of information available about the target model, following the repository's standard taxonomy.

```mermaid
graph LR
    subgraph "Knowledge Levels"
        Gradient["gradient/white<br/>Full model access<br/>Gradients available"]
        Score["score<br/>Output probabilities<br/>Confidence scores"]  
        Decision["decision<br/>Only final predictions<br/>Hard labels"]
        Blind["blind<br/>No model information<br/>Black-box attacks"]
    end
    
    subgraph "Character Attack Implementations"
        CharmerCode["Charmer<br/>LIONS-EPFL/Charmer"]
        AdvNMT["adversarial-nmt<br/>jebivid/adversarial-nmt"] 
        DeepWordBugCode["deepWordBug<br/>QData/deepWordBug"]
        VisualCode["visual-attacks<br/>UKPLab/naacl2019-like-humans-visual-attacks"]
        PunctCode["punctuation-attacks<br/>Aniloid2/EmpiricalPunctuationInsertionAttacks"]
    end
    
    Gradient --> AdvNMT
    Score --> CharmerCode
    Score --> DeepWordBugCode  
    Score --> PunctCode
    Blind --> VisualCode
    Blind --> PunctCode
    Blind --> CharmerCode
```

**Knowledge Level to Implementation Mapping**

Sources: [README.md:44](), [README.md:113-131]()

## Implementation Framework Architecture

The character-level attack implementations follow common architectural patterns for text perturbation and model querying.

```mermaid
graph TB
    subgraph "Input Processing"
        TextInput["Original Text Input"]
        Tokenizer["Character/Subword Tokenizer"]
        CharSeq["Character Sequence"]
    end
    
    subgraph "Attack Strategy Selection"
        AttackSelector["Attack Strategy Selector"]
        GradientBased["Gradient-based Selection<br/>(adversarial-nmt)"]
        HeuristicBased["Heuristic-based Selection<br/>(deepWordBug)"]
        RandomBased["Random Selection<br/>(charNMT-noise)"]
    end
    
    subgraph "Character Perturbation Engines"
        CharSubstitution["Character Substitution Engine<br/>(Charmer.substitute_chars)"]
        PunctInsertion["Punctuation Insertion Engine<br/>(EmpiricalPunctuationInsertionAttacks)"]
        VisualLookalike["Visual Lookalike Engine<br/>(naacl2019-like-humans-visual-attacks)"]
        TypoGenerator["Typo Generation Engine<br/>(deepWordBug.generate_typo)"]
    end
    
    subgraph "Model Query Interface"
        ModelAPI["Target Model API"]
        GradientQuery["Gradient Query Interface"]
        ScoreQuery["Score Query Interface"] 
        DecisionQuery["Decision Query Interface"]
    end
    
    subgraph "Attack Evaluation"
        SuccessCheck["Attack Success Checker"]
        SemanticPreserve["Semantic Preservation Validator"]
        OutputText["Adversarial Text Output"]
    end
    
    TextInput --> Tokenizer
    Tokenizer --> CharSeq
    CharSeq --> AttackSelector
    
    AttackSelector --> GradientBased
    AttackSelector --> HeuristicBased  
    AttackSelector --> RandomBased
    
    GradientBased --> CharSubstitution
    HeuristicBased --> PunctInsertion
    HeuristicBased --> VisualLookalike
    RandomBased --> TypoGenerator
    
    CharSubstitution --> ModelAPI
    PunctInsertion --> ModelAPI
    VisualLookalike --> ModelAPI
    TypoGenerator --> ModelAPI
    
    ModelAPI --> GradientQuery
    ModelAPI --> ScoreQuery
    ModelAPI --> DecisionQuery
    
    GradientQuery --> SuccessCheck
    ScoreQuery --> SuccessCheck
    DecisionQuery --> SuccessCheck
    
    SuccessCheck --> SemanticPreserve
    SemanticPreserve --> OutputText
```

**Character-level Attack Implementation Architecture**

Sources: [README.md:113-131]()

## Key Research Contributions

### Foundational Frameworks

**deepWordBug** (`QData/deepWordBug`) established the foundational approach for character-level black-box attacks through:
- Character insertion and deletion strategies
- Score-based optimization for character position selection
- Iterative perturbation refinement

**adversarial-nmt** (`jebivid/adversarial-nmt`) introduced gradient-based character-level attacks for neural machine translation:
- Character-level gradient computation
- Targeted character substitution based on gradient magnitude
- Character-level beam search for optimal perturbations

### Visual and Typographic Attacks

**naacl2019-like-humans-visual-attacks** (`UKPLab/naacl2019-like-humans-visual-attacks`) pioneered visual similarity attacks:
- Unicode lookalike character databases
- Human-perception-based character similarity metrics
- Cross-lingual character confusion matrices

### Modern Approaches

**Charmer** (`LIONS-EPFL/Charmer`) represents the current state-of-the-art with:
- Multi-knowledge-level attack capabilities (`gradient`, `score`, `blind`)
- Advanced character substitution algorithms
- Optimized perturbation budgets

**Punctuation-level attacks** focus on minimal perturbation strategies:
- Single punctuation mark insertion/modification
- Punctuation position optimization
- Cross-task transferability analysis

Sources: [README.md:113-131]()

## Integration with Attack Pipeline

Character-level attacks integrate with the broader TAAD research ecosystem through standardized interfaces and evaluation metrics defined in the foundational toolkits documented in [Toolkits and Frameworks](#2.1).

The attacks support various downstream applications including robustness evaluation ([Evaluation and Benchmarks](#2.6)), defense mechanism testing ([Defense Mechanisms](#2.4)), and certified robustness analysis ([Certified Robustness](#2.5)).

Sources: [README.md:29-33](), [README.md:42-147]()

---

