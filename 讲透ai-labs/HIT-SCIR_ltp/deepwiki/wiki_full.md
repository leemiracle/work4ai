# Page: Overview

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

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/core/ltp_core/algorithms/get_entities.py](python/core/ltp_core/algorithms/get_entities.py)
- [python/core/setup.py](python/core/setup.py)
- [python/extension/Cargo.toml](python/extension/Cargo.toml)
- [python/extension/ltp_extension/perceptron/perceptron.pyi](python/extension/ltp_extension/perceptron/perceptron.pyi)
- [python/extension/src/lib.rs](python/extension/src/lib.rs)
- [python/extension/src/perceptron/alg.rs](python/extension/src/perceptron/alg.rs)
- [python/extension/src/utils/mod.rs](python/extension/src/utils/mod.rs)
- [python/extension/src/utils/parallelism.rs](python/extension/src/utils/parallelism.rs)
- [rust/ltp/Cargo.toml](rust/ltp/Cargo.toml)

</details>



This document details the major architectural components of the Language Technology Platform (LTP): the Rust core implementation, Python extensions, and the interface layer. It explains how these components are structured and how they interact to provide Chinese natural language processing capabilities. For information about the NLP pipeline flow, see [NLP Pipeline Flow](#2.2).

## Overview of Core Components

The Language Technology Platform (LTP) is built on a hybrid architecture that combines the performance benefits of Rust with the machine learning ecosystem of Python. The system consists of three main component groups:

```mermaid
graph TD
    subgraph "LTP Architecture"
        subgraph "Rust Core"
            RustLTP["ltp Crate"]
            Perceptron["Perceptron Models"]
            TaskDef["Task Definitions"]
        end
        
        subgraph "Python Extensions"
            LTPEXT["ltp_extension Package"]
            CFFI["Rust/Python Bridge"]
            Parallelism["Parallelism Utilities"]
        end
        
        subgraph "Python Core"
            LTPCORE["ltp_core Package"]
            Neural["Neural Models"]
            Training["Training Utilities"]
        end
        
        subgraph "Interface Layer"
            LTPMAIN["Main LTP Package"]
            Factory["LTP Factory"]
            Pipeline["Pipeline API"]
        end
        
        RustLTP --> Perceptron
        Perceptron --> TaskDef
        
        RustLTP --> CFFI
        CFFI --> LTPEXT
        Parallelism --> LTPEXT
        
        LTPEXT --> LTPMAIN
        LTPCORE --> LTPMAIN
        
        LTPMAIN --> Factory
        Factory --> Pipeline
    end
```

Sources: [rust/ltp/Cargo.toml:1-73](), [python/extension/Cargo.toml:1-40](), [python/core/setup.py:1-54](), [python/extension/src/lib.rs:1-90]()

## Rust Core Components

The Rust core provides a high-performance foundation for basic NLP tasks and is implemented in the `ltp` crate.

### Perceptron Framework

The Rust implementation is built around a perceptron-based machine learning framework optimized for performance. It supports:

- Multiple perceptron algorithm variants (Average Perceptron, PA, PA-I, PA-II)
- Feature extraction for NLP tasks
- Model serialization and deserialization

```mermaid
graph TD
    subgraph "Perceptron Framework"
        Algorithm["Algorithm
        (AP, Pa, PaI, PaII)"]
        Model["Model"]
        Trainer["Trainer"]
        Features["Features"]
        Hook["Hook"]
    end
    
    Algorithm --> Trainer
    Trainer --> Model
    Model --> Features
    Model --> Hook
    
    subgraph "Algorithm Implementations"
        AP["Average Perceptron"]
        PA["Passive Aggressive"]
        PAI["PA Type I"]
        PAII["PA Type II"]
    end
    
    Algorithm --> AP
    Algorithm --> PA
    Algorithm --> PAI
    Algorithm --> PAII
```

Sources: [python/extension/src/perceptron/alg.rs:1-63](), [python/extension/ltp_extension/perceptron/perceptron.pyi:1-63]()

### Task Definitions

The Rust core implements three primary NLP tasks using the perceptron framework:

1. **Chinese Word Segmentation (CWS)** - Segments Chinese text into words
2. **Part-of-Speech Tagging (POS)** - Assigns grammatical categories to words
3. **Named Entity Recognition (NER)** - Identifies named entities in text

Each task has its own model and trainer implementation with task-specific features and algorithms.

```mermaid
graph TD
    subgraph "Task Implementations"
        CWSModel["CWSModel"]
        POSModel["POSModel"]
        NERModel["NERModel"]
        
        CWSTrainer["CWSTrainer"]
        POSTrainer["POSTrainer"]
        NERTrainer["NERTrainer"]
    end
    
    CWSModel --> CWSTrainer
    POSModel --> POSTrainer
    NERModel --> NERTrainer
    
    subgraph "Features"
        CharType["Character Type"]
        CrossChar["Cross Character"]
        NearCharType["Near Character Type"]
    end
    
    CharType --> CWSModel
    CrossChar --> CWSModel
    NearCharType --> CWSModel
    
    CWSModel --> POSModel
    POSModel --> NERModel
```

Sources: [rust/ltp/Cargo.toml:61-66](), [python/extension/ltp_extension/perceptron/perceptron.pyi:13-147](), [python/extension/ltp_extension/perceptron/perceptron.pyi:296-391](), [python/extension/ltp_extension/perceptron/perceptron.pyi:199-294]()

### Parallelism Support

The Rust core includes optimized parallelism support using the Rayon crate, allowing efficient parallel processing of NLP tasks:

- Configurable parallelism via environment variables
- Safe concurrency patterns for NLP processing
- Automatic thread management for optimal performance

Sources: [rust/ltp/Cargo.toml:48-49](), [python/extension/src/utils/parallelism.rs:1-196]()

## Python Extensions

The Python extensions provide Python bindings to the Rust implementation, allowing Python applications to use the high-performance Rust components.

### C Foreign Function Interface (CFFI)

The CFFI layer uses PyO3 to expose Rust functionality to Python:

```mermaid
graph TD
    subgraph "Python/Rust Bridge"
        PyO3["PyO3"]
        PythonModule["Python Module"]
        RustFunctions["Rust Functions"]
        PyClasses["Python Classes"]
    end
    
    PyO3 --> PythonModule
    PythonModule --> RustFunctions
    PythonModule --> PyClasses
    
    subgraph "Exposed Functionality"
        Algorithm["Algorithm Class"]
        Models["Model Classes
        (CWS, POS, NER)"]
        Trainers["Trainer Classes"]
        Algorithms["NLP Algorithms"]
    end
    
    PyClasses --> Algorithm
    PyClasses --> Models
    PyClasses --> Trainers
    RustFunctions --> Algorithms
```

Sources: [python/extension/Cargo.toml:20-24](), [python/extension/src/lib.rs:47-90]()

### Python Bindings

The Python bindings in the `ltp_extension` package provide Python-friendly interfaces to the Rust implementations:

- Perceptron models (CWSModel, POSModel, NERModel)
- Trainers for each model type
- Algorithm implementations (Eisner, Viterbi decoding)
- Utilities for entity recognition and processing

Sources: [python/extension/src/lib.rs:8-21](), [python/extension/ltp_extension/perceptron/perceptron.pyi:165-194]()

## Python Core Components

The Python core provides neural network-based implementations of NLP tasks using PyTorch and other machine learning libraries.

### Neural Models

The neural models in the `ltp_core` package use transformer-based architectures for state-of-the-art NLP performance:

- Token classification for tasks like POS and NER
- Graph-based models for dependency parsing
- Semantic role labeling implementations

```mermaid
graph TD
    subgraph "Neural Implementation"
        CoreModule["ltp_core Module"]
        PyTorch["PyTorch"]
        Transformers["Transformers"]
        Lightning["PyTorch Lightning"]
    end
    
    CoreModule --> PyTorch
    CoreModule --> Transformers
    CoreModule --> Lightning
    
    subgraph "Model Components"
        TokenClassifier["Token Classifier"]
        GraphModels["Graph Models"]
        SemanticModels["Semantic Models"]
    end
    
    CoreModule --> TokenClassifier
    CoreModule --> GraphModels
    CoreModule --> SemanticModels
    
    subgraph "NLP Tasks"
        NCWS["Neural CWS"]
        NPOS["Neural POS"]
        NNER["Neural NER"]
        NSRL["Neural SRL"]
        NDEP["Neural DEP"]
        NSDP["Neural SDP"]
    end
    
    TokenClassifier --> NCWS
    TokenClassifier --> NPOS
    TokenClassifier --> NNER
    GraphModels --> NDEP
    GraphModels --> NSDP
    SemanticModels --> NSRL
```

Sources: [python/core/setup.py:19-36]()

### Algorithm Implementations

The Python core includes implementations of algorithms for specific NLP tasks, such as entity recognition:

Sources: [python/core/ltp_core/algorithms/get_entities.py:1-132]()

## Interface Layer

The interface layer provides a unified API for accessing both the Rust and Python implementations.

### LTP Factory

The LTP Factory is a key component that creates and configures the appropriate implementation (neural or legacy) based on user requirements:

```mermaid
graph TD
    subgraph "Interface Layer"
        LTPFactory["LTP Factory"]
        ModelLoader["Model Loader"]
        Configuration["Configuration"]
    end
    
    LTPFactory --> ModelLoader
    LTPFactory --> Configuration
    
    subgraph "Implementation Selection"
        NeuralPath["Neural Path"]
        LegacyPath["Legacy Path"]
    end
    
    LTPFactory --> NeuralPath
    LTPFactory --> LegacyPath
    
    subgraph "Core Implementations"
        PyCore["Python Core
        (Neural Models)"]
        RustCore["Rust Core via Extensions
        (Legacy Models)"]
    end
    
    NeuralPath --> PyCore
    LegacyPath --> RustCore
    
    subgraph "Pipeline API"
        Pipeline["Pipeline API"]
        Tasks["NLP Tasks"]
        DataFlow["Data Flow"]
    end
    
    PyCore --> Pipeline
    RustCore --> Pipeline
    Pipeline --> Tasks
    Pipeline --> DataFlow
```

Sources: [python/extension/ltp_extension/perceptron/perceptron.pyi:393-463]()

## Component Integration

The following diagram illustrates how the different components of LTP integrate to provide a complete NLP solution:

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
        CommandLine["Command Line"]
    end
    
    subgraph "LTP Main Package"
        Factory["LTP Factory"]
        Pipeline["Pipeline"]
    end
    
    subgraph "Implementation Layer"
        NeuralImpl["Neural Implementation
        (ltp_core)"]
        LegacyImpl["Legacy Implementation
        (ltp_extension)"]
    end
    
    subgraph "Core Functionality"
        RustCore["Rust Core (ltp)"]
        PyTorchModels["PyTorch Models"]
    end
    
    PythonAPI --> Factory
    CommandLine --> Factory
    
    Factory --> NeuralImpl
    Factory --> LegacyImpl
    
    NeuralImpl --> PyTorchModels
    LegacyImpl --> RustCore
    
    NeuralImpl --> Pipeline
    LegacyImpl --> Pipeline
```

Sources: [python/extension/Cargo.toml:27-30](), [python/core/setup.py:10-53]()

## Component Dependencies

The following table outlines the key dependencies of each core component:

| Component | Type | Key Dependencies | Purpose |
|-----------|------|-----------------|---------|
| ltp (Rust core) | Rust crate | rayon, serde, anyhow | Provides perceptron models and algorithms |
| ltp_extension | Python package with Rust backend | pyo3, ltp crate, rayon-cond | Python bindings to Rust implementation |
| ltp_core | Python package | torch, transformers, pytorch-lightning | Neural models and training utilities |
| ltp (Main package) | Python package | ltp_core, ltp_extension | User interface and pipeline integration |

Sources: [rust/ltp/Cargo.toml:34-59](), [python/extension/Cargo.toml:18-25](), [python/core/setup.py:19-36]()

This architecture allows LTP to provide both high-performance legacy models using Rust and state-of-the-art neural models using Python's machine learning ecosystem, with a unified interface layer that simplifies usage.

---

# Page: NLP Pipeline Flow

# NLP Pipeline Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/interface/README.md](python/interface/README.md)
- [python/interface/docs/quickstart.rst](python/interface/docs/quickstart.rst)
- [python/interface/examples/issues.py](python/interface/examples/issues.py)
- [python/interface/examples/simple.py](python/interface/examples/simple.py)
- [python/interface/ltp/generic.py](python/interface/ltp/generic.py)
- [python/interface/utils/upload_models.py](python/interface/utils/upload_models.py)
- [rust/ltp-cffi/src/model.rs](rust/ltp-cffi/src/model.rs)

</details>



This document describes the flow of text processing in the Language Technology Platform (LTP), detailing how inputs are processed through a sequence of Natural Language Processing (NLP) tasks. For information about the core components that make up the pipeline, see [Core Components](#2.1).

## 1. Overview of LTP Pipeline

The LTP pipeline is a systematic workflow that processes Chinese text through a series of NLP tasks. The pipeline is designed to be flexible, allowing users to specify which tasks to execute based on their requirements. LTP supports both a neural implementation (supporting all six NLP tasks) and a legacy implementation (supporting only the first three tasks).

```mermaid
flowchart LR
    Input["Raw Chinese Text Input"] --> Pipeline["LTP Pipeline"]
    
    subgraph Pipeline["LTP Pipeline Processing"]
        direction LR
        CWS["Chinese Word Segmentation (CWS)"] --> POS["Part-of-Speech Tagging (POS)"]
        POS --> NER["Named Entity Recognition (NER)"]
        NER --> SRL["Semantic Role Labeling (SRL)"]
        SRL --> DEP["Dependency Parsing (DEP)"]
        DEP --> SDP["Semantic Dependency Parsing (SDP)"]
        SDP --> SDPG["Semantic Dependency Parsing Graph (SDPG)"]
    end
    
    Pipeline --> Output["Structured Linguistic Analysis"]
    
    style CWS fill:white,stroke:black
    style POS fill:white,stroke:black
    style NER fill:white,stroke:black
    style SRL fill:white,stroke:black
    style DEP fill:white,stroke:black
    style SDP fill:white,stroke:black
    style SDPG fill:white,stroke:black
```

Sources: [README.md:102-108](), [python/interface/README.md:99-103]()

## 2. Pipeline Architecture

The LTP pipeline allows users to process Chinese text through any combination of supported NLP tasks. Two implementation types are available: 

1. **Neural implementation**: Built with PyTorch, supports all six tasks with higher accuracy
2. **Legacy implementation**: Built with Rust, supports only CWS, POS, and NER but offers significantly faster processing speed

### 2.1 Pipeline Task Dependencies

```mermaid
graph TD
    subgraph "Task Dependencies"
        Raw["Raw Text"] --> |Input for| CWS["CWS (Segmentation)"]
        CWS --> |Input for| POS["POS (Part-of-Speech)"]
        POS --> |Input for| NER["NER (Named Entity)"]
        POS --> |Input for| SRL["SRL (Semantic Role)"]
        POS --> |Input for| DEP["DEP (Dependency)"]
        DEP --> |Input for| SDP["SDP (Semantic Dependency)"]
        DEP --> |Input for| SDPG["SDPG (Semantic Dependency Graph)"]
    end
    
    classDef supported fill:white,stroke:black;
    class CWS,POS,NER,SRL,DEP,SDP,SDPG supported;
```

Sources: [README.md:102-108](), [python/interface/examples/simple.py:47-51]()

### 2.2 Pipeline Implementation in Code

In the LTP system, the pipeline processing is handled by the `pipeline` method of the `LTP` class. This method orchestrates the flow of data through the specified NLP tasks.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LTP as "LTP Class"
    participant Pipeline as "Pipeline Processor"
    participant Tasks as "NLP Task Modules"
    participant Output as "LTPOutput"
    
    User->>LTP: pipeline(text, tasks=["cws", "pos", "ner", "srl", "dep", "sdp"])
    LTP->>Pipeline: Process text through specified tasks
    
    loop For each task
        Pipeline->>Tasks: Execute task
        Tasks-->>Pipeline: Return task results
        Pipeline->>Pipeline: Store results
    end
    
    Pipeline->>Output: Construct LTPOutput object
    Output-->>LTP: Return structured results
    LTP-->>User: Return output
```

Sources: [python/interface/examples/simple.py:47-57](), [python/interface/generic.py:72-80]()

## 3. Input and Output Structures

### 3.1 Input Formats

The LTP pipeline accepts inputs in two formats:

1. **Raw text**: Strings or lists of strings containing unsegmented Chinese text
2. **Pre-segmented text**: Lists of word lists when the segmentation has already been performed

Example usage:

```
# Raw text input
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner", "srl", "dep", "sdp"])

# Pre-segmented text input
result = ltp.pipeline([["他", "叫", "汤姆", "去", "拿", "外衣", "。"]], tasks=["pos", "ner", "srl", "dep", "sdp"])
```

Sources: [python/interface/examples/simple.py:47-69]()

### 3.2 Output Structures

The LTP pipeline returns a specialized `LTPOutput` data structure, which inherits from `ModelOutput` and behaves like both a dictionary and an object with properties:

```mermaid
classDiagram
    ModelOutput <|-- LTPOutput
    
    class ModelOutput {
        +OrderedDict data
        +to_tuple()
        +__getitem__(k)
    }
    
    class LTPOutput {
        +cws: List[List[str]]
        +pos: List[List[str]]
        +ner: List[List[str]]
        +srl: List[List[str]]
        +dep: List[List[str]]
        +sdp: List[List[str]]
        +sdpg: List[List[str]]
    }
```

Results can be accessed through attribute notation or dictionary indexing:

```
print(output.cws)  # Attribute notation
print(output["cws"])  # Dictionary notation
print(output[0])  # Index notation (first task)
```

Sources: [python/interface/generic.py:9-80](), [README.md:104-106]()

## 4. Pipeline Implementations

LTP offers two distinct implementations of the NLP pipeline, each with different characteristics:

### 4.1 Neural Pipeline

The neural pipeline is implemented using PyTorch and supports all six NLP tasks. It offers higher accuracy but is slower than the legacy implementation.

```mermaid
flowchart TD
    subgraph "Neural Implementation Pipeline"
        direction LR
        Text["Input Text"] --> Tokenize["Tokenize Text"]
        Tokenize --> BertModel["Bert Encoder"]
        BertModel --> CWS_N["CWS Task"]
        BertModel --> POS_N["POS Task"]
        BertModel --> NER_N["NER Task"]
        BertModel --> SRL_N["SRL Task"]
        BertModel --> DEP_N["DEP Task"]
        BertModel --> SDP_N["SDP/SDPG Task"]
    end
```

Example usage:
```
ltp = LTP("LTP/small")  # Load the small neural model
if torch.cuda.is_available():
    ltp = ltp.to("cuda")  # Move model to GPU
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner", "srl", "dep", "sdp"])
```

Sources: [README.md:89-107](), [python/interface/examples/simple.py:39-57]()

### 4.2 Legacy Pipeline

The legacy pipeline is implemented in Rust and uses perceptron models. It only supports the first three NLP tasks (CWS, POS, NER) but offers significantly faster processing speeds, especially with multi-threading.

```mermaid
flowchart TD
    subgraph "Legacy Implementation Pipeline"
        direction LR
        Text["Input Text"] --> CWS_L["CWS Model (Perceptron)"]
        CWS_L --> POS_L["POS Model (Perceptron)"]
        POS_L --> NER_L["NER Model (Perceptron)"]
    end
```

Example usage:
```
ltp = LTP("LTP/legacy")  # Load the legacy model
cws, pos, ner = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"]).to_tuple()
```

Sources: [README.md:105-110](), [python/interface/examples/simple.py:27-36](), [rust/ltp-cffi/src/model.rs:148-178]()

## 5. Task Interdependencies

Each task in the LTP pipeline has specific dependencies on previous tasks:

```mermaid
graph TD
    subgraph "Task Data Dependencies"
        direction LR
        Raw["Raw Text"] --> CWS
        CWS["CWS (Word Lists)"] --> POS
        POS["POS (Part-of-Speech Tags)"] --> NER
        POS --> SRL
        POS --> DEP
        DEP["DEP (Dependency Structure)"] --> SDP
        DEP --> SDPG
    end
```

### 5.1 Specific Dependencies

| Task | Dependencies | Description |
|------|--------------|-------------|
| CWS | None | Takes raw text as input |
| POS | CWS | Requires word lists from segmentation |
| NER | CWS, POS | Requires both words and their POS tags |
| SRL | CWS, POS | Builds on word and POS information |
| DEP | CWS, POS | Uses word and POS information for parsing |
| SDP | CWS, POS, DEP | Requires dependency structure as foundation |
| SDPG | CWS, POS, DEP | Graph version of semantic dependency parsing |

Sources: [python/interface/README.md:95-109](), [rust/ltp-cffi/src/model.rs:148-508]()

## 6. Performance Considerations

The choice between neural and legacy implementations involves a trade-off between accuracy and speed:

| Implementation | Tasks Supported | Speed | Accuracy | Multi-threading |
|----------------|----------------|-------|----------|----------------|
| Neural | All 6 tasks | 39-53 sent/s | Higher | Yes (GPU) |
| Legacy | CWS, POS, NER | 21,581 sent/s | Slightly lower | Yes (16 threads) |

### 6.1 Model Size Options

For neural models, different sizes offer various speed/accuracy trade-offs:

| Model | Speed | Accuracy Balance |
|-------|-------|------------------|
| Base | Slowest | Highest accuracy |
| Small | Medium | Good balance |
| Tiny | Fastest | Lower accuracy |

Sources: [README.md:148-158]()

## 7. Pipeline Customization

Users can customize the LTP pipeline in several ways:

### 7.1 Task Selection

The pipeline can be configured to run only specific tasks:

```
# Only run word segmentation
result = ltp.pipeline(text, tasks=["cws"])

# Run segmentation and POS tagging
result = ltp.pipeline(text, tasks=["cws", "pos"])

# Run all tasks
result = ltp.pipeline(text, tasks=["cws", "pos", "ner", "srl", "dep", "sdp", "sdpg"])
```

### 7.2 Custom Dictionary

LTP supports custom dictionaries for better handling of domain-specific terms:

```
# Add a single word
ltp.add_word("汤姆去", freq=2)

# Add multiple words
ltp.add_words(["外套", "外衣"], freq=2)
```

Sources: [README.md:98-101](), [python/interface/examples/simple.py:45-46]()

## 8. Error Handling and Edge Cases

When using the LTP pipeline, it's important to be aware of certain constraints and error cases:

1. Task dependencies must be respected (e.g., NER requires POS results)
2. Legacy implementation only supports CWS, POS, and NER tasks
3. Custom words may not be fully effective with the neural implementation due to the BERT tokenizer

Example of dependency error:
```
# This will fail because NER depends on POS results
ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "ner"])  # Error - missing POS
```

Sources: [python/interface/README.md:107-108](), [python/interface/examples/issues.py:28-35]()

---

# Page: Rust Implementation

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/extension/README.md](python/extension/README.md)
- [rust/ltp/README.md](rust/ltp/README.md)
- [rust/ltp/src/perceptron/definition/mod.rs](rust/ltp/src/perceptron/definition/mod.rs)
- [rust/ltp/src/perceptron/feature.rs](rust/ltp/src/perceptron/feature.rs)
- [rust/ltp/src/perceptron/model.rs](rust/ltp/src/perceptron/model.rs)
- [rust/ltp/src/perceptron/trainer.rs](rust/ltp/src/perceptron/trainer.rs)

</details>



The Rust implementation of the Language Technology Platform (LTP) provides high-performance natural language processing capabilities for Chinese text through traditional machine learning approaches. This page documents the architecture, components, and algorithms of the Rust-based implementation, which focuses on core NLP tasks including Chinese Word Segmentation (CWS), Part-of-Speech Tagging (POS), and Named Entity Recognition (NER). For information about the neural implementation that handles additional tasks, see [Python Implementation](#4).

## 1. Overview and Purpose

The Rust implementation serves as the "legacy" component of LTP, employing traditional machine learning approaches that offer exceptional performance characteristics. This implementation prioritizes:

1. **Speed and efficiency** - Processing text at rates many times faster than comparable tools
2. **Low resource consumption** - Operating with minimal memory requirements
3. **High precision** - Achieving competitive accuracy despite using simpler algorithms than neural approaches

The Rust codebase powers the legacy mode of LTP, which is exposed to Python through the LTP Extension package. While the neural implementation (in Python) supports all six NLP tasks, the Rust implementation focuses on the three most foundational tasks in the pipeline.

```mermaid
graph TD
    subgraph "LTP System Scope"
        subgraph "Rust Implementation"
            RustCore["Perceptron Models"]
            CWS["Chinese Word Segmentation"]
            POS["Part-of-Speech Tagging"]
            NER["Named Entity Recognition"]
            AP["Average Perceptron (AP)"]
            PA["Passive-Aggressive (PA)"]
        end
        
        subgraph "Python Interfaces"
            PyExtension["LTP Extension"]
            PyInterface["Python API"]
        end
        
        subgraph "Out of Scope - Neural Implementation"
            SRL["Semantic Role Labeling"]
            DEP["Dependency Parsing"]
            SDP["Semantic Dependency Parsing"]
        end
    end
    
    RustCore --> CWS
    RustCore --> POS
    RustCore --> NER
    AP --> RustCore
    PA --> RustCore
    CWS --> POS --> NER
    
    RustCore --> PyExtension --> PyInterface
```

Sources: [rust/ltp/README.md:10-18](), [python/extension/README.md:6-14]()

## 2. Core Architecture

The Rust implementation is built around the `Perceptron` model, a machine learning algorithm suitable for classification tasks in NLP. The core architecture consists of several key components that work together to provide the NLP functionality.

```mermaid
classDiagram
    class Perceptron {
        +Definition definition
        +Feature features
        +ParamStorage parameters
        +decode()
        +predict()
        +evaluate()
    }
    
    class Definition {
        <<interface>>
        +label_num()
        +parse_features()
        +to_labels()
        +predict()
        +evaluate()
    }
    
    class Feature {
        <<interface>>
        +get_with_key()
        +get_vector_str()
        +get_vector_string()
    }
    
    class ParamStorage {
        <<interface>>
        +len()
        +push()
        +clone()
    }
    
    class CWSDefinition {
        +parse_features_with_buffer()
        +predict_with_buffer()
    }
    
    class POSDefinition {
        +parse_features_with_buffer()
        +predict_with_buffer()
    }
    
    class NERDefinition {
        +parse_features_with_buffer()
        +predict_with_buffer()
    }
    
    Perceptron --> "1" Definition
    Perceptron --> "1" Feature
    Perceptron --> "1" ParamStorage
    
    Definition <|.. CWSDefinition
    Definition <|.. POSDefinition
    Definition <|.. NERDefinition
```

Sources: [rust/ltp/src/perceptron/model.rs:38-68](), [rust/ltp/src/perceptron/definition/mod.rs:34-101]()

### 2.1 Key Components

The `Perceptron` model consists of three primary components:

1. **Definition** - Defines the specific NLP task (CWS, POS, or NER) with its label set, feature extraction logic, and task-specific prediction code
2. **Feature** - Manages feature representation and indexing for efficient model lookup
3. **ParamStorage** - Stores the parameters (weights) learned during training

Each component is implemented as a trait (Rust's version of interfaces), allowing for different implementations and optimizations.

Sources: [rust/ltp/src/perceptron/model.rs:38-86](), [rust/ltp/src/perceptron/definition/mod.rs:34-101]()

### 2.2 Perceptron Model

The heart of the implementation is the `Perceptron` struct, which provides the infrastructure for both training and inference. The model follows a trait-based design for flexibility and extensibility:

```mermaid
graph TD
    subgraph "Core Model Components"
        Perceptron["Perceptron&lt;Define, Feature, ParamStorage, Param&gt;"]
        Definition["Definition Trait"]
        Feature["Feature Trait"]
        ParamStorage["ParamStorage Trait"]
    end
    
    subgraph "Definition Implementations"
        CWSDef["CWSDefinition"]
        POSDef["POSDefinition"]
        NERDef["NERDefinition"]
    end
    
    subgraph "Feature Implementations"
        HashMap["HashMap&lt;String, usize&gt;"]
    end
    
    subgraph "Parameter Storage"
        Vec["Vec&lt;f64&gt;"]
    end
    
    Perceptron --> Definition
    Perceptron --> Feature
    Perceptron --> ParamStorage
    
    Definition --> CWSDef
    Definition --> POSDef
    Definition --> NERDef
    
    Feature --> HashMap
    ParamStorage --> Vec
```

The model implements several decoding methods:
- `simple_decode` - Assigns the highest-scoring label to each token independently
- `viterbi_decode` - Uses the Viterbi algorithm to find the optimal sequence of labels, considering transitions between labels

Sources: [rust/ltp/src/perceptron/model.rs:88-211](), [rust/ltp/src/perceptron/model.rs:212-235]()

## 3. NLP Tasks

The Rust implementation supports three fundamental NLP tasks through specialized definition implementations:

### 3.1 Chinese Word Segmentation (CWS)

Chinese Word Segmentation splits a continuous string of Chinese characters into meaningful words. The implementation uses a character-based approach with BMES tagging (Beginning, Middle, End, Single):

- **B**: Beginning character of a multi-character word
- **M**: Middle character of a multi-character word
- **E**: Ending character of a multi-character word
- **S**: Single-character word

Example flow:
```
Input: "他叫汤姆去拿外衣。"
Internal tagging: "S-B-E-B-E-B-E-S"
Output: ["他", "汤姆", "去", "拿", "外衣", "。"]
```

The CWS implementation includes support for user-defined dictionaries to improve segmentation accuracy for domain-specific terminology.

Sources: [rust/ltp/src/perceptron/model.rs:264-304](), [rust/ltp/README.md:36-40]()

### 3.2 Part-of-Speech Tagging (POS)

POS tagging assigns grammatical categories (noun, verb, adjective, etc.) to each word in a segmented text. The Rust implementation receives segmented words from the CWS step and assigns POS tags based on contextual features.

Example flow:
```
Input: ["他", "叫", "汤姆", "去", "拿", "外衣", "。"]
Output: ["r", "v", "nh", "v", "v", "n", "wp"]
```

Sources: [rust/ltp/src/perceptron/model.rs:238-248](), [rust/ltp/README.md:41-42]()

### 3.3 Named Entity Recognition (NER)

NER identifies and classifies named entities in text, such as people, organizations, and locations. The Rust implementation processes both the segmented words and their POS tags to identify named entities.

Example flow:
```
Input: (["他", "叫", "汤姆", "去", "拿", "外衣", "。"], ["r", "v", "nh", "v", "v", "n", "wp"])
Output: ["O", "O", "S-Nh", "O", "O", "O", "O"]
```

Sources: [rust/ltp/src/perceptron/model.rs:250-260](), [rust/ltp/README.md:43]()

## 4. Learning Algorithms

The Rust implementation supports two main learning algorithms:

### 4.1 Average Perceptron (AP)

The Average Perceptron algorithm is an extension of the standard perceptron that averages weights over training iterations to improve generalization. The implementation includes both single-threaded and multi-threaded variants:

- **Single-threaded AP**: Updates model parameters sequentially for each training example
- **Multi-threaded AP**: Distributes training across multiple threads and averages parameters periodically

The multi-threaded implementation can significantly improve training speed on multi-core systems.

```mermaid
graph TD
    subgraph "AP Training Process"
        Input["Training Examples"]
        Decode["Decode Current Examples"]
        Compare["Compare Predictions with Gold"]
        Update["Update Parameters"]
        Average["Average Parameters"]
        Output["Trained Model"]
    end
    
    Input --> Decode
    Decode --> Compare
    Compare -->|"Errors Found"| Update
    Compare -->|"No Errors"| NextExample
    Update --> NextExample
    NextExample -->|"More Examples"| Decode
    NextExample -->|"Epoch Complete"| Average
    Average -->|"More Epochs"| Input
    Average -->|"Training Complete"| Output
```

Sources: [rust/ltp/src/perceptron/model.rs:458-516](), [rust/ltp/src/perceptron/trainer.rs:410-518]()

### 4.2 Passive-Aggressive (PA)

The Passive-Aggressive algorithm is a margin-based online learning method that makes more aggressive updates when predictions are far from the correct answer. The implementation supports three variants:

- **PA**: Standard Passive-Aggressive algorithm
- **PA-I**: PA with a maximum update step size (C parameter)
- **PA-II**: PA with a softmax update rule using the C parameter

```mermaid
graph TD
    subgraph "PA Training Process"
        Input["Training Examples"]
        Decode["Decode Current Examples"]
        Compare["Compare Predictions with Gold"]
        ComputeLoss["Compute Loss and Margin"]
        UpdateStep["Calculate Update Step Size"]
        UpdatePA["PA: Basic Update"]
        UpdatePA1["PA-I: Capped Update"]
        UpdatePA2["PA-II: Softmax Update"]
        Update["Apply Update to Parameters"]
        Average["Average Parameters"]
        Output["Trained Model"]
    end
    
    Input --> Decode
    Decode --> Compare
    Compare -->|"Errors Found"| ComputeLoss
    Compare -->|"No Errors"| NextExample
    ComputeLoss --> UpdateStep
    UpdateStep -->|"PA Mode"| UpdatePA
    UpdateStep -->|"PA-I Mode"| UpdatePA1
    UpdateStep -->|"PA-II Mode"| UpdatePA2
    UpdatePA --> Update
    UpdatePA1 --> Update
    UpdatePA2 --> Update
    Update --> NextExample
    NextExample -->|"More Examples"| Decode
    NextExample -->|"Epoch Complete"| Average
    Average -->|"More Epochs"| Input
    Average -->|"Training Complete"| Output
```

Sources: [rust/ltp/src/perceptron/model.rs:21-405](), [rust/ltp/src/perceptron/trainer.rs:341-407]()

## 5. Performance Characteristics

The Rust implementation offers significant performance advantages over comparable NLP tools and even the previous C++ implementation (LTP 3.0):

### 5.1 Speed Benchmarks

The implementation is designed for high performance, with benchmarks showing throughput many times faster than other popular Chinese NLP tools:

| Task | Threads | Speed (KB/s) | Relative Speed (vs. LTP 3) |
|------|---------|-------------:|---------------------------:|
| CWS  | 1       | 1,603.63     | 3.55x                      |
| CWS  | 8       | 6,803.88     | 15.08x                     |
| CWS  | 16      | 7,745.16     | 17.17x                     |
| Pipeline (CWS+POS+NER) | 1 | 508.74 | 3.32x                |
| Pipeline (CWS+POS+NER) | 8 | 2,267.48 | 14.81x             |
| Pipeline (CWS+POS+NER) | 16 | 2,452.34 | 16.02x            |

### 5.2 Accuracy Comparison

Despite its speed advantages, the Rust implementation maintains competitive accuracy compared to the original LTP 3.0 C++ implementation:

| Task | LTP 3.0 (C++) | AP(1) | AP(8) | PA | PA-I(0.5) | PA-II(0.5) |
|------|--------------|-------|-------|-----|-----------|------------|
| CWS  | 97.83        | 97.93 | 97.67 | 97.90 | 97.90   | 97.93      |
| POS  | 98.35        | 98.41 | 98.30 | 98.39 | 98.39   | 98.38      |
| NER  | 94.17        | 94.28 | 93.42 | 94.02 | 94.06   | 93.95      |

The AP(1) (single-threaded Average Perceptron) algorithm generally achieves the highest accuracy, while multi-threaded versions offer better speed with a small trade-off in accuracy.

Sources: [rust/ltp/README.md:67-102](), [python/extension/README.md:65-97]()

## 6. Model Compression

The Rust implementation includes model compression capabilities to reduce the memory footprint while maintaining accuracy. Compression works by:

1. Removing features with weights below a threshold
2. Selecting only the most important features based on a compression ratio

```mermaid
graph TD
    subgraph "Model Compression Process"
        Original["Original Model"]
        Score["Score Features by Weight"]
        Filter["Filter Features Below Threshold"]
        Heap["Build Heap of Remaining Features"]
        Select["Select Top Features Based on Ratio"]
        NewModel["Compressed Model"]
    end
    
    Original --> Score
    Score --> Filter
    Filter --> Heap
    Heap --> Select
    Select --> NewModel
```

The compression process can significantly reduce model size while maintaining most of the accuracy, making the models more suitable for deployment in constrained environments.

Sources: [rust/ltp/src/perceptron/model.rs:550-633](), [rust/ltp/src/perceptron/trainer.rs:266-276]()

## 7. Integration with Python

The Rust implementation is exposed to Python through the `ltp-extension` package, which provides Python bindings for the Rust code. This allows Python applications to leverage the high-performance Rust implementation while using the familiar Python interface.

```mermaid
graph LR
    subgraph "Python Layer"
        PyInterface["ltp Python Package"]
        PyExtension["ltp-extension Package"]
    end
    
    subgraph "Rust Layer"
        RustCFFI["rust/ltp-cffi"]
        RustCore["rust/ltp"]
    end
    
    PyInterface --> PyExtension
    PyExtension --> RustCFFI
    RustCFFI --> RustCore
```

The Python bindings allow seamless integration with the rest of the LTP system, enabling users to choose between the legacy (Rust) implementation and the neural (Python) implementation based on their specific requirements.

For more details on how the Python interface works with the Rust implementation, see [Python Implementation](#4) and [Extension Package](#4.2).

Sources: [python/extension/README.md:6-14]()

## 8. Usage Example

Here's a simple example of using the Rust implementation directly:

```rust
use std::fs::File;
use apache_avro::Codec;
use itertools::multizip;
use ltp::{CWSModel, POSModel, NERModel, ModelSerde, Format};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Load models
    let file = File::open("data/legacy-models/cws_model.bin")?;
    let cws: CWSModel = ModelSerde::load(file, Format::AVRO(Codec::Deflate))?;
    let file = File::open("data/legacy-models/pos_model.bin")?;
    let pos: POSModel = ModelSerde::load(file, Format::AVRO(Codec::Deflate))?;
    let file = File::open("data/legacy-models/ner_model.bin")?;
    let ner: NERModel = ModelSerde::load(file, Format::AVRO(Codec::Deflate))?;

    // Process text through the pipeline
    let words = cws.predict("他叫汤姆去拿外衣。");
    let pos = pos.predict(&words);
    let ner = ner.predict((&words, &pos));

    // Output results
    for (w, p, n) in multizip((words, pos, ner)) {
        println!("{}/{}/{}", w, p, n);
    }

    Ok(())
}
```

Sources: [rust/ltp/README.md:20-46]()

## 9. Current Limitations and Future Work

The Rust implementation has some current limitations and areas for future development:

1. **Special token handling** - The CWS implementation currently lacks special handling for numbers, English words, URLs, and email addresses
2. **Custom dictionary support** - While CWS supports custom dictionaries, POS tagging does not yet have this capability
3. **Model quantization** - Future work may include quantizing model parameters to further reduce memory usage
4. **Online learning** - The capability to update models with new examples during inference is planned
5. **Incremental learning** - Support for incrementally training models with new data without starting from scratch

Sources: [rust/ltp/README.md:48-65](), [python/extension/README.md:24-41]()

---

# Page: Perceptron Models

# Perceptron Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/ltp/src/perceptron/definition/mod.rs](rust/ltp/src/perceptron/definition/mod.rs)
- [rust/ltp/src/perceptron/feature.rs](rust/ltp/src/perceptron/feature.rs)
- [rust/ltp/src/perceptron/model.rs](rust/ltp/src/perceptron/model.rs)
- [rust/ltp/src/perceptron/trainer.rs](rust/ltp/src/perceptron/trainer.rs)

</details>



## Purpose and Scope

This document details the implementation of perceptron models in the Language Technology Platform (LTP). Perceptron models serve as the core machine learning algorithms for the legacy (Rust-based) implementation of LTP, providing efficient and accurate natural language processing capabilities for Chinese Word Segmentation (CWS), Part-of-Speech Tagging (POS), and Named Entity Recognition (NER) tasks. For information about neural network implementations, see [Python Implementation](#4).

The perceptron models in LTP are designed to be:
- Generic and extensible across different NLP tasks
- Efficient with minimal memory footprint
- Capable of training with different learning algorithms
- Compressible for deployment in resource-constrained environments

## Architecture Overview

The perceptron implementation follows a modular design pattern with clearly separated components for features, parameters, and task definitions.

```mermaid
graph TD
    subgraph "Perceptron Implementation"
        PM["Perceptron Model"] --> |Uses| FP["Features & Parameters"]
        PM --> |Implements| AI["Algorithms & Inference"]
        PM --> |Configures| TD["Task Definitions"]
    end
    
    subgraph "Task Definitions"
        TD --> CWS["CWSDefinition"]
        TD --> POS["POSDefinition"]
        TD --> NER["NERDefinition"]
    end
    
    subgraph "Algorithms & Inference"
        AI --> AP["Averaged Perceptron"]
        AI --> PA["Passive-Aggressive"]
        AI --> DP["Decoding & Prediction"]
    end
    
    subgraph "Features & Parameters"
        FP --> FE["Feature Extraction"]
        FP --> PS["Parameter Storage"]
        FP --> FC["Feature Compression"]
    end
    
    subgraph "External API"
        CP["C Foreign Function Interface"] --> PM
        PY["Python Bindings"] --> CP
    end
```

Sources: [rust/ltp/src/perceptron/model.rs:37-86](), [rust/ltp/src/perceptron/definition/mod.rs:34-101]()

## Core Implementation

### The Perceptron Struct

The central component is the `Perceptron` struct, implemented as a generic type with parameters for task definition, feature representation, parameter storage, and parameter type:

```mermaid
classDiagram
    class Perceptron~Define, Feature, ParamStorage, Param~ {
        +Define definition
        +Feature features
        +ParamStorage parameters
        +decode(features)
        +evaluate(inputs, labels)
        +predict(sentence)
        +score_base(features, label)
        +ap_train_iter()
        +pa_train_iter()
        +average()
        +compress()
    }
    
    class PaMode~Param~ {
        <<enumeration>>
        Pa
        PaI(Param)
        PaII(Param)
    }
    
    class TraitFeature {
        <<interface>>
        +get_with_key(key)
        +get_vector_str(key)
        +get_vector_string(key)
    }
    
    class TraitParameter {
        <<interface>>
    }
    
    class TraitParameterStorage {
        <<interface>>
    }
    
    class Definition {
        <<interface>>
        +use_viterbi()
        +labels()
        +label_num()
        +label_to(label)
        +to_label(index)
        +parse_features(raw)
        +predict(raw, fragments, preds)
        +evaluate(predicts, labels)
    }
    
    Perceptron -- TraitFeature : requires
    Perceptron -- TraitParameter : requires
    Perceptron -- TraitParameterStorage : requires
    Perceptron -- Definition : requires
    Perceptron -- PaMode : uses for training
```

Sources: [rust/ltp/src/perceptron/model.rs:37-105](), [rust/ltp/src/perceptron/definition/mod.rs:34-101]()

The `Perceptron` struct is designed with the following components:
- `definition`: Defines the specific NLP task (CWS, POS, NER)
- `features`: Manages feature extraction and lookup
- `parameters`: Stores model weights
- `__phantom`: Placeholder for the parameter type

Sources: [rust/ltp/src/perceptron/model.rs:38-50]()

### Key Traits for Extensibility

The perceptron implementation relies on several traits to enable extensibility:

1. **Definition**: Defines the NLP task semantics, feature extraction, and evaluation
   ```rust
   pub trait Definition: Default + Debug + Clone {
       type Fragment: ?Sized + for<'any> GenericItem<'any>;
       type Prediction: ?Sized + for<'any> GenericItem<'any>;
       type RawFeature: ?Sized + for<'any> GenericItem<'any>;
       
       fn use_viterbi(&self) -> bool;
       fn labels(&self) -> Vec<String>;
       fn label_num(&self) -> usize;
       fn to_label(&self, index: usize) -> &str;
       fn label_to(&self, label: &str) -> usize;
       fn parse_features(&self, raw: &<Self::RawFeature as GenericItem>::Item) -> Result<...>;
       fn predict(&self, raw: &<Self::RawFeature as GenericItem>::Item, fragments: &<Self::Fragment as GenericItem>::Item, preds: &[usize]) -> <Self::Prediction as GenericItem>::Item;
       fn evaluate(&self, predicts: &[usize], labels: &[usize]) -> (usize, usize, usize);
   }
   ```

2. **TraitFeature**: Handles feature extraction and mapping
   ```rust
   pub trait TraitFeature {
       fn get_with_key(&self, key: &str) -> Option<usize>;
       fn get_vector_str(&self, key: &[&str]) -> Vec<usize>;
       fn get_vector_string(&self, key: &[String]) -> Vec<usize>;
   }
   ```

3. **TraitFeaturesTrainUtils**: Manages feature manipulation during training
   ```rust
   pub trait TraitFeaturesTrainUtils: Clone {
       fn feature_num(&self) -> usize;
       fn insert_feature(&mut self, key: String, value: usize);
       fn remove_feature(&mut self, key: &str) -> Option<usize>;
       fn put_feature(&mut self, key: String, value: usize);
       fn del_feature(&mut self, key: &str) -> Option<usize>;
   }
   ```

4. **TraitParameter**: Generic numeric type for model parameters
5. **TraitParameterStorage**: Interface for parameter storage and manipulation

Sources: [rust/ltp/src/perceptron/definition/mod.rs:34-101](), [rust/ltp/src/perceptron/feature.rs:4-49]()

## Algorithms

### Inference Algorithms

The perceptron model supports two decoding algorithms for inference:

1. **Simple Decoding**: Used for independent label predictions
   - For each position, predicts the label with the highest score
   - Does not consider transitions between labels

2. **Viterbi Decoding**: Used for sequence labeling tasks
   - Considers label transitions in determining the optimal sequence
   - More appropriate for tasks like CWS where labels are interdependent

```mermaid
flowchart TD
    start["Input Features"] --> decode["decode()"]
    decode --> isViterbi{"definition.use_viterbi()?"}
    isViterbi -->|"Yes"| viterbiDecode["viterbi_decode()"]
    isViterbi -->|"No"| simpleDecode["simple_decode()"]
    
    subgraph "simple_decode()"
        simpleDecode --> sloop["For each position"]
        sloop --> scomp["Compute score for each label"]
        scomp --> smax["Select label with max score"]
        smax --> sresult["Return predicted labels"]
    end
    
    subgraph "viterbi_decode()"
        viterbiDecode --> vfirst["Initialize first position scores"]
        vfirst --> vloop["For each position"]
        vloop --> vtrans["Consider transition scores"]
        vtrans --> vcomp["Compute combined scores"]
        vcomp --> vmax["Select max score path"]
        vmax --> vbacktrace["Backtrace to get sequence"]
        vbacktrace --> vresult["Return predicted sequence"]
    end
    
    vresult --> result["Predicted Labels"]
    sresult --> result
```

Sources: [rust/ltp/src/perceptron/model.rs:176-201]()

### Training Algorithms

The model supports two main training algorithms:

1. **Averaged Perceptron (AP)**: 
   - Traditional perceptron with parameter averaging
   - Updates parameters when a prediction error occurs
   - Maintains a running average of parameters to improve generalization
   - Supports parallel training with multiple threads

2. **Passive-Aggressive (PA)**:
   - Has three variants: PA, PA-I, and PA-II
   - Ensures the model satisfies a margin constraint after each update
   - PA-I and PA-II add regularization parameters to control update magnitude
   - Generally more aggressive in updating parameters than AP

```mermaid
flowchart TD
    start["Training Data"] --> algo{"Algorithm Selection"}
    
    algo -->|"AP (Single Thread)"| ap["ap_train_iter()"]
    algo -->|"AP (Multiple Threads)"| apParallel["ap_train_parallel_iter()"]
    algo -->|"PA Variants"| pa["pa_train_iter()"]
    
    subgraph "Training Loop"
        titer["Iterate through examples"]
        titer --> pred["Predict using current model"]
        pred --> error{"Prediction error?"}
        error -->|"No"| next["Next example"]
        error -->|"Yes"| update["Update parameters"]
        update --> next
        next --> average["Average parameters"]
    end
    
    ap --> titer
    apParallel --> titer
    pa --> titer
    
    average --> eval["Evaluate model"]
    eval --> final["Final model"]
```

Sources: [rust/ltp/src/perceptron/model.rs:433-546](), [rust/ltp/src/perceptron/trainer.rs:279-518]()

### Model Compression

The perceptron implementation includes a model compression mechanism to reduce model size:

1. Calculates the "importance" of each feature based on its parameter values
2. Removes features below a certain threshold
3. If needed, removes additional features to reach a target compression ratio
4. Reconstructs a new model with fewer features while preserving the most important ones

This compression is crucial for deploying models in resource-constrained environments while maintaining reasonable accuracy.

Sources: [rust/ltp/src/perceptron/model.rs:550-633]()

## Task-Specific Implementations

The perceptron model is specialized for three main NLP tasks through task-specific `Definition` implementations:

### Chinese Word Segmentation (CWS)

- Uses a 4-tag labeling scheme (B/M/E/S) to identify word boundaries
- Special features for handling Chinese characters and their contexts
- Custom evaluation based on word-level F1 score
- Supports adding special rules for certain words

```mermaid
graph LR
    subgraph "CWS Processing Flow"
        input["Chinese Text"] --> features["Feature Extraction"]
        features --> decode["Viterbi Decoding"]
        decode --> tags["BMES Tags"]
        tags --> words["Words Segmentation"]
        words --> output["Segmented Text"]
    end
    
    subgraph "Tag Meanings"
        B["B: Beginning of word"]
        M["M: Middle of word"]
        E["E: End of word"]
        S["S: Single-character word"]
    end
```

Sources: [rust/ltp/src/perceptron/model.rs:264-334]()

### Part-of-Speech Tagging (POS)

- Takes segmented words as input
- Predicts part-of-speech tags for each word
- Features include word forms, surrounding words, and character-level information
- Simpler task definition as labels are more independent

Sources: [rust/ltp/src/perceptron/model.rs:238-248]()

### Named Entity Recognition (NER)

- Uses BIO tagging scheme for identifying entities
- Takes segmented words and their POS tags as input
- Features include context windows, POS patterns, and character-level information
- Specialized evaluation based on entity-level F1 score

Sources: [rust/ltp/src/perceptron/model.rs:250-260]()

## Trainer Implementation

The `Trainer` struct provides a comprehensive interface for training perceptron models:

```mermaid
classDiagram
    class Trainer~Define, Param~ {
        +Define definition
        +usize epoch
        +bool shuffle
        +bool verbose
        +usize eval_threads
        +Algorithm~Param~ algorithm
        +bool compress
        +f64 ratio
        +Param threshold
        +Option~Vec~Sample~~ train_set
        +Option~Vec~Sample~~ eval_set
        +build()
        +evaluate()
        +build_ap()
        +build_pa()
        +build_ap_parallel()
    }
    
    class Algorithm~Param~ {
        <<enumeration>>
        AP(usize)
        PA(PaMode~Param~)
    }
    
    class Sample {
        Vec~Vec~String~~ features
        Vec~usize~ labels
    }
    
    Trainer -- Algorithm : uses
    Trainer -- Sample : trains with
```

Key features of the trainer:
- Configurable training parameters (epochs, shuffle, compression)
- Support for different training algorithms
- Cross-validation with separate evaluation sets
- Model compression with configurable ratios
- Parallel training capability

Sources: [rust/ltp/src/perceptron/trainer.rs:56-549]()

## Usage Flow

The typical flow for using perceptron models in LTP is:

1. **Define the task**:
   - Select CWS, POS, or NER task definition
   - Configure any task-specific parameters

2. **Create and configure a Trainer**:
   ```rust
   let trainer = Trainer::new_with_define(CWSDefinition::default())
       .epoch(5)
       .shuffle(true)
       .algorithm(Algorithm::AP(8))  // 8 threads
       .compress(true)
       .ratio(0.3);
   ```

3. **Load training data**:
   ```rust
   let trainer = trainer.train_file("path/to/training_data")?
                       .eval_file("path/to/eval_data")?;
   ```

4. **Build the model**:
   ```rust
   let model: Perceptron<CWSDefinition, HashMap<String, usize>, Vec<f64>, f64> = trainer.build()?;
   ```

5. **Use the model for prediction**:
   ```rust
   let segments = model.predict("这是一个中文句子")?;
   ```

Sources: [rust/ltp/src/perceptron/trainer.rs:88-207](), [rust/ltp/src/perceptron/model.rs:274-304]()

## Performance Considerations

The perceptron implementation includes several optimizations for performance:

1. **Parameter Storage**: Compact representation of model parameters
2. **Feature Compression**: Removes low-importance features to reduce model size
3. **Parallel Training**: Utilizes multiple threads for faster training
4. **Viterbi Optimization**: Efficient implementation of Viterbi algorithm with early pruning

For large-scale applications, consider:
- Using model compression (typically 30% of original size is sufficient)
- Training with multiple threads on multi-core systems
- Using the PA algorithm for faster convergence on noisy data

Sources: [rust/ltp/src/perceptron/model.rs:550-633](), [rust/ltp/src/perceptron/trainer.rs:410-518]()

---

# Page: Task Definitions

# Task Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/ltp/src/perceptron/definition/cws.rs](rust/ltp/src/perceptron/definition/cws.rs)
- [rust/ltp/src/perceptron/definition/ner.rs](rust/ltp/src/perceptron/definition/ner.rs)
- [rust/ltp/src/perceptron/definition/pos.rs](rust/ltp/src/perceptron/definition/pos.rs)

</details>



## Introduction

This page documents the implementation details of specific Natural Language Processing (NLP) tasks within the LTP's Rust-based perceptron framework. It focuses on three core language processing tasks:

1. Chinese Word Segmentation (CWS)
2. Part-of-Speech (POS) Tagging
3. Named Entity Recognition (NER)

Each task is implemented as a concrete definition that implements the `Definition` trait, providing task-specific feature extraction logic, labeling schemes, and evaluation metrics. For information about the general perceptron model architecture, see [Perceptron Models](#3.1).

## Task Definition Architecture

Each task definition in LTP follows a common architecture pattern while implementing features specific to their NLP task.

```mermaid
classDiagram
    class "Definition" {
        <<trait>>
        +use_viterbi() bool
        +labels() Vec<String>
        +label_num() usize
        +label_to(label: &str) usize
        +to_label(index: usize) &str
        +parse_features(...) Result
        +parse_gold_features(...) Result
        +predict(...) Vec<&str>
        +evaluate(...) (usize, usize, usize)
    }
    
    class "CWSDefinition" {
        +parse_char_features_with_buffer(...) Result
        +parse_char_features(...) Result
    }
    
    class "POSDefinition" {
        +to_labels: Vec<String>
        +labels_to: HashMap<String, usize>
        +parse_words_features_with_buffer(...) Result
        +parse_words_features(...) Result
    }
    
    class "NERDefinition" {
        +to_labels: Vec<String>
        +labels_to: HashMap<String, usize>
        +parse_words_features_with_buffer(...) Result
        +parse_words_features(...) Result
    }
    
    Definition <|.. CWSDefinition
    Definition <|.. POSDefinition
    Definition <|.. NERDefinition
```

Sources: [rust/ltp/src/perceptron/definition/cws.rs:234-274](). [rust/ltp/src/perceptron/definition/pos.rs:180-273](). [rust/ltp/src/perceptron/definition/ner.rs:147-255]().

## Feature Extraction Process

The feature extraction process is a critical component in each task definition. It transforms raw text into structured features that the perceptron model can learn from.

```mermaid
flowchart TD
    Input["Input Text"] --> |"CWS"| CharFeatures["Character-level\nFeatures"]
    Input --> |"POS"| WordFeatures["Word-level\nFeatures"]
    Input --> |"NER"| WordPosFeatures["Word+POS\nFeatures"]
    
    CharFeatures --> FeatureEncoding["Feature Encoding"]
    WordFeatures --> FeatureEncoding
    WordPosFeatures --> FeatureEncoding
    
    FeatureEncoding --> PerceptronModel["Perceptron Model"]
    PerceptronModel --> Prediction["Task Prediction"]
```

Sources: [rust/ltp/src/perceptron/definition/cws.rs:86-190](). [rust/ltp/src/perceptron/definition/pos.rs:51-177](). [rust/ltp/src/perceptron/definition/ner.rs:45-144]().

## Chinese Word Segmentation (CWS)

Chinese Word Segmentation is the task of breaking a string of written Chinese text (which has no spaces between words) into meaningful word units.

### Labeling Scheme

CWS uses a 4-tag BMES tagging scheme:

| Tag | Meaning | Description |
|-----|---------|-------------|
| B | Beginning | First character of a multi-character word |
| M | Middle | Middle character of a multi-character word |
| E | End | Last character of a multi-character word |
| S | Single | Single-character word |

Sources: [rust/ltp/src/perceptron/definition/cws.rs:243-249]().

### Feature Types

The CWS definition extracts the following feature types:

```mermaid
classDiagram
    class "CharacterFeatures" {
        <<CWS>>
        +char_unigram: ch[-2], ch[-1], ch[0], ch[1], ch[2]
        +char_bigram: ch[-2]ch[-1], ch[-1]ch[0], ch[0]ch[1], etc.
        +dulchar: ch[-1]=ch[0]?
        +dul2char: ch[-2]=ch[0]?
        +char_type: TYPE(ch[-1]), TYPE(ch[0]), etc.
    }
```

Sources: [rust/ltp/src/perceptron/definition/cws.rs:75-85](). [rust/ltp/src/perceptron/definition/cws.rs:86-190]().

### Character Type Detection

CWS includes a character type detection system to identify different script types:

| Character Type | Description | Unicode Range Examples |
|----------------|-------------|------------------------|
| Digit | Numeric characters | 0-9, Full-width digits |
| Roman | Latin alphabet characters | A-Z, a-z, Full-width Latin |
| Hiragana | Japanese hiragana script | あ, い, う, etc. |
| Katakana | Japanese katakana script | ア, イ, ウ, etc. |
| Kanji | Chinese characters (Hanzi) | 漢, 字, etc. |
| Other | Any other character | Symbols, other scripts |

Sources: [rust/ltp/src/perceptron/definition/cws.rs:20-64]().

## Part-of-Speech (POS) Tagging

POS tagging assigns grammatical categories (such as noun, verb, adjective) to each word in a text.

### Labeling Scheme

Unlike CWS, the POS labeling scheme is flexible and can be configured with different tag sets:

```rust
// Creating a new POS definition with custom labels
let pos_definition = POSDefinition::new(vec![
    "n".to_string(),   // noun
    "v".to_string(),   // verb
    "adj".to_string(), // adjective
    // ... other POS tags
]);
```

Sources: [rust/ltp/src/perceptron/definition/pos.rs:22-32]().

### Feature Types

The POS definition extracts these feature types:

```mermaid
classDiagram
    class "POSFeatures" {
        <<POS>>
        +word_unigram: w[-2], w[-1], w[0], w[1], w[2]
        +word_bigram: w[-2]w[-1], w[-1]w[0], w[0]w[1], etc.
        +word_trigram: w[-1]w[0]w[1]
        +last_first_character: ch[0,0]ch[0,n], ch[-1,n]ch[0,0], etc.
        +length: word length
        +prefix: ch[0,0], ch[0,0:1], ch[0,0:2]
        +suffix: ch[0,n-2:n], ch[0,n-1:n], ch[0,n]
    }
```

Sources: [rust/ltp/src/perceptron/definition/pos.rs:34-50](). [rust/ltp/src/perceptron/definition/pos.rs:51-177]().

## Named Entity Recognition (NER)

NER identifies and classifies named entities (such as person names, organizations, locations) in text.

### Labeling Scheme

Like POS, the NER labeling scheme is customizable:

```rust
// Creating a new NER definition with custom entity types
let ner_definition = NERDefinition::new(vec![
    "O".to_string(),       // Outside any entity
    "B-PER".to_string(),   // Beginning of person name
    "I-PER".to_string(),   // Inside person name
    "B-ORG".to_string(),   // Beginning of organization
    "I-ORG".to_string(),   // Inside organization
    // ... other entity tags
]);
```

Sources: [rust/ltp/src/perceptron/definition/ner.rs:22-32]().

### Feature Types

The NER definition extracts these feature types:

```mermaid
classDiagram
    class "NERFeatures" {
        <<NER>>
        +word_unigram: w[-2], w[-1], w[0], w[1], w[2]
        +word_bigram: w[-2]w[-1], w[-1]w[0], w[0]w[1], etc.
        +postag_unigram: p[-2], p[-1], p[0], p[1], p[2]
        +postag_bigram: p[-1]p[0], p[0]p[1]
    }
```

Sources: [rust/ltp/src/perceptron/definition/ner.rs:34-44](). [rust/ltp/src/perceptron/definition/ner.rs:45-144]().

## Feature Encoding and Buffering

All task definitions implement efficient feature encoding and buffering strategies to optimize memory usage and performance:

1. Direct string feature generation (`parse_features`)
2. Buffer-based feature extraction (`parse_features_with_buffer`)
3. UTF-8 unchecked optimization for known-valid strings

```mermaid
flowchart LR
    Input["Input Text"] --> RawFeatures["Raw Features"]
    RawFeatures --> |"parse_features\n(Standard)"| StringFeatures["String Features\n(Vec<Vec<String>>)"]
    RawFeatures --> |"parse_features_with_buffer\n(Optimized)"| BufferFeatures["Buffer Features\n(Vec<Vec<&str>>)"]
    
    StringFeatures --> Model["Perceptron Model"]
    BufferFeatures --> Model
```

Sources: [rust/ltp/src/perceptron/definition/cws.rs:192-231](). [rust/ltp/src/perceptron/definition/pos.rs:144-177](). [rust/ltp/src/perceptron/definition/ner.rs:111-144]().

## Integration with the Perceptron Framework

Task definitions integrate with the perceptron model through the `Definition` trait, which provides a unified interface for feature extraction, label conversion, and evaluation.

```mermaid
flowchart TD
    subgraph "Definition Implementation"
        Features["Feature Extraction Methods"]
        Labels["Label Conversion Methods"]
        Evaluation["Evaluation Methods"]
    end
    
    subgraph "Perceptron Framework"
        ModelTraining["Model Training"]
        ModelInference["Model Inference"]
        ModelEvaluation["Model Evaluation"]
    end
    
    Features --> ModelTraining
    Features --> ModelInference
    Labels --> ModelTraining
    Labels --> ModelInference
    Labels --> ModelEvaluation
    Evaluation --> ModelEvaluation
```

Sources: [rust/ltp/src/perceptron/definition/cws.rs:234-274](). [rust/ltp/src/perceptron/definition/pos.rs:180-273](). [rust/ltp/src/perceptron/definition/ner.rs:147-255]().

## Parallel Processing Support

All task definitions support optional parallel processing through Rayon when the `parallel` feature is enabled:

```mermaid
flowchart TD
    InputData["Input Data"] --> |"Feature = 'parallel'"| ParallelProcessing["Parallel Processing\n(Rayon)"]
    InputData --> |"Feature not enabled"| SequentialProcessing["Sequential Processing"]
    
    ParallelProcessing --> OptimizedFeatures["Optimized Features"]
    SequentialProcessing --> StandardFeatures["Standard Features"]
```

Sources: [rust/ltp/src/perceptron/definition/cws.rs:290-327](). [rust/ltp/src/perceptron/definition/pos.rs:215-258](). [rust/ltp/src/perceptron/definition/ner.rs:193-241]().

## Feature Encoding System

LTP uses an efficient feature encoding system based on prefixes:

| Feature Type | Prefix | Example | Task |
|--------------|--------|---------|------|
| Character unigram | 0,1,2,3,4 | `2汉` (current char) | CWS |
| Character bigram | 5,6,7,8 | `6汉字` (prev+current chars) | CWS |
| Character type | b,c,d | `b5` (type=Kanji) | CWS |
| Word unigram | 0,1,2,3,4 | `2北京` (current word) | POS, NER |
| Word bigram | 5,6,7,8,9,a | `6北京市` (prev+current words) | POS, NER |
| Word trigram | b | `b北京市区` | POS |
| POS unigram | b,c,d,e,f | `dn` (current POS=noun) | NER |

Sources: [rust/ltp/src/perceptron/definition/cws.rs:86-187](). [rust/ltp/src/perceptron/definition/pos.rs:72-138](). [rust/ltp/src/perceptron/definition/ner.rs:62-103]().

---

# Page: C Foreign Function Interface

# C Foreign Function Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/extension/src/algorithms.rs](python/extension/src/algorithms.rs)
- [rust/ltp-cffi/Cargo.toml](rust/ltp-cffi/Cargo.toml)
- [rust/ltp-cffi/src/lib.rs](rust/ltp-cffi/src/lib.rs)
- [rust/ltp-cffi/src/stnsplit.rs](rust/ltp-cffi/src/stnsplit.rs)
- [rust/ltp/examples/cws.rs](rust/ltp/examples/cws.rs)
- [rust/ltp/examples/ner.rs](rust/ltp/examples/ner.rs)
- [rust/ltp/examples/pos.rs](rust/ltp/examples/pos.rs)
- [rust/ltp/examples/simple.rs](rust/ltp/examples/simple.rs)
- [rust/ltp/src/lib.rs](rust/ltp/src/lib.rs)
- [rust/ltp/src/utils/eisner.rs](rust/ltp/src/utils/eisner.rs)
- [rust/ltp/src/utils/entities.rs](rust/ltp/src/utils/entities.rs)
- [rust/ltp/src/utils/hook.rs](rust/ltp/src/utils/hook.rs)
- [rust/ltp/src/utils/mod.rs](rust/ltp/src/utils/mod.rs)

</details>



## Purpose and Scope

This document details the C Foreign Function Interface (CFFI) layer in the Language Technology Platform (LTP). This layer serves as a bridge that allows non-Rust programming languages to access LTP's natural language processing capabilities through a C-compatible API. By providing this interface, LTP's high-performance Rust implementation can be utilized from virtually any programming language that supports C FFI, including Python, C++, Java, and others.

For information about the Python-specific interface built on top of this layer, see [Extension Package](#4.2).

Sources: [rust/ltp-cffi/Cargo.toml](), [rust/ltp-cffi/src/lib.rs]()

## Architecture Overview

The CFFI layer is implemented as a separate crate (`ltp-cffi`) that depends on the core `ltp` crate. It exposes selected functionality through a set of FFI-safe interfaces that follow C calling conventions.

```mermaid
graph TD
    subgraph "Client Languages"
        Python["Python"]
        C["C/C++"]
        Other["Other Languages"]
    end
    
    subgraph "LTP-CFFI Layer"
        FFIFunctions["FFI Functions"]
        Callbacks["Callback Mechanism"]
        MemoryMgmt["Memory Management"]
    end
    
    subgraph "LTP Core (Rust)"
        CoreUtils["Core Utilities"]
        Models["NLP Models"]
        Algorithms["Algorithms"]
    end
    
    Python --> FFIFunctions
    C --> FFIFunctions
    Other --> FFIFunctions
    
    FFIFunctions --> Callbacks
    
    FFIFunctions --> CoreUtils
    FFIFunctions --> Models
    FFIFunctions --> Algorithms
    
    MemoryMgmt -.-> FFIFunctions
```

Sources: [rust/ltp-cffi/Cargo.toml](), [rust/ltp-cffi/src/lib.rs]()

## Callback Mechanism

Since C does not have native support for returning complex data structures like Rust's vectors or strings, the CFFI layer uses a callback-based approach to return results to the calling language.

### Callback Structures

The CFFI layer defines two main callback structures:

#### Callback

Used for handling single predictions or processing individual results:

```c
struct Callback {
    void* state;
    void (*call)(void* state, const uint8_t* tag, size_t tag_len, size_t tag_index, size_t tag_total);
};
```

Parameters:
- `state`: User-defined data passed to the callback
- `call`: Function pointer that will be called for each result
  - `state`: The user-defined data
  - `tag`: Pointer to result data (e.g., a word or tag)
  - `tag_len`: Length of the result data
  - `tag_index`: Index of the current result
  - `tag_total`: Total number of results

#### BatchCallback

Used for handling batch operations:

```c
struct BatchCallback {
    void* state;
    void (*call)(void* state, const uint8_t* tag, size_t tag_len, size_t tag_index, size_t tag_total, size_t batch_index, size_t batch_total);
};
```

This extends the basic callback with batch-related parameters:
- `batch_index`: Index of the current batch
- `batch_total`: Total number of batches

Sources: [rust/ltp-cffi/src/lib.rs:13-41]()

## Sentence Splitting Functions

The CFFI layer provides functions for splitting text into sentences:

### Basic Sentence Splitting

```c
size_t stn_split(
    const uint8_t* text, 
    size_t text_len, 
    Callback callback
);
```

This function:
1. Takes UTF-8 encoded text as a byte array and its length
2. Splits the text into sentences using LTP's sentence splitting algorithm
3. Calls the provided callback for each sentence
4. Returns the total number of sentences

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FFI as "stn_split (FFI)"
    participant Core as "r_stn_split (Rust)"
    participant CB as "Callback Function"
    
    Client->>FFI: Call with text and callback
    FFI->>FFI: Convert bytes to UTF-8 string
    FFI->>Core: Call with Rust string
    Core-->>FFI: Return vector of sentences
    loop For each sentence
        FFI->>CB: Invoke with sentence data
        CB-->>Client: Process sentence
    end
    FFI-->>Client: Return number of sentences
```

### Advanced Sentence Splitting

```c
size_t stn_split_with_options(
    const uint8_t* text, 
    size_t text_len, 
    Callback callback,
    bool use_zh, 
    bool use_en, 
    bool bracket_as_entity,
    bool zh_quote_as_entity, 
    bool en_quote_as_entity
);
```

This function provides additional configuration options:
- `use_zh`: Enable Chinese sentence splitting rules
- `use_en`: Enable English sentence splitting rules
- `bracket_as_entity`: Treat text in brackets as a single entity
- `zh_quote_as_entity`: Treat text in Chinese quotes as a single entity
- `en_quote_as_entity`: Treat text in English quotes as a single entity

Sources: [rust/ltp-cffi/src/stnsplit.rs:7-56](), [rust/ltp/src/utils/stnsplit.rs]()

## Memory Management

The CFFI layer provides options for memory management through feature flags:

### Memory Allocator Options

```mermaid
flowchart TD
    Default["Default Rust Allocator"]
    MiMalloc["MiMalloc"]
    SecureMiMalloc["Secure MiMalloc"]
    
    choice{"Feature Flag"}
    choice -->|"default"| Default
    choice -->|"malloc"| MiMalloc
    choice -->|"secure"| SecureMiMalloc
```

- Default: Uses Rust's standard allocator
- `malloc` feature: Uses MiMalloc for better performance
- `secure` feature: Uses secure MiMalloc for security-sensitive applications

Sources: [rust/ltp-cffi/Cargo.toml:21-29](), [rust/ltp-cffi/src/lib.rs:1-6]()

## Implementation Details

### UTF-8 Handling

The CFFI functions operate on UTF-8 encoded text, which is crucial for correctly processing Chinese text. Input text is passed as raw byte arrays with explicit length, and the functions safely convert these to Rust string slices.

```rust
let text = unsafe { std::str::from_utf8_unchecked(slice::from_raw_parts(text, text_len)) };
```

### Thread Safety

The FFI functions are designed to be thread-safe, allowing for concurrent processing. The underlying Rust implementation uses `rayon` for parallel processing where applicable.

### Error Handling

Error handling in the FFI layer is limited by C's lack of exception handling. Functions typically return error codes or use callbacks to communicate errors.

Sources: [rust/ltp-cffi/src/stnsplit.rs:7-56](), [rust/ltp-cffi/Cargo.toml:21-29]()

## Model Interaction Through CFFI

While the specific model API functions aren't visible in the provided code, the CFFI layer likely exposes functions for loading and using LTP's NLP models similar to how they're used in the Rust examples.

```mermaid
flowchart TD
    subgraph "Client Language"
        LoadModel["Load Model"]
        ProcessText["Process Text"]
        FreeModel["Free Model Resources"]
    end
    
    subgraph "LTP-CFFI"
        ModelLoad["model_new()"]
        ModelPredict["model_predict()"]
        ModelFree["model_free()"]
    end
    
    subgraph "LTP Core"
        CWS["Chinese Word Segmentation"]
        POS["Part-of-Speech Tagging"]
        NER["Named Entity Recognition"]
    end
    
    LoadModel --> ModelLoad
    ModelLoad --> CWS
    ModelLoad --> POS
    ModelLoad --> NER
    
    ProcessText --> ModelPredict
    ModelPredict --> CWS
    ModelPredict --> POS
    ModelPredict --> NER
    
    FreeModel --> ModelFree
```

Sources: [rust/ltp/examples/simple.rs:5-22]()

## Example Usage from C

Below is an example of how the sentence splitting function might be used from C:

```c
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include "ltp.h"

void sentence_callback(void* state, const uint8_t* sentence, size_t sentence_len, size_t idx, size_t total) {
    printf("Sentence %zu of %zu: %.*s\n", idx + 1, total, (int)sentence_len, sentence);
}

int main() {
    const char* text = "他叫汤姆去拿外衣。下午会下雨。";
    size_t text_len = strlen(text);
    
    Callback cb = {
        .state = NULL,
        .call = sentence_callback
    };
    
    size_t num_sentences = stn_split((const uint8_t*)text, text_len, cb);
    printf("Total: %zu sentences\n", num_sentences);
    
    return 0;
}
```

## Technical Considerations

### Build Configuration

The CFFI layer is built as both a dynamic library (`cdylib`) and a static library (`staticlib`), making it versatile for different integration scenarios.

```toml
[lib]
name = "ltp"
path = "src/lib.rs"
crate-type = ["cdylib", "staticlib"]
```

### Memory Ownership

The FFI layer carefully manages memory ownership across the language boundary:
- Data passed to callbacks is only valid during the callback invocation
- Clients should copy any data they need to retain
- Models and other resources must be explicitly freed to prevent memory leaks

Sources: [rust/ltp-cffi/Cargo.toml:16-19]()

## Integration with Python

While this CFFI layer provides a C-compatible interface usable from any language, LTP also offers a dedicated Python extension using PyO3 for more efficient and idiomatic Python integration. The Python extension uses the same underlying Rust functions but provides a more Python-friendly interface.

For example, the Python extension wraps algorithms like `get_entities`, `eisner`, and `viterbi_decode_postprocessing` in Python-friendly functions:

```python
def get_entities(tags):
    """Convert tags to entities"""
    return _extension.get_entities(tags)

def eisner(scores, stn_length, remove_root=False):
    """Parse with Eisner's algorithm"""
    return _extension.eisner(scores, stn_length, remove_root)
```

Sources: [python/extension/src/algorithms.rs:1-43]()

---

# Page: Python Implementation

# Python Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/core/ltp_core/algorithms/get_entities.py](python/core/ltp_core/algorithms/get_entities.py)
- [python/core/setup.py](python/core/setup.py)
- [python/extension/ltp_extension/perceptron/perceptron.pyi](python/extension/ltp_extension/perceptron/perceptron.pyi)
- [python/extension/src/lib.rs](python/extension/src/lib.rs)
- [python/extension/src/perceptron/alg.rs](python/extension/src/perceptron/alg.rs)
- [python/extension/src/utils/mod.rs](python/extension/src/utils/mod.rs)
- [python/extension/src/utils/parallelism.rs](python/extension/src/utils/parallelism.rs)
- [python/interface/ltp/__init__.py](python/interface/ltp/__init__.py)
- [python/interface/ltp/legacy.py](python/interface/ltp/legacy.py)
- [python/interface/ltp/nerual.py](python/interface/ltp/nerual.py)
- [python/interface/setup.py](python/interface/setup.py)

</details>



This page documents the Python implementation of the Language Technology Platform (LTP), which provides interfaces, deep learning models, and processing pipelines for Chinese language processing tasks. The Python implementation consists of multiple packages that work together to provide both neural network-based and legacy perceptron-based NLP functionality.

For information about the Rust implementation that provides the backend for some features, see [Rust Implementation](#3). For details on specific NLP tasks, see [NLP Pipeline Flow](#2.2).

## Package Structure

The Python implementation of LTP consists of three main packages that form a layered architecture:

```mermaid
graph TD
    subgraph "Python Implementation"
        ltp["ltp (interface package)"]
        ltp_core["ltp_core (neural models)"]
        ltp_extension["ltp_extension (rust bindings)"]
    end
    
    subgraph "External Dependencies"
        torch["PyTorch"]
        transformers["Transformers"]
        huggingface["Hugging Face Hub"]
    end
    
    subgraph "Rust Implementation"
        rust_core["Rust Core Library"]
    end
    
    ltp --> ltp_core
    ltp --> ltp_extension
    ltp_extension --> rust_core
    ltp_core --> torch
    ltp_core --> transformers
    ltp --> huggingface
```

1. **ltp**: The main interface package that provides a unified API for both neural and legacy implementations
2. **ltp_core**: Contains neural models and training utilities based on PyTorch and Transformers
3. **ltp_extension**: Python bindings to the Rust implementation, providing perceptron models and efficient algorithms

Sources: [python/interface/setup.py:10-39](), [python/core/setup.py:10-53]()

## Python Implementation Variants

LTP provides two distinct Python implementations that serve different use cases:

```mermaid
graph TD
    User["User Code"] --> Interface["ltp Interface"]
    Interface --> Neural["Neural Implementation"]
    Interface --> Legacy["Legacy Implementation"]
    
    Neural --> |"PyTorch, Transformers"| Tasks1["All NLP Tasks:
    CWS, POS, NER, SRL, DEP, SDP"]
    
    Legacy --> |"Rust Perceptron Models"| Tasks2["Basic NLP Tasks:
    CWS, POS, NER"]
    
    subgraph "Key Classes"
        Class1["LTP (neural.py)"]
        Class2["LTP (legacy.py)"]
    end
    
    Neural --- Class1
    Legacy --- Class2
```

### Neural Implementation

The neural implementation (`ltp.nerual.LTP`) provides state-of-the-art accuracy for all NLP tasks using PyTorch-based deep learning models. This implementation is defined in [python/interface/ltp/nerual.py]() (note: the filename contains a typo but is kept for compatibility).

Key features:
- Supports all NLP tasks (CWS, POS, NER, SRL, DEP, SDP)
- Utilizes transformer models from Hugging Face
- Allows efficient batched processing
- Provides model loading from Hugging Face Hub

Sources: [python/interface/ltp/nerual.py:33-556]()

### Legacy Implementation

The legacy implementation (`ltp.legacy.LTP`) provides faster processing for a subset of tasks using Rust-based perceptron models. This implementation is more efficient for basic tasks but doesn't support advanced features like semantic dependency parsing.

Key features:
- Supports basic NLP tasks (CWS, POS, NER)
- Uses efficient Rust-based perceptron models
- Provides rule-based customization for word segmentation
- Generally faster than neural implementation for supported tasks

Sources: [python/interface/ltp/legacy.py:13-163]()

## Unified Interface 

Both implementations share a common interface pattern that makes them interchangeable for supported tasks:

```mermaid
classDiagram
    class BaseLTP {
        +pipeline(text, tasks, raw_format, return_dict)
        +add_word(word, freq)
        +add_words(words, freq)
        +version
    }
    
    class NeuralLTP {
        -model: LTPModule
        -tokenizer
        -post: Dict
        -supported_tasks: Set
        +_cws_post()
        +_pos_post()
        +_ner_post()
        +_srl_post()
        +_dep_post()
        +_sdp_post()
    }
    
    class LegacyLTP {
        -cws_model: CWSModel
        -pos_model: POSModel
        -ner_model: NERModel
        -supported_tasks: Set
        +enable_type_cut()
        +enable_type_concat()
        +disable_rule()
    }
    
    BaseLTP <|-- NeuralLTP
    BaseLTP <|-- LegacyLTP
```

Both implementations provide:
1. A `pipeline()` method that processes text through multiple NLP tasks
2. Methods for adding custom words to the vocabulary
3. Consistent output formats using `LTPOutput`
4. Factory methods for loading models from local or remote sources

Sources: [python/interface/ltp/nerual.py:94-227](), [python/interface/ltp/legacy.py:67-118]()

## Pipeline Architecture

The LTP pipeline processes text through a series of NLP tasks, where each task builds upon the results of previous tasks:

```mermaid
flowchart LR
    Input["Chinese Text"] --> CWS["Chinese Word Segmentation"]
    CWS --> POS["Part-of-Speech Tagging"]
    POS --> NER["Named Entity Recognition"]
    NER --> SRL["Semantic Role Labeling"]
    SRL --> DEP["Dependency Parsing"]
    DEP --> SDP["Semantic Dependency Parsing"]
    
    subgraph "Neural Only"
        SRL
        DEP
        SDP
    end
    
    subgraph "Both Implementations"
        CWS
        POS
        NER
    end
```

The pipeline is flexible and allows users to execute only the specific tasks they need. For example, if only POS tagging is required, the pipeline will automatically run CWS first (if input is raw text) and then POS.

Sources: [python/interface/ltp/nerual.py:94-227](), [python/interface/ltp/legacy.py:67-118]()

## Task Implementations

### Neural Task Implementation

The neural implementation uses PyTorch models to implement NLP tasks:

1. **Chinese Word Segmentation (CWS)**: Tokenizes Chinese text into words using BIO tagging
2. **Part-of-Speech Tagging (POS)**: Assigns grammatical categories to words
3. **Named Entity Recognition (NER)**: Identifies and classifies named entities
4. **Semantic Role Labeling (SRL)**: Identifies predicate-argument structures
5. **Dependency Parsing (DEP)**: Creates a tree of syntactic relationships
6. **Semantic Dependency Parsing (SDP)**: Creates a graph of semantic relationships

Each task has a dedicated post-processing method (e.g., `_cws_post`, `_pos_post`) that converts model outputs into user-friendly formats.

Sources: [python/interface/ltp/nerual.py:230-504]()

### Perceptron Task Implementation

The legacy implementation uses Rust-based perceptron models exposed through Python bindings:

1. **CWSModel**: Fast word segmentation using a perceptron model
2. **POSModel**: Part-of-speech tagging for pre-segmented text
3. **NERModel**: Named entity recognition using both words and POS tags

These models are defined in Rust and exposed to Python through PyO3 bindings in the ltp_extension package.

Sources: [python/interface/ltp/legacy.py:13-33](), [python/extension/src/lib.rs:48-90]()

## Algorithm Implementations

LTP includes various algorithms implemented in both Python and Rust:

```mermaid
graph TD
    subgraph "Python Algorithms"
        get_entities["get_entities()"]
    end
    
    subgraph "Rust Algorithms (Python Bindings)"
        eisner["py_eisner()"]
        viterbi["py_viterbi_decode_postprocess()"]
        hook["PyHook"]
    end
    
    subgraph "Used For"
        ne["Named Entity Extraction"]
        dp["Dependency Parsing"]
        sdp["Semantic Dependency Parsing"]
        cws["Custom Word Segmentation"]
    end
    
    get_entities --> ne
    eisner --> dp
    eisner --> sdp
    viterbi --> dp
    hook --> cws
```

Key algorithms include:
- `get_entities`: Extracts entity spans from BIO/BIOES tagged sequences
- `eisner`: Efficient implementation of Eisner algorithm for dependency parsing
- `Hook`: Allows custom word insertion for word segmentation

Sources: [python/core/ltp_core/algorithms/get_entities.py:7-131](), [python/extension/src/lib.rs:15-22]()

## Extension Mechanism

The ltp_extension package provides Python bindings to the Rust implementation through PyO3:

```mermaid
graph TD
    PyAPI["Python API"] --> PyO3["PyO3 Bindings"] --> RustImpl["Rust Implementation"]
    
    subgraph "Key Bindings"
        Alg["Algorithms Module"]
        Perceptron["Perceptron Module"]
    end
    
    PyO3 --- Alg
    PyO3 --- Perceptron
    
    Alg --> Functions["- StnSplit
    - Hook
    - py_eisner
    - py_get_entities"]
    
    Perceptron --> Models["- CWSModel
    - POSModel
    - NERModel
    - PyTrainer"]
```

The extension provides:
1. Fast algorithms implemented in Rust
2. Perceptron models for basic NLP tasks
3. Utilities for sentence splitting and custom word handling
4. Thread-safety mechanisms for multiprocessing environments

Sources: [python/extension/src/lib.rs:48-90](), [python/extension/ltp_extension/perceptron/perceptron.pyi:2-463]()

## Parallelism Management

LTP includes sophisticated parallelism management for the Rust-based implementation:

1. **Environment variable control**: The `LTP_EXTENSION_PARALLELISM` environment variable controls parallel execution
2. **Fork safety**: Includes mechanisms to handle Python multiprocessing forks safely
3. **Conditional parallelism**: The `MaybeParallelIterator` trait enables conditional parallel execution

This ensures that the Rust implementation works correctly in various Python environments, including multiprocessing scenarios.

Sources: [python/extension/src/utils/parallelism.rs:5-173](), [python/extension/src/lib.rs:26-45]()

## Package Dependencies

The Python implementation has the following key dependencies:

| Package | Core Dependencies | Optional Dependencies |
|---------|------------------|------------------------|
| ltp | ltp_core, ltp_extension, huggingface_hub | None |
| ltp_core | torch, transformers | pytorch-lightning, datasets, hydra-core (for training) |
| ltp_extension | None (Rust bindings) | None |

Sources: [python/interface/setup.py:19-23](), [python/core/setup.py:19-36]()

This layered dependency structure allows users to install only what they need, with the full installation providing all features and the minimal installation providing just the basic functionality.

---

# Page: Core Package

# Core Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/core/ltp_core/__init__.py](python/core/ltp_core/__init__.py)
- [python/core/ltp_core/algorithms/__init__.py](python/core/ltp_core/algorithms/__init__.py)
- [python/core/ltp_core/algorithms/get_entities.py](python/core/ltp_core/algorithms/get_entities.py)
- [python/core/ltp_core/eval.py](python/core/ltp_core/eval.py)
- [python/core/ltp_core/train.py](python/core/ltp_core/train.py)
- [python/core/requirements.txt](python/core/requirements.txt)
- [python/core/setup.py](python/core/setup.py)
- [python/extension/src/perceptron/alg.rs](python/extension/src/perceptron/alg.rs)

</details>



The `ltp_core` package forms the foundation of the neural implementation of the Language Technology Platform (LTP). It provides the essential components for creating, training, and evaluating neural models for Chinese natural language processing tasks. This package is separate from the Rust-based legacy implementation (see [Rust Implementation](#3)) and focuses on modern deep learning approaches using PyTorch and Transformers.

## 1. Overview and Purpose

The `ltp_core` package is designed to:

1. Provide neural model implementations for NLP tasks
2. Supply training and evaluation pipelines based on PyTorch Lightning
3. Offer algorithm implementations for various NLP operations
4. Integrate with Hydra for configuration management

Sources: [python/core/setup.py:10-53](), [python/core/ltp_core/__init__.py:1-2]()

## 2. Package Structure and Dependencies

The `ltp_core` package has a modular structure with clearly defined dependencies:

```mermaid
graph TD
    subgraph "ltp_core Package"
        core["ltp_core"]
        algorithms["algorithms"]
        train["train.py"]
        eval["eval.py"]
        utils["utils"]
    end
    
    subgraph "External Dependencies"
        torch["PyTorch"]
        transformers["Transformers"]
        lightning["PyTorch Lightning"]
        hydra["Hydra"]
        datasets["Datasets"]
    end
    
    subgraph "Optional Integration"
        ltp_extension["ltp_extension"]
    end
    
    core --> algorithms
    core --> train
    core --> eval
    core --> utils
    
    core --> torch
    core --> transformers
    train --> lightning
    train --> hydra
    train --> datasets
    eval --> lightning
    eval --> hydra
    
    algorithms -.-> ltp_extension
```

### 2.1 Core Dependencies

The package has two mandatory dependencies:
- `torch` (≥1.6.0): The PyTorch deep learning framework
- `transformers` (≥4.0.0): Hugging Face's transformers library for pre-trained models

For model training, additional dependencies are required:
- `pytorch-lightning` (≥1.0.0): For structured deep learning training
- `torchmetrics` (≥0.7.0): For model evaluation metrics
- `datasets` (≥1.0.0): For data loading and preprocessing
- `hydra-core` (≥1.1.0): For configuration management
- Various logging utilities

Sources: [python/core/setup.py:19-35](), [python/core/requirements.txt:1-29]()

## 3. Training Infrastructure

The training infrastructure in `ltp_core` is built around PyTorch Lightning and Hydra, providing a flexible and configurable system for training neural models.

```mermaid
graph TD
    subgraph "Training Pipeline"
        cfg["Configuration (Hydra)"]
        datamodule["LightningDataModule"]
        model["LightningModule"]
        callbacks["Callbacks"]
        loggers["Loggers"]
        trainer["Trainer"]
        train["train()"]
    end
    
    cfg --> datamodule
    cfg --> model
    cfg --> callbacks
    cfg --> loggers
    cfg --> trainer
    
    datamodule --> train
    model --> train
    callbacks --> trainer
    loggers --> trainer
    trainer --> train
```

### 3.1 Training Entry Point

The main entry point for training is the `train.py` script, which:
1. Sets up the environment using `pyrootutils`
2. Instantiates the data module, model, callbacks, and loggers
3. Creates a PyTorch Lightning Trainer
4. Executes the training and optional testing
5. Returns metrics for potential hyperparameter optimization

The training process is wrapped in a `@utils.task_wrapper` decorator that provides additional utilities before and after the main training function.

Sources: [python/core/ltp_core/train.py:1-136]()

### 3.2 Configuration System

The training pipeline leverages Hydra for configuration management:

```mermaid
graph TD
    subgraph "Hydra Configuration"
        main_cfg["Main Config (train.yaml)"]
        datamodule_cfg["Datamodule Config"]
        model_cfg["Model Config"]
        trainer_cfg["Trainer Config"]
        callbacks_cfg["Callbacks Config"]
        logger_cfg["Logger Config"]
    end
    
    main_cfg --> datamodule_cfg
    main_cfg --> model_cfg
    main_cfg --> trainer_cfg
    main_cfg --> callbacks_cfg
    main_cfg --> logger_cfg
    
    hydra["@hydra.main Decorator"] --> main_cfg
```

Configuration files are stored in a directory structure that allows for easy composition and overriding of settings. The `@hydra.main` decorator in the training scripts loads the configuration and passes it to the training function.

Sources: [python/core/ltp_core/train.py:100-121](), [python/core/ltp_core/eval.py:100-102]()

## 4. Evaluation Framework

The evaluation system follows a similar structure to the training pipeline, with the main entry point being `eval.py`:

```mermaid
graph TD
    subgraph "Evaluation Pipeline"
        cfg["Configuration (Hydra)"]
        ckpt["Checkpoint Path"]
        datamodule["LightningDataModule"]
        model["LightningModule"]
        loggers["Loggers"]
        trainer["Trainer"]
        evaluate["evaluate()"]
        metrics["Metric Dict"]
    end
    
    cfg --> datamodule
    cfg --> model
    cfg --> loggers
    cfg --> trainer
    cfg --> ckpt
    
    datamodule --> evaluate
    model --> evaluate
    loggers --> trainer
    trainer --> evaluate
    ckpt --> evaluate
    
    evaluate --> metrics
```

The evaluation function:
1. Loads a pre-trained model from a checkpoint
2. Instantiates the necessary components
3. Runs the model on a test dataset
4. Collects and returns the evaluation metrics

Sources: [python/core/ltp_core/eval.py:1-107]()

## 5. Algorithms and Utilities

The `ltp_core` package includes several algorithm implementations that are essential for NLP tasks:

### 5.1 Eisner Algorithm

The `ltp_core.algorithms` module provides a Python wrapper around the Rust implementation of the Eisner algorithm for efficient dependency parsing:

```mermaid
graph LR
    subgraph "Eisner Algorithm Flow"
        scores["Input Scores"]
        mask["Attention Mask"]
        to_numpy["Convert to NumPy"]
        rust_eisner["rust_eisner()"]
        convert_back["Convert to Tensor"]
        result["Dependency Tree"]
    end
    
    scores --> to_numpy
    mask --> to_numpy
    to_numpy --> rust_eisner
    rust_eisner --> convert_back
    convert_back --> result
```

The algorithm:
1. Takes a scores tensor and mask tensor as input
2. Converts them to NumPy arrays
3. Calls the Rust implementation through `ltp_extension`
4. Converts the result back to a padded sequence of tensors

Sources: [python/core/ltp_core/algorithms/__init__.py:1-22]()

### 5.2 Entity Extraction

The `get_entities` function implements logic for extracting entities from sequences labeled with BIO or BIOES tagging schemes:

```mermaid
graph TD
    subgraph "Entity Extraction Process"
        input["Tagged Sequence"]
        process["Process Tags"]
        identify_chunks["Identify Chunk Boundaries"]
        output["Entity List (type, start, end)"]
    end
    
    input --> process
    process --> identify_chunks
    identify_chunks --> output
    
    subgraph "Helper Functions"
        start_of_chunk["start_of_chunk()"]
        end_of_chunk["end_of_chunk()"]
    end
    
    identify_chunks --> start_of_chunk
    identify_chunks --> end_of_chunk
```

The function handles various tagging schemes (BIO, BIOES) and returns a list of tuples containing:
- Entity type
- Start position
- End position

Sources: [python/core/ltp_core/algorithms/get_entities.py:1-132]()

## 6. Integration with Rust Extensions

While `ltp_core` is primarily focused on neural implementations, it can integrate with the Rust-based components through the `ltp_extension` package. This is particularly evident in the Eisner algorithm implementation, which uses the more efficient Rust version when available.

```mermaid
graph TD
    subgraph "Python-Rust Integration"
        ltp_core["ltp_core"]
        algorithms["ltp_core.algorithms"]
        eisner["eisner() Python Wrapper"]
        
        ltp_extension["ltp_extension"]
        rust_algorithms["ltp_extension.algorithms"]
        rust_eisner["eisner() Rust Implementation"]
        
        perceptron["ltp_extension.perceptron"]
        algorithm["Algorithm Class"]
    end
    
    ltp_core --> algorithms
    algorithms --> eisner
    
    eisner --> rust_algorithms
    rust_algorithms --> rust_eisner
    
    ltp_extension --> rust_algorithms
    ltp_extension --> perceptron
    perceptron --> algorithm
```

The integration is designed to be optional, with fallbacks in place if the Rust extensions are not available.

Sources: [python/core/ltp_core/algorithms/__init__.py:1-22](), [python/extension/src/perceptron/alg.rs:1-64]()

## 7. Version and Compatibility

The `ltp_core` package is versioned separately from the main LTP package, with a current version of 0.1.3. It supports Python 3.6 to 3.11.

Sources: [python/core/ltp_core/__init__.py:1-2](), [python/core/setup.py:41-46]()

---

# Page: Extension Package

# Extension Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ruff.toml](.ruff.toml)
- [python/core/ltp_core/datamodules/components/conllu.py](python/core/ltp_core/datamodules/components/conllu.py)
- [python/core/pyproject.toml](python/core/pyproject.toml)
- [python/extension/ltp_extension/perceptron/perceptron.pyi](python/extension/ltp_extension/perceptron/perceptron.pyi)
- [python/extension/pyproject.toml](python/extension/pyproject.toml)
- [python/extension/src/hook.rs](python/extension/src/hook.rs)
- [python/extension/src/lib.rs](python/extension/src/lib.rs)
- [python/extension/src/perceptron/trainer.rs](python/extension/src/perceptron/trainer.rs)
- [python/extension/src/stnsplit.rs](python/extension/src/stnsplit.rs)
- [python/extension/src/utils/mod.rs](python/extension/src/utils/mod.rs)
- [python/extension/src/utils/parallelism.rs](python/extension/src/utils/parallelism.rs)
- [python/interface/pyproject.toml](python/interface/pyproject.toml)

</details>



## Overview

The LTP Extension Package (`ltp_extension`) is a Python module that provides bindings to the Rust implementation of the Language Technology Platform's legacy algorithms. It serves as a critical bridge between the Python interface and the high-performance Rust core, enabling efficient execution of NLP tasks including Chinese Word Segmentation (CWS), Part-of-Speech Tagging (POS), and Named Entity Recognition (NER). For information about the neural implementations, see [Core Package](#4.1).

Sources: [python/extension/src/lib.rs:26-90]()

## Architecture

The Extension Package is designed as a Python module that exposes Rust functionality through PyO3 bindings. It consists of two main submodules: `algorithms` and `perceptron`. The architecture follows a layered approach where Python code can access the optimized Rust implementations in a type-safe and memory-safe manner.

```mermaid
graph TD
    subgraph "Python Interface"
        PythonCode["Python Code"]
        LTPModule["ltp Module"]
    end
    
    subgraph "Extension Package"
        ExtensionModule["ltp_extension Module"]
        AlgorithmsModule["algorithms Submodule"]
        PerceptronModule["perceptron Submodule"]
        PyO3Layer["PyO3 Binding Layer"]
    end
    
    subgraph "Rust Implementation"
        RustLibrary["ltp Rust Library"]
        CWSImpl["CWS Implementation"]
        POSImpl["POS Implementation"]
        NERImpl["NER Implementation"]
        UtilsImpl["Utilities"]
    end
    
    PythonCode --> LTPModule
    LTPModule --> ExtensionModule
    ExtensionModule --> AlgorithmsModule
    ExtensionModule --> PerceptronModule
    AlgorithmsModule --> PyO3Layer
    PerceptronModule --> PyO3Layer
    PyO3Layer --> RustLibrary
    RustLibrary --> CWSImpl
    RustLibrary --> POSImpl
    RustLibrary --> NERImpl
    RustLibrary --> UtilsImpl
```

Sources: [python/extension/src/lib.rs:1-90](), [python/extension/src/perceptron/trainer.rs:1-342]()

## Module Structure

The Extension Package organizes its functionality into distinct modules that correspond to different aspects of natural language processing tasks.

```mermaid
graph TD
    ExtensionRoot["ltp_extension"]
    Algorithms["algorithms"]
    Perceptron["perceptron"]
    Utils["utils"]
    
    ExtensionRoot --> Algorithms
    ExtensionRoot --> Perceptron
    ExtensionRoot --> Utils
    
    subgraph "algorithms Module"
        StnSplit["StnSplit"]
        Hook["Hook"]
        Eisner["py_eisner"]
        GetEntities["py_get_entities"]
        ViterbiDecode["py_viterbi_decode_postprocess"]
    end
    
    subgraph "perceptron Module"
        ModelType["ModelType"]
        PyModel["Model"]
        PyTrainer["Trainer"]
        PyAlgorithm["Algorithm"]
        CWSModel["CWSModel"]
        CWSTrainer["CWSTrainer"]
        POSModel["POSModel"]
        POSTrainer["POSTrainer"]
        NERModel["NERModel"]
        NERTrainer["NERTrainer"]
        CharacterType["CharacterType"]
    end
    
    subgraph "utils Module"
        Parallelism["parallelism"]
    end
    
    Algorithms --> StnSplit
    Algorithms --> Hook
    Algorithms --> Eisner
    Algorithms --> GetEntities
    Algorithms --> ViterbiDecode
    
    Perceptron --> ModelType
    Perceptron --> PyModel
    Perceptron --> PyTrainer
    Perceptron --> PyAlgorithm
    Perceptron --> CWSModel
    Perceptron --> CWSTrainer
    Perceptron --> POSModel
    Perceptron --> POSTrainer
    Perceptron --> NERModel
    Perceptron --> NERTrainer
    Perceptron --> CharacterType
    
    Utils --> Parallelism
```

Sources: [python/extension/src/lib.rs:8-88](), [python/extension/src/utils/mod.rs:1-2]()

## Key Components

### Algorithms Module

The algorithms module provides utilities for basic NLP operations:

1. **Sentence Splitter (StnSplit)**: Splits text into sentences with configurable options for handling different punctuation types and languages.

2. **Word Hook (Hook)**: Provides functionality to match words in text, often used in conjunction with segmentation tasks.

3. **Graph Algorithms**: Includes implementations of algorithms like Eisner's algorithm for dependency parsing and Viterbi decoding for sequence labeling.

#### Sentence Splitting Example

```python
from ltp_extension.algorithms import StnSplit

splitter = StnSplit()
# Configure options
splitter.use_zh = True  # Use Chinese rules
splitter.use_en = True  # Use English rules

# Split text into sentences
sentences = splitter.split("这是一个句子。This is another sentence.")

# Batch processing with multi-threading
batch_sentences = splitter.batch_split(["第一段文本。", "第二段文本。"], threads=4)
```

Sources: [python/extension/src/stnsplit.rs:1-136](), [python/extension/src/lib.rs:62-68]()

### Perceptron Module

The perceptron module contains the machine learning models and trainers for various NLP tasks:

1. **Models**: Base model class and specialized implementations for CWS, POS, and NER tasks.

2. **Trainers**: Training infrastructure for perceptron models with configurable parameters.

3. **Algorithms**: Implementation of different perceptron algorithm variants (Average Perceptron, Passive-Aggressive).

The following table summarizes the available model types and their corresponding functionalities:

| Model Type | Description | Primary Task | Input | Output |
|------------|-------------|--------------|-------|--------|
| CWSModel | Chinese Word Segmentation | Split Chinese text into words | Raw text | Word list |
| POSModel | Part-of-Speech Tagging | Assign POS tags to words | Word list | POS tag list |
| NERModel | Named Entity Recognition | Identify named entities | Word list + POS tags | Entity tags |

Sources: [python/extension/src/perceptron/trainer.rs:1-342](), [python/extension/ltp_extension/perceptron/perceptron.pyi:1-464]()

## Model Training and Prediction Pipeline

```mermaid
graph TD
    subgraph "Training Process"
        TrainData["Training Data"]
        TrainerInit["Initialize Trainer"]
        LoadTrain["Load Training Data"]
        LoadEval["Load Evaluation Data"]
        Train["Train Model"]
        EvalModel["Evaluate Model"]
        SaveModel["Save Model"]
    end
    
    subgraph "Prediction Process"
        LoadModel["Load Model"]
        TextInput["Text Input"]
        CWS["Word Segmentation"]
        POS["POS Tagging"]
        NER["Named Entity Recognition"]
        Output["Structured Output"]
    end
    
    TrainData --> LoadTrain
    TrainerInit --> LoadTrain
    LoadTrain --> LoadEval
    LoadEval --> Train
    Train --> EvalModel
    EvalModel --> SaveModel
    
    SaveModel --> LoadModel
    TextInput --> CWS
    CWS --> POS
    POS --> NER
    NER --> Output
    LoadModel --> CWS
    LoadModel --> POS
    LoadModel --> NER
```

Sources: [python/extension/src/perceptron/trainer.rs:251-337](), [python/extension/ltp_extension/perceptron/perceptron.pyi:383-457]()

## Parallelism Management

The extension package includes sophisticated parallelism management to optimize performance while ensuring safety in multi-process environments:

1. **Configurable Parallelism**: Control parallel execution through the `LTP_EXTENSION_PARALLELISM` environment variable.

2. **Fork Safety**: Automatically detects and manages parallelism when processes are forked to prevent deadlocks.

3. **Conditional Parallelism**: Uses the `maybe_par_iter` pattern to conditionally use parallel or serial execution.

### Fork Handling Implementation

When using multiprocessing in Python, process forking can cause deadlocks if parallelism is active. The extension package detects fork events and responds appropriately:

```python
# Example of how fork safety works (pseudocode)
# In reality this is handled internally by ltp_extension

import os
from ltp_extension.perceptron import CWSModel

# Initialize model (uses parallelism internally)
model = CWSModel.load("model.bin")

# When process is forked
pid = os.fork()
if pid == 0:
    # Child process - parallelism is automatically disabled if needed
    # to prevent deadlocks
    result = model.predict("测试文本")
```

Sources: [python/extension/src/lib.rs:26-46](), [python/extension/src/utils/parallelism.rs:1-197]()

## Build System

The Extension Package uses Maturin, a build system for Rust-based Python extensions, to compile the Rust code and build Python wheels. The package configuration is defined in `pyproject.toml`.

Sources: [python/extension/pyproject.toml:1-52]()

## Usage Examples

### Basic Model Loading and Prediction

```python
from ltp_extension.perceptron import CWSModel, POSModel, NERModel

# Load models
cws_model = CWSModel.load("cws_model.bin")
pos_model = POSModel.load("pos_model.bin")
ner_model = NERModel.load("ner_model.bin")

# Text processing pipeline
text = "语言技术平台是一个中文自然语言处理工具包。"
words = cws_model.predict(text)
pos_tags = pos_model.predict(words)
entities = ner_model.predict(words, pos_tags)

# Batch processing
texts = ["第一个句子。", "第二个句子。"]
batch_words = cws_model.batch_predict(texts, parallelism=True)
```

### Training a New Model

```python
from ltp_extension.perceptron import CWSTrainer, Algorithm

# Initialize trainer
trainer = CWSTrainer()
trainer.algorithm = Algorithm("AP", 8)  # Average Perceptron with 8 threads
trainer.epoch = 10
trainer.verbose = True

# Load data
trainer.load_train_data("train.txt")
trainer.load_eval_data("dev.txt")

# Train and evaluate
model = trainer.train()
precision, recall, f1 = trainer.eval(model)
print(f"F1 Score: {f1}")

# Save the model
model.save("new_model.bin")
```

Sources: [python/extension/ltp_extension/perceptron/perceptron.pyi:13-393](), [python/extension/src/perceptron/trainer.rs:312-337]()

## Integration with Full LTP Pipeline

The Extension Package is designed to work seamlessly with the main LTP interface. This interface allows users to use either the neural implementations or the legacy Rust implementations based on their performance and accuracy requirements.

```mermaid
graph LR
    subgraph "LTP Interface"
        LTP["LTP Class"]
        Factory["LTP Factory"]
        Pipeline["Pipeline"]
    end
    
    subgraph "Implementation Options"
        Neural["Neural Implementation"]
        Legacy["Legacy Implementation"]
    end
    
    subgraph "Extension Package"
        ExtensionModule["ltp_extension"]
        PerceptronModels["Perceptron Models"]
    end
    
    LTP --> Factory
    Factory --> Neural
    Factory --> Legacy
    Legacy --> ExtensionModule
    ExtensionModule --> PerceptronModels
    Neural --> Pipeline
    Legacy --> Pipeline
```

Sources: [python/extension/src/lib.rs:47-90]()

## Summary

The LTP Extension Package provides an efficient bridge between Python code and high-performance Rust implementations of NLP algorithms. It offers optimized implementations of fundamental NLP tasks like Chinese Word Segmentation, Part-of-Speech Tagging, and Named Entity Recognition through a perceptron-based approach. The package includes sophisticated handling of parallelism and process forking for robustness in production environments.

---

# Page: Interface Package

# Interface Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interface/docs/conf.py](python/interface/docs/conf.py)
- [python/interface/docs/index.rst](python/interface/docs/index.rst)
- [python/interface/ltp/__init__.py](python/interface/ltp/__init__.py)
- [python/interface/ltp/interface.py](python/interface/ltp/interface.py)
- [python/interface/ltp/legacy.py](python/interface/ltp/legacy.py)
- [python/interface/ltp/mixin.py](python/interface/ltp/mixin.py)
- [python/interface/ltp/nerual.py](python/interface/ltp/nerual.py)
- [python/interface/setup.py](python/interface/setup.py)

</details>



The Interface Package is the primary user-facing API layer of the Language Technology Platform (LTP). This package provides a unified entry point to access both neural and legacy implementations of LTP, hiding implementation details while offering consistent interfaces. It serves as a convenient abstraction that allows users to easily integrate Chinese language processing capabilities into their applications.

For detailed information about the underlying implementations that this interface accesses, see [Python Implementation](#4) and [Rust Implementation](#3).

## Architecture Overview

The Interface Package is structured around a factory pattern that returns the appropriate implementation based on user preferences and available models. It acts as a bridge between user applications and the underlying neural or legacy language processing components.

```mermaid
graph TD
    subgraph "Interface Package"
        LTP_Factory["LTP Factory Function"]
        Interface["interface.py"]
    end

    subgraph "Implementations"
        Neural["LTP_neural class (nerual.py)"]
        Legacy["LTP_legacy class (legacy.py)"]
    end

    subgraph "Shared Components"
        ModelHub["ModelHubMixin"]
        LTPOutput["LTPOutput"]
    end

    LTP_Factory --> Neural
    LTP_Factory --> Legacy
    Neural --> ModelHub
    Legacy --> ModelHub
    Neural --> LTPOutput
    Legacy --> LTPOutput
    Interface --> LTP_Factory
    
    User(["User Application"]) --> LTP_Factory
```

Sources: [python/interface/ltp/interface.py](), [python/interface/ltp/nerual.py](), [python/interface/ltp/legacy.py](), [python/interface/ltp/mixin.py]()

## The Factory Function

The `LTP` factory function is the main entry point for users. It determines which implementation to return based on the model configuration and handles model loading from local paths or the Hugging Face Hub.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Factory as "LTP Factory Function"
    participant HFHub as "Hugging Face Hub"
    participant Config as "Config Parser"
    participant Neural as "LTP_neural"
    participant Legacy as "LTP_legacy"
    
    User->>Factory: LTP("LTP/small")
    Factory->>HFHub: Download config.json
    HFHub-->>Factory: Return config
    Factory->>Config: Parse config
    Config-->>Factory: config["neural"]?
    
    alt neural = True
        Factory->>Neural: _from_pretrained()
        Neural->>HFHub: Download model weights
        HFHub-->>Neural: Return weights
        Neural-->>Factory: Return initialized model
    else neural = False
        Factory->>Legacy: _from_pretrained()
        Legacy->>HFHub: Download model weights
        HFHub-->>Legacy: Return weights
        Legacy-->>Factory: Return initialized model
    end
    
    Factory-->>User: Return appropriate LTP instance
```

Sources: [python/interface/ltp/interface.py:12-140]()

The LTP factory function ([python/interface/ltp/interface.py:13-140]()) accepts the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| pretrained_model_name_or_path | str | Model identifier on Hugging Face or local path |
| force_download | bool | Whether to force re-download of model files |
| proxies | Dict | Proxy configuration for downloads |
| use_auth_token | str | Authentication token for private models |
| cache_dir | str | Custom cache directory for downloaded models |
| local_files_only | bool | Whether to use only local files without downloading |

The function performs these key steps:
1. Parses the model identifier and optional revision
2. Locates or downloads the configuration file
3. Determines whether to use neural or legacy implementation based on config
4. Delegates to the appropriate implementation's `_from_pretrained` method

Sources: [python/interface/ltp/interface.py:13-140]()

## Neural Implementation

The neural implementation (`LTP_neural`) provides high-accuracy language processing using deep learning models based on PyTorch. It supports all LTP tasks including word segmentation, POS tagging, NER, semantic role labeling, and dependency parsing.

```mermaid
classDiagram
    class LTP {
        +model: LTPModule
        +tokenizer
        +hook: Hook
        +cws_vocab: List[str]
        +pos_vocab: List[str]
        +ner_vocab: List[str]
        +dep_vocab: List[str]
        +sdp_vocab: List[str]
        +srl_vocab: List[str]
        +pipeline()
        +add_word()
        +add_words()
    }
    
    class BaseModule {
        +device
        +to()
        +eval()
        +train()
    }
    
    class ModelHubMixin {
        +from_pretrained()
        +download()
    }
    
    BaseModule <|-- LTP
    ModelHubMixin <|-- LTP
```

Sources: [python/interface/ltp/nerual.py:33-557]()

The neural implementation has several key components:

1. **Task-specific vocabularies** - Stored as class attributes like `cws_vocab`, `pos_vocab`, etc.
2. **Neural model** - The underlying `LTPModule` from the `ltp_core` package
3. **Post-processing methods** - Task-specific methods like `_cws_post`, `_pos_post`, etc.
4. **Word hook mechanism** - For customizing segmentation

Sources: [python/interface/ltp/nerual.py:33-557]()

## Legacy Implementation

The legacy implementation (`LTP_legacy`) provides high-performance language processing using models implemented in Rust. It supports a subset of LTP tasks: word segmentation, POS tagging, and NER.

```mermaid
classDiagram
    class LTP {
        +cws_model: CWSModel
        +pos_model: POSModel
        +ner_model: NERModel
        +hook: Hook
        +pipeline()
        +add_word()
        +add_words()
        +enable_type_cut()
        +enable_type_concat()
        +disable_rule()
    }
    
    class ModelHubMixin {
        +from_pretrained()
        +download()
    }
    
    ModelHubMixin <|-- LTP
```

Sources: [python/interface/ltp/legacy.py:13-186]()

The legacy implementation has these key components:

1. **Task-specific models** - Instances of Rust-based models from `ltp_extension.perceptron`
2. **Word hook mechanism** - For customizing segmentation
3. **Language rule customization** - Methods to enable or disable specific segmentation rules

Sources: [python/interface/ltp/legacy.py:13-186]()

## Unified Pipeline API

Both implementations expose a consistent pipeline API for processing text, making them interchangeable from the user's perspective.

```mermaid
graph LR
    subgraph "Input Options"
        RawText["Raw Text"]
        SegmentedText["Pre-Segmented Text"]
    end
    
    subgraph "Pipeline"
        CWS["Chinese Word Segmentation"]
        POS["Part-of-Speech Tagging"]
        NER["Named Entity Recognition"]
        SRL["Semantic Role Labeling*"]
        DEP["Dependency Parsing*"]
        SDP["Semantic Dependency Parsing*"]
    end
    
    subgraph "Output"
        LTPOutput["LTPOutput (Dictionary-like)"]
        TupleOutput["Tuple Output"]
    end
    
    RawText --> CWS
    SegmentedText --> POS
    CWS --> POS
    POS --> NER
    NER --> SRL
    SRL --> DEP
    DEP --> SDP
    
    Pipeline --> LTPOutput
    Pipeline --> TupleOutput
    
    style SRL fill:#eee,stroke:#333
    style DEP fill:#eee,stroke:#333
    style SDP fill:#eee,stroke:#333
```
*Tasks marked with asterisk (*) are only available in the neural implementation

Sources: [python/interface/ltp/nerual.py:97-227](), [python/interface/ltp/legacy.py:70-118]()

The pipeline API accepts these parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| inputs | str or List[str] | Input text or batch of texts |
| tasks | List[str] | Tasks to perform (default: all available) |
| raw_format | bool | Whether to return raw labels or processed entities |
| return_dict | bool | Whether to return dictionary (True) or tuple (False) |

Sources: [python/interface/ltp/nerual.py:97-227](), [python/interface/ltp/legacy.py:70-118]()

## Shared Components

### ModelHubMixin

The `ModelHubMixin` class provides functionality for loading models from the Hugging Face Hub. Both implementations extend this mixin to inherit model loading capabilities.

Key methods in `ModelHubMixin`:
- `download()` - Downloads files from Hugging Face Hub
- `from_pretrained()` - Class method that handles finding and loading model files
- `_from_pretrained()` - Abstract method that implementations must define

Sources: [python/interface/ltp/mixin.py:14-167]()

### Common Customization APIs

Both implementations provide consistent APIs for customizing word segmentation:

```python
# Adding custom words to improve segmentation
ltp.add_word("姆去拿")  # Add a single word
ltp.add_words(["姆去拿", "外衣"])  # Add multiple words
```

The legacy implementation offers additional rule customization:

```python
# Only available in legacy implementation
ltp.enable_type_cut("digit", "alpha")  # Force cut between digit and alpha types
ltp.enable_type_concat("digit", "alpha")  # Force combine digit and alpha types
ltp.disable_rule("digit", "alpha")  # Disable specific rules
```

Sources: [python/interface/ltp/nerual.py:59-68](), [python/interface/ltp/legacy.py:29-56]()

## Package Structure

The Interface Package consists of these main files:

| File | Purpose |
|------|---------|
| interface.py | Contains the LTP factory function |
| nerual.py | Contains the neural implementation |
| legacy.py | Contains the legacy implementation |
| mixin.py | Contains shared model hub functionality |
| __init__.py | Exports the LTP factory function |

Sources: [python/interface/ltp/__init__.py](), [python/interface/ltp/interface.py](), [python/interface/ltp/nerual.py](), [python/interface/ltp/legacy.py](), [python/interface/ltp/mixin.py]()

## Usage Examples

### Basic Example

```python
from ltp import LTP

# Load a small pretrained model
ltp = LTP("LTP/small")

# Process a sentence with multiple tasks
result = ltp("他叫汤姆去拿外衣。")
print(result.cws)  # ['他', '叫', '汤姆', '去', '拿', '外衣', '。']
print(result.pos)  # ['r', 'v', 'nh', 'v', 'v', 'n', 'wp']
print(result.ner)  # [('Nh', '汤姆', 2, 2)]

# Process with specific tasks only
result = ltp("他叫汤姆去拿外衣。", tasks=["cws", "pos"])
print(result.cws)  # ['他', '叫', '汤姆', '去', '拿', '外衣', '。'] 
print(result.pos)  # ['r', 'v', 'nh', 'v', 'v', 'n', 'wp']

# Return as tuple instead of dictionary-like object
cws, pos = ltp("他叫汤姆去拿外衣。", tasks=["cws", "pos"], return_dict=False)
```

### Batch Processing

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Process a batch of sentences
results = ltp(["他叫汤姆去拿外衣。", "台湾是中国领土不可分割的一部分。"])
print(results.cws[0])  # ['他', '叫', '汤姆', '去', '拿', '外衣', '。']
print(results.cws[1])  # ['台湾', '是', '中国', '领土', '不可分割', '的', '一部分', '。']
```

### Using Legacy Implementation

```python
from ltp import LTP

# Explicitly select the legacy implementation for better performance
ltp = LTP("LTP/legacy")

# Use parallelism for better performance
words, pos, ner = ltp("他叫汤姆去拿外衣。", parallelism=True).to_tuple()
```

Sources: [python/interface/ltp/nerual.py:559-571](), [python/interface/ltp/legacy.py:166-181]()

## Conclusion

The Interface Package provides a unified, easy-to-use API for Chinese language processing that abstracts away the complexity of the underlying implementations. It allows users to seamlessly switch between the high-accuracy neural models and the high-performance legacy models based on their specific needs.

---

# Page: Algorithm Implementations

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/extension/src/hook.rs](python/extension/src/hook.rs)
- [python/extension/src/perceptron/specialization/cws.rs](python/extension/src/perceptron/specialization/cws.rs)
- [python/extension/src/perceptron/specialization/ner.rs](python/extension/src/perceptron/specialization/ner.rs)
- [python/extension/src/perceptron/specialization/pos.rs](python/extension/src/perceptron/specialization/pos.rs)
- [python/extension/src/perceptron/trainer.rs](python/extension/src/perceptron/trainer.rs)
- [python/extension/src/stnsplit.rs](python/extension/src/stnsplit.rs)

</details>



This page documents the key algorithm implementations in the Language Technology Platform (LTP), focusing on the specific algorithms used for various Natural Language Processing (NLP) tasks and their implementation details across both Python and Rust. For information about the general Python interface structure, see [Interface Package](#4.3).

## Core Algorithm Overview

LTP implements two parallel approaches for NLP tasks:

1. **Legacy approach**: Perceptron-based algorithms implemented in Rust for efficiency
2. **Neural approach**: Neural network-based implementations in Python using PyTorch

The following diagram illustrates how these implementations relate to each other:

```mermaid
graph TD
    subgraph "Python Interface Layer"
        PyAPI["Python API"]
    end
    
    subgraph "Algorithm Implementations"
        PerceptronImpl["Perceptron Implementations"]
        NeuralImpl["Neural Implementations"]
        
        PerceptronImpl --> |"CWS"|CWS_P["CWSModel"]
        PerceptronImpl --> |"POS"|POS_P["POSModel"]
        PerceptronImpl --> |"NER"|NER_P["NERModel"]
        
        NeuralImpl --> |"CWS"|CWS_N["Neural CWS"]
        NeuralImpl --> |"POS"|POS_N["Neural POS"]
        NeuralImpl --> |"NER"|NER_N["Neural NER"]
        NeuralImpl --> |"SRL"|SRL_N["Neural SRL"]
        NeuralImpl --> |"DEP"|DEP_N["Neural DEP"]
        NeuralImpl --> |"SDP"|SDP_N["Neural SDP"]
        
        Utilities --> Hook["Hook (Dictionary-based)"]
        Utilities --> StnSplit["StnSplit (Sentence Splitting)"]
    end
    
    subgraph "Implementation Languages"
        Python["Python Implementation"]
        Rust["Rust Implementation"]
    end
    
    PyAPI --> PerceptronImpl
    PyAPI --> NeuralImpl
    PyAPI --> Utilities
    
    PerceptronImpl --> Rust
    NeuralImpl --> Python
    Utilities --> Rust
```

Sources: [python/extension/src/perceptron/specialization/cws.rs](), [python/extension/src/perceptron/specialization/pos.rs](), [python/extension/src/perceptron/specialization/ner.rs]()

## Perceptron Algorithm Implementation

The perceptron algorithm is used in the legacy implementation for CWS, POS, and NER tasks. These are implemented in Rust for performance and exposed to Python through bindings.

### Perceptron Training and Inference Flow

```mermaid
graph TD
    subgraph "Training Process"
        TrainData["Training Data"]
        TrainAlgo["Training Algorithm (PA/AP/CW)"]
        ModelBuild["Model Building"]
        Evaluation["Evaluation"]
        
        TrainData --> TrainAlgo
        TrainAlgo --> ModelBuild
        ModelBuild --> Evaluation
    end
    
    subgraph "Inference Process"
        InputText["Input Text"]
        FeatureExtraction["Feature Extraction"]
        Prediction["Prediction"]
        Output["Output Labels"]
        
        InputText --> FeatureExtraction
        FeatureExtraction --> Prediction
        Prediction --> Output
    end
    
    subgraph "Model Components"
        WeightVector["Weight Vector"]
        FeatureDefinitions["Feature Definitions"]
        TaskLabels["Task-specific Labels"]
        
        WeightVector <--> Prediction
        FeatureDefinitions <--> FeatureExtraction
        TaskLabels <--> Prediction
    end
    
    ModelBuild --> WeightVector
    ModelCompress["Model Compression"] --> WeightVector
```

Sources: [python/extension/src/perceptron/trainer.rs]()

### Perceptron Algorithm Parameters

The perceptron algorithm implementations share common parameters across all task types:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `epoch` | Number of training iterations | varies |
| `shuffle` | Whether to shuffle training data | `true` |
| `verbose` | Whether to display progress | `true` |
| `eval_threads` | Number of threads for evaluation | varies |
| `compress` | Whether to compress the model | `true` |
| `ratio` | Compression ratio | varies |
| `threshold` | Feature pruning threshold | varies |

Sources: [python/extension/src/perceptron/trainer.rs:62-276]()

### Task-Specific Perceptron Models

#### Chinese Word Segmentation (CWS)

The CWS perceptron model uses a character-based approach with the following tagging scheme:

- `S`: Single character forming a word
- `B`: Beginning of a multi-character word
- `M`: Middle of a multi-character word
- `E`: End of a multi-character word

The CWS model also includes specialized functionality for handling different character types:

```mermaid
graph LR
    subgraph "Character Types"
        Digit["Digit (e.g., 0-9)"]
        Roman["Roman (e.g., A-Z, a-z)"]
        Hiragana["Hiragana"]
        Katakana["Katakana"]
        Kanji["Kanji/Hanzi"]
        Other["Other characters"]
    end
    
    subgraph "Custom Rules"
        TypeCut["Force Type Cut"]
        TypeConcat["Force Type Concat"]
    end
    
    CharType["Character Type Detection"] --> TypeCut
    CharType --> TypeConcat
    
    TypeCut --> FeatureWeight["Feature Weights"]
    TypeConcat --> FeatureWeight
    FeatureWeight --> Prediction["CWS Prediction"]
```

Sources: [python/extension/src/perceptron/specialization/cws.rs:11-199]()

The CWS implementation provides methods to customize segmentation behavior by adding rules for how to handle transitions between different character types. For example:

- `enable_type_cut(a, b)`: Forces a word boundary between characters of types `a` and `b`
- `enable_type_concat(a, b)`: Forces characters of types `a` and `b` to stay in the same word
- `disable_type_rule(a, b)`: Removes any custom rule between character types

Sources: [python/extension/src/perceptron/specialization/cws.rs:77-124]()

#### Part-of-Speech Tagging (POS)

The POS perceptron model takes segmented words as input and assigns POS tags based on surrounding context features. The model supports any tag set defined during training.

Sources: [python/extension/src/perceptron/specialization/pos.rs:11-108]()

#### Named Entity Recognition (NER)

The NER perceptron model takes both segmented words and their POS tags as input and identifies named entities using a similar perceptron approach.

Sources: [python/extension/src/perceptron/specialization/ner.rs:11-119]()

## Utility Algorithms

### Hook Algorithm (Dictionary-based Word Recognition)

The Hook algorithm provides dictionary-based word recognition for custom vocabulary. It can be used to enhance segmentation results by adding domain-specific terms.

```mermaid
graph TD
    subgraph "Hook Implementation"
        WordDict["Custom Word Dictionary"]
        AddWord["Add Word (with frequency)"]
        HookFunc["Hook Function"]
        
        AddWord --> WordDict
        WordDict --> HookFunc
    end
    
    Input["Input Sentence"] --> HookFunc
    SegmentedWords["Segmented Words"] --> HookFunc
    HookFunc --> EnhancedSegmentation["Enhanced Segmentation"]
```

Sources: [python/extension/src/hook.rs:1-33]()

The Hook algorithm allows:
- Adding custom words with optional frequency information
- Integrating these words into segmentation results

### Sentence Splitting Algorithm

The `StnSplit` algorithm implements sentence boundary detection with configurable options for handling different punctuation types and language-specific features.

```mermaid
graph TD
    subgraph "StnSplit Configuration"
        Options["Split Options"]
        ZhOption["Chinese Punctuation"]
        EnOption["English Punctuation"]
        BracketOption["Bracket Handling"]
        QuoteOption["Quote Handling"]
    end
    
    subgraph "Split Function"
        Split["Single Text Split"]
        BatchSplit["Batch Splitting (Parallel)"]
    end
    
    Options --> ZhOption
    Options --> EnOption
    Options --> BracketOption
    Options --> QuoteOption
    
    ZhOption --> Split
    EnOption --> Split
    BracketOption --> Split
    QuoteOption --> Split
    
    Split --> Sentences["Output Sentences"]
    BatchSplit --> Sentences
```

Sources: [python/extension/src/stnsplit.rs:1-136]()

The `StnSplit` algorithm offers these configurable options:
- `use_zh`: Whether to use Chinese punctuation for splitting
- `use_en`: Whether to use English punctuation for splitting
- `bracket_as_entity`: Whether to treat content in brackets as a single entity
- `zh_quote_as_entity`: Whether to treat content in Chinese quotes as a single entity
- `en_quote_as_entity`: Whether to treat content in English quotes as a single entity

## Algorithm Integration

In the LTP system, the implementations described above are made available through the Python interface layer. The system is designed to allow using either the legacy (perceptron-based) or neural implementations independently, or combining them in a pipeline.

```mermaid
graph LR
    subgraph "Python Interface"
        Factory["LTP Factory"]
    end
    
    subgraph "Algorithm Selection"
        Legacy["Legacy (Perceptron)"]
        Neural["Neural Networks"]
    end
    
    Factory --> Legacy
    Factory --> Neural
    
    Legacy --> CWS_Legacy["CWS (Rust)"]
    Legacy --> POS_Legacy["POS (Rust)"]
    Legacy --> NER_Legacy["NER (Rust)"]
    
    Neural --> CWS_Neural["CWS (Python)"]
    Neural --> POS_Neural["POS (Python)"]
    Neural --> NER_Neural["NER (Python)"]
    Neural --> SRL_Neural["SRL (Python)"]
    Neural --> DEP_Neural["DEP (Python)"]
    Neural --> SDP_Neural["SDP (Python)"]
    
    subgraph "Pipeline Construction"
        Pipeline["NLP Pipeline"]
    end
    
    CWS_Legacy --> Pipeline
    POS_Legacy --> Pipeline
    NER_Legacy --> Pipeline
    CWS_Neural --> Pipeline
    POS_Neural --> Pipeline
    NER_Neural --> Pipeline
    SRL_Neural --> Pipeline
    DEP_Neural --> Pipeline
    SDP_Neural --> Pipeline
```

The integration of these algorithms allows LTP to provide a comprehensive Chinese NLP solution that balances performance and accuracy across various tasks.

---

# Page: Building and Package Distribution

# Building and Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ltp-core-publish.yml](.github/workflows/ltp-core-publish.yml)
- [.github/workflows/ltp-extension-publish.yml](.github/workflows/ltp-extension-publish.yml)
- [.github/workflows/ltp-publish.yml](.github/workflows/ltp-publish.yml)
- [.ruff.toml](.ruff.toml)
- [python/core/ltp_core/datamodules/components/conllu.py](python/core/ltp_core/datamodules/components/conllu.py)
- [python/core/pyproject.toml](python/core/pyproject.toml)
- [python/extension/Cargo.toml](python/extension/Cargo.toml)
- [python/extension/pyproject.toml](python/extension/pyproject.toml)
- [python/interface/examples/server.py](python/interface/examples/server.py)
- [python/interface/pyproject.toml](python/interface/pyproject.toml)
- [rust/ltp/Cargo.toml](rust/ltp/Cargo.toml)

</details>



This document explains how the Language Technology Platform (LTP) is built, packaged, and distributed. It covers the build process for both Rust and Python components, package creation, and distribution mechanisms.

## Package Structure Overview

LTP consists of multiple packages that work together to provide Chinese natural language processing capabilities. Understanding this structure is essential for the build and distribution process.

```mermaid
graph TD
    subgraph "Package Structure"
        rustltp["rust/ltp (Rust crate)"]
        extension["python/extension (Rust->Python bindings)"]
        core["python/core (Neural models)"]
        interface["python/interface (User API)"]
    end

    rustltp --> extension
    extension --> interface
    core --> interface
```

Sources: [rust/ltp/Cargo.toml:1-73](), [python/extension/Cargo.toml:1-39](), [python/extension/pyproject.toml:1-52]()

## Rust Package Building

The core of LTP is implemented in Rust, which provides high-performance implementations of various NLP algorithms.

### Main Rust Crate

The `rust/ltp` crate is the foundation of the system, implementing core algorithms such as perceptron models for word segmentation, part-of-speech tagging, and named entity recognition.

```mermaid
graph LR
    subgraph "rust/ltp Package"
        main["Main Library"]
        features["Feature Flags"]
        examples["Examples"]
    end
    
    features -->|Enables| main
    main --> examples
    
    subgraph "Feature Flags"
        chartype["char-type"]
        crosschar["cross-char"]
        nearchar["near-char-type"]
        parallel["parallel (rayon)"]
        serialization["serialization (serde)"]
    end
```

Build the Rust crate using Cargo:

```
cd rust/ltp
cargo build --release
```

To build with specific features:

```
cargo build --release --features "parallel serialization"
```

Sources: [rust/ltp/Cargo.toml:1-73]()

## Python Package Building

LTP provides Python packages for ease of use and integration with the Python ecosystem. There are three main Python packages:

1. `ltp_extension`: Rust bindings to Python
2. `ltp_core`: Neural model implementations
3. `ltp`: Main user interface 

### Python Extension Package

The extension package provides Python bindings for the Rust implementation using PyO3, enabling Python code to call high-performance Rust functions.

```mermaid
graph TD
    subgraph "Extension Building Process"
        cargo["Cargo.toml"]
        pyproject["pyproject.toml"]
        maturin["Maturin Build Tool"]
        wheels["Platform-specific Wheels"]
        sdist["Source Distribution"]
    end
    
    cargo --> maturin
    pyproject --> maturin
    maturin --> wheels
    maturin --> sdist
```

Build the extension package using Maturin:

```
cd python/extension
pip install maturin
maturin build --release
```

This creates platform-specific wheels in the `target/wheels` directory.

Sources: [python/extension/Cargo.toml:1-39](), [python/extension/pyproject.toml:1-52](), [.github/workflows/ltp-extension-publish.yml:1-154]()

### Python Core Package

The core package implements neural models for NLP tasks using PyTorch and Transformers.

Build the core package using standard Python build tools:

```
cd python/core
pip wheel --no-deps -w dist .
```

Sources: [python/core/pyproject.toml:1-75](), [.github/workflows/ltp-core-publish.yml:1-45]()

### Python Interface Package

The interface package provides a unified API for users to access both the Rust and neural implementations.

Build the interface package:

```
cd python/interface
pip wheel --no-deps -w dist .
```

Sources: [python/interface/pyproject.toml:1-75](), [.github/workflows/ltp-publish.yml:1-47]()

## Cross-Platform Compilation

LTP supports multiple platforms and architectures, with automated builds for:

```mermaid
graph TD
    subgraph "Platform Support"
        linux["Linux"]
        windows["Windows"]
        macos["macOS"]
    end
    
    subgraph "CPU Architectures"
        x86_64["x86_64"]
        x86["x86"]
        aarch64["aarch64 (ARM64)"]
        armv7["armv7"]
        s390x["s390x"]
        ppc64le["ppc64le"]
    end
    
    linux --> x86_64
    linux --> x86
    linux --> aarch64
    linux --> armv7
    linux --> s390x
    linux --> ppc64le
    
    windows --> x86_64
    windows --> x86
    
    macos --> x86_64
    macos --> aarch64
```

The extension package uses cross-compilation with Maturin to build wheels for all supported platforms from a single environment.

Sources: [.github/workflows/ltp-extension-publish.yml:14-124]()

## Package Distribution

LTP packages are distributed through PyPI (Python Package Index), making them easily installable with pip.

### PyPI Distribution Workflow

```mermaid
flowchart TB
    build["Build Packages"]
    upload["Upload to PyPI"]
    install["User Installation"]
    
    build -->|"twine upload"| upload
    upload -->|"pip install ltp"| install
    
    subgraph "Package Build Jobs"
        rustExt["Build Rust Extension"]
        pyCore["Build Python Core"]
        pyInterface["Build Python Interface"]
    end
    
    rustExt --> build
    pyCore --> build
    pyInterface --> build
```

The distribution process is automated using GitHub Actions workflows:

1. **LTP Extension Publish**: Builds and publishes the Rust extension package to PyPI
2. **LTP Core Publish**: Builds and publishes the core neural package to PyPI
3. **LTP Publish**: Builds and publishes the main interface package to PyPI

These workflows are triggered manually or on release creation.

Sources: [.github/workflows/ltp-extension-publish.yml:1-154](), [.github/workflows/ltp-core-publish.yml:1-45](), [.github/workflows/ltp-publish.yml:1-47]()

## Development Installation

For development purposes, you can install the packages directly from the repository:

```
# Install Rust extension for development
cd python/extension
pip install -e .

# Install core package for development
cd python/core
pip install -e .

# Install interface package for development
cd python/interface
pip install -e .
```

## Continuous Integration

The repository uses GitHub Actions for continuous integration:

1. Building packages for all supported platforms
2. Running tests
3. Publishing releases to PyPI

This ensures that the packages are always buildable and compatible across platforms.

Sources: [.github/workflows/ltp-extension-publish.yml:1-154](), [.github/workflows/ltp-core-publish.yml:1-45](), [.github/workflows/ltp-publish.yml:1-47]()

## Server Deployment

LTP can be deployed as a web service using FastAPI:

```
pip install fastapi uvicorn
uvicorn server:app
```

The server exposes an API endpoint that accepts Chinese text and returns processed NLP results.

Sources: [python/interface/examples/server.py:1-126]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/interface/README.md](python/interface/README.md)
- [python/interface/docs/quickstart.rst](python/interface/docs/quickstart.rst)
- [python/interface/examples/issues.py](python/interface/examples/issues.py)
- [python/interface/examples/simple.py](python/interface/examples/simple.py)
- [python/interface/ltp/generic.py](python/interface/ltp/generic.py)
- [python/interface/utils/upload_models.py](python/interface/utils/upload_models.py)
- [rust/ltp-cffi/src/model.rs](rust/ltp-cffi/src/model.rs)

</details>



This document provides comprehensive instructions on how to use the Language Technology Platform (LTP) for Chinese natural language processing tasks. It covers installation, basic usage patterns, available NLP tasks, and advanced features. For information about LTP's architecture and design principles, see [System Architecture](#2).

## Installation

LTP can be installed using pip with the following methods:

```bash
# Method 1: Using Tsinghua mirror (recommended for users in China)
# 1. Install PyTorch and Transformers dependencies
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple torch transformers
# 2. Install LTP
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple ltp ltp-core ltp-extension

# Method 2: Change to Tsinghua mirror globally, then install
# 1. Set global mirror
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
# 2. Install dependencies and LTP
pip install torch transformers
pip install ltp ltp-core ltp-extension
```

If you encounter any errors, try reinstalling using the commands above. If issues persist, please file a GitHub issue.

Sources: [README.md:66-78]()

## Model Selection and Loading

LTP provides multiple model variants offering different trade-offs between accuracy and speed:

| Model | CWS | POS | NER | SRL | DEP | SDP | Speed (sent/s) | Description |
|-------|-----|-----|-----|-----|-----|-----|---------------|-------------|
| Base | 98.7 | 98.5 | 95.4 | 80.6 | 89.5 | 75.2 | 39.12 | Most accurate neural model |
| Base1 | 99.22 | 98.73 | 96.39 | 79.28 | 89.57 | 76.57 | — | Specialized model |
| Base2 | 99.18 | 98.69 | 95.97 | 79.49 | 90.19 | 76.62 | — | Specialized model |
| Small | 98.4 | 98.2 | 94.3 | 78.4 | 88.3 | 74.7 | 43.13 | Good balance of speed and accuracy |
| Tiny | 96.8 | 97.1 | 91.6 | 70.9 | 83.8 | 70.1 | 53.22 | Fastest neural model |
| Legacy | 97.93 | 98.41 | 94.28 | — | — | — | 21,581.48 | Perceptron-based, extremely fast (16 threads) |

To load a model:

```python
import torch
from ltp import LTP

# Load a neural model (default is "small")
ltp = LTP("LTP/small")  # Options: "LTP/base", "LTP/small", "LTP/tiny"

# Alternatively, load a local model
# ltp = LTP("/path/to/your/model")  # Path should contain config.json and other model files

# Move model to GPU if available
if torch.cuda.is_available():
    ltp.to("cuda")

# Load legacy model for faster processing
legacy_ltp = LTP("LTP/legacy")
```

Sources: [README.md:84-96](), [README.md:146-158]()

## LTP Architecture and Pipeline

LTP's architecture organizes NLP tasks in a processing pipeline, with data flowing from basic tasks like word segmentation to more complex ones like dependency parsing.

```mermaid
graph LR
    Input["Chinese Text Input"] --> CWS["Chinese Word Segmentation (cws)"]
    CWS --> POS["Part-of-Speech Tagging (pos)"]
    POS --> NER["Named Entity Recognition (ner)"]
    NER --> SRL["Semantic Role Labeling (srl)"]
    SRL --> DEP["Dependency Parsing (dep)"]
    DEP --> SDP["Semantic Dependency Parsing (sdp)"]
    SDP --> SDPG["Semantic Dependency Graph (sdpg)"]
    
    subgraph "LTP Pipeline Flow"
        CWS
        POS
        NER
        SRL
        DEP
        SDP
        SDPG
    end
```

The model types and their supported tasks:

```mermaid
graph TB
    subgraph "LTP_Implementation_Types"
        Neural["Neural Implementation (PyTorch)"]
        Legacy["Legacy Implementation (Rust)"]
    end
    
    subgraph "LTP_Tasks"
        CWS["Chinese Word Segmentation (cws)"]
        POS["Part-of-Speech Tagging (pos)"]
        NER["Named Entity Recognition (ner)"]
        SRL["Semantic Role Labeling (srl)"]
        DEP["Dependency Parsing (dep)"]
        SDP["Semantic Dependency Parsing (sdp)"]
        SDPG["Semantic Dependency Graph (sdpg)"]
    end
    
    Neural --> CWS
    Neural --> POS
    Neural --> NER
    Neural --> SRL
    Neural --> DEP
    Neural --> SDP
    Neural --> SDPG
    
    Legacy --> CWS
    Legacy --> POS
    Legacy --> NER
```

Sources: [README.md:42-51]()

## Basic Usage

The main interface to LTP is the `pipeline` method, which processes text through a series of NLP tasks:

```python
# Process text with all available tasks
output = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner", "srl", "dep", "sdp", "sdpg"]
)

# Access results using attribute notation
print(output.cws)  # Word segmentation results
print(output.pos)  # Part-of-speech tagging results

# Alternative access methods
print(output[0])       # Same as output.cws
print(output['cws'])   # Same as output.cws

# Convert to tuple format for unpacking
cws, pos, ner = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner"]
).to_tuple()
```

Sources: [README.md:98-114](), [python/interface/ltp/generic.py:66-69]()

## Available Tasks

LTP supports the following NLP tasks:

### 1. Sentence Splitting

Split text into sentences:

```python
from ltp import StnSplit

splitter = StnSplit()
splitter.use_en = False  # Disable English sentence splitting

# Split a single text
sents = splitter.split("汤姆生病了。他去了医院。")
# Returns: ["汤姆生病了。", "他去了医院。"]

# Split multiple texts
sents = StnSplit().batch_split(["他叫汤姆去拿外衣。", "汤姆生病了。他去了医院。"])
# Returns: ["他叫汤姆去拿外衣。", "汤姆生病了。", "他去了医院。"]
```

Sources: [python/interface/examples/simple.py:5-24](), [python/interface/docs/quickstart.rst:22-42]()

### 2. Chinese Word Segmentation (CWS)

Divides Chinese text into words:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])
print(output.cws)
# Output: [['他', '叫', '汤姆', '去', '拿', '外衣', '。']]
```

Sources: [python/interface/docs/quickstart.rst:55-68]()

### 3. Part-of-Speech Tagging (POS)

Assigns part-of-speech tags to each word:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos"])
print(output.pos)
# Output: [['r', 'v', 'nh', 'v', 'v', 'n', 'wp']]
```

Note: POS tagging requires word segmentation results, so include "cws" in the tasks list.

Sources: [python/interface/docs/quickstart.rst:70-83]()

### 4. Named Entity Recognition (NER)

Identifies and classifies named entities:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"])
print(output.ner)
```

Note: NER requires both word segmentation and POS tagging results.

Sources: [python/interface/docs/quickstart.rst:84-98]()

### 5. Semantic Role Labeling (SRL)

Identifies the semantic roles of words in a sentence:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "srl"])
print(output.srl)
```

Sources: [python/interface/docs/quickstart.rst:100-112]()

### 6. Dependency Parsing (DEP)

Analyzes the grammatical structure of sentences:

```python
from ltp import LTP

ltp = LTP("LTP/small")
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "dep"])
print(output.dep)
```

Note: In dependency syntax, the virtual node ROOT occupies position 0, so node indices start from 1.

Sources: [python/interface/docs/quickstart.rst:114-128]()

### 7. Semantic Dependency Parsing (SDP/SDPG)

Analyzes the semantic structure of sentences in tree (SDP) or graph (SDPG) format:

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Semantic Dependency Tree
output_tree = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "sdp"])
print(output_tree.sdp)

# Semantic Dependency Graph
output_graph = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "sdpg"])
print(output_graph.sdpg)
```

Note: Like dependency parsing, indices start from 1.

Sources: [python/interface/docs/quickstart.rst:130-158]()

## Advanced Usage

### Custom Word Dictionary

LTP allows you to add custom words to improve word segmentation:

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Add a single word
ltp.add_word("汤姆去", freq=2)

# Add multiple words
ltp.add_words(["外套", "外衣"], freq=2)

# Process text with custom dictionary
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])
print(output.cws)
```

Sources: [README.md:98-101](), [python/interface/examples/simple.py:45]()

### Processing Already Segmented Text

If your text is already segmented, you can skip the CWS task:

```python
from ltp import LTP

ltp = LTP("LTP/small")

# Already segmented text
segmented_text = [["他", "叫", "汤姆", "去", "拿", "外衣", "。"]]

# Skip CWS task
result = ltp.pipeline(
    segmented_text,
    tasks=["pos", "ner", "srl", "dep", "sdp"],
)
```

Sources: [python/interface/examples/simple.py:59-69]()

### Using the Legacy Model

The legacy model provides significantly faster processing for CWS, POS, and NER tasks:

```python
from ltp import LTP

ltp = LTP("LTP/legacy")

# Process text with the legacy model
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"])

# Access results
cws, pos, ner = output.to_tuple()  # Convert to tuple format
```

Sources: [python/interface/examples/simple.py:27-36](), [README.md:106-114]()

### GPU Acceleration

To use GPU acceleration with neural models:

```python
import torch
from ltp import LTP

ltp = LTP("LTP/small")

# Move model to GPU
if torch.cuda.is_available():
    ltp.to("cuda")
```

Sources: [README.md:93-96](), [python/interface/examples/simple.py:42-43]()

## Downloading and Using Models

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LTP as "LTP Class"
    participant HF as "Huggingface Hub"
    participant Local as "Local Storage"
    
    User->>LTP: LTP("LTP/small")
    alt Model specified by repository name
        LTP->>HF: Request model from "LTP/small"
        HF-->>LTP: Download model files
    else Model specified by local path
        LTP->>Local: Load from "path/to/model"
        Local-->>LTP: Read model files
    end
    LTP-->>User: Return initialized LTP instance
    
    User->>LTP: pipeline(["text"], tasks=["cws"])
    LTP-->>User: Return LTPOutput with results
```

You can download models in several ways:

```bash
# Using git-lfs
git lfs install
git clone https://huggingface.co/LTP/base  # or small, tiny, legacy, etc.

# Using SSH
git lfs install
git clone git@hf.co:LTP/base

# Downloading compressed archives
wget http://39.96.43.154/ltp/v4/base.tgz
tar -zxvf base.tgz -C base
```

Then use the downloaded model:

```python
from ltp import LTP

# Specify the path to the downloaded model
# The path should contain config.json
ltp = LTP("path/to/base")
```

Sources: [README.md:158-185](), [python/interface/utils/upload_models.py:6-28]()

## LTP Server

LTP provides a simple web service wrapper using Tornado:

```bash
pip install ltp tornado
python utils/server.py serve
```

Sources: [python/interface/docs/quickstart.rst:160-169]()

## Multilingual Support

LTP can handle multilingual text including Korean and English mixed with Chinese:

```python
from ltp import LTP

ltp = LTP("LTP/small")
result = ltp.pipeline(
    ["他叫汤姆去拿外衣。", "韓語：한국의 단오"],
    tasks=["cws", "pos", "ner"]
)
print(result.cws)
```

Sources: [python/interface/examples/simple.py:48-49]()

## Implementation Details

LTP is implemented using both Python (neural models based on PyTorch) and Rust (legacy perceptron-based models). The legacy models provide much faster processing speeds and are appropriate for high-throughput applications where maximum accuracy is not required.

```mermaid
graph TD
    subgraph "LTP_Implementation_Details"
        subgraph "Neural_Models"
            PyTorch["PyTorch Backend"]
            Transformers["Transformers Library"]
            NeuralLTP["Neural LTP Models"]
            PyTorch --> NeuralLTP
            Transformers --> NeuralLTP
        end
        
        subgraph "Legacy_Models"
            Perceptron["Perceptron Algorithm"]
            RustCore["Rust Core Implementation"]
            Legacy["Legacy LTP Models"]
            Perceptron --> Legacy
            RustCore --> Legacy
        end
        
        subgraph "LTP_API"
            Pipeline["Pipeline Interface"]
            ModelLoading["Model Loading"]
            TaskExecution["Task Execution"]
        end
        
        NeuralLTP --> Pipeline
        Legacy --> Pipeline
        ModelLoading --> Pipeline
        Pipeline --> TaskExecution
    end
```

The legacy model implementation is available through Python bindings but is actually implemented in Rust for high performance.

Sources: [rust/ltp-cffi/src/model.rs:11-16](), [README.md:42-51]()

## Limitations and Considerations

1. The legacy model only supports CWS, POS, and NER tasks
2. Neural models support all tasks but are slower
3. Neural models require more memory and benefit from GPU acceleration
4. Some tasks are dependent on others (e.g., NER requires POS tagging)

Sources: [README.md:42-51]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ltp-core-publish.yml](.github/workflows/ltp-core-publish.yml)
- [.github/workflows/ltp-extension-publish.yml](.github/workflows/ltp-extension-publish.yml)
- [.github/workflows/ltp-publish.yml](.github/workflows/ltp-publish.yml)
- [README.md](README.md)
- [python/interface/README.md](python/interface/README.md)
- [python/interface/examples/server.py](python/interface/examples/server.py)

</details>



This page provides detailed instructions for installing the Language Technology Platform (LTP), a comprehensive Chinese Natural Language Processing toolkit. This guide covers all necessary steps to set up LTP on various operating systems and architectures, including dependencies and verification.

For usage instructions after installation, please see [Basic Usage](#6.2).

## System Architecture Overview

Before diving into installation, it's helpful to understand LTP's package structure:

```mermaid
graph TD
    subgraph "LTP Package Structure"
        ltp["ltp - Main Interface"]
        ltp_core["ltp-core - Neural Models"]
        ltp_extension["ltp-extension - Rust Bindings"]
    end
    
    subgraph "External Dependencies"
        torch["PyTorch"]
        transformers["Transformers"]
    end
    
    ltp --> ltp_core
    ltp --> ltp_extension
    ltp_core --> torch
    ltp_core --> transformers
```

Sources: [README.md:7-8](), [python/interface/README.md:7-8]()

## System Requirements

LTP is compatible with the following systems:

| Operating System | Supported Architectures                        |
|------------------|------------------------------------------------|
| Linux            | x86_64, x86, aarch64, armv7, s390x, ppc64le    |
| Windows          | x64, x86                                       |
| macOS            | x86_64, aarch64 (Apple Silicon)                |

Python requirements:
- Python 3.9 or higher
- PyTorch
- Transformers

Sources: [.github/workflows/ltp-extension-publish.yml:15-124]()

## Installation Methods

### Standard Installation via PyPI

The simplest way to install LTP is through the Python Package Index (PyPI):

```bash
# 1. Install dependencies
pip install torch transformers

# 2. Install LTP packages
pip install ltp ltp-core ltp-extension
```

This installs all three components of LTP:
- `ltp`: Main interface package
- `ltp-core`: Neural model implementations
- `ltp-extension`: Rust implementation bindings

Sources: [README.md:65-79](), [python/interface/README.md:65-79]()

### Installation using Chinese Mirrors

If you're in China or experiencing slow download speeds, using the Tsinghua University PyPI mirror is recommended:

```bash
# Method 1: Specify mirror for this installation only
# 1. Install dependencies with Tsinghua mirror
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple torch transformers
# 2. Install LTP with Tsinghua mirror
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple ltp ltp-core ltp-extension

# Method 2: Set global mirror then install
# 1. Set Tsinghua as default PyPI source
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
# 2. Install dependencies
pip install torch transformers
# 3. Install LTP
pip install ltp ltp-core ltp-extension
```

Sources: [README.md:65-79](), [python/interface/README.md:65-79]()

### Installation from Source

For development purposes or to use the latest unreleased features, you can install LTP from source:

```bash
# Clone the repository
git clone https://github.com/HIT-SCIR/ltp.git
cd ltp

# Build wheel packages
make bdist

# Install the built packages
pip install dist/ltp-*.whl
pip install dist/ltp_core-*.whl
pip install dist/ltp_extension-*.whl
```

Sources: [python/interface/README.md:187-191]()

## Installation Process Flow

The following diagram illustrates the complete installation process:

```mermaid
flowchart TD
    start["Start Installation"] --> check_deps["Check Dependencies"]
    check_deps --> has_deps{"Has PyTorch &\nTransformers?"}
    
    has_deps -->|No| install_deps["Install Dependencies\npip install torch transformers"]
    install_deps --> install_ltp
    
    has_deps -->|Yes| install_ltp["Install LTP Packages\npip install ltp ltp-core ltp-extension"]
    
    install_ltp --> verify["Verify Installation"]
    
    verify --> check_import{"Can import LTP?"}
    check_import -->|No| troubleshoot["Troubleshoot Installation"]
    check_import -->|Yes| download_models["Download Pre-trained Models"]
    
    download_models --> test_pipeline["Test LTP Pipeline"]
    
    test_pipeline --> end["Installation Complete"]
```

Sources: [README.md:62-115](), [python/interface/README.md:62-115]()

## Installing Pre-trained Models

After installing the packages, you'll need pre-trained models to use LTP effectively. Models are automatically downloaded from Hugging Face the first time you use them, but you can also download them manually:

### Automatic Download (Default)

```python
from ltp import LTP

# Models will be automatically downloaded from Hugging Face
ltp = LTP("LTP/small")  # Small model
# or
ltp = LTP("LTP/base")   # Base model
# or
ltp = LTP("LTP/tiny")   # Tiny model
# or
ltp = LTP("LTP/legacy") # Legacy model (fastest, perceptron-based)
```

### Manual Download

If you prefer to download the models manually or are in an environment without internet access:

```bash
# Using git-lfs (recommended for Hugging Face models)
git lfs install
git clone https://huggingface.co/LTP/base

# OR using wget for compressed archive
wget http://39.96.43.154/ltp/v4/base.tgz
mkdir -p base
tar -zxvf base.tgz -C base
```

Then load the local model:

```python
from ltp import LTP
ltp = LTP("path/to/base")  # Path to downloaded model directory
```

Sources: [README.md:158-185](), [python/interface/README.md:158-185]()

## Available Pre-trained Models

LTP offers several pre-trained models with different speed/accuracy tradeoffs:

| Model | Word Segmentation | POS Tagging | NER | SRL | Dependency Parsing | Semantic Dependency | Speed (sentences/sec) |
|-------|-------------------|-------------|-----|-----|-------------------|-------------------|----------------------|
| Base  | 98.7              | 98.5        | 95.4| 80.6| 89.5              | 75.2              | 39.12                |
| Base1 | 99.22             | 98.73       |96.39|79.28| 89.57             | 76.57             | -                    |
| Base2 | 99.18             | 98.69       |95.97|79.49| 90.19             | 76.62             | -                    |
| Small | 98.4              | 98.2        | 94.3| 78.4| 88.3              | 74.7              | 43.13                |
| Tiny  | 96.8              | 97.1        | 91.6| 70.9| 83.8              | 70.1              | 53.22                |
| Legacy| 97.93             | 98.41       |94.28| -   | -                 | -                 | 21,581.48 (16 threads)|

Sources: [README.md:146-159](), [python/interface/README.md:144-155]()

## Verifying Installation

To verify that LTP is installed correctly, run the following simple test:

```python
import torch
from ltp import LTP

# Initialize LTP with the small model
ltp = LTP("LTP/small")

# Move model to GPU if available
if torch.cuda.is_available():
    ltp.to("cuda")

# Test a simple sentence
test_sentence = ["他叫汤姆去拿外衣。"]
result = ltp.pipeline(test_sentence, tasks=["cws", "pos", "ner"])

# Print results
print(result.cws)  # Word segmentation
print(result.pos)  # Part-of-speech tagging
print(result.ner)  # Named entity recognition
```

Expected output should show segmented words, part-of-speech tags, and any recognized named entities.

Sources: [README.md:83-115](), [python/interface/README.md:83-111]()

## Server Installation

LTP can also be deployed as a server using FastAPI and Uvicorn:

```bash
# Install server dependencies
pip install fastapi uvicorn

# Run the server
uvicorn server:app
```

The example server implementation can be found in [python/interface/examples/server.py:1-126]().

Sources: [python/interface/examples/server.py:5-10]()

## Troubleshooting

Common installation issues and their solutions:

1. **Package dependency conflicts**:
   If you encounter dependency errors, try installing the packages in sequence:
   ```bash
   pip install torch
   pip install transformers
   pip install ltp-core
   pip install ltp-extension
   pip install ltp
   ```

2. **Wheel installation errors**:
   If you encounter errors with wheel installation, ensure you have the latest pip:
   ```bash
   pip install --upgrade pip
   ```

3. **Missing models**:
   If models fail to download automatically, download them manually and specify the path:
   ```python
   ltp = LTP("/path/to/downloaded/model")
   ```

4. **CUDA compatibility issues**:
   Ensure your PyTorch installation is compatible with your CUDA version.

If you continue to experience issues, please report them on the [GitHub repository](https://github.com/HIT-SCIR/ltp).

Sources: [README.md:80-82](), [python/interface/README.md:80-82]()

## Cross-Platform Installation Details

The following diagram shows how LTP components work across different platforms:

```mermaid
graph TD
    subgraph "Installation Components"
        python_install["Python Packages Installation"]
        rust_binding["Rust Bindings Installation"]
        model_download["Model Download"]
    end
    
    subgraph "Platform Support"
        linux["Linux Platforms"]
        windows["Windows Platforms"]
        macos["macOS Platforms"]
    end
    
    python_install -->|"pip install ltp ltp-core"| linux
    python_install -->|"pip install ltp ltp-core"| windows
    python_install -->|"pip install ltp ltp-core"| macos
    
    rust_binding -->|"pip install ltp-extension"| linux
    rust_binding -->|"pip install ltp-extension"| windows
    rust_binding -->|"pip install ltp-extension"| macos
    
    model_download -->|"Automatic or Manual"| linux
    model_download -->|"Automatic or Manual"| windows
    model_download -->|"Automatic or Manual"| macos
    
    subgraph "Architecture Support" 
        linux -->|"x86_64, x86, aarch64, armv7, s390x, ppc64le"| linux_arch["Linux Architectures"]
        windows -->|"x64, x86"| windows_arch["Windows Architectures"]
        macos -->|"x86_64, aarch64"| macos_arch["macOS Architectures"]
    end
```

Sources: [.github/workflows/ltp-extension-publish.yml:15-124]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/interface/README.md](python/interface/README.md)
- [python/interface/docs/quickstart.rst](python/interface/docs/quickstart.rst)
- [python/interface/examples/issues.py](python/interface/examples/issues.py)
- [python/interface/examples/simple.py](python/interface/examples/simple.py)
- [python/interface/ltp/generic.py](python/interface/ltp/generic.py)
- [python/interface/utils/upload_models.py](python/interface/utils/upload_models.py)
- [rust/ltp-cffi/src/model.rs](rust/ltp-cffi/src/model.rs)

</details>



This page provides a guide to the basic usage of the Language Technology Platform (LTP), focusing on how to use the system for natural language processing of Chinese text. For information about more advanced usage patterns and customization options, see [Advanced Usage](#6.3). For complete API details, see [API Reference](#6.4).

## Installation

LTP can be installed via pip with its dependencies:

```bash
# Option 1: Default installation
pip install torch transformers
pip install ltp ltp-core ltp-extension

# Option 2: Using Tsinghua mirror (recommended for users in China)
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple torch transformers
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple ltp ltp-core ltp-extension
```

If you encounter any installation issues, try reinstalling using the commands above. If problems persist, report them in the GitHub issues.

Sources: [README.md:65-81]()

## LTP Architecture and Pipeline

LTP provides a modular architecture with two implementation options:

**LTP Implementation Architecture**

```mermaid
graph LR
    subgraph "User Interface"
        A["LTP Class"]
    end
    
    subgraph "Implementation Options"
        B["Neural Models"]
        C["Legacy Models"]
    end
    
    subgraph "NLP Tasks"
        D["CWS (Word Segmentation)"]
        E["POS (Part-of-Speech Tagging)"]
        F["NER (Named Entity Recognition)"]
        G["SRL (Semantic Role Labeling)"]
        H["DEP (Dependency Parsing)"]
        I["SDP (Semantic Dependency)"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    C --> D
    C --> E
    C --> F
```

* **Neural Implementation**: Provides higher accuracy across all 6 NLP tasks
* **Legacy Implementation**: Provides significantly faster speed but only supports 3 basic tasks (CWS, POS, NER)

Sources: [README.md:43-52]()

## Loading Models

LTP provides several pre-trained models with different size/accuracy/speed tradeoffs:

| Model | Word Segmentation | POS Tagging | NER | SRL | Dependency Parsing | Semantic Dependency | Speed (sent/s) |
|-------|-------------------|-------------|-----|-----|-------------------|-------------------|--------------|
| Base  | 98.7 | 98.5 | 95.4 | 80.6 | 89.5 | 75.2 | 39.12 |
| Small | 98.4 | 98.2 | 94.3 | 78.4 | 88.3 | 74.7 | 43.13 |
| Tiny  | 96.8 | 97.1 | 91.6 | 70.9 | 83.8 | 70.1 | 53.22 |
| Legacy | 97.93 | 98.41 | 94.28 | N/A | N/A | N/A | 21581.48* |

\* Legacy speed measured with 16 threads

Load a model in Python with:

```python
from ltp import LTP

# Load from Hugging Face (default)
ltp = LTP("LTP/small")  # Uses the Small model

# Or load from local path
ltp = LTP("/path/to/model")  # Path should contain config.json and other model files
```

Sources: [README.md:89-91](), [README.md:144-158]()

## Using the Pipeline API

The `pipeline()` method is the primary interface for processing text with LTP:

**LTP Data Flow**

```mermaid
graph TD
    A["Input Chinese Text"] --> B["LTP.pipeline()"]
    B --> C["Tasks Selection"]
    C --> D["CWS (Word Segmentation)"]
    D --> E["POS (Part-of-Speech)"]
    E --> F["NER (Named Entity)"]
    F --> G["SRL (Semantic Role)"]
    G --> H["DEP (Dependency)"]
    H --> I["SDP (Semantic Dependency)"]
    I --> J["LTPOutput Object"]
    J --> K["Access Results (.cws, .pos, etc.)"]
```

Basic usage example:

```python
import torch
from ltp import LTP

ltp = LTP("LTP/small")

# Optional: Move to GPU for faster processing
if torch.cuda.is_available():
    ltp.to("cuda")

# Run the pipeline with all tasks
output = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner", "srl", "dep", "sdp", "sdpg"]
)

# Access results
print(output.cws)  # Word segmentation
print(output.pos)  # Part-of-speech tagging
print(output.ner)  # Named entity recognition
```

Sources: [README.md:84-107](), [python/interface/examples/simple.py:39-57]()

### Task Selection

You can select specific tasks to run in the pipeline:

```python
# Only run word segmentation
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])

# Run word segmentation and POS tagging
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos"])
```

If you have pre-segmented text, you can skip the word segmentation task:

```python
# Using already segmented text
segmented_text = [["他", "叫", "汤姆", "去", "拿", "外衣", "。"]]
result = ltp.pipeline(
    segmented_text, 
    tasks=["pos", "ner", "srl", "dep", "sdp"]
)
```

Sources: [python/interface/examples/simple.py:59-69]()

### Result Formats

LTP provides results in an `LTPOutput` object (defined in [python/interface/ltp/generic.py:72-80]()), with attributes for each task:

```python
# Access as object attributes (recommended)
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"])
print(result.cws)  # Word segmentation results
print(result.pos)  # Part-of-speech tagging results
print(result.ner)  # Named entity recognition results

# Dictionary-style access
print(result["cws"])  # Same as result.cws

# Convert to tuple for unpacking
cws, pos, ner = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner"]
).to_tuple()
```

Sources: [README.md:104-110](), [python/interface/ltp/generic.py:67-69]()

## Individual NLP Tasks

### Sentence Splitting

The `StnSplit` utility can split text into sentences before processing:

```python
from ltp import StnSplit

spliter = StnSplit()
spliter.use_en = False  # Disable English sentence splitting

# Split a single text
sents = spliter.split("汤姆生病了。他去了医院。")
# Result: ["汤姆生病了。", "他去了医院。"]

# Batch splitting multiple texts
sents = StnSplit().batch_split(["他叫汤姆去拿外衣。", "汤姆生病了。他去了医院。"])
# Result: ["他叫汤姆去拿外衣。", "汤姆生病了。", "他去了医院。"]
```

Sources: [python/interface/examples/simple.py:5-24](), [python/interface/docs/quickstart.rst:22-42]()

### Word Segmentation (CWS)

Chinese word segmentation splits text into words:

```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])
print(result.cws)
# Output: [['他', '叫', '汤姆', '去', '拿', '外衣', '。']]
```

Sources: [python/interface/docs/quickstart.rst:55-68]()

### Part-of-Speech Tagging (POS)

POS tagging assigns grammatical categories to words:

```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos"])
print(result.pos)
# Output: [['r', 'v', 'nh', 'v', 'v', 'n', 'wp']]
```

Sources: [python/interface/docs/quickstart.rst:70-83]()

### Named Entity Recognition (NER)

NER identifies entities like persons, organizations, and locations:

```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "pos", "ner"])
print(result.ner)
# Output: Entity tags with BIO format
```

Sources: [python/interface/docs/quickstart.rst:84-97]()

### Semantic Role Labeling (SRL)

SRL identifies the predicate-argument structure:

```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "srl"])
print(result.srl)
# Output: Semantic roles for predicates and their arguments
```

Sources: [python/interface/docs/quickstart.rst:100-111]()

### Dependency Parsing (DEP)

Dependency parsing analyzes the grammatical structure of sentences:

```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "dep"])
print(result.dep)
# Output: Dependency relations between words
```

Note: In dependency parsing results, the ROOT node occupies position 0, so actual word indices start from 1.

Sources: [python/interface/docs/quickstart.rst:114-127]()

### Semantic Dependency Parsing

LTP offers two forms of semantic dependency parsing:

Tree form (hierarchical structure):
```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "sdp"])
print(result.sdp)
# Output: Semantic dependency tree
```

Graph form (potentially cyclic structure):
```python
result = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws", "sdpg"])
print(result.sdpg)
# Output: Semantic dependency graph
```

Sources: [python/interface/docs/quickstart.rst:130-158]()

## Additional Features

### Using Legacy Implementation

The legacy implementation (Rust-based perceptron) is significantly faster but only supports the three basic tasks:

```python
ltp = LTP("LTP/legacy")
result = ltp.pipeline(
    ["他叫汤姆去拿外衣。"], 
    tasks=["cws", "pos", "ner"]
)

# Convert to tuple format
cws, pos, ner = result.to_tuple()
```

Note: When using the legacy implementation, the NER task requires the results of POS tagging, so make sure to include "pos" in your tasks list if you need NER.

Sources: [README.md:106-114](), [python/interface/examples/simple.py:27-36]()

### Custom Dictionary

You can add custom words to improve word segmentation:

```python
ltp = LTP("LTP/small")  # Works with both neural and legacy models

# Add a single word with frequency
ltp.add_word("汤姆去", freq=2)

# Add multiple words at once
ltp.add_words(["外套", "外衣"], freq=2)

# Process text with custom dictionary
output = ltp.pipeline(["他叫汤姆去拿外衣。"], tasks=["cws"])
```

Sources: [README.md:98-101](), [python/interface/examples/issues.py:18-45]()

### GPU Acceleration

For neural models, you can use GPU acceleration:

```python
import torch
from ltp import LTP

ltp = LTP("LTP/small")

# Move model to GPU if available
if torch.cuda.is_available():
    ltp.to("cuda")  # Modern approach
    # ltp.cuda()    # Legacy approach, still supported
```

Sources: [README.md:93-97](), [python/interface/examples/simple.py:42-43]()

### Batch Processing

Process multiple sentences at once for efficiency:

```python
# Batch processing with multiple sentences
result = ltp.pipeline(
    [
        "他叫汤姆去拿外衣。", 
        "树上停着一些小鸟。先飞走了19只，又飞走了15只。"
    ], 
    tasks=["cws", "pos", "ner"]
)

# Results will contain lists for each sentence
print(result.cws)  # List of word lists, one per sentence
```

Sources: [python/interface/examples/simple.py:48-51](), [python/interface/examples/issues.py:77]()

## Model Selection Guide

Choose a model based on your specific requirements:

- **Base models**: Highest accuracy, moderate speed
- **Small models**: Good balance of accuracy and speed (recommended default)
- **Tiny models**: Fastest neural models, lower accuracy but still usable
- **Legacy models**: Extremely fast for basic tasks, suitable when speed is critical

For most general-purpose applications, the Small model provides a good balance. If you only need basic tasks (CWS, POS, NER) and processing speed is critical, the Legacy model is recommended.

Sources: [README.md:144-158]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/extension/src/perceptron/model.rs](python/extension/src/perceptron/model.rs)

</details>



This document covers advanced usage scenarios and customization options for the Language Technology Platform (LTP). It extends beyond the [Basic Usage](#6.2) documentation, focusing on model customization, parallel processing, specialized models, and advanced configuration options. For API reference details, see the [API Reference](#6.4) page.

## Advanced Model Loading and Management

LTP provides flexible options for loading and managing different types of models (CWS, POS, NER) with various formats.

### Model Types and Selection

The LTP system supports multiple model types, each specialized for different NLP tasks:

```mermaid
graph TD
    subgraph "ModelType"
        Auto["ModelType.Auto"]
        CWS["ModelType.CWS"]
        POS["ModelType.POS"]
        NER["ModelType.NER"]
    end
    
    subgraph "EnumModel"
        EnumCWS["EnumModel::CWS"]
        EnumPOS["EnumModel::POS"]
        EnumNER["EnumModel::NER"]
    end
    
    Auto -->|"Auto-detection"| EnumCWS
    Auto -->|"Auto-detection"| EnumPOS
    Auto -->|"Auto-detection"| EnumNER
    CWS --> EnumCWS
    POS --> EnumPOS
    NER --> EnumNER
```

**Explicit Model Type Selection:**

```python
from ltp_extension.perceptron import Model, ModelType

# Auto-detection (default)
model = Model("path/to/model.bin")

# Explicitly specify model type
cws_model = Model("path/to/model.bin", ModelType("cws"))
pos_model = Model("path/to/model.bin", ModelType("pos"))
ner_model = Model("path/to/model.bin", ModelType("ner"))
```

Sources: [python/extension/src/perceptron/model.rs:11-36](), [python/extension/src/perceptron/model.rs:80-89]()

### Model Format Options

LTP supports multiple serialization formats with different trade-offs:

| Format       | Extension    | Advantages                 | Limitations                   |
|--------------|--------------|----------------------------|-------------------------------|
| AVRO Deflate | `.bin`       | Compact size, Fast loading | Not human-readable           |
| JSON         | `.json`      | Human-readable             | Larger size, No auto-detect  |

```python
# Load different formats
avro_model = Model("model.bin")    # AVRO format (default)
json_model = Model("model.json")   # JSON format

# Save in different formats
model.save("model.bin")    # Save as AVRO
model.save("model.json")   # Save as JSON
```

Sources: [python/extension/src/perceptron/model.rs:91-95](), [python/extension/src/perceptron/model.rs:152-166]()

## Model Specialization

The model specialization feature allows access to task-specific functionalities by converting a generic `Model` to a specialized type:

```mermaid
graph LR
    subgraph "PyModel"
        model["PyModel (Generic)"]
    end
    
    subgraph "Specialized Models"
        cws["PyCWSModel"]
        pos["PyPOSModel"]
        ner["PyNERModel"]
    end
    
    model -->|"specialize()"| cws
    model -->|"specialize()"| pos
    model -->|"specialize()"| ner
```

**Example:**

```python
from ltp_extension.perceptron import Model

# Load generic model
model = Model("path/to/model.bin")

# Specialize to get task-specific model
specialized = model.specialize()
# specialized will now be one of: PyCWSModel, PyPOSModel, or PyNERModel
```

Sources: [python/extension/src/perceptron/model.rs:133-149]()

## Single vs. Batch Processing

LTP handles both single instances and batches of text with different APIs and performance characteristics.

### Input Requirements by Model Type

Different model types expect different input formats:

```mermaid
graph TD
    subgraph "Input Requirements"
        CWS["CWSModel"]
        POS["POSModel"]
        NER["NERModel"]
        
        CWSIn["String (Raw Text)"]
        POSIn["List of Strings (Words)"]
        NERIn["List of Strings (Words) + List of Strings (POS Tags)"]
    end
    
    CWS --> CWSIn
    POS --> POSIn
    NER --> NERIn
```

**Single Prediction Examples:**

```python
# CWS model - takes raw text string
words = cws_model.predict("我爱北京天安门")

# POS model - takes list of words
tags = pos_model.predict(["我", "爱", "北京", "天安门"])

# NER model - takes list of words and list of POS tags
entities = ner_model.predict(
    ["我", "爱", "北京", "天安门"],
    ["r", "v", "ns", "ns"]
)
```

Sources: [python/extension/src/perceptron/model.rs:208-247]()

### Batch Processing

For processing multiple texts efficiently:

```python
# Batch processing for CWS
sentences = ["第一句话", "第二句话", "第三句话"]
results = cws_model.batch_predict(sentences)

# Batch processing for POS
word_batches = [["我", "爱", "北京"], ["今天", "天气", "好"]]
pos_results = pos_model.batch_predict(word_batches)

# Batch processing for NER
word_batches = [["我", "爱", "北京"], ["今天", "天气", "好"]]
pos_batches = [["r", "v", "ns"], ["t", "n", "a"]]
ner_results = ner_model.batch_predict(word_batches, pos_batches)
```

Sources: [python/extension/src/perceptron/model.rs:250-314]()

## Parallelism Control

LTP supports parallel processing for batch operations to improve performance on multi-core systems:

```mermaid
graph TD
    subgraph "Batch Processing Flow"
        Input["Input Batch"]
        ParCheck["Parallelism Enabled?"]
        SeqProc["Sequential Processing"]
        ParProc["Parallel Processing"]
        Output["Results"]
    end
    
    Input --> ParCheck
    ParCheck -->|"No"| SeqProc
    ParCheck -->|"Yes"| ParProc
    SeqProc --> Output
    ParProc --> Output
```

**Controlling Parallelism:**

```python
# Enable parallelism (default)
results = model.batch_predict(batch_texts, parallelism=True)

# Disable parallelism
results = model.batch_predict(batch_texts, parallelism=False)
```

This control is particularly useful when:
- Processing very large batches where memory usage is a concern
- Running on systems with limited CPU cores
- Debugging processing issues
- Ensuring deterministic behavior

Sources: [python/extension/src/perceptron/model.rs:168-206](), [python/extension/src/perceptron/model.rs:250-314]()

## Advanced Pipeline Configuration

LTP's pipeline architecture allows for flexible customization of the NLP processing flow:

```mermaid
graph LR
    Input["Input Text"]
    CWS["CWS (Segmentation)"]
    POS["POS (Tagging)"]
    NER["NER (Entity Recognition)"]
    SRL["SRL (Semantic Roles)"]
    DEP["DEP (Dependencies)"]
    SDP["SDP (Semantic Dependencies)"]
    Output["Results"]
    
    Input --> CWS
    CWS --> POS
    POS --> NER
    NER --> SRL
    SRL --> DEP
    DEP --> SDP
    SDP --> Output
    
    Input -.->|"Select tasks=['cws']"| CWS
    CWS -.->|"Select tasks=['cws']"| Output
    POS -.->|"Select tasks=['cws','pos']"| Output
    NER -.->|"Select tasks=['cws','pos','ner']"| Output
```

**Custom Task Selection:**

```python
from ltp import LTP

ltp = LTP()

# Run specific tasks only
cws_only = ltp.pipeline(texts, tasks=["cws"])
cws_pos = ltp.pipeline(texts, tasks=["cws", "pos"])
full = ltp.pipeline(texts, tasks=["cws", "pos", "ner", "srl", "dep", "sdp"])

# Start pipeline from a specific task (with pre-processed input)
pos_tagged = ltp.pipeline(segmented_texts, first_task="pos")
```

## Troubleshooting and Error Handling

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `Not Supported Model Type` | JSON format with `ModelType.Auto` | Explicitly specify model type |
| Type mismatch errors | Incorrect input format for model | Check the required input format for each model type |
| Memory issues with large batches | Excessive parallelism | Reduce batch size or disable parallelism |

**Error Handling Example:**

```python
try:
    model = Model("path/to/model.bin")
except Exception as e:
    if "Not Supported Model Type" in str(e):
        # Try explicit model types
        model = Model("path/to/model.bin", ModelType("cws"))
    else:
        # Handle other errors
        print(f"Error loading model: {e}")
```

Sources: [python/extension/src/perceptron/model.rs:100-127]()

## Performance Optimization

Strategies for maximizing LTP performance:

1. **Batch Processing**: Always process multiple inputs at once when possible
2. **Parallel Processing**: Enable parallelism for large batches
3. **Format Selection**: Use AVRO format for faster loading and smaller model size
4. **Memory Management**: Monitor memory usage and adjust batch sizes accordingly
5. **Task Selection**: Only run the tasks you need in the pipeline

## Integration with External Systems

For integrating LTP into larger applications:

```mermaid
graph TD
    subgraph "Application Architecture"
        App["Application"]
        TextProc["Text Processor"]
        LTP["LTP Integration"]
        Storage["Result Storage"]
    end
    
    subgraph "LTP Components"
        Loader["Model Loading"]
        Pipeline["LTP Pipeline"]
        BatchProc["Batch Processor"]
    end
    
    App --> TextProc
    TextProc --> LTP
    LTP --> Storage
    
    LTP --> Loader
    Loader --> Pipeline
    Pipeline --> BatchProc
```

**Integration Example:**

```python
from ltp import LTP
import multiprocessing

class NLPService:
    def __init__(self):
        self.ltp = LTP()
        self.queue = multiprocessing.Queue(maxsize=100)
        self.results = {}
        
    def process_async(self, text_id, text):
        """Queue text for processing"""
        self.queue.put((text_id, text))
        
    def worker(self):
        """Worker process to handle the queue"""
        batch = []
        batch_ids = []
        
        while True:
            # Collect batch
            if len(batch) < 32 and not self.queue.empty():
                text_id, text = self.queue.get()
                batch.append(text)
                batch_ids.append(text_id)
                continue
                
            # Process batch
            if batch:
                results = self.ltp.pipeline(batch)
                
                # Store results
                for i, text_id in enumerate(batch_ids):
                    self.results[text_id] = results[i]
                    
                batch = []
                batch_ids = []
```

This advanced usage guide should help you leverage the full capabilities of the LTP system. For detailed API information, refer to the [API Reference](#6.4).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interface/docs/conf.py](python/interface/docs/conf.py)
- [python/interface/docs/index.rst](python/interface/docs/index.rst)
- [python/interface/ltp/interface.py](python/interface/ltp/interface.py)
- [python/interface/ltp/mixin.py](python/interface/ltp/mixin.py)

</details>



This document provides detailed information about the Language Technology Platform (LTP) Python API. It covers the main interface functions, class structure, and usage patterns for programmatically interacting with LTP. For basic usage examples, please refer to [Basic Usage](#6.2). For customization options and advanced features, see [Advanced Usage](#6.3).

## Factory Function

The main entry point for using LTP is the `LTP()` factory function, which allows users to instantiate either a neural-based or legacy (Rust-based) implementation based on the model specified.

### LTP Factory Function

```mermaid
flowchart TD
    subgraph "LTP Factory Function"
        LTP["LTP()"]
        Config["Read config.json"]
        Neural["Return LTP_neural"]
        Legacy["Return LTP_legacy"]
    end
    
    LTP --> Config
    Config -- "config['neural'] == True" --> Neural
    Config -- "config['neural'] == False" --> Legacy
```

Sources: [python/interface/ltp/interface.py:13-140]()

### Signature and Parameters

The `LTP()` function serves as a factory that returns either a neural or legacy implementation instance based on the configuration:

```
LTP(
    pretrained_model_name_or_path="LTP/small",
    force_download=False,
    proxies=None,
    use_auth_token=None,
    cache_dir=None,
    local_files_only=False,
    **model_kwargs
) -> Union[LTP_legacy, LTP_neural]
```

Key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_model_name_or_path` | `str` | `"LTP/small"` | Model ID from HuggingFace Hub or local path |
| `force_download` | `bool` | `False` | Whether to force re-download of model files |
| `proxies` | `Dict[str, str]` | `None` | Proxy servers to use for downloads |
| `use_auth_token` | `str` | `None` | Token for accessing private models on HF Hub |
| `cache_dir` | `str` | `None` | Custom cache directory for downloaded models |
| `local_files_only` | `bool` | `False` | Whether to only use local files without downloading |
| `**model_kwargs` | | | Additional arguments passed to the model |

Sources: [python/interface/ltp/interface.py:13-84]()

## Model Hub Mixin

LTP uses a mixin-based approach for handling model loading from HuggingFace Hub or local files. The `ModelHubMixin` class provides the core functionality for loading pretrained models.

```mermaid
classDiagram
    class "ModelHubMixin" {
        +download() static
        +from_pretrained() classmethod
        +_from_pretrained() classmethod
    }
    
    class "LTP_neural" {
        +_from_pretrained() classmethod
        +segment()
        +pos()
        +ner()
        +srl()
        +dep()
        +sdp()
    }
    
    class "LTP_legacy" {
        +_from_pretrained() classmethod
        +segment()
        +pos()
        +ner()
    }
    
    ModelHubMixin <|-- LTP_neural
    ModelHubMixin <|-- LTP_legacy
```

Sources: [python/interface/ltp/mixin.py:14-167]()

### ModelHubMixin Methods

| Method | Description |
|--------|-------------|
| `download()` | Static method that downloads files from HuggingFace Hub |
| `from_pretrained()` | Loads a model from pretrained weights |
| `_from_pretrained()` | Abstract method implemented by subclasses to define custom loading logic |

Sources: [python/interface/ltp/mixin.py:22-167]()

## Model Instantiation Flow

The following diagram shows the process flow when instantiating an LTP model:

```mermaid
sequenceDiagram
    participant User
    participant "LTP()" as Factory
    participant "HuggingFace Hub" as HF
    participant "ModelHubMixin" as Mixin
    participant "LTP_neural/LTP_legacy" as Model
    
    User->>Factory: LTP(model_id)
    Factory->>HF: Download config.json
    HF-->>Factory: Return config
    Factory->>Factory: Read config["neural"]
    
    alt config["neural"] == True
        Factory->>Model: LTP_neural._from_pretrained()
    else config["neural"] == False
        Factory->>Model: LTP_legacy._from_pretrained()
    end
    
    Model->>Mixin: Inherit from_pretrained methods
    Model->>HF: Download model files
    HF-->>Model: Return model files
    Model->>Model: Initialize with downloaded weights
    Model-->>User: Return initialized model
```

Sources: [python/interface/ltp/interface.py:119-140](), [python/interface/ltp/mixin.py:141-167]()

## Available Models

The following predefined models are available through the HuggingFace Hub:

| Model ID | Type | Supported Tasks | Speed | 
|----------|------|-----------------|-------|
| `LTP/tiny` | Neural | CWS, POS, NER, SRL, DEP, SDP | Fast |
| `LTP/small` | Neural | CWS, POS, NER, SRL, DEP, SDP | Medium |
| `LTP/base` | Neural | CWS, POS, NER, SRL, DEP, SDP | Slow (High Accuracy) |
| `LTP/base1` | Neural | CWS, POS, NER, SRL, DEP, SDP | Slow (High Accuracy) |
| `LTP/base2` | Neural | CWS, POS, NER, SRL, DEP, SDP | Slow (High Accuracy) |
| `LTP/legacy` | Legacy (Rust) | CWS, POS, NER | Very Fast |

Sources: [python/interface/ltp/mixin.py:48-55](), [python/interface/ltp/interface.py:30-37]()

## Task Processing Pipeline

The following diagram illustrates the pipeline of NLP tasks available in LTP:

```mermaid
graph LR
    subgraph "LTP Processing Pipeline"
        input["Input Text"] --> cws["segment()"]
        cws --> pos["pos()"]
        pos --> ner["ner()"]
        ner --> srl["srl()"]
        srl --> dep["dep()"]
        dep --> sdp["sdp()"]
    end
    
    style cws stroke-dasharray: 5 5
    style pos stroke-dasharray: 5 5
    style ner stroke-dasharray: 5 5
    style srl stroke-dasharray: 5 5
    style dep stroke-dasharray: 5 5
    style sdp stroke-dasharray: 5 5
    
    subgraph "Legacy Model Capability"
        legacy_limit["Note: Legacy model only supports\nsegment(), pos(), and ner()"]
    end
```

## Neural vs Legacy Implementation

The LTP API provides two distinct implementations with different characteristics:

| Feature | Neural Implementation | Legacy Implementation |
|---------|----------------------|----------------------|
| Base Implementation | Python with PyTorch | Rust |
| Supported Tasks | All 6 (CWS, POS, NER, SRL, DEP, SDP) | 3 (CWS, POS, NER) |
| Accuracy | Higher | Lower |
| Speed | Slower | Much faster |
| Memory Usage | Higher | Lower |
| File Size | Larger | Smaller |
| Task Independence | Can run individual tasks directly | Tasks must run in sequence |

Sources: [python/interface/ltp/interface.py:30-37]()

## API Usage Examples

### Basic Model Instantiation

```python
from ltp import LTP

# Load a small neural model (default)
ltp = LTP()

# Load a specific model
ltp_tiny = LTP("LTP/tiny")
ltp_legacy = LTP("LTP/legacy")  # Fast but limited to CWS, POS, NER

# Use a specific revision
ltp_specific = LTP("LTP/small@v4.1.0")

# Load from local directory
ltp_local = LTP("./my_model_directory/")
```

### Text Processing

```python
from ltp import LTP

ltp = LTP()

# Input text
text = "语言技术平台是一个中文自然语言处理工具包。"

# Segment sentences into words
segments, _ = ltp.segment([text])

# Part-of-speech tagging
pos_tags, _ = ltp.pos(segments)

# Named entity recognition
ner_tags, _ = ltp.ner(segments, pos_tags)

# Only available in neural models:
if hasattr(ltp, 'srl'):
    # Semantic role labeling
    srl_results, _ = ltp.srl(segments, pos_tags)
    
    # Dependency parsing
    dep_results, _ = ltp.dep(segments, pos_tags)
    
    # Semantic dependency parsing
    sdp_results, _ = ltp.sdp(segments, pos_tags)
```

## Return Value Formats

Each task method returns a tuple of `(results, task_time)`:

| Method | Results Format | Description |
|--------|---------------|-------------|
| `segment()` | `List[List[str]]` | List of word lists per sentence |
| `pos()` | `List[List[str]]` | List of POS tags per word per sentence |
| `ner()` | `List[List[Tuple[str, int, int, str]]]` | Entity type, start index, end index, entity text per entity per sentence |
| `srl()` | `List[List[Tuple[int, int, str]]]` | Predicate index, argument index, role label per predicate per sentence |
| `dep()` | `List[List[Tuple[int, str]]]` | Head word index, relation type per word per sentence |
| `sdp()` | `List[List[Tuple[int, str]]]` | Head word index, semantic relation per word per sentence |

The second item in the returned tuple (`task_time`) represents the processing time in seconds.

## Advanced Configuration

When customizing model behavior, you can pass additional keyword arguments:

```python
# Set custom batch size
ltp = LTP(batch_size=32)

# Use GPU acceleration (neural models only)
ltp = LTP(device="cuda:0")

# Set specific language model
ltp = LTP(pretrained_model_name_or_path="LTP/small", 
          language_model="bert-base-chinese")
```

Sources: [python/interface/ltp/interface.py:22-83]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [python/extension/README.md](python/extension/README.md)
- [python/extension/examples/benchmark.py](python/extension/examples/benchmark.py)
- [python/extension/examples/benchmark2.py](python/extension/examples/benchmark2.py)
- [rust/ltp/README.md](rust/ltp/README.md)

</details>



## Purpose and Scope

This document provides comprehensive information about performance benchmarking in the Language Technology Platform (LTP). It covers benchmark methodologies, test environments, and performance comparisons between LTP implementations and other Chinese NLP tools. The focus is on both speed and accuracy metrics for individual tasks and pipeline workflows.

This page specifically addresses performance aspects. For information about the overall system architecture, see [System Architecture](#2).

## Benchmarking Environment

All benchmarks presented in this document were conducted under the following hardware and software conditions:

- **Hardware**: MacBook Pro (16-inch, 2019)
- **Processor**: 2.6 GHz six-core Intel Core i7
- **Memory**: 16 GB 2667 MHz DDR4
- **Software**: Python 3.10

All speed tests were performed on a standardized dataset of 33.85 MB containing 305,041 lines of text.

Sources: [rust/ltp/README.md:69-76](), [python/extension/README.md:45-52]()

## Benchmark Methodology

```mermaid
flowchart TD
    subgraph "Benchmarking Process"
        A["Data Preparation"]
        B["Model Loading"]
        C["Task Execution"]
        D["Performance Measurement"]
        E["Results Comparison"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Metrics Collected"
        M1["Speed (KB/s)"]
        M2["Accuracy (F1 Score)"]
        M3["Thread Scaling"]
    end
    
    D --> M1
    D --> M2
    D --> M3
```

LTP benchmarks utilize the following methodology:

1. **Test Datasets**: 
   - Standard datasets from the Second International Chinese Word Segmentation Bakeoff
   - Includes datasets from PKU (Peking University) and MSR (Microsoft Research)

2. **Metrics**:
   - **Speed**: Measured in KB/s of processed text
   - **Accuracy**: Measured using F1 scores on standard evaluation datasets
   - **Scalability**: Performance across different thread counts (1, 2, 4, 8, 16)

3. **Comparison Systems**:
   - Previous LTP version (LTP 3/pyltp)
   - Popular Chinese NLP tools (Jieba, Pkuseg, Thulac)

Sources: [python/extension/examples/benchmark.py:158-229](), [python/extension/examples/benchmark2.py:113-163]()

## Chinese Word Segmentation Benchmarks

Word segmentation is a fundamental task for Chinese NLP and represents a key performance indicator for the system.

### Speed and Accuracy Comparison

| Algorithm | Speed (KB/s) | PKU (F1) | MSR (F1) |
|-----------|--------------|----------|----------|
| Jieba | 982.49 | 81.8 | 81.3 |
| Pkuseg | 109.72 | 93.4 | 87.3 |
| Thulac | 48.13 | 94.0 | 87.9 |
| Thulac[Fast] | 1133.21 | *same as above* | *same as above* |
| LTP 3 (pyltp) | 451.20 | **95.3** | **88.3** |
| LTP legacy (1) | 1603.63 | 95.2 | 87.7 |
| LTP legacy (2) | 2869.42 | *same as above* | *same as above* |
| LTP legacy (4) | 4949.38 | *same as above* | *same as above* |
| LTP legacy (8) | 6803.88 | *same as above* | *same as above* |
| LTP legacy (16) | **7745.16** | *same as above* | *same as above* |

*Note: Numbers in parentheses represent thread count*

Key observations:
- LTP legacy implementation with 16 threads achieves the highest processing speed (7745.16 KB/s)
- LTP 3 maintains the highest accuracy scores on standard datasets
- The legacy implementation maintains comparable accuracy while significantly improving speed

Sources: [rust/ltp/README.md:80-101](), [python/extension/README.md:54-76]()

### Multi-threading Scaling for Word Segmentation

```mermaid
graph LR
    subgraph "CWS Performance Scaling by Thread Count"
        direction TB
        T1["1 Thread\n1603.63 KB/s"]
        T2["2 Threads\n2869.42 KB/s"]
        T4["4 Threads\n4949.38 KB/s"]
        T8["8 Threads\n6803.88 KB/s"]
        T16["16 Threads\n7745.16 KB/s"]
    end
    
    T1 --> T2 --> T4 --> T8 --> T16
```

The benchmark data demonstrates near-linear scaling up to 8 threads, with diminishing returns when using 16 threads. This indicates efficient thread utilization in the Rust implementation of CWS.

Sources: [python/extension/examples/benchmark.py:187-198]()

## Pipeline Performance Benchmarks

The pipeline benchmarks measure the combined performance of sequentially executing multiple NLP tasks (CWS → POS → NER).

### Pipeline Speed Comparison

| Algorithm | Speed (KB/s) |
|-----------|--------------|
| LTP 3 (pyltp) | 153.10 |
| LTP legacy (1) | 508.74 |
| LTP legacy (2) | 899.25 |
| LTP legacy (4) | 1598.03 |
| LTP legacy (8) | 2267.48 |
| LTP legacy (16) | 2452.34 |

*Note: Numbers in parentheses represent thread count*

Key observations:
- The LTP legacy implementation is significantly faster than LTP 3 even with a single thread
- The multi-threaded implementation shows strong scaling up to 8 threads
- Beyond 8 threads, performance gains become marginal, suggesting potential I/O or memory bandwidth limitations

Sources: [rust/ltp/README.md:108-118](), [python/extension/README.md:82-93]()

### Pipeline Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "LTP Pipeline Flow"
        direction LR
        Input["Chinese Text Input"] --> CWS["Chinese Word\nSegmentation"]
        CWS --> POS["Part-of-Speech\nTagging"]
        POS --> NER["Named Entity\nRecognition"]
    end
    
    subgraph "Implementation"
        direction TB
        RustImpl["Rust Implementation\n(ltp_extension::perceptron)"]
        PyImpl["Python Implementation\n(pyltp)"]
    end
    
    RustImpl -.-> CWS & POS & NER
    PyImpl -.-> CWS & POS & NER
```

The pipeline benchmark process executes three tasks sequentially:
1. Chinese Word Segmentation (CWS) breaks the input text into words
2. Part-of-Speech Tagging (POS) assigns grammatical categories to each word
3. Named Entity Recognition (NER) identifies and classifies named entities

Each task depends on the output of the previous task, making efficient pipeline execution critical for overall performance.

Sources: [python/extension/examples/benchmark.py:149-155](), [python/extension/examples/benchmark.py:110-116]()

## Algorithm-Specific Performance

LTP implements several variations of machine learning algorithms with different performance characteristics:

| Method | LTP 3.0 (C++) | AP (1) | AP (8) | PA | PA-I (0.5) | PA-II (0.5) |
|--------|---------------|--------|--------|----|-----------:|-------------|
| CWS    | 97.83         | **97.93** | 97.67  | 97.90 | 97.90 | 97.93 |
| POS    | 98.35         | **98.41** | 98.30  | 98.39 | 98.39 | 98.38 |
| NER    | 94.17         | **94.28** | 93.42  | 94.02 | 94.06 | 93.95 |

*Note: AP = Average Perceptron, PA = Passive-Aggressive Learning*

Key findings:
- The single-threaded Average Perceptron (AP) algorithm achieves the highest accuracy
- Multi-threaded AP (8 threads) shows a small accuracy degradation, possibly due to random access patterns
- Passive-Aggressive variants offer comparable accuracy to AP with different convergence properties

Sources: [rust/ltp/README.md:14-18](), [python/extension/README.md:10-14]()

## Implementation-Specific Benchmarks

```mermaid
flowchart TD
    subgraph "Rust Implementation"
        direction TB
        RustCore["ltp Crate\n(Core Algorithms)"]
        RustCFFI["ltp-cffi Crate\n(C FFI Layer)"]
    end
    
    subgraph "Python Implementation"
        direction TB
        LTPExt["ltp_extension\n(Python Bindings)"]
        Perceptron["perceptron Module\n(Model Classes)"]
    end
    
    RustCore --> RustCFFI
    RustCFFI --> LTPExt
    LTPExt --> Perceptron
    
    subgraph "Model Classes"
        direction TB
        CWSModel["CWSModel"]
        POSModel["POSModel"]
        NERModel["NERModel"]
    end
    
    Perceptron --> CWSModel & POSModel & NERModel
```

### Rust Implementation

The Rust implementation provides several key performance advantages:

1. **Efficient Memory Management**: No garbage collection pauses
2. **Multi-threading Support**: Uses Rayon for parallel processing
3. **Vectorization**: Takes advantage of SIMD instructions where available
4. **Optimized Algorithms**: Specialized implementation of perceptron algorithms

The Rust code is exposed to Python through the `ltp_extension` package, which provides the performance benefits of native code with the convenience of Python interfaces.

Sources: [rust/ltp/README.md:20-46](), [python/extension/README.md:16-41]()

### Python API Performance

The Python API accesses the high-performance Rust implementation through the `ltp_extension.perceptron` module, which contains the following model classes:

- `CWSModel`: Chinese Word Segmentation model
- `POSModel`: Part-of-Speech Tagging model
- `NERModel`: Named Entity Recognition model

Each model provides a `batch_predict` method that supports multi-threaded processing through an optional `threads` parameter.

Sources: [python/extension/examples/benchmark.py:123-133](), [python/extension/examples/benchmark.py:136-146]()

## Running Your Own Benchmarks

LTP provides benchmarking scripts that you can use to evaluate performance in your specific environment:

1. **Word Segmentation Benchmarking**:
   The `benchmark.py` and `benchmark2.py` scripts in the `python/extension/examples` directory provide functions for benchmarking word segmentation performance.

2. **Pipeline Benchmarking**:
   The same scripts also provide functions for benchmarking the full NLP pipeline.

3. **Customizing Tests**:
   - You can modify the benchmark scripts to test different thread counts
   - You can use different input files for testing with your specific data
   - You can add new tools for comparison

Example usage:
```python
# Import benchmarking functions
from examples.benchmark import ltp_cws_load, ltp_cut

# Load the CWS model
model = ltp_cws_load("path/to/cws_model.bin")

# Test with your own sentences
sentences = ["你好，世界！", "语言技术平台是优秀的中文处理工具。"]
threads = 4  # Adjust thread count based on your CPU

# Run benchmark
results = ltp_cut(model, sentences, threads)
```

Sources: [python/extension/examples/benchmark.py:160-199](), [python/extension/examples/benchmark2.py:116-150]()

## Optimization Suggestions

Based on benchmark results, the following optimization strategies are recommended:

1. **Thread Count Optimization**:
   - For single-task processing (CWS only): Use thread count equal to available CPU cores
   - For pipeline processing: Use thread count equal to half of available cores to avoid resource contention

2. **Memory vs. Speed Tradeoffs**:
   - For maximum speed: Use the Rust implementation with multiple threads
   - For maximum accuracy: Use the single-threaded Average Perceptron (AP) implementation

3. **Model Selection**:
   - For balanced performance: The PA-II algorithm provides good accuracy with faster convergence
   - For highest accuracy: The single-threaded AP algorithm is recommended

4. **Build Optimization**:
   For maximum performance, compile with CPU-specific optimizations:
   ```bash
   maturin build --release -m python/extension/Cargo.toml --out dist --no-default-features --features="malloc" -- -C target-cpu=native
   ```

Sources: [python/extension/README.md:16-21](), [Cargo.toml:8-11]()

## Conclusion

The LTP benchmarks demonstrate significant performance improvements over previous versions and comparable tools, particularly through the Rust implementation and multi-threading capabilities. The legacy implementation achieves processing speeds of up to 7745.16 KB/s for word segmentation and 2452.34 KB/s for the full NLP pipeline while maintaining competitive accuracy.

These benchmarks provide a standardized way to evaluate and compare Chinese NLP tools and guide optimization strategies for different use cases. The trade-offs between speed and accuracy are clearly documented, allowing users to make informed decisions based on their specific requirements.