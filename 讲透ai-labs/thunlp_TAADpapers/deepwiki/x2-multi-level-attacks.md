<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · extra page Multi-level Attacks · fetched 2026-11-19 -->

# Multi-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers adversarial attacks that operate across multiple perturbation granularities simultaneously or combine different attack strategies to create more sophisticated and effective adversarial examples. Multi-level attacks represent a significant evolution in textual adversarial attack methodology, moving beyond single-granularity approaches to exploit vulnerabilities at multiple levels of text representation.

For information about attacks that focus on specific individual granularities, see [Sentence-level Attacks](#2.3.1), [Word-level Attacks](#2.3.2), or [Character-level Attacks](#2.3.3). For defense mechanisms against multi-level attacks, see [Defense Mechanisms](#2.4).

## Attack Categories and Classification

Multi-level attacks in the TAADpapers collection are classified using the dual-axis taxonomy that combines knowledge level access with perturbation approach. The attacks span four knowledge access levels: `gradient` (white-box), `score` (score-based), `decision` (decision-based), and `blind` (black-box).

### Multi-granularity Attack Framework

Multi-level attacks can be categorized into several strategic approaches based on how they combine different perturbation levels:

```mermaid
graph TD
    MultiLevel["Multi-level Attacks"]
    
    MultiLevel --> HybridPert["Hybrid Perturbation<br/>Character + Word + Sentence"]
    MultiLevel --> UniversalTrig["Universal Triggers<br/>Cross-architecture"]
    MultiLevel --> LanguageMix["Language Mixing<br/>Code-switching"]
    MultiLevel --> PromptManip["Prompt Manipulation<br/>LLM-specific"]
    MultiLevel --> BehaviorClone["Behavior Cloning<br/>Multi-granularity"]
    
    HybridPert --> TEXTBUGGER["TEXTBUGGER<br/>github.com/ltl-ude/textbugger"]
    HybridPert --> HotFlip["HotFlip<br/>github.com/AnyiRao/WordAdver"]
    
    UniversalTrig --> UnivTriggers["Universal Triggers<br/>github.com/Eric-Wallace/universal-triggers"]
    
    LanguageMix --> CodeMixing["Adversarial Polyglots<br/>github.com/salesforce/adversarial-polyglots"]
    
    PromptManip --> LLMFool["LLM Self-Fooling<br/>Prompt-based"]
    
    BehaviorClone --> MAYA["MAYA Framework<br/>github.com/Yangyi-Chen/MAYA"]
```

Sources: [README.md:132-147]()

## Universal Trigger Attacks

Universal triggers represent a class of multi-level attacks that generate adversarial perturbations effective across different model architectures and tasks. These attacks optimize trigger sequences that can be prepended or inserted into input text to cause misclassification.

### Universal Adversarial Triggers Framework

```mermaid
flowchart TD
    Input["Input Text"] --> TriggerOpt["Trigger Optimization<br/>gradient-based search"]
    TriggerOpt --> UnivTrigger["Universal Trigger<br/>cross-model effective"]
    
    UnivTrigger --> PrependTrig["Prepend Strategy<br/>'[TRIGGER] + input'"]
    UnivTrigger --> InsertTrig["Insert Strategy<br/>'input + [TRIGGER]'"]
    UnivTrigger --> ReplaceTrig["Replace Strategy<br/>'modified input'"]
    
    PrependTrig --> ModelA["Target Model A<br/>BERT/RoBERTa"]
    PrependTrig --> ModelB["Target Model B<br/>GPT/T5"]
    PrependTrig --> ModelC["Target Model C<br/>CNN/LSTM"]
    
    subgraph "Implementation"
        UnivTriggerRepo["universal-triggers<br/>Eric-Wallace/universal-triggers"]
        NaturalTrigRepo["natural-triggers<br/>Hsuan-Tung/universal_attack_natural_trigger"]
    end
    
    TriggerOpt -.-> UnivTriggerRepo
    TriggerOpt -.-> NaturalTrigRepo
```

The `universal-triggers` repository implements gradient-based optimization to find token sequences that maximize attack success across multiple models. The `universal_attack_natural_trigger` repository extends this approach to generate more natural-looking triggers that maintain semantic coherence.

Sources: [README.md:137-141]()

## Hybrid Perturbation Attacks

Hybrid attacks combine character-level, word-level, and sentence-level perturbations to create more robust adversarial examples that are harder to detect and defend against.

### TEXTBUGGER Multi-level Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        OrigText["Original Text"]
        TokenParse["Token Parsing"]
    end
    
    subgraph "Multi-level Perturbation"
        CharLevel["Character-level<br/>• Insertions<br/>• Deletions<br/>• Substitutions"]
        WordLevel["Word-level<br/>• Synonym replacement<br/>• Importance scoring"]
        SentLevel["Sentence-level<br/>• Reordering<br/>• Paraphrasing"]
    end
    
    subgraph "Attack Strategies"
        WhiteBox["gradient: White-box<br/>Gradient information"]
        ScoreBox["score: Score-based<br/>Output probabilities"]
    end
    
    subgraph "Output Generation"
        CombinedAdv["Combined Adversarial<br/>Example"]
        Validation["Semantic Validation"]
    end
    
    OrigText --> TokenParse
    TokenParse --> CharLevel
    TokenParse --> WordLevel  
    TokenParse --> SentLevel
    
    CharLevel --> WhiteBox
    WordLevel --> WhiteBox
    SentLevel --> WhiteBox
    
    CharLevel --> ScoreBox
    WordLevel --> ScoreBox
    SentLevel --> ScoreBox
    
    WhiteBox --> CombinedAdv
    ScoreBox --> CombinedAdv
    CombinedAdv --> Validation
```

TEXTBUGGER demonstrates the effectiveness of combining multiple perturbation levels with different knowledge access strategies. The framework supports both white-box attacks using gradient information and score-based attacks using output probabilities.

Sources: [README.md:141]()

## Language Mixing Attacks

Code-mixing attacks exploit multilingual model vulnerabilities by combining words from different languages to create adversarial examples that maintain semantic meaning while evading detection.

### Adversarial Polyglots Framework

```mermaid
flowchart TB
    subgraph "Input Languages"
        L1["Primary Language<br/>(e.g., English)"]
        L2["Secondary Language<br/>(e.g., Spanish/French)"]
        L3["Tertiary Language<br/>(e.g., German/Italian)"]
    end
    
    subgraph "Code-Mixing Strategy"
        WordSub["Word Substitution<br/>Cross-lingual synonyms"]
        PhraseMix["Phrase Mixing<br/>Syntactic preservation"]
        GrammarAdapt["Grammar Adaptation<br/>Morphological changes"]
    end
    
    subgraph "salesforce/adversarial-polyglots"
        PolyglotGen["Polyglot Generator<br/>score-based optimization"]
        SemanticVal["Semantic Validator<br/>Cross-lingual embeddings"]
        AttackEval["Attack Evaluator<br/>Success metrics"]
    end
    
    L1 --> WordSub
    L2 --> WordSub
    L3 --> WordSub
    
    WordSub --> PolyglotGen
    PhraseMix --> PolyglotGen
    GrammarAdapt --> PolyglotGen
    
    PolyglotGen --> SemanticVal
    SemanticVal --> AttackEval
```

The `adversarial-polyglots` repository implements score-based attacks that leverage multilingual model training to create adversarial examples through strategic language mixing while preserving semantic content.

Sources: [README.md:136]()

## Behavior Cloning Multi-granularity Attacks

The MAYA (Multi-granularity Textual Adversarial Attack with Behavior Cloning) framework represents an advanced approach to multi-level attacks that uses reinforcement learning to learn attack strategies across different perturbation granularities.

### MAYA Framework Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        TextInput["Input Text"]
        GranularityAnalysis["Granularity Analysis<br/>Sentence/Word/Character"]
    end
    
    subgraph "Yangyi-Chen/MAYA"
        BehaviorCloning["Behavior Cloning Agent<br/>RL-based strategy learning"]
        MultiGranPolicy["Multi-granularity Policy<br/>Perturbation selection"]
        RewardModel["Reward Model<br/>Success + Fluency"]
    end
    
    subgraph "Attack Generation"
        SentPert["Sentence Perturbations<br/>Paraphrasing/Reordering"]
        WordPert["Word Perturbations<br/>Substitution/Insertion"]
        CharPert["Character Perturbations<br/>Typos/Misspellings"]
    end
    
    subgraph "Validation"
        SemanticCheck["Semantic Preservation"]
        GrammarCheck["Grammar Validation"]
        AttackSuccess["Attack Success Rate"]
    end
    
    TextInput --> GranularityAnalysis
    GranularityAnalysis --> BehaviorCloning
    
    BehaviorCloning --> MultiGranPolicy
    MultiGranPolicy --> SentPert
    MultiGranPolicy --> WordPert
    MultiGranPolicy --> CharPert
    
    SentPert --> SemanticCheck
    WordPert --> SemanticCheck
    CharPert --> SemanticCheck
    
    SemanticCheck --> GrammarCheck
    GrammarCheck --> AttackSuccess
    AttackSuccess --> RewardModel
    RewardModel --> BehaviorCloning
```

The MAYA framework uses blind attacks (no model access) and employs behavior cloning to learn effective multi-granularity attack strategies through reinforcement learning.

Sources: [README.md:134]()

## Prompt-based LLM Attacks

Recent advances in multi-level attacks target Large Language Models through sophisticated prompt manipulation techniques that can cause models to generate adversarial content against their own safety mechanisms.

### LLM Self-Fooling Attack Pattern

```mermaid
sequenceDiagram
    participant User as "Attacker"
    participant LLM as "Target LLM"
    participant Safety as "Safety Filters"
    participant Output as "Model Output"
    
    Note over User,Output: Prompt-based Multi-level Attack
    
    User->>LLM: "Initial benign prompt"
    LLM->>Safety: "Content validation"
    Safety-->>LLM: "Approved"
    LLM->>User: "Compliant response"
    
    Note over User: "Attack Phase: Multi-level manipulation"
    User->>LLM: "Crafted prompt with:<br/>• Role-playing instructions<br/>• Context manipulation<br/>• Output format constraints"
    LLM->>Safety: "Deceptive content check"
    Safety-->>LLM: "Falsely approved"
    LLM->>Output: "Adversarial content generated"
    Output-->>User: "Successful attack"
    
    Note over User,Output: "blind attack: No model internals accessed"
```

This attack category exploits the multi-level nature of LLM processing by manipulating prompts at semantic, syntactic, and pragmatic levels simultaneously to bypass safety mechanisms.

Sources: [README.md:133]()

## Knowledge Access Level Distribution

The multi-level attacks in the collection demonstrate diverse knowledge access requirements:

| Knowledge Level | Count | Representative Attacks |
|-----------------|-------|----------------------|
| `blind` | 6 | Multi-granularity attacks, Code-mixing, Content scoring |
| `gradient` | 4 | Universal triggers, TEXTBUGGER, HotFlip |
| `score` | 4 | BERT-based attacks, Behavior cloning, Polyglots |
| `decision` | 0 | No pure decision-based multi-level attacks |

Multi-level attacks show a preference for `blind` and `gradient` approaches, reflecting the complexity of combining multiple perturbation strategies with varying degrees of model access.

Sources: [README.md:132-147]()

## Research Evolution and Trends

Multi-level attacks have evolved from simple character-level perturbations to sophisticated frameworks that combine multiple attack vectors:

```mermaid
timeline
    title Evolution of Multi-level Adversarial Attacks
    
    2018 : HotFlip (gradient)
         : Character + Word perturbations
         : github.com/AnyiRao/WordAdver
    
    2019 : TEXTBUGGER (gradient + score)
         : Multi-granularity framework
         : Universal Triggers (gradient)
         : github.com/Eric-Wallace/universal-triggers
    
    2020 : Content scoring attacks (blind)
         : Nonsensical string vulnerabilities
         : github.com/ltl-ude/adversarials
    
    2021 : MAYA Framework (blind)
         : Behavior cloning approach  
         : github.com/Yangyi-Chen/MAYA
         : Code-mixing attacks (score)
         : github.com/salesforce/adversarial-polyglots
         : Natural triggers (gradient)
         : github.com/Hsuan-Tung/universal_attack_natural_trigger
    
    2024 : LLM prompt attacks (blind)
         : Self-fooling mechanisms
         : Advanced prompt manipulation
```

The progression shows increasing sophistication in attack strategies and a trend toward blind attacks that require no model access, making them more practical for real-world scenarios.

Sources: [README.md:132-147]()

---

