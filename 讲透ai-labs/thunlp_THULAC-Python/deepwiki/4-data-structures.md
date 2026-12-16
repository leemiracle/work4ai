<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THULAC-Python · page 4 Data Structures · fetched 2026-11-19 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thulac/base/Dat.py](thulac/base/Dat.py)
- [thulac/base/Node.py](thulac/base/Node.py)
- [thulac/base/WordWithTag.py](thulac/base/WordWithTag.py)

</details>



This document provides a comprehensive overview of the key data structures used in THULAC-Python. Understanding these data structures is essential for developers who want to extend or modify the system. For information about performance optimization techniques, see [Performance Optimization](#5).

## 1. Data Structure Overview

THULAC-Python employs several specialized data structures to efficiently process and analyze Chinese text. The most significant data structure is the Double Array Trie (DAT), which serves as the backbone for dictionary lookups and feature representation. Other supporting data structures include Node and WordWithTag, which facilitate the text processing pipeline.

```mermaid
flowchart TD
    subgraph "Key Data Structures"
        DAT["Double Array Trie (Dat)"]
        DATMaker["DAT Maker"]
        Node["Node"]
        WordWithTag["WordWithTag"]
    end

    subgraph "Functionality"
        Dict["Dictionary Lookup"]
        Feature["Feature Extraction"]
        Tagging["Segmentation & Tagging"]
        Output["Output Representation"]
    end

    DAT --> Dict
    DAT --> Feature
    DATMaker --> DAT
    Node --> Tagging
    WordWithTag --> Output
```

Sources: [thulac/base/Dat.py](thulac/base/Dat.py), [thulac/base/Node.py](thulac/base/Node.py), [thulac/base/WordWithTag.py](thulac/base/WordWithTag.py)

## 2. Double Array Trie (DAT)

The Double Array Trie is the central data structure in THULAC-Python, implemented in the `Dat` class. This structure enables efficient string matching operations with large dictionaries, which is crucial for Chinese text processing.

### 2.1 Structure and Implementation

The DAT consists of a single array (represented as a tuple in Python) where each element contains two integers. The structure is designed to efficiently encode a trie (prefix tree) using just two arrays (base and check), combined into a single array with alternating elements.

```mermaid
classDiagram
    class Dat {
        +datSize: int
        +dat: tuple
        +__init__(filename, datSize, oldDat)
        +printDat(filename)
        +getIndex(base, character)
        +search(sentence, bs, es)
        +match(word)
        +update(word, value)
        +getInfo(prefix)
        +getDatSize()
        +getDat()
    }
    
    class DATMaker {
        +head: int
        +tail: int
        +datSize: int
        +dat: list
        +__init__()
        +use(ind)
        +extends()
        +shrink()
        +alloc(offsets)
        +genChildren(lexicon, start, prefix, children)
        +assign(check, offsets, isWord)
        +makeDat(lexicon, noPrefix)
    }
    
    Dat <|-- DATMaker
```

The `Dat` class offers methods for matching, searching, and traversing the trie structure. Key operations include:

- **Initialization**: Loads the trie from a file or existing data [thulac/base/Dat.py:9-26]()
- **Match**: Finds exact matches for a word [thulac/base/Dat.py:64-75]()
- **Search**: Finds all matches in a sentence [thulac/base/Dat.py:42-62]()
- **Update**: Modifies values in the trie [thulac/base/Dat.py:77-80]()

The `DATMaker` class extends `Dat` and provides functionality to construct a new Double Array Trie from a lexicon.

Sources: [thulac/base/Dat.py:7-98](thulac/base/Dat.py)

### 2.2 Memory Layout and Access Pattern

The Double Array Trie uses a compact memory representation with an interesting access pattern:

```mermaid
flowchart LR
    subgraph "DAT Memory Layout"
        direction TB
        base0["base[0]"] --- check0["check[0]"]
        base1["base[1]"] --- check1["check[1]"]
        base2["base[2]"] --- check2["check[2]"]
        baseN["base[n]"] --- checkN["check[n]"]
    end
    
    subgraph "Character Transition"
        direction TB
        S["Current State (s)"]
        C["Character (c)"]
        T["Target State (t)"]
    end
    
    S -- "index = base[s] + c" --> T
    T -- "validate: check[index] == s?" --> Valid["Valid Transition"]
```

In the DAT implementation, the base and check arrays are interleaved:
- Even indices (0, 2, 4, ...) store base values
- Odd indices (1, 3, 5, ...) store check values

This allows for efficient character transitions where:
1. For a state `s` and character `c`, compute `t = base[s] + c`
2. Validate the transition by checking `check[t] == s`

Sources: [thulac/base/Dat.py:36-40](thulac/base/Dat.py)

### 2.3 DAT Construction Process

The `DATMaker` class implements an algorithm to efficiently construct a Double Array Trie from a lexicon. The process involves:

1. Sorting the lexicon
2. Iteratively finding appropriate base values for each state
3. Assigning base and check values to maintain the trie structure

```mermaid
flowchart TD
    Start["Start"] --> Sort["Sort Lexicon"]
    Sort --> Init["Initialize DAT with Root"]
    Init --> Loop["For each word in lexicon"]
    Loop --> Find["Find common prefix length"]
    Find --> Extend["Extend trie for new characters"]
    Extend --> Allocate["Allocate space for transitions"]
    Allocate --> Assign["Assign base/check values"]
    Assign --> Check["More words?"]
    Check -- "Yes" --> Loop
    Check -- "No" --> Shrink["Shrink unused space"]
    Shrink --> End["End"]
```

The construction process carefully manages memory allocation to create a compact representation while minimizing collisions between state transitions.

Sources: [thulac/base/Dat.py:113-240](thulac/base/Dat.py)

## 3. Supporting Data Structures

### 3.1 Node Structure

The `Node` class represents a basic node in a graph structure, used during the segmentation and tagging process. Each node has a type and maintains lists of predecessors and successors.

```mermaid
classDiagram
    class Node {
        +type: int
        +predecessors: list
        +successors: list
    }
```

Though minimal, this structure is crucial for building the processing graph that represents possible segmentation paths during text analysis.

Sources: [thulac/base/Node.py:1-4](thulac/base/Node.py)

### 3.2 WordWithTag Structure

The `WordWithTag` class represents the output format for segmented and tagged words. It stores a word, its corresponding part-of-speech tag, and a separator character used to join them in the output.

```mermaid
classDiagram
    class WordWithTag {
        +word: string
        +tag: string 
        +separator: char
        +__init__(separator)
    }
```

This structure facilitates the formatting of the final output from the THULAC processing pipeline.

Sources: [thulac/base/WordWithTag.py:1-9](thulac/base/WordWithTag.py)

## 4. Data Structure Relationships and Flow

The data structures in THULAC-Python interact in a well-defined processing pipeline. Here's how they relate to each other:

```mermaid
flowchart LR
    Input["Input Text"] --> Preprocess["Preprocessor"]
    Preprocess --> Graph["Node Graph Construction"]
    
    subgraph "Core Processing"
        Graph --> Viterbi["Viterbi Algorithm"]
        Dictionary["Dictionary (DAT)"] --> Viterbi
        Model["Model (DAT)"] --> Viterbi
    end
    
    Viterbi --> Postprocess["Postprocessor"]
    Postprocess --> Output["WordWithTag Output"]
```

1. Input text is preprocessed to handle special characters and convert traditional to simplified Chinese if needed.
2. A graph of `Node` objects is constructed to represent potential segmentation paths.
3. The Viterbi algorithm uses the Double Array Trie (DAT) for dictionary lookups and model feature extraction.
4. The segmentation and tagging results are postprocessed for special cases.
5. Final output is formatted using `WordWithTag` objects.

## 5. DAT Usage Patterns in THULAC

The Double Array Trie is used in several key components of THULAC-Python:

```mermaid
flowchart TD
    DAT["Double Array Trie (DAT)"] --> Dict["User Dictionary"]
    DAT --> Model["Language Model"]
    DAT --> Time["Time Word Recognition"]
    DAT --> Punct["Punctuation Processing"]
    
    subgraph "Processing Pipeline"
        direction LR
        Dict --> Segment["Segmentation"]
        Model --> Segment
        Segment --> Tag["POS Tagging"]
        Tag --> Post["Postprocessing"]
        Post --> Time
        Post --> Punct
    end
```

1. **User Dictionary**: Custom dictionaries are loaded into a DAT for efficient lookup during segmentation.
2. **Language Model**: The statistical model for character-based tagging uses a DAT to store weights and features.
3. **Time Word Recognition**: A specialized DAT identifies and normalizes time expressions.
4. **Punctuation Processing**: Another DAT handles punctuation marks appropriately.

The use of the same efficient data structure across different components enables THULAC-Python to maintain high performance throughout the text processing pipeline.

Sources: [thulac/base/Dat.py](thulac/base/Dat.py)

## 6. Performance Characteristics

The Double Array Trie data structure provides several performance advantages:

1. **Lookup Efficiency**: O(m) time complexity for matching a string of length m
2. **Space Efficiency**: Compact representation compared to naive trie implementations
3. **Batch Processing**: Efficient for processing multiple lookups on the same structure

The trade-off is that DAT construction is more complex and modifications after construction are limited, making it best suited for static dictionaries and models.

```mermaid
flowchart LR
    subgraph "Operation Complexity"
        Match["Match: O(m)"]
        Search["Search: O(n·m)"]
        Update["Update: O(m)"]
        Construction["Construction: O(n·log(n))"]
    end
    
    subgraph "Variables"
        M["m = word length"]
        N["n = dictionary size"]
    end
```

Understanding these performance characteristics is crucial when extending or customizing THULAC-Python for specific applications.

Sources: [thulac/base/Dat.py:42-75](thulac/base/Dat.py)

---

