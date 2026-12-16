<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · page 2 Research Domain Organization · fetched 2026-11-19 -->

# Research Domain Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how Textual Adversarial Attack and Defense (TAAD) research is structured and categorized within the TAADpapers collection. It covers the hierarchical taxonomy of research areas, the dual-axis classification framework, and how these conceptual organizations map to the repository's file structure.

For information about the practical implementation tools, see [Toolkits and Frameworks](#2.1). For details about specific attack categories, see [Adversarial Attack Research](#2.3).

## Research Taxonomy Structure

The TAADpapers repository organizes TAAD research into a hierarchical taxonomy with six primary research domains, each serving a distinct role in the research ecosystem.

```mermaid
graph TD
    Root["TAADpapers Collection"] 
    
    Toolkits["0. Toolkits<br/>Implementation Frameworks"]
    Surveys["1. Survey Papers<br/>Literature Reviews"] 
    Attacks["2. Attack Papers<br/>Adversarial Techniques"]
    Defense["3. Defense Papers<br/>Countermeasures"]
    Certified["4. Certified Robustness<br/>Mathematical Guarantees"]
    Benchmark["5. Benchmark and Evaluation<br/>Assessment Methods"]
    Other["6. Other Papers<br/>Miscellaneous Research"]
    
    Root --> Toolkits
    Root --> Surveys  
    Root --> Attacks
    Root --> Defense
    Root --> Certified
    Root --> Benchmark
    Root --> Other
    
    Surveys --> Toolkits
    Toolkits --> Attacks
    Attacks --> Defense
    Defense --> Certified
    Attacks --> Benchmark
    Defense --> Benchmark
    Certified --> Benchmark
```

**Research Flow Dependencies**
The taxonomy reflects the natural progression of TAAD research: surveys provide foundational knowledge, toolkits enable implementation, attacks drive defense development, defenses motivate certified robustness research, and benchmarking validates all approaches.

Sources: [README.md:13-27]()

## Attack Perturbation Level Classification

The attack papers section uses a four-level perturbation taxonomy that categorizes adversarial techniques by the granularity of text modification.

```mermaid
graph LR
    AttackPapers["2. Attack Papers"]
    
    SentLevel["2.1 Sentence-level Attack<br/>Paraphrasing & Restructuring"]
    WordLevel["2.2 Word-level Attack<br/>Synonym Substitution"]  
    CharLevel["2.3 Char-level Attack<br/>Character Manipulation"]
    MultiLevel["2.4 Multi-level Attack<br/>Combined Approaches"]
    
    AttackPapers --> SentLevel
    AttackPapers --> WordLevel
    AttackPapers --> CharLevel
    AttackPapers --> MultiLevel
    
    SentLevel -.-> WordLevel
    WordLevel -.-> CharLevel
    CharLevel -.-> MultiLevel
```

**Perturbation Granularity Hierarchy**
- **Sentence-level**: Semantic-preserving transformations at sentence boundaries
- **Word-level**: Lexical substitutions maintaining semantic similarity  
- **Character-level**: Typography-based modifications and insertions
- **Multi-level**: Hybrid approaches combining multiple granularities

Sources: [README.md:17-21](), [README.md:46-146]()

## Knowledge Level Classification System

Each attack paper is tagged with knowledge level indicators that specify the attacker's access to the victim model.

```mermaid
graph TB
    subgraph "Knowledge Access Levels"
        Gradient["gradient/white<br/>Full Model Access<br/>Gradients + Weights + Architecture"]
        Score["score<br/>Output Scores<br/>Decision + Confidence Values"] 
        Decision["decision<br/>Hard Labels Only<br/>Binary/Multi-class Output"]
        Blind["blind<br/>No Model Access<br/>Input-Output Pairs Only"]
    end
    
    Gradient --> Score
    Score --> Decision  
    Decision --> Blind
    
    subgraph "Attack Complexity"
        High["High Complexity<br/>White-box Methods"]
        Medium["Medium Complexity<br/>Query-based Methods"]
        Low["Low Complexity<br/>Black-box Methods"] 
    end
    
    Gradient -.-> High
    Score -.-> Medium
    Decision -.-> Medium
    Blind -.-> Low
```

**Access Level Definitions**
The knowledge taxonomy ranges from complete model transparency (`gradient`) to complete opacity (`blind`), enabling systematic comparison of attack feasibility across different threat models.

Sources: [README.md:44]()

## Repository Structure Mapping

The conceptual research organization directly maps to the README.md file structure and supporting utilities.

```mermaid
graph TD
    subgraph "File System"
        ReadmeMd["README.md<br/>Main Content Database"]
        CountScript["count_paper_number.py<br/>Validation Utility"]
        License["LICENSE<br/>Legal Framework"]
    end
    
    subgraph "README.md Sections" 
        Section0["Lines 29-33: Toolkits"]
        Section1["Lines 35-40: Survey Papers"]
        Section2["Lines 42-146: Attack Papers"] 
        Section3["Lines 148-181: Defense Papers"]
        Section4["Lines 184-198: Certified Robustness"]
        Section5["Lines 201-216: Benchmark Evaluation"]
        Section6["Lines 218-225: Other Papers"]
    end
    
    ReadmeMd --> Section0
    ReadmeMd --> Section1
    ReadmeMd --> Section2
    ReadmeMd --> Section3
    ReadmeMd --> Section4
    ReadmeMd --> Section5
    ReadmeMd --> Section6
    
    CountScript --> ReadmeMd
```

**File Structure Integration**
The `count_paper_number.py` script validates the organization by parsing section headers and counting papers within each research domain, ensuring taxonomic integrity.

Sources: [README.md:1-235](), [count_paper_number.py]()

## Dual-Axis Classification Framework  

The repository implements a comprehensive classification system that cross-references perturbation levels with knowledge access levels.

```mermaid
graph LR
    subgraph "Classification Matrix"
        subgraph "Sentence Level"
            S_G["gradient"]
            S_C["score"] 
            S_D["decision"]
            S_B["blind"]
        end
        
        subgraph "Word Level"
            W_G["gradient"]
            W_C["score"]
            W_D["decision"] 
            W_B["blind"]
        end
        
        subgraph "Char Level"
            C_G["gradient"]
            C_C["score"]
            C_D["decision"]
            C_B["blind"]
        end
        
        subgraph "Multi Level"
            M_G["gradient"]
            M_C["score"] 
            M_D["decision"]
            M_B["blind"]
        end
    end
    
    subgraph "Research Distribution"
        WordHeavy["Word-level: Most Papers<br/>Lines 66-111"]
        SentMedium["Sentence-level: Moderate<br/>Lines 46-64"] 
        CharLow["Char-level: Fewer Papers<br/>Lines 113-130"]
        MultiLow["Multi-level: Emerging<br/>Lines 132-146"]
    end
```

**Classification Usage Patterns**
The word-level attack category contains the highest density of research papers, reflecting the field's focus on lexical substitution techniques. Character-level and multi-level attacks represent emerging research directions with fewer publications.

Sources: [README.md:44](), [README.md:66-146]()

## Research Domain Relationships

The domains exhibit complex interdependencies that drive the evolution of TAAD research.

```mermaid
flowchart TD
    Survey["Survey Papers<br/>Foundation Knowledge"] 
    Toolkit["Toolkits<br/>RobustQA, SeqAttack<br/>OpenAttack, TextAttack"]
    Attack["Attack Development<br/>4 Perturbation Levels"]
    Defense["Defense Mechanisms<br/>Adversarial Training"]
    Certified["Certified Robustness<br/>Mathematical Proofs"]
    Benchmark["Evaluation Frameworks<br/>Performance Assessment"]
    
    Survey --> Toolkit
    Toolkit --> Attack
    Attack --> Defense
    Defense --> Certified
    Attack --> Benchmark
    Defense --> Benchmark  
    Certified --> Benchmark
    
    Benchmark --> Attack
    Benchmark --> Defense
    
    subgraph "Iterative Research Cycle"
        Attack -.-> Defense
        Defense -.-> Attack
    end
```

**Research Ecosystem Dynamics**
The evaluation and benchmarking domain serves as both a consumer and driver of research, identifying gaps that motivate new attack and defense developments. This creates a continuous improvement cycle in TAAD research.

Sources: [README.md:29-225]()

## Content Statistics and Validation

The repository maintains quantitative tracking of research domain coverage through automated validation.

| Research Domain | Section Range | Typical Paper Count | Primary Focus |
|----------------|---------------|-------------------|---------------|
| Toolkits | Lines 29-33 | 4 papers | Implementation frameworks |
| Survey Papers | Lines 35-40 | 5 papers | Literature reviews |
| Attack Papers | Lines 42-146 | 80+ papers | Adversarial techniques |  
| Defense Papers | Lines 148-181 | 30+ papers | Countermeasures |
| Certified Robustness | Lines 184-198 | 8 papers | Mathematical guarantees |
| Benchmark/Evaluation | Lines 201-216 | 15+ papers | Assessment methods |
| Other Papers | Lines 218-225 | 5 papers | Miscellaneous research |

**Quantitative Distribution**
The attack papers domain dominates the collection, reflecting the field's emphasis on developing new adversarial techniques. The `count_paper_number.py` utility validates these distributions and updates the badge counters automatically.

Sources: [README.md:4](), [count_paper_number.py]()

---

