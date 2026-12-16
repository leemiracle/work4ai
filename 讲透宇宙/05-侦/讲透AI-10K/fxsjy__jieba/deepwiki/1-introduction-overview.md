<!-- source: DeepWiki mcp.deepwiki.com · repo fxsjy/jieba · page 1 Introduction & Overview · fetched 2026-11-19 -->

# Introduction & Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog](Changelog)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



Jieba ("结巴", Chinese for "to stutter") is a Chinese text segmentation library for Python. Its core purpose is to provide efficient and accurate word segmentation for Chinese text, which is necessary because Chinese text doesn't have explicit word boundaries like spaces in English.

## What is Jieba?

Jieba is designed to be the best Python Chinese word segmentation module, offering various segmentation modes, custom dictionary support, and additional Natural Language Processing (NLP) capabilities such as keyword extraction and part-of-speech tagging.

```mermaid
graph TD
    A["Chinese Text"] --> B["Jieba Segmentation Engine"]
    B --> C["Segmented Words"]
    
    B --> D["Default Mode"]
    B --> E["Full Mode"]
    B --> F["Search Mode"]
    B --> G["Paddle Mode"]
    
    H["Dictionary System"] --> B
    I["HMM Model"] --> B
```

As shown in the diagram, Jieba takes Chinese text as input and produces segmented words as output, using different modes and supporting components like dictionaries and Hidden Markov Models (HMM).

Sources: [README.md:1-37]()

## Key Features

Jieba offers four primary segmentation modes, each with distinct characteristics and use cases:

| Mode | Description | Use Case |
|------|-------------|----------|
| Default/Precise Mode | Attempts to cut sentences into the most accurate segmentations | Text analysis, general use |
| Full Mode | Identifies all possible words in a sentence | Fast processing where ambiguity is acceptable |
| Search Engine Mode | Based on Precise Mode but further cuts long words into shorter ones | Search engines, improving recall |
| Paddle Mode | Uses PaddlePaddle deep learning framework with Bidirectional GRU models | Higher accuracy with modern NLP techniques |

Additional features include:

- Support for traditional Chinese characters
- Customizable dictionaries
- Part-of-speech tagging
- Keyword extraction using TF-IDF and TextRank algorithms
- Position information for segmented words
- Parallel processing for improved performance
- Integration with search engines like Whoosh

Sources: [README.md:10-19](), [README.md:480-494]()

## System Architecture

Jieba's architecture consists of a core module and several extension modules that provide specialized functionality.

```mermaid
graph TD
    A["jieba Core Module"] --> B["Tokenizer Class"]
    A --> C["Dictionary Management"]
    A --> D["Global Interface Functions"]
    
    subgraph "Extension Modules"
        E["jieba.posseg"]
        F["jieba.analyse"]
        G["jieba.finalseg"]
    end
    
    A --> E
    A --> F
    A --> G
    
    B --> H["Segmentation Algorithms"]
    H --> H1["Default Mode"]
    H --> H2["Full Mode"]
    H --> H3["Search Mode"]
    H --> H4["PaddlePaddle Mode"]
    
    E --> I["POS Tagging"]
    F --> J["Keyword Extraction"]
    J --> J1["TF-IDF"]
    J --> J2["TextRank"]
    G --> K["HMM-based Final Segmentation"]
    
    L["jieba._compat"] --> A
    F --> M["ChineseAnalyzer for Whoosh"]
```

The diagram illustrates how the core module provides basic segmentation functionality through the `Tokenizer` class, while extension modules handle specialized tasks like part-of-speech tagging and keyword extraction.

For more detailed information about the core architecture, see [Core Architecture](#2).

Sources: [README.md:32-37](), [README.md:38-42]()

## Text Processing Flow

The following diagram illustrates how text flows through the Jieba system:

```mermaid
flowchart LR
    A["Chinese Text Input"] --> B{"Segmentation Mode"}
    
    B -->|"Default Mode"| C["Dictionary-based Cut"]
    B -->|"Full Mode"| D["All Possible Words"]
    B -->|"Search Mode"| E["Finer Segmentation"]
    B -->|"POS Tagging"| F["Cut with POS Tags"]
    
    C --> G["DAG Construction"]
    D --> G
    E --> G
    
    G --> H["Dynamic Programming"]
    H --> I{"Unknown Words?"}
    
    I -->|"Yes"| J["HMM Segmentation"]
    I -->|"No"| K["Output Words"]
    
    J --> K
    F --> L["POS Tagging HMM"]
    L --> M["Word/Tag Pairs"]
    
    subgraph "Optional Processing"
        N["Keyword Extraction"]
        O["Tokenize with Positions"]
        P["Parallel Processing"]
    end
    
    K --> N
    K --> O
    K -.-> P
    M --> N
```

For more detailed information on segmentation algorithms, see [Tokenization & Segmentation Algorithms](#2.1).

Sources: [README.md:32-37](), [README.md:38-42]()

## Algorithm Principles

Jieba's segmentation is based on three key algorithmic components:

1. **Directed Acyclic Graph (DAG)**: The system scans input text and constructs a DAG of all possible word combinations based on the dictionary.

2. **Dynamic Programming**: Jieba uses dynamic programming to find the maximum probability path through the DAG, selecting the most likely segmentation based on word frequencies.

3. **Hidden Markov Model (HMM)**: For unknown words (not in the dictionary), Jieba employs an HMM with the Viterbi algorithm to identify word boundaries.

These algorithms work together to provide accurate segmentation even with ambiguous phrases or unknown words. For more details, see [Tokenization & Segmentation Algorithms](#2.1).

Sources: [README.md:32-37](), [README.md:512-516]()

## Installation

Jieba is compatible with both Python 2 and 3. There are several ways to install it:

1. **Automatic installation via pip**:
   ```
   pip install jieba
   ```
   or
   ```
   pip3 install jieba
   ```

2. **Semi-automatic installation**:
   - Download from PyPI: http://pypi.python.org/pypi/jieba/
   - Extract and run `python setup.py install`

3. **Manual installation**:
   - Place the jieba directory in your current directory or site-packages directory
   - Import with `import jieba`

To use the Paddle mode for enhanced segmentation, you'll need to install the PaddlePaddle framework:
```
pip install paddlepaddle-tiny==1.6.1
```

Sources: [README.md:21-31](), [setup.py:32-42]()

## Basic Usage

Here's a quick example of basic segmentation using Jieba's different modes:

```python
# encoding=utf-8
import jieba

# Enable paddle mode (optional)
jieba.enable_paddle()  # Requires paddlepaddle-tiny package

# Default/Precise Mode
seg_list = jieba.cut("我来到北京清华大学", cut_all=False)
print("Default Mode: " + "/ ".join(seg_list))
# Output: 我/ 来到/ 北京/ 清华大学

# Full Mode
seg_list = jieba.cut("我来到北京清华大学", cut_all=True)
print("Full Mode: " + "/ ".join(seg_list))
# Output: 我/ 来到/ 北京/ 清华/ 清华大学/ 华大/ 大学

# Search Engine Mode
seg_list = jieba.cut_for_search("小明硕士毕业于中国科学院计算所，后在日本京都大学深造")
print(", ".join(seg_list))
# Output: 小明, 硕士, 毕业, 于, 中国, 科学, 学院, 科学院, 中国科学院, 计算, 计算所, 后, 在, 日本, 京都, 大学, 日本京都大学, 深造

# Paddle Mode
strs = ["我来到北京清华大学", "乒乓球拍卖完了"]
for str in strs:
    seg_list = jieba.cut(str, use_paddle=True)
    print("Paddle Mode: " + "/".join(list(seg_list)))
```

For detailed information about using Jieba's features, refer to the following pages:
- [Core Architecture](#2) - Core components and functionality
- [Feature Modules](#3) - Extension modules like POS tagging and keyword extraction
- [Customization & Advanced Usage](#5) - Details on customizing dictionaries and configuration

Sources: [README.md:49-82](), [README.md:519-527]()

## Dictionary System

Jieba uses a dictionary-based approach for segmentation, with support for custom dictionaries and dynamic modifications:

```mermaid
graph TD
    A["Dictionary System"] --> B["Default Dictionary"]
    A --> C["User Dictionary"]
    
    B --> D["dict.txt"]
    C --> E["load_userdict()"]
    C --> F["add_word()/del_word()"]
    C --> G["suggest_freq()"]
    
    H["Dictionary Format"] --> I["Word + Frequency + POS"]
    H --> J["UTF-8 Encoding"]
    
    K["Dictionary Loading"] --> L["Lazy Loading"]
    K --> M["set_dictionary()"]
```

The dictionary system is a critical component of Jieba's architecture. The default dictionary `dict.txt` provides core vocabulary recognition, while custom dictionaries can be added to improve accuracy for domain-specific text.

For more information about dictionary management, see [Dictionary System](#2.2) and [Custom Dictionaries](#5.1).

Sources: [README.md:84-140](), [README.md:560-781]()

## Extension Features

Beyond basic segmentation, Jieba provides several advanced features:

1. **Part-of-Speech Tagging** - Labels words with their grammatical categories
2. **Keyword Extraction** - Identifies important terms in text using TF-IDF or TextRank
3. **Word Position Information** - Returns the start and end positions of words in the original text
4. **Parallel Processing** - Utilizes multiple CPU cores for faster processing
5. **Search Engine Integration** - Provides a ChineseAnalyzer for Whoosh search engine

For detailed information on these features, see [Feature Modules](#3).

Sources: [README.md:142-277](), [README.md:617-651]()

## Version History and Compatibility

Jieba is actively maintained with regular updates. The current version is 0.42.1 (as of January 2020), which includes support for the PaddlePaddle deep learning framework and various bug fixes. The library maintains compatibility with both Python 2 and 3.

For a complete version history, refer to the Changelog file in the repository.

Sources: [setup.py:45-46](), [Changelog:1-196]()

---

