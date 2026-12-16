# Page: Introduction & Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)

</details>



This document explains the core architecture and main components of the Jieba Chinese word segmentation system. We focus on the central `Tokenizer` class, dictionary management, segmentation algorithms, and global interface functions that form the foundation of Jieba's functionality.

For information about specific features like Part-of-Speech tagging, see [Feature Modules](#3), and for customization options, see [Customization & Advanced Usage](#5).

## Overview of Core Architecture

### Jieba Core Components Diagram

```mermaid
graph TD
    A["Tokenizer Class"] --> B["Dictionary Management"]
    A --> C["Segmentation Algorithms"]
    A --> D["Word Tokenization"]
    
    C --> E["Default Mode"]
    C --> F["Full Mode"]
    C --> G["Search Mode"]
    C --> H["PaddlePaddle Mode"]
    
    B --> I["Default Dictionary"]
    B --> J["User Dictionary"]
    B --> K["Word Frequency Management"]
    
    L["Global Interface Functions"] --> A
```

Sources: [jieba/__init__.py:53-516]()

The core architecture of Jieba centers around the `Tokenizer` class, which is responsible for managing dictionaries, implementing segmentation algorithms, and providing methods for tokenizing Chinese text. The global interface functions expose the functionality of a default `Tokenizer` instance, making the library easy to use without explicitly creating objects.

## Tokenizer Class

The `Tokenizer` class is the central component of Jieba's architecture. It's defined in [jieba/__init__.py:53-516]() and handles:

- Dictionary loading and initialization
- Building directed acyclic graphs (DAGs) for words in a sentence
- Implementing different segmentation algorithms
- Managing user dictionaries and word frequencies

### Tokenizer Class Structure

```mermaid
classDiagram
    class Tokenizer {
        -dictionary: str
        -FREQ: dict
        -total: int
        -user_word_tag_tab: dict
        -initialized: bool
        -tmp_dir: str
        -cache_file: str
        -lock: RLock
        +__init__(dictionary)
        +initialize(dictionary)
        +get_DAG(sentence)
        +calc(sentence, DAG, route)
        +cut(sentence, cut_all, HMM, use_paddle)
        +cut_for_search(sentence, HMM)
        +tokenize(unicode_sentence, mode, HMM)
        +load_userdict(f)
        +add_word(word, freq, tag)
        +del_word(word)
        +suggest_freq(segment, tune)
        +set_dictionary(dictionary_path)
    }
```

Sources: [jieba/__init__.py:53-516]()

### Main Methods and Properties

| Method/Property | Description |
|-|-|
| `dictionary` | Path to the dictionary file |
| `FREQ` | Dictionary of word frequencies |
| `total` | Total frequency count from dictionary |
| `initialize()` | Loads and initializes the dictionary |
| `get_DAG()` | Builds a directed acyclic graph for a sentence |
| `calc()` | Calculates the optimal path using dynamic programming |
| `cut()` | Main segmentation method with different modes |
| `cut_for_search()` | Segmentation optimized for search engines |
| `tokenize()` | Returns words with their positions in text |
| `load_userdict()` | Loads a user dictionary |
| `add_word()` | Adds a word to the dictionary |
| `del_word()` | Removes a word from the dictionary |

Sources: [jieba/__init__.py:53-516]()

## Dictionary Management System

The dictionary management system is a key component that provides word frequency information essential for the segmentation algorithms.

### Dictionary Architecture

```mermaid
flowchart TD
    A["Dictionary System"] --> B["Default Dictionary\n(dict.txt)"]
    A --> C["User Dictionary"]
    A --> D["Dictionary Cache"]
    
    B --> E["Default Word Frequencies"]
    C --> F["Custom Word Frequencies"]
    
    G["load_userdict()"] --> C
    H["add_word()"] --> F
    I["del_word()"] --> F
    J["suggest_freq()"] --> F
    
    K["Cache Management"] --> L["Marshal serialization"]
    L --> M["Temp file creation"]
    M --> N["Atomic replacement"]
```

Sources: [jieba/__init__.py:24-26](), [jieba/__init__.py:72-91](), [jieba/__init__.py:380-438]()

### Dictionary Initialization Process

The dictionary initialization process is optimized for performance by using a cached version when available:

1. Check if already initialized
2. Check if a cache file exists and is newer than the dictionary file
3. If a valid cache exists, load the frequency dictionary and total from it
4. Otherwise, read the dictionary file and generate the prefix dictionary
5. Cache the result for future use

The `gen_pfdict()` method is responsible for building the frequency dictionary from the raw dictionary file:

```mermaid
flowchart TD
    A["gen_pfdict(f)"] --> B["Initialize lfreq and ltotal"]
    B --> C["Read each line from dictionary file"]
    C --> D["Parse word and frequency"]
    D --> E["Add to lfreq dictionary"]
    E --> F["Increment ltotal"]
    F --> G["Generate prefixes for each word"]
    G --> H["Return lfreq and ltotal"]
```

Sources: [jieba/__init__.py:72-91](), [jieba/__init__.py:93-166]()

## Segmentation Algorithms

Jieba implements several segmentation algorithms to support different use cases.

### Segmentation Modes

| Mode | Method | Description |
|-|-|-|
| Default Mode | `__cut_DAG` | Balances accuracy and efficiency, uses HMM for unknown words |
| Full Mode | `__cut_all` | Returns all possible words found in the dictionary |
| Search Mode | `cut_for_search` | Optimized for search engines with finer granularity |
| No HMM Mode | `__cut_DAG_NO_HMM` | Similar to default mode but doesn't use HMM for unknown words |
| PaddlePaddle Mode | PaddlePaddle | Uses deep learning for improved accuracy |

Sources: [jieba/__init__.py:198-336]()

### Segmentation Workflow

```mermaid
flowchart TD
    A["cut(sentence, cut_all, HMM, use_paddle)"] --> B{"use_paddle?"}
    
    B -- "Yes" --> C["Use PaddlePaddle model"]
    B -- "No" --> D{"cut_all?"}
    
    D -- "Yes" --> E["__cut_all (Full Mode)"]
    D -- "No" --> F{"HMM?"}
    
    F -- "Yes" --> G["__cut_DAG (Default Mode)"]
    F -- "No" --> H["__cut_DAG_NO_HMM"]
    
    G --> I["get_DAG"]
    H --> I
    E --> J["Get all possible words"]
    
    I --> K["calc (Dynamic Programming)"]
    K --> L["Get optimal segmentation"]
    L --> M{"Unknown words?"}
    M -- "Yes" --> N["Use finalseg.cut (HMM)"]
    M -- "No" --> O["Return segmented words"]
    
    N --> O
    J --> O
    C --> O
```

Sources: [jieba/__init__.py:198-336]()

### DAG Construction and Dynamic Programming

Jieba uses a directed acyclic graph (DAG) to represent all possible word combinations in a sentence, then uses dynamic programming to find the path with the highest probability based on word frequencies.

```mermaid
flowchart LR
    subgraph "DAG Construction"
        A["get_DAG(sentence)"] --> B["For each position k"]
        B --> C["Find all words starting at k"]
        C --> D["Store ending positions in DAG[k]"]
    end
    
    subgraph "Dynamic Programming"
        E["calc(sentence, DAG, route)"] --> F["For position from N-1 to 0"]
        F --> G["Find max probability path"]
        G --> H["Store in route[idx]"]
    end
    
    D --> E
```

For a given sentence like "我爱北京天安门":

- The DAG might look like: `{0: [0], 1: [1], 2: [2, 3], 3: [3], 4: [4, 5], 5: [5]}`
- Each key is a position in the sentence, and values are possible ending positions
- Using word frequencies, the optimal path is calculated to find the most likely segmentation

Sources: [jieba/__init__.py:172-196]()

## Global Interface Functions

For convenience, Jieba provides global functions that operate on a default `Tokenizer` instance (`dt`):

### Global Function Architecture

```mermaid
graph TD
    A["Global Interface Functions"] --> B["cut()"]
    A --> C["lcut()"]
    A --> D["cut_for_search()"]
    A --> E["lcut_for_search()"]
    A --> F["add_word()"]
    A --> G["del_word()"]
    A --> H["load_userdict()"]
    A --> I["tokenize()"]
    A --> J["suggest_freq()"]
    
    B --> K["Default Tokenizer\nInstance (dt)"]
    C --> K
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    L["Parallel Processing"] --> M["enable_parallel()"]
    L --> N["disable_parallel()"]
    
    M --> O["Replace global cut functions\nwith parallel versions"]
    N --> P["Restore original cut functions"]
```

Sources: [jieba/__init__.py:519-619]()

### Key Global Functions

| Function | Description |
|-|-|
| `cut(sentence, cut_all=False, HMM=True, use_paddle=False)` | Segment text into words |
| `lcut(...)` | Same as `cut()` but returns a list |
| `cut_for_search(sentence, HMM=True)` | Finer segmentation for search engines |
| `load_userdict(f)` | Load a user dictionary |
| `add_word(word, freq=None, tag=None)` | Add a word to the dictionary |
| `del_word(word)` | Remove a word from the dictionary |
| `suggest_freq(segment, tune=False)` | Suggest a frequency to force a specific segmentation |
| `enable_parallel(processnum=None)` | Enable parallel processing |
| `disable_parallel()` | Disable parallel processing |

Sources: [jieba/__init__.py:519-619]()

## Integration with Other Modules

The core architecture integrates with several other modules to provide enhanced functionality:

```mermaid
graph TD
    A["Jieba Core\n(Tokenizer)"] --> B["finalseg"]
    A --> C["PaddlePaddle\n(Optional)"]
    
    B --> D["HMM-based\nFinal Segmentation"]
    C --> E["Deep Learning\nSegmentation"]
    
    F["Global Interface\nFunctions"] --> A
    
    G["posseg Module"] --> A
    H["analyse Module"] --> A
    
    G --> I["POS Tagging"]
    H --> J["Keyword Extraction"]
```

The core architecture relies on the `finalseg` module for HMM-based segmentation of unknown words and optionally integrates with PaddlePaddle for deep learning-based segmentation. It also serves as the foundation for the `posseg` module (POS tagging) and the `analyse` module (keyword extraction).

Sources: [jieba/__init__.py:14](), [jieba/__init__.py:289-336]()

## Tokenization Process

The complete tokenization process combines all the components described above:

```mermaid
flowchart TD
    A["Chinese Text Input"] --> B["Split by regex patterns"]
    B --> C["Process each block"]
    
    C --> D{"Is Chinese text?"}
    D -- "Yes" --> E["Apply selected\nsegmentation algorithm"]
    D -- "No" --> F["Split by whitespace\nor yield as-is"]
    
    E --> G["Build DAG"]
    G --> H["Apply dynamic programming"]
    H --> I{"Has unknown words?"}
    I -- "Yes" --> J["Apply HMM segmentation"]
    I -- "No" --> K["Output words"]
    J --> K
    
    F --> K
    
    K --> L["Return segmented text"]
```

Sources: [jieba/__init__.py:289-336]()

This diagram illustrates how Jieba processes text from input to final segmentation, showing how the various components work together.

---

# Page: Tokenization & Segmentation Algorithms

# Tokenization & Segmentation Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)
- [jieba/finalseg/__init__.py](jieba/finalseg/__init__.py)

</details>



This page documents the core tokenization and segmentation algorithms used in jieba, a Chinese text segmentation library. It explains how jieba approaches the challenge of segmenting Chinese text, which lacks explicit word boundaries, and details the implementation of its various segmentation strategies.

For information about the dictionary system that powers these algorithms, see [Dictionary System](#2.2).

## Core Segmentation Concepts

Chinese text segmentation presents unique challenges compared to languages that use whitespace as word delimiters. Jieba employs a combination of approaches to effectively segment Chinese text:

1. **Dictionary-based segmentation**: Using a pre-compiled dictionary to identify known words
2. **Graph-based segmentation**: Building a Directed Acyclic Graph (DAG) of potential words
3. **Dynamic programming**: Finding the optimal segmentation path through the graph
4. **Hidden Markov Model (HMM)**: Handling unknown words not in the dictionary

Sources: [jieba/__init__.py:172-196](), [jieba/__init__.py:289-336]()

## Segmentation Modes

Jieba provides several segmentation modes to accommodate different use cases:

```mermaid
flowchart TD
    A["Chinese Text Input"] --> B{"Segmentation Mode"}
    
    B -->|"Default Mode"| C["Precise Segmentation\n__cut_DAG()"]
    B -->|"Full Mode"| D["All Possible Words\n__cut_all()"]
    B -->|"Search Mode"| E["Finer Segmentation\ncut_for_search()"]
    B -->|"PaddlePaddle Mode"| F["Deep Learning-based\nPaddlePaddle LAC"]
    
    C --> G["DAG + Dynamic Programming\n+ HMM for Unknown Words"]
    D --> H["DAG + All Matches"]
    E --> I["Default Cut + N-grams"]
    F --> J["Neural Network Model"]
    
    G --> K["Segmented Text Output"]
    H --> K
    I --> K
    J --> K
```

### Default Mode

The default mode aims for accurate segmentation using a combination of dictionary-based segmentation and HMM for unknown words:

- Constructs a DAG for each sentence
- Uses dynamic programming to find the optimal segmentation path
- Falls back to HMM for unknown words

Sources: [jieba/__init__.py:249-287](), [jieba/__init__.py:289-336]()

### Full Mode

The full mode returns all possible words in the sentence that can be found in the dictionary:

- Constructs a DAG as in default mode
- Returns all possible word combinations rather than the optimal path
- Useful for creating search indexes

Sources: [jieba/__init__.py:198-224](), [jieba/__init__.py:289-336]()

### Search Mode

The search mode is a variant of default mode that provides finer-grained segmentation for search engines:

- First segments text using the default mode
- Additionally extracts all possible 2-character and 3-character subwords from words
- Helps improve search recall by indexing both whole words and subwords

Sources: [jieba/__init__.py:338-354](), [jieba/__init__.py:289-336]()

### PaddlePaddle Mode

This mode uses PaddlePaddle's LAC (Lexical Analysis of Chinese) deep learning model for segmentation:

- Leverages neural networks for segmentation
- Can provide better accuracy for certain domains
- Requires PaddlePaddle to be installed

Sources: [jieba/__init__.py:289-311]()

## DAG-based Segmentation Algorithm

The core of jieba's segmentation is the construction and traversal of a Directed Acyclic Graph (DAG).

```mermaid
flowchart TD
    subgraph "DAG Construction"
        A["get_DAG(sentence)"] --> B["Initialize DAG Dict"]
        B --> C["For each position k in text"]
        C --> D["Find all words starting at k"]
        D --> E["Add ending positions to DAG[k]"]
        E --> F["If no words found, add k to DAG[k]"]
    end
    
    subgraph "Path Finding"
        G["calc(sentence, DAG, route)"] --> H["Initialize route[N] = (0, 0)"]
        H --> I["For positions from N-1 to 0"]
        I --> J["Find max probability path\nusing word frequencies"]
        J --> K["Store best path in route"]
    end
    
    subgraph "Word Cutting"
        L["__cut_DAG()"] --> M["Get DAG and calculate route"]
        M --> N["Follow route to extract words"]
        N --> O["Apply HMM for unknown\nsequences"]
        O --> P["Yield segmented words"]
    end
    
    A --> G
    G --> L
```

### DAG Construction

The DAG maps each position in the text to all possible ending positions of words starting at that position:

1. For each position `k` in the sentence:
   - Check if substring from `k` to `i` exists in the dictionary
   - If it exists, add `i` to DAG[k]
   - If no matches are found, add `k` itself to DAG[k]

Sources: [jieba/__init__.py:180-196]()

### Optimal Path Finding

Once the DAG is constructed, dynamic programming finds the optimal segmentation path:

1. Starting from the end of the sentence, for each position:
   - Calculate the maximum probability path
   - Probability is based on word frequency from the dictionary
   - Formula: `max(log(freq(word)) - log(total) + route[next_pos][0])`

Sources: [jieba/__init__.py:172-178]()

### Word Extraction

With the optimal path determined, words are extracted by following the route:

1. Start from position 0
2. Follow the route to get the end position of the first word
3. Extract the word and move to the next position
4. Repeat until the end of the sentence

Sources: [jieba/__init__.py:249-287](), [jieba/__init__.py:226-247]()

## HMM-based Segmentation for Unknown Words

When the dictionary-based approach encounters unknown words, jieba uses a Hidden Markov Model implemented in the `finalseg` module.

```mermaid
flowchart TD
    A["Unknown Character Sequence"] --> B["HMM Model\nfinalseg.cut()"]
    
    subgraph "HMM States"
        C["B: Beginning of Word"]
        D["M: Middle of Word"]
        E["E: End of Word"]
        F["S: Single Character Word"]
    end
    
    B --> G["Viterbi Algorithm"]
    G --> H["Calculate Optimal State Sequence"]
    
    C --> D
    D --> D
    D --> E
    E --> C
    E --> F
    F --> C
    F --> F
    C --> C
    
    H --> I["Extract Words Based on B,M,E,S Tags"]
    I --> J["Return Segmented Unknown Words"]
```

The HMM uses four states to model character positions within words:
- **B**: Beginning of a word
- **M**: Middle of a word
- **E**: End of a word
- **S**: Single character word

The Viterbi algorithm finds the most probable sequence of these states for the given character sequence, based on:
- Start probabilities (`start_P`)
- Transition probabilities (`trans_P`)
- Emission probabilities (`emit_P`)

Sources: [jieba/finalseg/__init__.py:37-56](), [jieba/finalseg/__init__.py:59-75](), [jieba/finalseg/__init__.py:85-100]()

## Text Processing Flow

The complete text processing flow combines these algorithms:

```mermaid
flowchart TD
    A["Chinese Text Input"] --> B["Tokenizer.cut()"]
    
    B --> C["Split by RegEx Patterns"]
    C --> D{"Is Chinese Text Block?"}
    
    D -->|"Yes"| E["Apply Selected\nSegmentation Mode"]
    D -->|"No"| F["Handle Non-Chinese\nText Blocks"]
    
    E --> G{"Dictionary-based\nSegmentation"}
    G --> H{"Unknown Words?"}
    
    H -->|"Yes, and HMM=True"| I["Apply HMM\nfinalseg.cut()"]
    H -->|"No or HMM=False"| J["Use Dictionary\nSegmentation Result"]
    
    I --> K["Merge Results"]
    J --> K
    F --> K
    
    K --> L["Final Segmented Output"]
```

1. Input text is first split by regular expressions to separate Chinese and non-Chinese blocks
2. For Chinese blocks, the selected segmentation mode is applied:
   - Construct DAG and find optimal path
   - For unknown character sequences, apply HMM if enabled
3. Non-Chinese blocks are handled separately
4. Results are merged to produce the final segmented output

Sources: [jieba/__init__.py:289-336](), [jieba/__init__.py:249-287]()

## Tokenization with Position Information

In addition to basic segmentation, jieba provides tokenization that returns word positions:

```mermaid
flowchart LR
    A["Chinese Text Input"] --> B["tokenize(text, mode)"]
    
    B --> C{"Mode?"}
    
    C -->|"default"| D["Regular Segmentation\ncut()"]
    C -->|"search"| E["Search Mode Segmentation\ncut_for_search()"]
    
    D --> F["For Each Word"]
    E --> F
    
    F --> G["Calculate Start/End\nPositions"]
    G --> H["Yield (word, start, end)"]
```

The `tokenize()` method:
1. Segments text using either the default or search mode
2. Keeps track of character positions
3. Returns tuples of (word, start_pos, end_pos)

This is particularly useful for applications that need to map segmented words back to the original text, such as search highlighting or named entity recognition.

Sources: [jieba/__init__.py:476-507]()

## Performance Optimization

Jieba offers parallel processing to improve performance on multi-core systems:

1. Text is split into lines
2. Lines are distributed to multiple processes
3. Results are collected and yielded in order

This optimization can be enabled using the `enable_parallel()` function and disabled with `disable_parallel()`.

Sources: [jieba/__init__.py:566-619]()

## Summary

Jieba's tokenization and segmentation algorithms combine multiple approaches to effectively handle Chinese text:

1. **Dictionary-based segmentation** provides the foundation, using a DAG and dynamic programming to find optimal segmentation paths
2. **HMM-based segmentation** handles unknown words not found in the dictionary
3. **Multiple modes** (default, full, search, PaddlePaddle) offer flexibility for different use cases
4. **Tokenization with position information** supports advanced text processing applications
5. **Parallel processing** improves performance for large-scale applications

This hybrid approach balances accuracy, flexibility, and performance for Chinese text segmentation tasks.

---

# Page: Dictionary System

# Dictionary System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/dict.txt](jieba/dict.txt)
- [test/test.py](test/test.py)
- [test/test_userdict.py](test/test_userdict.py)
- [test/userdict.txt](test/userdict.txt)

</details>



The Dictionary System in jieba provides the lexical foundation for Chinese word segmentation. It maintains word entries, frequency data, and part-of-speech (POS) tags that drive accurate text tokenization. This document covers the dictionary structure, operations for customizing it, and its role in the segmentation process.

For information about segmentation algorithms that use these dictionaries, see [Tokenization & Segmentation Algorithms](#2.1). For guidance on extending the system with domain-specific vocabulary, see [Custom Dictionaries](#5.1).

## 1. Dictionary Structure

The Dictionary System comprises two main components:

1. Default Dictionary: Pre-compiled lexicon included with jieba
2. User Dictionaries: Custom vocabularies loaded by users

```mermaid
graph TD
    A["Dictionary System"] --> B["Default Dictionary (dict.txt)"]
    A --> C["User Dictionary"]
    
    B --> B1["Word Entries"]
    B1 --> B2["Word"]
    B1 --> B3["Frequency"]
    B1 --> B4["Part-of-Speech Tag"]
    
    C --> C1["Custom Word Entries"]
    C1 --> C2["Word"]
    C1 --> C3["Frequency (optional)"]
    C1 --> C4["Part-of-Speech Tag (optional)"]
    
    A --> D["Dictionary Operations"]
    D --> D1["load_userdict()"]
    D --> D2["add_word()"]
    D --> D3["del_word()"]
    D --> D4["suggest_freq()"]
```

Sources: [jieba/dict.txt:1-3383](), [test/userdict.txt:1-11]()

### 1.1 Default Dictionary Format

The default dictionary (`dict.txt`) follows this format:

```
word frequency part-of-speech
```

Each line contains:
- A word or term
- A frequency value (integer)
- A part-of-speech tag

Example entries:

```
AT&T 3 nz
B超 3 n
c# 3 nz
C# 3 nz
c++ 3 nz
C++ 3 nz
T恤 4 n
A座 3 n
```

The frequency affects the segmentation algorithm - words with higher frequencies are more likely to be chosen during segmentation.

Sources: [jieba/dict.txt:1-10]()

### 1.2 User Dictionary Format

User dictionaries follow a similar but more flexible format:

```
word [frequency] [part-of-speech]
```

With user dictionaries:
- The word is required
- Frequency and part-of-speech are optional

Example entries:

```
云计算 5
李小福 2 nr
创新办 3 i
easy_install 3 eng
好用 300
韩玉赏鉴 3 nz
八一双鹿 3 nz
台中
凱特琳 nz
```

When frequency is omitted, a default value is assigned. When part-of-speech is omitted, a default tag is used.

Sources: [test/userdict.txt:1-10]()

## 2. Dictionary Operations

The Dictionary System provides several operations for customization:

### 2.1 Loading User Dictionaries

Custom dictionaries can be loaded to enhance word recognition:

```python
import jieba
jieba.load_userdict("userdict.txt")
```

This operation allows adding domain-specific terms to improve segmentation accuracy.

Sources: [test/test_userdict.py:6]()

### 2.2 Adding and Removing Words

Words can be programmatically added to or removed from the dictionary:

```python
# Add words
jieba.add_word('石墨烯')
jieba.add_word('凱特琳')

# Remove words
jieba.del_word('自定义词')
```

These operations are useful for runtime dictionary adjustments.

Sources: [test/test_userdict.py:9-11]()

### 2.3 Adjusting Word Frequency

Word frequencies can be retrieved and adjusted:

```python
# Get current frequency
freq = jieba.get_FREQ(word)

# Suggest new frequency for word combination
new_freq = jieba.suggest_freq(('中', '出'), True)
```

Frequency adjustments can resolve ambiguous segmentations by influencing the algorithm's word boundary decisions.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Jieba" as Jieba
    participant "Dictionary" as Dict
    
    User->>Jieba: load_userdict("userdict.txt")
    Jieba->>Dict: Parse and add entries
    
    User->>Jieba: add_word("新词")
    Jieba->>Dict: Add entry
    
    User->>Jieba: del_word("旧词")
    Jieba->>Dict: Remove entry
    
    User->>Jieba: get_FREQ("word")
    Dict-->>Jieba: Return frequency
    Jieba-->>User: Return frequency
    
    User->>Jieba: suggest_freq(("中", "出"), True)
    Jieba->>Dict: Adjust frequency
    Jieba-->>User: Return new frequency
```

Sources: [test/test_userdict.py:37-47]()

## 3. Dictionary Integration in Segmentation

The Dictionary System is central to jieba's segmentation process:

1. When text is input, jieba consults the dictionary to identify known words
2. Word frequencies influence the construction of a Directed Acyclic Graph (DAG)
3. Dynamic programming selects the optimal path through this graph
4. Words not found in the dictionary can be processed through HMM-based segmentation

```mermaid
graph TD
    A["Input Text"] --> B["Tokenizer"]
    B --> C["Dictionary Lookup"]
    C --> D["Default Dictionary"]
    C --> E["User Dictionary"]
    C --> F["Word Recognition"]
    F --> G["DAG Construction"]
    G --> H["Dynamic Programming"]
    H --> I["Optimal Path Selection"]
    I --> J["Unknown Word Detection"]
    J --> K["HMM-based Segmentation"]
    J --> L["Final Segmentation Result"]
```

Sources: [test/test.py:7-9]()

## 4. Dictionary Impact Examples

The following examples demonstrate how the dictionary affects segmentation:

### 4.1 Basic Segmentation

Without dictionary customization, jieba uses its default dictionary:

```python
import jieba
result = jieba.cut("我不喜欢日本和服。")
print(" / ".join(result))
# Output: 我 / 不 / 喜欢 / 日本 / 和服 / 。
```

### 4.2 Custom Dictionary Impact

Adding domain-specific words improves segmentation:

```python
jieba.add_word('石墨烯')
result = jieba.cut("石墨烯是一种新材料")
print(" / ".join(result))
# Output: 石墨烯 / 是 / 一种 / 新 / 材料
```

### 4.3 Frequency Adjustment Impact

For ambiguous cases, frequency adjustment helps:

```python
# Before adjustment 
result = jieba.cut("我们中出了一个叛徒", HMM=False)
print('/'.join(result))
# Output: 我们 / 中出 / 了 / 一个 / 叛徒

# After adjustment
jieba.suggest_freq(('中', '出'), True)
result = jieba.cut("我们中出了一个叛徒", HMM=False)
print('/'.join(result))
# Output: 我们 / 中 / 出 / 了 / 一个 / 叛徒
```

Sources: [test/test_userdict.py:37-48](), [test/test.py:13-18]()

## 5. Best Practices

### 5.1 Creating Effective User Dictionaries

For optimal results:

1. Include domain-specific terms not in the default dictionary
2. Assign appropriate frequencies - higher values make words more likely to be selected
3. Include part-of-speech tags when needed for POS tagging

Example of a well-structured user dictionary:

```
云计算 5
李小福 2 nr
创新办 3 i
easy_install 3 eng
好用 300
```

### 5.2 Choosing Dictionary Operations

| Operation | When to Use |
|-----------|-------------|
| `load_userdict()` | For bulk additions of domain-specific terms |
| `add_word()` | For programmatically adding individual words |
| `del_word()` | To remove terms causing incorrect segmentation |
| `suggest_freq()` | To fine-tune segmentation of ambiguous combinations |

### 5.3 Performance Considerations

- Large dictionaries improve coverage but may slow segmentation
- Consider loading user dictionaries during application initialization
- Use the HMM parameter strategically to balance accuracy and performance

## 6. Conclusion

The Dictionary System forms the knowledge foundation of jieba, providing the vocabulary and frequency information essential for accurate Chinese text segmentation. By understanding and customizing dictionaries, you can significantly improve segmentation accuracy for domain-specific applications.

---

# Page: Feature Modules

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

# Page: Part-of-Speech Tagging

# Part-of-Speech Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/posseg/__init__.py](jieba/posseg/__init__.py)
- [jieba/posseg/viterbi.py](jieba/posseg/viterbi.py)
- [test/demo.py](test/demo.py)
- [test/test_pos.py](test/test_pos.py)

</details>



## Introduction

Part-of-Speech (POS) tagging in jieba provides functionality to assign grammatical tags to words in Chinese text. This module extends jieba's core segmentation capabilities by adding linguistic information that identifies each word's grammatical category (noun, verb, adjective, etc.). For information about the core segmentation algorithms, see [Tokenization & Segmentation Algorithms](#2.1).

Sources: [jieba/posseg/__init__.py:1-310]()

## Overview

The POS tagging system is implemented in the `jieba.posseg` module, which combines jieba's word segmentation capabilities with a Hidden Markov Model (HMM) to determine appropriate part-of-speech tags for each word. The system provides both simple APIs for common usage and customizable components for advanced applications.

```mermaid
flowchart TD
    A["Chinese Text"] --> B["jieba.posseg.cut()"]
    B --> C["Word Segmentation"]
    C --> D["HMM-based POS Tagging"]
    D --> E["Tagged Words (word/tag pairs)"]
    
    subgraph "Components"
        F["POSTokenizer Class"]
        G["Viterbi Algorithm"]
        H["Probability Models"]
        I["Word-Tag Dictionary"]
    end
    
    B --> F
    F --> C
    F --> I
    D --> G
    G --> H
```

Sources: [jieba/posseg/__init__.py:77-107](), [jieba/posseg/viterbi.py:14-53]()

## Usage Example

Using jieba's POS tagging is straightforward with the `jieba.posseg.cut()` function:

```python
import jieba.posseg as pseg
words = pseg.cut("我爱北京天安门")
for word, flag in words:
    print('%s %s' % (word, flag))
```

Output:
```
我 r
爱 v
北京 ns
天安门 ns
```

Each word is returned as a `pair` object containing both the word and its POS tag.

Sources: [test/demo.py:60-66]()

## POS Tag Meanings

The POS tags used by jieba follow common Chinese linguistic conventions. Some of the most frequently used tags include:

| Tag | Meaning | Example |
|-----|---------|---------|
| n | Noun | 桌子 (table) |
| v | Verb | 吃 (eat) |
| a | Adjective | 美丽 (beautiful) |
| d | Adverb | 很 (very) |
| r | Pronoun | 我 (I) |
| m | Numeral | 一 (one) |
| q | Quantifier | 个 (measure word) |
| ns | Place name | 北京 (Beijing) |
| t | Time word | 今天 (today) |
| f | Direction | 上 (up) |
| x | Non-lexeme | 的 (de, particle) |
| eng | English word | hello |

Sources: [jieba/posseg/__init__.py:144-148]()

## Internal Architecture

### System Components

The POS tagging system consists of several key components working together:

```mermaid
classDiagram
    class "jieba.posseg" {
        +cut()
        +lcut()
        +POSTokenizer
        +pair
    }
    
    class "POSTokenizer" {
        -tokenizer
        -word_tag_tab
        +__init__(tokenizer)
        +load_word_tag(f)
        +cut(sentence, HMM)
        +lcut(sentence, HMM)
    }
    
    class "pair" {
        +word
        +flag
        +__init__(word, flag)
        +__unicode__()
        +__str__()
    }
    
    class "viterbi" {
        +viterbi(obs, states, start_p, trans_p, emit_p)
    }
    
    "jieba.posseg" --> "POSTokenizer" : creates
    "jieba.posseg" --> "pair" : returns
    "POSTokenizer" --> "viterbi" : uses
    "POSTokenizer" --> "jieba.Tokenizer" : extends
```

Sources: [jieba/posseg/__init__.py:44-75](), [jieba/posseg/__init__.py:77-254](), [jieba/posseg/viterbi.py:14-53]()

### Data Flow Process

The POS tagging process follows these main steps:

```mermaid
sequenceDiagram
    participant User
    participant "jieba.posseg.cut()"
    participant "POSTokenizer"
    participant "jieba.Tokenizer"
    participant "Viterbi Algorithm"
    participant "HMM Models"
    
    User->>+"jieba.posseg.cut()": cut(text, HMM=True)
    "jieba.posseg.cut()"->>+"POSTokenizer": __cut_internal(text, HMM)
    "POSTokenizer"->>+"jieba.Tokenizer": get_DAG(sentence)
    "jieba.Tokenizer"-->>-"POSTokenizer": DAG
    
    alt HMM enabled
        "POSTokenizer"->>+"Viterbi Algorithm": viterbi(sentence, states, start_p, trans_p, emit_p)
        "Viterbi Algorithm"->>+"HMM Models": Load probability models
        "HMM Models"-->>-"Viterbi Algorithm": Probability data
        "Viterbi Algorithm"-->>-"POSTokenizer": prob, pos_list
    end
    
    "POSTokenizer"-->>-"jieba.posseg.cut()": yield pair(word, tag)
    "jieba.posseg.cut()"-->>-User: Iterator of word/tag pairs
```

Sources: [jieba/posseg/__init__.py:117-250](), [jieba/posseg/viterbi.py:14-53]()

## Implementation Details

### The `pair` Class

The `pair` class represents a word and its POS tag as a single unit:

- It has two main attributes: `word` and `flag` (the POS tag)
- Implements special methods for string representation, equality comparison, and iteration
- When printed, displays in the format `word/tag`

Sources: [jieba/posseg/__init__.py:44-75]()

### The `POSTokenizer` Class

The `POSTokenizer` class extends jieba's core tokenizer with POS tagging capabilities:

- Initializes with a jieba tokenizer instance
- Loads word-tag dictionary from the same dictionary file used for segmentation
- Provides methods for cutting Chinese text with POS tags
- Supports custom dictionaries via the tokenizer's user dictionary functionality
- Implements different cutting strategies based on the text and configuration

Sources: [jieba/posseg/__init__.py:77-213]()

### Tagging Algorithm

The POS tagging in jieba uses a Hidden Markov Model (HMM) implemented with the Viterbi algorithm:

```mermaid
flowchart LR
    A["Chinese Sentence"] --> B["Word Segmentation"]
    B --> C["Candidate Words"]
    C --> D["HMM Model"]
    D --> E["Viterbi Algorithm"]
    
    subgraph "Probability Models"
        F["Initial State Probabilities<br>(prob_start.p)"]
        G["Transition Probabilities<br>(prob_trans.p)"]
        H["Emission Probabilities<br>(prob_emit.p)"]
        I["Character State Table<br>(char_state_tab.p)"]
    end
    
    D --> F
    D --> G
    D --> H
    D --> I
    
    E --> J["Optimal Tag Sequence"]
    J --> K["Word/Tag Pairs"]
```

The algorithm works by:
1. Loading probability models for initial states, state transitions, and emissions
2. Building a trellis of possible tag sequences using the Viterbi algorithm
3. Finding the most likely path through the trellis using dynamic programming
4. Returning the optimal tag sequence for the given words

Sources: [jieba/posseg/viterbi.py:14-53](), [jieba/posseg/__init__.py:10-41]()

## Integration with Core Jieba

The POS tagging module integrates with jieba's core functionality:

```mermaid
flowchart TD
    A["jieba.posseg"] --> B["POSTokenizer"]
    B --> C["jieba.Tokenizer"]
    A --> D["Global Interface<br>cut(), lcut()"]
    D --> E["Parallel Processing<br>optional"]
    
    F["User Input"] --> G["jieba.posseg.cut()"]
    G --> H["Word Segmentation<br>via core jieba"]
    H --> I["POS Tagging<br>via HMM"]
    I --> J["Tagged Result"]
    
    K["PaddlePaddle Integration<br>optional"] --> G
    G --> K
```

Key integration points:
- The `POSTokenizer` wraps a jieba `Tokenizer` instance
- Dictionary management is shared between segmentation and tagging
- Global interface functions (`cut()`, `lcut()`) support parallel processing
- Optional PaddlePaddle integration for improved accuracy

Sources: [jieba/posseg/__init__.py:273-310]()

## Advanced Features

### Customization

The POS tagging system supports several customization options:

1. **Custom Dictionaries**: Load custom dictionaries with word-tag pairs
2. **HMM Control**: Disable HMM-based tagging for better performance when dictionary coverage is good
3. **PaddlePaddle Integration**: Use deep learning models for improved tagging accuracy
4. **Parallel Processing**: Enable parallel processing for better performance on multi-core systems

Sources: [jieba/posseg/__init__.py:112-116](), [jieba/posseg/__init__.py:273-310]()

### PaddlePaddle Integration

For improved tagging accuracy, jieba.posseg supports optional integration with PaddlePaddle:

```python
# Enable PaddlePaddle-based POS tagging
words = pseg.cut("我爱北京天安门", use_paddle=True)
```

This requires the PaddlePaddle package to be installed.

Sources: [jieba/posseg/__init__.py:280-291]()

## Summary

The part-of-speech tagging functionality in jieba enables linguistic analysis of Chinese text by identifying the grammatical category of each word. It builds on jieba's core segmentation functionality and implements a Hidden Markov Model with the Viterbi algorithm for accurate tagging. The system is accessible through simple APIs while providing customization options for advanced users.

---

# Page: Keyword Extraction

# Keyword Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__main__.py](jieba/__main__.py)
- [jieba/analyse/__init__.py](jieba/analyse/__init__.py)
- [jieba/analyse/textrank.py](jieba/analyse/textrank.py)
- [jieba/analyse/tfidf.py](jieba/analyse/tfidf.py)
- [test/extract_tags.py](test/extract_tags.py)
- [test/test_lock.py](test/test_lock.py)

</details>



## Purpose and Overview

This document details the keyword extraction capabilities of Jieba, an essential feature for identifying significant terms in Chinese text. Jieba provides two primary algorithms for keyword extraction:

1. **TF-IDF** (Term Frequency-Inverse Document Frequency): A statistical method that evaluates word importance based on frequency in a document relative to a corpus
2. **TextRank**: A graph-based ranking algorithm inspired by Google's PageRank

Keyword extraction is particularly valuable for text summarization, search engine optimization, content categorization, and information retrieval from Chinese documents.

Sources: [jieba/analyse/__init__.py:1-19](), [jieba/analyse/tfidf.py:75-87](), [jieba/analyse/textrank.py:69-80]()

## Architecture Overview

```mermaid
flowchart TD
    A["Chinese Text"] --> B["Segmentation"]
    B --> C{"Algorithm Selection"}
    
    C -->|"TF-IDF"| D["TFIDF Class"]
    C -->|"TextRank"| E["TextRank Class"]
    
    D --> F["extract_tags()"]
    E --> G["extract_tags()"]
    
    F --> H["Ranked Keywords"]
    G --> H
    
    I["Stop Words"] -.-> D
    I -.-> E
    J["IDF Dictionary"] -.-> D
    K["POS Filtering"] -.-> D
    K -.-> E
```

The diagram above illustrates the keyword extraction flow. Text is first segmented using Jieba's core tokenizer, then processed by either the TF-IDF or TextRank algorithm to produce a ranked list of keywords.

Sources: [jieba/analyse/__init__.py:1-19](), [jieba/analyse/tfidf.py:59-116](), [jieba/analyse/textrank.py:57-110]()

## Core Classes and Relationships

```mermaid
classDiagram
    class KeywordExtractor {
        +STOP_WORDS
        +set_stop_words()
        +extract_tags()
    }
    
    class TFIDF {
        +tokenizer
        +postokenizer
        +stop_words
        +idf_loader
        +set_idf_path()
        +extract_tags()
    }
    
    class TextRank {
        +tokenizer
        +postokenizer
        +stop_words
        +pos_filt
        +span
        +pairfilter()
        +textrank()
        +extract_tags()
    }
    
    class IDFLoader {
        +path
        +idf_freq
        +median_idf
        +set_new_path()
        +get_idf()
    }
    
    class UndirectWeightedGraph {
        +graph
        +d
        +addEdge()
        +rank()
    }
    
    KeywordExtractor <|-- TFIDF
    KeywordExtractor <|-- TextRank
    TFIDF --> IDFLoader
    TextRank --> UndirectWeightedGraph
```

This diagram shows the inheritance and composition relationships between the keyword extraction classes. Both `TFIDF` and `TextRank` extend the base `KeywordExtractor` class, which provides common functionality like stop word management.

Sources: [jieba/analyse/tfidf.py:15-116](), [jieba/analyse/textrank.py:13-110]()

## TF-IDF Algorithm

The TF-IDF algorithm identifies keywords by evaluating:
- How frequently a word appears in the document (Term Frequency)
- How rare the word is across all documents (Inverse Document Frequency)

### TF-IDF Workflow

```mermaid
flowchart TD
    A["Input Text"] --> B["Segmentation"]
    B --> C["Calculate Term Frequency (TF)"]
    D["IDF Dictionary"] --> E["Lookup IDF Values"]
    C --> F["Multiply TF × IDF"]
    E --> F
    F --> G["Rank Words by TF-IDF Score"]
    G --> H["Return Top K Keywords"]
    
    I["Stop Words"] -.-> B
    J["POS Filters"] -.-> B
```

### Implementation Details

The `TFIDF` class handles keyword extraction using the TF-IDF algorithm:

1. **Initialization**: Loads default or custom IDF dictionary
2. **Tokenization**: Uses Jieba's tokenizer to segment the input text
3. **Filtering**: Removes stop words and words shorter than 2 characters
4. **Scoring**: Calculates TF-IDF score for each word
5. **Ranking**: Returns the top K words by TF-IDF score

The default IDF dictionary is stored in `idf.txt` and contains precalculated IDF values for common Chinese words.

Sources: [jieba/analyse/tfidf.py:59-116](), [jieba/analyse/tfidf.py:35-57]()

## TextRank Algorithm

TextRank is a graph-based algorithm that ranks words based on their co-occurrence relationships within a text window.

### TextRank Workflow

```mermaid
flowchart TD
    A["Input Text"] --> B["POS Tagging"]
    B --> C["Build Word Graph"]
    C --> D["Calculate TextRank Scores"]
    D --> E["Rank Words by Score"]
    E --> F["Return Top K Keywords"]
    
    G["POS Filters"] -.-> B
    H["Stop Words"] -.-> B
    I["Window Size"] -.-> C
```

### Implementation Details

The `TextRank` class implements the algorithm:

1. **POS Tagging**: Tags words with part-of-speech information
2. **Graph Construction**: 
   - Creates a graph where nodes are words
   - Adds edges between words that co-occur within a sliding window (default: 5 words)
   - Edge weight is the co-occurrence frequency
3. **Ranking**: 
   - Applies the TextRank algorithm (similar to PageRank)
   - Iteratively updates node weights based on connected nodes
4. **Filtering**: By default, only keeps nouns (`n`), verbs (`v`), proper nouns (`ns`), and verbal nouns (`vn`)

The `UndirectWeightedGraph` class manages the graph structure and implements the ranking algorithm with a damping factor of 0.85 (same as PageRank).

Sources: [jieba/analyse/textrank.py:13-54](), [jieba/analyse/textrank.py:57-110]()

## API Usage

### Basic Usage

To extract keywords using the default TF-IDF algorithm:

```python
import jieba.analyse

text = "自然语言处理是计算机科学领域与人工智能领域中的一个重要方向"
keywords = jieba.analyse.extract_tags(text, topK=5)
print(keywords)  # ['自然语言', '领域', '计算机科学', '人工智能', '重要']
```

To use the TextRank algorithm:

```python
keywords = jieba.analyse.textrank(text, topK=5)
print(keywords)  # ['自然语言', '计算机科学', '人工智能', '领域', '重要']
```

### Advanced Options

Both algorithms support:

| Parameter | Description |
|-----------|-------------|
| `topK` | Number of keywords to return (default: 20) |
| `withWeight` | Whether to include weights in results (default: False) |
| `allowPOS` | Only extract words with specific POS tags |
| `withFlag` | Whether to include POS tags in results (only with allowPOS) |

Example with weights:

```python
keywords = jieba.analyse.extract_tags(text, withWeight=True, topK=5)
# [('自然语言', 0.4289), ('领域', 0.3834), ...]
```

Sources: [jieba/analyse/__init__.py:9-14](), [jieba/analyse/tfidf.py:75-116](), [jieba/analyse/textrank.py:69-110]()

## Customization Options

### Stop Words

Stop words are common words that add little meaning and should be filtered out during keyword extraction. You can set custom stop words:

```python
import jieba.analyse

jieba.analyse.set_stop_words('stop_words.txt')
```

The stop words file should contain one word per line.

### IDF Dictionary

For TF-IDF, you can set a custom IDF dictionary:

```python
jieba.analyse.set_idf_path('idf.txt.big')
```

The IDF file format requires each line to contain a word and its IDF value separated by a space.

### Creating Custom Instances

You can create custom instances of the extraction algorithms:

```python
from jieba.analyse import TFIDF, TextRank

custom_tfidf = TFIDF(idf_path='custom_idf.txt')
custom_tfidf.set_stop_words('custom_stop_words.txt')

custom_textrank = TextRank()
custom_textrank.set_stop_words('custom_stop_words.txt')
```

Sources: [jieba/analyse/__init__.py:16-18](), [jieba/analyse/tfidf.py:61-73](), [jieba/analyse/textrank.py:58-63]()

## Integration with Other Components

### With POS Tagging

You can filter keywords by POS tags:

```python
keywords = jieba.analyse.extract_tags(text, allowPOS=('n', 'ns', 'v'))  # Only nouns and verbs
```

### With Whoosh Search Engine

Jieba provides `ChineseAnalyzer` for integration with the Whoosh search engine:

```python
from jieba.analyse import ChineseAnalyzer
analyzer = ChineseAnalyzer()
```

This enables full-text indexing of Chinese documents with Whoosh.

Sources: [jieba/analyse/__init__.py:4-7](), [jieba/analyse/tfidf.py:75-87](), [jieba/analyse/textrank.py:69-80]()

## Comparison of TF-IDF vs TextRank

| Feature | TF-IDF | TextRank |
|---------|--------|----------|
| **Approach** | Statistical | Graph-based |
| **External Data** | Requires IDF dictionary | Self-contained |
| **Best For** | Domain-specific texts | General texts |
| **Computation** | Faster | More resource-intensive |
| **Context Sensitivity** | Lower | Higher |
| **Default POS Filter** | None | 'ns', 'n', 'vn', 'v' |

Generally, TF-IDF is faster and works well when you have a good IDF dictionary matching your domain. TextRank better captures semantic relationships between words but is more computational intensive.

Sources: [jieba/analyse/tfidf.py:75-116](), [jieba/analyse/textrank.py:69-110]()

---

# Page: HMM Models

# HMM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/finalseg/__init__.py](jieba/finalseg/__init__.py)
- [jieba/finalseg/prob_emit.py](jieba/finalseg/prob_emit.py)
- [jieba/finalseg/prob_start.py](jieba/finalseg/prob_start.py)
- [jieba/finalseg/prob_trans.py](jieba/finalseg/prob_trans.py)
- [jieba/posseg/char_state_tab.py](jieba/posseg/char_state_tab.py)
- [jieba/posseg/prob_emit.py](jieba/posseg/prob_emit.py)
- [jieba/posseg/prob_start.py](jieba/posseg/prob_start.py)
- [jieba/posseg/prob_trans.py](jieba/posseg/prob_trans.py)

</details>



This document provides a detailed explanation of the Hidden Markov Model (HMM) implementation in Jieba. These models are primarily used for two purposes: segmenting unknown words in the `finalseg` module and performing part-of-speech (POS) tagging in the `posseg` module. If you're looking for information about keyword extraction or custom dictionaries, please refer to [Keyword Extraction](#3.2) or [Custom Dictionaries](#5.1) respectively.

## 1. HMM Overview in Jieba

Hidden Markov Models in Jieba employ a character position tagging approach using four states: B(egin), M(iddle), E(nd), and S(ingle) to represent a character's position within a word. This approach is particularly valuable for handling out-of-vocabulary (OOV) words that aren't found in Jieba's dictionary.

```mermaid
graph TD
    subgraph "HMM Model Components"
        A["Start Probabilities"] --> D["Viterbi Algorithm"]
        B["Transition Probabilities"] --> D
        C["Emission Probabilities"] --> D
        D --> E["Most Likely Character Sequence<br/>(BMES Tags)"]
    end
    
    subgraph "Character States"
        F["B - Beginning of Word"]
        G["M - Middle of Word"]
        H["E - End of Word"]
        I["S - Single Character Word"]
    end
```

Sources: [jieba/finalseg/__init__.py:37-56](), [jieba/finalseg/prob_start.py:1-4](), [jieba/finalseg/prob_trans.py:1-4](), [jieba/finalseg/prob_emit.py:1-1077]()

## 2. HMM State Transition Model

The BMES tagging system follows specific transition rules that form the foundation of the HMM used in Jieba.

```mermaid
stateDiagram-v2
    direction LR
    
    B --> M: "Can transition to"
    B --> E: "Can transition to"
    M --> M: "Can transition to"
    M --> E: "Can transition to"
    E --> B: "Can transition to"
    E --> S: "Can transition to"
    S --> B: "Can transition to" 
    S --> S: "Can transition to"
    
    note right of B: "Beginning character of a word"
    note right of M: "Middle character of a word"
    note right of E: "Ending character of a word"
    note right of S: "Single character word"
```

These transition constraints are defined in the `PrevStatus` dictionary in `finalseg` module, which specifies the valid previous states for each current state:

```
B: 'ES' (B can follow E or S)
M: 'MB' (M can follow M or B)
S: 'SE' (S can follow S or E)
E: 'BM' (E can follow B or M)
```

Sources: [jieba/finalseg/__init__.py:15-20](), [jieba/finalseg/prob_trans.py:1-4]()

## 3. Probability Models

Jieba's HMM implementation relies on three probability distributions:

### 3.1 Start Probabilities

Initial probabilities that a sentence begins with a character in each state (B, M, E, or S):

| State | Probability Value | Meaning |
|-------|------------------|---------|
| B | -0.26268660809250016 | Begin state is likely at start |
| E | -3.14e+100 | End state is impossible at start |
| M | -3.14e+100 | Middle state is impossible at start |
| S | -1.4652633398537678 | Single character state is possible at start |

Note: Probabilities are stored in log space for numerical stability.

Sources: [jieba/finalseg/prob_start.py:1-4]()

### 3.2 Transition Probabilities

Probabilities of transitioning from one state to another:

| From | To | Probability |
|------|-----|------------|
| B | E | -0.510825623765990 |
| B | M | -0.916290731874155 |
| E | B | -0.5897149736854513 |
| E | S | -0.8085250474669937 |
| M | E | -0.33344856811948514 |
| M | M | -1.2603623820268226 |
| S | B | -0.7211965654669841 |
| S | S | -0.6658631448798212 |

These transition probabilities were learned from a labeled corpus and reflect the constraints of the BMES tagging system.

Sources: [jieba/finalseg/prob_trans.py:1-4]()

### 3.3 Emission Probabilities

Probabilities of each state emitting specific Chinese characters. For example, the probability of state 'B' emitting the character '一' is -3.6544978750449433 (in log space).

The emission probabilities are stored in a large dictionary with states as keys and character-probability mappings as values. These probabilities were derived from a labeled corpus of Chinese text.

Sources: [jieba/finalseg/prob_emit.py:1-1077]()

## 4. Viterbi Algorithm Implementation

Jieba uses the Viterbi algorithm to find the most likely sequence of states (BMES) given an observed sequence of Chinese characters. This dynamic programming approach efficiently finds the best path through the HMM.

```mermaid
flowchart TD
    A["Initialize First Character<br/>V[0][state] = start_prob + emit_prob"]
    B["For each subsequent character t"]
    C["For each possible state y"]
    D["Find most probable previous state<br/>by calculating transition probabilities"]
    E["Update V[t][y] and path"]
    F["Find final most probable state<br/>(must be E or S)"]
    G["Return final path"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> |"Next state"| C
    E --> |"Next character"| B
    B --> |"All characters processed"| F
    F --> G
```

The Viterbi algorithm in Jieba works as follows:

1. Initialize the first character's probability for each state
2. For each subsequent character:
   - For each possible state, calculate the probability of reaching it from previous states
   - Store the most probable path to that state
3. Find the most probable final state (must be E or S for valid words)
4. Return the sequence of states that led to the final state

Sources: [jieba/finalseg/__init__.py:37-56]()

## 5. HMM-based Segmentation Process

The complete HMM-based word segmentation process in Jieba works as follows:

```mermaid
flowchart TD
    A["Input Chinese Text"] --> B["Split by Han Characters"]
    B --> C{"For Each Han Block"}
    C --> D["Apply HMM Segmentation<br/>using Viterbi algorithm"]
    D --> E["Get BMES Sequence"]
    E --> F["Convert BMES Sequence<br/>to Word Boundaries"]
    F --> G["Output Segmented Words"]
    
    subgraph "HMM Processing"
        D
        E
        F
    end
    
    subgraph "Non-Han Processing"
        C --> H["Split by Regex for<br/>Numbers/Letters"]
        H --> G
    end
```

The segmentation process in `finalseg` module:

1. Input text is first split to separate Han characters from non-Han sequences
2. For Han character blocks, HMM segmentation is applied:
   - The Viterbi algorithm finds the most likely BMES sequence
   - Words are extracted based on the BMES tags (B begins a word, E ends it, etc.)
3. Non-Han blocks are segmented using regex patterns
4. All segments are combined to produce the final segmentation

Sources: [jieba/finalseg/__init__.py:59-100]()

## 6. HMM Integration in Jieba Architecture

HMM models are primarily used in two modules within Jieba:

```mermaid
graph TD
    A["Jieba Main Cut Function"] --> B["Dictionary-based<br/>Segmentation"]
    B --> C{"Unknown Words?"}
    C -->|"Yes"| D["finalseg HMM Model<br/>For Unknown Word Detection"]
    C -->|"No"| E["Final Segmentation"]
    D --> E
    
    F["posseg Module<br/>Part-of-Speech Tagging"] --> G["Word Segmentation"]
    G --> H["POS HMM Tagging<br/>More complex state model"]
    H --> I["Words with POS Tags"]
```

HMM segmentation serves two main purposes in Jieba:

1. In the core segmentation process, HMM is used as a fallback method for handling out-of-vocabulary words not found in the dictionary.

2. In the Part-of-Speech tagging module (`posseg`), a more complex HMM is used that combines both segmentation and POS tagging. This model uses state pairs like `(B, 'n')` to represent both the position of a character in a word and its part of speech.

Sources: [jieba/finalseg/__init__.py:1-100](), [jieba/posseg/prob_emit.py:1-3000](), [jieba/posseg/prob_start.py:1-256](), [jieba/posseg/char_state_tab.py:1-1200]()

## 7. HMM Model Loading Mechanism

The HMM models in Jieba are loaded from pre-computed probability files:

```mermaid
flowchart LR
    A["finalseg Module"] --> B["load_model()"]
    B --> C["prob_start.p<br/>Starting Probabilities"]
    B --> D["prob_trans.p<br/>Transition Probabilities"]
    B --> E["prob_emit.p<br/>Emission Probabilities"]
    
    subgraph "Non-Jython Platform"
        F["Import from .py files<br/>prob_start.py, prob_trans.py, prob_emit.py"]
        A --> F
    end
    
    subgraph "Jython Platform"
        A --> B
    end
```

The model loading has a platform-specific implementation:

1. On Jython (Java-based Python implementation), the models are loaded from pickle files using `get_module_res()`
2. On standard Python platforms, the models are imported directly from Python modules that define the probability distributions

This architecture allows for consistent behavior across different Python implementations.

Sources: [jieba/finalseg/__init__.py:23-34]()

## 8. POS Tagging with HMM

The Part-of-Speech tagging in the `posseg` module uses a more complex HMM model that incorporates both character position and POS information. The states are pairs like `(B, 'n')` which indicate a character is at the beginning of a noun.

The POS tagging HMM follows a similar structure to the segmentation HMM but with a much larger state space to account for the different part-of-speech tags. The emission probabilities in `posseg/prob_emit.py` map from these compound states to character probabilities.

A character state transition table in `posseg/char_state_tab.py` provides information about the possible transitions between character position and POS tag combinations.

Sources: [jieba/posseg/prob_emit.py:1-3000](), [jieba/posseg/prob_start.py:1-256](), [jieba/posseg/char_state_tab.py:1-1200]()

## 9. Summary

The HMM models in Jieba provide a statistical approach to word segmentation and POS tagging, particularly valuable for handling unknown words. The implementation uses:

1. The BMES tagging scheme to represent character positions in words
2. Pre-computed probability distributions for start, transition, and emission probabilities
3. The Viterbi algorithm for decoding the most likely sequence of states
4. Platform-specific model loading for compatibility with different Python implementations
5. Extended states for combined segmentation and POS tagging

These HMM models complement the dictionary-based approach of Jieba, providing robustness in handling out-of-vocabulary words and enabling accurate part-of-speech tagging.

---

# Page: Integration & Extensions

# Integration & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/_compat.py](jieba/_compat.py)
- [jieba/analyse/analyzer.py](jieba/analyse/analyzer.py)
- [test/test_paddle.py](test/test_paddle.py)
- [test/test_paddle_postag.py](test/test_paddle_postag.py)
- [test/test_whoosh.py](test/test_whoosh.py)

</details>



This document covers the integration capabilities of jieba with external systems and extensions that enhance its functionality. It explains how to integrate jieba with search engines like Whoosh, deep learning frameworks like PaddlePaddle, and how to leverage parallelization for improved performance. For information about the core functionality, see [Core Architecture](#2).

## PaddlePaddle Integration

Jieba provides integration with PaddlePaddle, a deep learning framework developed by Baidu, to enhance Chinese text segmentation accuracy using neural networks. This integration is available through the `enable_paddle()` function and can be used with both standard segmentation and POS tagging.

### Enabling PaddlePaddle

To use the PaddlePaddle integration, you must first enable it by calling the `enable_paddle()` function:

```python
import jieba
jieba.enable_paddle()  # Call this before using paddle mode
```

When `enable_paddle()` is called, jieba will:
1. Check if PaddlePaddle is installed and install it automatically if needed
2. Verify that the installed version meets the minimum requirement (≥ 1.6.1)
3. Import the necessary LAC (Lexical Analysis of Chinese) model for segmentation

```mermaid
flowchart TD
    A["enable_paddle()"] --> B{"Is PaddlePaddle Installed?"}
    B -->|"No"| C["Install paddle-tiny via pip"]
    B -->|"Yes"| D{"Version >= 1.6.1?"}
    C --> D
    D -->|"No"| E["Log warning to upgrade paddle"]
    D -->|"Yes"| F{"Import LAC model"}
    F -->|"Success"| G["Set is_paddle_installed = True"]
    F -->|"Error"| H["Log error, fallback to basic cut"]
    E --> H
```

Sources: [jieba/_compat.py:27-51]()

### Usage with Segmentation

To use PaddlePaddle for segmentation, pass the `use_paddle=True` parameter to the `cut()` function:

```python
seg_list = jieba.cut("我爱北京天安门", use_paddle=True)  # paddle mode
print(" ".join(seg_list))
```

### Usage with POS Tagging

Similarly, for part-of-speech tagging, the `use_paddle` parameter can be passed to the `posseg.cut()` function:

```python
import jieba.posseg as pseg
for word, flag in pseg.cut("我爱北京天安门", use_paddle=True):
    print('%s %s' % (word, flag))
```

### Flow Control Mechanism

Behind the scenes, jieba implements a fallback mechanism when PaddlePaddle is unavailable or encounters errors:

```mermaid
flowchart LR
    A["Chinese Text"] --> B["jieba.cut(text, use_paddle=True)"]
    B --> C{"check_paddle_install['is_paddle_installed']?"}
    C -->|"True"| D["LAC Model Segmentation"]
    C -->|"False"| E["Fallback to Basic jieba Cut"]
    D --> F["Segmented Text Output"]
    E --> F
```

Sources: [jieba/_compat.py:15-51](), [test/test_paddle.py:1-102](), [test/test_paddle_postag.py:1-103]()

## Whoosh Integration

Jieba provides integration with Whoosh, a pure Python search engine library, through the `ChineseAnalyzer` class. This integration allows for efficient indexing and searching of Chinese text documents.

### ChineseAnalyzer Architecture

The `ChineseAnalyzer` class follows Whoosh's analyzer pipeline architecture, which processes text through a series of filters:

```mermaid
flowchart LR
    A["Chinese Text"] --> B["ChineseTokenizer"]
    B --> C["jieba.tokenize(mode='search')"]
    C --> D["Token Stream"]
    D --> E["LowercaseFilter"]
    E --> F["StopFilter"]
    F --> G["StemFilter"]
    G --> H["Final Tokens for Indexing"]
```

The pipeline consists of:
1. **ChineseTokenizer**: Uses jieba's `tokenize()` function in search mode to break text into tokens
2. **LowercaseFilter**: Converts tokens to lowercase
3. **StopFilter**: Removes common stop words (both English and Chinese)
4. **StemFilter**: Applies word stemming (primarily for English words)

Sources: [jieba/analyse/analyzer.py:1-37]()

### Using ChineseAnalyzer with Whoosh

To use jieba's `ChineseAnalyzer` with Whoosh:

1. Import the analyzer:
```python
from jieba.analyse.analyzer import ChineseAnalyzer
```

2. Define a schema using the analyzer:
```python
from whoosh.fields import *
analyzer = ChineseAnalyzer()
schema = Schema(title=TEXT(stored=True), 
                content=TEXT(stored=True, analyzer=analyzer))
```

3. Create an index and add documents:
```python
ix = create_in("index_dir", schema)
writer = ix.writer()
writer.add_document(
    title="文档标题",
    content="这是一个中文文档示例"
)
writer.commit()
```

4. Search the index:
```python
searcher = ix.searcher()
parser = QueryParser("content", schema=ix.schema)
results = searcher.search(parser.parse("中文"))
```

### Stop Words Management

The `ChineseAnalyzer` comes with a default set of stop words for both English and Chinese. These include common words like "a", "an", "the" in English and "的", "了", "和" in Chinese. You can customize the stop words list when creating the analyzer:

```python
custom_analyzer = ChineseAnalyzer(stoplist=my_stopwords)
```

Sources: [jieba/analyse/analyzer.py:10-14](), [test/test_whoosh.py:1-64]()

## Parallelization

Jieba supports parallel processing to improve segmentation performance on multi-core systems. This feature is especially beneficial when processing large volumes of text.

### Enabling Parallel Processing

To enable parallel processing in jieba:

```python
import jieba
jieba.enable_parallel(4)  # Use 4 worker processes
```

When parallel processing is enabled, jieba creates multiple worker processes to segment text in parallel. This can significantly improve performance on multi-core systems.

```mermaid
flowchart TD
    A["Chinese Text"] --> B["enable_parallel(n)"]
    B --> C["Create n Worker Processes"]
    C --> D["Split Text into Chunks"]
    D --> E1["Worker 1"]
    D --> E2["Worker 2"]
    D --> E3["..."]
    D --> E4["Worker n"]
    E1 --> F["Collect & Merge Results"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G["Final Segmented Text"]
```

### Use Cases for Parallel Processing

Parallel processing is most beneficial in the following scenarios:
- Processing large documents or batches of documents
- Systems with multiple CPU cores
- Applications requiring high throughput

Note that for small text fragments, the overhead of creating and managing processes may outweigh the benefits of parallelization.

## Python Compatibility

Jieba maintains compatibility with both Python 2 and Python 3 through its `_compat` module, which provides utility functions and variables for handling differences between Python versions.

### Key Compatibility Features

The `_compat` module includes:

1. **Text handling functions**:
   - `strdecode()`: Ensures consistent string decoding in Python 2 and 3
   - `text_type`: Maps to the appropriate string type (`unicode` in Python 2, `str` in Python 3)

2. **Dictionary handling functions**:
   - `iterkeys`, `itervalues`, `iteritems`: Compatible dictionary iteration methods

3. **Logging utilities**:
   - `default_logger`: Standard logger with configurable log level
   - `setLogLevel()`: Function to adjust the logging verbosity

```mermaid
flowchart LR
    A["_compat Module"] --> B{"Python Version Detection"}
    B -->|"Python 2"| C["text_type = unicode\nstring_types = (str, unicode)"]
    B -->|"Python 3"| D["text_type = str\nstring_types = (str,)\nxrange = range"]
    C --> E["iterkeys/itervalues/iteritems\nImplementations"]
    D --> E
    A --> F["strdecode()\nFunction"]
    A --> G["resolve_filename()\nFunction"]
    A --> H["Logging Functions"]
```

These compatibility functions enable jieba to work seamlessly across different Python versions without requiring version-specific code in the main modules.

Sources: [jieba/_compat.py:1-89]()

## Integration with Other Systems

Jieba can be integrated with various other systems beyond those mentioned above:

1. **Web frameworks** (Django, Flask, etc.): Use jieba for text processing in web applications
2. **Elasticsearch**: Create custom analyzers using jieba for Chinese text search
3. **scikit-learn**: Use jieba for feature extraction in machine learning pipelines
4. **NLTK**: Combine jieba with NLTK for comprehensive NLP processing

For most integrations, the general pattern is to:
1. Segment text using appropriate jieba functions
2. Convert the segmented text into the format required by the target system
3. Pass the processed data to the target system's APIs

---

# Page: PaddlePaddle Integration

# PaddlePaddle Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/_compat.py](jieba/_compat.py)
- [test/test_paddle.py](test/test_paddle.py)
- [test/test_paddle_postag.py](test/test_paddle_postag.py)

</details>



## Purpose and Scope

This document describes how jieba integrates with PaddlePaddle (Baidu's deep learning platform) to provide enhanced Chinese word segmentation capabilities using neural network models. This integration allows jieba to leverage deep learning techniques for more accurate word segmentation and part-of-speech tagging. For information about integration with search engines, see [Whoosh Integration](#4.2). For performance optimization through parallelization, see [Parallelization](#4.3).

## What is PaddlePaddle?

PaddlePaddle (PArallel Distributed Deep LEarning) is an open-source deep learning framework developed by Baidu. In the context of jieba, PaddlePaddle provides access to pre-trained LAC (Lexical Analysis of Chinese) models, which offer improved segmentation accuracy through deep neural networks.

Sources: [jieba/_compat.py:15-51]()

## Enabling PaddlePaddle Mode

### Installation and Initialization

To use PaddlePaddle with jieba, you must first enable it and then specify its use in segmentation operations:

```python
import jieba
jieba.enable_paddle()  # Initialize PaddlePaddle integration
seg_list = jieba.cut("我爱北京天安门", use_paddle=True)  # Specify use_paddle=True
```

The `enable_paddle()` function performs several checks and setup operations:

1. Checks if PaddlePaddle is installed
2. Automatically installs `paddlepaddle-tiny` if not found
3. Verifies PaddlePaddle version meets minimum requirements (≥ 1.6.1)
4. Imports the necessary LAC model components
5. Sets the global flag that tracks PaddlePaddle installation status

### Initialization Flow

```mermaid
flowchart TD
    A["jieba.enable_paddle()"] --> B{"Is PaddlePaddle\ninstalled?"}
    B -->|"No"| C["Install paddlepaddle-tiny\npackage"]
    B -->|"Yes"| D{"Version ≥ 1.6.1?"}
    C --> D
    D -->|"No"| E["Log warning and\nrecommend upgrade"]
    D -->|"Yes"| F{"Import LAC model\nsuccessful?"}
    F -->|"Yes"| G["Set global flag:\nis_paddle_installed = True"]
    F -->|"No"| H["Log error and\nfall back to basic cut"]
    E --> H
```

Sources: [jieba/_compat.py:27-51]()

## Using PaddlePaddle for Segmentation

### Basic Segmentation

```python
import jieba
jieba.enable_paddle()
result = jieba.cut("我爱北京天安门", use_paddle=True)
print(" / ".join(result))
# Output: 我 / 爱 / 北京 / 天安门
```

### Part-of-Speech Tagging with PaddlePaddle

```python
import jieba.posseg as pseg
jieba.enable_paddle()
result = pseg.cut("我爱北京天安门", use_paddle=True)
for word, flag in result:
    print(f"{word} {flag}")
# Output: 我 r
#         爱 v
#         北京 ns
#         天安门 ns
```

Sources: [test/test_paddle.py:1-102](), [test/test_paddle_postag.py:1-103]()

## Technical Architecture

### PaddlePaddle Integration Flow

```mermaid
graph TD
    A["Chinese Text Input"] --> B["jieba.cut(text, use_paddle=True)"]
    B --> C{"check_paddle_install\n['is_paddle_installed']?"}
    C -->|"True"| D["LAC Model\nInference"]
    C -->|"False"| E["Default jieba\nSegmentation"]
    D --> F["Neural Sequence\nLabeling"]
    F --> G["Convert LAC Output\nto jieba Format"]
    G --> H["Segmented Text"]
    E --> H
```

### PaddlePaddle Mode vs Traditional Methods

```mermaid
flowchart LR
    A["Input Chinese Text"] --> B{"Segmentation\nMode Selection"}
    
    B -->|"use_paddle=True"| C["PaddlePaddle\nLAC Model"]
    B -->|"Default Mode"| D["Dictionary + DAG\n+ Dynamic Programming"]
    B -->|"HMM=True for\nunknown words"| E["HMM Model\nSegmentation"]
    
    C --> F["Deep Neural Network\nSequence Labeling"]
    D --> G["Maximum Probability\nPath Selection"]
    E --> H["Viterbi Algorithm"]
    
    F --> I["Segmented\nOutput"]
    G --> I
    H --> I
```

Sources: [jieba/_compat.py:15-51]()

## Comparison with Other Segmentation Methods

Jieba provides multiple segmentation approaches, each with different characteristics:

| Feature | Default Mode | HMM Mode | PaddlePaddle Mode |
|---------|--------------|----------|-------------------|
| Algorithm | Dictionary-based with DAG | Hidden Markov Model | LSTM-based Neural Network |
| Primary use | General segmentation | Unknown word recognition | High-accuracy segmentation |
| Speed | Fast | Medium | Slower (neural inference) |
| Memory usage | Low | Low | Higher (model loading) |
| Accuracy | Good | Better for OOV words | Best overall accuracy |
| Dependencies | None | None | PaddlePaddle package |
| OOV handling | Limited | Good | Excellent |

Sources: [test/test_paddle.py:1-102](), [test/test_paddle_postag.py:1-103]()

## Technical Implementation Details

### Global Flag Mechanism

The `_compat.py` file implements a global dictionary `check_paddle_install` to track the PaddlePaddle installation status:

```python
check_paddle_install = {'is_paddle_installed': False}
```

This flag is set to `True` when PaddlePaddle is successfully initialized, allowing jieba's internal functions to check if PaddlePaddle mode is available.

### Auto-Installation Feature

When `enable_paddle()` is called, jieba will automatically attempt to install the minimum required PaddlePaddle version if not present:

```python
default_logger.debug("Installing paddle-tiny, please wait a minute......")
os.system("pip install paddlepaddle-tiny")
```

This minimizes the setup burden for users who want to experiment with the deep learning capabilities.

Sources: [jieba/_compat.py:15-51]()

## Best Practices and Considerations

### When to Use PaddlePaddle Mode

- For applications requiring maximum segmentation accuracy
- When working with domain-specific text with many out-of-vocabulary (OOV) words
- When computational resources and processing time are not critical constraints

### When to Avoid PaddlePaddle Mode

- In resource-constrained environments (embedded systems, etc.)
- For applications prioritizing speed over marginal accuracy improvements
- When deployment simplicity is important (fewer dependencies)

### Performance Considerations

PaddlePaddle mode requires loading a neural network model into memory, which:
- Increases initial startup time
- Consumes more RAM than traditional methods
- Requires more CPU/GPU resources during segmentation

For high-volume processing needs, consider using the [Parallelization](#4.3) features of jieba in conjunction with PaddlePaddle mode.

Sources: [test/test_paddle.py:1-102](), [test/test_paddle_postag.py:1-103]()

---

# Page: Whoosh Integration

# Whoosh Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/analyse/analyzer.py](jieba/analyse/analyzer.py)
- [test/test_whoosh.py](test/test_whoosh.py)

</details>



## Purpose and Overview

This page documents jieba's integration with the Whoosh search engine library. Whoosh is a pure Python full-text indexing and search library, and jieba provides specialized analyzers to enable effective Chinese text segmentation and search within Whoosh. 

For information about other integration options, see [PaddlePaddle Integration](#4.1) or [Parallelization](#4.3).

## Components and Architecture

Jieba's Whoosh integration is primarily implemented through the `ChineseAnalyzer` class in the `jieba.analyse.analyzer` module. This analyzer enables Whoosh to properly tokenize, filter, and stem Chinese text for indexing and searching.

```mermaid
graph TD
    subgraph "Jieba Components"
        J["jieba.tokenize()"] --> CT["ChineseTokenizer"]
    end
    
    subgraph "Whoosh Components"
        LF["LowercaseFilter"]
        SF["StopFilter"]
        STF["StemFilter"]
    end
    
    subgraph "Integration Components"
        CA["ChineseAnalyzer"] --> CT
        CA --> LF
        CA --> SF
        CA --> STF
    end
    
    subgraph "Application"
        Schema["Whoosh Schema"] --> CA
        Index["Whoosh Index"] --> Schema
        Query["QueryParser"] --> Index
        Search["Searcher"] --> Query
    end
```

**Diagram: Components of Jieba-Whoosh Integration**

Sources: [jieba/analyse/analyzer.py:19-37](), [test/test_whoosh.py:9-13]()

### Core Components

1. **ChineseTokenizer**: A custom Whoosh tokenizer that uses jieba's tokenization functionality to segment Chinese text.
   
2. **ChineseAnalyzer**: A function that creates a complete Whoosh analyzer pipeline by combining:
   - ChineseTokenizer: Handles word segmentation
   - LowercaseFilter: Normalizes case
   - StopFilter: Removes common words
   - StemFilter: Reduces words to their root forms

```mermaid
sequenceDiagram
    participant Text as "Chinese Text"
    participant CT as "ChineseTokenizer"
    participant LF as "LowercaseFilter"
    participant SF as "StopFilter"
    participant STF as "StemFilter"
    participant Index as "Whoosh Index"
    
    Text->>CT: Raw text
    Note over CT: Segments using jieba.tokenize
    CT->>LF: Segmented tokens
    Note over LF: Converts to lowercase
    LF->>SF: Lowercase tokens
    Note over SF: Removes stop words
    SF->>STF: Filtered tokens
    Note over STF: Applies stemming
    STF->>Index: Processed tokens
```

**Diagram: Text Processing Flow in ChineseAnalyzer**

Sources: [jieba/analyse/analyzer.py:19-37]()

## Implementation Details

### ChineseTokenizer

The `ChineseTokenizer` class is a custom implementation of Whoosh's `Tokenizer` interface. It uses jieba's `tokenize` function with "search" mode to segment Chinese text into tokens.

Key features:
- Uses jieba's `tokenize` method with "search" mode for more precise segmentation
- Filters out single non-Chinese characters
- Preserves token position information for search term highlighting

Sources: [jieba/analyse/analyzer.py:19-31]()

### ChineseAnalyzer

The `ChineseAnalyzer` function creates a processing pipeline by chaining multiple filters:

```python
def ChineseAnalyzer(stoplist=STOP_WORDS, minsize=1, stemfn=stem, cachesize=50000):
    return (ChineseTokenizer() | LowercaseFilter() |
            StopFilter(stoplist=stoplist, minsize=minsize) |
            StemFilter(stemfn=stemfn, ignore=None, cachesize=cachesize))
```

Parameters:
- `stoplist`: Words to filter out (defaults to a predefined set of common English and Chinese words)
- `minsize`: Minimum token length to keep
- `stemfn`: Function to use for stemming tokens
- `cachesize`: Size of the stemming cache

Sources: [jieba/analyse/analyzer.py:34-37]()

## Usage Guide

### Setting Up Whoosh with Jieba

To use jieba with Whoosh, you first need to import the `ChineseAnalyzer` and create a Whoosh schema using it:

```python
from whoosh.index import create_in
from whoosh.fields import *
from jieba.analyse.analyzer import ChineseAnalyzer

# Create an analyzer
analyzer = ChineseAnalyzer()

# Define a schema
schema = Schema(
    title=TEXT(stored=True),
    content=TEXT(stored=True, analyzer=analyzer)
)
```

Next, create an index and a writer to add documents:

```python
import os
if not os.path.exists("index_dir"):
    os.mkdir("index_dir")

# Create index
ix = create_in("index_dir", schema)
writer = ix.writer()

# Add documents
writer.add_document(
    title="Document title",
    content="中文文档内容 with some English text"
)

# Commit changes
writer.commit()
```

Sources: [test/test_whoosh.py:9-51]()

### Searching Documents

To search the index, create a searcher and a query parser:

```python
searcher = ix.searcher()
parser = QueryParser("content", schema=ix.schema)

# Parse query
query = parser.parse("中文查询")

# Execute search
results = searcher.search(query)

# Display results
for hit in results:
    print(hit["title"])
    print(hit.highlights("content"))  # Shows highlighted match
```

The `highlights()` method automatically highlights the matched terms in the search results, which is particularly useful for Chinese text search.

Sources: [test/test_whoosh.py:52-61]()

## Customization Options

### Custom Stop Words

You can customize the stop words list when creating the analyzer:

```python
from jieba.analyse.analyzer import ChineseAnalyzer

# Define custom stop words
MY_STOP_WORDS = frozenset(['的', '了', '和', 'the', 'a', 'an'])

# Create analyzer with custom stop words
analyzer = ChineseAnalyzer(stoplist=MY_STOP_WORDS)
```

### Advanced Tokenization

For debugging or to see how the tokenization works:

```python
for token in analyzer("我的好朋友是李明;我爱北京天安门;IBM和Microsoft"):
    print(token.text)
```

This will show each token after it has passed through the entire analyzer pipeline.

Sources: [test/test_whoosh.py:63-64]()

## Limitations and Considerations

When using jieba with Whoosh, keep in mind:

1. **Performance**: The tokenization process for Chinese is more complex than for languages that use spaces as word separators, which may affect indexing and search speed.

2. **Memory Usage**: The default tokenizer loads jieba's dictionary into memory, which increases memory requirements.

3. **Character Set Filtering**: The integration filters out single non-Chinese characters by default, which may not be appropriate for all use cases.

```mermaid
graph TD
    subgraph "Design Decisions"
        A["Single character filtering"] -->|"Helps reduce noise"| B["May lose information"]
        C["Search mode tokenization"] -->|"More granular segmentation"| D["Better for search use cases"]
        E["Default stopwords"] -->|"Includes English & Chinese"| F["May need customization"]
    end
```

**Diagram: Key Design Considerations**

Sources: [jieba/analyse/analyzer.py:16-17](), [jieba/analyse/analyzer.py:22-26](), [jieba/analyse/analyzer.py:10-14]()

## Summary

Jieba's Whoosh integration provides a seamless way to incorporate Chinese text segmentation into Whoosh search applications. By using the `ChineseAnalyzer`, developers can create search applications that effectively handle Chinese text without having to implement custom tokenization logic.

The integration handles the complexities of Chinese text segmentation, filtering, and normalization through a pipeline architecture that combines jieba's tokenization capabilities with Whoosh's filtering components.

---

# Page: Parallelization

# Parallelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/parallel/test_file.py](test/parallel/test_file.py)
- [test/parallel/test_pos_file.py](test/parallel/test_pos_file.py)

</details>



This page documents jieba's parallel processing capabilities, which allow the library to leverage multiple CPU cores for improved text processing performance.

## Introduction and Purpose

Jieba provides a parallelization feature that enables the library to distribute text processing workloads across multiple CPU cores, which can significantly improve performance when working with large volumes of text. This functionality is valuable for applications that process substantial amounts of Chinese text, where processing speed is a critical factor.

For information about other performance optimization techniques, see [Configuration Options](#5.2).

Sources:
- [test/parallel/test_file.py:6-19]()
- [test/parallel/test_pos_file.py:8-21]()

## Parallelization in jieba Architecture

The following diagram illustrates how the parallelization component fits into the overall jieba architecture:

```mermaid
graph TD
    A["User Code"] --> B["jieba.cut()"]
    A --> C["jieba.posseg.cut()"]
    A --> D["jieba.enable_parallel()"]
    
    D --> E["Parallel Processing System"]
    E --> F["Worker Process Management"]
    
    B --> G{"Parallel Enabled?"}
    C --> G
    
    G -->|"Yes"| E
    G -->|"No"| H["Sequential Processing"]
    
    E --> I["Results Aggregation"]
    H --> I
    
    I --> J["Return Segmentation Results"]
```

This diagram shows the relationship between jieba's parallelization feature and its core segmentation functions. The `enable_parallel()` function configures the parallel processing system, which is then utilized by the segmentation functions when they are called.

Sources:
- [test/parallel/test_file.py:6-11]()
- [test/parallel/test_pos_file.py:8-13]()

## Enabling Parallel Processing

To enable parallel processing in jieba, use the `enable_parallel()` function:

```python
import jieba

# Enable parallelization with default number of workers
jieba.enable_parallel()

# Or specify the number of worker processes
jieba.enable_parallel(4)  # Use 4 worker processes
```

Once enabled, parallel processing applies automatically to subsequent calls to `jieba.cut()` and `jieba.posseg.cut()` without requiring any changes to those function calls.

Sources:
- [test/parallel/test_file.py:6]()
- [test/parallel/test_pos_file.py:8]()

## Parallel Processing Workflow

The following sequence diagram illustrates the workflow of jieba's parallel processing:

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant Jieba as "jieba Module"
    participant ParallelSystem as "Parallel Processing System"
    participant Workers as "Worker Processes"
    
    UserCode->>Jieba: "import jieba"
    UserCode->>Jieba: "jieba.enable_parallel(4)"
    Note over Jieba,ParallelSystem: "Configure parallel processing"
    
    UserCode->>Jieba: "jieba.cut(text)"
    activate Jieba
    Jieba->>ParallelSystem: "Process text with parallel workers"
    activate ParallelSystem
    
    ParallelSystem->>Workers: "Distribute text segments"
    activate Workers
    Note over Workers: "Process text segments independently"
    Workers-->>ParallelSystem: "Return processed results"
    deactivate Workers
    
    ParallelSystem-->>Jieba: "Combine results"
    deactivate ParallelSystem
    
    Jieba-->>UserCode: "Return segmented text"
    deactivate Jieba
```

This diagram illustrates how the user code interacts with jieba's parallel processing system. When `enable_parallel()` is called, it configures the parallel processing system. Subsequent calls to segmentation functions like `cut()` utilize this system to distribute work among multiple worker processes, which process text segments independently before the results are combined and returned to the user.

Sources:
- [test/parallel/test_file.py:6-11]()
- [test/parallel/test_pos_file.py:8-13]()

## Supported Operations

Based on the testing files in the jieba repository, parallel processing supports:

1. Standard text segmentation using `jieba.cut()`
2. Part-of-speech tagging using `jieba.posseg.cut()`

Sources:
- [test/parallel/test_file.py:11]()
- [test/parallel/test_pos_file.py:13]()

## Usage Examples

### Basic Text Segmentation with Parallelization

```python
import jieba
import time

# Enable parallelization
jieba.enable_parallel()

# Process text
text = open("large_text_file.txt", "rb").read()
start_time = time.time()
words = "/ ".join(jieba.cut(text))
end_time = time.time()

# Calculate and display processing speed
processing_time = end_time - start_time
speed = len(text) / processing_time
print(f"Processing speed: {speed:.2f} bytes/second")
```

Sources:
- [test/parallel/test_file.py:1-19]()

### Part-of-Speech Tagging with Parallelization

```python
import jieba
import jieba.posseg as pseg
import time

# Enable parallelization with 4 workers
jieba.enable_parallel(4)

# Process text
text = open("large_text_file.txt", "rb").read()
start_time = time.time()
words = list(pseg.cut(text))
end_time = time.time()

# Calculate and display processing speed
processing_time = end_time - start_time
speed = len(text) / processing_time
print(f"Processing speed: {speed:.2f} bytes/second")
```

Sources:
- [test/parallel/test_pos_file.py:1-21]()

## Performance Considerations

### When to Use Parallelization

Parallel processing is most beneficial in the following scenarios:

- Processing large volumes of text
- Running on systems with multiple CPU cores
- Batch processing tasks where throughput is critical

For very short texts, the overhead of distributing the work across multiple processes might outweigh the performance benefits.

Sources:
- [test/parallel/test_file.py:19]()
- [test/parallel/test_pos_file.py:21]()

### Selecting the Number of Workers

When enabling parallel processing, consider the following factors when specifying the number of workers:

- Number of available CPU cores on the system
- Other CPU-intensive processes running concurrently
- Memory constraints of the system

As a general guideline, setting the number of workers equal to or slightly less than the number of available CPU cores often provides a good balance between performance and resource usage.

Sources:
- [test/parallel/test_pos_file.py:8]()

## Platform Considerations

Parallel processing in jieba relies on Python's multiprocessing capabilities, which have some platform-specific considerations:

- **Unix/Linux/macOS**: Parallelization typically works seamlessly
- **Windows**: Due to the way Python implements multiprocessing on Windows, additional configuration may be needed for optimal performance

For more information about using multiprocessing in Python, refer to the Python multiprocessing documentation.

Sources:
- Inference based on standard Python multiprocessing behavior

---

# Page: Customization & Advanced Usage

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

# Page: Custom Dictionaries

# Custom Dictionaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_dict/dict.txt.big](extra_dict/dict.txt.big)
- [extra_dict/dict.txt.small](extra_dict/dict.txt.small)
- [test/foobar.txt](test/foobar.txt)
- [test/test_change_dictpath.py](test/test_change_dictpath.py)
- [test/test_userdict.py](test/test_userdict.py)
- [test/userdict.txt](test/userdict.txt)

</details>



This page documents the custom dictionary functionality in Jieba, which allows users to extend or modify Jieba's default word segmentation behavior by adding domain-specific vocabulary or proper nouns. For information about the general dictionary system, see [Dictionary System](#2.2).

## Overview

Jieba relies on a dictionary-based approach for its primary segmentation algorithm. While the default dictionary covers common vocabulary, custom dictionaries allow users to improve segmentation accuracy for domain-specific content by adding specialized terminology, proper nouns, or newly created words.

This page explains how to create, load, and modify custom dictionaries, as well as how to dynamically adjust word frequencies to influence segmentation behavior.

Sources: [test/test_userdict.py:1-48](), [test/userdict.txt:1-11]()

## Dictionary Format

Custom dictionaries use a simple text format with each line representing a dictionary entry.

### Entry Format

```
word [frequency] [part-of-speech-tag]
```

Where:
- `word`: The word or phrase to be included in the dictionary
- `frequency`: (Optional) An integer representing the word's frequency, affecting segmentation priority
- `part-of-speech-tag`: (Optional) A tag indicating the word's part of speech (e.g., `n` for noun, `v` for verb)

Example entries from a custom dictionary:

| Word | Frequency | POS Tag | Description |
|------|-----------|---------|-------------|
| 云计算 | 5 | n | Cloud computing (noun) |
| 李小福 | 2 | nr | Person name |
| 创新办 | 3 | i | Innovation office |
| 好用 | 300 | | High frequency word without POS tag |
| 台中 | | | Word without frequency or POS tag |

Sources: [test/userdict.txt:1-11]()

## Dictionary Integration Process

### How Custom Dictionaries Are Integrated

The following diagram illustrates how custom dictionaries are integrated into Jieba's segmentation process:

```mermaid
flowchart TD
    A["Chinese Text Input"] --> B["Dictionary Loading"]
    B --> B1["Default Dictionary\n(dict.txt)"]
    B --> B2["Custom Dictionaries\n(loaded via load_userdict)"]
    B --> B3["Runtime Additions\n(via add_word)"]
    
    B1 --> C["Merged Dictionary"]
    B2 --> C
    B3 --> C
    
    C --> D["DAG Construction"]
    D --> E["Dynamic Programming\n(Find Optimal Path)"]
    E --> F["Segmentation Result"]
    
    G["Unknown Words"] --> H["HMM-based Segmentation"]
    H --> F
    
    E --> I{"Word in\nDictionary?"}
    I -->|"Yes"| F
    I -->|"No"| G
    
    style B2 stroke-width:2px
    style B3 stroke-width:2px
```

Sources: [test/test_userdict.py:1-48]()

## Using Custom Dictionaries

### Loading a Custom Dictionary File

To load a custom dictionary file:

```python
import jieba
jieba.load_userdict("path/to/userdict.txt")
```

Multiple custom dictionaries can be loaded by calling `load_userdict()` multiple times.

### Manipulating Dictionary Entries

#### Adding Words

```python
jieba.add_word('石墨烯')  # Add without specifying frequency or POS
jieba.add_word('凱特琳', freq=3000, tag='nr')  # With frequency and POS tag
```

#### Removing Words

```python
jieba.del_word('自定义词')
```

#### Suggesting Word Frequency

The `suggest_freq()` function helps adjust the frequency of a word to influence how it gets segmented:

```python
# Before adjustment
print('/'.join(jieba.cut('如果放到post中将出错。', HMM=False)))
# Output: 如果/放到/post/中/将/出错/。

# Adjust frequency to treat '中将' as a single word
word = '中将'
print(jieba.suggest_freq(('中', '将'), True))
# Output: <new frequency>

# After adjustment
print('/'.join(jieba.cut('如果放到post中将出错。', HMM=False)))
# Output: 如果/放到/post/中将/出错/。
```

Sources: [test/test_userdict.py:5-48]()

## Dictionary Management Components

The following diagram shows the components involved in dictionary management:

```mermaid
graph TD
    A["Jieba System"] --> B["Dictionary System"]
    B --> C["Default Dictionary"]
    B --> D["Custom Dictionary Management"]
    
    C --> C1["dict.txt\n(core vocabulary)"]
    C --> C2["set_dictionary()\n(change default dict path)"]
    
    D --> D1["load_userdict()\n(load user dictionary file)"]
    D --> D2["add_word()\n(add single word)"]
    D --> D3["del_word()\n(remove word)"]
    D --> D4["suggest_freq()\n(tune word frequency)"]
    D --> D5["get_FREQ()\n(get word frequency)"]
    
    B --> E["Tokenizer"]
    E --> F["cut()\n(segment text)"]
    
    D1 --> G["Dictionary Data Structure"]
    D2 --> G
    D3 --> G
    C1 --> G
    G --> F
```

Sources: [test/test_userdict.py:1-48](), [test/test_change_dictpath.py:1-28]()

## Changing the Default Dictionary Path

To use a completely different dictionary file as the default:

```python
jieba.set_dictionary("path/to/different_dict.txt")
```

This replaces the built-in dictionary with a user-provided one.

Sources: [test/test_change_dictpath.py:25]()

## Custom Dictionary Impact on Segmentation

The following diagram shows how different dictionary operations affect the segmentation process:

```mermaid
flowchart LR
    A["Default Dictionary"] --> B{{"Segmentation Dictionary"}}
    C["load_userdict()"] --> |"Add/Update Words"| B
    D["add_word()"] --> |"Add Single Word"| B
    E["del_word()"] --> |"Remove Word"| B
    F["suggest_freq()"] --> |"Adjust Word Frequency"| B
    
    B --> G["DAG Construction"]
    G --> H["Dynamic Programming"]
    H --> I["Segmentation Result"]
    
    subgraph "Example Effects"
        J["'李小福' not in default dict\n'李/小/福' (without custom dict)"]
        K["'李小福' added via userdict\n'李小福' (with custom dict)"]
        L["Frequency affects word separation\n'中将' vs '中/将'"]
    end
```

Sources: [test/test_userdict.py:13-47]()

## Best Practices

1. **Add domain-specific terminology**: Include specialized terms relevant to your field
2. **Include proper nouns**: Names, locations, organizations that are important to your text
3. **Use appropriate frequencies**: Higher frequencies make words more likely to be recognized as units
4. **Keep dictionaries manageable**: Focus on words that actually improve segmentation
5. **Test segmentation results**: Validate that your custom dictionary improves results
6. **Consider part-of-speech tagging**: Include POS tags if you need them for downstream tasks

## Example

Here's a complete example demonstrating custom dictionary usage:

```python
import jieba

# Initial segmentation without custom dictionary
text = "李小福是创新办主任也是云计算方面的专家"
print("Before:", "/".join(jieba.cut(text)))
# Output: 李/小/福/是/创新/办/主任/也/是/云/计算/方面/的/专家

# Load custom dictionary
jieba.load_userdict("userdict.txt")  # Contains: 创新办 3 i, 云计算 5 n, etc.

# Add/remove words dynamically
jieba.add_word("李小福", freq=2, tag="nr")
jieba.del_word("自定义词")

# Check segmentation after dictionary modifications
print("After:", "/".join(jieba.cut(text)))
# Output: 李小福/是/创新办/主任/也/是/云计算/方面/的/专家

# Frequency tuning example
test = "如果放到post中将出错。"
print("Original:", "/".join(jieba.cut(test, HMM=False)))
# Output: 如果/放到/post/中/将/出错/。

# Adjust frequency to keep "中将" together
jieba.suggest_freq(("中", "将"), True)

print("Adjusted:", "/".join(jieba.cut(test, HMM=False)))
# Output: 如果/放到/post/中将/出错/。
```

Sources: [test/test_userdict.py:13-47]()

## Performance Considerations

1. **Loading Time**: Large custom dictionaries may increase initialization time
2. **Memory Usage**: Each dictionary entry consumes memory
3. **Segmentation Speed**: Excessive dictionary size may slightly reduce performance
4. **Frequency Balance**: Inappropriate frequencies can lead to oversegmentation or undersegmentation

## Related Features

- [Dictionary System](#2.2): Core dictionary implementation
- [Part-of-Speech Tagging](#3.1): Uses dictionary tags for POS assignment
- [HMM Models](#3.3): Used for unknown words not in dictionaries
- [Configuration Options](#5.2): Other segmentation configuration options

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)
- [test/test_cut_for_search.py](test/test_cut_for_search.py)
- [test/test_cutall.py](test/test_cutall.py)
- [test/test_pos_no_hmm.py](test/test_pos_no_hmm.py)

</details>



This page documents the various configuration options available in the jieba Chinese text segmentation library. These options allow you to customize the behavior of the segmentation algorithms, dictionary usage, performance settings, and more. For information about custom dictionaries specifically, see [Custom Dictionaries](#5.1).

## 1. Segmentation Mode Options

Jieba offers several segmentation mode options that control how text is processed and divided into words.

### 1.1 Basic Segmentation Modes

```mermaid
flowchart LR
    A["Chinese Text"] --> B{"cut() Parameters"}
    B --> |"cut_all=False (default)"| C["Accurate Mode"]
    B --> |"cut_all=True"| D["Full Mode"]
    B --> |"HMM=True (default)"| E["Use HMM Model"]
    B --> |"HMM=False"| F["No HMM Model"]
    B --> |"use_paddle=True"| G["PaddlePaddle Mode"]
    B --> |"use_paddle=False (default)"| H["Standard Mode"]
    
    C --> I["Output Tokens"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

**Segmentation mode parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `cut_all` | `False` | When `True`, enables full mode which gets all possible words, even overlapping ones |
| `HMM` | `True` | When `True`, uses Hidden Markov Model for unknown words |
| `use_paddle` | `False` | When `True`, uses PaddlePaddle deep learning models (requires PaddlePaddle installation) |

Sources: [jieba/__init__.py:289-311]()

#### Example Usage:

```python
# Default mode (cut_all=False, HMM=True)
jieba.cut("我来到北京清华大学")  # ['我', '来到', '北京', '清华大学']

# Full mode
jieba.cut("我来到北京清华大学", cut_all=True)  # ['我', '来到', '北京', '清华', '清华大学', '华大', '大学']

# No HMM mode
jieba.cut("我来到北京清华大学", HMM=False)  # ['我', '来到', '北京', '清华大学']

# Search mode
jieba.cut_for_search("我来到北京清华大学")  # ['我', '来到', '北京', '清华', '清华大学', '大学']
```

Sources: [jieba/__init__.py:289-311](), [test/test_cutall.py:1-102](), [test/test_cut_for_search.py:1-99]()

### 1.2 Search Mode

The `cut_for_search` function provides a special segmentation mode optimized for search engines, generating more potential tokens including overlapping bigrams and trigrams that appear in the dictionary.

```mermaid
flowchart TD
    A["Chinese Text"] --> B["cut_for_search()"]
    B --> C{"HMM Parameter"}
    C --> |"HMM=True (default)"| D["HMM-Based Search"]
    C --> |"HMM=False"| E["Non-HMM Search"]
    D --> F["Normal Cut"]
    E --> F
    F --> G["Extract Bigrams"]
    G --> H["Extract Trigrams"]
    H --> I["Final Output"]
```

Sources: [jieba/__init__.py:338-354]()

## 2. Part-of-Speech Tagging Options

When using POS tagging through the `posseg` module, you can control whether HMM is used for unknown words:

```python
import jieba.posseg as pseg

# Default with HMM
pseg.cut("我来到北京清华大学")  # [pair('我', 'r'), pair('来到', 'v'), pair('北京', 'ns'), pair('清华大学', 'nt')]

# Without HMM
pseg.cut("我来到北京清华大学", HMM=False)
```

Sources: [test/test_pos_no_hmm.py:1-100]()

## 3. Dictionary Configuration Options

Jieba allows customization of the dictionaries used for word segmentation:

```mermaid
flowchart LR
    A["Tokenizer"] --> B["Dictionary Management"]
    B --> C["DEFAULT_DICT"]
    B --> D["set_dictionary()"]
    B --> E["load_userdict()"]
    B --> F["add_word()"]
    B --> G["del_word()"]
    
    C --> H["Default Dictionary (dict.txt)"]
    D --> I["Custom Dictionary Path"]
    E --> J["Load User Dictionary"]
    F --> K["Add Single Word"]
    G --> L["Delete Word"]
```

### 3.1 Default Dictionary

By default, jieba uses a built-in dictionary file named `dict.txt`. This can be changed in several ways:

1. When creating a `Tokenizer` instance:
   ```python
   from jieba import Tokenizer
   t = Tokenizer(dictionary='path/to/dict.txt')
   ```

2. Using the `set_dictionary` method:
   ```python
   import jieba
   jieba.set_dictionary('path/to/dict.txt')
   ```

Sources: [jieba/__init__.py:55-60](), [jieba/__init__.py:509-516]()

### 3.2 Dictionary Cache

Jieba automatically caches dictionary data to improve initialization speed. This cache is stored in the system's temporary directory by default, using either:
- `jieba.cache` for the default dictionary
- `jieba.u{md5hash}.cache` for custom dictionaries

You can set a custom temporary directory and cache file when initializing a `Tokenizer`:

```python
from jieba import Tokenizer
t = Tokenizer()
t.tmp_dir = '/path/to/custom/tmp/'
t.cache_file = 'custom_cache_name'
t.initialize()
```

Sources: [jieba/__init__.py:115-126]()

## 4. Word Frequency Configuration

### 4.1 Adding and Removing Words

You can modify the dictionary at runtime by adding or removing words:

```python
# Add a word with optional frequency and tag
jieba.add_word('超敏C反应蛋白', freq=1000, tag='n')

# Remove a word
jieba.del_word('超敏C反应蛋白')
```

The `freq` parameter determines how easily a word will be identified. Higher values make the word more likely to be segmented as a single unit.

Sources: [jieba/__init__.py:418-444]()

### 4.2 Suggesting Word Frequencies

The `suggest_freq` function helps determine appropriate frequencies for words:

```python
# Get suggested frequency for a word
freq = jieba.suggest_freq('清华大学')

# Immediately update the dictionary
jieba.suggest_freq('清华大学', tune=True)
```

When `tune=True`, the word is immediately added to the dictionary with the suggested frequency.

Sources: [jieba/__init__.py:445-474]()

## 5. Performance Configuration Options

### 5.1 Parallel Processing

Jieba supports multi-process parallel segmentation to improve performance:

```python
# Enable parallel processing
jieba.enable_parallel(4)  # Use 4 processes

# Process text
jieba.cut(large_text)

# Disable parallel mode when finished
jieba.disable_parallel()
```

If `processnum` is not specified, jieba will use the number of CPU cores available on the system.

Note: Parallel processing only works on POSIX systems (Linux, MacOS, etc.) and is not available on Windows.

Sources: [jieba/__init__.py:590-619]()

### 5.2 Logging Level

You can control jieba's verbosity by setting the logging level:

```python
import logging
import jieba

# Set logging level
jieba.setLogLevel(logging.INFO)  # Less verbose
jieba.setLogLevel(logging.DEBUG)  # More verbose
```

Sources: [jieba/__init__.py:49-50]()

## 6. Tokenization with Position Information

The `tokenize` function provides position information along with tokenized words:

```mermaid
flowchart LR
    A["Chinese Text"] --> B["tokenize()"]
    B --> C{"Mode Parameter"}
    C --> |"mode='default'"| D["Default Tokenization"]
    C --> |"mode='search'"| E["Search Tokenization"]
    
    D --> F["(word, start, end)"]
    E --> G["(word, start, end)"]
    E --> H["(bigram, start, end)"]
    E --> I["(trigram, start, end)"]
```

```python
# Default mode
tokens = jieba.tokenize("我来到北京清华大学")
# Result: [('我', 0, 1), ('来到', 1, 3), ('北京', 3, 5), ('清华大学', 5, 9)]

# Search mode
tokens = jieba.tokenize("我来到北京清华大学", mode='search')
# Result: [('我', 0, 1), ('来到', 1, 3), ('北京', 3, 5), ('清华', 5, 7), ('华大', 6, 8), ('大学', 7, 9), ('清华大学', 5, 9)]
```

The `tokenize` function also accepts the `HMM` parameter just like the `cut` function.

Sources: [jieba/__init__.py:476-507]()

## 7. Regular Expression Configuration

Jieba uses regular expressions to determine how to handle different character types:

```python
# Default character handling patterns
re_han_default = re.compile("([\u4E00-\u9FD5a-zA-Z0-9+#&\._%\-]+)", re.U)
re_skip_default = re.compile("(\r\n|\s)", re.U)
```

These patterns determine how jieba splits text into blocks for processing:
- `re_han_default`: Matches Chinese characters, letters, numbers, and some punctuation to process as text blocks
- `re_skip_default`: Matches whitespace characters to be skipped or preserved

While these aren't typically changed by users, advanced applications may need to modify them in a custom `Tokenizer` subclass.

Sources: [jieba/__init__.py:44-46]()

## 8. PaddlePaddle Integration

When available, you can use PaddlePaddle for neural network-based segmentation:

```python
# Enable PaddlePaddle mode
segments = jieba.cut("我来到北京清华大学", use_paddle=True)
```

This requires that PaddlePaddle is installed in your environment. If not installed, jieba will fall back to its standard segmentation method.

Sources: [jieba/__init__.py:299-311]()

---

# Page: Stop Words & IDF Configuration

# Stop Words & IDF Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_dict/idf.txt.big](extra_dict/idf.txt.big)
- [extra_dict/stop_words.txt](extra_dict/stop_words.txt)
- [test/extract_tags_idfpath.py](test/extract_tags_idfpath.py)
- [test/extract_tags_stop_words.py](test/extract_tags_stop_words.py)

</details>



This document explains how to configure stop words and IDF (Inverse Document Frequency) values in Jieba for improving keyword extraction results. These configurations are particularly relevant when using the keyword extraction functionality in the `jieba.analyse` module. For information about general configuration options, see [Configuration Options](#5.2).

## 1. Understanding Stop Words and IDF

### Stop Words

Stop words are common words that typically don't carry significant meaning for text analysis (such as "the", "is", "and" in English or "的", "了", "和" in Chinese). These words are filtered out during keyword extraction to improve relevance and reduce noise.

### IDF (Inverse Document Frequency)

IDF measures how important a word is by evaluating its rarity across a corpus of documents. Words that appear in many documents receive lower IDF scores, while words that appear in fewer documents receive higher scores. This helps identify distinctive keywords in a document.

```mermaid
graph TD
    A["Input Text"] --> B["Word Segmentation"]
    B --> C["Filter Stop Words"]
    C --> D["Calculate TF-IDF"]
    D --> E["Extract Keywords"]
    
    F["Stop Words File"] -->|"Configure with\nset_stop_words()"| C
    G["IDF Corpus File"] -->|"Configure with\nset_idf_path()"| D
```
Title: Basic Keyword Extraction Process with Stop Words and IDF

Sources: [test/extract_tags_stop_words.py](). [test/extract_tags_idfpath.py]().

## 2. Stop Words Configuration

By default, Jieba has an internal list of stop words. However, you can customize this list to better suit your needs.

### 2.1 Default Stop Words

Jieba's default stop words include common words in both Chinese and English. Examples include:

| Language | Examples |
|----------|----------|
| English  | the, of, is, and, to, in, that, we, for, an |
| Chinese  | 的, 了, 和, 是, 就, 都, 而, 及, 與, 著 |

The complete default list can be viewed in [extra_dict/stop_words.txt:1-51]().

### 2.2 Setting Custom Stop Words

To use a custom stop words file:

```python
import jieba.analyse
jieba.analyse.set_stop_words("path/to/stop_words.txt")
```

Your custom stop words file should contain one word per line, as shown in the default file.

```mermaid
sequenceDiagram
    participant User
    participant Analyse as "jieba.analyse Module"
    participant Extractor as "TFIDF/TextRank Extractor"
    participant StopWords as "Stop Words List"
    
    User->>Analyse: set_stop_words("path/to/file")
    Analyse->>StopWords: Load stop words from file
    User->>Analyse: extract_tags(text)
    Analyse->>Extractor: Process text
    Extractor->>StopWords: Get stop words list
    StopWords-->>Extractor: Return stop words
    Extractor->>Extractor: Filter out stop words
    Extractor-->>Analyse: Return keywords
    Analyse-->>User: Return keywords
```
Title: Stop Words Configuration Process Flow

Sources: [test/extract_tags_stop_words.py:28]().

## 3. IDF Configuration

Jieba uses IDF values in its TF-IDF algorithm for keyword extraction. The default IDF corpus covers common Chinese words, but you can provide a custom IDF corpus for your specific domain.

### 3.1 Default IDF Corpus

The default IDF corpus is built into Jieba and contains IDF values for common Chinese words and characters. This works well for general-purpose Chinese text analysis.

### 3.2 Setting Custom IDF Corpus

To use a custom IDF corpus file:

```python
import jieba.analyse
jieba.analyse.set_idf_path("path/to/idf.txt")
```

The IDF file format should have one entry per line with word and IDF value separated by a space:

```
word1 idf_value1
word2 idf_value2
...
```

For example:
```
自然 8.46351
语言 8.56351
处理 9.49351
```

```mermaid
graph LR
    A["Custom IDF File"] -->|"Load via\nset_idf_path()"| B["jieba.analyse.TFIDF"]
    C["Input Text"] --> D["jieba.cut()"]
    D --> E["Word Segmentation Results"]
    E --> F["TF-IDF Calculation"]
    B -->|"Provide IDF Values"| F
    G["Stop Words"] -->|"Filter"| F
    F --> H["Ranked Keywords"]
```
Title: IDF Configuration and Keyword Extraction Flow

Sources: [test/extract_tags_idfpath.py:28]().

## 4. Practical Examples

### 4.1 Using Custom Stop Words and IDF

The following example shows how to configure both custom stop words and IDF values before extracting keywords:

```python
import jieba
import jieba.analyse

# Set custom stop words file
jieba.analyse.set_stop_words("path/to/stop_words.txt")

# Set custom IDF corpus
jieba.analyse.set_idf_path("path/to/idf.txt")

# Extract top 10 keywords
text = "Your Chinese text here..."
keywords = jieba.analyse.extract_tags(text, topK=10)
print(",".join(keywords))
```

This sample code is similar to the test script in [test/extract_tags_stop_words.py:27-31]().

### 4.2 Impact on Keyword Extraction

Customizing stop words and IDF values can significantly impact keyword extraction results:

| Configuration | Impact |
|--------------|--------|
| Custom stop words | Removes domain-specific common words that shouldn't be considered keywords |
| Custom IDF values | Adjusts keyword importance based on your corpus, improving relevance for specialized domains |

## 5. Integration with jieba.analyse

The stop words and IDF configurations are primarily used by the `jieba.analyse` module, which provides keyword extraction functionality through TF-IDF and TextRank algorithms.

```mermaid
graph TD
    A["jieba.analyse Module"] --> B["TF-IDF Algorithm"]
    A --> C["TextRank Algorithm"]
    
    B -->|"Uses"| D["IDF Values"]
    B -->|"Filters"| E["Stop Words"]
    C -->|"Filters"| E
    
    F["set_stop_words()"] -->|"Configures"| E
    G["set_idf_path()"] -->|"Configures"| D
    
    H["extract_tags()"] -->|"Calls"| B
    I["textrank()"] -->|"Calls"| C
```
Title: Integration of Stop Words and IDF Configuration with jieba.analyse

Sources: [test/extract_tags_stop_words.py](). [test/extract_tags_idfpath.py]().

## 6. Best Practices

- **Domain-Specific Stop Words**: Create domain-specific stop words for different types of content (news, scientific papers, social media, etc.)
- **Custom IDF Corpus**: For specialized domains, generate an IDF corpus from a representative collection of documents in that domain
- **Evaluation**: Always evaluate the quality of keyword extraction results after configuring stop words and IDF to ensure they meet your needs

By properly configuring stop words and IDF values, you can significantly improve the relevance and quality of keyword extraction results in various applications, from search engines to content recommendation systems.

Sources: [extra_dict/stop_words.txt](). [test/extract_tags_stop_words.py](). [test/extract_tags_idfpath.py]().

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)
- [jieba/analyse/__init__.py](jieba/analyse/__init__.py)
- [jieba/posseg/__init__.py](jieba/posseg/__init__.py)

</details>



This document provides a comprehensive reference to the public interfaces of the jieba Chinese word segmentation library. It covers the core segmentation API, part-of-speech tagging functionality, keyword extraction methods, and tokenization capabilities for getting word positions.

For basic usage instructions and overview, see [Introduction & Overview](#1).

## Contents

- [Core API](#core-api)
- [Part-of-Speech Tagging API](#part-of-speech-tagging-api)
- [Keyword Extraction API](#keyword-extraction-api)
- [Tokenization API](#tokenization-api)
- [Parallel Processing API](#parallel-processing-api)

## Core API

The core API provides functionality for Chinese text segmentation using different modes and dictionary manipulation.

### Segmentation Functions

```mermaid
flowchart LR
    A["Input Text"] --> B["jieba.cut()"]
    B --> C1["cut_all=False (Default)"]
    B --> C2["cut_all=True (Full Mode)"]
    B --> C3["HMM=True/False"]
    B --> C4["use_paddle=True/False"]
    C1 --> D["Segmented Words"]
    C2 --> D
    C3 --> D
    C4 --> D
    E["jieba.cut_for_search()"] --> D
```

- **`jieba.cut(sentence, cut_all=False, HMM=True, use_paddle=False)`**
  - Segments a sentence into words
  - Parameters:
    - `sentence`: String to be segmented
    - `cut_all`: Boolean. If True, use full segmentation mode; if False (default), use accurate mode
    - `HMM`: Boolean. Whether to use Hidden Markov Model for unknown words
    - `use_paddle`: Boolean. Whether to use PaddlePaddle deep learning model for segmentation
  - Returns: A generator yielding segmented words

- **`jieba.lcut(sentence, cut_all=False, HMM=True, use_paddle=False)`**
  - Same as `cut()` but returns a list instead of a generator

- **`jieba.cut_for_search(sentence, HMM=True)`**
  - Provides finer segmentation for search engines
  - Also produces bigrams and trigrams for common words
  - Parameters:
    - `sentence`: String to be segmented
    - `HMM`: Boolean. Whether to use Hidden Markov Model
  - Returns: A generator yielding segmented words

- **`jieba.lcut_for_search(sentence, HMM=True)`**
  - Same as `cut_for_search()` but returns a list

Sources: [jieba/__init__.py:289-363]()

### Dictionary Management

```mermaid
flowchart TD
    A["Dictionary System"] --> B["Default Dictionary"]
    A --> C["User Dictionary"]
    
    B --> D["jieba.set_dictionary()"]
    C --> E["jieba.load_userdict()"]
    
    F["Word Management"] --> G["jieba.add_word()"]
    F --> H["jieba.del_word()"]
    F --> I["jieba.suggest_freq()"]
```

- **`jieba.load_userdict(file_path)`**
  - Loads a user-defined dictionary to improve segmentation accuracy
  - Parameters:
    - `file_path`: Path to user dictionary file or a file-like object
  - Dictionary format: Each line contains `word [frequency] [tag]`, with frequency and tag being optional

- **`jieba.add_word(word, freq=None, tag=None)`**
  - Adds a word to the dictionary
  - Parameters:
    - `word`: Word to add
    - `freq`: Word frequency (optional, calculated automatically if not provided)
    - `tag`: Part-of-speech tag (optional)

- **`jieba.del_word(word)`**
  - Removes a word from the dictionary
  - Parameters:
    - `word`: Word to remove

- **`jieba.suggest_freq(segment, tune=False)`**
  - Suggests word frequency to force the characters to be joined or separated
  - Parameters:
    - `segment`: Word or segment list
    - `tune`: Whether to adjust dictionary (default: False)
  - Returns: Suggested frequency

- **`jieba.set_dictionary(dictionary_path)`**
  - Sets the path of the dictionary
  - Parameters:
    - `dictionary_path`: Path to the new dictionary file

Sources: [jieba/__init__.py:374-516]()

## Part-of-Speech Tagging API

Part-of-speech tagging identifies the grammatical category of words in text.

```mermaid
flowchart LR
    A["Input Text"] --> B["jieba.posseg.cut()"]
    B --> C["HMM=True/False"]
    B --> D["use_paddle=True/False"]
    C --> E["Word/Tag Pairs"]
    D --> E
```

- **`jieba.posseg.cut(sentence, HMM=True, use_paddle=False)`**
  - Segments text and returns word-tag pairs
  - Parameters:
    - `sentence`: String to be segmented
    - `HMM`: Boolean. Whether to use Hidden Markov Model
    - `use_paddle`: Boolean. Whether to use PaddlePaddle model
  - Returns: A generator yielding `pair` objects

- **`jieba.posseg.lcut(sentence, HMM=True, use_paddle=False)`**
  - Same as `posseg.cut()` but returns a list

- **`jieba.posseg.pair`**
  - Class representing a word and its part-of-speech tag
  - Properties:
    - `word`: The word
    - `flag`: The part-of-speech tag
  - Methods:
    - `__str__`: Returns 'word/tag' format

### Common POS Tags

| Tag | Description |
|-----|-------------|
| n | Noun |
| v | Verb |
| a | Adjective |
| d | Adverb |
| m | Number |
| q | Measure word |
| r | Pronoun |
| p | Preposition |
| c | Conjunction |
| x | Non-lexeme character |
| eng | English word |

Sources: [jieba/posseg/__init__.py:44-310]()

## Keyword Extraction API

Keyword extraction identifies important words or terms from text.

```mermaid
flowchart TD
    A["Input Text"] --> B["Keyword Extraction"]
    B --> C1["jieba.analyse.extract_tags()"]
    B --> C2["jieba.analyse.textrank()"]
    C1 --> D["Keywords"]
    C2 --> D
    
    E["Configuration"] --> F1["jieba.analyse.set_stop_words()"]
    E --> F2["jieba.analyse.set_idf_path()"]
```

- **`jieba.analyse.extract_tags(sentence, topK=20, withWeight=False, allowPOS=())`**
  - Extracts keywords using TF-IDF algorithm
  - Parameters:
    - `sentence`: Text for keyword extraction
    - `topK`: Number of keywords to extract (default: 20)
    - `withWeight`: Whether to include weights (default: False)
    - `allowPOS`: Filter by part-of-speech tags
  - Returns: A list of keywords or (keyword, weight) tuples

- **`jieba.analyse.textrank(sentence, topK=20, withWeight=False, allowPOS=('ns', 'n', 'vn', 'v'))`**
  - Extracts keywords using TextRank algorithm
  - Parameters: Same as `extract_tags()`
  - Returns: A list of keywords or (keyword, weight) tuples

- **`jieba.analyse.set_stop_words(stop_words_path)`**
  - Sets stop words to be filtered in keyword extraction
  - Parameters:
    - `stop_words_path`: Path to stop words file

- **`jieba.analyse.set_idf_path(idf_path)`**
  - Sets custom IDF corpus path for TF-IDF
  - Parameters:
    - `idf_path`: Path to IDF file

Sources: [jieba/analyse/__init__.py:1-19]()

## Tokenization API

The tokenization API provides position information of the segmented words.

```mermaid
flowchart LR
    A["Input Text"] --> B["jieba.tokenize()"]
    B --> C1["mode=default"]
    B --> C2["mode=search"]
    C1 --> D["Word, Start, End"]
    C2 --> D
```

- **`jieba.tokenize(sentence, mode='default', HMM=True)`**
  - Segments text and returns position information
  - Parameters:
    - `sentence`: String to be segmented
    - `mode`: 'default' or 'search'
    - `HMM`: Whether to use Hidden Markov Model
  - Returns: A generator yielding (word, start_pos, end_pos) tuples

Example:
```python
# Get position information for each word
for word, start, end in jieba.tokenize("我爱北京天安门"):
    print(word, start, end)
```

Sources: [jieba/__init__.py:476-507]()

## Parallel Processing API

For handling large volumes of text more efficiently with multi-processing.

```mermaid
flowchart TD
    A["Parallel Processing"] --> B["jieba.enable_parallel()"]
    A --> C["jieba.disable_parallel()"]
    B --> D["Multi-threaded Segmentation"]
    C --> E["Single-threaded Segmentation"]
```

- **`jieba.enable_parallel(processnum=None)`**
  - Enables parallel processing for `cut` and `cut_for_search`
  - Parameters:
    - `processnum`: Number of processes to use (default: CPU count)
  - Note: Only works on POSIX systems, not Windows

- **`jieba.disable_parallel()`**
  - Disables parallel processing and returns to single-thread mode

Sources: [jieba/__init__.py:590-619]()

## Tokenizer Class

For advanced users who need custom segmentation instances.

```mermaid
flowchart TD
    A["jieba.Tokenizer"] --> B["Initialize"]
    B --> C["tokenizer = jieba.Tokenizer(dictionary=None)"]
    A --> D["Methods"]
    D --> E["tokenizer.cut()"]
    D --> F["tokenizer.load_userdict()"]
    D --> G["tokenizer.add_word()"]
    D --> H["...other methods"]
```

- **`jieba.Tokenizer(dictionary=None)`**
  - Creates a new tokenizer instance
  - Parameters:
    - `dictionary`: Path to dictionary file (optional)

- **Methods**
  - The Tokenizer class provides the same methods as the global API but works on its instance
  - Useful when you need multiple segmentation instances with different dictionaries

Example:
```python
# Create a custom tokenizer with a specific dictionary
custom_tokenizer = jieba.Tokenizer("path/to/dict.txt")
custom_tokenizer.add_word("自定义词")
words = custom_tokenizer.cut("使用自定义词进行分词")
```

Sources: [jieba/__init__.py:53-516]()

## Usage Examples

Here are some comprehensive examples showing how to use jieba's API:

### Basic Segmentation
```python
import jieba

# Default mode
words = jieba.cut("我来到北京清华大学")
print("Default Mode: " + "/ ".join(words))

# Full mode
words = jieba.cut("我来到北京清华大学", cut_all=True)
print("Full Mode: " + "/ ".join(words))

# Search engine mode
words = jieba.cut_for_search("小明硕士毕业于中国科学院计算所")
print("Search Mode: " + "/ ".join(words))
```

### POS Tagging
```python
import jieba.posseg as pseg

# Segmentation with part-of-speech tags
words = pseg.cut("我爱北京天安门")
for word, flag in words:
    print(f"{word} {flag}")
```

### Keyword Extraction
```python
import jieba.analyse

# Extract keywords using TF-IDF
text = "中华人民共和国是一个多民族国家，中国共产党领导人民建设社会主义现代化国家"
keywords = jieba.analyse.extract_tags(text, topK=5, withWeight=True)
for keyword, weight in keywords:
    print(f"{keyword} {weight:.4f}")

# Extract keywords using TextRank
keywords = jieba.analyse.textrank(text, topK=5, withWeight=True)
for keyword, weight in keywords:
    print(f"{keyword} {weight:.4f}")
```

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)

</details>



This page documents the core API of jieba, including the `Tokenizer` class and the global functions for Chinese text segmentation. It covers the fundamental interfaces for text segmentation, dictionary management, and customization. For information about specialized features like Part-of-Speech tagging, see [POS Tagging API](#6.2), and for keyword extraction, see [Keyword Extraction API](#6.3).

## Overview

Jieba's Core API provides the essential functionality for Chinese text segmentation. The API consists of:

1. The `Tokenizer` class - the foundation of jieba's segmentation capabilities
2. Global functions - convenience wrappers around the default Tokenizer instance
3. Parallel processing utilities - for improved performance on multi-core systems

### Architecture

```mermaid
classDiagram
    class Tokenizer {
        +FREQ: dict
        +total: int
        +initialized: bool
        +dictionary: str
        +user_word_tag_tab: dict
        +initialize()
        +cut()
        +cut_for_search()
        +load_userdict()
        +add_word()
        +del_word()
        +suggest_freq()
        +tokenize()
    }
    
    class "Global Functions" {
        +cut()
        +lcut()
        +cut_for_search()
        +lcut_for_search()
        +load_userdict()
        +add_word()
        +del_word()
        +suggest_freq()
        +tokenize()
    }
    
    class "Parallel Processing" {
        +enable_parallel()
        +disable_parallel()
    }
    
    Tokenizer <-- "Global Functions" : wraps default instance
    "Global Functions" <-- "Parallel Processing" : modifies behavior
    
    note for Tokenizer "Default instance: dt"
```

Sources: [jieba/__init__.py:53-516](), [jieba/__init__.py:520](), [jieba/__init__.py:523-539]()

## Tokenizer Class

The `Tokenizer` class is the core component that performs Chinese text segmentation using dictionary-based approaches combined with dynamic programming and Hidden Markov Models (HMM).

### Initialization

```python
tokenizer = Tokenizer(dictionary=DEFAULT_DICT)
```

Parameters:
- `dictionary`: Path to the dictionary file. If not specified, the default dictionary is used.

The `Tokenizer` class lazily initializes the dictionary when needed. The initialization process loads the dictionary, builds prefix dictionaries for efficient word lookup, and caches the results for future use.

Sources: [jieba/__init__.py:55-66](), [jieba/__init__.py:93-166]()

### Text Segmentation Methods

```mermaid
flowchart TB
    Text["Chinese Text Input"] --> Cut["cut()"]
    Cut -->|"cut_all=False\nHMM=True"| DefaultMode["Default Mode\n(Accurate Segmentation)"]
    Cut -->|"cut_all=True"| FullMode["Full Mode\n(All Possible Words)"]
    Cut -->|"HMM=False"| NoHMMMode["No HMM Mode\n(Dictionary-only)"]
    Cut -->|"use_paddle=True"| PaddleMode["PaddlePaddle Mode\n(Deep Learning)"]
    
    Text --> CutForSearch["cut_for_search()"]
    CutForSearch --> SearchMode["Search Mode\n(Finer Granularity)"]
    
    DefaultMode --> Results["Segmentation Results"]
    FullMode --> Results
    NoHMMMode --> Results
    PaddleMode --> Results
    SearchMode --> Results
```

Sources: [jieba/__init__.py:289-336](), [jieba/__init__.py:338-354]()

#### Primary Segmentation Methods

| Method | Purpose | Return Type | Parameters |
|--------|---------|-------------|------------|
| `cut` | Segment text into words | Generator yielding words | `sentence`, `cut_all=False`, `HMM=True`, `use_paddle=False` |
| `cut_for_search` | Finer segmentation for search engines | Generator yielding words | `sentence`, `HMM=True` |
| `lcut` | List version of `cut` | List of words | Same as `cut` |
| `lcut_for_search` | List version of `cut_for_search` | List of words | Same as `cut_for_search` |

Sources: [jieba/__init__.py:289-336](), [jieba/__init__.py:338-354](), [jieba/__init__.py:356-363]()

#### Segmentation Modes

1. **Default Mode** (`cut_all=False`, `HMM=True`): The most accurate mode, using dictionary and HMM for unknown words
2. **Full Mode** (`cut_all=True`): Returns all possible words found in the dictionary
3. **Search Mode** (`cut_for_search`): Optimized for search engines with finer granularity
4. **PaddlePaddle Mode** (`use_paddle=True`): Uses PaddlePaddle deep learning for enhanced accuracy

Sources: [jieba/__init__.py:289-336](), [jieba/__init__.py:338-354]()

### Dictionary Management Methods

```mermaid
flowchart LR
    subgraph "Dictionary System"
        DefaultDict["Default Dictionary\n(dict.txt)"]
        UserDict["User Dictionary"]
        FREQ["FREQ Dictionary\n(word frequency map)"]
    end
    
    subgraph "Dictionary Management"
        LoadUserDict["load_userdict()"]
        AddWord["add_word()"]
        DelWord["del_word()"]
        SuggestFreq["suggest_freq()"]
    end
    
    LoadUserDict --> UserDict
    AddWord --> FREQ
    DelWord --> FREQ
    SuggestFreq --> FREQ
    DefaultDict --> FREQ
    UserDict --> FREQ
```

Sources: [jieba/__init__.py:380-445]()

#### Dictionary Management Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `load_userdict` | Load a user dictionary file | `f`: file path or file-like object |
| `add_word` | Add a word to the dictionary | `word`, `freq=None`, `tag=None` |
| `del_word` | Remove a word from the dictionary | `word` |
| `suggest_freq` | Calculate a suggested frequency for a word | `segment`, `tune=False` |
| `set_dictionary` | Set a new dictionary file path | `dictionary_path` |

Sources: [jieba/__init__.py:380-516]()

### Tokenization with Position

The `tokenize` method provides word segmentation with position information:

```python
tokenizer.tokenize(sentence, mode="default", HMM=True)
```

Returns tuples of `(word, start_pos, end_pos)` for each word.

Sources: [jieba/__init__.py:476-507]()

## Global Functions

Jieba provides global functions that serve as wrappers around a default `Tokenizer` instance (`dt`). These functions provide a more convenient interface for common operations.

### Main Global Functions

| Function | Purpose | Wrapped Tokenizer Method |
|----------|---------|--------------------------|
| `jieba.cut` | Segment text into words | `Tokenizer.cut` |
| `jieba.lcut` | List version of `cut` | `Tokenizer.lcut` |
| `jieba.cut_for_search` | Finer segmentation for search | `Tokenizer.cut_for_search` |
| `jieba.lcut_for_search` | List version of `cut_for_search` | `Tokenizer.lcut_for_search` |
| `jieba.load_userdict` | Load a user dictionary | `Tokenizer.load_userdict` |
| `jieba.add_word` | Add a word to the dictionary | `Tokenizer.add_word` |
| `jieba.del_word` | Remove a word from the dictionary | `Tokenizer.del_word` |
| `jieba.suggest_freq` | Calculate suggested frequency | `Tokenizer.suggest_freq` |
| `jieba.tokenize` | Segmentation with positions | `Tokenizer.tokenize` |

Sources: [jieba/__init__.py:523-539]()

## Parallel Processing

Jieba offers parallel processing capabilities to improve performance on multi-core systems.

### Enabling and Disabling Parallel Processing

```python
# Enable parallel processing
jieba.enable_parallel(processnum=None)  # If processnum is None, use cpu_count()

# Disable parallel processing
jieba.disable_parallel()
```

When parallel processing is enabled, the `jieba.cut` and `jieba.cut_for_search` functions are replaced with parallel versions that process text segments concurrently.

**Limitations**: 
- Parallel mode only supports POSIX systems (not Windows)
- Only works with the default Tokenizer instance, not custom instances

Sources: [jieba/__init__.py:590-619]()

## Usage Examples

### Basic Text Segmentation

```python
# Default mode
seg_list = jieba.cut("我来到北京清华大学")
print("Default Mode: " + "/ ".join(seg_list))  # 我/ 来到/ 北京/ 清华大学

# Full mode
seg_list = jieba.cut("我来到北京清华大学", cut_all=True)
print("Full Mode: " + "/ ".join(seg_list))  # 我/ 来到/ 北京/ 清华/ 清华大学/ 华大/ 大学

# Search mode
seg_list = jieba.cut_for_search("小明硕士毕业于中国科学院计算所")
print("Search Mode: " + "/ ".join(seg_list))
```

### Dictionary Customization

```python
# Load user dictionary
jieba.load_userdict("user_dict.txt")

# Add words dynamically
jieba.add_word("石墨烯", freq=None, tag=None)
jieba.add_word("凱特琳", freq=None, tag=None)

# Delete words
jieba.del_word("自定义词")

# Adjust word frequencies
jieba.suggest_freq(("中", "将"), True)
```

### Tokenization with Position Information

```python
result = jieba.tokenize("永和服装饰品有限公司")
for tk in result:
    print("word: %s\tstart: %d\tend: %d" % tk)
```

## Performance Considerations

1. **Dictionary Loading**: The first time jieba is used, it needs to load the dictionary, which may take a few seconds. Subsequent calls will be much faster.

2. **Parallel Processing**: For large text volumes, enabling parallel processing can significantly improve performance on multi-core systems.

3. **Memory Usage**: The dictionary is loaded into memory, which can use significant RAM for large dictionaries.

Sources: [jieba/__init__.py:590-619](), [jieba/__init__.py:93-166]()

## API Reference Comparison

| Functionality | Object-Oriented API | Procedural API |
|---------------|---------------------|----------------|
| Basic segmentation | `Tokenizer.cut()` | `jieba.cut()` |
| List result | `Tokenizer.lcut()` | `jieba.lcut()` |
| Search optimized | `Tokenizer.cut_for_search()` | `jieba.cut_for_search()` |
| Position info | `Tokenizer.tokenize()` | `jieba.tokenize()` |
| Add word | `Tokenizer.add_word()` | `jieba.add_word()` |
| Load user dict | `Tokenizer.load_userdict()` | `jieba.load_userdict()` |
| Change dictionary | `Tokenizer.set_dictionary()` | `jieba.set_dictionary()` |
| Suggest frequency | `Tokenizer.suggest_freq()` | `jieba.suggest_freq()` |

Sources: [jieba/__init__.py:53-516](), [jieba/__init__.py:523-539]()

---

# Page: POS Tagging API

# POS Tagging API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/posseg/__init__.py](jieba/posseg/__init__.py)

</details>



This document provides a detailed reference for the Part-of-Speech (POS) tagging functionality in Jieba. For general information about POS tagging concepts and usage patterns, see [Part-of-Speech Tagging](#3.1).

## Overview

The POS Tagging API enables the assignment of grammatical tags (like nouns, verbs, adjectives) to words in a Chinese text. The implementation leverages both dictionary-based approaches and Hidden Markov Models (HMM) to provide accurate tagging results.

```mermaid
graph TD
    A["Chinese Text"] --> B["jieba.posseg.cut()"]
    B --> C["Word/Tag Pairs"]
    
    subgraph "POS Tagging System"
    B --> D["Dictionary Lookup"]
    B --> E["HMM Tagging"]
    D --> F["Known Words"]
    E --> G["Unknown Words"]
    F --> C
    G --> C
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
```

Sources: [jieba/posseg/__init__.py:273-305]()

## Core Classes

### pair Class

The `pair` class is a fundamental data structure that holds a word and its corresponding POS tag.

```mermaid
classDiagram
    class pair {
        +word: str
        +flag: str
        +__init__(word, flag)
        +__str__()
        +__iter__()
    }
```

**Methods:**
- `__init__(word, flag)`: Initializes a pair with a word and a POS tag.
- `__str__()`: Returns a string representation in the format "word/tag".
- `__iter__()`: Allows unpacking a pair into a word and tag tuple.

**Example Output:**
```
"我们/r" (where "我们" is the word and "r" is the POS tag for pronoun)
```

Sources: [jieba/posseg/__init__.py:44-75]()

### POSTokenizer Class

The `POSTokenizer` class is the main workhorse of POS tagging, extending Jieba's core tokenizer with tagging capabilities.

```mermaid
classDiagram
    class POSTokenizer {
        +tokenizer: jieba.Tokenizer
        +word_tag_tab: dict
        +__init__(tokenizer)
        +initialize(dictionary)
        +load_word_tag(file)
        +cut(sentence, HMM)
        +lcut(sentence, HMM)
    }
```

**Key Methods:**
- `__init__(tokenizer)`: Initializes with an optional Jieba tokenizer instance.
- `initialize(dictionary)`: Reloads the dictionary and word-tag table.
- `load_word_tag(file)`: Loads word-tag pairs from a dictionary file.
- `cut(sentence, HMM=True)`: Generator function that yields `pair` objects.
- `lcut(sentence, HMM=True)`: Returns a list of `pair` objects.

Sources: [jieba/posseg/__init__.py:78-253]()

## Text Processing Flow

The POS tagging process involves multiple steps to accurately assign tags to words:

```mermaid
flowchart TD
    A["Input Text"] --> B{"Split by Pattern"}
    B -->|"Chinese Characters"| C["DAG Segmentation"]
    B -->|"Non-Chinese"| D["Regex Processing"]
    
    C --> E{"Is HMM Enabled?"}
    E -->|"Yes"| F["HMM Refinement"]
    E -->|"No"| G["Simple Tagging"]
    
    F --> H["Tagged Words"]
    G --> H
    D --> H
    
    H --> I["Output: pair Objects"]
    
    subgraph "Internal Processing"
    J["Viterbi Algorithm"]
    K["Dictionary Lookup"]
    F --> J
    C --> K
    end
```

The flow involves:
1. Splitting text into Chinese and non-Chinese segments
2. Creating a Directed Acyclic Graph (DAG) for Chinese segments
3. Applying HMM for unknown words if enabled
4. Assigning POS tags based on dictionary and statistical models

Sources: [jieba/posseg/__init__.py:117-246](), [jieba/posseg/__init__.py:273-305]()

## Global Functions

### cut()

```python
cut(sentence, HMM=True, use_paddle=False)
```

A generator function that segments and tags text, yielding `pair` objects.

**Parameters:**
- `sentence` (str): The text to be segmented and tagged
- `HMM` (bool): Whether to use HMM for unknown words, default is `True`
- `use_paddle` (bool): Whether to use PaddlePaddle for tagging, default is `False`

**Returns:**
- Generator yielding `pair` objects

**Example:**
```python
import jieba.posseg as pseg
for word, flag in pseg.cut("我爱北京天安门"):
    print(word, flag)
# Output:
# 我 r
# 爱 v
# 北京 ns
# 天安门 ns
```

Sources: [jieba/posseg/__init__.py:273-305]()

### lcut()

```python
lcut(sentence, HMM=True, use_paddle=False)
```

Similar to `cut()` but returns a list of `pair` objects instead of a generator.

**Parameters:**
- `sentence` (str): The text to be segmented and tagged
- `HMM` (bool): Whether to use HMM for unknown words, default is `True`
- `use_paddle` (bool): Whether to use PaddlePaddle for tagging, default is `False`

**Returns:**
- List of `pair` objects

**Example:**
```python
import jieba.posseg as pseg
result = pseg.lcut("我爱北京天安门")
print(result)
# Output:
# [pair('我', 'r'), pair('爱', 'v'), pair('北京', 'ns'), pair('天安门', 'ns')]
```

Sources: [jieba/posseg/__init__.py:307-310]()

## Implementation Details

### Tagging Strategies

The `POSTokenizer` implements several different strategies for segmentation and tagging:

1. **Dictionary-based tagging** - Uses the word tag dictionary for known words
2. **HMM-based tagging** - Uses the Viterbi algorithm for unknown words
3. **Hybrid approach** - Combines both methods for optimal results
4. **PaddlePaddle integration** - Uses deep learning when enabled

```mermaid
graph TD
    A["POSTokenizer"] --> B["__cut_internal"]
    B --> C{"HMM Enabled?"}
    C -->|"Yes"| D["__cut_DAG"]
    C -->|"No"| E["__cut_DAG_NO_HMM"]
    
    D --> F["get_DAG"]
    D --> G["calc"]
    D --> H{"Unknown Word?"}
    H -->|"Yes"| I["__cut_detail"]
    H -->|"No"| J["Dictionary Lookup"]
    
    E --> K["get_DAG"]
    E --> L["calc"]
    E --> M["Dictionary Lookup"]
    
    I --> N["Viterbi Algorithm"]
    
    J --> O["pair Objects"]
    M --> O
    N --> O
```

Sources: [jieba/posseg/__init__.py:152-213](), [jieba/posseg/__init__.py:215-240]()

### Dictionary System

The POS tagger maintains a word-tag dictionary (`word_tag_tab`) that maps words to their corresponding POS tags. This dictionary is loaded from:

1. The default Jieba dictionary (`dict.txt`)
2. User dictionaries loaded via `jieba.load_userdict()`

The format for dictionary entries with POS tags is:
```
word frequency tag
```

For example:
```
北京 3 ns
```

Where `ns` is the tag for geographical names.

Sources: [jieba/posseg/__init__.py:97-115]()

## Tag Set Reference

Jieba uses a simplified version of the Chinese POS tag set. Common tags include:

| Tag | Description | Examples |
|-----|-------------|----------|
| n   | Noun        | 桌子 (table), 书 (book) |
| v   | Verb        | 吃 (eat), 跑 (run) |
| a   | Adjective   | 美丽 (beautiful), 快 (fast) |
| r   | Pronoun     | 我 (I), 你 (you) |
| m   | Numeral     | 一 (one), 二 (two) |
| q   | Quantifier  | 个 (piece), 本 (volume) |
| d   | Adverb      | 很 (very), 快 (quickly) |
| p   | Preposition | 在 (at), 从 (from) |
| c   | Conjunction | 和 (and), 或者 (or) |
| x   | Non-lexical | 的, 了, 着 (particles) |
| ns  | Place name  | 北京 (Beijing), 上海 (Shanghai) |
| t   | Time        | 今天 (today), 明年 (next year) |
| eng | English     | Python, Windows |

Sources: [jieba/posseg/__init__.py:135-150](), [jieba/posseg/__init__.py:142-148]()

## PaddlePaddle Integration

When `use_paddle=True` is specified, Jieba will use PaddlePaddle's deep learning capabilities for POS tagging if PaddlePaddle is installed.

```mermaid
flowchart LR
    A["cut(sentence, use_paddle=True)"] --> B{"PaddlePaddle Installed?"}
    B -->|"Yes"| C["lac_small.predict.get_result()"]
    B -->|"No"| D["Fall back to HMM"]
    
    C --> E["Convert to pair Objects"]
    D --> E
    
    E --> F["Return Results"]
```

**Note:** The PaddlePaddle integration may provide better accuracy for complex sentences but requires additional dependencies.

Sources: [jieba/posseg/__init__.py:280-291]()

## Parallel Processing

The POS tagging API supports parallel processing for improved performance on multi-core systems, when `jieba.enable_parallel()` has been called.

```mermaid
flowchart TD
    A["cut()"] --> B{"Parallel Enabled?"}
    B -->|"Yes"| C["Split Text into Lines"]
    B -->|"No"| D["Sequential Processing"]
    
    C --> E["Map _lcut_internal to Pool"]
    E --> F["Process Lines in Parallel"]
    F --> G["Combine Results"]
    
    D --> H["Direct Processing"]
    
    G --> I["Return Results"]
    H --> I
```

Sources: [jieba/posseg/__init__.py:296-304]()

## Performance Considerations

- Using `HMM=False` can improve speed but may reduce accuracy for unknown words
- PaddlePaddle integration (`use_paddle=True`) provides better accuracy but slower processing
- For large volumes of text, enabling parallel processing can significantly improve performance

---

# Page: Keyword Extraction API

# Keyword Extraction API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__main__.py](jieba/__main__.py)
- [jieba/analyse/__init__.py](jieba/analyse/__init__.py)
- [jieba/analyse/textrank.py](jieba/analyse/textrank.py)
- [test/extract_tags_with_weight.py](test/extract_tags_with_weight.py)
- [test/lyric.txt](test/lyric.txt)

</details>



## Purpose and Scope

This document provides technical details about the Keyword Extraction API in jieba, which enables extracting keywords from Chinese text. The API supports two main algorithms: TF-IDF and TextRank. For information about core segmentation capabilities, see [Core API](#6.1). For details on POS tagging, see [POS Tagging API](#6.2).

## Overview

The keyword extraction functionality in jieba is provided through the `jieba.analyse` module. It offers two primary approaches for extracting keywords from Chinese text:

1. **TF-IDF**: Term Frequency-Inverse Document Frequency based approach
2. **TextRank**: Graph-based ranking algorithm similar to Google's PageRank

```mermaid
graph TD
    A["jieba.analyse Module"] --> B["TF-IDF Method"]
    A --> C["TextRank Method"]
    
    B --> D["extract_tags()/tfidf()"]
    C --> E["textrank()"]
    
    subgraph "Customization"
        F["set_stop_words()"]
        G["set_idf_path()"]
    end
    
    B -.- F
    B -.- G
    C -.- F
```

Sources: [jieba/analyse/__init__.py:1-19]()

## API Functions

### Basic Extraction Functions

| Function | Description | Alias Of | Source |
|----------|-------------|----------|--------|
| `extract_tags()` | Extract keywords using TF-IDF algorithm | `default_tfidf.extract_tags` | Default method |
| `tfidf()` | Same as `extract_tags()` | `default_tfidf.extract_tags` | Alias for TF-IDF |
| `textrank()` | Extract keywords using TextRank algorithm | `default_textrank.extract_tags` | Graph-based algorithm |
| `set_stop_words()` | Set custom stop words list for both methods | - | Affects both methods |
| `set_idf_path()` | Set custom IDF corpus path | `default_tfidf.set_idf_path` | For TF-IDF only |

Sources: [jieba/analyse/__init__.py:9-18]()

## TF-IDF Keyword Extraction

The TF-IDF (Term Frequency-Inverse Document Frequency) algorithm identifies keywords by calculating word importance based on frequency in the document and rarity across all documents.

### Usage

```python
# Basic usage
keywords = jieba.analyse.extract_tags(text, topK=20, withWeight=False)

# With weights
keywords_with_weights = jieba.analyse.extract_tags(text, topK=20, withWeight=True)

# Alternative syntax
keywords = jieba.analyse.tfidf(text, topK=20, withWeight=False)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sentence` | string | - | Input text for keyword extraction |
| `topK` | int | 20 | Number of keywords to return (None returns all) |
| `withWeight` | boolean | False | Whether to include keyword weights in results |
| `allowPOS` | tuple | () | Filter keywords by specified POS tags |

Sources: [jieba/analyse/__init__.py:12](), [test/extract_tags_with_weight.py:37-43]()

## TextRank Keyword Extraction

TextRank is a graph-based ranking algorithm similar to Google's PageRank. It builds a graph where words are nodes and co-occurrences within a window are edges.

### Usage

```python
# Basic usage
keywords = jieba.analyse.textrank(text, topK=20, withWeight=False)

# With weights
keywords_with_weights = jieba.analyse.textrank(text, topK=20, withWeight=True)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sentence` | string | - | Input text for keyword extraction |
| `topK` | int | 20 | Number of keywords to return (None returns all) |
| `withWeight` | boolean | False | Whether to include keyword weights in results |
| `allowPOS` | tuple | ('ns', 'n', 'vn', 'v') | Filter keywords by specified POS tags |
| `withFlag` | boolean | False | Whether to include POS flags in results |

Sources: [jieba/analyse/__init__.py:14](), [jieba/analyse/textrank.py:69-108]()

## Keyword Extraction Process

The diagram below illustrates the keyword extraction process for both TF-IDF and TextRank methods:

```mermaid
flowchart TD
    A["Chinese Text"] --> B["Tokenization"]
    B --> C{"Algorithm Choice"}
    
    C -->|"TF-IDF"| D["Calculate Term Frequency"]
    D --> E["Apply IDF Weighting"]
    E --> F["Filter by POS Tags (if specified)"]
    F --> G["Remove Stop Words"]
    G --> H["Sort by Weight"]
    H --> I["Return Top K Keywords"]
    
    C -->|"TextRank"| J["Build Word Graph"]
    J --> K["Calculate Node Ranks"]
    K --> L["Filter by POS Tags (if specified)"]
    L --> M["Remove Stop Words"]
    M --> N["Sort by Weight"]
    N --> O["Return Top K Keywords"]
```

Sources: [jieba/analyse/textrank.py:69-108]()

## TextRank Implementation Details

The TextRank implementation in jieba uses an undirected weighted graph and applies the PageRank algorithm to rank the importance of words.

```mermaid
graph TD
    A["TextRank Class"] --> B["UndirectWeightedGraph Class"]
    A --> C["Tokenization (jieba.posseg)"]
    
    B --> D["addEdge() Method"]
    B --> E["rank() Method"]
    
    A --> F["pairfilter() Method"]
    A --> G["textrank() Method"]
    
    subgraph "Control Parameters"
        H["span = 5 (co-occurrence window)"]
        I["pos_filt (allowed POS tags)"]
        J["stop_words (filtered words)"]
    end
    
    G --> K["Return Keywords"]
```

The algorithm works as follows:

1. Tokenize the input text with POS tagging
2. Build a graph where nodes are words and edges represent co-occurrence within a window
3. Apply the PageRank algorithm to calculate word importance
4. Filter words by POS tags and remove stop words
5. Sort words by importance and return the top K

Sources: [jieba/analyse/textrank.py:13-54](), [jieba/analyse/textrank.py:57-110]()

## Customization Options

### Setting Stop Words

Stop words are common words that are filtered out during keyword extraction. You can customize the stop words list:

```python
jieba.analyse.set_stop_words('path/to/stop_words.txt')
```

This affects both TF-IDF and TextRank methods.

Sources: [jieba/analyse/__init__.py:16-18]()

### Setting IDF Path (TF-IDF only)

For TF-IDF, you can customize the IDF corpus:

```python
jieba.analyse.set_idf_path('path/to/idf.txt.big')
```

Sources: [jieba/analyse/__init__.py:13]()

## Return Types

The API returns different formats based on the `withWeight` parameter:

1. When `withWeight=False`:
   - Returns a list of keywords: `['word1', 'word2', ...]`

2. When `withWeight=True`:
   - For TF-IDF: Returns a list of tuples with words and weights: `[('word1', 0.2), ('word2', 0.1), ...]`
   - For TextRank: Returns a list of tuples with words and ranks: `[('word1', 0.8), ('word2', 0.6), ...]`

Sources: [jieba/analyse/textrank.py:100-107](), [test/extract_tags_with_weight.py:39-43]()

## Example Usage

Here's a complete example of using the keyword extraction API:

```python
import jieba.analyse

# Sample text
text = "jieba是一个优秀的Python中文分词库，支持四种分词模式和关键词提取功能。"

# TF-IDF extraction
print("TF-IDF keywords:")
tfidf_keywords = jieba.analyse.extract_tags(text, topK=5, withWeight=True)
for keyword, weight in tfidf_keywords:
    print(f"{keyword} {weight}")

# TextRank extraction
print("\nTextRank keywords:")
textrank_keywords = jieba.analyse.textrank(text, topK=5, withWeight=True)
for keyword, weight in textrank_keywords:
    print(f"{keyword} {weight}")

# Setting custom stop words
jieba.analyse.set_stop_words('stop_words.txt')

# Filtering by POS tags (only nouns and verbs)
textrank_filtered = jieba.analyse.textrank(text, topK=5, 
                                          allowPOS=('n', 'v'))
print("\nFiltered keywords:", textrank_filtered)
```

Sources: [test/extract_tags_with_weight.py:35-43]()

## Relationship to Other Components

The keyword extraction module relates to other jieba components as shown:

```mermaid
graph TD
    A["jieba Core Module"] --> B["jieba.analyse Module"]
    A --> C["jieba.posseg Module"]
    
    B --> D["TFIDF Class"]
    B --> E["TextRank Class"]
    
    E --> F["KeywordExtractor Class"]
    D --> F
    
    C --> E
    
    B --> G["ChineseAnalyzer (Whoosh Integration)"]
    
    subgraph "Jieba Feature Modules"
        B
        C
        H["jieba.finalseg Module"]
    end
```

The keyword extraction functionality depends on the core tokenization capabilities and leverages POS tagging for more accurate keyword identification. For more details on POS tagging, see [POS Tagging API](#6.2).

Sources: [jieba/analyse/__init__.py:1-7](), [jieba/analyse/textrank.py:8-9]()

---

# Page: Tokenization API

# Tokenization API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jieba/__init__.py](jieba/__init__.py)

</details>



## Purpose and Scope

The Tokenization API in jieba provides advanced text segmentation capabilities that not only split Chinese text into individual words but also track the position information of each word in the original text. Unlike the standard [Core API](#6.1) that returns only segmented words, the tokenization API returns tuples containing the word and its start and end positions, enabling applications that need to maintain the relationship between segmented words and their original locations in the text.

This functionality is particularly useful for applications such as search engines, text annotation tools, and information extraction systems that need to highlight matched terms, track entity positions, or annotate specific portions of text.

Sources: [jieba/__init__.py:476-507]()

## API Reference

### tokenize Function

The Tokenization API is primarily implemented through the `tokenize` function:

```python
tokenize(unicode_sentence, mode="default", HMM=True)
```

#### Parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `unicode_sentence` | str (unicode) | Required | The Chinese text string to be segmented |
| `mode` | str | "default" | Segmentation mode: "default" for standard segmentation, "search" for finer segmentation optimized for search engines |
| `HMM` | bool | True | Whether to use the Hidden Markov Model for unknown word recognition |

#### Return Value:

The function yields tuples of `(word, start, end)` where:
- `word`: The segmented word
- `start`: The starting position (character index) of the word in the original text
- `end`: The ending position (character index, exclusive) of the word in the original text

Sources: [jieba/__init__.py:476-487]()

## Processing Flow

```mermaid
flowchart TB
    subgraph "tokenize Function"
        A["Input: unicode_sentence"] --> B{"Validate Input\n(must be unicode)"}
        B -->|"Invalid"| C["Raise ValueError"]
        B -->|"Valid"| D{"mode?"}
        
        D -->|"default"| E["Process with default mode"]
        D -->|"search"| F["Process with search mode"]
        
        E --> G["cut(unicode_sentence, HMM)"]
        F --> H["cut(unicode_sentence, HMM)"]
        
        G --> I["For each word: yield\n(word, start, start+len(word))"]
        
        H --> J["For each word"]
        J --> K{"len(word) > 2?"}
        K -->|"Yes"| L["Generate 2-grams"]
        K -->|"No"| N
        
        J --> M{"len(word) > 3?"}
        M -->|"Yes"| N["Generate 3-grams"]
        M -->|"No"| O
        
        L --> O["yield (word, start, start+len(word))"]
        N --> O
        
        I --> P["Return position-aware tokens"]
        O --> P
    end
```

Sources: [jieba/__init__.py:476-507]()

## Relationship with Core Segmentation Functions

```mermaid
graph LR
    A["cut/lcut\n(Word segmentation)"] 
    B["tokenize\n(Position-aware segmentation)"]
    C["cut_for_search\n(Search-optimized segmentation)"]
    
    D["Tokenizer.tokenize method\n(implementation)"]
    E["dt (Default Tokenizer instance)"]
    
    E -->|"provides"| A
    E -->|"provides"| B
    E -->|"provides"| C
    B -->|"uses"| A
    B -->|"with search mode"| C
    B -.->|"delegates to"| D
    
    subgraph "Input/Output"
        F["Input: Chinese text"]
        G["Output: List of words"]
        H["Output: (word, start, end) tuples"]
    end
    
    F -->|"processed by"| A
    F -->|"processed by"| B
    F -->|"processed by"| C
    A --> G
    B --> H
    C --> G
```

Sources: [jieba/__init__.py:519-538]()

## Usage Examples

### Basic Usage (Default Mode)

```python
import jieba

text = "我来到北京清华大学"
result = jieba.tokenize(text)
for tk in result:
    print("word: %s\t\tstart: %d\tend: %d" % tk)
```

Output:
```
word: 我		start: 0	end: 1
word: 来到		start: 1	end: 3
word: 北京		start: 3	end: 5
word: 清华大学	start: 5	end: 9
```

### Search Mode Usage

```python
import jieba

text = "我来到北京清华大学"
result = jieba.tokenize(text, mode="search")
for tk in result:
    print("word: %s\t\tstart: %d\tend: %d" % tk)
```

Output:
```
word: 我		start: 0	end: 1
word: 来到		start: 1	end: 3
word: 北京		start: 3	end: 5
word: 清华		start: 5	end: 7
word: 大学		start: 7	end: 9
word: 清华大学	start: 5	end: 9
```

Sources: [jieba/__init__.py:476-507]()

## Implementation Details

### Position Tracking Mechanism

```mermaid
flowchart TB
    A["Initialize start position to 0"] --> B["Get next word from cut()"]
    B --> C["Calculate word width (length)"]
    C --> D["Yield (word, start, start+width)"]
    D --> E["Update start += width"]
    E --> F{"More words?"}
    F -->|"Yes"| B
    F -->|"No"| G["End"]
    
    subgraph "Search Mode (Additional Steps)"
        H["Check if word length > 2"]
        H --> I{"Generate n-grams"}
        I --> J["For each n-gram"]
        J --> K["Check if in dictionary"]
        K -->|"Yes"| L["Yield (n-gram, start+offset, start+offset+len(n-gram))"]
    end
    
    D -.->|"If mode='search'"| H
```

Sources: [jieba/__init__.py:487-507]()

## Difference Between Default and Search Modes

The tokenization API offers two modes that affect how words are segmented and reported:

1. **Default Mode**: Only yields tuples for words directly segmented by `cut()`
2. **Search Mode**: Additionally yields tuples for:
   - 2-character substrings (bigrams) of words longer than 2 characters
   - 3-character substrings (trigrams) of words longer than 3 characters

This behavior matches the `cut_for_search` function, which is designed to provide more granular segmentation for search engine applications.

### Mode Comparison Example

For the input text: "清华大学"

| Mode | Output Tuples |
|------|---------------|
| Default | `("清华大学", 0, 4)` |
| Search | `("清华", 0, 2)`, `("华大", 1, 3)`, `("大学", 2, 4)`, `("清华大", 0, 3)`, `("华大学", 1, 4)`, `("清华大学", 0, 4)` |

Note: The actual output may vary based on the dictionary.

Sources: [jieba/__init__.py:488-507]()

## Technical Constraints

1. The input to `tokenize` must be a Unicode string. If the input is not a Unicode string, a `ValueError` will be raised.

2. The tokenization API is not available in parallel mode. Enabling parallel processing with `enable_parallel()` will only affect the `cut` and `cut_for_search` functions.

3. Tokenization depends on the dictionary loaded by jieba, which affects word segmentation boundaries.

Sources: [jieba/__init__.py:485-486](), [jieba/__init__.py:590-619]()

## Use Cases

The Tokenization API is particularly useful for:

1. **Information Retrieval Systems**: When you need to highlight matched terms in search results
2. **Text Annotation Tools**: For maintaining the mapping between original text and annotations
3. **Named Entity Recognition**: When entity positions must be preserved 
4. **Text Analysis Applications**: Where word position information is important for further processing

## Related APIs

- For standard word segmentation without position information, see the [Core API](#6.1)
- For Part-of-Speech tagging, see the [POS Tagging API](#6.2)
- For keyword extraction, see the [Keyword Extraction API](#6.3)