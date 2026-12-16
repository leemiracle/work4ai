# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/intro.rst](doc/intro.rst)

</details>



This document provides a comprehensive overview of pyltp, explaining its purpose as a Python wrapper for the Language Technology Platform (LTP), its core components, and system architecture. For detailed installation instructions, see [Installation & Setup](#2). For usage examples and API documentation, see [User Guide](#3).

## What is pyltp

pyltp is a Python wrapper for the Language Technology Platform (LTP), a comprehensive Chinese natural language processing toolkit developed by the Research Center for Social Computing and Information Retrieval (HIT-SCIR). It provides Python developers with access to advanced Chinese NLP capabilities through a clean, object-oriented interface.

**Important Note**: As of 2020, LTP 4 based on PyTorch has been released. pyltp will receive only limited maintenance going forward, and users are encouraged to migrate to LTP 4 for new projects.

Sources: [README.md:9-13](), [doc/intro.rst:1-6]()

## Core NLP Components

pyltp exposes six primary NLP components, each implemented as a Python class that wraps corresponding C++ static libraries:

| Component | Python Class | Purpose | C++ Library |
|-----------|-------------|---------|-------------|
| Word Segmentation | `Segmentor` | Tokenizes Chinese text into words | `segmentor_static_lib` |
| POS Tagging | `Postagger` | Assigns part-of-speech tags to words | `postagger_static_lib` |
| Named Entity Recognition | `NamedEntityRecognizer` | Identifies named entities in text | `ner_static_lib` |
| Dependency Parsing | `Parser` | Analyzes syntactic dependencies | `parser_static_lib` |
| Semantic Role Labeling | `SementicRoleLabeller` | Identifies semantic roles and arguments | `srl_static_lib` |
| Sentence Splitting | `SentenceSplitter` | Splits text into individual sentences | `splitsnt_static_lib` |

### NLP Component Relationships

```mermaid
graph TB
    RawText["Raw Chinese Text<br/>原始中文文本"]
    
    subgraph "Primary Components"
        SentSplit["SentenceSplitter<br/>句子分割器"]
        Segment["Segmentor<br/>分词器"]
        POS["Postagger<br/>词性标注器"]
        NER["NamedEntityRecognizer<br/>命名实体识别器"]
        Parse["Parser<br/>依存句法分析器"]
        SRL["SementicRoleLabeller<br/>语义角色标注器"]
    end
    
    subgraph "Dependencies"
        ModelFiles["Model Files<br/>cws.model, pos.model<br/>ner.model, parser.model<br/>srl.model"]
        Lexicon["External Lexicon<br/>lexicon.txt"]
    end
    
    RawText --> SentSplit
    SentSplit --> Segment
    Segment --> POS
    
    Segment --> NER
    POS --> NER
    
    Segment --> Parse
    POS --> Parse
    
    Segment --> SRL
    POS --> SRL
    Parse --> SRL
    
    Segment -.-> ModelFiles
    POS -.-> ModelFiles
    NER -.-> ModelFiles
    Parse -.-> ModelFiles
    SRL -.-> ModelFiles
    
    Segment -.-> Lexicon
```

Sources: [README.md:25-31]()

## System Architecture

pyltp follows a three-layer architecture that bridges Python and C++ through pybind11 bindings:

### High-Level Architecture

```mermaid
graph TB
    subgraph "Python Application Layer"
        UserCode["User Python Code"]
        PylptModule["pyltp Module"]
    end
    
    subgraph "Python Class Interface"
        SegmentorClass["pyltp.Segmentor"]
        PostaggerClass["pyltp.Postagger"] 
        ParserClass["pyltp.Parser"]
        NERClass["pyltp.NamedEntityRecognizer"]
        SRLClass["pyltp.SementicRoleLabeller"]
        SplitterClass["pyltp.SentenceSplitter"]
    end
    
    subgraph "Binding Layer"
        PybindCpp["src/pyltp.cpp<br/>pybind11 bindings"]
    end
    
    subgraph "C++ Core Libraries"
        LtpCore["ltp submodule<br/>C++ NLP engine"]
        SegLib["segmentor_static_lib"]
        PosLib["postagger_static_lib"]
        ParseLib["parser_static_lib"]
        NerLib["ner_static_lib"]
        SrlLib["srl_static_lib"]
        SplitLib["splitsnt_static_lib"]
    end
    
    subgraph "External Resources"
        Models["Model Files<br/>ltp_data/"]
        ThirdParty["Third-party Dependencies<br/>boost, eigen, dynet"]
    end
    
    UserCode --> PylptModule
    PylptModule --> SegmentorClass
    PylptModule --> PostaggerClass
    PylptModule --> ParserClass
    PylptModule --> NERClass
    PylptModule --> SRLClass
    PylptModule --> SplitterClass
    
    SegmentorClass --> PybindCpp
    PostaggerClass --> PybindCpp
    ParserClass --> PybindCpp
    NERClass --> PybindCpp
    SRLClass --> PybindCpp
    SplitterClass --> PybindCpp
    
    PybindCpp --> LtpCore
    
    LtpCore --> SegLib
    LtpCore --> PosLib
    LtpCore --> ParseLib
    LtpCore --> NerLib
    LtpCore --> SrlLib
    LtpCore --> SplitLib
    
    LtpCore -.-> Models
    LtpCore -.-> ThirdParty
```

Sources: [README.md:47-52]()

## Key Capabilities

pyltp provides comprehensive Chinese natural language processing capabilities:

### Text Processing Pipeline
1. **Sentence Splitting**: Divides raw text into individual sentences
2. **Word Segmentation**: Tokenizes Chinese text into meaningful words
3. **Part-of-Speech Tagging**: Assigns grammatical categories to each word
4. **Named Entity Recognition**: Identifies persons, locations, organizations, etc.
5. **Dependency Parsing**: Analyzes syntactic relationships between words
6. **Semantic Role Labeling**: Identifies semantic relationships and argument structures

### Advanced Features
- **Custom Lexicon Support**: Allows integration of domain-specific vocabularies
- **Multi-format Output**: Supports various output formats for different downstream tasks
- **Resource Management**: Explicit resource allocation and cleanup through `release()` methods
- **Cross-platform Compatibility**: Supports Windows, macOS, and Linux platforms

Sources: [README.md:23-33]()

## Technology Stack

### Core Technologies
- **Programming Languages**: Python (interface), C++ (core implementation)
- **Binding Framework**: pybind11 for Python-C++ integration
- **Build System**: CMake for C++ compilation, setuptools for Python packaging
- **NLP Engine**: LTP C++ library (version 3.4.0)

### Dependencies
- **C++ Libraries**: boost, eigen3, dynet for numerical computation and neural networks
- **Python Compatibility**: Python 2.7, 3.x, and PyPy (PyPy2.7 >= 5.7)
- **Model Requirements**: Separate model files (version 3.4.0) required for operation

### Version Information
- **pyltp Version**: 0.4.0
- **LTP Core Version**: 3.4.0  
- **Model Version**: 3.4.0

Sources: [README.md:15-17](), [README.md:69-73](), [README.md:77]()

## Distribution and Installation

pyltp is distributed through PyPI as pre-compiled wheels for multiple platforms. The installation process requires two steps:

1. **Package Installation**: Install pyltp via `pip install pyltp`
2. **Model Download**: Separately download model files from the official repository

This separation allows for smaller package sizes while providing flexibility in model management.

Sources: [README.md:35-60]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/install.rst](doc/install.rst)

</details>



This document provides comprehensive instructions for installing and configuring pyltp, the Python wrapper for the Language Technology Platform (LTP). This includes package installation, model file setup, and troubleshooting common installation issues.

For information about using pyltp after installation, see [Quick Start](#3.1). For building pyltp from source for development purposes, see [Building from Source](#5.1).

## Prerequisites

Before installing pyltp, ensure your system meets these requirements:

| Requirement | Supported Versions | Notes |
|-------------|-------------------|-------|
| Python | 2.7, 3.x, PyPy (≥5.7) | Python 2 not supported on Windows for newer versions |
| Operating System | Windows, macOS, Linux | Multi-platform wheels available |
| Architecture | x86_64, x86, musllinux | Platform-specific builds via CI/CD |

**Important Version Notice**: The current pyltp version (0.4.0) corresponds to LTP 3.4.0 and requires model version 3.4.0. Mismatched versions will cause loading failures.

Sources: [README.md:15-17](), [doc/install.rst:4](), [README.md:69-73]()

## Installation Methods

### Method 1: Install via pip (Recommended)

The simplest installation method uses pip to download pre-built wheels from PyPI:

```bash
pip install pyltp
```

This installs the compiled `pyltp` package with all necessary C++ libraries bundled. The installation process downloads platform-specific wheels built by the CI/CD pipeline.

#### Installation Flow Diagram

```mermaid
flowchart TD
    A["pip install pyltp"] --> B["PyPI Repository"]
    B --> C["Download Platform Wheel"]
    C --> D["Extract pyltp Module"]
    D --> E["Install Python Bindings"]
    E --> F["C++ Libraries Available"]
    F --> G["Installation Complete"]
    
    G --> H["Download Model Files Separately"]
    H --> I["Extract to Model Directory"]
    I --> J["Ready for Use"]
    
    subgraph "Package Contents"
        K["pyltp/__init__.py"]
        L["pyltp.cpython-xx.so/dll"]
        M["Static Libraries"]
    end
    
    D --> K
    E --> L
    F --> M
```

Sources: [README.md:39-43](), [doc/install.rst:6-12]()

### Method 2: Install from Source

For development or when pre-built wheels are unavailable, build from source:

```bash
git clone https://github.com/HIT-SCIR/pyltp
cd pyltp
git submodule init
git submodule update
python setup.py install
```

**macOS Special Case**: If encountering version issues on macOS, use:
```bash
MACOSX_DEPLOYMENT_TARGET=10.7 python setup.py install
```

**Build Time**: Source compilation takes approximately 5 minutes due to C++ library compilation.

#### Source Build Architecture

```mermaid
flowchart TB
    A["git clone pyltp"] --> B["Initialize Submodules"]
    B --> C["ltp/ (C++ Library)"]
    B --> D["pybind11/ (Binding Framework)"]
    
    C --> E["CMake Configuration"]
    D --> E
    E --> F["C++ Compilation"]
    F --> G["Static Library Creation"]
    
    subgraph "Static Libraries Built"
        H["segmentor_static_lib"]
        I["postagger_static_lib"] 
        J["parser_static_lib"]
        K["ner_static_lib"]
        L["srl_static_lib"]
        M["splitsnt_static_lib"]
    end
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
    
    N["src/pyltp.cpp"] --> O["pybind11 Binding"]
    O --> P["Python Module Creation"]
    H --> P
    I --> P
    J --> P
    K --> P
    L --> P
    M --> P
    
    P --> Q["setup.py install"]
    Q --> R["pyltp Package Installed"]
```

Sources: [README.md:44-56](), [doc/install.rst:21-31]()

## Model File Setup

pyltp requires separate model files that are not included in the Python package due to size constraints. This two-step installation process separates the code from the trained models.

### Model Download

1. **Download Location**: [http://ltp.ai/download.html](http://ltp.ai/download.html)
2. **Current Version**: 3.4.0
3. **Version Compatibility**: Must match pyltp version exactly

### Model File Structure

After extraction, the model directory should contain:

```
ltp_data_v3.4.0/
├── cws.model          # Word segmentation
├── pos.model          # Part-of-speech tagging  
├── ner.model          # Named entity recognition
├── parser.model       # Dependency parsing
├── pisrl.model        # Semantic role labeling (predicate identification)  
├── srl/               # Semantic role labeling models
│   └── *.model
└── pisrl_win.model    # Windows-specific SRL model
```

**Windows Note**: Version 3.4.0 requires separate download of the semantic role labeling module for Windows systems.

### Model Integration Diagram

```mermaid
flowchart LR
    A["Model Files"] --> B["User Application"]
    
    subgraph "pyltp Components"
        C["Segmentor(model_path)"]
        D["Postagger(model_path)"]
        E["NamedEntityRecognizer(model_path)"]
        F["Parser(model_path)"]
        G["SementicRoleLabeller(model_path)"]
    end
    
    subgraph "Model Files"
        H["cws.model"]
        I["pos.model"] 
        J["ner.model"]
        K["parser.model"]
        L["srl/*.model"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    H --> C
    I --> D
    J --> E
    K --> F
    L --> G
    
    M["Model Validation"] --> N["Version Check"]
    N --> O["Binary Compatibility"]
    O --> P["Runtime Loading"]
```

Sources: [README.md:57-59](), [doc/install.rst:13-20]()

## Installation Verification

Verify your installation with this minimal test:

```python
from pyltp import Segmentor
# Replace with your actual model path
segmentor = Segmentor("/path/to/cws.model")
words = segmentor.segment("测试安装是否成功")
print("|".join(words))
segmentor.release()
```

Expected output: `测试|安装|是否|成功`

If this works, your installation is successful and ready for use.

Sources: [README.md:23-30]()

## Version Compatibility Matrix

| Component | Version | Requirement |
|-----------|---------|-------------|
| pyltp | 0.4.0 | Current release |
| LTP Core | 3.4.0 | Must match exactly |
| Model Files | 3.4.0 | Must match exactly |
| Python | 2.7, 3.x, PyPy≥5.7 | Any supported version |

**Critical**: Version mismatches between pyltp, LTP core, and model files will result in runtime errors during model loading.

Sources: [README.md:69-73](), [doc/install.rst:16-19]()

## Troubleshooting

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| `ImportError: No module named pyltp` | Package not installed | Verify pip installation succeeded |
| Model loading failures | Version mismatch | Ensure model version matches pyltp version |
| macOS build errors | Deployment target issues | Use `MACOSX_DEPLOYMENT_TARGET=10.7` |
| Windows compilation failures | Missing dependencies | Install Visual Studio Build Tools |
| Long build times | Source compilation | Normal for source builds (~5 minutes) |

### Platform-Specific Notes

- **Windows**: Python 2 not supported in newer versions due to third-party dependencies like dynet
- **macOS**: May require explicit deployment target setting during source builds  
- **Linux**: Multiple architecture wheels available (x86_64, x86, musllinux)

Sources: [doc/install.rst:4](), [README.md:54-55]()

## Package Distribution Details

For users interested in creating custom distributions, pyltp uses a hybrid build system:

```bash
git submodule init
git submodule update  
python setup.py bdist_wheel
```

This creates platform-specific wheel files that bundle the compiled C++ libraries with the Python interface, enabling distribution without requiring end-users to compile from source.

Sources: [README.md:61-67]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [example/example.py](example/example.py)
- [example/lexicon.txt](example/lexicon.txt)

</details>



This document provides comprehensive guidance for using pyltp, covering basic usage patterns, API reference, and practical examples. It demonstrates how to use all major NLP components including segmentation, POS tagging, named entity recognition, dependency parsing, and semantic role labeling.

For installation instructions and model setup, see [Installation & Setup](#2). For detailed architectural information about how pyltp works internally, see [Architecture](#4). For developer information about building from source, see [Development](#5).

## Prerequisites and Setup

### Model Files Requirement

Before using pyltp, you must download the complete LTP model files. The library cannot function without these pre-trained models.

| Component | Model File | Description |
|-----------|------------|-------------|
| Word Segmentation | `cws.model` | Chinese word segmentation |
| POS Tagging | `pos.model` | Part-of-speech tagging |
| Named Entity Recognition | `ner.model` | Named entity recognition |
| Dependency Parsing | `parser.model` | Dependency parsing |
| Semantic Role Labeling | `srl/` | Semantic role labeling (directory) |

**Important**: Ensure the model version (3.4.0) matches your pyltp version to avoid loading failures.

### Text Encoding Requirements

All input text and output results use UTF-8 encoding. Non-UTF-8 encoded input may result in empty outputs or processing failures. On Windows terminals using GBK encoding, redirect output to files to avoid display issues.

Sources: [doc/api.rst:8-26]()

## Core NLP Components

### Component Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        A[Raw_Text] --> B[SentenceSplitter]
    end
    
    subgraph "Word-Level Analysis"
        C[Segmentor] --> D[Postagger]
        C --> E[NamedEntityRecognizer]
        C --> F[CustomizedSegmentor]
    end
    
    subgraph "Sentence-Level Analysis"
        G[Parser] --> H[SementicRoleLabeller]
    end
    
    subgraph "Model Files"
        I["cws.model"]
        J["pos.model"] 
        K["ner.model"]
        L["parser.model"]
        M["srl/"]
    end
    
    subgraph "External Resources"
        N["lexicon.txt"]
        O["customized_model"]
    end
    
    B --> C
    D --> E
    D --> G
    E --> G
    G --> H
    
    C -.-> I
    D -.-> J
    E -.-> K
    G -.-> L
    H -.-> M
    
    C -.-> N
    F -.-> O
```

Sources: [doc/api.rst:28-295](), [example/example.py:11-78]()

### Basic Component Usage Pattern

All pyltp components follow a consistent lifecycle pattern:

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant Model
    
    User->>Component: Initialize (e.g., Segmentor())
    User->>Component: load(model_path)
    Component->>Model: Load model file
    
    loop Processing
        User->>Component: process(input_data)
        Component-->>User: Return results
    end
    
    User->>Component: release()
    Component->>Model: Free resources
```

Sources: [doc/api.rst:54-59](), [example/example.py:25-78]()

## Sentence Splitting

The `SentenceSplitter` class provides static methods for splitting text into sentences. It does not require model loading.

**Basic Usage:**
```python
from pyltp import SentenceSplitter
sentences = SentenceSplitter.split('元芳你怎么看？我就趴窗口上看呗！')
```

**Key Features:**
- Static method - no initialization required
- Handles Chinese punctuation marks
- Returns list of sentence strings

Sources: [doc/api.rst:28-42]()

## Word Segmentation

### Standard Segmentation

The `Segmentor` class performs Chinese word segmentation using the `cws.model` file.

**Component Interface:**
```mermaid
classDiagram
    class Segmentor {
        +load(model_path)
        +load_with_lexicon(model_path, lexicon_path)
        +segment(sentence) VectorOfString
        +release()
    }
    
    class CustomizedSegmentor {
        +load(model_path, customized_model_path)
        +load_with_lexicon(model_path, customized_model_path, lexicon_path)
        +segment(sentence) VectorOfString
        +release()
    }
    
    class VectorOfString {
        <<native type>>
        +convert to list()
    }
    
    Segmentor --> VectorOfString
    CustomizedSegmentor --> VectorOfString
```

**Return Type Handling:**
The `segment()` method returns a native `VectorOfString` type that can be converted to Python lists:

```python
words = segmentor.segment('元芳你怎么看')
words_list = list(words)  # Convert to Python list
```

### External Lexicon Support

Custom lexicons can force specific word boundaries. Create a plain text file with one word per line:

**Lexicon Format:**
```
苯并芘
亚硝酸盐
```

**Usage with Lexicon:**
```python
segmentor.load_with_lexicon(cws_model_path, '/path/to/lexicon.txt')
```

### Customized Segmentation Models

Pyltp supports domain-specific segmentation models trained for specialized domains (finance, literature, etc.):

```python
from pyltp import CustomizedSegmentor
customized_segmentor = CustomizedSegmentor()
customized_segmentor.load(cws_model_path, '/path/to/customized_model')
```

Sources: [doc/api.rst:44-134](), [example/example.py:20-45]()

## Part-of-Speech Tagging

The `Postagger` class assigns POS tags using the 863 tagset. It requires segmented words as input.

**Input Requirements:**
- Segmented words (from `Segmentor` or Python list)
- Uses `pos.model` file

**POS Tag Categories:**
| Tag Type | Examples | Meaning |
|----------|----------|---------|
| `nh` | 元芳 | Person name |
| `r` | 你 | Pronoun |
| `v` | 看 | Verb |
| `wp` | 。 | Punctuation |

**External Lexicon Format:**
```
雷人 v a
】 wp
```
Each line: word + space-separated possible POS tags.

Sources: [doc/api.rst:136-174]()

## Named Entity Recognition

The `NamedEntityRecognizer` class identifies person names (Nh), locations (Ns), and organizations (Ni) using BIESO tagging.

**BIESO Tagging System:**
| Tag | Meaning | Example |
|-----|---------|---------|
| `B-Nh` | Begin person name | 张 (in 张三) |
| `I-Nh` | Inside person name | (middle character) |
| `E-Nh` | End person name | 三 (in 张三) |
| `S-Nh` | Single person name | 元芳 |
| `O` | Outside entity | Regular words |

**Processing Chain:**
```mermaid
flowchart LR
    A["words"] --> B["NamedEntityRecognizer.recognize()"]
    C["postags"] --> B
    B --> D["netags"]
    
    subgraph "Input Example"
        E["['元芳', '你', '怎么', '看']"]
        F["['nh', 'r', 'r', 'v']"]
    end
    
    subgraph "Output Example"  
        G["['S-Nh', 'O', 'O', 'O']"]
    end
    
    E -.-> A
    F -.-> C
    D -.-> G
```

Sources: [doc/api.rst:175-208]()

## Dependency Parsing

The `Parser` class analyzes grammatical dependencies between words, producing head-relation pairs.

**Dependency Structure:**
```mermaid
graph TD
    A["ROOT (0)"] --> D["看 (4) - HED"]
    D --> B["元芳 (1) - SBV"]
    D --> C["你 (2) - SBV"] 
    D --> E["怎么 (3) - ADV"]
    
    style A fill:#f9f9f9
    style D fill:#e8f5e8
```

**Arc Structure:**
- `arc.head`: Index of parent word (0 = ROOT)
- `arc.relation`: Dependency relation type
- Word indices start from 1

**Common Relations:**
| Relation | Meaning | Example |
|----------|---------|---------|
| `HEDe` | Head | Main predicate |
| `SBV` | Subject-verb | Subject of verb |
| `ADV` | Adverbial | Adverbial modifier |

Sources: [doc/api.rst:210-244]()

## Semantic Role Labeling

The `SementicRoleLabeller` identifies semantic relationships between predicates and their arguments.

**Processing Requirements:**
```mermaid
graph LR
    A["words"] --> D["SementicRoleLabeller.label()"]
    B["postags"] --> D
    C["arcs"] --> D
    D --> E["roles"]
    
    subgraph "Dependencies"
        F["Segmentation results"]
        G["POS tagging results"] 
        H["Dependency parsing results"]
    end
    
    F -.-> A
    G -.-> B
    H -.-> C
```

**Role Structure:**
- `role.index`: Predicate word index
- `role.arguments`: List of semantic arguments
- `arg.name`: Semantic role type (A0, A1, ADV, etc.)
- `arg.range.start/end`: Argument span indices

**Semantic Role Types:**
| Role | Meaning | Example |
|------|---------|---------|
| `A0` | Agent/Subject | Who performs action |
| `A1` | Patient/Object | What receives action |
| `ADV` | Adverbial | How/when/where |

Sources: [doc/api.rst:246-289]()

## Context Manager Usage

Modern pyltp supports context managers for automatic resource management:

```python
with Segmentor(os.path.join(MODELDIR, "cws.model")) as segmentor:
    words = segmentor.segment(sentence)
    # Automatic resource cleanup
```

This eliminates the need for manual `release()` calls and ensures proper cleanup even if exceptions occur.

Sources: [example/example.py:19-23]()

## Complete Processing Pipeline

### Full NLP Workflow

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["SentenceSplitter.split()"]
    B --> C["Individual Sentences"]
    
    C --> D["Segmentor.segment()"]
    D --> E["Word List"]
    
    E --> F["Postagger.postag()"]
    F --> G["POS Tags"]
    
    E --> H["NamedEntityRecognizer.recognize()"]
    G --> H
    H --> I["NE Tags"]
    
    E --> J["Parser.parse()"]
    G --> J
    J --> K["Dependency Arcs"]
    
    E --> L["SementicRoleLabeller.label()"]
    G --> L
    K --> L
    L --> M["Semantic Roles"]
    
    subgraph "Model Files Required"
        N["cws.model"]
        O["pos.model"]
        P["ner.model"]
        Q["parser.model"]
        R["srl/"]
    end
    
    subgraph "Optional Resources"
        S["lexicon.txt"]
        T["customized_model"]
    end
    
    D -.-> N
    F -.-> O
    H -.-> P
    J -.-> Q
    L -.-> R
    
    D -.-> S
    D -.-> T
```

### Resource Management Pattern

```mermaid
sequenceDiagram
    participant App as Application
    participant Seg as Segmentor  
    participant Pos as Postagger
    participant NER as NamedEntityRecognizer
    participant Par as Parser
    participant SRL as SementicRoleLabeller
    
    App->>Seg: Initialize & load model
    App->>Pos: Initialize & load model
    App->>NER: Initialize & load model
    App->>Par: Initialize & load model
    App->>SRL: Initialize & load model
    
    loop For each sentence
        App->>Seg: segment(sentence)
        Seg-->>App: words
        
        App->>Pos: postag(words)
        Pos-->>App: postags
        
        App->>NER: recognize(words, postags)
        NER-->>App: netags
        
        App->>Par: parse(words, postags)
        Par-->>App: arcs
        
        App->>SRL: label(words, postags, arcs)
        SRL-->>App: roles
    end
    
    App->>Seg: release()
    App->>Pos: release()
    App->>NER: release()
    App->>Par: release()
    App->>SRL: release()
```

Sources: [example/example.py:13-78](), [doc/api.rst:297-300]()

## Error Handling and Best Practices

### Model Loading Verification
Always verify model files exist and are compatible with your pyltp version before loading:

```python
import os
if not os.path.exists(model_path):
    raise FileNotFoundError(f"Model file not found: {model_path}")
```

### Memory Management
- Always call `release()` or use context managers
- Load models only once per application lifecycle when possible
- Consider memory usage when processing large document collections

### Input Validation
- Ensure input text is UTF-8 encoded
- Handle empty input strings appropriately
- Validate that required previous processing steps completed successfully

Sources: [doc/api.rst:16-26](), [example/example.py:71-78]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [example/example.py](example/example.py)
- [example/lexicon.txt](example/lexicon.txt)

</details>



This page provides a practical introduction to using pyltp for Chinese natural language processing tasks. You'll learn the essential usage patterns and see a complete NLP pipeline in action.

For detailed API documentation, see [API Reference](#3.2). For installation instructions, see [Installation & Setup](#2). For more comprehensive examples, see [Examples & Tutorials](#3.3).

## Prerequisites

Before using pyltp, you must download the LTP model files separately:

- **Download Location**: [Baidu Cloud](http://pan.baidu.com/share/link?shareid=1988562907&uk=2738088569)
- **Current Version**: 3.4.0
- **Encoding**: All input and output must be UTF-8

The model directory should contain these files:
- `cws.model` - Chinese word segmentation
- `pos.model` - Part-of-speech tagging  
- `ner.model` - Named entity recognition
- `parser.model` - Dependency parsing
- `srl/` - Semantic role labeling (directory)

**Important**: Ensure the model version matches your pyltp installation to avoid loading errors.

Sources: [doc/api.rst:8-26]()

## Core Components Overview

pyltp provides six main NLP components that work together in a processing pipeline:

```mermaid
graph LR
    A["Raw Text"] --> B["SentenceSplitter"]
    B --> C["Segmentor"]
    C --> D["Postagger"]
    D --> E["Parser"]
    D --> F["NamedEntityRecognizer"]
    E --> G["SementicRoleLabeller"]
    F --> G
    
    B --> H["split()"]
    C --> I["segment()"]
    D --> J["postag()"]
    E --> K["parse()"]
    F --> L["recognize()"]
    G --> M["label()"]
```

Each component implements a specific NLP task and can be used independently or as part of a pipeline.

Sources: [example/example.py:11](), [doc/api.rst:28-295]()

## Basic Usage Pattern

pyltp components follow a consistent usage pattern. You can use either the context manager approach (recommended) or the traditional load/release pattern:

### Context Manager Pattern (Recommended)

```python
from pyltp import Segmentor

# Context manager automatically handles resource cleanup
with Segmentor("/path/to/ltp_data/cws.model") as segmentor:
    words = segmentor.segment("他叫汤姆去拿外衣。")
    print("\t".join(words))
```

### Traditional Pattern

```python
from pyltp import Segmentor

# Manual resource management required
segmentor = Segmentor()
segmentor.load("/path/to/ltp_data/cws.model")
words = segmentor.segment("他叫汤姆去拿外衣。")
print("\t".join(words))
segmentor.release()  # Important: always release resources
```

Sources: [example/example.py:20-22](), [doc/api.rst:54-59]()

## Complete NLP Pipeline Example

Here's a complete example that demonstrates all major components working together:

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
from pyltp import (SentenceSplitter, Segmentor, Postagger, 
                   Parser, NamedEntityRecognizer, SementicRoleLabeller)

# Set model directory path
LTP_DATA_DIR = "/path/to/your/ltp_data"

def process_text(text):
    # Step 1: Sentence splitting
    sentences = SentenceSplitter.split(text)
    
    for sentence in sentences:
        print(f"Processing: {sentence}")
        
        # Step 2: Word segmentation
        segmentor = Segmentor()
        segmentor.load(os.path.join(LTP_DATA_DIR, "cws.model"))
        words = segmentor.segment(sentence)
        print("Words:", "\t".join(words))
        
        # Step 3: POS tagging
        postagger = Postagger()
        postagger.load(os.path.join(LTP_DATA_DIR, "pos.model"))
        postags = postagger.postag(words)
        print("POS:", "\t".join(postags))
        
        # Step 4: Named entity recognition
        recognizer = NamedEntityRecognizer()
        recognizer.load(os.path.join(LTP_DATA_DIR, "ner.model"))
        netags = recognizer.recognize(words, postags)
        print("NER:", "\t".join(netags))
        
        # Step 5: Dependency parsing
        parser = Parser()
        parser.load(os.path.join(LTP_DATA_DIR, "parser.model"))
        arcs = parser.parse(words, postags)
        print("Parsing:", "\t".join(f"{arc.head}:{arc.relation}" for arc in arcs))
        
        # Step 6: Semantic role labeling
        labeller = SementicRoleLabeller()
        labeller.load(os.path.join(LTP_DATA_DIR, "srl"))
        roles = labeller.label(words, postags, arcs)
        for role in roles:
            print(f"SRL {role.index}:", "".join(
                f"{arg.name}:({arg.range.start},{arg.range.end})" 
                for arg in role.arguments))
        
        # Clean up resources
        segmentor.release()
        postagger.release()
        recognizer.release()
        parser.release()
        labeller.release()

# Example usage
if __name__ == '__main__':
    process_text('他叫汤姆去拿外衣。')
```

### Expected Output

```
Processing: 他叫汤姆去拿外衣。
Words: 他	叫	汤姆	去	拿	外衣	。
POS: r	v	nh	v	v	n	wp
NER: O	O	S-Nh	O	O	O	O
Parsing: 2:SBV	0:HED	2:VOB	2:COO	4:VOB	5:VOB	2:WP
SRL 1: A0:(0,0)A1:(2,2)
SRL 3: A0:(2,2)A1:(4,5)
```

Sources: [example/example.py:13-79](), [doc/api.rst:47-290]()

## Component-Specific Usage

### Word Segmentation with External Lexicon

```python
from pyltp import Segmentor
import os

LTP_DATA_DIR = "/path/to/your/ltp_data"
segmentor = Segmentor()

# Load with external lexicon
segmentor.load_with_lexicon(
    os.path.join(LTP_DATA_DIR, "cws.model"),
    "/path/to/lexicon.txt"
)

words = segmentor.segment("亚硝酸盐是一种化学物质")
print("\t".join(words))
segmentor.release()
```

### Data Type Handling

pyltp returns native `VectorOfString` objects that can be converted to Python lists:

```python
words = segmentor.segment("元芳你怎么看")
print(type(words))  # <class 'pyltp.VectorOfString'>

words_list = list(words)
print(type(words_list))  # <type 'list'>
```

Sources: [doc/api.rst:77-98](), [doc/api.rst:65-76]()

## Pipeline Data Flow

The following diagram shows how data flows through the NLP pipeline:

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["SentenceSplitter.split()"]
    B --> C["List of Sentences"]
    C --> D["Segmentor.segment()"]
    D --> E["VectorOfString words"]
    E --> F["Postagger.postag()"]
    F --> G["VectorOfString postags"]
    
    E --> H["NamedEntityRecognizer.recognize()"]
    G --> H
    H --> I["VectorOfString netags"]
    
    E --> J["Parser.parse()"]
    G --> J
    J --> K["List of arcs<br/>(head, relation)"]
    
    E --> L["SementicRoleLabeller.label()"]
    G --> L
    K --> L
    L --> M["List of roles<br/>(index, arguments)"]
    
    subgraph "Required Models"
        N["cws.model"]
        O["pos.model"]
        P["ner.model"]
        Q["parser.model"]
        R["srl/ directory"]
    end
    
    D -.-> N
    F -.-> O
    H -.-> P
    J -.-> Q
    L -.-> R
```

| Component | Input | Output | Model File |
|-----------|--------|---------|------------|
| `SentenceSplitter` | Raw text string | List of sentences | None (rule-based) |
| `Segmentor` | Sentence string | `VectorOfString` of words | `cws.model` |
| `Postagger` | Words | `VectorOfString` of POS tags | `pos.model` |
| `NamedEntityRecognizer` | Words + POS tags | `VectorOfString` of NER tags | `ner.model` |
| `Parser` | Words + POS tags | List of dependency arcs | `parser.model` |
| `SementicRoleLabeller` | Words + POS + Arcs | List of semantic roles | `srl/` directory |

Sources: [example/example.py:14-69](), [doc/api.rst:31-290]()

## Resource Management Best Practices

Always ensure proper resource cleanup to prevent memory leaks:

```python
# Method 1: Context manager (recommended)
with Segmentor(model_path) as segmentor:
    words = segmentor.segment(text)
    # Automatic cleanup when exiting context

# Method 2: Try-finally block
segmentor = Segmentor()
try:
    segmentor.load(model_path)
    words = segmentor.segment(text)
finally:
    segmentor.release()  # Always called, even if exception occurs

# Method 3: Manual cleanup (not recommended)
segmentor = Segmentor()
segmentor.load(model_path)
words = segmentor.segment(text)
segmentor.release()  # Easy to forget!
```

Sources: [example/example.py:20-22](), [example/example.py:71-78]()

## Next Steps

- **Complete API Reference**: See [API Reference](#3.2) for detailed documentation of all classes and methods
- **Advanced Examples**: See [Examples & Tutorials](#3.3) for lexicon customization, personalized models, and complex workflows  
- **Architecture Details**: See [Architecture](#4) to understand the underlying C++ integration
- **Building from Source**: See [Building from Source](#5.1) for development setup

Sources: [doc/api.rst:300](), [example/example.py:1-79]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [src/pyltp.cpp](src/pyltp.cpp)

</details>



This document provides comprehensive reference documentation for all pyltp classes, methods, and data types. It covers the Python interface to the Language Technology Platform (LTP) NLP library, including word segmentation, POS tagging, named entity recognition, dependency parsing, and semantic role labeling.

For installation instructions and basic usage examples, see [Installation & Setup](#2) and [Quick Start](#3.1). For advanced usage patterns and tutorials, see [Examples & Tutorials](#3.3).

## Class Overview

pyltp exposes six core NLP processing classes plus one optional class for semantic dependency parsing. Each class follows a consistent pattern: initialization with model files, processing methods that return structured results, and resource management through `release()` methods or context managers.

### Class Hierarchy

```mermaid
classDiagram
    class SentenceSplitter {
        +split(paragraph: str) List~str~
    }
    
    class Segmentor {
        -void* model
        +__init__(model_path: str, lexicon_path: str?, force_lexicon_path: str?)
        +segment(sentence: str) List~str~
        +release()
        +__enter__() Segmentor
        +__exit__(exc_type, exc_value, traceback)
    }
    
    class CustomizedSegmentor {
        -void* model
        +__init__(base_model_path: str, customized_model_path: str?, lexicon_path: str?)
        +segment(sentence: str) List~str~
        +release()
        +__enter__() CustomizedSegmentor
        +__exit__(exc_type, exc_value, traceback)
    }
    
    class Postagger {
        -void* model
        +__init__(model_path: str, lexicon_path: str?)
        +postag(words: List~str~) List~str~
        +release()
        +__enter__() Postagger
        +__exit__(exc_type, exc_value, traceback)
    }
    
    class Parser {
        -void* model
        +__init__(model_path: str)
        +parse(words: List~str~, postags: List~str~) List~ParseResult~
        +release()
        +__enter__() Parser
        +__exit__(exc_type, exc_value, traceback)
    }
    
    class NamedEntityRecognizer {
        -void* model
        +__init__(model_path: str)
        +recognize(words: List~str~, postags: List~str~) List~str~
        +release()
        +__enter__() NamedEntityRecognizer
        +__exit__(exc_type, exc_value, traceback)
    }
    
    class SementicRoleLabeller {
        -bool loaded
        +__init__(model_path: str)
        +label(words: List~str~, postags: List~str~, parse: List~ParseResult~) List~SementicRole~
        +release()
        +__enter__() SementicRoleLabeller
        +__exit__(exc_type, exc_value, traceback)
    }
    
    class SDGraphParser {
        -void* model
        +load(model_path: str)
        +parse(words: List~str~, postags: List~str~) List~SemanticNode~
        +release()
        +__enter__() SDGraphParser
        +__exit__(exc_type, exc_value, traceback)
    }
```

Sources: [src/pyltp.cpp:31-414]()

### Processing Pipeline Flow

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["SentenceSplitter.split()"]
    B --> C["List[str] sentences"]
    
    C --> D["Segmentor.segment()"]
    D --> E["List[str] words"]
    
    E --> F["Postagger.postag()"]
    F --> G["List[str] postags"]
    
    E --> H["NamedEntityRecognizer.recognize()"]
    G --> H
    H --> I["List[str] netags"]
    
    E --> J["Parser.parse()"]
    G --> J
    J --> K["List[ParseResult] parse_results"]
    
    E --> L["SementicRoleLabeller.label()"]
    G --> L
    K --> L
    L --> M["List[SementicRole] roles"]
    
    subgraph "Data Types"
        N["ParseResult = Tuple[int, str]"]
        O["SementicRole = Tuple[int, List[Arg]]"]
        P["Arg = Tuple[str, ArgRange]"]
        Q["ArgRange = Tuple[int, int]"]
    end
    
    K -.-> N
    M -.-> O
    O -.-> P
    P -.-> Q
```

Sources: [src/pyltp.cpp:151-230](), [src/pyltp.cpp:228-266]()

## Core Classes

### SentenceSplitter

A static utility class for splitting paragraphs into individual sentences.

**Class Definition:**
```python
class SentenceSplitter:
    @staticmethod
    def split(paragraph: str) -> List[str]
```

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `split` | `paragraph: str` | `List[str]` | Splits input paragraph into sentences |

**Usage:**
```python
from pyltp import SentenceSplitter
sentences = SentenceSplitter.split("你好。这是测试。")
# Returns: ["你好。", "这是测试。"]
```

Sources: [src/pyltp.cpp:31-39](), [src/pyltp.cpp:324-326]()

### Segmentor

Performs Chinese word segmentation with support for external lexicons and forced lexicons.

**Constructor:**
```python
Segmentor(model_path: str, lexicon_path: str = None, force_lexicon_path: str = None)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model_path` | `str` | Yes | Path to CWS model file (`cws.model`) |
| `lexicon_path` | `str` | No | Path to external lexicon file |
| `force_lexicon_path` | `str` | No | Path to forced lexicon file |

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `segment` | `sentence: str` | `List[str]` | Segments sentence into words |
| `release` | None | None | Releases model resources |

**Context Manager Support:**
```python
with Segmentor("path/to/cws.model") as segmentor:
    words = segmentor.segment("中文分词测试")
    # Model automatically released on exit
```

Sources: [src/pyltp.cpp:41-77](), [src/pyltp.cpp:328-342]()

### CustomizedSegmentor

Performs word segmentation using personalized models trained on domain-specific data.

**Constructor:**
```python
CustomizedSegmentor(base_model_path: str, customized_model_path: str = None, lexicon_path: str = None)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `base_model_path` | `str` | Yes | Path to base CWS model |
| `customized_model_path` | `str` | No | Path to customized model |
| `lexicon_path` | `str` | No | Path to external lexicon |

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `segment` | `sentence: str` | `List[str]` | Segments using customized model |
| `release` | None | None | Releases model resources |

Sources: [src/pyltp.cpp:79-115](), [src/pyltp.cpp:344-357]()

### Postagger

Performs part-of-speech tagging using the CTB POS tagset.

**Constructor:**
```python
Postagger(model_path: str, lexicon_path: str = None)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model_path` | `str` | Yes | Path to POS model file (`pos.model`) |
| `lexicon_path` | `str` | No | Path to POS lexicon file |

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `postag` | `words: List[str]` | `List[str]` | Returns POS tags for input words |
| `release` | None | None | Releases model resources |

**Usage:**
```python
postagger = Postagger("path/to/pos.model")
words = ["中国", "很", "大"]
postags = postagger.postag(words)
# Returns: ["ns", "d", "a"]
```

Sources: [src/pyltp.cpp:117-149](), [src/pyltp.cpp:359-370]()

### Parser

Performs dependency parsing to generate syntactic parse trees.

**Constructor:**
```python
Parser(model_path: str)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model_path` | `str` | Yes | Path to parser model file (`parser.model`) |

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `parse` | `words: List[str]`, `postags: List[str]` | `List[ParseResult]` | Returns dependency parse results |
| `release` | None | None | Releases model resources |

**Data Types:**
```python
ParseResult = Tuple[int, str]  # (head_index, relation)
```

**Return Format:**
Each `ParseResult` contains:
- `head_index` (int): Index of head word (0 for ROOT, 1-based for words)
- `relation` (str): Dependency relation label

Sources: [src/pyltp.cpp:151-192](), [src/pyltp.cpp:372-380]()

### NamedEntityRecognizer

Performs named entity recognition using BIESO tagging scheme.

**Constructor:**
```python
NamedEntityRecognizer(model_path: str)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model_path` | `str` | Yes | Path to NER model file (`ner.model`) |

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `recognize` | `words: List[str]`, `postags: List[str]` | `List[str]` | Returns NE tags using BIESO scheme |
| `release` | None | None | Releases model resources |

**Tag Format:**
- `B-{Type}`: Beginning of entity
- `I-{Type}`: Inside entity
- `E-{Type}`: End of entity  
- `S-{Type}`: Single-word entity
- `O`: Outside entity

**Entity Types:**
- `Nh`: Person names
- `Ns`: Location names
- `Ni`: Organization names

Sources: [src/pyltp.cpp:194-226](), [src/pyltp.cpp:382-390]()

### SementicRoleLabeller

Performs semantic role labeling to identify predicate-argument structures.

**Constructor:**
```python
SementicRoleLabeller(model_path: str)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model_path` | `str` | Yes | Path to SRL model directory (`srl/`) |

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `label` | `words: List[str]`, `postags: List[str]`, `parse: List[ParseResult]` | `List[SementicRole]` | Returns semantic roles |
| `release` | None | None | Releases model resources |

**Data Types:**
```python
ArgRange = Tuple[int, int]          # (start_index, end_index)
Arg = Tuple[str, ArgRange]          # (role_label, word_range)
SementicRole = Tuple[int, List[Arg]] # (predicate_index, arguments)
```

**Return Format:**
Each `SementicRole` contains:
- `predicate_index` (int): Index of predicate word
- `arguments` (List[Arg]): List of semantic arguments

Each `Arg` contains:
- `role_label` (str): Semantic role label (A0, A1, ADV, etc.)
- `word_range` (ArgRange): Start and end indices of argument span

Sources: [src/pyltp.cpp:228-266](), [src/pyltp.cpp:392-401]()

### SDGraphParser (Optional)

Performs semantic dependency graph parsing. Only available when compiled with `SDPG` flag.

**Constructor:**
```python
SDGraphParser()
```

**Methods:**

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `load` | `model_path: str` | None | Loads semantic parser model |
| `parse` | `words: List[str]`, `postags: List[str]` | `List[SemanticNode]` | Returns semantic dependency graph |
| `release` | None | None | Releases model resources |

**Data Types:**
```python
SemanticArc = Tuple[str, int]       # (relation, target_index)
SemanticNode = List[SemanticArc]    # List of outgoing arcs per word
```

Sources: [src/pyltp.cpp:268-314](), [src/pyltp.cpp:402-413]()

## Resource Management

### Context Manager Pattern

All pyltp classes support Python's context manager protocol for automatic resource cleanup:

```python
# Automatic resource management
with Segmentor("cws.model") as seg:
    words = seg.segment("测试文本")
    # seg.release() called automatically

# Manual resource management
seg = Segmentor("cws.model")
try:
    words = seg.segment("测试文本")
finally:
    seg.release()  # Must call explicitly
```

### Memory Management

Each class maintains internal C++ model pointers that must be explicitly released:

```mermaid
sequenceDiagram
    participant P as "Python Code"
    participant B as "pybind11 Bindings"
    participant C as "C++ LTP Library"
    
    P->>B: Segmentor("model.path")
    B->>C: segmentor_create_segmentor()
    C-->>B: void* model
    B-->>P: Segmentor instance
    
    P->>B: segment("text")
    B->>C: segmentor_segment(model, text)
    C-->>B: vector<string> results
    B-->>P: List[str] words
    
    P->>B: release()
    B->>C: segmentor_release_segmentor(model)
    C-->>B: model freed
    B-->>P: None
```

Sources: [src/pyltp.cpp:338-342](), [src/pyltp.cpp:58-63]()

## Error Handling

pyltp classes perform basic error checking and output messages to stderr:

- **Model Loading Errors**: Printed to stderr if model files cannot be loaded
- **Processing Errors**: Methods may return empty results if models not loaded
- **Resource Errors**: Warning messages for model reloading attempts

**Example Error Scenarios:**
```python
seg = Segmentor("nonexistent.model")  # Prints error to stderr
words = seg.segment("text")           # Returns empty list
```

For robust applications, always verify that model files exist before instantiation and check return values for empty results.

Sources: [src/pyltp.cpp:50-55](), [src/pyltp.cpp:124-129]()

## Module Metadata

The pyltp module exposes version information:

```python
import pyltp
print(pyltp.__version__)  # e.g., "0.2.1" or "dev"
```

Sources: [src/pyltp.cpp:318-322]()

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [example/example.py](example/example.py)
- [example/lexicon.txt](example/lexicon.txt)

</details>



This page provides comprehensive practical examples demonstrating how to use pyltp's various natural language processing components. The examples cover everything from basic sentence processing to advanced lexicon customization and full NLP pipeline workflows.

For basic usage patterns and quick setup, see [Quick Start](#3.1). For detailed API documentation, see [API Reference](#3.2).

## Complete NLP Pipeline Example

The most common use case involves processing text through multiple NLP stages in sequence. Here's how the complete pipeline works:

### Pipeline Data Flow

```mermaid
flowchart LR
    A["Raw Text Input"] --> B["SentenceSplitter.split()"]
    B --> C["Segmentor.segment()"]
    C --> D["Postagger.postag()"]
    D --> E["NamedEntityRecognizer.recognize()"]
    D --> F["Parser.parse()"]
    E --> G["Final Results"]
    F --> H["SementicRoleLabeller.label()"]
    H --> G
    
    subgraph "Model Files Required"
        I["cws.model"]
        J["pos.model"] 
        K["ner.model"]
        L["parser.model"]
        M["pisrl.model"]
    end
    
    C -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
    H -.-> M
```

The [example/example.py:14-78]() file demonstrates this complete pipeline processing the sentence "他叫汤姆去拿外衣。" through all analysis stages.

**Sources:** [example/example.py:1-79](), [doc/api.rst:14-17]()

### Core Component Classes

```mermaid
classDiagram
    class SentenceSplitter {
        +split(text) VectorOfString
    }
    
    class Segmentor {
        +segment(sentence) VectorOfString
        +load(model_path)
        +load_with_lexicon(model_path, lexicon_path)
        +release()
    }
    
    class Postagger {
        +postag(words) VectorOfString
        +load(model_path)
        +release()
    }
    
    class NamedEntityRecognizer {
        +recognize(words, postags) VectorOfString
        +load(model_path)
        +release()
    }
    
    class Parser {
        +parse(words, postags) VectorOfParsePair
        +load(model_path)
        +release()
    }
    
    class SementicRoleLabeller {
        +label(words, postags, arcs) VectorOfSementicRole
        +load(model_path)
        +release()
    }
    
    SentenceSplitter --|> Segmentor : text flow
    Segmentor --|> Postagger : words
    Postagger --|> NamedEntityRecognizer : words + postags
    Postagger --|> Parser : words + postags  
    Parser --|> SementicRoleLabeller : arcs
```

**Sources:** [example/example.py:11](), [doc/api.rst:54-256]()

## Individual Component Examples

### Sentence Splitting

The `SentenceSplitter` class provides static methods for breaking text into individual sentences:

```python
from pyltp import SentenceSplitter
sents = SentenceSplitter.split('元芳你怎么看？我就趴窗口上看呗！')
```

The [doc/api.rst:31-41]() shows this returns separate sentences: "元芳你怎么看？" and "我就趴窗口上看呗！". The [example/example.py:17]() demonstrates extracting the first sentence with `sentence = SentenceSplitter.split(paragraph)[0]`.

**Sources:** [doc/api.rst:28-42](), [example/example.py:16-17]()

### Word Segmentation

The `Segmentor` class provides multiple approaches to word segmentation:

#### Basic Segmentation

```python
segmentor = Segmentor()
segmentor.load(cws_model_path)
words = segmentor.segment('元芳你怎么看')
segmentor.release()
```

The [doc/api.rst:54-63]() shows this produces tab-separated words: "元芳	你	怎么	看".

#### Segmentation with External Lexicon

```mermaid
flowchart TD
    A["Input Text"] --> B["Segmentor.load_with_lexicon()"]
    C["lexicon.txt"] --> B
    B --> D["Enhanced Segmentation"]
    
    subgraph "Lexicon File Format"
        E["苯并芘"]
        F["亚硝酸盐"]
    end
    
    C --> E
    C --> F
```

The [doc/api.rst:87-97]() demonstrates loading external lexicons with `segmentor.load_with_lexicon(cws_model_path, '/path/to/your/lexicon')`. The [example/lexicon.txt:1-2]() shows the simple format: one word per line.

#### Context Manager Pattern

The [example/example.py:19-22]() shows using segmentors as context managers:

```python
with Segmentor(os.path.join(MODELDIR, "cws.model")) as s:
    words = s.segment(sentence)
```

**Sources:** [doc/api.rst:44-133](), [example/example.py:20-44](), [example/lexicon.txt:1-2]()

### POS Tagging

The `Postagger` requires segmented words as input and produces part-of-speech tags:

```python
postagger = Postagger()
postagger.load(pos_model_path)
postags = postagger.postag(words)  # words from segmentation
```

The [doc/api.rst:150-158]() shows this produces tags like "nh	r	r	v" for the input words. The [example/example.py:47-51]() demonstrates both VectorOfString and native Python list inputs are supported.

**Sources:** [doc/api.rst:136-174](), [example/example.py:46-51]()

### Named Entity Recognition

The `NamedEntityRecognizer` requires both words and POS tags:

```python
recognizer = NamedEntityRecognizer()
recognizer.load(ner_model_path)
netags = recognizer.recognize(words, postags)
```

The [doc/api.rst:189-200]() shows this produces BIESO tags like "S-Nh	O	O	O", where S-Nh indicates a single-word person name entity.

**Sources:** [doc/api.rst:175-208](), [example/example.py:59-62]()

### Dependency Parsing

The `Parser` class analyzes grammatical relationships between words:

```python
parser = Parser()
parser.load(par_model_path)
arcs = parser.parse(words, postags)
```

The [doc/api.rst:224-236]() shows results as head-relation pairs: "4:SBV	4:SBV	4:ADV	0:HED". The [example/example.py:54-57]() demonstrates the tuple format: `(head, relation)`.

**Sources:** [doc/api.rst:210-244](), [example/example.py:53-57]()

### Semantic Role Labeling

The `SementicRoleLabeller` identifies predicate-argument structures:

```python
labeller = SementicRoleLabeller()
labeller.load(srl_model_path)
roles = labeller.label(words, postags, arcs)  # requires parsing results
```

The [doc/api.rst:260-285]() explains the complex output structure with predicate indices and argument ranges. The [example/example.py:65-69]() shows the simplified tuple format for results.

**Sources:** [doc/api.rst:246-289](), [example/example.py:64-69]()

## Advanced Usage Patterns

### Lexicon Integration Workflow

```mermaid
flowchart TD
    A["Create lexicon.txt"] --> B["UTF-8 encoding"]
    B --> C["One word per line"]
    C --> D["Segmentor.load_with_lexicon()"]
    D --> E["Enhanced segmentation"]
    
    subgraph "Lexicon Types"
        F["Regular Lexicon<br/>lexicon_path"]
        G["Force Lexicon<br/>force_lexicon_path"]
    end
    
    D --> F
    D --> G
    
    subgraph "Effects"
        H["Merge split words"]
        I["Split merged words"]
    end
    
    F --> H
    G --> H
    G --> I
```

The [example/example.py:27-44]() demonstrates three segmentation modes: basic, with regular lexicon (merges separated words), and with force lexicon (additionally splits merged words).

### Resource Management

All pyltp components requiring model loading must call `release()` to free memory:

| Component | Load Method | Release Required |
|-----------|-------------|------------------|
| `Segmentor` | `load()` or `load_with_lexicon()` | Yes |
| `Postagger` | `load()` | Yes |
| `NamedEntityRecognizer` | `load()` | Yes |
| `Parser` | `load()` | Yes |
| `SementicRoleLabeller` | `load()` | Yes |
| `SentenceSplitter` | Static methods only | No |

The [example/example.py:71-78]() shows proper resource cleanup for all components.

### Model File Organization

```mermaid
graph TD
    A["LTP_DATA_DIR/"] --> B["cws.model"]
    A --> C["pos.model"]
    A --> D["ner.model"]
    A --> E["parser.model"]
    A --> F["pisrl.model"]
    
    subgraph "Usage Pattern"
        G["os.path.join(MODELDIR, filename)"]
    end
    
    B -.-> G
    C -.-> G
    D -.-> G
    E -.-> G
    F -.-> G
```

The [example/example.py:8-9]() establishes the pattern: `MODELDIR = os.path.join(ROOTDIR, "./ltp_data")` with individual model files accessed via `os.path.join()`.

**Sources:** [example/example.py:8-78](), [doc/api.rst:51-258](), [example/lexicon.txt:1-2]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/pyltp.cpp](src/pyltp.cpp)
- [tests/basic_test.py](tests/basic_test.py)

</details>



This document provides a deep dive into pyltp's internal architecture, explaining how the Python bindings work with the underlying C++ LTP library. It covers the layered design, component interactions, binding mechanisms, and build system that enable efficient Chinese natural language processing through a Python interface.

For information about building pyltp from source, see [Building from Source](#5.1). For details about the build and distribution pipeline, see [Build System](#4.2).

## Architectural Overview

pyltp implements a three-layer architecture that bridges Python and C++ through pybind11 bindings. The system maintains clean separation between the user-facing Python API, the binding layer, and the high-performance C++ NLP core.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Python_Application_Layer" ["Python Application Layer"]
        A["Python User Code"]
        B["pyltp Module Import"]
    end
    
    subgraph "Python_Binding_Layer" ["Python Binding Layer"]
        C["SentenceSplitter"]
        D["Segmentor"]
        E["Postagger"]
        F["Parser"]
        G["NamedEntityRecognizer"]
        H["SementicRoleLabeller"]
        I["CustomizedSegmentor"]
    end
    
    subgraph "Pybind11_Interface" ["pybind11 Interface Layer"]
        J["PYBIND11_MODULE(pyltp, m)"]
        K["py::class_ bindings"]
        L["Type conversions"]
    end
    
    subgraph "CPP_LTP_Core" ["C++ LTP Core"]
        M["segmentor_dll"]
        N["postagger_dll"]
        O["parser_dll"]
        P["ner_dll"]
        Q["srl_dll"]
        R["SplitSentence"]
    end
    
    subgraph "External_Resources" ["External Resources"]
        S["Model Files (.model)"]
        T["Lexicon Files (.txt)"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> J
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
    
    L --> M
    L --> N
    L --> O
    L --> P
    L --> Q
    L --> R
    
    M -.-> S
    N -.-> S
    O -.-> S
    P -.-> S
    Q -.-> S
    
    D -.-> T
    E -.-> T
    I -.-> T
```

This architecture enables efficient processing by keeping computationally intensive operations in C++ while providing a user-friendly Python interface. The pybind11 layer handles automatic type conversions and memory management between Python and C++.

Sources: [src/pyltp.cpp:1-414]()

## Core NLP Components

The system implements six primary NLP components, each encapsulated as both a C++ struct and a corresponding Python class. Each component follows a consistent pattern of model loading, processing, and resource management.

### Component Class Hierarchy

```mermaid
graph TB
    subgraph "Python_Classes" ["Python Classes (pybind11 exposed)"]
        A["SentenceSplitter"]
        B["Segmentor"]
        C["CustomizedSegmentor"]
        D["Postagger"]
        E["Parser"]
        F["NamedEntityRecognizer"]
        G["SementicRoleLabeller"]
    end
    
    subgraph "CPP_Wrapper_Structs" ["C++ Wrapper Structs"]
        H["struct SentenceSplitter"]
        I["struct Segmentor"]
        J["struct CustomizedSegmentor"]
        K["struct Postagger"]
        L["struct Parser"]
        M["struct NamedEntityRecognizer"]
        N["struct SementicRoleLabeller"]
    end
    
    subgraph "LTP_Core_Functions" ["LTP Core Functions"]
        O["SplitSentence()"]
        P["segmentor_create_segmentor()"]
        Q["segmentor_segment()"]
        R["postagger_create_postagger()"]
        S["postagger_postag()"]
        T["parser_create_parser()"]
        U["parser_parse()"]
        V["ner_create_recognizer()"]
        W["ner_recognize()"]
        X["srl_load_resource()"]
        Y["srl_dosrl()"]
    end
    
    A --> H
    B --> I
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
    
    H --> O
    I --> P
    I --> Q
    J --> P
    J --> Q
    K --> R
    K --> S
    L --> T
    L --> U
    M --> V
    M --> W
    N --> X
    N --> Y
```

Each component maintains a `void *model` pointer to the underlying C++ model instance and implements standard methods for processing and resource cleanup.

Sources: [src/pyltp.cpp:31-266]()

## pybind11 Binding Architecture

The binding layer uses pybind11 to expose C++ functionality to Python. This layer handles type conversions, memory management, and Python context management protocols.

### Binding Implementation Pattern

```mermaid
graph LR
    subgraph "Python_Side" ["Python Side"]
        A["Python List[str]"]
        B["Python str"]
        C["Python Tuple"]
    end
    
    subgraph "Pybind11_Conversion" ["pybind11 Automatic Conversion"]
        D["py::stl converter"]
        E["std::string converter"]
        F["std::pair converter"]
    end
    
    subgraph "CPP_Side" ["C++ Side"]
        G["std::vector<std::string>"]
        H["std::string"]
        I["std::pair<int, std::string>"]
    end
    
    subgraph "Context_Management" ["Context Management"]
        J["__enter__() method"]
        K["__exit__() method"]
        L["release() method"]
    end
    
    A <--> D
    B <--> E
    C <--> F
    
    D <--> G
    E <--> H
    F <--> I
    
    J --> L
    K --> L
```

The binding implementation leverages pybind11's automatic type conversion system and implements Python context manager protocol for resource management.

Sources: [src/pyltp.cpp:317-414](), [src/pyltp.cpp:22-24]()

## Build System Architecture

pyltp uses a hybrid build system combining CMake for C++ compilation and setuptools for Python packaging. This approach handles the complex requirements of a mixed-language project.

### Build Process Flow

```mermaid
graph TD
    subgraph "Python_Build_Entry" ["Python Build Entry Point"]
        A["setup.py"]
        B["CMakeExtension"]
        C["CMakeBuild"]
    end
    
    subgraph "CMake_Configuration" ["CMake Configuration Phase"]
        D["CMakeLists.txt"]
        E["CMAKE_ARGS environment"]
        F["Platform detection"]
        G["Generator selection"]
    end
    
    subgraph "Compilation_Phase" ["Compilation Phase"]
        H["C++ source compilation"]
        I["Static library linking"]
        J["pybind11 module creation"]
    end
    
    subgraph "Platform_Handling" ["Platform-Specific Handling"]
        K["MSVC generator config"]
        L["Unix Ninja build"]
        M["macOS cross-compile"]
    end
    
    subgraph "Output_Generation" ["Output Generation"]
        N["Python extension module"]
        O["Wheel packaging"]
        P["Distribution upload"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    G --> H
    H --> I
    I --> J
    
    F --> K
    F --> L
    F --> M
    
    J --> N
    N --> O
    O --> P
```

The `CMakeBuild` class extends setuptools' `build_ext` to integrate CMake compilation into the Python packaging workflow.

Sources: [setup.py:1-155](), [setup.py:25-117]()

## Data Flow Architecture

Data flows through the system in a pipeline pattern, with each component consuming the output of previous stages while maintaining clean interfaces between processing steps.

### NLP Processing Data Flow

```mermaid
graph TD
    subgraph "Input_Stage" ["Input Stage"]
        A["Raw Chinese Text"]
        B["sentence.split()"]
        C["Individual Sentences"]
    end
    
    subgraph "Segmentation_Stage" ["Word Segmentation Stage"]
        D["Segmentor.segment()"]
        E["std::vector<std::string> words"]
        F["segmentor_segment()"]
    end
    
    subgraph "POS_Tagging_Stage" ["POS Tagging Stage"]
        G["Postagger.postag()"]
        H["std::vector<std::string> postags"]
        I["postagger_postag()"]
    end
    
    subgraph "Advanced_Processing" ["Advanced Processing"]
        J["Parser.parse()"]
        K["std::vector<ParseResult>"]
        L["NamedEntityRecognizer.recognize()"]
        M["std::vector<std::string> netags"]
        N["SementicRoleLabeller.label()"]
        O["std::vector<SementicRole>"]
    end
    
    subgraph "Type_Conversions" ["pybind11 Type Conversions"]
        P["Python list ↔ std::vector"]
        Q["Python str ↔ std::string"]
        R["Python tuple ↔ std::pair"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> F
    F --> E
    E --> G
    
    G --> I
    I --> H
    H --> J
    H --> L
    
    J --> K
    L --> M
    K --> N
    H --> N
    N --> O
    
    D -.-> P
    G -.-> P
    J -.-> P
    J -.-> R
    L -.-> P
    N -.-> R
    
    P -.-> Q
```

The data flow demonstrates how pybind11 automatically handles type conversions at each stage, enabling seamless integration between Python collections and C++ STL containers.

Sources: [src/pyltp.cpp:48-56](), [src/pyltp.cpp:122-130](), [src/pyltp.cpp:158-174](), [src/pyltp.cpp:199-208](), [src/pyltp.cpp:237-253]()

## Memory Management and Resource Lifecycle

pyltp implements explicit resource management to handle the lifecycle of C++ model instances. Each component follows a consistent pattern of initialization, usage, and cleanup.

### Resource Management Pattern

| Component | Initialization Function | Processing Function | Cleanup Function |
|-----------|------------------------|-------------------|------------------|
| `Segmentor` | `segmentor_create_segmentor()` | `segmentor_segment()` | `segmentor_release_segmentor()` |
| `Postagger` | `postagger_create_postagger()` | `postagger_postag()` | `postagger_release_postagger()` |
| `Parser` | `parser_create_parser()` | `parser_parse()` | `parser_release_parser()` |
| `NamedEntityRecognizer` | `ner_create_recognizer()` | `ner_recognize()` | `ner_release_recognizer()` |
| `SementicRoleLabeller` | `srl_load_resource()` | `srl_dosrl()` | `srl_release_resource()` |

Each Python class implements context manager methods (`__enter__` and `__exit__`) that automatically call the appropriate cleanup functions, ensuring proper resource deallocation even in exceptional circumstances.

Sources: [src/pyltp.cpp:58-63](), [src/pyltp.cpp:132-137](), [src/pyltp.cpp:176-181](), [src/pyltp.cpp:210-215](), [src/pyltp.cpp:255-259](), [src/pyltp.cpp:338-342]()

---

# Page: System Design

# System Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [src/pyltp.cpp](src/pyltp.cpp)
- [tests/basic_test.py](tests/basic_test.py)

</details>



This document provides a comprehensive overview of pyltp's layered architecture, explaining how Python interfaces connect to C++ NLP components through pybind11 bindings. The design implements a clean three-layer separation that maintains high performance while providing a Pythonic API.

For information about the build system that compiles these components, see [Build System](#4.2). For details on the specific pybind11 binding implementation, see [Python Bindings Implementation](#4.3).

## Layered Architecture Overview

The pyltp system follows a three-layer architecture that separates concerns while enabling efficient data flow between Python and C++ components:

**System Architecture Layers**
```mermaid
graph TB
    subgraph "Python Interface Layer"
        A[SentenceSplitter] 
        B[Segmentor]
        C[Postagger]
        D[Parser] 
        E[NamedEntityRecognizer]
        F[SementicRoleLabeller]
        G[CustomizedSegmentor]
    end
    
    subgraph "Binding Layer (pybind11)"
        H["pyltp.cpp"]
        I["PYBIND11_MODULE"]
        J["py::class_ definitions"]
        K["Type conversions"]
    end
    
    subgraph "C++ LTP Library Layer"
        L["segmentor_dll.h"]
        M["postag_dll.h"] 
        N["parser_dll.h"]
        O["ner_dll.h"]
        P["srl_dll.h"]
        Q["SplitSentence.h"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I
    I --> J
    J --> K
    
    K --> L
    K --> M
    K --> N
    K --> O
    K --> P
    K --> Q
    
    style A fill:#f9f9f9
    style H fill:#e8e8e8
    style L fill:#d4d4d4
```

Sources: [src/pyltp.cpp:1-414](), [.gitmodules:1-7]()

## Python Interface Layer

The Python interface layer provides six primary NLP processing classes, each designed as a stateful wrapper around C++ functionality. These classes follow consistent patterns for initialization, processing, and resource management.

| Class | Primary Method | Input Type | Output Type | Model Required |
|-------|---------------|------------|-------------|----------------|
| `SentenceSplitter` | `split()` | `std::string` | `std::vector<std::string>` | No |
| `Segmentor` | `segment()` | `std::string` | `std::vector<std::string>` | Yes |
| `CustomizedSegmentor` | `segment()` | `std::string` | `std::vector<std::string>` | Yes |
| `Postagger` | `postag()` | `std::vector<std::string>` | `std::vector<std::string>` | Yes |
| `Parser` | `parse()` | `words + postags` | `std::vector<ParseResult>` | Yes |
| `NamedEntityRecognizer` | `recognize()` | `words + postags` | `std::vector<std::string>` | Yes |
| `SementicRoleLabeller` | `label()` | `words + postags + parse` | `std::vector<SementicRole>` | Yes |

**Class Lifecycle Pattern**
```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initialized: "__init__(model_path)"
    Initialized --> Processing: "process_method()"
    Processing --> Initialized: "return results"
    Initialized --> Released: "release()"
    Released --> [*]
    
    note right of Initialized
        Context manager support:
        __enter__() and __exit__()
    end note
```

Each class implements the context manager protocol through `__enter__` and `__exit__` methods, enabling Python `with` statement usage for automatic resource cleanup.

Sources: [src/pyltp.cpp:31-266](), [src/pyltp.cpp:324-413]()

## Binding Layer Implementation

The binding layer in `src/pyltp.cpp` uses pybind11 to create seamless integration between Python and C++. The implementation follows a consistent pattern for each NLP component.

**Binding Structure Pattern**
```mermaid
graph LR
    A["Python Call"] --> B["pybind11 Wrapper"]
    B --> C["C++ Struct Method"]
    C --> D["LTP DLL Function"]
    D --> E["C++ Results"]
    E --> F["pybind11 Conversion"]
    F --> G["Python Objects"]
    
    style B fill:#f0f0f0
    style F fill:#f0f0f0
```

The key binding patterns implemented include:

**Resource Management Pattern**: Each wrapper struct maintains a `void* model` pointer and implements proper cleanup:

```cpp
// Pattern used by Segmentor, Postagger, Parser, etc.
struct Segmentor {
  void *model;
  void release() {
    if (model != NULL) {
      segmentor_release_segmentor(model);
      model = NULL;
    }
  }
};
```

**Type Definition Pattern**: Complex return types are defined using STL containers:
- `ParseResult`: `std::pair<int, std::string>` for dependency parsing results
- `ArgRange`: `std::pair<int, int>` for semantic role argument ranges
- `Arg`: `std::pair<std::string, ArgRange>` for semantic role arguments
- `SementicRole`: `std::pair<int, std::vector<Arg>>` for complete semantic roles

**Module Registration Pattern**: The `PYBIND11_MODULE` macro defines the Python module interface:

```cpp
PYBIND11_MODULE(pyltp, m) {
  py::class_<Segmentor>(m, "Segmentor")
    .def(py::init<const char *, const char *, const char *>())
    .def("segment", &Segmentor::segment)
    .def("release", &Segmentor::release)
    // Context manager support
    .def("__enter__", [&](Segmentor &s) { return s; })
    .def("__exit__", [&](Segmentor &s, ...) { s.release(); });
}
```

Sources: [src/pyltp.cpp:317-414](), [src/pyltp.cpp:41-266]()

## C++ Library Integration

The wrapper structs serve as adapters between the pybind11 interface and the underlying LTP C++ library. Each wrapper encapsulates model loading, processing calls, and resource cleanup.

**Library Integration Architecture**
```mermaid
graph TB
    subgraph "Wrapper Structs"
        A["Segmentor::segment()"]
        B["Postagger::postag()"] 
        C["Parser::parse()"]
        D["NamedEntityRecognizer::recognize()"]
        E["SementicRoleLabeller::label()"]
        F["SentenceSplitter::split()"]
    end
    
    subgraph "LTP DLL Functions"
        G["segmentor_segment()"]
        H["postagger_postag()"]
        I["parser_parse()"]
        J["ner_recognize()"]
        K["srl_dosrl()"]
        L["SplitSentence()"]
    end
    
    subgraph "Model Management"
        M["segmentor_create_segmentor()"]
        N["postagger_create_postagger()"]
        O["parser_create_parser()"]
        P["ner_create_recognizer()"]
        Q["srl_load_resource()"]
    end
    
    A --> G
    B --> H  
    C --> I
    D --> J
    E --> K
    F --> L
    
    G --> M
    H --> N
    I --> O
    J --> P
    K --> Q
    
    style A fill:#e8f4f8
    style G fill:#f8f8f8
    style M fill:#f0f8f0
```

**Key Integration Patterns**:

1. **Model Loading**: Each component loads its model during construction through dedicated creation functions
2. **Error Handling**: Null model checks with stderr output for debugging
3. **Memory Management**: Explicit cleanup through component-specific release functions
4. **Data Conversion**: Automatic conversion between STL containers and LTP internal formats

**Special Cases**:
- `SentenceSplitter` is stateless and uses a static method pattern
- `SementicRoleLabeller` uses a global resource loading pattern rather than per-instance models
- `Parser` requires head adjustment (decrementing by 1) for compatibility with LTP indexing

Sources: [src/pyltp.cpp:15-20](), [src/pyltp.cpp:31-266]()

## Data Flow and Type Conversions

The system handles automatic type conversions between Python objects and C++ STL containers through pybind11's built-in conversion mechanisms.

**Data Flow Through Processing Pipeline**
```mermaid
flowchart LR
    A["Python str/list"] --> B["pybind11 Converter"]
    B --> C["std::string/std::vector"]
    C --> D["LTP Processing"]
    D --> E["std::vector Results"]
    E --> F["pybind11 Converter"]
    F --> G["Python list/tuple"]
    
    subgraph "Type Mappings"
        H["str ↔ std::string"]
        I["list ↔ std::vector"]
        J["tuple ↔ std::pair"]
    end
    
    B -.-> H
    B -.-> I
    F -.-> I
    F -.-> J
    
    style B fill:#e8f4f8
    style F fill:#e8f4f8
```

**Key Type Conversion Patterns**:

| Python Type | C++ Type | Usage |
|-------------|----------|-------|
| `str` | `std::string` | Input sentences, model paths |
| `List[str]` | `std::vector<std::string>` | Word lists, POS tags, NE tags |
| `Tuple[int, str]` | `std::pair<int, std::string>` | Parse results (head, relation) |
| `List[Tuple[int, str]]` | `std::vector<ParseResult>` | Complete parse trees |
| `Complex nested structures` | `std::vector<SementicRole>` | Semantic role labeling results |

**Memory and Resource Management Flow**:
- Model loading occurs once during object construction
- Processing methods are stateless and thread-safe for read operations
- Explicit `release()` calls or context manager exit triggers cleanup
- Exception safety through RAII patterns in the C++ wrapper structs

Sources: [src/pyltp.cpp:22-24](), [src/pyltp.cpp:151-266](), [src/pyltp.cpp:317-414]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains pyltp's hybrid build system, which combines CMake for C++ compilation with setuptools for Python packaging. It covers the technical implementation details of how the build process compiles the C++ LTP library, creates Python bindings, and packages everything into distributable wheels.

For information about the CI/CD pipeline that automates this build process, see [Release Process & CI/CD](#5.3). For details about building from source as a developer, see [Building from Source](#5.1).

## System Overview

pyltp uses a hybrid build system that integrates CMake (for C++ compilation) with setuptools (for Python packaging). This approach is necessary because pyltp wraps a complex C++ library (LTP) with multiple static libraries and dependencies.

### Build System Architecture

```mermaid
flowchart TD
    A["pyproject.toml"] --> B["setuptools.build_meta"]
    B --> C["setup.py"]
    C --> D["CMakeExtension"]
    C --> E["CMakeBuild"]
    
    E --> F["cmake configure"]
    F --> G["CMakeLists.txt"]
    G --> H["pybind11_add_module"]
    G --> I["LTP static libraries"]
    
    I --> J["segmentor_static_lib"]
    I --> K["postagger_static_lib"] 
    I --> L["parser_static_lib"]
    I --> M["ner_static_lib"]
    I --> N["srl_static_lib"]
    I --> O["splitsnt_static_lib"]
    
    H --> P["pyltp.so/.pyd"]
    J --> P
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
    
    P --> Q["Python wheel"]
    
    style D fill:#e1f5fe
    style E fill:#e1f5fe
    style G fill:#fff3e0
    style P fill:#e8f5e8
```

**Build System Flow**: The build process starts with `pyproject.toml` defining build requirements, then `setup.py` coordinates between setuptools and CMake to compile C++ libraries and create the final Python extension module.

Sources: [pyproject.toml:1-8](), [setup.py:119-155](), [CMakeLists.txt:1-25]()

## setuptools Integration

The core of the build system lies in two custom classes that extend setuptools to work with CMake: `CMakeExtension` and `CMakeBuild`.

### CMakeExtension Class

The `CMakeExtension` class extends setuptools' `Extension` to represent a CMake-based extension module rather than a traditional C extension:

```mermaid
classDiagram
    class Extension {
        +__init__(name, sources)
    }
    
    class CMakeExtension {
        +sourcedir: str
        +__init__(name, sourcedir='')
    }
    
    Extension <|-- CMakeExtension
    
    class setup_call {
        +ext_modules: List[CMakeExtension]
        +cmdclass: dict
    }
    setup_call --> CMakeExtension : "pyltp"
```

**CMakeExtension Definition**: Instead of specifying C source files, `CMakeExtension` only needs a source directory where CMakeLists.txt is located.

Sources: [setup.py:19-22](), [setup.py:151]()

### CMakeBuild Class

The `CMakeBuild` class extends `build_ext` to handle the actual compilation process using CMake instead of the standard C compiler:

| Build Phase | Implementation | Key Configuration |
|-------------|----------------|-------------------|
| **Configuration** | `cmake configure` with platform-specific args | `CMAKE_LIBRARY_OUTPUT_DIRECTORY`, `PYTHON_EXECUTABLE` |
| **Compilation** | `cmake --build` with parallel support | `CMAKE_BUILD_TYPE`, `CMAKE_BUILD_PARALLEL_LEVEL` |
| **Platform Detection** | Windows architecture mapping | `PLAT_TO_CMAKE` dictionary |
| **Generator Selection** | Ninja preferred, MSVC fallback | `CMAKE_GENERATOR` environment variable |

Sources: [setup.py:25-117]()

### Platform-Specific Build Logic

The build system handles multiple platforms with different configuration requirements:

```mermaid
flowchart LR
    A["CMakeBuild.build_extension"] --> B{"Platform Detection"}
    
    B --> C["Windows (MSVC)"]
    B --> D["macOS (Darwin)"]
    B --> E["Linux/Unix"]
    
    C --> F["PLAT_TO_CMAKE mapping"]
    F --> G["Architecture flags: -A Win32/x64/ARM/ARM64"]
    
    D --> H["ARCHFLAGS parsing"]
    H --> I["CMAKE_OSX_ARCHITECTURES"]
    
    E --> J["Ninja generator"]
    J --> K["ninja executable path"]
    
    G --> L["cmake configure"]
    I --> L
    K --> L
    
    L --> M["cmake --build"]
    M --> N["pyltp extension module"]
```

**Platform-Specific Configuration**: The build system adapts CMake arguments based on the target platform, handling Windows architecture specifications, macOS cross-compilation, and Linux build optimization.

Sources: [setup.py:10-16](), [setup.py:75-100](), [setup.py:57-74]()

## CMake Configuration

The `CMakeLists.txt` file defines the actual compilation targets and dependencies for the C++ components:

### Build Targets and Dependencies

```mermaid
graph TB
    A["CMakeLists.txt"] --> B["add_subdirectory(pybind11)"]
    A --> C["add_subdirectory(ltp)"]
    
    A --> D["pybind11_add_module(pyltp src/pyltp.cpp)"]
    
    D --> E["target_link_libraries"]
    E --> F["pybind11::module"]
    E --> G["ner_static_lib"]
    E --> H["parser_static_lib"]
    E --> I["postagger_static_lib"]
    E --> J["segmentor_static_lib"]
    E --> K["splitsnt_static_lib"]
    E --> L["srl_static_lib"]
    
    D --> M["target_include_directories"]
    M --> N["ltp/include"]
    
    D --> O["target_compile_definitions"]
    O --> P["VERSION_INFO"]
```

**CMake Target Structure**: The main `pyltp` module depends on all six LTP static libraries and includes the LTP headers for compilation.

Sources: [CMakeLists.txt:1-25]()

### Compilation Settings

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **C++ Standard** | `CMAKE_CXX_STANDARD=14` | Required for LTP library compatibility |
| **Module Type** | `pybind11_add_module` | Creates Python extension module |
| **Include Directories** | `ltp/include` | Access to LTP C++ headers |
| **Version Info** | `EXAMPLE_VERSION_INFO` | Passes version from setup.py to C++ |

Sources: [CMakeLists.txt:4](), [CMakeLists.txt:8](), [CMakeLists.txt:19-22](), [CMakeLists.txt:23-24]()

## Build Process Flow

The complete build process involves multiple stages coordinated between setuptools and CMake:

```mermaid
sequenceDiagram
    participant pip as "pip install"
    participant setuptools as "setuptools"
    participant CMakeBuild as "CMakeBuild"
    participant cmake as "cmake"
    participant ninja as "ninja/make"
    
    pip->>setuptools: Install request
    setuptools->>CMakeBuild: build_extension(CMakeExtension("pyltp"))
    
    CMakeBuild->>cmake: configure with platform args
    cmake->>cmake: Parse CMakeLists.txt
    cmake->>cmake: Configure pybind11 submodule
    cmake->>cmake: Configure ltp submodule
    
    CMakeBuild->>cmake: --build with parallel jobs
    cmake->>ninja: Generate build files
    ninja->>ninja: Compile C++ sources
    ninja->>ninja: Link static libraries
    ninja->>ninja: Create pyltp.so/.pyd
    
    ninja-->>CMakeBuild: Extension module ready
    CMakeBuild-->>setuptools: Build complete
    setuptools-->>pip: Package installed
```

**Build Sequence**: The build process coordinates between multiple tools, with setuptools orchestrating the overall process and CMake handling the C++ compilation details.

Sources: [setup.py:115-116](), [CMakeLists.txt:5-6]()

## Build Requirements and Dependencies

The build system requires specific tools and libraries to be available:

### Build-Time Dependencies

From `pyproject.toml`, the build system requires:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| **setuptools** | >=42 | Python package building |
| **wheel** | latest | Wheel format support |
| **cmake** | >=3.12 | C++ build system |

Additional runtime dependencies detected automatically:
- **ninja** (optional): Faster parallel builds
- **pybind11**: C++ Python binding library
- **LTP C++ library**: Core NLP functionality

Sources: [pyproject.toml:2-6](), [setup.py:64-73]()

### Environment Variables

The build system respects several environment variables for customization:

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `DEBUG` | Build configuration | Release mode |
| `CMAKE_GENERATOR` | Build tool selection | Ninja (preferred) |
| `CMAKE_ARGS` | Additional CMake arguments | None |
| `CMAKE_BUILD_PARALLEL_LEVEL` | Parallel compilation jobs | Auto-detected |
| `ARCHFLAGS` | macOS architecture flags | Native architecture |

Sources: [setup.py:33-34](), [setup.py:38](), [setup.py:51-52](), [setup.py:104-109](), [setup.py:98-100]()

## Build Artifacts

The build process generates several key artifacts:

### Primary Output

The main build artifact is the compiled Python extension module:
- **Linux/macOS**: `pyltp.so` (shared object)
- **Windows**: `pyltp.pyd` (Python extension DLL)

This module contains all the C++ functionality from the LTP static libraries, wrapped with pybind11 bindings.

### Intermediate Artifacts

During the build process, several intermediate files are created:
- CMake build files in `build_temp` directory
- Compiled object files for each static library
- Generated binding code from pybind11

Sources: [setup.py:27-31](), [setup.py:111-113]()

---

# Page: Python Bindings Implementation

# Python Bindings Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [src/pyltp.cpp](src/pyltp.cpp)

</details>



This document explains the technical implementation of Python bindings in pyltp, focusing on how the `pybind11` framework exposes C++ LTP library functionality to Python users. It covers the binding layer architecture, data type conversions, resource management, and module registration mechanisms.

For information about the overall system architecture, see [System Design](#4.1). For details about building and compiling these bindings, see [Build System](#4.2).

## Binding Layer Architecture

The Python bindings in pyltp use a wrapper-based architecture where C++ structs serve as intermediaries between Python objects and the underlying LTP C++ library. This design provides clean separation between the Python interface and native C++ implementations.

```mermaid
graph TB
    subgraph "Python Layer"
        A["import pyltp"]
        B["seg = pyltp.Segmentor()"]
        C["words = seg.segment(text)"]
    end
    
    subgraph "pybind11 Binding Layer"
        D["PYBIND11_MODULE(pyltp, m)"]
        E["py::class_<Segmentor>"]
        F["Segmentor struct wrapper"]
    end
    
    subgraph "C++ LTP Library Interface"
        G["segmentor_create_segmentor()"]
        H["segmentor_segment()"]
        I["segmentor_release_segmentor()"]
    end
    
    subgraph "Native LTP Implementation"
        J["Static Libraries"]
        K["segmentor_static_lib"]
        L["Model Loading & Processing"]
    end
    
    A --> D
    B --> E
    C --> F
    
    E --> F
    F --> G
    F --> H
    F --> I
    
    G --> K
    H --> K
    I --> K
    
    K --> L
    J --> L
```

**Sources**: [src/pyltp.cpp:317-414]()

## Core NLP Component Bindings

Each NLP component is implemented as a C++ struct that wraps the corresponding LTP library functions. The binding layer exposes these structs as Python classes with consistent interfaces.

```mermaid
graph LR
    subgraph "Python Classes"
        A["SentenceSplitter"]
        B["Segmentor"] 
        C["Postagger"]
        D["Parser"]
        E["NamedEntityRecognizer"]
        F["SementicRoleLabeller"]
    end
    
    subgraph "C++ Wrapper Structs"
        G["SentenceSplitter"]
        H["Segmentor"]
        I["Postagger"] 
        J["Parser"]
        K["NamedEntityRecognizer"]
        L["SementicRoleLabeller"]
    end
    
    subgraph "LTP C Library Functions"
        M["SplitSentence()"]
        N["segmentor_segment()"]
        O["postagger_postag()"]
        P["parser_parse()"]
        Q["ner_recognize()"]
        R["srl_dosrl()"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
    
    G --> M
    H --> N
    I --> O
    J --> P
    K --> Q
    L --> R
```

**Sources**: [src/pyltp.cpp:31-266](), [src/pyltp.cpp:324-401]()

## Data Type Conversion System

The bindings handle automatic conversion between Python and C++ data types using pybind11's built-in conversion mechanisms and custom type definitions for complex structures.

### String and Vector Conversions

| Python Type | C++ Type | Usage |
|-------------|----------|--------|
| `str` | `std::string` | Input text, model paths |
| `List[str]` | `std::vector<std::string>` | Word lists, tag lists |
| `List[Tuple[int, str]]` | `std::vector<ParseResult>` | Parse tree results |
| `List[Tuple[int, List[Tuple[str, Tuple[int, int]]]]]` | `std::vector<SementicRole>` | Semantic role structures |

### Complex Type Definitions

The bindings define several custom types to handle structured NLP data:

```mermaid
flowchart TD
    subgraph "Python Return Types"
        A["List[str] - Word segments"]
        B["List[str] - POS tags"] 
        C["List[Tuple[int, str]] - Parse results"]
        D["List[str] - NER tags"]
        E["List[SementicRole] - SRL results"]
    end
    
    subgraph "C++ Internal Types"
        F["std::vector<std::string>"]
        G["std::vector<std::string>"]
        H["std::vector<ParseResult>"]
        I["std::vector<std::string>"]
        J["std::vector<SementicRole>"]
    end
    
    subgraph "Type Aliases"
        K["typedef std::pair<int, std::string> ParseResult"]
        L["typedef std::pair<int, int> ArgRange"]
        M["typedef std::pair<std::string, ArgRange> Arg"]
        N["typedef std::pair<int, std::vector<Arg>> SementicRole"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    H --> K
    J --> L
    J --> M
    J --> N
```

**Sources**: [src/pyltp.cpp:151](), [src/pyltp.cpp:228-230](), [src/pyltp.cpp:22-24]()

## Resource Management Implementation

Each NLP component implements a consistent resource management pattern with explicit model loading, processing, and cleanup phases.

### Model Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Loading : Constructor called
    Loading --> Loaded : Model loaded successfully
    Loading --> Error : Model loading failed
    Loaded --> Processing : segment/postag/parse/recognize/label
    Processing --> Loaded : Operation complete
    Loaded --> Released : release() called
    Released --> [*]
    Error --> [*]
    
    note right of Loading
        model = create_xxx(model_path)
        model != NULL check
    end note
    
    note right of Released
        xxx_release_xxx(model)
        model = NULL
    end note
```

### Context Manager Support

All NLP components implement Python context manager protocol through `__enter__` and `__exit__` methods:

```mermaid
sequenceDiagram
    participant Python as "Python Code"
    participant Binding as "pybind11 Binding"
    participant Wrapper as "C++ Wrapper"
    participant LTP as "LTP Library"
    
    Python->>Binding: with Segmentor() as seg:
    Binding->>Wrapper: __enter__()
    Wrapper->>Wrapper: return self
    Wrapper-->>Binding: self reference
    Binding-->>Python: segmentor object
    
    Python->>Binding: seg.segment(text)
    Binding->>Wrapper: segment()
    Wrapper->>LTP: segmentor_segment()
    LTP-->>Wrapper: results
    Wrapper-->>Binding: std::vector<std::string>
    Binding-->>Python: List[str]
    
    Python->>Binding: exit context
    Binding->>Wrapper: __exit__(exc_type, exc_value, traceback)
    Wrapper->>Wrapper: release()
    Wrapper->>LTP: segmentor_release_segmentor()
    LTP-->>Wrapper: cleanup complete
```

**Sources**: [src/pyltp.cpp:338-342](), [src/pyltp.cpp:58-63]()

## Module Registration Process

The `PYBIND11_MODULE` macro creates the Python module and registers all component classes with their methods and properties.

### Class Registration Pattern

Each NLP component follows a consistent registration pattern:

```mermaid
graph TD
    subgraph "Module Registration"
        A["PYBIND11_MODULE(pyltp, m)"]
        B["Set __version__ attribute"]
    end
    
    subgraph "Class Registration Steps"
        C["py::class_<ComponentType>(m, 'ComponentName')"]
        D[".def(py::init<args>(), docstring, py::arg mappings)"]
        E[".def('method_name', &ComponentType::method)"]
        F[".def('__enter__', lambda_function)"]
        G[".def('__exit__', lambda_function)"]
    end
    
    subgraph "Registered Components"
        H["SentenceSplitter"]
        I["Segmentor"]
        J["CustomizedSegmentor"]
        K["Postagger"]
        L["Parser"]
        M["NamedEntityRecognizer"]
        N["SementicRoleLabeller"]
    end
    
    A --> B
    A --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    C --> M
    C --> N
```

### Constructor Argument Handling

The bindings use pybind11's argument specification system to handle optional parameters and provide proper Python signatures:

| Component | Required Args | Optional Args | Default Values |
|-----------|---------------|---------------|----------------|
| `Segmentor` | `model_path` | `lexicon_path`, `force_lexicon_path` | `nullptr`, `nullptr` |
| `CustomizedSegmentor` | `base_model_path` | `customized_model_path`, `lexicon_path` | `nullptr`, `nullptr` |
| `Postagger` | `model_path` | `lexicon_path` | `nullptr` |
| `Parser` | `model_path` | - | - |
| `NamedEntityRecognizer` | `model_path` | - | - |
| `SementicRoleLabeller` | `model_path` | - | - |

**Sources**: [src/pyltp.cpp:328-335](), [src/pyltp.cpp:344-350](), [src/pyltp.cpp:359-363]()

## Error Handling and Diagnostics

The binding layer implements error handling through model state checking and standard error output for debugging purposes.

### Model State Validation

```mermaid
flowchart TD
    A["Method Called"] --> B{"model != NULL?"}
    B -->|Yes| C["Execute LTP Function"]
    B -->|No| D["std::cerr << Error Message"]
    C --> E["Return Results"]
    D --> F["Return Empty Results"]
    
    G["Constructor"] --> H["Load Model"]
    H --> I{"Loading Successful?"}
    I -->|Yes| J["model = valid_pointer"]
    I -->|No| K["model = NULL"]
    J --> L["Ready for Processing"]
    K --> M["Error State"]
```

**Sources**: [src/pyltp.cpp:50-55](), [src/pyltp.cpp:124-129](), [src/pyltp.cpp:164-168]()

## Conditional Feature Support

The binding system supports optional features through preprocessor directives, allowing for different build configurations:

### SDGraphParser Conditional Compilation

The `SDGraphParser` component is only included when the `SDPG` preprocessor flag is defined, demonstrating how the binding layer supports optional functionality:

```mermaid
graph TB
    subgraph "Preprocessing"
        A["#ifdef SDPG"]
        B["#include 'ltp/lstm_sdparser_dll.h'"]
        C["SDGraphParser struct definition"]
        D["SDGraphParser binding registration"]
        E["#endif"]
    end
    
    subgraph "Build Configuration"
        F["CMake SDPG Option"]
        G["Conditional Library Linking"]
        H["Feature Availability"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    F --> G
    G --> H
    H --> A
```

**Sources**: [src/pyltp.cpp:268-315](), [src/pyltp.cpp:402-413]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This document explains how pyltp packages are created, built, and distributed to end users through PyPI. It covers the packaging configuration, file inclusion manifests, cross-platform wheel building, and automated CI/CD pipeline that handles distribution.

For information about the build system internals, see [Build System](#4.2). For details about the CI/CD pipeline implementation, see [Release Process & CI/CD](#5.3).

## Distribution Architecture

The pyltp package distribution system uses a hybrid approach combining setuptools for Python packaging with CMake for C++ compilation. The system generates both source distributions (sdist) and binary wheels for multiple platforms.

**Distribution Architecture Overview**

```mermaid
graph TD
    subgraph "Source Code"
        A[setup.py]
        B[MANIFEST.in]
        C[src/pyltp.cpp]
        D[CMakeLists.txt]
        E[ltp submodule]
        F[pybind11 submodule]
    end
    
    subgraph "Build Configuration"
        G[CMakeExtension]
        H[CMakeBuild]
        I[File Inclusion Rules]
    end
    
    subgraph "Distribution Formats"
        J[Source Distribution]
        K[Binary Wheels]
        L[Platform-specific Wheels]
    end
    
    subgraph "Target Platforms"
        M[Windows x64/x86]
        N[macOS x64/arm64]
        O[Linux x64/x86]
        P[Linux musllinux]
    end
    
    A --> G
    A --> H
    B --> I
    C --> G
    D --> H
    E --> H
    F --> H
    
    G --> J
    H --> K
    I --> J
    
    K --> L
    L --> M
    L --> N
    L --> O
    L --> P
    
    style A fill:#e3f2fd
    style B fill:#e3f2fd
    style J fill:#fff3e0
    style K fill:#fff3e0
```

Sources: [setup.py:1-155](), [MANIFEST.in:1-24](), [.github/workflows/ci.yml:1-136]()

## Package Configuration

The package configuration is defined in `setup.py`, which implements a custom build system to handle the C++ compilation requirements. The configuration uses two main classes: `CMakeExtension` and `CMakeBuild`.

### Setup Configuration

The main package metadata and build configuration is defined in the `setup()` call:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `name` | `'pyltp'` | Package name on PyPI |
| `version` | `'0.4.0'` | Current package version |
| `ext_modules` | `[CMakeExtension("pyltp")]` | Custom C++ extension |
| `cmdclass` | `{"build_ext": CMakeBuild}` | Custom build command |
| `python_requires` | `">=3.6"` | Minimum Python version |
| `zip_safe` | `False` | Prevents zip installation |

**Custom Extension Classes**

```mermaid
classDiagram
    class Extension {
        +__init__(name, sources)
    }
    
    class CMakeExtension {
        +__init__(name, sourcedir)
        +sourcedir: str
    }
    
    class build_ext {
        +build_extension(ext)
    }
    
    class CMakeBuild {
        +build_extension(ext)
        +_configure_cmake_args()
        +_handle_platform_specific_args()
    }
    
    Extension <|-- CMakeExtension
    build_ext <|-- CMakeBuild
    
    CMakeExtension --> CMakeBuild : "used by"
```

Sources: [setup.py:19-23](), [setup.py:25-117](), [setup.py:119-155]()

### Build Process Implementation

The `CMakeBuild` class handles platform-specific compilation by configuring CMake arguments and managing the build process:

**Platform-Specific Configuration**

```mermaid
flowchart TD
    A[CMakeBuild.build_extension] --> B["Detect Platform"]
    B --> C{Platform Type}
    
    C -->|Windows| D["Configure MSVC"]
    C -->|macOS| E["Configure Darwin"]
    C -->|Linux| F["Configure Unix"]
    
    D --> G["Set PLAT_TO_CMAKE mapping"]
    D --> H["Handle architecture flags"]
    
    E --> I["Process ARCHFLAGS"]
    E --> J["Set CMAKE_OSX_ARCHITECTURES"]
    
    F --> K["Configure Ninja if available"]
    F --> L["Set standard Unix flags"]
    
    G --> M["Execute cmake configure"]
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N["Execute cmake build"]
    N --> O["Generate Extension"]
```

The platform mapping is defined as:
- `"win32"`: `"Win32"`
- `"win-amd64"`: `"x64"`  
- `"win-arm32"`: `"ARM"`
- `"win-arm64"`: `"ARM64"`

Sources: [setup.py:10-16](), [setup.py:25-117]()

## File Inclusion Manifest

The `MANIFEST.in` file defines which files are included in the source distribution. This is critical for ensuring all necessary source files are available when building from source.

### Inclusion Rules

| Pattern | Purpose |
|---------|---------|
| `include README.md` | Documentation |
| `include CHANGES.rst` | Changelog |
| `recursive-include src *.cpp` | Python binding source |
| `recursive-include ltp/src *.h *.hpp *.cpp` | C++ LTP library sources |
| `recursive-include ltp/thirdparty/* *` | Third-party dependencies |
| `graft pybind11/include` | pybind11 headers |
| `global-include CMakeLists.txt *.cmake` | Build configuration |

**File Inclusion Structure**

```mermaid
graph TD
    subgraph "Core Project Files"
        A["README.md"]
        B["CHANGES.rst"]
        C["src/*.cpp"]
    end
    
    subgraph "LTP Library Sources"
        D["ltp/src/framework/*"]
        E["ltp/src/segmentor/*"]
        F["ltp/src/postagger/*"]
        G["ltp/src/ner/*"]
        H["ltp/src/parser.n/*"]
        I["ltp/src/srl/*"]
    end
    
    subgraph "Third-party Dependencies"
        J["ltp/thirdparty/boost/*"]
        K["ltp/thirdparty/dynet/*"]
        L["ltp/thirdparty/eigen/*"]
        M["ltp/thirdparty/jsoncpp/*"]
        N["ltp/thirdparty/maxent/*"]
    end
    
    subgraph "Build System"
        O["pybind11/include/*"]
        P["CMakeLists.txt"]
        Q["*.cmake"]
    end
    
    subgraph "Source Distribution"
        R["pyltp-0.4.0.tar.gz"]
    end
    
    A --> R
    B --> R
    C --> R
    D --> R
    E --> R
    F --> R
    G --> R
    H --> R
    I --> R
    J --> R
    K --> R
    L --> R
    M --> R
    N --> R
    O --> R
    P --> R
    Q --> R
```

Sources: [MANIFEST.in:1-24]()

## CI/CD Distribution Pipeline

The automated distribution pipeline is implemented through GitHub Actions, which builds packages for multiple platforms and uploads them to PyPI upon release.

### Build Jobs Architecture

The CI workflow defines four main build jobs:

**CI/CD Job Structure**

```mermaid
flowchart TD
    subgraph "Build Jobs"
        A["build_sdist"]
        B["build_wheels_x64"]
        C["build_wheels_x86"]
        D["build_wheels_musl"]
    end
    
    subgraph "Platforms"
        E["ubuntu-latest"]
        F["windows-latest"]
        G["macos-latest"]
    end
    
    subgraph "Architectures"
        H["x64/amd64"]
        I["x86/32-bit"]
        J["arm64/universal2"]
        K["musllinux"]
    end
    
    subgraph "Outputs"
        L["Source Distribution"]
        M["Binary Wheels"]
        N["Platform Wheels"]
    end
    
    subgraph "Distribution"
        O["PyPI Upload"]
        P["Artifact Storage"]
    end
    
    A --> L
    B --> E
    B --> F
    B --> G
    C --> E
    D --> E
    
    B --> H
    C --> I
    B --> J
    D --> K
    
    L --> P
    B --> M
    C --> M
    D --> M
    M --> N
    N --> P
    
    P --> Q["upload_all"]
    Q --> O
```

### Build Configuration Details

Each build job uses `cibuildwheel` with specific configuration:

| Job | OS Matrix | Architecture | Skip Patterns |
|-----|-----------|--------------|---------------|
| `build_wheels_x64` | ubuntu, windows, macos | `auto64`, `auto` | `*-musllinux_*` |
| `build_wheels_x86` | ubuntu only | `auto32` | `*-musllinux_*` |
| `build_wheels_musl` | ubuntu only | `auto32` | Only build `*-musllinux_*` |

**Wheel Building Process**

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant CBW as "cibuildwheel"
    participant CMake as "CMake Build"
    participant PyPI as "PyPI"
    
    GH->>CBW: "Trigger wheel build"
    CBW->>CMake: "Configure for platform"
    CMake->>CMake: "Compile C++ extensions"
    CMake->>CBW: "Built extension"
    CBW->>CBW: "Package wheel"
    CBW->>GH: "Upload artifacts"
    
    Note over GH: "On release event"
    GH->>PyPI: "Publish all artifacts"
```

Sources: [.github/workflows/ci.yml:13-136]()

## Distribution Formats

pyltp is distributed in two main formats through PyPI:

### Source Distribution (SDist)

The source distribution contains all source code and build configuration files needed to compile the package from scratch. It is built using:

```bash
pipx run build --sdist
```

The SDist includes:
- All files specified in `MANIFEST.in`
- Python binding source code
- Complete LTP C++ library source
- Third-party dependency sources
- Build system configuration

### Binary Wheels

Binary wheels contain pre-compiled extensions for specific platforms, eliminating the need for users to have build tools installed. The wheels are built for:

**Platform Coverage**

| Platform | Architecture | Wheel Tags |
|----------|-------------|------------|
| Windows | x64, x86 | `win_amd64`, `win32` |
| macOS | x64, arm64 | `macosx_*_x86_64`, `macosx_*_arm64` |
| Linux | x64, x86 | `linux_x86_64`, `linux_i686` |
| Linux (musl) | x64, x86 | `musllinux_*_x86_64`, `musllinux_*_i686` |

The wheel building process automatically handles:
- Cross-platform CMake configuration
- Architecture-specific compilation flags  
- Dynamic library bundling and path resolution
- Metadata generation and validation

Sources: [.github/workflows/ci.yml:33-115](), [setup.py:96-101]()

## Upload and Distribution

The final distribution step occurs automatically when a GitHub release is published:

1. **Artifact Collection**: All build job artifacts are downloaded
2. **Metadata Validation**: `twine check` validates package metadata
3. **PyPI Upload**: Packages are uploaded using PyPI credentials
4. **Availability**: Users can install via `pip install pyltp`

The upload process uses the `pypa/gh-action-pypi-publish` action with stored credentials, ensuring secure automated publishing.

Sources: [.github/workflows/ci.yml:117-136]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CHANGES.rst](CHANGES.rst)

</details>



This page provides an overview of the development environment, build processes, and contribution workflow for the pyltp project. It covers the essential information developers need to understand the project structure, build system, and CI/CD pipeline.

For detailed step-by-step instructions on building from source, see [Building from Source](#5.1). For contribution guidelines and coding standards, see [Contributing Guidelines](#5.2). For information about the automated release process, see [Release Process & CI/CD](#5.3).

## Development Environment Overview

The pyltp project uses a multi-layered development environment that combines Python packaging with C++ compilation through a sophisticated build system.

### Development Architecture

```mermaid
graph TB
    subgraph "Developer Environment"
        A["Local Repository"]
        B["Git Submodules"]
        C["CMake Build"]
        D["Python setuptools"]
    end
    
    subgraph "Source Control"
        E[".git/"]
        F["ltp submodule"]
        G["pybind11 submodule"]
        H[".gitignore"]
    end
    
    subgraph "Build Artifacts"
        I["build/ directory"]
        J["dist/ directory"]
        K["pyltp.egg-info/"]
        L["wheelhouse/"]
    end
    
    subgraph "Development Tools"
        M[".github/workflows/ci.yml"]
        N[".github/ISSUE_TEMPLATE.md"]
        O[".github/PULL_REQUEST_TEMPLATE.md"]
        P["CHANGES.rst"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    C --> I
    D --> J
    D --> K
    
    M --> L
    
    F --> C
    G --> C
    C --> D
    
    style A fill:#e1f5fe
    style I fill:#fff3e0
    style M fill:#f3e5f5
```

The development environment manages several key components:
- **Git submodules** for the core `ltp` C++ library and `pybind11` bindings framework
- **Hybrid build system** combining CMake for C++ compilation and setuptools for Python packaging
- **Artifact management** with separate directories for build outputs and distribution packages
- **GitHub integration** with templates and workflows for collaboration

Sources: [.gitignore:1-34](), [.github/workflows/ci.yml:1-136](), [.github/ISSUE_TEMPLATE.md:1-55](), [.github/PULL_REQUEST_TEMPLATE.md:1-29]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions to orchestrate a comprehensive build and distribution pipeline that produces packages for multiple platforms and architectures.

### Build Pipeline Flow

```mermaid
flowchart TD
    subgraph "Trigger Events"
        A["workflow_dispatch"]
        B["pull_request"]
        C["push to master"]
        D["release published"]
    end
    
    subgraph "Build Jobs"
        E["build_sdist"]
        F["build_wheels_x64"]
        G["build_wheels_x86"]
        H["build_wheels_musl"]
    end
    
    subgraph "Platform Matrix"
        I["ubuntu-latest"]
        J["windows-latest"]
        K["macos-latest"]
    end
    
    subgraph "Build Tools"
        L["pipx run build --sdist"]
        M["pypa/cibuildwheel@v2.8.0"]
        N["pipx run twine check"]
    end
    
    subgraph "Artifacts"
        O["dist/*.tar.gz"]
        P["wheelhouse/*.whl"]
        Q["artifact uploads"]
    end
    
    subgraph "Distribution"
        R["upload_all job"]
        S["pypa/gh-action-pypi-publish@v1.5.0"]
        T["PyPI release"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> L
    F --> M
    G --> M
    H --> M
    
    F --> I
    F --> J
    F --> K
    G --> I
    H --> I
    
    L --> O
    M --> P
    N --> O
    
    O --> Q
    P --> Q
    
    Q --> R
    D --> R
    R --> S
    S --> T
    
    style E fill:#e1f5fe
    style R fill:#e8f5e8
    style T fill:#ffcdd2
```

The CI/CD pipeline executes multiple build jobs in parallel:
- **`build_sdist`** creates source distributions using `pipx run build --sdist`
- **`build_wheels_x64`** builds 64-bit wheels across `ubuntu-latest`, `windows-latest`, and `macos-latest`
- **`build_wheels_x86`** builds 32-bit wheels (currently Linux only)
- **`build_wheels_musl`** builds musl-based Linux wheels for `*-musllinux_x86_64` and `*-musllinux_i686`
- **`upload_all`** coordinates final publication to PyPI using `pypa/gh-action-pypi-publish@v1.5.0`

Sources: [.github/workflows/ci.yml:13-136]()

## Development Workflow

The project follows established GitHub-based collaboration patterns with specific templates and processes for issue tracking and pull requests.

### Contribution Process Flow

```mermaid
flowchart LR
    subgraph "Issue Management"
        A["GitHub Issues"]
        B[".github/ISSUE_TEMPLATE.md"]
        C["问题类型 identification"]
        D["Bug reports / Feature requests"]
    end
    
    subgraph "Code Contribution"
        E["Fork Repository"]
        F["Feature Branch"]
        G["submodules: true checkout"]
        H["Local Development"]
    end
    
    subgraph "Pull Request Process"
        I[".github/PULL_REQUEST_TEMPLATE.md"]
        J["Description Changes"]
        K["Motivation and Context"]
        L["Testing verification"]
        M["Types of changes checklist"]
    end
    
    subgraph "Integration"
        N["CI/CD validation"]
        O["Code review"]
        P["Merge to master"]
        Q["Release pipeline"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    E --> F
    F --> G
    G --> H
    
    H --> I
    I --> J
    I --> K
    I --> L
    I --> M
    
    M --> N
    N --> O
    O --> P
    P --> Q
    
    style B fill:#fff3e0
    style I fill:#f3e5f5
    style N fill:#e8f5e8
```

The development workflow incorporates both Chinese and English templates to accommodate the international developer community. Key process elements include:

- **Issue templates** with structured sections for `问题类型` (problem type), `出错场景` (error scenario), and environment details
- **Pull request templates** requiring description of changes, motivation, testing methodology, and change type classification
- **Submodule management** with `submodules: true` checkout requirements due to dependencies on `ltp` and `pybind11`

Sources: [.github/ISSUE_TEMPLATE.md:1-55](), [.github/PULL_REQUEST_TEMPLATE.md:1-29](), [.github/workflows/ci.yml:20-21]()

## Build System Integration

The project uses a hybrid approach combining multiple build systems and package managers to handle the complexity of Python-C++ integration.

| Component | Tool | Purpose | Configuration |
|-----------|------|---------|---------------|
| C++ Compilation | CMake | Build native libraries | `CMakeLists.txt` |
| Python Packaging | setuptools | Create Python packages | `setup.py` |
| Wheel Building | cibuildwheel | Multi-platform wheels | `CIBW_*` environment variables |
| Distribution | PyPI | Package distribution | `pypa/gh-action-pypi-publish` |
| Dependency Management | Git submodules | External dependencies | `ltp`, `pybind11` submodules |

The build system handles several architecture combinations:
- **x64 platforms**: `CIBW_ARCHS_MACOS: auto`, `CIBW_ARCHS_WINDOWS: auto64`, `CIBW_ARCHS_LINUX: auto64`
- **x86 platforms**: `CIBW_ARCHS_LINUX: auto32` (Linux only)
- **musl targets**: `*-musllinux_x86_64`, `*-musllinux_i686`

Sources: [.github/workflows/ci.yml:51-56](), [.github/workflows/ci.yml:80-84](), [.github/workflows/ci.yml:106-109]()

## Project History and Maintenance

The project has undergone significant architectural evolution to address build complexity and maintainability challenges:

```mermaid
timeline
    title "pyltp Development History"
    
    2017-12-05 : "LTP 3.4.0 Compatibility"
               : "升级更新兼容 LTP 3.4.0"
    
    2020-07-30 : "Pybind11 Migration"
               : "使用 Pybind11 生成 Python 绑定"
               : "减少维护困难"
    
    2022-07-23 : "Build System Fix"
               : "修复编译失败的问题"
```

The transition to `pybind11` in 2020 represents a significant architectural decision to reduce maintenance complexity, while the 2022 build system improvements addressed compilation issues that arose from the complex multi-platform build requirements.

Sources: [CHANGES.rst:1-3]()

## Development Environment Requirements

Developers working on pyltp need to understand several key requirements:

- **Submodule initialization** is critical due to dependencies on external repositories
- **Multi-platform testing** via GitHub Actions ensures compatibility across operating systems
- **Hybrid build knowledge** covering both CMake and Python packaging ecosystems
- **Model file separation** means development testing requires separate model downloads

The `.gitignore` configuration excludes several important development artifacts including `build/`, `dist/`, `ltp_data/`, and `pyltp.egg-info/`, indicating the separation between source code and generated build artifacts.

Sources: [.gitignore:11-32]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for building pyltp from source code. This process involves compiling C++ components, managing git submodules, and creating Python extension modules through a hybrid CMake/setuptools build system.

For general installation using pip, see [Installation & Setup](#2). For information about the build system architecture, see [Build System](#4.2).

## Prerequisites

Building pyltp from source requires several dependencies and tools:

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Python** | 3.6+ | Runtime and development headers |
| **CMake** | 3.0+ | C++ build configuration |
| **C++ Compiler** | C++14 support | Compiling LTP libraries |
| **Git** | Any recent version | Submodule management |

### Platform-Specific Requirements

**Linux/macOS:**
- GCC 4.9+ or Clang with C++14 support
- Make or Ninja build system
- Python development headers (`python3-dev` or `python3-devel`)

**Windows:**
- Visual Studio 2015+ or Build Tools for Visual Studio
- Windows SDK

**macOS:**
- Xcode Command Line Tools
- May require `MACOSX_DEPLOYMENT_TARGET=10.7` for compatibility

Sources: [README.md:54](), [setup.py:96-100]()

## Build System Architecture

The pyltp build system uses a hybrid approach combining CMake for C++ compilation and setuptools for Python packaging:

### Build Process Flow

```mermaid
flowchart TD
    A["git clone HIT-SCIR/pyltp"] --> B["git submodule init"]
    B --> C["git submodule update"]
    C --> D["python setup.py build_ext"]
    
    D --> E["CMakeBuild.build_extension()"]
    E --> F["CMake Configuration"]
    F --> G["Platform Detection"]
    G --> H["Compiler Setup"]
    H --> I["Generate Build Files"]
    I --> J["C++ Compilation"]
    J --> K["Link Static Libraries"]
    K --> L["Create Python Module"]
    L --> M["pyltp.so/.pyd"]
    
    subgraph "Submodules"
        N["ltp/ (C++ NLP Library)"]
        O["pybind11/ (Python Bindings)"]
    end
    
    subgraph "Build Artifacts"
        P["segmentor_static_lib"]
        Q["postagger_static_lib"]
        R["parser_static_lib"]
        S["ner_static_lib"]
        T["srl_static_lib"]
        U["splitsnt_static_lib"]
    end
    
    C --> N
    C --> O
    F --> N
    F --> O
    J --> P
    J --> Q
    J --> R
    J --> S
    J --> T
    J --> U
    K --> P
    K --> Q
    K --> R
    K --> S
    K --> T
    K --> U
```

### Component Integration During Build

```mermaid
graph TB
    subgraph "Source Files"
        A["setup.py"]
        B["CMakeLists.txt"]
        C["src/pyltp.cpp"]
    end
    
    subgraph "Git Submodules"
        D["ltp/"]
        E["pybind11/"]
    end
    
    subgraph "Build Classes"
        F["CMakeExtension"]
        G["CMakeBuild"]
    end
    
    subgraph "CMake Targets"
        H["pyltp module target"]
        I["LTP static libraries"]
    end
    
    subgraph "Build Output"
        J["pyltp.cpython-*.so"]
        K["Build artifacts in build/"]
    end
    
    A --> F
    A --> G
    G --> B
    B --> H
    H --> C
    H --> D
    H --> E
    D --> I
    I --> J
    H --> J
    J --> K
```

Sources: [setup.py:19-25](), [setup.py:25-117](), [CMakeLists.txt:1-25]()

## Step-by-Step Build Instructions

### 1. Clone Repository with Submodules

```bash
git clone https://github.com/HIT-SCIR/pyltp
cd pyltp
git submodule init
git submodule update
```

The submodule initialization is critical as it downloads:
- `ltp/`: The core C++ NLP library
- `pybind11/`: The Python-C++ binding framework

Sources: [README.md:47-51](), [.gitmodules:1-7]()

### 2. Build and Install

#### Development Build
```bash
python setup.py build_ext --inplace
```

#### Installation Build
```bash
python setup.py install
```

#### Create Distribution Wheel
```bash
python setup.py bdist_wheel
```

The build process typically takes 5+ minutes due to C++ compilation of the LTP libraries.

Sources: [README.md:44-56](), [README.md:63-67]()

### 3. Platform-Specific Considerations

**macOS Compatibility Issues:**
```bash
MACOSX_DEPLOYMENT_TARGET=10.7 python setup.py install
```

**Windows Architecture Selection:**
The build system automatically detects platform architecture using the `PLAT_TO_CMAKE` mapping in [setup.py:10-16]().

Sources: [README.md:54](), [setup.py:10-16]()

## Build Configuration Options

### Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `DEBUG` | Enable debug build | `DEBUG=1 python setup.py build_ext` |
| `CMAKE_GENERATOR` | Override CMake generator | `CMAKE_GENERATOR=Ninja` |
| `CMAKE_ARGS` | Additional CMake arguments | `CMAKE_ARGS="-DCUSTOM_FLAG=ON"` |
| `CMAKE_BUILD_PARALLEL_LEVEL` | Parallel build jobs | `CMAKE_BUILD_PARALLEL_LEVEL=4` |

### CMake Configuration Details

The `CMakeBuild` class in [setup.py:25-117]() handles platform-specific configuration:

**Key CMake Arguments:**
- `-DCMAKE_LIBRARY_OUTPUT_DIRECTORY`: Output location for compiled module
- `-DPYTHON_EXECUTABLE`: Python interpreter path  
- `-DCMAKE_BUILD_TYPE`: Debug or Release configuration
- `-DEXAMPLE_VERSION_INFO`: Version passed to C++ code

**Generator Selection:**
- Linux/macOS: Prefers Ninja if available, falls back to Make
- Windows: Uses Visual Studio generators with architecture detection

Sources: [setup.py:33-55](), [setup.py:57-94]()

## Build System Components

### CMakeExtension Class

The `CMakeExtension` class extends setuptools' `Extension` to handle CMake-based builds instead of traditional distutils compilation:

```python
class CMakeExtension(Extension):
    def __init__(self, name, sourcedir=''):
        Extension.__init__(self, name, sources=[])
        self.sourcedir = os.path.abspath(sourcedir)
```

### CMakeBuild Class

The `CMakeBuild` class customizes the build process by:
1. Configuring CMake with appropriate arguments
2. Detecting platform and compiler capabilities  
3. Invoking CMake to generate build files
4. Executing the actual compilation

Key methods in [setup.py:26-117]():
- Platform detection and CMake argument setup
- Ninja build system integration when available
- Windows-specific architecture handling
- macOS cross-compilation support

Sources: [setup.py:19-23](), [setup.py:25-117]()

### CMake Target Configuration

The `CMakeLists.txt` file defines the `pyltp` module target and its dependencies:

```cmake
pybind11_add_module(pyltp src/pyltp.cpp)
target_link_libraries(
    pyltp PRIVATE
    pybind11::module
    ner_static_lib
    parser_static_lib
    postagger_static_lib
    segmentor_static_lib
    splitsnt_static_lib
    srl_static_lib
)
```

This links all LTP static libraries into the final Python extension module.

Sources: [CMakeLists.txt:8-18]()

## Common Build Issues and Solutions

### Submodule Issues
**Problem:** Build fails with missing LTP or pybind11 headers
**Solution:** Ensure submodules are properly initialized:
```bash
git submodule update --init --recursive
```

### Compilation Time
**Problem:** Build takes very long (5+ minutes)
**Solution:** Use parallel compilation:
```bash
CMAKE_BUILD_PARALLEL_LEVEL=4 python setup.py build_ext
```

### Platform-Specific Compiler Issues
**Problem:** C++14 compiler not found
**Solution:** Install appropriate development tools:
- Linux: `sudo apt-get install build-essential`
- macOS: `xcode-select --install`
- Windows: Install Visual Studio Build Tools

### Memory Issues During Build
**Problem:** Compilation fails due to insufficient memory
**Solution:** Reduce parallel build level or increase system memory

Sources: [README.md:55](), [setup.py:104-109]()

## Development vs Production Builds

### Development Build
```bash
python setup.py build_ext --inplace
```
- Builds extension in source directory
- Faster iteration for development
- Debug symbols included if `DEBUG=1`

### Production Build  
```bash
python setup.py bdist_wheel
```
- Creates distributable wheel package
- Optimized for size and performance
- Suitable for deployment

The build configuration automatically selects Release mode unless `DEBUG` environment variable is set.

Sources: [setup.py:33-34](), [README.md:63-67]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [tests/basic_test.py](tests/basic_test.py)

</details>



This document provides comprehensive guidelines for contributing to the `pyltp` project, including development workflow, code standards, testing requirements, and submission processes. It covers both code contributions and issue reporting for the Python wrapper components of the project.

For information about building pyltp from source, see [Building from Source](#5.1). For details about the CI/CD pipeline and release process, see [Release Process & CI/CD](#5.3).

## Development Workflow Overview

The pyltp project follows a standard GitHub-based development workflow with specific considerations for its hybrid Python/C++ architecture and multi-platform distribution requirements.

### Contribution Process Flow

```mermaid
flowchart TD
    A["Fork pyltp Repository"] --> B["Clone Forked Repository"]
    B --> C["Initialize Submodules<br/>git submodule update --init"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Run Local Tests<br/>pytest tests/"]
    F --> G["Test Build Process<br/>python setup.py build"]
    G --> H["Update Documentation"]
    H --> I["Commit Changes"]
    I --> J["Push to Fork"]
    J --> K["Create Pull Request"]
    K --> L["CI/CD Pipeline Runs<br/>cibuildwheel tests"]
    L --> M{CI Passes?}
    M -->|No| N["Fix Issues"]
    N --> E
    M -->|Yes| O["Code Review"]
    O --> P{Review Approved?}
    P -->|No| Q["Address Feedback"]
    Q --> E
    P -->|Yes| R["Merge to Main"]
```

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-29](), [pyproject.toml:12-17]()

### Repository Structure for Contributors

```mermaid
graph TB
    subgraph "Source Code"
        A["src/pyltp.cpp<br/>Python bindings"]
        B["ltp/<br/>C++ submodule"]
        C["pybind11/<br/>Binding framework"]
    end
    
    subgraph "Build Configuration"
        D["CMakeLists.txt<br/>C++ build rules"]
        E["setup.py<br/>Python packaging"]
        F["pyproject.toml<br/>Build system config"]
    end
    
    subgraph "Testing & CI"
        G["tests/basic_test.py<br/>Test suite"]
        H[".github/workflows/<br/>CI configuration"]
        I["pyproject.toml<br/>cibuildwheel settings"]
    end
    
    subgraph "Documentation"
        J[".github/ISSUE_TEMPLATE.md<br/>Issue guidelines"]
        K[".github/PULL_REQUEST_TEMPLATE.md<br/>PR guidelines"]
        L["README.md<br/>Project overview"]
    end
    
    subgraph "Build Artifacts"
        M[".gitignore<br/>Excluded files"]
        N["build/<br/>CMake output"]
        O["dist/<br/>Python packages"]
        P["pyltp.egg-info/<br/>Package metadata"]
    end
    
    A --> D
    D --> E
    E --> F
    
    G --> I
    I --> H
    
    N --> M
    O --> M
    P --> M
```

**Sources:** [.gitignore:1-34](), [pyproject.toml:1-17](), [tests/basic_test.py:1-3]()

## Issue Reporting Guidelines

The project maintains bilingual issue templates to support both Chinese and English-speaking contributors. Issues should be properly categorized and include sufficient detail for reproduction.

### Issue Classification Process

| Issue Type | Description | Repository |
|------------|-------------|------------|
| Python API Issues | Problems with `pyltp` Python interface | `HIT-SCIR/pyltp` |
| Algorithm Issues | Core NLP algorithm problems | `HIT-SCIR/ltp` |
| Build Issues | Compilation or installation failures | `HIT-SCIR/pyltp` |
| Documentation Issues | Missing or incorrect documentation | `HIT-SCIR/pyltp` |

### Required Issue Information

Based on the issue template structure in [.github/ISSUE_TEMPLATE.md:1-55](), contributors must provide:

#### For Chinese Issues
- **问题类型** (Issue Type): Build failure, memory error, crash, etc.
- **出错场景** (Error Scenario): Specific conditions when error occurs
- **代码片段** (Code Snippet): Minimal reproduction case
- **如何复现** (Reproduction Steps): Step-by-step instructions
- **运行环境** (Environment): OS, Python version, dependencies
- **期望结果** (Expected Result): What should happen instead

#### For English Issues
- **What** is affected: Component or functionality impacted
- **When** does it occur: Specific timing or conditions
- **Where** in code: API calls or code sections involved
- **How** to replicate: Detailed reproduction steps
- **Environment**: OS, Python version, related tools
- **Expected behavior**: Desired outcome

**Sources:** [.github/ISSUE_TEMPLATE.md:1-55]()

## Pull Request Process

All code contributions must follow the established pull request workflow with specific requirements for the pyltp project's multi-language architecture.

### Pull Request Requirements

Based on [.github/PULL_REQUEST_TEMPLATE.md:1-29](), each pull request must include:

#### Required Sections
- **Description Changes**: Detailed explanation of modifications
- **Motivation and Context**: Problem being solved or feature being added
- **Testing Details**: How changes were validated
- **Change Type**: Bug fix, new feature, or breaking change

#### Pre-submission Checklist
- [ ] Code follows project style guidelines
- [ ] Changes include appropriate documentation updates
- [ ] All tests pass locally
- [ ] Build process completes successfully
- [ ] Submodules are properly updated if needed

### Testing Requirements

The project uses a minimal testing framework with specific CI integration:

```python
# Example from tests/basic_test.py
def test_main():
    assert True
```

**CI Testing Configuration:**
- Uses `pytest` for test execution: [pyproject.toml:13]()
- Tests run via `cibuildwheel`: [pyproject.toml:13-14]()
- Excludes certain platform combinations: [pyproject.toml:15]()
- Cleans build artifacts between runs: [pyproject.toml:17]()

**Sources:** [tests/basic_test.py:1-3](), [pyproject.toml:12-17]()

## Code Standards and Style

The project enforces specific code formatting and style guidelines through automated tools configured in the build system.

### Python Code Style

The project uses `black` and `isort` for consistent Python code formatting:

```toml
[tool.isort]
profile = "black"
```

### Build System Standards

Contributors working on build system components should understand:

- **CMake Integration**: C++ compilation handled via CMake
- **Setuptools Compatibility**: Python packaging via setuptools
- **Multi-platform Support**: CI builds for Windows, macOS, Linux
- **Submodule Management**: Proper handling of `ltp` and `pybind11` submodules

**Sources:** [pyproject.toml:9-11]()

## Build and CI Considerations

The project's complex build system requires special attention when contributing changes that affect compilation or packaging.

### Build System Components

```mermaid
flowchart LR
    subgraph "Contributor Changes"
        A["Source Code<br/>src/pyltp.cpp"]
        B["Build Config<br/>CMakeLists.txt"]
        C["Python Setup<br/>setup.py"]
    end
    
    subgraph "Build Process"
        D["CMake Configure"]
        E["C++ Compile"]
        F["Python Package"]
    end
    
    subgraph "CI Pipeline"
        G["cibuildwheel"]
        H["Multi-platform Builds"]
        I["Test Execution<br/>pytest tests/"]
    end
    
    subgraph "Validation"
        J["Build Artifacts<br/>dist/"]
        K["Test Results"]
        L["Package Verification"]
    end
    
    A --> D
    B --> D
    C --> F
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    I --> K
    J --> L
    K --> L
```

### CI/CD Pipeline Requirements

The `cibuildwheel` configuration in [pyproject.toml:12-17]() defines:
- **Test Command**: `pytest {project}/tests`
- **Test Dependencies**: Uses `[test]` extras
- **Platform Exclusions**: Skips `*universal2:arm64`
- **Build Isolation**: Removes `{project}/build` before each build

### Ignored Files and Build Artifacts

The [.gitignore:1-34]() configuration excludes:
- Build directories: `build/`, `dist/`, `cmake-*`
- Generated files: `include/`, `lib/`, `bin/`
- Package metadata: `pyltp.egg-info/`
- Model data: `ltp_data/`
- Documentation builds: `doc/_build/`, `doc/_static/`, `doc/_templates/`

**Sources:** [pyproject.toml:12-17](), [.gitignore:1-34]()

## Getting Started as a Contributor

1. **Fork and Clone**: Fork the repository and clone locally
2. **Submodule Setup**: Run `git submodule update --init --recursive`
3. **Environment Setup**: Install development dependencies
4. **Build Test**: Verify local build process works
5. **Make Changes**: Follow the workflow and standards outlined above
6. **Submit PR**: Use the provided templates and follow review process

Contributors should familiarize themselves with the project's hybrid architecture and ensure their development environment can handle both Python and C++ compilation requirements.

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-29](), [.github/ISSUE_TEMPLATE.md:1-55](), [pyproject.toml:1-17]()

---

# Page: Release Process & CI/CD

# Release Process & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGES.rst](CHANGES.rst)

</details>



This document describes the automated build, testing, and release pipeline used to create and distribute pyltp packages. The CI/CD system handles multi-platform compilation, wheel generation, and PyPI publishing through GitHub Actions workflows.

For information about building pyltp manually from source, see [Building from Source](#5.1). For details about the underlying build system architecture, see [Build System](#4.2).

## Overview

The pyltp project uses GitHub Actions to automate the entire release pipeline, from source code changes to PyPI distribution. The system builds binary wheels for multiple platforms and architectures, creates source distributions, and automatically publishes releases when GitHub releases are created.

**GitHub Actions Workflow Structure**

```mermaid
flowchart TD
    A["Trigger Events"] --> B["build_sdist"]
    A --> C["build_wheels_x64"] 
    A --> D["build_wheels_x86"]
    A --> E["build_wheels_musl"]
    
    B --> F["upload_all"]
    C --> F
    D --> F 
    E --> F
    
    F --> G["PyPI Publication"]
    
    subgraph "Trigger Conditions"
        H["workflow_dispatch"]
        I["pull_request"] 
        J["push to master"]
        K["release published"]
    end
    
    subgraph "Build Jobs"
        B
        C
        D
        E
    end
    
    subgraph "Distribution"
        F
        G
    end
    
    H --> A
    I --> A
    J --> A
    K --> A
```

**Sources:** [.github/workflows/ci.yml:1-136]()

## Workflow Triggers

The CI/CD pipeline activates under four different conditions, each serving a specific purpose in the development and release cycle.

| Trigger | Purpose | Builds Created | PyPI Upload |
|---------|---------|----------------|-------------|
| `workflow_dispatch` | Manual testing | All platforms | No |
| `pull_request` | PR validation | All platforms | No |
| `push` to `master` | Integration testing | All platforms | No |
| `release` published | Official release | All platforms | Yes |

The workflow configuration uses GitHub's event system to determine when builds should run:

**Sources:** [.github/workflows/ci.yml:3-11]()

## Build Matrix and Platform Support

The CI/CD system creates binary wheels for multiple operating systems and CPU architectures through separate build jobs that run in parallel.

**Platform and Architecture Matrix**

```mermaid
graph TB
    subgraph "build_wheels_x64"
        A["ubuntu-latest<br/>Linux x64"]
        B["windows-latest<br/>Windows x64"] 
        C["macos-latest<br/>macOS x64"]
    end
    
    subgraph "build_wheels_x86"
        D["ubuntu-latest<br/>Linux x86"]
    end
    
    subgraph "build_wheels_musl"
        E["ubuntu-latest<br/>Alpine Linux x64"]
        F["ubuntu-latest<br/>Alpine Linux x86"]
    end
    
    subgraph "build_sdist"
        G["ubuntu-latest<br/>Source Distribution"]
    end
    
    subgraph "Environment Variables"
        H["CIBW_ARCHS_LINUX"]
        I["CIBW_ARCHS_WINDOWS"] 
        J["CIBW_ARCHS_MACOS"]
        K["CIBW_SKIP"]
        L["CIBW_BUILD"]
    end
    
    A --> H
    B --> I
    C --> J
    D --> H
    E --> L
    F --> L
    
    A -.-> K
    B -.-> K
    C -.-> K
    D -.-> K
```

The system uses `cibuildwheel` environment variables to control which platforms and architectures are built:

- **x64 builds**: Use `CIBW_SKIP: "*-musllinux_x86_64 *-musllinux_i686"` to exclude musl variants
- **x86 builds**: Limited to Ubuntu only, with Windows and macOS commented out
- **musl builds**: Specifically target `CIBW_BUILD: "*-musllinux_x86_64 *-musllinux_i686"`

**Sources:** [.github/workflows/ci.yml:33-89](), [.github/workflows/ci.yml:91-115]()

## Build Job Implementation

Each build job follows a consistent pattern using GitHub Actions steps and the `cibuildwheel` tool for cross-platform wheel generation.

**Standard Build Job Flow**

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant CO as "actions/checkout@v3"
    participant CBW as "pypa/cibuildwheel@v2.8.0"
    participant UA as "actions/upload-artifact@v3"
    
    GH->>CO: "Checkout repository"
    CO->>CO: "Initialize submodules: true"
    GH->>CBW: "Build wheels with environment"
    CBW->>CBW: "Configure CIBW_* variables"
    CBW->>CBW: "Execute build matrix"
    GH->>UA: "Upload wheelhouse/*.whl"
    UA->>UA: "Store as artifacts"
```

### Source Distribution Job

The `build_sdist` job creates the source distribution using Python's `build` package:

```
- name: Build SDist
  run: pipx run build --sdist

- name: Check metadata  
  run: pipx run twine check dist/*
```

**Sources:** [.github/workflows/ci.yml:14-31]()

### Wheel Build Jobs

All wheel build jobs use `pypa/cibuildwheel@v2.8.0` with different environment configurations:

- **x64 wheels**: `CIBW_ARCHS_MACOS: auto`, `CIBW_ARCHS_WINDOWS: auto64`, `CIBW_ARCHS_LINUX: auto64`
- **x86 wheels**: `CIBW_ARCHS_LINUX: auto32` (other platforms disabled)
- **musl wheels**: `CIBW_BUILD: "*-musllinux_x86_64 *-musllinux_i686"`

**Sources:** [.github/workflows/ci.yml:45-60](), [.github/workflows/ci.yml:74-89](), [.github/workflows/ci.yml:99-114]()

## Artifact Management and Release Publishing

The CI/CD system uses GitHub Actions artifacts to coordinate between build jobs and the final publishing step.

**Artifact Flow and Publishing Process**

```mermaid
flowchart LR
    subgraph "Build Artifacts"
        A["SDist<br/>dist/*.tar.gz"]
        B["x64 Wheels<br/>wheelhouse/*.whl"] 
        C["x86 Wheels<br/>wheelhouse/*.whl"]
        D["Musl Wheels<br/>wheelhouse/*.whl"]
    end
    
    subgraph "upload_all Job"
        E["actions/download-artifact@v3"]
        F["Consolidate to dist/"]
        G["pypa/gh-action-pypi-publish@v1.5.0"]
    end
    
    subgraph "PyPI Secrets"
        H["PYPI_USERNAME"]
        I["PYPI_PASSWORD"]
    end
    
    subgraph "Release Condition"
        J["github.event_name == 'release'"]
        K["github.event.action == 'published'"]
    end
    
    A --> E
    B --> E  
    C --> E
    D --> E
    
    E --> F
    F --> G
    
    H --> G
    I --> G
    
    J --> G
    K --> G
```

### Release Conditions

The `upload_all` job only executes when both conditions are met:
- `github.event_name == 'release'`  
- `github.event.action == 'published'`

This ensures automatic PyPI publishing only occurs for official GitHub releases, not for development builds or pull requests.

### PyPI Authentication

The publishing process uses repository secrets for authentication:
- `secrets.PYPI_USERNAME`: PyPI account username
- `secrets.PYPI_PASSWORD`: PyPI account password or API token

**Sources:** [.github/workflows/ci.yml:117-136]()

## Configuration Details

The CI/CD pipeline relies on several key configuration elements that control build behavior and platform support.

### Submodule Handling

All jobs use `submodules: true` in the checkout step because pyltp depends on the LTP C++ library and pybind11, both included as Git submodules:

```yaml
- uses: actions/checkout@v3
  with:
    submodules: true
```

### Platform-Specific Architecture Settings

The `cibuildwheel` tool uses environment variables to control which architectures are built on each platform:

| Platform | Environment Variable | Value | Result |
|----------|---------------------|-------|---------|
| Linux x64 | `CIBW_ARCHS_LINUX` | `auto64` | x86_64 wheels |
| Linux x86 | `CIBW_ARCHS_LINUX` | `auto32` | i686 wheels |
| Windows | `CIBW_ARCHS_WINDOWS` | `auto64` | x64 wheels |
| macOS | `CIBW_ARCHS_MACOS` | `auto` | Native arch |

### Skip Patterns

The build system uses `CIBW_SKIP` to exclude certain platform combinations:
- Most jobs skip musl Linux variants: `"*-musllinux_x86_64 *-musllinux_i686"`
- The dedicated musl job explicitly builds only these variants

**Sources:** [.github/workflows/ci.yml:46-56](), [.github/workflows/ci.yml:77-84](), [.github/workflows/ci.yml:103-109]()

## Release History

The project maintains a changelog showing major CI/CD and build system changes:

- **2022-07-23**: Build system fixes to resolve compilation failures
- **2020-07-30**: Migration to Pybind11 for Python bindings, reducing maintenance complexity  
- **2017-12-05**: Compatibility updates for LTP 3.4.0

**Sources:** [CHANGES.rst:1-3]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/changelog.rst](doc/changelog.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)

</details>



This document covers the documentation system used by the pyltp project, which is built using Sphinx and configured for Chinese language content. The system generates user-facing documentation from reStructuredText source files and provides installation guides, API references, and changelog information.

For information about the overall project architecture, see [Architecture](#4). For details about the development workflow, see [Development](#5).

## Documentation Architecture Overview

The pyltp documentation system uses Sphinx to generate HTML documentation from reStructuredText source files. The system is configured specifically for Chinese language content and follows a traditional Sphinx project structure.

```mermaid
graph TB
    subgraph "Source Files"
        A["doc/conf.py<br/>Sphinx Configuration"]
        B["doc/index.rst<br/>Master Document"]
        C["doc/intro.rst<br/>Introduction Content"]
        D["doc/install.rst<br/>Installation Guide"]
        E["doc/api.rst<br/>API Reference"]
        F["doc/changelog.rst<br/>Version History"]
    end
    
    subgraph "Sphinx Build System"
        G["sphinx-build<br/>Documentation Generator"]
        H["alabaster<br/>HTML Theme"]
        I["_templates/<br/>Custom Templates"]
        J["_static/<br/>Static Assets"]
    end
    
    subgraph "Generated Output"
        K["HTML Documentation<br/>Chinese Language"]
        L["LaTeX Output<br/>PDF Generation"]
        M["Manual Pages<br/>Unix man pages"]
        N["Texinfo Format<br/>GNU Info"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H
    I --> G
    J --> G
    
    G --> K
    G --> L
    G --> M
    G --> N
    
    B -.-> C
    B --> D
    B --> E
    B --> F
```

**Documentation Build Architecture**

This diagram shows how Sphinx processes the reStructuredText source files through the build system to generate multiple output formats. The `conf.py` file controls all aspects of the build process.

Sources: [doc/conf.py:1-287](), [doc/index.rst:1-18]()

## Sphinx Configuration Details

The documentation system is configured through the `conf.py` file with specific settings tailored for the pyltp project and Chinese language content.

| Configuration Category | Key Settings | Values |
|------------------------|--------------|---------|
| Project Information | `project` | `'pyltp'` |
| | `copyright` | `'2017, HIT-SCIR'` |
| | `author` | `'HIT-SCIR'` |
| | `version` / `release` | `'0.2.0'` |
| Language Settings | `language` | `'zh_CN'` |
| | `source_suffix` | `'.rst'` |
| | `master_doc` | `'index'` |
| Theme Configuration | `html_theme` | `'alabaster'` |
| | `html_static_path` | `['_static']` |
| | `templates_path` | `['_templates']` |
| Build Settings | `extensions` | `[]` (empty) |
| | `exclude_patterns` | `['_build', 'Thumbs.db', '.DS_Store']` |
| | `pygments_style` | `'sphinx'` |

The configuration supports multiple output formats including HTML, LaTeX, manual pages, and Texinfo, each with specific settings for Chinese language processing.

Sources: [doc/conf.py:48-59](), [doc/conf.py:66-66](), [doc/conf.py:111-111]()

## Content Structure and Organization

The documentation follows a hierarchical structure defined in the master `index.rst` file using Sphinx's `toctree` directive.

```mermaid
graph TD
    subgraph "Document Hierarchy"
        A["index.rst<br/>Master Document<br/>maxdepth: 2"]
        B["intro.rst<br/>Introduction Content<br/>Included via include directive"]
        C["install.rst<br/>Installation Instructions"]
        D["api.rst<br/>API Documentation"]
        E["changelog.rst<br/>Version History"]
    end
    
    subgraph "Content Types"
        F["Installation Guide<br/>pip install procedures<br/>Model file setup"]
        G["API Reference<br/>Class documentation<br/>Method signatures"]
        H["Version History<br/>Release notes<br/>Breaking changes"]
        I["Project Introduction<br/>Overview content<br/>Getting started"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    C --> F
    D --> G
    E --> H
    B --> I
    
    subgraph "Navigation Structure"
        J["Chinese Title: 目录<br/>Table of Contents"]
        K["Hierarchical Navigation<br/>Auto-generated from toctree"]
    end
    
    A --> J
    J --> K
```

**Documentation Content Organization**

The content is organized into distinct sections with clear separation of concerns. The `include` directive pulls introduction content directly into the main page, while other sections are referenced through the `toctree`.

Sources: [doc/index.rst:6-16](), [doc/index.rst:8-8]()

## Sphinx Build Process

The documentation build process transforms reStructuredText source files into multiple output formats through Sphinx's processing pipeline.

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["Source .rst Files<br/>reStructuredText Format"]
        B["conf.py<br/>Configuration Loading"]
        C["_static/ Assets<br/>CSS, Images, JS"]
        D["_templates/<br/>Jinja2 Templates"]
    end
    
    subgraph "Sphinx Processing Engine"
        E["Parser<br/>reStructuredText → doctree"]
        F["Builder Selection<br/>HTML, LaTeX, man, texinfo"]
        G["Theme Application<br/>alabaster theme"]
        H["Language Processing<br/>zh_CN localization"]
    end
    
    subgraph "Output Generation"
        I["HTML Files<br/>Chinese documentation"]
        J["PDF via LaTeX<br/>Manual generation"]
        K["Unix Manual Pages<br/>man format"]
        L["GNU Info Files<br/>texinfo format"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> G
    
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
    H --> L
    
    subgraph "Build Configuration"
        M["htmlhelp_basename: pyltpdoc"]
        N["latex_documents: Manual class"]
        O["man_pages: Section 1"]
        P["texinfo_documents: Miscellaneous"]
    end
    
    F --> M
    F --> N
    F --> O
    F --> P
```

**Sphinx Build Processing Pipeline**

The build system processes multiple output formats simultaneously, with each format having specific configuration parameters defined in `conf.py`.

Sources: [doc/conf.py:205-205](), [doc/conf.py:226-229](), [doc/conf.py:256-259](), [doc/conf.py:270-274]()

## Documentation Maintenance and Updates

The documentation system tracks project changes through a simple changelog format and version management integrated with the Sphinx configuration.

```mermaid
graph TB
    subgraph "Version Management"
        A["conf.py version: 0.2.0<br/>Single source of truth"]
        B["changelog.rst<br/>Manual update log"]
        C["Release Documentation<br/>Synchronized updates"]
    end
    
    subgraph "Update Process"
        D["Code Changes<br/>API modifications"]
        E["Documentation Updates<br/>Manual editing required"]
        F["Version Bumping<br/>conf.py modification"]
        G["Changelog Entry<br/>changelog.rst addition"]
    end
    
    subgraph "Historical Record"
        H["2020年07月30日<br/>Pybind11 migration<br/>Maintenance simplification"]
        I["2017年12月05日<br/>LTP 3.4.0 compatibility<br/>Version upgrade"]
    end
    
    A --> C
    B --> C
    
    D --> E
    E --> F
    F --> G
    G --> C
    
    B --> H
    B --> I
```

**Documentation Maintenance Workflow**

The current changelog shows two major updates: the migration to Pybind11 bindings and the LTP 3.4.0 compatibility update. The documentation version is managed manually in the Sphinx configuration.

Sources: [doc/conf.py:57-59](), [doc/changelog.rst:1-2]()

## Technical Implementation Details

The documentation system uses a minimal Sphinx configuration without additional extensions, relying on core Sphinx functionality for content generation.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `master_doc` | `'index'` | Root document entry point |
| `source_suffix` | `'.rst'` | reStructuredText file recognition |
| `extensions` | `[]` | No additional Sphinx extensions |
| `language` | `'zh_CN'` | Chinese language localization |
| `html_theme` | `'alabaster'` | Clean, readable theme |
| `exclude_patterns` | Build artifacts, system files | Prevents processing of temporary files |

The system generates multiple output formats with specific naming conventions:
- HTML help: `pyltpdoc` basename
- LaTeX document: `pyltp.tex` with manual document class
- Manual page: Section 1 (user commands)
- Texinfo: Categorized as "Miscellaneous"

The absence of Sphinx extensions indicates a preference for simplicity and maintainability over advanced features like automatic API documentation generation or enhanced cross-referencing capabilities.

Sources: [doc/conf.py:31-31](), [doc/conf.py:44-45](), [doc/conf.py:39-39](), [doc/conf.py:77-77]()