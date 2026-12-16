<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/SynLogic · page 3 Task Verification System · fetched 2026-12-14 -->

# Task Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/verifier.py](base/verifier.py)
- [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py](corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py)
- [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py](corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py)

</details>



This document provides an overview of SynLogic's comprehensive verification system that handles answer validation across 35+ different logical reasoning tasks. The verification system ensures accuracy and consistency when evaluating model responses against ground truth answers using task-specific validation strategies.

For detailed information about base verification interfaces, see [Verification Framework](#2.2). For information about task generation, see [Content Generation Interfaces](#2.3).

## Architecture Overview

The verification system is built on a foundation of abstract interfaces with specialized implementations for different task categories. The core architecture enables extensible verification strategies while maintaining consistent interfaces across all task types.

```mermaid
classDiagram
    class Verifier {
        <<abstract>>
        +verify(data: Data, test_answer: str) bool
        +extract_answer(test_solution: str) str
    }
    
    class ExactMatchVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        +_extract_solution_with_thought(solution_str) str
        +_extract_answer(text) str
    }
    
    class ArcAGIVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        +_preprocess_answer(answer: str) str
    }
    
    class BBEHVerifier {
        +verify(data: Data, test_solution: str) float
        +extract_answer(test_solution: str) str
        +_fuzzy_match(prediction: str, reference: str) bool
        +_preprocess_answer(answer: str) str
    }
    
    class BBHTaskVerifiers {
        BBHBooleanExpressionsVerifier
        BBHCausalJudgementVerifier
        BBHDateUnderstandingVerifier
        BBHFormalFallaciesVerifier
        BBHSportsUnderstandingVerifier
        BBHWordSortingVerifier
        BBHWebOfLiesVerifier
        BBHMultistepArithmeticVerifier
    }
    
    class SpecializedVerifiers {
        GPQAVerifier
        ZebraPuzzleVerifier
        ArrowMazeVerifier
    }
    
    Verifier <|-- ExactMatchVerifier
    Verifier <|-- ArcAGIVerifier
    Verifier <|-- BBEHVerifier
    Verifier <|-- BBHTaskVerifiers
    Verifier <|-- SpecializedVerifiers
```

Sources: [base/verifier.py:4-28](), [base/verifier.py:64-83](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:25-48](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:75-96]()

## Verification Pipeline

The verification process follows a consistent pipeline across all task types, with specialized processing at each stage based on the specific requirements of the reasoning task.

```mermaid
flowchart TD
    A["Model Output Text"] --> B["extract_answer()"]
    B --> C["Answer Preprocessing"]
    C --> D["verify()"]
    D --> E["Accuracy Score (0.0-1.0)"]
    
    subgraph "Answer Extraction Methods"
        F["_extract_solution_with_thought()"]
        G["_extract_answer()"]
        H["Regex Pattern Matching"]
        I["JSON/Python Parsing"]
    end
    
    subgraph "Preprocessing Strategies"
        J["Text Normalization"]
        K["JSON Validation"]
        L["Format Conversion"]
        M["Special Character Handling"]
    end
    
    subgraph "Verification Methods"
        N["Exact String Matching"]
        O["Fuzzy String Matching"]
        P["Deep JSON Comparison"]
        Q["Numerical Comparison"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> J
    C --> K
    C --> L
    C --> M
    
    D --> N
    D --> O
    D --> P
    D --> Q
    
    F --> G
    G --> J
    I --> K
```

Sources: [base/verifier.py:12-28](), [base/verifier.py:35-61](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:7-23](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:5-56]()

## Verification Strategies by Task Category

Different reasoning tasks require specialized verification approaches based on their answer formats and complexity requirements.

| Task Category | Verifier Class | Primary Strategy | Answer Format | Key Features |
|---------------|----------------|------------------|---------------|--------------|
| Basic Text Tasks | `ExactMatchVerifier` | Exact matching | Plain text | `<answer>` tag extraction, thought delimiter handling |
| BBH Tasks | `BBH*Verifier` | Regex-based | Multiple choice, short text | Pattern matching, option normalization |
| ARC-AGI | `ArcAGIVerifier` | JSON parsing | 2D arrays | JSON/Python evaluation, structure validation |
| BBEH | `BBEHVerifier` | Fuzzy matching | Various formats | Flexible matching, format tolerance |
| GPQA | `GPQAVerifier` | LaTeX extraction | Mathematical expressions | LaTeX box parsing, equation handling |
| Zebra Puzzle | `ZebraPuzzleVerifier` | Deep comparison | Complex JSON | Nested structure validation |

Sources: [base/verifier.py:64-83](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:25-48](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:75-96]()

## Answer Extraction Mechanisms

The system employs multiple answer extraction strategies to handle diverse output formats from language models.

```mermaid
flowchart LR
    A["Raw Model Output"] --> B["THOUGHT_DELIMITER_END Check"]
    B --> C["Extract Post-Thought Content"]
    C --> D["Answer Tag Extraction"]
    D --> E["Final Answer"]
    
    subgraph "Tag Processing"
        F["<answer> ... </answer>"]
        G["Pattern: r'<answer>(.*?)</answer>'"]
        H["re.DOTALL Flag"]
        I["strip() Whitespace"]
    end
    
    subgraph "Thought Delimiter Handling"
        J["THOUGHT_DELIMITER_START = ''"]
        L["Split and Extract Post-Think"]
    end
    
    subgraph "Fallback Mechanisms"
        M["Return Empty String"]
        N["Exception Handling"]
        O["Default to Full Text"]
    end
    
    D --> F
    F --> G
    G --> H
    H --> I
    
    B --> J
    B --> K
    C --> L
    
    E --> M
    E --> N
    E --> O
```

Sources: [base/verifier.py:30-62]()

## Specialized Processing Examples

### ARC-AGI JSON Processing

The `ArcAGIVerifier` handles complex 2D array structures requiring robust JSON parsing and validation.

```mermaid
flowchart TD
    A["Raw Answer Text"] --> B["Strip and Lowercase"]
    B --> C["Extract JSON Block"]
    C --> D["Remove Code Fences"]
    D --> E["JSON Parse Attempt"]
    E --> F["Fallback to eval()"]
    F --> G["Structure Validation"]
    G --> H["Return Processed Array"]
    
    subgraph "JSON Extraction"
        I["Split on '```json'"]
        J["Take Last Element"]
        K["Split on '```'"]
        L["Take First Element"]
    end
    
    subgraph "Parsing Methods"
        M["json.loads()"]
        N["eval() Fallback"]
        O["Exception Handling"]
    end
    
    C --> I
    I --> J
    J --> K
    K --> L
    
    E --> M
    F --> N
    G --> O
```

Sources: [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:7-23]()

### BBEH Fuzzy Matching

The `BBEHVerifier` implements sophisticated fuzzy matching to handle various answer format variations.

```mermaid
flowchart TD
    A["Prediction & Reference"] --> B["Basic Normalization"]
    B --> C["Exact Match Check"]
    C --> D["Option Format Handling"]
    D --> E["Bracket Format Processing"]
    E --> F["Numerical Comparison"]
    F --> G["Whitespace Tolerance"]
    G --> H["Quote Handling"]
    H --> I["Final Match Result"]
    
    subgraph "Normalization Steps"
        J["strip()"]
        K["lower()"]
        L["Format Standardization"]
    end
    
    subgraph "Format Handlers"
        M["(a) vs a Matching"]
        N["[item] vs item Matching"]
        O["Float Comparison"]
        P["Space Removal"]
        Q["Quote Removal"]
    end
    
    B --> J
    J --> K
    K --> L
    
    D --> M
    E --> N
    F --> O
    G --> P
    H --> Q
```

Sources: [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:5-56]()

## Integration with Task Generation

The verification system integrates seamlessly with the broader SynLogic framework through standardized interfaces and data structures.

```mermaid
graph TB
    subgraph "Data Flow"
        A["Corpus.generate()"] --> B["Data Objects"]
        B --> C["Verifier.verify()"]
        C --> D["Accuracy Scores"]
        D --> E["Quality Metrics"]
    end
    
    subgraph "Core Components"
        F["Data Class"]
        G["Verifier Interface"]
        H["Task-Specific Verifiers"]
    end
    
    subgraph "Verification Context"
        I["Ground Truth Answer"]
        J["Model Response"]
        K["Verification Logic"]
        L["Success/Failure Result"]
    end
    
    B --> F
    C --> G
    G --> H
    
    C --> I
    C --> J
    K --> L
    I --> K
    J --> K
```

Sources: [base/verifier.py:4-28](), [base/data.py](), [corpus/misc/tasks/arc_agi/scripts/arc_agi_verifier.py:28-41](), [corpus/misc/tasks/bbeh/scripts/bbeh_verifier.py:78-91]()

The verification system serves as a critical component ensuring data quality and enabling reliable evaluation of language model performance across diverse logical reasoning tasks. For detailed implementation specifics, see [BBH Task Verifiers](#3.1), [Specialized Task Verifiers](#3.2), and [Advanced Verification Strategies](#3.3).

---

