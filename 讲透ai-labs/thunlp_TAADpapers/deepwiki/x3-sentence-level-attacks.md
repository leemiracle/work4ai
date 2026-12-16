<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · extra page Sentence-level Attacks · fetched 2026-11-19 -->

# Sentence-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers adversarial attacks that operate at the sentence level of granularity, focusing on perturbations that modify entire sentences through paraphrasing, syntactic restructuring, and semantic manipulation techniques. These attacks represent one of the four primary perturbation levels in the TAAD taxonomy.

For information about attacks at other granularities, see [Word-level Attacks](#2.3.2), [Character-level Attacks](#2.3.3), and [Multi-level Attacks](#2.3.4). For the broader classification framework, see [Classification Framework](#3).

## Attack Classification and Knowledge Taxonomy

Sentence-level attacks in the repository are classified using a dual-axis system that categorizes both the perturbation method and the attacker's knowledge of the target model.

### Knowledge Level Classification

```mermaid
graph TD
    A["Sentence-level Attacks"] --> B["gradient/white"]
    A --> C["score"]
    A --> D["decision"] 
    A --> E["blind"]
    
    B --> B1["Full model access<br/>Gradients available"]
    C --> C1["Output scores available<br/>No gradient access"]
    D --> D1["Binary decisions only<br/>No score information"]
    E --> E1["No model access<br/>Black-box scenarios"]
    
    B1 --> B2["T3 Tree-Autoencoder<br/>Grey-box Defense<br/>MALCOM generation"]
    C1 --> C2["CAT-Gen controlled generation<br/>Human-in-loop QA<br/>Adversarial regularization"]
    D1 --> D2["SEARS debugging rules<br/>Robust comprehension<br/>Natural adversaries"]
    E1 --> E2["Statistical bias analysis<br/>Paraphrase generation<br/>PAWS word scrambling"]
```

Sources: [README.md:44-45](), [README.md:46-65]()

## Sentence-level Perturbation Methodologies

The repository contains multiple approaches to sentence-level adversarial generation, each targeting different aspects of semantic and syntactic manipulation.

```mermaid
flowchart TB
    subgraph "Repository Structure"
        README["README.md"] --> SLA["Section 2.1<br/>Sentence-level Attack"]
        SLA --> Papers["19 research papers<br/>Lines 47-64"]
    end
    
    subgraph "Attack Categories"
        PARA["Paraphrasing Methods"]
        SYNT["Syntactic Control"]
        TREE["Tree-based Generation"]
        SCRAM["Word Scrambling"]
    end
    
    subgraph "Technical Approaches"
        PARA --> PARA1["SCPN Networks<br/>Controlled paraphrase"]
        PARA --> PARA2["Question paraphrasing<br/>SQuAD robustness"]
        
        SYNT --> SYNT1["CAT-Gen framework<br/>Controlled generation"]
        SYNT --> SYNT2["Syntactic constraints<br/>Parse tree manipulation"]
        
        TREE --> TREE1["T3 autoencoder<br/>Targeted attacks"]
        TREE --> TREE2["Structure preservation<br/>Semantic similarity"]
        
        SCRAM --> SCRAM1["PAWS dataset<br/>Adversarial word order"]
        SCRAM --> SCRAM2["Natural paraphrases<br/>Human evaluation"]
    end
    
    README --> PARA
    README --> SYNT
    README --> TREE 
    README --> SCRAM
```

Sources: [README.md:46-65]()

## Technical Implementation Framework

The sentence-level attacks leverage various computational approaches, from neural network architectures to rule-based systems.

### Attack Generation Pipeline

```mermaid
sequenceDiagram
    participant Input as "Original Sentence"
    participant Analyzer as "Semantic Analyzer"
    participant Generator as "Perturbation Generator"
    participant Validator as "Constraint Validator"
    participant Output as "Adversarial Sentence"
    
    Input->>Analyzer: "Parse syntax and semantics"
    Analyzer->>Generator: "Extract modification targets"
    
    alt Paraphrasing Approach
        Generator->>Generator: "Apply SCPN networks"
        Note over Generator: "Lines 61-62 README.md"
    else Tree-based Approach  
        Generator->>Generator: "Use T3 autoencoder"
        Note over Generator: "Lines 51-52 README.md"
    else Rule-based Approach
        Generator->>Generator: "Apply SEARS rules"
        Note over Generator: "Lines 58-59 README.md"
    end
    
    Generator->>Validator: "Check semantic preservation"
    Validator->>Output: "Validated adversarial example"
```

Sources: [README.md:51-52](), [README.md:58-59](), [README.md:61-62]()

## Research Evolution and Methodological Trends

The sentence-level attack research in the repository shows clear evolution from 2017 to 2021, with increasing sophistication in both attack methods and evaluation frameworks.

| Year | Key Contributions | Knowledge Level | Technical Approach |
|------|------------------|----------------|-------------------|
| 2017 | Adversarial SQuAD examples | `score` `decision` `blind` | Rule-based perturbations |
| 2018 | SCPN controlled paraphrases | `blind` | Neural paraphrase networks |
| 2018 | SEARS debugging rules | `decision` | Semantic equivalence rules |
| 2019 | PAWS word scrambling | `blind` | Dataset-based evaluation |
| 2020 | T3 tree-autoencoder | `gradient` | Structured generation |
| 2021 | Statistical bias analysis | `blind` | Model behavior analysis |

Sources: [README.md:63-64](), [README.md:61-62](), [README.md:58-59](), [README.md:56-57](), [README.md:51-52](), [README.md:47-48]()

## Integration with Repository Maintenance

The sentence-level attack papers are automatically tracked and counted through the repository's maintenance infrastructure.

```mermaid
graph LR
    subgraph "Maintenance System"
        COUNTER["count_paper_number.py"]
        README_SEC["README.md Section 2.1"]
        METADATA["Paper metadata extraction"]
    end
    
    subgraph "Sentence Attack Data"
        PAPERS["19 papers total"]
        LABELS["Knowledge level tags"]
        CITATIONS["PDF and code links"]
    end
    
    COUNTER --> README_SEC
    README_SEC --> PAPERS
    PAPERS --> LABELS
    PAPERS --> CITATIONS
    METADATA --> LABELS
    
    README_SEC --> COUNT["Lines 47-64<br/>Sentence-level section"]
```

Sources: [README.md:18](), [README.md:46-65]()

## Relationship to Defense and Evaluation

Sentence-level attacks directly inform defensive strategies and evaluation methodologies documented elsewhere in the repository.

```mermaid
flowchart TD
    subgraph "Attack Research"
        SLA["Sentence-level Attacks<br/>Section 2.1"]
        METHODS["Paraphrasing methods<br/>Syntactic control<br/>Tree generation"]
    end
    
    subgraph "Defense Research" 
        DEF["Defense Papers<br/>Section 3"]
        ROBUST["Robustness training<br/>Adversarial examples"]
    end
    
    subgraph "Evaluation Framework"
        BENCH["Benchmark & Evaluation<br/>Section 5"] 
        METRICS["Semantic preservation<br/>Attack success rates"]
    end
    
    SLA --> DEF
    METHODS --> ROBUST
    SLA --> BENCH
    METHODS --> METRICS
    
    DEF -.-> SLA
    BENCH -.-> SLA
```

Sources: [README.md:22](), [README.md:24](), [README.md:46-65]()

---

