<!-- source: DeepWiki mcp.deepwiki.com · repo fxsjy/jieba · page 5 Customization & Advanced Usage · fetched 2026-11-19 -->

# Customization & Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)
- [test/test_userdict.py](test/test_userdict.py)
- [test/userdict.txt](test/userdict.txt)

</details>



This document provides comprehensive information about customizing and extending jieba for specific needs. It covers dictionary customization, segmentation mode configuration, and advanced features to help users adapt jieba to their particular requirements. For basic usage, please refer to [Introduction & Overview](#1), and for details about specific modules, see [Feature Modules](#3).

## 1. Dictionary Customization

One of jieba's key strengths is its highly customizable dictionary system which directly impacts segmentation quality.

### 1.1 Dictionary Structure in jieba

```mermaid
graph TD
    A["Tokenizer"] --> B["Dictionary System"]
    
    subgraph "Dictionary Components"
        B --> C["Default Dictionary (dict.txt)"]
        B --> D["User Dictionary"]
        B --> E["Dynamic Word Additions"]
        
        C --> F["Built-in vocabulary<br>with frequencies"]
        D --> G["Custom vocabulary<br>with optional frequencies/tags"]
        E --> H["Runtime word additions<br>and deletions"]
    end
    
    B --> I["DAG Construction"]
    I --> J["Optimal Segmentation Path"]
```

Sources: [jieba/__init__.py:22-26](), [jieba/__init__.py:55-66](), [jieba/__init__.py:380-443]()

### 1.2 Using Custom Dictionaries

Custom dictionaries allow you to add domain-specific vocabulary to improve segmentation accuracy.

```python
# Load a user dictionary file
jieba.load_userdict("path/to/userdict.txt")
```

The user dictionary format is simple:
- One word per line
- Each line can include optional frequency and part-of-speech tag
- Format: `word [frequency] [tag]`

Example of a user dictionary file:
```
云计算 5
李小福 2 nr
创新办 3 i
easy_install 3 eng
```

Sources: [jieba/__init__.py:380-416](), [test/userdict.txt:1-11]()

### 1.3 Dynamic Word Management

You can dynamically add or remove words at runtime:

```python
# Add a single word with optional frequency and tag
jieba.add_word("石墨烯", freq=None, tag=None)

# Remove a word (sets its frequency to 0)
jieba.del_word("自定义词")
```

When frequency is not specified in `add_word()`, jieba calculates a frequency that ensures the word can be correctly segmented.

Sources: [jieba/__init__.py:418-443](), [test/test_userdict.py:9-11]()

### 1.4 Frequency Tuning

Fine-tune word frequencies to control how words are segmented:

```mermaid
graph TD
    A["suggest_freq()"] --> B{"tune parameter"}
    
    B -->|"tune=False"| C["Calculate and return<br>suggested frequency"]
    B -->|"tune=True"| D["Calculate, apply, and<br>return suggested frequency"]
    
    C --> E["For use with add_word()"]
    D --> F["Immediate effect on<br>segmentation"]
    
    G["Input: Word or Tuple<br>of segments"] --> A
```

The `suggest_freq()` function helps in two scenarios:

1. Force a word to be treated as a whole:
   ```python
   jieba.suggest_freq("今天天气", True)  # Increases frequency
   ```

2. Force a word to be split:
   ```python
   jieba.suggest_freq(("中", "将"), True)  # Decreases frequency
   ```

Sources: [jieba/__init__.py:445-474](), [test/test_userdict.py:37-48]()

## 2. Segmentation Mode Configuration

Jieba offers multiple segmentation modes with different parameters to balance accuracy, completeness, and performance.

### 2.1 Segmentation Mode Selection Guide

```mermaid
flowchart TD
    A["Chinese Text Input"] --> B{"Select Mode"}
    
    B -->|"cut_all=True"| C["Full Mode"]
    B -->|"cut_all=False<br>HMM=True"| D["Default Mode"]
    B -->|"cut_all=False<br>HMM=False"| E["No HMM Mode"]
    B -->|"use_paddle=True"| F["PaddlePaddle Mode"]
    B -->|"cut_for_search()"| G["Search Mode"]
    
    C --> C1["All possible words<br>(complete but redundant)"]
    D --> D1["Most accurate<br>general-purpose segmentation"]
    E --> E1["Faster but less accurate<br>for unknown words"]
    F --> F1["Deep learning enhanced<br>(requires PaddlePaddle)"]
    G --> G1["Finer segmentation<br>with n-grams for search"]
    
    C1 --> H["Segmentation Result"]
    D1 --> H
    E1 --> H
    F1 --> H
    G1 --> H
```

Sources: [jieba/__init__.py:289-354]()

### 2.2 Mode Parameter Details

| Parameter | Value | Description |
|-----------|-------|-------------|
| `cut_all` | `False` (default) | Accurate mode - returns most reasonable segmentation |
| `cut_all` | `True` | Full mode - returns all possible words |
| `HMM` | `True` (default) | Uses Hidden Markov Model for unknown words |
| `HMM` | `False` | No HMM, faster but less accurate for unknown words |
| `use_paddle` | `False` (default) | Uses dictionary-based segmentation |
| `use_paddle` | `True` | Uses PaddlePaddle deep learning segmentation |

For search engine optimization, use the specialized search mode:
```python
jieba.cut_for_search(sentence, HMM=True)  # Returns words and n-grams
```

Sources: [jieba/__init__.py:289-336](), [jieba/__init__.py:338-354]()

## 3. Advanced Features

### 3.1 Tokenization with Position Information

The `tokenize()` function returns word positions along with the segmented words:

```mermaid
graph LR
    A["Chinese Text"] --> B["tokenize()"]
    
    B --> C{"mode parameter"}
    
    C -->|"mode='default'"| D["Default tokenization"]
    C -->|"mode='search'"| E["Search tokenization<br>with n-grams"]
    
    D --> F["(word, start, end)<br>tuples"]
    E --> F
```

Example usage:
```python
result = jieba.tokenize("我来到北京清华大学")
for word, start, end in result:
    print(word, start, end)  # e.g., "北京" 3 5
```

Sources: [jieba/__init__.py:476-507]()

### 3.2 Parallel Processing

For large text processing, jieba offers parallel processing capabilities:

```mermaid
graph TD
    A["Large Chinese Text"] --> B["enable_parallel()"]
    
    B --> C["Split text by lines"]
    C --> D["Process in parallel<br>using multiprocessing"]
    
    D --> E["Worker 1"]
    D --> F["Worker 2"]
    D --> G["..."]
    D --> H["Worker N (CPU count)"]
    
    E --> I["Merge results"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Final segmented text"]
    
    K["disable_parallel()"] --> L["Return to<br>sequential processing"]
```

Enable and disable parallel processing:
```python
# Enable parallel processing (default: use all available CPUs)
jieba.enable_parallel(processnum=4)  # Optional: specify number of processes

# Process text using parallel workers
result = jieba.cut(large_text)

# Disable parallel processing when finished
jieba.disable_parallel()
```

Note: Parallel mode only works on POSIX systems and not on Windows.

Sources: [jieba/__init__.py:590-619]()

### 3.3 Logging Configuration

Control the verbosity of jieba's logging:

```python
# Import necessary module
import logging

# Set logging level
jieba.setLogLevel(logging.INFO)  # or DEBUG, WARNING, ERROR, etc.
```

Sources: [jieba/__init__.py:27-30](), [jieba/__init__.py:49-50]()

## 4. Setting a Custom Dictionary Path

If you want to use a completely different dictionary file instead of the default one:

```python
jieba.set_dictionary("path/to/dict.txt")
```

This replaces the default dictionary entirely, rather than supplementing it.

Sources: [jieba/__init__.py:509-515]()

## 5. Integration with Other Features

For customizing keyword extraction with stop words and IDF configuration, see [Keyword Extraction](#3.2).

For customizing POS tagging, see [Part-of-Speech Tagging](#3.1).

For integrating jieba with other systems like PaddlePaddle or Whoosh, see [Integration & Extensions](#4).

---

