<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/ltp · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/extension/Cargo.toml](python/extension/Cargo.toml)
- [python/interface/README.md](python/interface/README.md)
- [python/interface/ltp/__init__.py](python/interface/ltp/__init__.py)
- [python/interface/ltp/legacy.py](python/interface/ltp/legacy.py)
- [python/interface/ltp/nerual.py](python/interface/ltp/nerual.py)
- [python/interface/setup.py](python/interface/setup.py)
- [rust/ltp/Cargo.toml](rust/ltp/Cargo.toml)

</details>



The Language Technology Platform (LTP) is a comprehensive Chinese Natural Language Processing (NLP) toolkit developed by the Social Computing and Information Retrieval Research Center at Harbin Institute of Technology (HIT-SCIR). LTP provides a suite of text analysis capabilities for processing Chinese text, including word segmentation, part-of-speech tagging, named entity recognition, and more advanced parsing tasks.

LTP 4.x represents a significant redesign of the platform, featuring dual implementation strategies to balance accuracy and performance, cross-language integration between Python and Rust, and support for multiple model sizes to accommodate different use cases.

For information about system architecture and component relationships, see [System Architecture](#2).

Sources: [README.md:9-12](), [python/interface/README.md:9-12]()

## Key Features

- **Six Fundamental NLP Tasks**: 
  - Chinese Word Segmentation (CWS)
  - Part-of-Speech Tagging (POS)
  - Named Entity Recognition (NER)
  - Semantic Role Labeling (SRL)
  - Dependency Parsing (DEP)
  - Semantic Dependency Parsing (SDP/SDPG)

- **Dual Implementation Strategy**:
  - Neural implementation (PyTorch-based): Supports all six tasks with high accuracy
  - Legacy implementation (Rust-based): Offers superior performance for CWS, POS, and NER tasks

- **Multiple Pre-trained Models**: Models of different sizes (Base, Small, Tiny) and implementations (Neural, Legacy) allowing users to trade-off between accuracy and speed

- **Cross-Language Integration**: Python interface with Rust core for performance-critical components

- **Easy-to-Use APIs**: Simple interfaces for both Python and Rust

Sources: [README.md:42-59](), [python/interface/README.md:42-59]()

## Architecture Overview

```mermaid
graph TD
    subgraph "User Interfaces"
        PythonAPI["Python API"]
        CommandLine["Command Line Tools"]
        WebService["Web Service"]
    end
    
    subgraph "Implementation Approaches"
        Neural["Neural Implementation"]
        Legacy["Legacy Implementation"]
    end
    
    subgraph "NLP Tasks"
        CWS["Chinese Word Segmentation"]
        POS["Part-of-Speech Tagging"]
        NER["Named Entity Recognition"]
        SRL["Semantic Role Labeling"]
        DEP["Dependency Parsing"]
        SDP["Semantic Dependency Parsing"]
    end
    
    PythonAPI --> Neural
    PythonAPI --> Legacy
    CommandLine --> Legacy
    WebService --> PythonAPI
    
    Neural --> CWS & POS & NER & SRL & DEP & SDP
    Legacy --> CWS & POS & NER
```

Sources: [README.md:42-59](), [python/interface/README.md:42-59]()

## Package Structure

```mermaid
graph TD
    subgraph "Python Packages"
        ltp["ltp - Interface Package"]
        ltp_core["ltp_core - Neural Models"]
        ltp_extension["ltp_extension - Rust Bindings"]
    end
    
    subgraph "Rust Crates"
        rust_ltp["rust/ltp - Core Functionality"]
        rust_cffi["rust/ltp-cffi - C Interface"]
    end
    
    ltp --> ltp_core
    ltp --> ltp_extension
    ltp_extension --> rust_cffi
    rust_cffi --> rust_ltp
```

The LTP codebase is organized into multiple packages that work together:

1. **Interface Package** (`ltp`): Provides the main Python API for users, integrates both neural and legacy implementations.
2. **Neural Core** (`ltp_core`): Contains PyTorch models for all NLP tasks.
3. **Rust Bindings** (`ltp_extension`): Bridge between Python and Rust implementations.
4. **Rust Core** (`rust/ltp`): High-performance implementation of core algorithms.
5. **C Foreign Function Interface** (`rust/ltp-cffi`): Allows C/C++ code to use LTP.

Sources: [python/interface/setup.py:10-39](), [rust/ltp/Cargo.toml:1-73](), [python/extension/Cargo.toml:1-39]()

## Processing Pipeline

```mermaid
graph LR
    Input["Chinese Text Input"] --> CWS["Chinese Word Segmentation"]
    CWS --> POS["Part-of-Speech Tagging"]
    POS --> NER["Named Entity Recognition"]
    NER --> SRL["Semantic Role Labeling"]
    SRL --> DEP["Dependency Parsing"]
    DEP --> SDP["Semantic Dependency Parsing"]
    
    subgraph "LTP Pipeline Flow"
        CWS
        POS
        NER
        SRL
        DEP
        SDP
    end
```

The LTP pipeline processes Chinese text through a sequence of increasingly complex NLP tasks. Each component builds on the results of previous components:

1. **Chinese Word Segmentation (CWS)**: Divides Chinese text into words (a necessary first step since Chinese doesn't use spaces between words)
2. **Part-of-Speech Tagging (POS)**: Assigns grammatical categories to words
3. **Named Entity Recognition (NER)**: Identifies entities like people, organizations, and locations
4. **Semantic Role Labeling (SRL)**: Identifies predicates and their arguments in sentences
5. **Dependency Parsing (DEP)**: Creates tree structures representing syntactic relationships
6. **Semantic Dependency Parsing (SDP)**: Creates graph structures representing semantic relationships

The neural implementation supports all six tasks, while the legacy implementation supports only the first three tasks.

Sources: [python/interface/ltp/nerual.py:29-491](), [python/interface/ltp/legacy.py:12-181]()

## Implementation Approaches

LTP offers two different implementation approaches to provide flexibility for different use cases:

| Implementation | Language | Supported Tasks | Strengths |
|----------------|----------|-----------------|-----------|
| Neural | Python (PyTorch) | All 6 tasks | Highest accuracy, complete feature set |
| Legacy | Rust | CWS, POS, NER | Significantly faster (3.55x-17.17x speed improvement) |

Users can choose the appropriate implementation based on their needs for accuracy, speed, and task coverage.

Sources: [README.md:42-46](), [python/interface/README.md:42-46]()

## Model Variants

LTP offers multiple pre-trained models with different size/performance tradeoffs:

| Model | Size | Accuracy | Speed | Tasks |
|-------|------|----------|-------|-------|
| Base/Base1/Base2 | Largest | Highest | Slowest | All 6 tasks |
| Small | Medium | Good | Medium | All 6 tasks |
| Tiny | Smallest | Lower | Fastest | All 6 tasks |
| Legacy | - | Comparable to LTP3 | Fastest (21,581 sentences/sec) | CWS, POS, NER |

Models are available via Hugging Face Hub and can be downloaded automatically:

```python
from ltp import LTP

# Use small model (good balance of accuracy and speed)
ltp = LTP("LTP/small")

# For maximum speed with decent accuracy
ltp = LTP("LTP/legacy")
```

Sources: [README.md:146-158](), [python/interface/README.md:142-154]()

## Code Implementation Details

### Python Interface

The main LTP class in Python serves as the primary entry point for users:

```mermaid
graph TD
    subgraph "Python Interface Layer"
        LTP_class["LTP class"]
        pipeline["pipeline() method"]
    end
    
    subgraph "Implementation Backends"
        Neural["Neural Implementation (PyTorch)"]
        Legacy["Legacy Implementation (Rust)"]
    end
    
    LTP_class --> pipeline
    pipeline --> Neural
    pipeline --> Legacy
    
    subgraph "Tasks"
        cws["CWS"]
        pos["POS"]
        ner["NER"]
        srl["SRL"]
        dep["DEP"]
        sdp["SDP/SDPG"]
    end
    
    Neural --> cws & pos & ner & srl & dep & sdp
    Legacy --> cws & pos & ner
```

The interface package provides a unified API for both implementations, allowing users to:
- Load pre-trained models from HuggingFace Hub or local files
- Process text through the full NLP pipeline or selected tasks
- Add custom words to the segmentation dictionary
- Customize the output format

Sources: [python/interface/ltp/nerual.py:33-556](), [python/interface/ltp/legacy.py:13-185](), [python/interface/ltp/__init__.py:1-11]()

### Version History

LTP 4.x has gone through several iterations:

- **4.0.0**: Initial release with PyTorch-based implementation and Python interface
- **4.1.0**: Added custom word segmentation capabilities and bug fixes
- **4.2.0**: Major restructuring with dual implementation strategy (Neural and Legacy), improved training methods, and faster decoding algorithms

The current version supports automatic model downloading from Hugging Face Hub and exposes a unified Pipeline API.

Sources: [README.md:42-59](), [python/interface/README.md:42-59](), [python/interface/setup.py:12]()

## Basic Usage Example

```python
import torch
from ltp import LTP

# Initialize LTP with the small model
ltp = LTP("LTP/small")  

# Move model to GPU if available
if torch.cuda.is_available():
    ltp.to("cuda")

# Add custom words to the segmentation dictionary
ltp.add_word("汤姆去", freq=2)
ltp.add_words(["外套", "外衣"], freq=2)

# Process text through the pipeline
output = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner", "srl", "dep", "sdp"]
)

# Access results
print(output.cws)  # Word segmentation
print(output.pos)  # Part-of-speech tags
print(output.ner)  # Named entities
```

Sources: [README.md:84-111](), [python/interface/README.md:84-111]()

---

