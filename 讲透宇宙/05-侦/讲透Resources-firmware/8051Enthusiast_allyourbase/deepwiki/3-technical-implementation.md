<!-- source: DeepWiki mcp.deepwiki.com · repo 8051Enthusiast/allyourbase · page 3 Technical Implementation · fetched 2026-11-16 -->

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allyourbase.py](allyourbase.py)

</details>



This document provides a comprehensive technical overview of how the allyourbase system works internally, covering the core algorithms, data structures, and implementation details. This material is intended for developers who need to understand the technical foundation of the system, whether for modification, debugging, or educational purposes.

For detailed explanations of the underlying mathematical concepts, see [Mathematical Foundations](#3.2). For step-by-step algorithm details, see [Algorithm Overview](#3.1). For specific function documentation, see [Function Reference](#3.4).

## System Overview

The allyourbase system implements a firmware base address detection algorithm using statistical correlation between string locations and pointer target addresses. The core insight is that strings embedded in firmware often have pointers referencing them, and the correlation pattern reveals the base address where the firmware is loaded in memory.

The system operates on raw binary data and uses advanced mathematical techniques to efficiently solve what would otherwise be a computationally intractable brute-force search problem across 64-bit address spaces.

**Core Data Processing Pipeline**

```mermaid
flowchart TD
    A[Binary File Input] --> B["get_string_addresses()"]
    A --> C["get_pointed_addresses()"]
    B --> D["String Address Set"]
    C --> E["Pointer Target Set"]
    F["find_coprime_numbers()"] --> G["Modulo List"]
    D --> H["find_max_overlap()"]
    E --> H
    G --> H
    H --> I["Chinese Remainder Theorem"]
    I --> J["Base Address Offset"]
    
    subgraph "FFT Processing"
        H --> K["numpy.fft.rfft()"]
        K --> L["Convolution"]
        L --> M["numpy.fft.irfft()"]
        M --> N["numpy.argmax()"]
    end
    
    N --> I
```

Sources: [allyourbase.py:90-129](), [README.md:31-50]()

## Core Algorithm Components

The implementation consists of four primary functional components that map directly to the mathematical approach described in the algorithm documentation:

| Component | Function | Purpose |
|-----------|----------|---------|
| String Extraction | `get_string_addresses()` | Identifies UTF-8 NUL-terminated strings using regex |
| Pointer Analysis | `get_pointed_addresses()` | Interprets aligned byte sequences as memory pointers |
| Modular Arithmetic Setup | `find_coprime_numbers()` | Generates coprime moduli for Chinese Remainder Theorem |
| Correlation Engine | `find_max_overlap()` | Performs FFT-based cross-correlation and CRT reconstruction |

**Function Interaction Architecture**

```mermaid
graph TB
    subgraph "main execution"
        A["argparse"] --> B["file read"]
        B --> C["get_string_addresses"]
        B --> D["get_pointed_addresses"]
        E["find_coprime_numbers"] --> F["find_max_overlap"]
        C --> F
        D --> F
        F --> G["offset calculation"]
    end
    
    subgraph "get_string_addresses"
        H["re.finditer"] --> I["UTF-8 regex pattern"]
        I --> J["set comprehension"]
    end
    
    subgraph "get_pointed_addresses"
        K["range iteration"] --> L["int.from_bytes"]
        L --> M["endianness handling"]
        M --> N["set collection"]
    end
    
    subgraph "find_coprime_numbers"
        O["math.gcd"] --> P["coprimality test"]
        P --> Q["product calculation"]
    end
    
    subgraph "find_max_overlap"
        R["numpy.zeros"] --> S["indicator vectors"]
        S --> T["numpy.fft.rfft"]
        T --> U["element-wise multiplication"]
        U --> V["numpy.fft.irfft"]
        V --> W["numpy.argmax"]
        W --> X["Chinese Remainder Theorem"]
    end
    
    C --> H
    D --> K
    E --> O
    F --> R
```

Sources: [allyourbase.py:10-88](), [allyourbase.py:90-129]()

## Data Structures and Memory Management

The system uses several key data structures optimized for the correlation algorithm:

**Primary Data Types**

- **String Address Set** (`set[int]`): Contains file offsets where valid UTF-8 strings begin
- **Pointer Target Set** (`set[int]`): Contains all possible memory addresses that pointers could reference
- **Indicator Vectors** (`numpy.ndarray`): Dense arrays representing address presence modulo prime numbers
- **Modulo List** (`list[int]`): Sequence of pairwise coprime integers for Chinese Remainder Theorem

The memory footprint scales linearly with file size due to the indicator vector allocation, with the constant factor determined by the slack factor parameter (`-f`).

Sources: [allyourbase.py:10-36](), [allyourbase.py:59-88]()

## String Detection Implementation

The string detection component uses a carefully crafted regular expression to identify UTF-8 encoded strings with specific characteristics required for reliable base address detection.

**String Pattern Matching Process**

```mermaid
flowchart LR
    A["Binary Data"] --> B["UTF-8 Regex"]
    B --> C["Character Classes"]
    C --> D["Length Validation"]
    D --> E["NUL Termination"]
    E --> F["Offset Collection"]
    
    subgraph "Regex Components"
        G["ASCII printable: 0x20-0x7E"]
        H["2-byte UTF-8: 0xC2-0xDF"]
        I["3-byte UTF-8: 0xE0-0xEF"]
        J["4-byte UTF-8: 0xF0-0xF4"]
        K["Control chars: \\n\\r\\t\\f"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
```

The regex pattern at [allyourbase.py:17-22]() deliberately includes overlong encodings and surrogates since the detection is heuristic rather than strict UTF-8 validation.

Sources: [allyourbase.py:10-23]()

## Pointer Interpretation System

The pointer analysis component treats the binary data as a sequence of potential memory pointers, configurable for different architectures and alignment requirements.

**Pointer Processing Configuration**

| Parameter | Variable | Default | Purpose |
|-----------|----------|---------|---------|
| Length | `args.l` | Required | Pointer size in bytes (4 for 32-bit, 8 for 64-bit) |
| Endianness | `args.e` | `little` | Byte order interpretation |
| Alignment | `args.a` | `args.l` | Address alignment constraint |

The `get_pointed_addresses()` function at [allyourbase.py:26-36]() iterates through the binary data at the specified alignment intervals, interpreting each sequence as a pointer value using Python's `int.from_bytes()` with the configured endianness.

Sources: [allyourbase.py:26-36](), [allyourbase.py:105-107]()

## Performance and Scalability Characteristics

The implementation achieves efficiency through several key design decisions:

1. **Linear Memory Scaling**: Memory usage grows linearly with file size due to indicator vector allocation
2. **FFT Optimization**: Cross-correlation uses FFT for O(n log n) complexity instead of O(n²) brute force
3. **Modular Reduction**: Address space reduction via coprime moduli makes large address spaces tractable
4. **Configurable Precision**: Slack factor (`-f`) allows trading memory/time for accuracy

The system can handle firmware images in the tens of megabytes, with the primary limitation being available RAM for the indicator vectors used in the FFT calculations.

Sources: [README.md:6-7](), [allyourbase.py:108-112](), [allyourbase.py:118-119]()

---

