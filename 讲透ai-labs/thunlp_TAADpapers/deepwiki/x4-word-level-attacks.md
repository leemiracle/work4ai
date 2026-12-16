<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · extra page Word-level Attacks · fetched 2026-11-19 -->

# Word-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the word-level adversarial attack research section within the TAADpapers repository, focusing on attacks that manipulate individual words to compromise NLP model performance. Word-level attacks represent the most extensively researched category of textual adversarial attacks, involving techniques such as synonym substitution, word replacement, and lexical manipulation strategies.

For information about attacks at other granularities, see [Sentence-level Attacks](#2.3.1), [Character-level Attacks](#2.3.3), and [Multi-level Attacks](#2.3.4). For broader context on the attack classification framework, see [Classification Framework](#3).

## Research Scope and Organization

Word-level attacks operate by modifying individual words within text while attempting to preserve semantic meaning and grammatical correctness. This attack category contains the largest collection of research papers in the repository, reflecting the significant academic focus on word-level perturbations as a primary vector for adversarial examples in NLP.

The word-level attack section is organized within the main README.md structure under section 2.2, spanning from recent 2025 publications back to foundational 2016 research. Each paper entry includes knowledge level classifications and links to implementations.

**Word-level Attack Research Coverage**
```mermaid
graph TB
    subgraph "README.md Structure"
        WLA["2.2 Word-level Attack<br/>Lines 66-111"]
        COUNT["count_paper_number.py<br/>Paper Counting"]
    end
    
    subgraph "Attack Categories"
        CONF["Confidence Elicitation"]
        HYBRID["Hybrid Optimization"]
        GRAD["Gradient-based"]
        QUERY["Query-efficient"]
        BAYES["Bayesian Optimization"]
        SYN["Synonym Substitution"]
        HARD["Hard-label"]
    end
    
    subgraph "Knowledge Levels"
        GRADIENT["gradient/white"]
        SCORE["score"]
        DECISION["decision"] 
        BLIND["blind"]
    end
    
    WLA --> CONF
    WLA --> HYBRID
    WLA --> GRAD
    WLA --> QUERY
    WLA --> BAYES
    WLA --> SYN
    WLA --> HARD
    
    CONF --> SCORE
    HYBRID --> DECISION
    GRAD --> GRADIENT
    QUERY --> SCORE
    BAYES --> SCORE
    SYN --> GRADIENT
    HARD --> DECISION
    
    COUNT --> WLA
```

Sources: [README.md:66-111](), [README.md:44-44]()

## Knowledge Level Classification System

The word-level attack papers follow the repository's four-tier knowledge classification system, indicating how much information the attack model possesses about the target victim model. This classification appears as labels attached to each paper entry.

**Knowledge Level Distribution in Word-level Attacks**
```mermaid
graph LR
    subgraph "Attack Knowledge Taxonomy"
        GRAD_LABEL["gradient<br/>(white-box)"]
        SCORE_LABEL["score<br/>(output scores)"]
        DEC_LABEL["decision<br/>(output only)"]
        BLIND_LABEL["blind<br/>(no information)"]
    end
    
    subgraph "Example Papers by Knowledge Level"
        GRAD_PAPERS["Gradient-based Adversarial Attacks<br/>SemAttack<br/>HotFlip<br/>Universal Adversarial Attacks"]
        SCORE_PAPERS["BERT-ATTACK<br/>BAE<br/>TextFooler<br/>Seq2Sick<br/>Query-efficient Attacks"]
        DEC_PAPERS["TextHacker<br/>TextHoaxer<br/>Hard-label Attack<br/>Reinforced Generation"]
        BLIND_PAPERS["Adversarial Stylometry<br/>Breaking NLI Systems<br/>Expanding to Chinese"]
    end
    
    GRAD_LABEL --> GRAD_PAPERS
    SCORE_LABEL --> SCORE_PAPERS  
    DEC_LABEL --> DEC_PAPERS
    BLIND_LABEL --> BLIND_PAPERS
```

Sources: [README.md:44-44](), [README.md:67-111]()

## Attack Methodologies Taxonomy

Word-level attacks employ diverse methodologies ranging from simple synonym replacement to sophisticated optimization algorithms. The following taxonomy captures the primary technical approaches used in the research.

| Methodology Category | Key Techniques | Representative Papers | Knowledge Levels |
|---------------------|----------------|----------------------|------------------|
| **Synonym Substitution** | WordNet synonyms, embedding similarity | TextFooler, PWWS, Genetic Algorithm | `score`, `gradient` |
| **Optimization-based** | PSO, Bayesian optimization, reinforcement learning | SememePSO-Attack, Bayesian Optimization, Reinforced Generation | `score`, `decision` |
| **Gradient-guided** | Gradient information, saliency maps | Gradient-based Attacks, HotFlip | `gradient` |
| **Query-efficient** | Minimal query strategies, transfer learning | Query Efficient Attacks, Hard-label methods | `score`, `decision` |
| **Semantic-preserving** | Contextual embeddings, semantic constraints | BERT-ATTACK, BAE, SemAttack | `score`, `gradient` |
| **Cross-lingual** | Language adaptation, multilingual models | Expanding to Chinese, Universal attacks | `decision`, `blind` |

**Word-level Attack Technical Pipeline**
```mermaid
flowchart TD
    INPUT["Original Text Input"]
    
    subgraph "Word Selection"
        SALIENCY["Saliency Calculation"]
        IMPORTANCE["Importance Scoring"]
        GRADIENT["Gradient Analysis"]
    end
    
    subgraph "Substitution Generation"
        SYNONYM["Synonym Lookup"]
        EMBEDDING["Embedding Similarity"]
        MLM["Masked Language Model"]
        CONTEXTUAL["Contextual Replacement"]
    end
    
    subgraph "Optimization Strategy"
        PSO["Particle Swarm<br/>SememePSO-Attack"]
        BAYES["Bayesian Optimization<br/>DiscreteBlockBayesAttack"]
        GENETIC["Genetic Algorithm<br/>Alzantot et al."]
        GREEDY["Greedy Search<br/>TextFooler"]
    end
    
    subgraph "Constraint Checking"
        SEMANTIC["Semantic Similarity"]
        GRAMMAR["Grammar Checking"]
        FLUENCY["Fluency Validation"]
    end
    
    OUTPUT["Adversarial Example"]
    
    INPUT --> SALIENCY
    INPUT --> IMPORTANCE
    INPUT --> GRADIENT
    
    SALIENCY --> SYNONYM
    IMPORTANCE --> EMBEDDING
    GRADIENT --> MLM
    
    SYNONYM --> PSO
    EMBEDDING --> BAYES
    MLM --> GENETIC
    CONTEXTUAL --> GREEDY
    
    PSO --> SEMANTIC
    BAYES --> GRAMMAR
    GENETIC --> FLUENCY
    GREEDY --> SEMANTIC
    
    SEMANTIC --> OUTPUT
    GRAMMAR --> OUTPUT
    FLUENCY --> OUTPUT
```

Sources: [README.md:92-92](), [README.md:74-74](), [README.md:87-87](), [README.md:97-97]()

## Research Evolution Timeline

The word-level attack research has evolved significantly from early simple perturbation methods to sophisticated optimization-based approaches. The timeline shows increasing complexity and effectiveness of attack strategies.

**Word-level Attack Research Evolution**
```mermaid
timeline
    title Word-level Attack Research Development
    
    section Early Foundations (2016-2018)
        2016 : Crafting Adversarial Input Sequences<br/>Papernot et al.
             : First RNN adversarial examples
        
        2018 : Deep Text Classification Fooled<br/>Liang et al.
             : HotFlip White-Box Attacks<br/>Ebrahimi et al.
             : Generating Natural Adversarial Examples<br/>Alzantot et al.
             : Breaking NLI Systems<br/>Glockner et al.
    
    section Methodology Development (2019-2020)
        2019 : PWWS Probability Weighted<br/>Ren et al.
             : Fluent Adversarial Examples<br/>Zhang et al.
             : Universal Adversarial Attacks<br/>Behjati et al.
        
        2020 : TextFooler Strong Baseline<br/>Jin et al.
             : BERT-ATTACK Using BERT<br/>Li et al.
             : BAE BERT-based Examples<br/>Garg et al.
             : SememePSO Combinatorial<br/>Zang et al.
    
    section Advanced Techniques (2021-2023)
        2021 : Contextualized Perturbation<br/>Li et al.
             : Query Efficient Attacks<br/>Maheswary et al.
             : Gradient-based Transformers<br/>Guo et al.
        
        2022 : TextHacker Hard-label<br/>Yu et al.
             : Bayesian Optimization<br/>Lee et al.
             : SemAttack Semantic Spaces<br/>Wang et al.
        
        2023 : ATGSL Search and Learning<br/>Li et al.
             : T-PGD Gradient-based<br/>Yuan et al.
    
    section Recent Developments (2024-2025)
        2024 : HyGloadAttack Hybrid<br/>Liu et al.
        
        2025 : Confidence Elicitation<br/>Formento et al.
```

Sources: [README.md:67-111]()

## Implementation and Maintenance

The word-level attack section is maintained within the main README.md file structure and tracked by the paper counting utility. The section follows consistent formatting patterns for easy maintenance and automated processing.

**Repository Maintenance Structure**
```mermaid
graph TB
    subgraph "README.md Organization"
        HEADER["### 2.2 Word-level Attack<br/>Line 66"]
        ENTRIES["Paper Entries<br/>Lines 67-111"]
        FORMAT["Numbered List Format<br/>1. **Title**. *Authors*. Conference Year."]
    end
    
    subgraph "count_paper_number.py Integration"
        COUNTER["count_paper_number.py"]
        PARSE["Section Parsing"]
        COUNT_FUNC["Paper Counting Logic"]
        STATS["Statistics Generation"]
    end
    
    subgraph "Paper Entry Components"
        TITLE["Paper Title"]
        AUTHORS["Author List"]
        VENUE["Publication Venue"]
        LABELS["Knowledge Labels"]
        LINKS["PDF and Code Links"]
    end
    
    HEADER --> ENTRIES
    ENTRIES --> FORMAT
    
    COUNTER --> PARSE
    PARSE --> COUNT_FUNC
    COUNT_FUNC --> STATS
    
    FORMAT --> TITLE
    FORMAT --> AUTHORS
    FORMAT --> VENUE
    FORMAT --> LABELS
    FORMAT --> LINKS
    
    ENTRIES --> COUNTER
```

The word-level attack section contains approximately 45+ papers, making it the largest single category in the attack papers section. Each entry follows the standardized format: numbered list item with title, authors, venue, year, knowledge level labels, and resource links.

Sources: [README.md:66-111](), [count_paper_number.py:1-50]()

## Key Research Themes

### Synonym-based Attacks
Traditional approaches using lexical databases like WordNet or embedding similarity to find word replacements while preserving meaning. Examples include PWWS and early genetic algorithm approaches.

### Neural Model-based Attacks  
Leveraging pre-trained language models (BERT, GPT) to generate contextually appropriate substitutions. BERT-ATTACK and BAE represent this category.

### Optimization-driven Methods
Sophisticated algorithms treating adversarial example generation as an optimization problem. SememePSO-Attack uses particle swarm optimization, while Bayesian optimization methods provide query-efficient solutions.

### Hard-label Scenarios
Attacks designed for limited-information settings where only final predictions are available. TextHacker and TextHoaxer exemplify this constrained attack scenario.

### Cross-lingual Extensions
Adaptation of English attack methods to other languages, particularly Chinese, expanding the global applicability of adversarial techniques.

Sources: [README.md:67-111]()

---

