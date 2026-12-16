<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/pyltp · page 3 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [example/example.py](example/example.py)
- [example/lexicon.txt](example/lexicon.txt)

</details>



This document provides comprehensive guidance for using pyltp, covering basic usage patterns, API reference, and practical examples. It demonstrates how to use all major NLP components including segmentation, POS tagging, named entity recognition, dependency parsing, and semantic role labeling.

For installation instructions and model setup, see [Installation & Setup](#2). For detailed architectural information about how pyltp works internally, see [Architecture](#4). For developer information about building from source, see [Development](#5).

## Prerequisites and Setup

### Model Files Requirement

Before using pyltp, you must download the complete LTP model files. The library cannot function without these pre-trained models.

| Component | Model File | Description |
|-----------|------------|-------------|
| Word Segmentation | `cws.model` | Chinese word segmentation |
| POS Tagging | `pos.model` | Part-of-speech tagging |
| Named Entity Recognition | `ner.model` | Named entity recognition |
| Dependency Parsing | `parser.model` | Dependency parsing |
| Semantic Role Labeling | `srl/` | Semantic role labeling (directory) |

**Important**: Ensure the model version (3.4.0) matches your pyltp version to avoid loading failures.

### Text Encoding Requirements

All input text and output results use UTF-8 encoding. Non-UTF-8 encoded input may result in empty outputs or processing failures. On Windows terminals using GBK encoding, redirect output to files to avoid display issues.

Sources: [doc/api.rst:8-26]()

## Core NLP Components

### Component Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        A[Raw_Text] --> B[SentenceSplitter]
    end
    
    subgraph "Word-Level Analysis"
        C[Segmentor] --> D[Postagger]
        C --> E[NamedEntityRecognizer]
        C --> F[CustomizedSegmentor]
    end
    
    subgraph "Sentence-Level Analysis"
        G[Parser] --> H[SementicRoleLabeller]
    end
    
    subgraph "Model Files"
        I["cws.model"]
        J["pos.model"] 
        K["ner.model"]
        L["parser.model"]
        M["srl/"]
    end
    
    subgraph "External Resources"
        N["lexicon.txt"]
        O["customized_model"]
    end
    
    B --> C
    D --> E
    D --> G
    E --> G
    G --> H
    
    C -.-> I
    D -.-> J
    E -.-> K
    G -.-> L
    H -.-> M
    
    C -.-> N
    F -.-> O
```

Sources: [doc/api.rst:28-295](), [example/example.py:11-78]()

### Basic Component Usage Pattern

All pyltp components follow a consistent lifecycle pattern:

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant Model
    
    User->>Component: Initialize (e.g., Segmentor())
    User->>Component: load(model_path)
    Component->>Model: Load model file
    
    loop Processing
        User->>Component: process(input_data)
        Component-->>User: Return results
    end
    
    User->>Component: release()
    Component->>Model: Free resources
```

Sources: [doc/api.rst:54-59](), [example/example.py:25-78]()

## Sentence Splitting

The `SentenceSplitter` class provides static methods for splitting text into sentences. It does not require model loading.

**Basic Usage:**
```python
from pyltp import SentenceSplitter
sentences = SentenceSplitter.split('元芳你怎么看？我就趴窗口上看呗！')
```

**Key Features:**
- Static method - no initialization required
- Handles Chinese punctuation marks
- Returns list of sentence strings

Sources: [doc/api.rst:28-42]()

## Word Segmentation

### Standard Segmentation

The `Segmentor` class performs Chinese word segmentation using the `cws.model` file.

**Component Interface:**
```mermaid
classDiagram
    class Segmentor {
        +load(model_path)
        +load_with_lexicon(model_path, lexicon_path)
        +segment(sentence) VectorOfString
        +release()
    }
    
    class CustomizedSegmentor {
        +load(model_path, customized_model_path)
        +load_with_lexicon(model_path, customized_model_path, lexicon_path)
        +segment(sentence) VectorOfString
        +release()
    }
    
    class VectorOfString {
        <<native type>>
        +convert to list()
    }
    
    Segmentor --> VectorOfString
    CustomizedSegmentor --> VectorOfString
```

**Return Type Handling:**
The `segment()` method returns a native `VectorOfString` type that can be converted to Python lists:

```python
words = segmentor.segment('元芳你怎么看')
words_list = list(words)  # Convert to Python list
```

### External Lexicon Support

Custom lexicons can force specific word boundaries. Create a plain text file with one word per line:

**Lexicon Format:**
```
苯并芘
亚硝酸盐
```

**Usage with Lexicon:**
```python
segmentor.load_with_lexicon(cws_model_path, '/path/to/lexicon.txt')
```

### Customized Segmentation Models

Pyltp supports domain-specific segmentation models trained for specialized domains (finance, literature, etc.):

```python
from pyltp import CustomizedSegmentor
customized_segmentor = CustomizedSegmentor()
customized_segmentor.load(cws_model_path, '/path/to/customized_model')
```

Sources: [doc/api.rst:44-134](), [example/example.py:20-45]()

## Part-of-Speech Tagging

The `Postagger` class assigns POS tags using the 863 tagset. It requires segmented words as input.

**Input Requirements:**
- Segmented words (from `Segmentor` or Python list)
- Uses `pos.model` file

**POS Tag Categories:**
| Tag Type | Examples | Meaning |
|----------|----------|---------|
| `nh` | 元芳 | Person name |
| `r` | 你 | Pronoun |
| `v` | 看 | Verb |
| `wp` | 。 | Punctuation |

**External Lexicon Format:**
```
雷人 v a
】 wp
```
Each line: word + space-separated possible POS tags.

Sources: [doc/api.rst:136-174]()

## Named Entity Recognition

The `NamedEntityRecognizer` class identifies person names (Nh), locations (Ns), and organizations (Ni) using BIESO tagging.

**BIESO Tagging System:**
| Tag | Meaning | Example |
|-----|---------|---------|
| `B-Nh` | Begin person name | 张 (in 张三) |
| `I-Nh` | Inside person name | (middle character) |
| `E-Nh` | End person name | 三 (in 张三) |
| `S-Nh` | Single person name | 元芳 |
| `O` | Outside entity | Regular words |

**Processing Chain:**
```mermaid
flowchart LR
    A["words"] --> B["NamedEntityRecognizer.recognize()"]
    C["postags"] --> B
    B --> D["netags"]
    
    subgraph "Input Example"
        E["['元芳', '你', '怎么', '看']"]
        F["['nh', 'r', 'r', 'v']"]
    end
    
    subgraph "Output Example"  
        G["['S-Nh', 'O', 'O', 'O']"]
    end
    
    E -.-> A
    F -.-> C
    D -.-> G
```

Sources: [doc/api.rst:175-208]()

## Dependency Parsing

The `Parser` class analyzes grammatical dependencies between words, producing head-relation pairs.

**Dependency Structure:**
```mermaid
graph TD
    A["ROOT (0)"] --> D["看 (4) - HED"]
    D --> B["元芳 (1) - SBV"]
    D --> C["你 (2) - SBV"] 
    D --> E["怎么 (3) - ADV"]
    
    style A fill:#f9f9f9
    style D fill:#e8f5e8
```

**Arc Structure:**
- `arc.head`: Index of parent word (0 = ROOT)
- `arc.relation`: Dependency relation type
- Word indices start from 1

**Common Relations:**
| Relation | Meaning | Example |
|----------|---------|---------|
| `HEDe` | Head | Main predicate |
| `SBV` | Subject-verb | Subject of verb |
| `ADV` | Adverbial | Adverbial modifier |

Sources: [doc/api.rst:210-244]()

## Semantic Role Labeling

The `SementicRoleLabeller` identifies semantic relationships between predicates and their arguments.

**Processing Requirements:**
```mermaid
graph LR
    A["words"] --> D["SementicRoleLabeller.label()"]
    B["postags"] --> D
    C["arcs"] --> D
    D --> E["roles"]
    
    subgraph "Dependencies"
        F["Segmentation results"]
        G["POS tagging results"] 
        H["Dependency parsing results"]
    end
    
    F -.-> A
    G -.-> B
    H -.-> C
```

**Role Structure:**
- `role.index`: Predicate word index
- `role.arguments`: List of semantic arguments
- `arg.name`: Semantic role type (A0, A1, ADV, etc.)
- `arg.range.start/end`: Argument span indices

**Semantic Role Types:**
| Role | Meaning | Example |
|------|---------|---------|
| `A0` | Agent/Subject | Who performs action |
| `A1` | Patient/Object | What receives action |
| `ADV` | Adverbial | How/when/where |

Sources: [doc/api.rst:246-289]()

## Context Manager Usage

Modern pyltp supports context managers for automatic resource management:

```python
with Segmentor(os.path.join(MODELDIR, "cws.model")) as segmentor:
    words = segmentor.segment(sentence)
    # Automatic resource cleanup
```

This eliminates the need for manual `release()` calls and ensures proper cleanup even if exceptions occur.

Sources: [example/example.py:19-23]()

## Complete Processing Pipeline

### Full NLP Workflow

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["SentenceSplitter.split()"]
    B --> C["Individual Sentences"]
    
    C --> D["Segmentor.segment()"]
    D --> E["Word List"]
    
    E --> F["Postagger.postag()"]
    F --> G["POS Tags"]
    
    E --> H["NamedEntityRecognizer.recognize()"]
    G --> H
    H --> I["NE Tags"]
    
    E --> J["Parser.parse()"]
    G --> J
    J --> K["Dependency Arcs"]
    
    E --> L["SementicRoleLabeller.label()"]
    G --> L
    K --> L
    L --> M["Semantic Roles"]
    
    subgraph "Model Files Required"
        N["cws.model"]
        O["pos.model"]
        P["ner.model"]
        Q["parser.model"]
        R["srl/"]
    end
    
    subgraph "Optional Resources"
        S["lexicon.txt"]
        T["customized_model"]
    end
    
    D -.-> N
    F -.-> O
    H -.-> P
    J -.-> Q
    L -.-> R
    
    D -.-> S
    D -.-> T
```

### Resource Management Pattern

```mermaid
sequenceDiagram
    participant App as Application
    participant Seg as Segmentor  
    participant Pos as Postagger
    participant NER as NamedEntityRecognizer
    participant Par as Parser
    participant SRL as SementicRoleLabeller
    
    App->>Seg: Initialize & load model
    App->>Pos: Initialize & load model
    App->>NER: Initialize & load model
    App->>Par: Initialize & load model
    App->>SRL: Initialize & load model
    
    loop For each sentence
        App->>Seg: segment(sentence)
        Seg-->>App: words
        
        App->>Pos: postag(words)
        Pos-->>App: postags
        
        App->>NER: recognize(words, postags)
        NER-->>App: netags
        
        App->>Par: parse(words, postags)
        Par-->>App: arcs
        
        App->>SRL: label(words, postags, arcs)
        SRL-->>App: roles
    end
    
    App->>Seg: release()
    App->>Pos: release()
    App->>NER: release()
    App->>Par: release()
    App->>SRL: release()
```

Sources: [example/example.py:13-78](), [doc/api.rst:297-300]()

## Error Handling and Best Practices

### Model Loading Verification
Always verify model files exist and are compatible with your pyltp version before loading:

```python
import os
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model file not found: {model_path}")
```

### Memory Management
- Always call `release()` or use context managers
- Load models only once per application lifecycle when possible
- Consider memory usage when processing large document collections

### Input Validation
- Ensure input text is UTF-8 encoded
- Handle empty input strings appropriately
- Validate that required previous processing steps completed successfully

Sources: [doc/api.rst:16-26](), [example/example.py:71-78]()

---

