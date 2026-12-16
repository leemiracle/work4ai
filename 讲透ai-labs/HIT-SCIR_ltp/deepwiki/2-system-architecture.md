<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/ltp · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/extension/Cargo.toml](python/extension/Cargo.toml)
- [python/extension/README.md](python/extension/README.md)
- [python/interface/docs/conf.py](python/interface/docs/conf.py)
- [python/interface/docs/index.rst](python/interface/docs/index.rst)
- [python/interface/ltp/interface.py](python/interface/ltp/interface.py)
- [python/interface/ltp/mixin.py](python/interface/ltp/mixin.py)
- [rust/ltp/Cargo.toml](rust/ltp/Cargo.toml)
- [rust/ltp/README.md](rust/ltp/README.md)

</details>



This document describes the overall architecture of the Language Technology Platform (LTP), detailing the structural organization and relationships between its major components. For information about specific component implementations, see [Core Components](#2.1) and [NLP Pipeline Flow](#2.2).

## High-Level Architecture

LTP employs a dual implementation strategy, consisting of a neural network-based implementation in Python and a legacy perceptron-based implementation in Rust. This design allows LTP to offer different performance-accuracy tradeoffs for Chinese natural language processing tasks.

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonAPI["Python API"]
        CommandLine["Command Line Tools"]
        WebService["Web Service"]
    end
    
    subgraph "Core Implementation"
        NeuralImpl["Neural Implementation"]
        LegacyImpl["Legacy Implementation"]
    end
    
    subgraph "Language Processing Tasks"
        CWS["Chinese Word Segmentation"]
        POS["Part-of-Speech Tagging"]
        NER["Named Entity Recognition"]
        SRL["Semantic Role Labeling"]
        DEP["Dependency Parsing"]
        SDP["Semantic Dependency Parsing"]
    end
    
    subgraph "Implementation Languages"
        Rust["Rust Core"]
        Python["Python Modules"]
    end
    
    PythonAPI --> NeuralImpl
    PythonAPI --> LegacyImpl
    CommandLine --> LegacyImpl
    WebService --> PythonAPI
    
    NeuralImpl --> CWS
    NeuralImpl --> POS
    NeuralImpl --> NER
    NeuralImpl --> SRL
    NeuralImpl --> DEP
    NeuralImpl --> SDP
    
    LegacyImpl --> CWS
    LegacyImpl --> POS
    LegacyImpl --> NER
    
    LegacyImpl --> Rust
    NeuralImpl --> Python
    NeuralImpl -.-> Rust
```

Sources:
- [python/interface/ltp/interface.py:13-140]()
- [rust/ltp/README.md:10-45]()
- [python/extension/README.md:6-14]()

## Package and Component Structure

LTP is organized into several key packages and components that work together to provide NLP functionality:

```mermaid
graph TD
    subgraph "Python Packages"
        ltp["ltp"]
        ltp_core["ltp_core"]
        ltp_extension["ltp_extension"]
    end
    
    subgraph "Rust Crates"
        rust_ltp["rust/ltp"]
        rust_cffi["rust/ltp-cffi"]
    end
    
    subgraph "Components"
        LTPFactory["LTP Factory"]
        LTPNeural["LTP Neural"]
        LTPLegacy["LTP Legacy"]
        ModelHubMixin["ModelHubMixin"]
        Perceptron["Perceptron"]
    end
    
    ltp --> ltp_core
    ltp --> ltp_extension
    ltp_extension --> rust_cffi
    rust_cffi --> rust_ltp
    
    LTPFactory --> LTPNeural
    LTPFactory --> LTPLegacy
    LTPNeural --> ltp_core
    LTPLegacy --> ltp_extension
    ModelHubMixin --> LTPNeural
    Perceptron --> rust_ltp
```

Sources:
- [python/interface/ltp/interface.py:13-140]()
- [python/interface/ltp/mixin.py:14-167]()
- [python/extension/Cargo.toml:1-39]()
- [rust/ltp/Cargo.toml:1-73]()

## Implementation Strategy

LTP offers two distinct implementation approaches to provide a trade-off between accuracy and performance:

### Neural Implementation (Python-based)
- Implemented primarily in Python using PyTorch
- Provides higher accuracy for all NLP tasks
- Supports more advanced NLP tasks (SRL, DEP, SDP)
- Uses transformer-based models
- Slower but more accurate

### Legacy Implementation (Rust-based)
- Implemented in Rust for better performance
- Provides perceptron-based implementations for a subset of tasks (CWS, POS, NER)
- Multiple algorithm options (ap, pa, pa-i, pa-ii)
- Faster processing with competitive accuracy
- Parallelizable implementation

The factory function `LTP()` in [python/interface/ltp/interface.py:13-140]() serves as the main entry point, determining which implementation to use based on configuration.

Sources:
- [python/interface/ltp/interface.py:13-140]()
- [rust/ltp/README.md:10-45]()
- [python/extension/README.md:6-14]()

## NLP Processing Pipeline

LTP processes text through a series of natural language processing tasks organized in a pipeline:

```mermaid
graph LR
    Input["Chinese Text Input"] --> CWS["Chinese Word Segmentation (CWS)"]
    CWS --> POS["Part-of-Speech Tagging (POS)"]
    POS --> NER["Named Entity Recognition (NER)"]
    
    subgraph "Neural Implementation Only"
        NER --> SRL["Semantic Role Labeling (SRL)"]
        SRL --> DEP["Dependency Parsing (DEP)"]
        DEP --> SDP["Semantic Dependency Parsing (SDP)"]
    end
    
    subgraph "Both Implementations"
        CWS
        POS
        NER
    end
```

The pipeline is designed to be modular, allowing users to run only the specific tasks they need. The Legacy (Rust) implementation supports only the first three tasks (CWS, POS, NER), while the Neural implementation supports the complete pipeline.

Sources:
- [python/interface/ltp/interface.py:13-140]()
- [rust/ltp/README.md:48-66]()
- [python/extension/README.md:26-38]()

## Cross-Language Integration

LTP bridges Python and Rust through an extension layer, providing high performance while maintaining ease of use:

```mermaid
graph TD
    subgraph "Python Layer"
        py_interface["Python Interface (ltp)"]
        py_core["Neural Models (ltp_core)"]
        py_extension["Rust Bindings (ltp_extension)"]
    end
    
    subgraph "Rust Layer"
        rust_cffi["FFI Layer (ltp-cffi)"]
        rust_core["Core Implementation (ltp)"]
    end
    
    py_interface --> py_core
    py_interface --> py_extension
    py_extension --> rust_cffi
    rust_cffi --> rust_core
    
    subgraph "External Dependencies"
        PyTorch["PyTorch"]
        Transformers["Transformers"]
        PyO3["PyO3"]
        Rayon["Rayon"]
    end
    
    py_core --> PyTorch
    py_core --> Transformers
    rust_cffi --> PyO3
    rust_core --> Rayon
```

The integration is achieved through:
- The `ltp_extension` Python package that provides bindings to Rust code
- PyO3 for Rust-Python interoperability ([python/extension/Cargo.toml:24]())
- A specialized FFI layer that exposes Rust functionality to Python

Sources:
- [python/extension/Cargo.toml:1-39]()
- [rust/ltp/Cargo.toml:1-73]()
- [python/interface/ltp/interface.py:13-140]()

## Performance Considerations

The dual implementation approach allows LTP to offer different performance characteristics:

| Implementation | Speed (CWS) | Accuracy (CWS F1) | Tasks Supported |
|----------------|-------------|-------------------|-----------------|
| LTP Neural     | Slower      | High              | CWS, POS, NER, SRL, DEP, SDP |
| LTP Legacy (1 thread) | 1603.63 KB/s | 95.2% | CWS, POS, NER |
| LTP Legacy (16 threads) | 7745.16 KB/s | 95.2% | CWS, POS, NER |

The Rust-based legacy implementation provides significant performance advantages, especially when using multiple threads, while maintaining competitive accuracy levels.

Sources:
- [rust/ltp/README.md:67-119]()
- [python/extension/README.md:43-97]()

---

