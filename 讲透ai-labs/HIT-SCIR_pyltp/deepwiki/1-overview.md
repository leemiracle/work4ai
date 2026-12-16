<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/pyltp · page 1 Overview · fetched 2026-11-19 -->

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

