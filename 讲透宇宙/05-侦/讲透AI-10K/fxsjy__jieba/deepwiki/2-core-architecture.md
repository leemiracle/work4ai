<!-- source: DeepWiki mcp.deepwiki.com · repo fxsjy/jieba · page 2 Core Architecture · fetched 2026-11-19 -->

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

