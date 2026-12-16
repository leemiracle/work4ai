<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 7 Utilities and Tools · fetched 2026-11-19 -->

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alignment/README.md](alignment/README.md)
- [alignment/unsup_align.py](alignment/unsup_align.py)
- [alignment/unsup_multialign.py](alignment/unsup_multialign.py)
- [src/utils.cc](src/utils.cc)
- [src/utils.h](src/utils.h)

</details>



This page documents the utility functions and tools provided with the fastText library. These components support core operations throughout the codebase and include standalone tools for specialized tasks like multilingual word embedding alignment.

For information about the core components of fastText, see [Core Components](#2). For details about the Python interface, see [Python Interface](#6.1).

## Core Utilities

The fastText codebase includes a set of core utility functions that support various operations throughout the library. These utilities are primarily defined in the `utils` namespace.

```mermaid
graph TD
    subgraph "Utils Namespace"
        A["fasttext::utils"]
        A --> B["File Operations"]
        A --> C["Container Operations"]
        A --> D["Time Measurement"]
        A --> E["Display Utilities"]
        A --> F["Other Utilities"]
    
        B --> B1["size(std::ifstream&)"]
        B --> B2["seek(std::ifstream&, int64_t)"]
    
        C --> C1["contains<T>(vector, value)"]
        C --> C2["containsSecond<T1,T2>(vector, value)"]
    
        D --> D1["getDuration(start, end)"]
    
        E --> E1["ClockPrint"]
    
        F --> F1["compareFirstLess()"]
        F --> F2["FASTTEXT_DEPRECATED macro"]
    end
```

Sources: [src/utils.h](), [src/utils.cc]()

### File Operations

These utilities handle file I/O operations:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `size(std::ifstream& ifs)` | Gets the size of a file stream | [src/utils.cc:18-21]() |
| `seek(std::ifstream& ifs, int64_t pos)` | Seeks to a position in a file stream | [src/utils.cc:23-26]() |

These functions are used throughout the codebase when loading models and text files.

Sources: [src/utils.h:33-35](), [src/utils.cc:18-26]()

### Container Operations

Template functions for working with standard containers:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `contains<T>(const std::vector<T>&, const T&)` | Checks if a vector contains a specific value | [src/utils.h:37-41]() |
| `containsSecond<T1,T2>(const std::vector<std::pair<T1,T2>>&, const T2&)` | Checks if a vector of pairs contains a specific value in the second position | [src/utils.h:43-53]() |

These functions simplify common container operations used in dictionary lookups and prediction handling.

Sources: [src/utils.h:37-53]()

### Time Measurement and Display

Utilities for measuring and displaying time durations:

| Utility | Purpose | File Reference |
|---------|---------|----------------|
| `getDuration(start, end)` | Calculates duration between two time points | [src/utils.cc:28-33]() |
| `ClockPrint` | Formats duration in hours, minutes, and seconds | [src/utils.cc:35-45]() |

The `ClockPrint` class is particularly useful for formatting time estimates during training and is used in progress reporting.

Sources: [src/utils.h:55-66](), [src/utils.cc:28-45]()

### Other Utilities

Additional utility functions and definitions:

| Utility | Purpose | File Reference |
|---------|---------|----------------|
| `compareFirstLess()` | Compares the first element of a pair with a value | [src/utils.cc:47-49]() |
| `FASTTEXT_DEPRECATED` | Cross-platform macro for marking deprecated functions | [src/utils.h:19-25]() |
| `Predictions` | Type alias for `std::vector<std::pair<real, int32_t>>` representing prediction results | [src/utils.h:29]() |

Sources: [src/utils.h:19-29](), [src/utils.cc:47-49]()

## Word Embedding Alignment Tools

FastText provides specialized tools for aligning word embeddings across different languages. These tools are implemented in Python and are located in the `alignment` directory.

```mermaid
flowchart TD
    subgraph "Embedding Alignment Tools"
        A["Alignment Methods"]
        A --> B["Supervised Alignment\n(align.py)"]
        A --> C["Unsupervised Alignment\n(unsup_align.py)"]
        A --> D["Multilingual Alignment\n(unsup_multialign.py)"]
        
        subgraph "Core Functions"
            E["Optimization Algorithms"]
            F["Distance Metrics"]
            G["Matrix Operations"]
            
            E --> E1["align()"]
            E --> E2["convex_init()"]
            
            F --> F1["GWmatrix()"]
            F --> F2["rcsls()"]
            
            G --> G1["procrustes()"]
            G --> G2["sinkhorn()"]
        end
        
        B --> E
        C --> E
        C --> F
        C --> G
        D --> E
        D --> F
        D --> G
    end
```

Sources: [alignment/README.md](), [alignment/unsup_align.py](), [alignment/unsup_multialign.py]()

### Supervised Alignment

The supervised alignment method uses a bilingual lexicon to learn mappings between word embeddings in different languages.

Key features:
- Uses a retrieval criterion for learning bilingual word mappings
- Requires a supervised bilingual lexicon
- Implemented in `align.py` (referenced in README but not provided in the files)

Sources: [alignment/README.md:11-41]()

### Unsupervised Alignment

The unsupervised alignment method aligns word embeddings from two languages without requiring supervision.

```mermaid
flowchart LR
    A["unsup_align.py"] --> B["Load Embeddings"]
    B --> C["Compute Initial Mapping\nwith convex_init()"]
    C --> D["Refine Mapping\nwith align()"]
    D --> E["Evaluate Accuracy"]
    E --> F["Save Aligned Embeddings"]
    
    subgraph "Key Functions"
        G["convex_init(X, Y, niter, reg)"]
        H["align(X, Y, R, lr, bsz, nepoch)"]
        I["objective(X, Y, R)"]
    end
```

Key components:
- Uses Wasserstein Procrustes algorithm
- Implemented in `unsup_align.py`
- Uses Python Optimal Transport (POT) toolbox
- Main functions:
  - `objective()`: Computes objective value for alignment optimization
  - `align()`: Main algorithm for aligning embeddings
  - `convex_init()`: Initializes alignment with convex relaxation

Sources: [alignment/README.md:42-53](), [alignment/unsup_align.py]()

### Multilingual Alignment

The multilingual alignment tool aligns multiple languages to a common space without supervision.

```mermaid
flowchart TD
    A["unsup_multialign.py"] --> B["Load Embeddings"]
    B --> C["Initial Mapping with\nGromov-Wasserstein"]
    C --> D["Optimize L2 Loss"]
    D --> E["Optimize RCSLS Loss"]
    E --> F["Save Alignment Matrices"]
    
    subgraph "Key Functions"
        G["gromov_wasserstein()"]
        H["align()"]
        I["rcsls()"]
        J["getknn()"]
    end
```

Key components:
- Aligns multiple languages simultaneously to a common space
- Implemented in `unsup_multialign.py`
- Uses Python Optimal Transport (POT) toolbox
- Main functions:
  - `gromov_wasserstein()`: Computes Gromov-Wasserstein alignment
  - `align()`: Main algorithm for aligning multiple embeddings
  - `rcsls()`: Computes Relaxed Cross-domain Similarity Local Scaling loss
  - `getknn()`: Gets k-nearest neighbors for RCSLS computation

Sources: [alignment/README.md:54-67](), [alignment/unsup_multialign.py]()

## Using the Word Alignment Tools

The alignment tools can be used to align fastText word embeddings across different languages. The resulting aligned embeddings enable cross-lingual applications such as dictionary induction and cross-lingual information retrieval.

Example usage is provided in the `example.sh` script mentioned in the README.

Pre-aligned Wikipedia fastText embeddings produced using these tools are available on the fastText website: [https://fasttext.cc/docs/en/aligned-vectors.html](https://fasttext.cc/docs/en/aligned-vectors.html)

Sources: [alignment/README.md:1-27]()

## Integration with the FastText System

The utilities and tools fit into the overall fastText architecture as follows:

```mermaid
graph TD
    subgraph "fastText System"
        A["FastText"]
        
        A --> B["Core Components"]
        A --> C["Utilities and Tools"]
        
        B --> B1["Dictionary\n(dictionary.{h,cc})"]
        B --> B2["Model\n(model.{h,cc})"]
        B --> B3["Matrix Operations\n(matrix.{h,cc})"]
        
        C --> C1["Core Utilities\n(utils.{h,cc})"]
        C --> C2["Alignment Tools\n(alignment/*)"]
        
        C1 --"Used by"--> B1
        C1 --"Used by"--> B2
        C1 --"Used by"--> B3
        
        B1 --"Provides data for"--> C2
        B3 --"Provides embeddings for"--> C2
    end
```

The core utilities are used throughout the fastText codebase to support common operations like file handling and time measurement. The alignment tools provide post-processing capabilities for word embeddings learned by the main fastText models.

Sources: [src/utils.h](), [src/utils.cc](), [alignment/README.md]()

For more information about word representation learning, see [Word Representation Learning](#4.1). For information about utility functions used in the command-line interface, see [Command Line Interface](#2.4).

---

