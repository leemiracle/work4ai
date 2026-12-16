<!-- source: DeepWiki mcp.deepwiki.com · repo fxsjy/jieba · page 3 Feature Modules · fetched 2026-11-19 -->

# Feature Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)
- [jieba/analyse/__init__.py](jieba/analyse/__init__.py)
- [jieba/posseg/__init__.py](jieba/posseg/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the extension modules in Jieba, specifically the specialized functionality beyond core Chinese word segmentation. These feature modules extend Jieba's capabilities through part-of-speech tagging, keyword extraction, and HMM-based segmentation for unknown words.

For information about core segmentation algorithms, see [Tokenization & Segmentation Algorithms](#2.1). For integration with other systems, see [Integration & Extensions](#4).

## Module Overview

Jieba includes three primary feature modules that build upon the core segmentation functionality:

```mermaid
graph TB
    A["Jieba Core"]
    B["posseg Module"]
    C["analyse Module"]
    D["finalseg Module"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["Part-of-Speech Tagging"]
    C --> C1["TF-IDF Keyword Extraction"]
    C --> C2["TextRank Keyword Extraction"]
    C --> C3["ChineseAnalyzer (Whoosh)"]
    D --> D1["HMM-based Segmentation"]
    
    classDef module fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D module
```

Sources: [jieba/__init__.py:14-14](), [jieba/posseg/__init__.py:6-7](), [jieba/analyse/__init__.py:2-7]()

Each module serves a distinct purpose:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `posseg` | Part-of-speech tagging | `POSTokenizer`, HMM model, pre-trained probability files |
| `analyse` | Keyword extraction | `TFIDF`, `TextRank`, `ChineseAnalyzer` |
| `finalseg` | Unknown word segmentation | HMM model, used as fallback mechanism |

## Part-of-Speech Tagging (posseg)

The `posseg` module combines segmentation with part-of-speech tagging to identify grammatical categories of words in Chinese text.

### Architecture

```mermaid
flowchart TD
    A["Chinese Text Input"] --> B["posseg.cut()"]
    B --> C{"segmentation\nmode"}
    C -->|"HMM=True"| D["__cut_DAG"]
    C -->|"HMM=False"| E["__cut_DAG_NO_HMM"]
    C -->|"use_paddle=True"| F["PaddlePaddle\nmodel"]
    
    D --> G["Directed Acyclic Graph\n(DAG)"]
    E --> G
    G --> H["Dynamic\nProgramming"]
    H --> I["Unknown Words?"]
    I -->|"Yes"| J["HMM Segmentation\n__cut_detail"]
    I -->|"No"| K["Word + POS Tag"]
    J --> K
    F --> K
    K --> L["Output: pair(word, tag)"]
```

Sources: [jieba/posseg/__init__.py:117-250]()

### Key Components

1. **`pair` Class**: Represents a word and its associated part-of-speech tag.
   ```python
   # Example pair object
   pair("你好", "n")  # word="你好", flag="n" (noun)
   ```

2. **`POSTokenizer` Class**: Extends the core `Tokenizer` class with POS tagging capabilities.
   
3. **Pre-trained Models**: Uses four probability files:
   - `prob_start.p`: Initial state probabilities
   - `prob_trans.p`: State transition probabilities
   - `prob_emit.p`: Emission probabilities
   - `char_state_tab.p`: Character state table

4. **Viterbi Algorithm**: Used for sequence labeling to determine the most likely tag sequence.

Sources: [jieba/posseg/__init__.py:28-41](), [jieba/posseg/__init__.py:44-76](), [jieba/posseg/__init__.py:78-92]()

### Usage Interface

The module provides global functions for easy access:

- `posseg.cut(sentence, HMM=True, use_paddle=False)`: Segment and tag a sentence, returning `pair` objects
- `posseg.lcut(sentence, HMM=True, use_paddle=False)`: Same as `cut` but returns a list

Sources: [jieba/posseg/__init__.py:273-310]()

## Keyword Extraction (analyse)

The `analyse` module provides functionality to extract the most important keywords from Chinese text using statistical and graph-based algorithms.

### Architecture

```mermaid
flowchart TD
    A["Chinese Text"] --> B["analyse.extract_tags()"]
    
    B --> C{"Algorithm\nSelection"}
    C -->|"default/tfidf"| D["TFIDF"]
    C -->|"textrank"| E["TextRank"]
    
    D --> F["Word Segmentation"]
    E --> F
    
    F --> G["Filter Stop Words"]
    G --> H["Calculate Word Weights"]
    
    D --> I["Calculate TF-IDF Scores"]
    E --> J["Build Word Graph"]
    J --> K["Run TextRank Algorithm"]
    
    I --> L["Top Keywords"]
    K --> L
```

Sources: [jieba/analyse/__init__.py:1-18]()

### Key Components

1. **TFIDF**: Term Frequency-Inverse Document Frequency algorithm
   - Measures word importance by frequency in current document vs. corpus
   - Uses customizable IDF dictionary
   
2. **TextRank**: Graph-based ranking algorithm for keyword extraction
   - Builds a graph of word co-occurrences
   - Runs a PageRank-like algorithm to rank words
   
3. **ChineseAnalyzer**: Integrates with Whoosh search engine
   - Provides Chinese full-text indexing
   - Uses Jieba for preprocessing documents

### Usage Interface

The module provides several global functions:

- `extract_tags(sentence, topK=20, withWeight=False)`: Default TFIDF keyword extraction
- `textrank(sentence, topK=20, withWeight=False)`: TextRank keyword extraction
- `set_stop_words(stop_words_path)`: Set custom stop words
- `set_idf_path(idf_path)`: Set custom IDF corpus

Sources: [jieba/analyse/__init__.py:12-18]()

## HMM-based Final Segmentation (finalseg)

The `finalseg` module provides a Hidden Markov Model approach to segment unknown words that are not found in the dictionary.

### Architecture

```mermaid
flowchart TD
    A["Unknown Word Sequence"] --> B["finalseg.cut()"]
    B --> C["Hidden Markov Model"]
    C --> D["Viterbi Algorithm"]
    D --> E["State Sequence (BMES)"]
    E --> F["Segmented Words"]
    
    subgraph "HMM States"
        G["B: Beginning of word"]
        H["M: Middle of word"]
        I["E: End of word"]
        J["S: Single character word"]
    end
```

Sources: [jieba/__init__.py:14](), [jieba/__init__.py:267-284]()

### Key Features

1. **Fallback Mechanism**: Used when dictionary-based segmentation cannot identify a word
2. **BMES Tagging**: Labels each character as Beginning, Middle, End, or Single
3. **Integrated with Core Segmentation**: Automatically called when needed

### Integration with Core System

The feature modules are tightly integrated with Jieba's core system:

```mermaid
graph TD
    A["jieba.cut()"] --> B["Dictionary-based\nSegmentation"]
    B --> C{"Unknown\nWords?"}
    C -->|"Yes"| D["finalseg.cut()"]
    C -->|"No"| E["Segmented Text"]
    D --> E
    
    F["jieba.posseg.cut()"] --> G["Segmentation\n+ POS Tagging"]
    G --> E
    
    H["jieba.analyse.extract_tags()"] --> I["Segmentation"]
    I --> J["Keyword\nExtraction"]
    J --> K["Top Keywords"]
```

Sources: [jieba/__init__.py:249-287](), [jieba/posseg/__init__.py:215-250]()

## Advanced Features and Customization

### PaddlePaddle Integration

All feature modules support integration with PaddlePaddle deep learning framework for enhanced accuracy:

```python
# Enable PaddlePaddle for better results
jieba.posseg.cut(text, use_paddle=True)
```

Sources: [jieba/posseg/__init__.py:280-291]()

### Parallel Processing

The posseg module supports parallel processing like the core system:

```python
jieba.enable_parallel(4)  # Enable with 4 processes
# All subsequent posseg.cut calls will use parallel processing
jieba.disable_parallel()  # Return to single-threaded mode
```

Sources: [jieba/posseg/__init__.py:292-304]()

### Custom Dictionaries and Tags

Both core segmentation and POS tagging support custom dictionaries:

```python
# Load custom dictionary with words and their POS tags
jieba.load_userdict("user_dict.txt")
# Format: word freq pos_tag (tab separated)
# Example: 云计算 5 n
```

Sources: [jieba/__init__.py:380-416](), [jieba/posseg/__init__.py:112-115]()

## Performance Considerations

- Feature modules generally consume more resources than core segmentation
- POS tagging is more computationally intensive than basic segmentation
- Keyword extraction with TextRank is more expensive than TF-IDF
- PaddlePaddle integration provides higher accuracy but requires more memory

For detailed API documentation of these feature modules, refer to [POS Tagging API](#6.2) and [Keyword Extraction API](#6.3).

---

