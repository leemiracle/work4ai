# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/glossary.py](spacy/glossary.py)
- [spacy/language.py](spacy/language.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/util.py](spacy/util.py)
- [website/.eslintrc](website/.eslintrc)
- [website/docs/usage/v3-6.mdx](website/docs/usage/v3-6.mdx)
- [website/meta/languages.json](website/meta/languages.json)
- [website/meta/sidebars.json](website/meta/sidebars.json)
- [website/meta/site.json](website/meta/site.json)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/progress.js](website/src/components/progress.js)
- [website/src/components/search.js](website/src/components/search.js)
- [website/src/components/section.js](website/src/components/section.js)
- [website/src/templates/index.js](website/src/templates/index.js)

</details>



This document provides an introduction to spaCy, an industrial-strength Natural Language Processing (NLP) library implemented in Python and Cython. It explains the core architecture, key components, and fundamental design principles that make spaCy a powerful tool for processing and analyzing human language.

## What is spaCy?

spaCy is an open-source library for **advanced Natural Language Processing** in Python and Cython. It is built on the latest research and designed for real-world products [README.md:3-7](). spaCy provides pretrained pipelines for over 70 languages and features neural network models for tagging, parsing, named entity recognition (NER), text classification, and more [README.md:9-14]().

```mermaid
flowchart TD
    subgraph "spaCy Core Functionality"
        nlp["Language Object (nlp)"] --> |processes| text["Text Input"]
        text --> |creates| doc["Doc Object"]
        doc --> |contains| token["Tokens"]
        doc --> |contains| span["Spans"]
        doc --> |has| ents["Named Entities"]
        doc --> |has| sent["Sentences"]
        doc --> |has| pos["Part-of-speech tags"]
        doc --> |has| deps["Dependency parse"]
    end
```

Sources: [spacy/__init__.py:50-81](), [spacy/language.py:138-147](), [README.md:3-18]()

## Core Architecture

spaCy's architecture is built around a central `Language` class that coordinates the NLP pipeline. High-performance data structures like `Doc`, `Token`, and `Span` are backed by Cython-optimized C-structs to ensure efficiency [spacy/language.py:138-150]().

For deep technical details, see [Architecture](#1.1).

### The Language Class

The `Language` class is the main entry point. It manages the `Vocab`, a `Tokenizer`, and a sequence of pipeline components [spacy/language.py:138-226](). When a text is processed, the `Language` object coordinates the transformation from a raw string to an annotated `Doc`. It also manages language-specific `Defaults` such as stop words and punctuation rules [spacy/language.py:88-105]().

```mermaid
flowchart TD
    subgraph "Code Entity Space: Language & Vocab"
        nlp["Language Class (spacy/language.py)"] --> vocab["Vocab (spacy/vocab.py)"]
        nlp --> tokenizer["Tokenizer (spacy/tokenizer.py)"]
        nlp --> config["Config (thinc.api.Config)"]
        
        vocab --> strings["StringStore (spacy/strings.py)"]
        vocab --> vectors["BaseVectors (spacy/vectors.py)"]
        vocab --> morphology["Morphology (spacy/morphology.py)"]
        
        nlp --> pipeline["Pipeline Components (spacy/pipeline/*)"]
    end
```

Sources: [spacy/language.py:138-226](), [spacy/language.py:88-105](), [spacy/util.py:181-209]()

### Data Structures and Memory

spaCy uses a unique memory model where the `Doc` object owns the data (an array of `TokenC` structs), while `Token` and `Span` objects are lightweight views into that memory. Strings are interned in a `StringStore` to save memory and allow fast integer comparisons via hashes [spacy/language.py:72]().

```mermaid
flowchart TD
    subgraph "Natural Language to Code Entity Mapping"
        text["'Hello world' (Raw String)"] --> Tokenizer["Tokenizer (spacy/tokenizer.py)"]
        Tokenizer --> Doc["Doc (spacy/tokens/doc.py)"]
        
        subgraph "Code Entities"
            Doc --> T1["Token (View at index 0)"]
            Doc --> T2["Token (View at index 1)"]
            T1 --> Lex["Lexeme (Context-independent)"]
            T2 --> Lex
        end
        
        Lex --> Vocab["Vocab (spacy/vocab.py)"]
        Vocab --> SS["StringStore (spacy/strings.py)"]
    end
```

Sources: [spacy/language.py:55-56](), [spacy/util.py:73-79](), [spacy/language.py:158-166]()

## Processing Pipeline

The pipeline is a sequence of components applied to a `Doc` in order. Each component typically adds annotations like part-of-speech tags, dependency arcs, or named entity labels. Components are registered in a global `registry` using `catalogue` [spacy/util.py:181-209]().

| Component | Purpose | Key Code Reference |
|-----------|---------|--------------------|
| **Tokenizer** | Segments text into tokens | [spacy/tokenizer.py]() |
| **DependencyParser** | Predicts syntactic dependencies | [spacy/pipeline/dep_parser.py]() |
| **EntityRecognizer** | Identifies named entities | [spacy/pipeline/ner.py]() |
| **Tagger** | Assigns part-of-speech tags | [spacy/pipeline/tagger.py]() |

Sources: [spacy/language.py:186-192](), [spacy/util.py:181-209](), [spacy/language.py:74]()

## Training & Configuration

spaCy v3+ uses a configuration-driven training system. The `config.cfg` file defines the entire training setup, including the model architecture (via Thinc), optimizer, and data loaders [spacy/language.py:78-82]().

*   **Config System**: Uses `thinc.api.Config` to handle settings and dependency injection. The `registry` manages custom functions [spacy/util.py:181-209]().
*   **Training Workflow**: Managed via the CLI (e.g., `spacy train`). The `train` command initializes the pipeline via `init_nlp` and starts the training loop [spacy/cli/train.py:76-103]().
*   **Initialization**: The `init_nlp` function sets up the pipeline and vocabulary based on the configuration [spacy/training/initialize.py:10]().

Sources: [spacy/language.py:194-205](), [spacy/cli/train.py:76-103](), [spacy/training/initialize.py:10]()

## Installation & Setup

spaCy can be installed via `pip` or `conda` [README.md:24-25](). It requires a compatible Python environment and often involves downloading specific language models. GPU support is provided via `thinc` and `cupy` integrations [spacy/__init__.py:11](), [spacy/util.py:59-62]().

For detailed setup instructions, including GPU setup and model downloads, see [Installation & Setup](#1.2).

Sources: [README.md:22-30](), [spacy/__init__.py:11-16](), [spacy/util.py:59-62]()

## Extension System

Users can extend spaCy by adding custom attributes to `Doc`, `Token`, or `Span` objects using the `Underscore` class [spacy/language.py:57](). Custom pipeline components and architectures can be registered into the `registry` and used in the configuration file [spacy/util.py:181-209]().

Sources: [spacy/language.py:57](), [spacy/util.py:181-209](), [spacy/language.py:186-192]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/attrs.pxd](spacy/attrs.pxd)
- [spacy/attrs.pyx](spacy/attrs.pyx)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/parts_of_speech.pxd](spacy/parts_of_speech.pxd)
- [spacy/parts_of_speech.pyx](spacy/parts_of_speech.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/symbols.pxd](spacy/symbols.pxd)
- [spacy/symbols.pyx](spacy/symbols.pyx)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pxd](spacy/tokens/token.pxd)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/util.py](spacy/util.py)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



## Purpose and Scope

This document describes the overall system architecture of spaCy, explaining how the major components are organized and interact with each other. It covers the core design principles, the layered structure of the system, and the key architectural patterns that enable spaCy's performance and extensibility.

For detailed information about specific subsystems, see:
- Language pipeline management: [2.1 Language Pipeline]()
- Data structures implementation: [2.2 Data Structures]()
- Vocabulary and string internment: [2.3 Vocabulary System]()
- Individual pipeline components: [3 Pipeline Components]()
- Extension mechanisms: [6.1 Extension System]()

---

## Core Architectural Principles

spaCy is built around several key architectural principles:

1.  **Pipeline-based Processing**: Text flows through a sequence of components that progressively add annotations. [spacy/language.py:1010-1044]()
2.  **Shared Memory Architecture**: Multiple documents share lexical data through a central `Vocab` object. [spacy/vocab.pyx:46-49]()
3.  **Dual-Level Design**: A high-level Python API wraps performance-critical Cython/C data structures (e.g., `TokenC`, `LexemeC`). [spacy/tokens/doc.pyx:130-136]()
4.  **Factory Pattern**: Components are registered and instantiated through a robust factory and registry system. [spacy/language.py:186-193](), [spacy/util.py:181-209]()
5.  **Immutable Lexemes, Mutable Tokens**: Word-type data (`Lexeme`) is immutable and shared; document-specific annotations (`Token`) are mutable views of a `Doc`. [spacy/lexeme.pyx:43-47](), [spacy/tokens/token.pyx:44-49]()

**Sources**: [spacy/language.py:138-227](), [spacy/vocab.pyx:46-99](), [spacy/tokens/doc.pyx:130-146](), [spacy/lexeme.pyx:43-47](), [spacy/tokens/token.pyx:44-49]()

---

## System Layers

spaCy's architecture is organized into distinct layers, each with specific responsibilities:

### Diagram: System Layer Overview
```mermaid
graph TB
    subgraph "User_Interface_Layer"
        API["Python API<br/>spacy.load()<br/>spacy.blank()"]
        CLI["CLI Commands<br/>spacy.cli.train.train_cli"]
    end
    
    subgraph "Pipeline_Orchestration_Layer"
        Language["Language<br/>spacy/language.py"]
        FactorySystem["Factory System<br/>register_factories()"]
        Registry["util.registry<br/>Thinc catalogue"]
    end
    
    subgraph "Data_Structure_Layer"
        Doc["Doc<br/>tokens/doc.pyx<br/>Container for TokenC"]
        Span["Span<br/>tokens/span.pyx<br/>Slice of Doc"]
        Token["Token<br/>tokens/token.pyx<br/>Individual token view"]
    end
    
    subgraph "Memory_Management_Layer"
        Vocab["Vocab<br/>vocab.pyx<br/>Central storage"]
        StringStore["StringStore<br/>strings.pyx<br/>String interning"]
        Morphology["Morphology<br/>morphology.pyx<br/>MorphAnalysisC storage"]
    end
    
    subgraph "Pipeline_Components"
        Tokenizer["Tokenizer<br/>tokenizer.pyx"]
        Components["Parser, NER, etc.<br/>spacy/pipeline/*"]
    end
    
    API --> Language
    CLI --> Language
    
    Language --> FactorySystem
    FactorySystem --> Registry
    Language --> Tokenizer
    Language --> Components
    
    Tokenizer --> Doc
    Components --> Doc
    
    Doc --> Token
    Doc --> Span
    
    Token -.references.-> Vocab
    Doc -.owns.-> Vocab
    Vocab --> StringStore
    Vocab --> Morphology
```

**Key Characteristics**:

| Layer | Responsibility | Key Classes / Functions |
|-------|---------------|-------------|
| User Interface | Entry points for users | `spacy.load()`, `spacy.blank()`, `spacy.cli.train.train_cli` [spacy/__init__.py:50](), [spacy/cli/train.py:26]() |
| Pipeline Orchestration | Manages component execution | `Language`, `register_factories`, `util.registry` [spacy/language.py:138](), [spacy/util.py:181]() |
| Data Structure | Stores linguistic annotations | `Doc`, `Span`, `Token` [spacy/tokens/doc.pyx:130](), [spacy/tokens/span.pyx:24](), [spacy/tokens/token.pyx:44]() |
| Memory Management | Efficient storage of shared data | `Vocab`, `StringStore`, `Morphology` [spacy/vocab.pyx:46](), [spacy/strings.pyx:116](), [spacy/morphology.pyx:14]() |
| Pipeline Components | Process documents | `Tokenizer`, `Pipe` [spacy/tokenizer.pyx:25](), [spacy/language.py:74]() |

**Sources**: [spacy/language.py:138-232](), [spacy/tokens/doc.pyx:130-146](), [spacy/vocab.pyx:46-99](), [spacy/util.py:181-209](), [spacy/cli/train.py:26-74](), [spacy/__init__.py:50-102]()

---

## Key Components and Their Relationships

### The Language Object

The `Language` class is the central orchestrator. It manages the `Vocab`, the `Tokenizer`, and a list of pipeline components.

### Diagram: Language Object Internals
```mermaid
graph TB
    Language["Language<br/>spacy/language.py:138"]
    
    subgraph "Language_Attributes"
        Vocab_attr["vocab: Vocab<br/>Shared lexical data"]
        Tokenizer_attr["tokenizer: Tokenizer<br/>Text segmentation"]
        Components_attr["_components: List[Tuple]<br/>Pipeline components"]
        Config_attr["_config: Config<br/>thinc.api.Config"]
    end
    
    subgraph "Factory_System"
        Factories["factories: SimpleFrozenDict<br/>spacy/language.py:153"]
        EntryPoints["_entry_point_factories<br/>util.py:202"]
    end
    
    subgraph "Key_Methods"
        AddPipe["add_pipe()<br/>:768"]
        CreatePipe["create_pipe()<br/>:656"]
        Initialize["initialize()<br/>:1281"]
        Call["__call__()<br/>:1010"]
    end
    
    Language --> Vocab_attr
    Language --> Tokenizer_attr
    Language --> Components_attr
    Language --> Factories
    
    AddPipe --> CreatePipe
    AddPipe --> Components_attr
    CreatePipe --> Factories
    Initialize --> Vocab_attr
```

The `Language` object maintains an ordered list of pipeline components. When `nlp(text)` is called via `Language.__call__`, the `Tokenizer` first creates a `Doc`, which is then passed through each component in `self.pipeline`. [spacy/language.py:1010-1044]()

**Sources**: [spacy/language.py:138-154](), [spacy/language.py:768-836](), [spacy/language.py:656-727](), [spacy/language.py:1010-1044](), [spacy/util.py:202-203]()

---

### Vocabulary and String Internment

The `Vocab` system uses a `StringStore` to map strings to 64-bit hashes, allowing spaCy to store integers instead of strings in the `Doc`. [spacy/vocab.pyx:82](), [spacy/strings.pyx:116]()

### Diagram: Vocabulary and StringStore Architecture
```mermaid
graph TB
    subgraph "Vocab_System"
        Vocab["Vocab<br/>vocab.pyx:46"]
        StringStore["StringStore<br/>strings.pyx:116"]
        Morphology["Morphology<br/>morphology.pyx:14"]
    end
    
    subgraph "Lexeme_Storage"
        LexemeC["LexemeC structs<br/>spacy/structs.pxd"]
        ByOrth["_by_orth: PreshMap<br/>vocab.pyx:81"]
        MemPool["mem: Pool<br/>cymem.cymem.Pool"]
    end
    
    subgraph "String_Storage"
        Map["_map: PreshMap<br/>strings.pyx:124"]
    end
    
    Vocab --> StringStore
    Vocab --> Morphology
    Vocab --> ByOrth
    Vocab --> MemPool
    
    ByOrth --> LexemeC
    MemPool --> LexemeC
    
    StringStore --> Map
```

**Memory Zones**: `Vocab` supports `memory_zone()`, a context manager that replaces the memory pool to allow temporary allocations (like OOV words) to be freed automatically at the end of a block. [spacy/vocab.pyx:131-158]()

**Sources**: [spacy/vocab.pyx:46-156](), [spacy/strings.pyx:116-125](), [spacy/vocab.pyx:131-158](), [spacy/morphology.pyx:14-32]()

---

### Document Data Structures

The `Doc`, `Span`, and `Token` classes are Python views over C-level arrays of `TokenC` structs. [spacy/tokens/doc.pyx:130-136]()

### Diagram: Doc to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Word["Word / Token"]
        Sentence["Sentence / Span"]
        Document["Document"]
    end
    
    subgraph "Code_Entity_Space"
        DocObj["Doc (doc.pyx:130)"]
        TokenObj["Token (token.pyx:44)"]
        SpanObj["Span (span.pyx:24)"]
        TokenCStruct["TokenC (spacy/structs.pxd)"]
        LexemeCStruct["LexemeC (spacy/structs.pxd)"]
    end
    
    Document --> DocObj
    Sentence --> SpanObj
    Word --> TokenObj
    
    DocObj -- "owns array of" --> TokenCStruct
    TokenObj -- "references" --> TokenCStruct
    TokenCStruct -- "points to" --> LexemeCStruct
    SpanObj -- "references" --> DocObj
```

**Key Implementation Details**:
- `Doc` owns the `TokenC* c` array, which holds all token-level annotations. [spacy/tokens/doc.pyx:133-135]()
- `Token` is a lightweight class storing a reference to the `Doc` and an integer index `i`. [spacy/tokens/token.pyx:113-116]()
- `Span` represents a slice of the `Doc`, defined by `start` and `end` indices in its `SpanC` struct. [spacy/tokens/span.pyx:118-126]()
- `LexemeC` contains immutable, context-independent data (like the string representation `orth`). [spacy/lexeme.pyx:44-47]()

**Sources**: [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:104-117](), [spacy/tokens/span.pyx:83-126]()

---

### Pipeline Component Architecture

Components are registered via the `registry` and instantiated through the `Language` factory system. [spacy/util.py:181-209]()

### Diagram: Component Lifecycle and Registry
```mermaid
graph TB
    subgraph "Registration_Phase"
        FactoryDec["@Language.factory<br/>language.py:466"]
        InternalReg["registry.internal_factories<br/>util.py:203"]
    end
    
    subgraph "Instantiation_Phase"
        AddPipe["nlp.add_pipe(name)"]
        CreatePipe["Language.create_pipe()"]
        ConfigRes["thinc.api.Config resolution"]
    end
    
    subgraph "Execution_Phase"
        CallNLP["nlp(text)"]
        PipeLoop["for name, proc in self.pipeline"]
        ProcCall["proc(doc)"]
    end
    
    FactoryDec --> InternalReg
    AddPipe --> CreatePipe
    CreatePipe --> ConfigRes
    ConfigRes --> InternalReg
    CallNLP --> PipeLoop
    PipeLoop --> ProcCall
```

**Sources**: [spacy/language.py:466-553](), [spacy/language.py:656-727](), [spacy/language.py:1010-1044](), [spacy/util.py:181-209]()

---

## Data Flow: From Raw Text to Annotated Doc

The following diagram bridges the gap between raw input and the internal system state.

### Diagram: Text to Code Flow
```mermaid
graph LR
    subgraph "Input_Space"
        Text["'spaCy is fast'"]
    end
    
    subgraph "Tokenizer_Engine"
        TokenizerCall["Tokenizer.__call__<br/>tokenizer.pyx:152"]
        AffixSplit["_tokenize_affixes<br/>tokenizer.pyx:165"]
    end
    
    subgraph "Data_Structure_Creation"
        DocInit["Doc.__init__<br/>doc.pyx:202"]
        VocabGet["Vocab.__getitem__<br/>vocab.pyx:189"]
        StringStoreAdd["StringStore.add<br/>strings.pyx:129"]
    end
    
    subgraph "Pipeline_Enrichment"
        Tagger["Tagger.v1"]
        Parser["Parser.v1"]
    end
    
    Text --> TokenizerCall
    TokenizerCall --> AffixSplit
    AffixSplit --> DocInit
    DocInit --> VocabGet
    VocabGet --> StringStoreAdd
    DocInit --> Tagger
    Tagger --> Parser
```

**Sources**: [spacy/tokenizer.pyx:152-210](), [spacy/tokens/doc.pyx:202-299](), [spacy/vocab.pyx:189-206](), [spacy/strings.pyx:129-151]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [build-constraints.txt](build-constraints.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [spacy/about.py](spacy/about.py)
- [spacy/compat.py](spacy/compat.py)
- [spacy/tests/package/test_requirements.py](spacy/tests/package/test_requirements.py)
- [website/.eslintrc](website/.eslintrc)
- [website/docs/usage/index.mdx](website/docs/usage/index.mdx)
- [website/docs/usage/v3-6.mdx](website/docs/usage/v3-6.mdx)
- [website/meta/languages.json](website/meta/languages.json)
- [website/meta/sidebars.json](website/meta/sidebars.json)
- [website/meta/site.json](website/meta/site.json)
- [website/netlify.toml](website/netlify.toml)
- [website/next.config.mjs](website/next.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/public/images/spacy-extension-demo.gif](website/public/images/spacy-extension-demo.gif)
- [website/src/components/embed.js](website/src/components/embed.js)
- [website/src/components/progress.js](website/src/components/progress.js)
- [website/src/components/search.js](website/src/components/search.js)
- [website/src/components/section.js](website/src/components/section.js)
- [website/src/styles/embed.module.sass](website/src/styles/embed.module.sass)
- [website/src/templates/index.js](website/src/templates/index.js)

</details>



This document covers the installation and initial setup of spaCy, including platform requirements, installation methods, virtual environment configuration, model downloads, GPU setup, and language-specific dependencies. For information about building and distributing trained model packages, see [Model Packaging](). For details on the CI/CD build infrastructure, see [CI/CD Pipeline]().

## System Requirements

spaCy supports Python 3.9 through 3.14 (64-bit only) across multiple operating systems. The metadata and requirements are defined in the core configuration files.

| Platform | Support |
|----------|---------|
| Linux | Supported (manylinux_2_28, manylinux2014) [pyproject.toml:41-48](), [setup.cfg:15]() |
| macOS / OS X | Supported (x86_64, ARM64/M1) [setup.cfg:16](), [spacy/compat.py:52]() |
| Windows | Supported (MSVC, MinGW) [setup.cfg:17](), [setup.py:72-73](), [spacy/compat.py:50]() |

The minimum Python version requirement is specified in `setup.cfg`:

```ini
python_requires = >=3.9,<3.15
```
[setup.cfg:34]()

Sources: [setup.cfg:15-34](), [pyproject.toml:39-55](), [setup.py:71-76](), [spacy/compat.py:50-52]()

## Installation Methods Overview

spaCy can be installed via pre-built binaries (pip/conda) or compiled from source.

```mermaid
graph TB
    User["User"]
    
    subgraph "Installation Methods"
        Pip["pip install<br/>Pre-built wheels"]
        Conda["conda install<br/>conda-forge channel"]
        Source["Build from source<br/>Git clone + compile"]
    end
    
    subgraph "Package Sources"
        PyPI["PyPI Registry<br/>pypi.org/project/spacy"]
        CondaForge["Conda Forge<br/>anaconda.org/conda-forge/spacy"]
        GitHub["GitHub Repository<br/>github.com/explosion/spaCy"]
    end
    
    subgraph "Build System"
        SetupPy["setup.py<br/>Build orchestrator"]
        Cythonize["Cython compilation<br/>*.pyx -> *.cpp"]
        Compiler["C++ compiler<br/>Platform-specific"]
    end
    
    User --> Pip
    User --> Conda
    User --> Source
    
    Pip --> PyPI
    Conda --> CondaForge
    Source --> GitHub
    
    Source --> SetupPy
    SetupPy --> Cythonize
    Cythonize --> Compiler
    
    Pip -.installs.-> Wheels["Binary wheels<br/>*.whl"]
    Conda -.installs.-> CondaPkg["Conda packages"]
    Compiler -.produces.-> Wheels
```

**Figure 1: Installation method decision tree**

Sources: [README.md:24-30](), [setup.py:167-216](), [pyproject.toml:13-20]()

## Core Dependencies

spaCy relies on a suite of specialized libraries developed by Explosion for performance and memory management, alongside standard data science libraries.

```mermaid
graph TD
    spaCy["spaCy"]
    
    subgraph "Explosion Libraries"
        Thinc["thinc>=8.3.12<br/>Neural network library"]
        Cymem["cymem>=2.0.2<br/>Memory pool manager"]
        Preshed["preshed>=3.0.2<br/>Hash tables"]
        Murmurhash["murmurhash>=0.28.0<br/>Hash functions"]
        Srsly["srsly>=2.5.3<br/>Serialization"]
        Wasabi["wasabi>=0.9.1<br/>Logging & formatting"]
        Catalogue["catalogue>=2.0.6<br/>Registry system"]
        Weasel["weasel>=1.0.0<br/>Project management"]
        SpacyLegacy["spacy-legacy>=3.0.11"]
        SpacyLoggers["spacy-loggers>=1.0.0"]
        Confection["confection>=1.3.2"]
    end
    
    subgraph "Third-party Libraries"
        NumPy["numpy>=2.0.0<br/>Array operations"]
        Pydantic["pydantic>=2.0.0<br/>Data validation"]
        Requests["requests>=2.13.0<br/>HTTP client"]
        Tqdm["tqdm>=4.38.0<br/>Progress bars"]
        Jinja2["jinja2<br/>Template engine"]
        Typer["typer>=0.3.0<br/>CLI framework"]
    end
    
    spaCy --> Thinc
    spaCy --> Cymem
    spaCy --> Preshed
    spaCy --> Murmurhash
    spaCy --> Srsly
    spaCy --> Wasabi
    spaCy --> Catalogue
    spaCy --> Weasel
    spaCy --> SpacyLegacy
    spaCy --> SpacyLoggers
    spaCy --> Confection
    
    spaCy --> NumPy
    spaCy --> Pydantic
    spaCy --> Requests
    spaCy --> Tqdm
    spaCy --> Jinja2
    spaCy --> Typer
```

**Figure 2: Core dependency graph**

The build-time requirements are defined in `pyproject.toml` and `setup.cfg`, requiring `cython`, `setuptools`, and specific versions of the core Explosion stack to compile C-extensions [pyproject.toml:1-11]().

Sources: [requirements.txt:1-22](), [setup.cfg:46-70](), [pyproject.toml:1-11]()

## Installation via pip

Pip is the primary distribution method. It installs pre-compiled wheels for most platforms, avoiding the need for a local C++ compiler.

### Basic Installation
```bash
pip install -U pip setuptools wheel
pip install spacy
```

### Optional Extras
spaCy defines several "extras" in `setup.cfg` for specific features:

| Extra | Description | Package |
|-------|-------------|---------|
| `lookups` | Large-scale lemmatization tables | `spacy_lookups_data` [setup.cfg:77-78]() |
| `transformers` | Support for BERT-style models | `spacy_transformers` [setup.cfg:79-80]() |
| `cuda` | GPU support via CuPy | `cupy` [setup.cfg:81-82]() |
| `apple` | Apple Silicon acceleration | `thinc-apple-ops` [setup.cfg:119-120]() |

Sources: [setup.cfg:76-129](), [requirements.txt:21-22]()

## Installation via conda

Conda users can install spaCy from the `conda-forge` channel. This method is often preferred for scientific environments where complex C-dependencies need to be managed together.

```bash
conda install -c conda-forge spacy
```
[README.md:25]()

## Building from Source

For developers modifying the codebase or users on unsupported platforms, spaCy can be built from source using `setup.py`.

### Build Orchestration
The `setup_package` function in `setup.py` handles the build process, including generating version info from Git and cythonizing sources [setup.py:167-216]().

```mermaid
graph LR
    Source["*.pyx / *.cpp"]
    GitInfo["spacy/git_info.py"]
    MOD_NAMES["MOD_NAMES List"]
    
    subgraph "setup.py logic"
        WriteGit["write_git_info_py()"]
        Cythonize["cythonize()"]
        BuildExt["build_ext_subclass"]
    end
    
    MOD_NAMES --> Cythonize
    Source --> Cythonize
    WriteGit --> GitInfo
    Cythonize --> BuildExt
    BuildExt --> Binary["*.so / *.pyd"]
```

**Figure 3: Source build logic in setup.py**

### Manual Build Steps
The build process typically involves installing requirements and running the setup script:
```bash
pip install -r requirements.txt
python setup.py build_ext --inplace
```
[pyproject.toml:29](), [setup.py:167-216]()

The build system supports parallel compilation via the `SPACY_NUM_BUILD_JOBS` environment variable [setup.py:107-108]().

Sources: [setup.py:1-216](), [pyproject.toml:1-11](), [Makefile:40-44]()

## GPU Support

spaCy utilizes `cupy` for CUDA-accelerated processing. The installation varies by CUDA version.

### CUDA Versions
spaCy provides specific extras for different CUDA versions in `setup.cfg` to ensure the correct `cupy` binary is installed:
- `cuda11x`: `cupy-cuda11x>=11.0.0` [setup.cfg:113-114]()
- `cuda12x`: `cupy-cuda12x>=11.5.0` [setup.cfg:115-116]()
- `cuda-autodetect`: `cupy-wheel>=11.0.0` [setup.cfg:117-118]()

### Implementation
The library uses `spacy.compat` to manage GPU-related imports like `cupy` and `CudaStream`, allowing the engine to fall back gracefully to CPU if GPU resources are unavailable.

```python
try:
    from cupy.cuda.stream import Stream as CudaStream
except ImportError:
    CudaStream = None
```
[spacy/compat.py:17-20]()

Sources: [setup.cfg:81-118](), [spacy/compat.py:17-47]()

## Model Downloads

Trained pipelines are not included in the base `spacy` package and must be downloaded separately.

### Download Command
The CLI provides a `download` command that uses `about.py` metadata to resolve URLs.
- **Base URL**: `https://github.com/explosion/spacy-models/releases/download` [spacy/about.py:4]()
- **Compatibility**: Checks `compatibility.json` to ensure the model version matches the library version [spacy/about.py:5]().

### Model Loading Flow
```mermaid
graph TD
    CLI["python -m spacy download"]
    About["spacy/about.py"]
    GitHub["GitHub Releases"]
    NLP["Language Object"]
    
    CLI --> About
    About -- "__download_url__" --> GitHub
    GitHub -- "Wheel/Tar" --> Install["pip install"]
    Install --> NLP
```

**Figure 4: Model resolution and installation flow**

Sources: [spacy/about.py:1-5](), [website/meta/languages.json:1-241]()

## Language-Specific Setup

Certain languages require additional dependencies for their tokenizers. These are defined as optional extras in `setup.cfg`.

| Language | Extra | Dependency |
|----------|-------|------------|
| Japanese | `ja` | `sudachipy`, `sudachidict_core` [setup.cfg:122-124]() |
| Korean | `ko` | `natto-py` [setup.cfg:125-126]() |
| Thai | `th` | `pythainlp` [setup.cfg:127-128]() |

Sources: [setup.cfg:121-129](), [website/meta/languages.json:189-226]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/util.py](spacy/util.py)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



spaCy's core components form the backbone of its functionality, serving as the essential building blocks upon which the NLP processing pipeline operates. This page provides a technical overview of these fundamental components, their relationships, and how they interact to process text.

## System Architecture

The following diagram illustrates the main core components of spaCy and their relationships, mapping the high-level concepts to their primary C-level and Python implementations.

```mermaid
classDiagram
    class Language {
        <<Python>>
        +Vocab vocab
        +Tokenizer tokenizer
        +list _components
        +__call__(text) Doc
        +pipe(texts) Iterator~Doc~
        +add_pipe(factory_name)
    }
    
    class Vocab {
        <<Cython>>
        +StringStore strings
        +Morphology morphology
        +Vectors vectors
        +Lookups lookups
        +Pool mem
        +__getitem__(key) Lexeme
    }
    
    class Doc {
        <<Cython>>
        +TokenC* c
        +Vocab vocab
        +__getitem__(i) Token
        +__getitem__(slice) Span
    }
    
    class Token {
        <<Cython>>
        +TokenC* c
        +Doc doc
        +int i
    }
    
    class Span {
        <<Cython>>
        +SpanC c
        +Doc doc
        +label
    }
    
    class Tokenizer {
        <<Cython>>
        +Vocab vocab
        +PreshMap _specials
        +__call__(string) Doc
    }
    
    Language o-- Vocab
    Language o-- Tokenizer
    Doc o-- Vocab
    Doc "1" *-- "many" Token : view
    Doc "1" *-- "many" Span : view
    Token --> Doc
    Span --> Doc
    Tokenizer o-- Vocab
```

Sources: [spacy/language.py:138-166](), [spacy/vocab.pyx:46-92](), [spacy/tokens/doc.pyx:130-217](), [spacy/tokens/token.pyx:44-117](), [spacy/tokens/span.pyx:24-126](), [spacy/tokenizer.pyx:25-74]()

## Processing Flow

The following diagram shows the transition from "Natural Language Space" (raw text) to "Code Entity Space" (structured objects) via the `Language.__call__` entry point.

```mermaid
flowchart LR
    subgraph Natural_Language_Space ["Raw Input"]
        raw_text["Unicode String"]
    end

    subgraph Code_Entity_Space ["spaCy Internals"]
        nlp_call["Language.__call__"]
        tokenizer["Tokenizer.__call__"]
        doc_obj["Doc (TokenC array)"]
        
        subgraph Pipeline_Loop ["Pipeline Execution"]
            pipe_func["PipeCallable(doc)"]
        end
    end

    raw_text --> nlp_call
    nlp_call --> tokenizer
    tokenizer --> doc_obj
    doc_obj --> pipe_func
    pipe_func --> doc_obj
    doc_obj --> final_output["Processed Doc"]
```

Sources: [spacy/language.py:1011-1025](), [spacy/tokenizer.pyx:152-162](), [spacy/language.py:74-74]()

## Language Pipeline
The `Language` class is the central coordinator [spacy/language.py:138-147](). It holds the shared `Vocab` instance and a sequence of pipeline components (functions or classes) that modify the `Doc` in place. Components are typically created via the `registry` [spacy/util.py:181-209]() and `factories` system [spacy/language.py:153-154](), allowing for modular configuration. The pipeline execution flow is managed by the `Language.pipe` and `Language.__call__` methods.

For details, see [Language Pipeline](#2.1).

Sources: [spacy/language.py:138-200](), [spacy/util.py:181-209](), [spacy/language.py:1011-1025]()

## Data Structures
spaCy uses high-performance Cython structures to manage data. The `Doc` object owns an array of `TokenC` structs [spacy/tokens/doc.pyx:130-136](). `Token` and `Span` objects are lightweight Python-level views that point back into this memory [spacy/tokens/token.pyx:104-116](). Attribute access is optimized via C-level getters like `get_token_attr` [spacy/tokens/doc.pyx:74-107]().

For details, see [Data Structures](#2.2).

Sources: [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:44-49](), [spacy/tokens/span.pyx:24-28](), [spacy/tokens/doc.pyx:74-107]()

## Vocabulary System
The `Vocab` class [spacy/vocab.pyx:46-52]() acts as a central registry for lexical information. It contains the `StringStore` [spacy/vocab.pyx:82](), which interns all strings into 64-bit hashes to ensure that the same word across different documents shares the same memory-efficient representation (`Lexeme`). The system supports memory efficiency through `memory_zone` allocations [spacy/vocab.pyx:131-158]().

For details, see [Vocabulary System](#2.3).

Sources: [spacy/vocab.pyx:46-92](), [spacy/lexeme.pyx:43-50](), [spacy/vocab.pyx:131-158]()

## Morphology System
Morphological information is managed by the `Morphology` class [spacy/morphology.pyx:14-21](), which maps unique morphological feature combinations (like `Number=Sing|Person=3`) to single integer IDs. These IDs are stored on the `TokenC` struct via the `morph` field [spacy/tokens/doc.pyx:85-86](). The system handles UD FEATS format normalization and storage [spacy/morphology.pyx:77-96]().

For details, see [Morphology System](#2.4).

Sources: [spacy/morphology.pyx:14-32](), [spacy/morphology.pyx:38-75](), [spacy/tokens/doc.pyx:85-86]()

## Component Interaction
The core components interact primarily through the `Doc` object. The `Tokenizer` produces the initial `Doc` by scanning the input string for affixes and special cases [spacy/tokenizer.pyx:152-162](). Subsequent components in the `Language` pipeline receive this `Doc`, perform computations (often using the `Vocab`), and write results back to the `TokenC` attributes.

Sources: [spacy/language.py:1011-1025](), [spacy/tokenizer.pyx:152-162]()

## Extension System
spaCy allows users to add custom attributes to `Doc`, `Token`, and `Span` objects via the `set_extension` method. These are stored in the `Underscore` proxy class [spacy/tokens/doc.pyx:55](), separating built-in C-level attributes from user-defined Python-level data.

Sources: [spacy/tokens/doc.pyx:149-165](), [spacy/tokens/token.pyx:51-67](), [spacy/tokens/span.pyx:30-46]()

---

# Page: Language Pipeline

# Language Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/init_config.py](spacy/cli/init_config.py)
- [spacy/cli/templates/quickstart_training.jinja](spacy/cli/templates/quickstart_training.jinja)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/default_config.cfg](spacy/default_config.cfg)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/pipe_analysis.py](spacy/pipe_analysis.py)
- [spacy/pipeline/_edit_tree_internals/schemas.py](spacy/pipeline/_edit_tree_internals/schemas.py)
- [spacy/schemas.py](spacy/schemas.py)
- [spacy/tests/pipeline/test_analysis.py](spacy/tests/pipeline/test_analysis.py)
- [spacy/tests/pipeline/test_initialize.py](spacy/tests/pipeline/test_initialize.py)
- [spacy/tests/pipeline/test_pipe_factories.py](spacy/tests/pipeline/test_pipe_factories.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_config.py](spacy/tests/serialize/test_serialize_config.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/test_misc.py](spacy/tests/test_misc.py)
- [spacy/util.py](spacy/util.py)

</details>



## Purpose and Scope

This document covers the `Language` class and the pipeline management system, which is the central orchestrator for text processing in spaCy. The Language Pipeline manages the ordered sequence of processing components, handles component registration and instantiation, and coordinates the flow of documents through the processing stages.

For information about individual pipeline components (tokenizer, parser, NER, etc.), see their respective sections under Core Components. For data structures that flow through the pipeline (`Doc`, `Token`, `Span`), see Data Structures. For the vocabulary system shared by all components, see Vocabulary System.

---

## Language Class Overview

The `Language` class is the core container that orchestrates all text processing. It owns the `Vocab`, manages the `Tokenizer`, and maintains an ordered list of pipeline components that process documents sequentially.

```mermaid
graph TB
    subgraph "Language Instance"
        Lang["Language<br/>class Language"]
        Vocab["vocab: Vocab<br/>Shared lexical data"]
        Tokenizer["tokenizer: Tokenizer<br/>Text segmentation"]
        Components["_components: List[Tuple[str, PipeCallable]]<br/>Ordered pipeline"]
        Config["_config: Config<br/>Pipeline configuration"]
        Meta["_meta: Dict<br/>Model metadata"]
    end
    
    subgraph "Component Management"
        PipeMeta["_pipe_meta: Dict[str, FactoryMeta]<br/>Component metadata by name"]
        PipeConfigs["_pipe_configs: Dict[str, Config]<br/>Component configs by name"]
        Disabled["_disabled: Set[str]<br/>Disabled component names"]
    end
    
    subgraph "Factory System"
        Factories["factories: SimpleFrozenDict<br/>Registered factory functions"]
        FactoryMeta["FactoryMeta<br/>assigns/requires/scores"]
        Registry["util.registry.factories<br/>Global factory registry"]
    end
    
    Lang --> Vocab
    Lang --> Tokenizer
    Lang --> Components
    Lang --> Config
    Lang --> Meta
    
    Lang --> PipeMeta
    Lang --> PipeConfigs
    Lang --> Disabled
    
    Components -.uses.-> Factories
    PipeMeta -.contains.-> FactoryMeta
    Factories -.backed by.-> Registry
```

**Sources:** [spacy/language.py:138-227](), [spacy/language.py:153-154]()

---

## Pipeline Execution Flow

When text is processed, it flows through the pipeline in a specific sequence: tokenization, then each enabled component in order.

### Document Processing

```mermaid
graph LR
    subgraph "Entry Point"
        Text["Raw Text String"]
        Call["nlp.__call__(text)"]
    end
    
    subgraph "Tokenization"
        MakeDoc["nlp.make_doc(text)"]
        TokenizerCall["tokenizer(text)"]
        DocCreated["Doc object created"]
    end
    
    subgraph "Pipeline Execution"
        Comp1["Component 1<br/>pipe_func(doc)"]
        Comp2["Component 2<br/>pipe_func(doc)"]
        CompN["Component N<br/>pipe_func(doc)"]
    end
    
    subgraph "Output"
        AnnotatedDoc["Annotated Doc<br/>with POS, deps, ents, etc."]
    end
    
    Text --> Call
    Call --> MakeDoc
    MakeDoc --> TokenizerCall
    TokenizerCall --> DocCreated
    DocCreated --> Comp1
    Comp1 --> Comp2
    Comp2 --> CompN
    CompN --> AnnotatedDoc
```

**Sources:** [spacy/language.py:1040-1058](), [spacy/language.py:1060-1090]()

The `__call__` method processes a single text by calling `make_doc` and then iterating through the `pipeline`:

[spacy/language.py:1040-1058]()

For batch processing, the `pipe` method processes multiple texts efficiently, supporting multiprocessing via `n_process`:

[spacy/language.py:1060-1090]()

### Component Execution Details

Each component in the pipeline is a callable that takes a `Doc` and returns a `Doc`. The pipeline iterates through enabled components:

[spacy/language.py:1041-1045]()

Components can be temporarily disabled using context managers like `select_pipes`:

[spacy/language.py:1627-1680]()

---

## Component Registration System

Components are registered via the factory system, which enables declarative configuration and reusability. There are two primary registration methods: `@Language.factory` for configurable components and `@Language.component` for simple function components.

### Factory Registration

```mermaid
graph TB
    subgraph "Registration"
        Decorator["@Language.factory(name)"]
        FactoryFunc["def factory(nlp, name, **config)"]
        RegistryAdd["registry.factories.register()"]
    end
    
    subgraph "FactoryMeta Storage"
        MetaCreate["FactoryMeta created"]
        MetaFields["factory: str<br/>default_config: Dict<br/>assigns: List[str]<br/>requires: List[str]<br/>scores: List[str]<br/>retokenizes: bool"]
        ClassMeta["Language._factory_meta[name]"]
    end
    
    subgraph "Factory Access"
        HasFactory["Language.has_factory(name)"]
        GetMeta["Language.get_factory_meta(name)"]
        CreatePipe["nlp.create_pipe(name, config)"]
    end
    
    Decorator --> FactoryFunc
    FactoryFunc --> RegistryAdd
    FactoryFunc --> MetaCreate
    MetaCreate --> MetaFields
    MetaFields --> ClassMeta
    
    ClassMeta --> HasFactory
    ClassMeta --> GetMeta
    RegistryAdd --> CreatePipe
```

**Sources:** [spacy/language.py:465-553](), [spacy/language.py:154]()

The `@Language.factory` decorator registers a component factory in `registry.factories`:

[spacy/language.py:465-553]()

Key parameters:
- `name`: Factory identifier used in configs and `add_pipe()`.
- `default_config`: Default configuration values.
- `assigns`: `Doc`/`Token` attributes this component sets (e.g., `"token.pos"`).
- `requires`: `Doc`/`Token` attributes this component needs (e.g., `"token.dep"`).
- `retokenizes`: Whether the component changes tokenization.
- `default_score_weights`: Scoring weights for evaluation.

### Component Registration

For simple stateless functions, use `@Language.component`:

[spacy/language.py:555-622]()

This creates a factory wrapper automatically and registers it.

### FactoryMeta Structure

The `FactoryMeta` dataclass stores metadata about each factory:

[spacy/language.py:2227-2240]()

This metadata enables:
- Pipeline validation (checking if required attributes are available).
- Automatic scoring during training.
- Configuration validation.
- Pipeline analysis via `analyze_pipes`.

**Sources:** [spacy/language.py:465-553](), [spacy/language.py:555-622](), [spacy/language.py:2227-2240](), [spacy/language.py:624-641]()

---

## Adding and Managing Components

Components are added to the pipeline using `add_pipe`, which creates an instance from a factory and inserts it at the specified position.

### Pipeline Manipulation Methods

```mermaid
graph TB
    subgraph "Adding Components"
        AddPipe["nlp.add_pipe(factory_name, name, config)"]
        CreatePipe["nlp.create_pipe(factory_name, config)"]
        CreateFromSource["nlp.create_pipe_from_source(source_nlp, name)"]
    end
    
    subgraph "Position Control"
        PosFirst["first=True"]
        PosLast["last=True"]
        PosBefore["before='component_name'"]
        PosAfter["after='component_name'"]
        GetIndex["_get_pipe_index()"]
    end
    
    subgraph "Removing Components"
        RemovePipe["nlp.remove_pipe(name)"]
        RenamePipe["nlp.rename_pipe(old_name, new_name)"]
        ReplacePipe["nlp.replace_pipe(name, factory_name)"]
    end
    
    subgraph "Accessing Components"
        GetPipe["nlp.get_pipe(name)"]
        PipeNames["nlp.pipe_names"]
        Components["nlp.components"]
        Pipeline["nlp.pipeline"]
    end
    
    AddPipe --> CreatePipe
    AddPipe --> CreateFromSource
    AddPipe --> GetIndex
    
    PosFirst --> GetIndex
    PosLast --> GetIndex
    PosBefore --> GetIndex
    PosAfter --> GetIndex
```

**Sources:** [spacy/language.py:768-836](), [spacy/language.py:838-894](), [spacy/language.py:656-727]()

### Adding a Component

The `add_pipe` method is the primary way to add components, supporting placement relative to existing pipes:

[spacy/language.py:768-836]()

### Creating Components

The `create_pipe` method instantiates a component without adding it to the `pipeline` list:

[spacy/language.py:656-727]()

This method resolves the factory from `registry.factories` and instantiates it with `nlp` and `name`.

### Component Sourcing

Components can be copied from existing models using `create_pipe_from_source`:

[spacy/language.py:729-766]()

### Accessing Pipeline Information

Multiple properties provide pipeline information:

[spacy/language.py:338-403]()

- `component_names`: All component names (including disabled).
- `pipe_names`: Only enabled component names.
- `components`: All (name, component) tuples.
- `pipeline`: Only enabled (name, component) tuples.

**Sources:** [spacy/language.py:768-836](), [spacy/language.py:656-727](), [spacy/language.py:729-766](), [spacy/language.py:338-403]()

---

## Pipeline Configuration

The pipeline configuration is stored in the `config` property and synchronized with the actual pipeline state.

### Config Structure

The `config` property dynamically generates the current configuration, including `nlp`, `components`, and `training` sections:

[spacy/language.py:279-316]()

### Config-Based Instantiation

The `from_config` class method creates a `Language` instance from configuration:

[spacy/language.py:1758-1880]()

```mermaid
graph LR
    subgraph "Input"
        ConfigFile["config.cfg"]
        Overrides["Config overrides"]
    end
    
    subgraph "Loading"
        LoadConfig["util.load_config()"]
        Merge["Merge overrides"]
        FromConfig["Language.from_config()"]
    end
    
    subgraph "Resolution"
        ResolveTokenizer["Resolve tokenizer factory"]
        ResolveComponents["Resolve component factories"]
        ResolveModels["Resolve model architectures"]
    end
    
    subgraph "Instantiation"
        CreateLang["Create Language instance"]
        CreateTok["Create tokenizer"]
        CreateComps["Create components"]
        AddToPipeline["Add to pipeline"]
    end
    
    ConfigFile --> LoadConfig
    Overrides --> Merge
    LoadConfig --> Merge
    Merge --> FromConfig
    
    FromConfig --> ResolveTokenizer
    FromConfig --> ResolveComponents
    ResolveComponents --> ResolveModels
    
    FromConfig --> CreateLang
    ResolveTokenizer --> CreateTok
    ResolveComponents --> CreateComps
    CreateComps --> AddToPipeline
```

**Sources:** [spacy/language.py:1758-1880](), [spacy/util.py:609-656]()

---

## Pipeline Analysis and Validation

The pipeline provides analysis tools to validate component dependencies and inspect what attributes are assigned.

### Analyzing Pipeline

The `analyze_pipes` method checks pipeline integrity and identifies missing requirements:

[spacy/language.py:624-641]()

### FactoryMeta Validation

The `validate_attrs` function ensures attribute specifications in `assigns` and `requires` are valid:

[spacy/pipe_analysis.py:138]()

**Sources:** [spacy/language.py:624-641](), [spacy/pipe_analysis.py:138]()

---

## Component Lifecycle

### Initialization

After adding components, the pipeline must be initialized before use to prepare models and labels:

[spacy/language.py:1259-1397]()

### Disabling and Enabling

Components can be temporarily disabled via `select_pipes`:

[spacy/language.py:1627-1680]()

### Loading Models

The `spacy.load()` function is the main entry point for loading models from packages or paths:

[spacy/__init__.py:50-81]()

It uses `util.load_model` internally: [spacy/util.py:563-606]().

### Creating Blank Models

The `spacy.blank()` function creates empty `Language` instances for a given language code:

[spacy/__init__.py:84-102]()

**Sources:** [spacy/language.py:1259-1397](), [spacy/__init__.py:50-102](), [spacy/util.py:563-606]()

---

## Serialization

The `Language` pipeline can be serialized to and from disk or bytes.

### Serialization Methods

Saving to disk writes the config, meta, vocab, and component data:

[spacy/language.py:1947-2020]()

Loading from disk:

[spacy/language.py:2022-2090]()

**Sources:** [spacy/language.py:1947-2020](), [spacy/language.py:2022-2090]()

---

## Registry Integration

The `Language` pipeline integrates tightly with spaCy's registry system for component discovery.

### Registry Categories

The `registry` class in `spacy/util.py` maintains catalogues for `languages`, `factories`, `architectures`, and more:

[spacy/util.py:181-209]()

Factories are registered with internal names combining the language code and factory name:

[spacy/language.py:510-531]()

**Sources:** [spacy/util.py:181-209](), [spacy/language.py:510-531]()

---

## Default Configuration

The `Language` class uses `BaseDefaults` for language-specific data:

[spacy/language.py:88-105]()

These defaults include `tokenizer_exceptions`, `prefixes`, `suffixes`, `infixes`, and `stop_words`. Subclasses override these to provide language-specific behavior.

**Sources:** [spacy/language.py:88-105](), [spacy/language.py:149-151]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/kb/__init__.py](spacy/kb/__init__.py)
- [spacy/kb/kb.pxd](spacy/kb/kb.pxd)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/matcher/__init__.py](spacy/matcher/__init__.py)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_retokenize_merge.py](spacy/tests/doc/test_retokenize_merge.py)
- [spacy/tests/doc/test_retokenize_split.py](spacy/tests/doc/test_retokenize_split.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/doc/test_span_group.py](spacy/tests/doc/test_span_group.py)
- [spacy/tests/doc/test_underscore.py](spacy/tests/doc/test_underscore.py)
- [spacy/tests/serialize/test_serialize_doc.py](spacy/tests/serialize/test_serialize_doc.py)
- [spacy/tests/serialize/test_serialize_docbin.py](spacy/tests/serialize/test_serialize_docbin.py)
- [spacy/tests/serialize/test_serialize_span_groups.py](spacy/tests/serialize/test_serialize_span_groups.py)
- [spacy/tokens/__init__.pxd](spacy/tokens/__init__.pxd)
- [spacy/tokens/__init__.py](spacy/tokens/__init__.py)
- [spacy/tokens/_dict_proxies.py](spacy/tokens/_dict_proxies.py)
- [spacy/tokens/_retokenize.pyx](spacy/tokens/_retokenize.pyx)
- [spacy/tokens/_serialize.py](spacy/tokens/_serialize.py)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyi](spacy/tokens/span.pyi)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/span_group.pyi](spacy/tokens/span_group.pyi)
- [spacy/tokens/span_group.pyx](spacy/tokens/span_group.pyx)
- [spacy/tokens/token.pyi](spacy/tokens/token.pyi)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/tokens/underscore.py](spacy/tokens/underscore.py)
- [website/docs/api/span.mdx](website/docs/api/span.mdx)
- [website/docs/api/stringstore.mdx](website/docs/api/stringstore.mdx)
- [website/docs/api/vectors.mdx](website/docs/api/vectors.mdx)
- [website/docs/api/vocab.mdx](website/docs/api/vocab.mdx)

</details>



## Purpose and Scope

This page documents spaCy's three core data structure classes: `Doc`, `Span`, and `Token`. These classes form the foundation for representing and accessing linguistic annotations in spaCy. The page covers their C-level backing structures (`TokenC` arrays), the relationship between Python-level objects and C-level data, attribute access patterns distinguishing immutable lexical properties from mutable document-specific annotations, and the extension system that allows custom attributes.

For information about the shared vocabulary resources these structures reference, see **2.3 Vocabulary System**. For information about morphological feature storage, see **2.4 Morphology System**.

---

## Overview: Three View Classes Over C-Level Data

spaCy's data structures follow a view-based architecture where Python objects provide convenient access to underlying C-level arrays. This design enables both memory efficiency and fast processing.

### Data Structure Architecture
Title: "Natural Language Space to Code Entity Space Mapping"
```mermaid
graph TB
    subgraph "Python-Level Objects (API)"
        Doc["Doc Class<br/>spacy.tokens.doc.Doc"]
        Span["Span Class<br/>spacy.tokens.span.Span"]
        Token["Token Class<br/>spacy.tokens.token.Token"]
    end
    
    subgraph "C-Level Data (Cython Internals)"
        TokenCArray["TokenC* c<br/>Array of structs"]
        TokenC1["TokenC struct"]
        TokenC2["TokenC struct"]
        TokenCN["TokenC struct"]
    end
    
    subgraph "Shared Resources"
        Vocab["Vocab Class<br/>spacy.vocab.Vocab"]
        Lexeme["LexemeC struct<br/>Immutable word data"]
    end
    
    Doc -->|"owns & manages"| TokenCArray
    TokenCArray --> TokenC1
    TokenCArray --> TokenC2
    TokenCArray --> TokenCN
    
    Token -->|"c = &doc.c[offset]"| TokenC1
    Span -->|"doc.c[start:end]"| TokenCArray
    
    TokenC1 -.->|"lex pointer"| Lexeme
    TokenC2 -.->|"lex pointer"| Lexeme
    TokenCN -.->|"lex pointer"| Lexeme
    
    Doc -.->|"vocab"| Vocab
    Vocab -->|"contains"| Lexeme
```

**Key Relationships:**
- `Doc` holds an array of `TokenC` structs. The Python-level `Token` and `Span` objects are views of this array, meaning they don't own the data themselves [spacy/tokens/doc.pyx:133-135]().
- `Token` and `Span` are lightweight views [spacy/tokens/doc.pyx:134-135]().
- `TokenC` structs contain mutable annotations (like `pos`, `tag`, `dep`) and a pointer `lex` to immutable `LexemeC` data [spacy/structs.pxd:36-58]().
- A `Token` object initializes by pointing its internal `c` pointer to the correct offset in the `Doc` array: `self.c = &self.doc.c[offset]` [spacy/tokens/token.pyx:115-116]().
- All three classes share the same `Vocab` instance [spacy/tokens/token.pyx:113-114]().

**Sources:** [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/span.pyx:24-28](), [spacy/tokens/token.pyx:44-49](), [spacy/tokens/token.pyx:104-117](), [spacy/structs.pxd:36-58]()

---

## Doc: The Document Container

The `Doc` class is the central container for all token data and annotations. It manages a dynamically-sized array of `TokenC` structs and provides methods for accessing and modifying linguistic information.

### Construction and Memory Allocation

The `Doc` constructor allocates a `TokenC` array with padding on both sides (`DEF PADDING = 5`) to allow safe out-of-bounds access for certain algorithms [spacy/tokens/doc.pyx:57]().

Title: "Doc Initialization and Memory Flow"
```mermaid
graph LR
    subgraph "Doc.__init__ Inputs"
        Vocab["Vocab vocab"]
        Words["List words"]
        Spaces["List spaces"]
    end
    
    subgraph "Memory Management"
        Pool["cymem.Pool mem"]
        Alloc["Memory Allocation<br/>size + PADDING*2"]
        TokenCData["TokenC* data_start"]
    end
    
    subgraph "Doc Struct"
        DocC["TokenC* c<br/>data_start + PADDING"]
        Length["int length"]
    end
    
    Vocab --> DocC
    Words --> Pool
    Spaces --> Pool
    
    Pool --> Alloc
    Alloc --> TokenCData
    TokenCData --> DocC
    
    DocC --> Length
```

**Sources:** [spacy/tokens/doc.pyx:202-217](), [spacy/tokens/doc.pyx:57](), [spacy/tokens/doc.pyx:253-266]()

### Core Properties and Methods

| Property/Method | Return Type | Description |
|----------------|-------------|-------------|
| `doc[i]` | `Token` | Get token at index `i` [spacy/tokens/doc.pyx:474-490]() |
| `doc[i:j]` | `Span` | Get span from token `i` to `j-1` [spacy/tokens/doc.pyx:483-484]() |
| `len(doc)` | `int` | Number of tokens in document [spacy/tokens/doc.pyx:466-467]() |
| `doc.text` | `str` | Full text with original whitespace [spacy/tokens/doc.pyx:507-518]() |
| `doc.ents` | `Tuple[Span]` | Named entity spans [spacy/tokens/doc.pyx:742-783]() |
| `doc.sents` | `Iterator[Span]` | Sentence spans [spacy/tokens/doc.pyx:725-740]() |
| `doc.to_array(attrs)` | `ndarray` | Export attributes to numpy array [spacy/tokens/doc.pyx:1397-1456]() |
| `doc.from_array(attrs, array)` | `Doc` | Import attributes from numpy array [spacy/tokens/doc.pyx:1458-1526]() |

**Sources:** [spacy/tokens/doc.pyx:466-527](), [spacy/tokens/doc.pyx:725-783](), [spacy/tokens/doc.pyx:1397-1526]()

---

## Token: Individual Token Access

The `Token` class provides access to a single token's data. It is a lightweight view object that holds pointers to the parent `Doc` and a specific `TokenC` struct [spacy/tokens/token.pyx:115-116]().

### Attribute Access Patterns

The `Token` class distinguishes between lexical attributes (shared via `LexemeC`) and document-specific annotations (unique to the token in context). Access to attributes like `LEMMA`, `POS`, `TAG`, and `MORPH` is handled by `get_token_attr` which routes to either the `TokenC` struct or the underlying `LexemeC` [spacy/tokens/doc.pyx:74-107]().

**Immutable Lexical Attributes** (via `token.c.lex`):
- `token.text`, `token.orth_` - Original text [spacy/tokens/token.pyx:292-298]()
- `token.lower_` - Lowercase form [spacy/tokens/token.pyx:312-314]()
- `token.shape_` - Orthographic shape [spacy/tokens/token.pyx:354-356]()
- `token.is_alpha`, `token.is_digit`, `token.is_punct` - Boolean flags checked via `Lexeme.c_check_flag` [spacy/tokens/token.pyx:186-194](), [spacy/lexeme.pxd:85-90]()

**Mutable Document-Specific Attributes** (via `token.c`):
- `token.lemma_` - Base form [spacy/tokens/token.pyx:344-352]()
- `token.pos_`, `token.tag_` - Part-of-speech tags [spacy/tokens/token.pyx:382-390]()
- `token.dep_` - Dependency relation [spacy/tokens/token.pyx:410-418]()
- `token.head` - Syntactic head [spacy/tokens/token.pyx:569-586]()

**Sources:** [spacy/tokens/token.pyx:292-432](), [spacy/tokens/token.pyx:569-586](), [spacy/tokens/doc.pyx:74-107](), [spacy/structs.pxd:36-58](), [spacy/lexeme.pxd:85-90]()

---

## Span: Slice Views Over Documents

The `Span` class represents a slice of a `Doc`, providing a view over a contiguous sequence of tokens [spacy/tokens/span.pyx:24-28](). It stores metadata in a `SpanC` struct [spacy/tokens/span.pyx:118-126]().

### Span Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `span.start` | `int` | Token index of the first token [spacy/tokens/span.pyx:118-126]() |
| `span.end` | `int` | Token index of the first token after the span [spacy/tokens/span.pyx:118-126]() |
| `span.label_` | `str` | Label of the span (e.g., entity type) [spacy/tokens/span.pyx:412-424]() |
| `span.root` | `Token` | Syntactic root of the span, determined by the token within the span whose head is outside the span or is its own head [spacy/tokens/span.pyx:489-514]() |
| `span.as_doc()` | `Doc` | Create an independent Doc from the span [spacy/tokens/span.pyx:218-320]() |

**Sources:** [spacy/tokens/span.pyx:118-126](), [spacy/tokens/span.pyx:218-320](), [spacy/tokens/span.pyx:412-514](), [spacy/structs.pxd:26-34]()

---

## Retokenization System

spaCy provides a `Retokenizer` context manager for merging multiple tokens into one or splitting one token into several. This is accessed via `doc.retokenize()` [spacy/tokens/_retokenize.pyx:23-28]().

- **Merging**: The `merge` method takes a `Span` and applies new attributes to the resulting single token [spacy/tokens/_retokenize.pyx:42-61]().
- **Splitting**: The `split` method takes a `Token` and a list of new orths, creating multiple tokens from one [spacy/tokens/_retokenize.pyx:63-103]().
- **Execution**: The actual modifications to the `Doc` occur in the `__exit__` method of the `Retokenizer`, calling internal `_merge` or `_split` functions [spacy/tokens/_retokenize.pyx:110-135]().

**Sources:** [spacy/tokens/_retokenize.pyx:23-135]()

---

## Extension System: Custom Attributes

spaCy allows adding custom attributes to `Doc`, `Span`, and `Token` objects via the `set_extension` class methods. These attributes are accessed through the `._` property [spacy/tokens/underscore.py:13-22]().

Title: "Extension System Data Flow"
```mermaid
graph TB
    subgraph "Registration Phase"
        RegDoc["Doc.set_extension(name, ...)"]
        RegSpan["Span.set_extension(name, ...)"]
        RegTok["Token.set_extension(name, ...)"]
    end
    
    subgraph "Internal Storage"
        Underscore["spacy.tokens.underscore.Underscore"]
        DocExts["Underscore.doc_extensions"]
        SpanExts["Underscore.span_extensions"]
        TokExts["Underscore.token_extensions"]
    end
    
    subgraph "Access Phase"
        DocObj["doc._.my_attr"]
        SpanObj["span._.my_attr"]
        TokObj["token._.my_attr"]
    end
    
    RegDoc --> DocExts
    RegSpan --> SpanExts
    RegTok --> TokExts
    
    DocObj --> Underscore
    SpanObj --> Underscore
    TokObj --> Underscore
    
    Underscore --> DocExts
    Underscore --> SpanExts
    Underscore --> TokExts
```

**Types of Extensions:**
1. **Attribute Extensions**: Set a default value [spacy/tokens/underscore.py:64-72]().
2. **Property Extensions**: Define a `getter` and optional `setter` [spacy/tokens/underscore.py:50-51]().
3. **Method Extensions**: Define a `method` available on the object [spacy/tokens/underscore.py:52-62]().

**Sources:** [spacy/tokens/doc.pyx:149-165](), [spacy/tokens/underscore.py:13-82](), [spacy/tokens/underscore.py:106-124]()

---

## Binary Serialization: DocBin

The `DocBin` class is used for efficient binary serialization of collections of `Doc` objects. It serializes token data into compact numpy arrays and interns strings for storage efficiency [spacy/tokens/_serialize.py:19-49]().

### DocBin Structure
- `attrs`: List of attribute IDs being serialized (e.g., `TAG`, `HEAD`). `ORTH` and `SPACY` are always included [spacy/tokens/_serialize.py:33](), [spacy/tokens/_serialize.py:74-75]().
- `tokens`: A list of `ndarray` objects containing the token data for each document [spacy/tokens/_serialize.py:76]().
- `strings`: A set of unique strings occurring in the token data to ensure storage efficiency [spacy/tokens/_serialize.py:82](), [spacy/tokens/_serialize.py:107-116]().
- `get_docs(vocab)`: A generator that yields `Doc` objects reconstructed from the serialized data using a provided `Vocab` [spacy/tokens/_serialize.py:129-159]().

**Sources:** [spacy/tokens/_serialize.py:19-49](), [spacy/tokens/_serialize.py:72-83](), [spacy/tokens/_serialize.py:91-128](), [spacy/tokens/_serialize.py:129-159]()

---

# Page: Vocabulary System

# Vocabulary System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/Jan-711.md](.github/contributors/Jan-711.md)
- [.github/contributors/jklaise.md](.github/contributors/jklaise.md)
- [spacy/lang/de/stop_words.py](spacy/lang/de/stop_words.py)
- [spacy/lang/gu/stop_words.py](spacy/lang/gu/stop_words.py)
- [spacy/lang/ml/stop_words.py](spacy/lang/ml/stop_words.py)
- [spacy/lookups.py](spacy/lookups.py)
- [spacy/ml/staticvectors.py](spacy/ml/staticvectors.py)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/tests/doc/test_creation.py](spacy/tests/doc/test_creation.py)
- [spacy/tests/serialize/test_serialize_vocab_strings.py](spacy/tests/serialize/test_serialize_vocab_strings.py)
- [spacy/tests/vocab_vectors/test_lookups.py](spacy/tests/vocab_vectors/test_lookups.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tests/vocab_vectors/test_vectors.py](spacy/tests/vocab_vectors/test_vectors.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/vectors.pyx](spacy/vectors.pyx)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



The Vocabulary System is the core repository of lexical information in spaCy, serving as the centerpiece for efficient storage, access, and manipulation of words, their attributes, and vector representations. This system is foundational to spaCy's architecture, providing a unified interface for mapping between strings and unique identifiers, storing word attributes, and managing word vectors.

## Core Components

The vocabulary system is designed to minimize memory usage by ensuring that any string or lexical attribute is stored only once. This is achieved through a layered architecture involving the `Vocab`, `StringStore`, and `Lexeme` entities.

### Natural Language to Code Entity Mapping
The following diagram illustrates how raw text processing flows into the internal C-level structures managed by the Vocabulary system.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Text["Raw Text: 'Apple'"]
    end

    subgraph "Code Entity Space [spacy/vocab.pyx]"
        Vocab["Vocab Class [spacy/vocab.pyx:46]"]
        SS["StringStore [spacy/strings.pyx:116]"]
        Lex["Lexeme Mapping [_by_orth]"]
        Vec["Vectors [spacy/vectors.pyx:109]"]
        Look["Lookups [spacy/lookups.py:162]"]
        Morph["Morphology [spacy/morphology.pyx]"]
        
        Hash["MurmurHash3 [hash_string]"]
        Struct["LexemeC Struct [spacy/structs.pxd]"]
    end
    
    Text --> Tokenizer["Tokenizer [spacy/tokenizer.pyx:25]"]
    Tokenizer --> Vocab
    Vocab --> SS
    SS --> Hash
    Vocab --> Lex
    Lex --> Struct
    Vocab --> Vec
    Vocab --> Look
    Vocab --> Morph
```

Sources: [spacy/vocab.pyx:46-105](), [spacy/strings.pyx:116-185](), [spacy/tokenizer.pyx:25-33](), [spacy/lookups.py:162-170](), [spacy/vectors.pyx:109-140]()

## The `Vocab` Class

The `Vocab` class ([spacy/vocab.pyx:46]()) owns the underlying C-data shared between `Doc` objects. It manages a `PreshMap` called `_by_orth` ([spacy/vocab.pyx:81](), [spacy/vocab.pxd:47]()) which maps 64-bit hashes to `LexemeC` pointers.

### Data Flow and Storage
When a user accesses `vocab["apple"]`, the system performs the following:
1. The string "apple" is passed to `StringStore`.
2. `StringStore` returns a 64-bit hash (the `orth` ID) via `hash_string` ([spacy/strings.pyx:62]()).
3. `Vocab` checks `_by_orth` for a pointer to a `LexemeC` struct.
4. If it doesn't exist, a new `LexemeC` is allocated using a `cymem.Pool` via `_new_lexeme` ([spacy/vocab.pxd:43]()).

```mermaid
classDiagram
    class Vocab {
        +StringStore strings
        +Vectors _vectors
        +Lookups lookups
        +PreshMap _by_orth
        +Pool mem
        +get_by_orth(Pool mem, attr_t orth) LexemeC*
        +__getitem__(int_or_str) Lexeme
        +add_flag(callable, int) int
    }
    
    class StringStore {
        +Pool mem
        +PreshMap _map
        +add(str) hash_t
        +__getitem__(hash_t_or_str)
    }
    
    class Lexeme {
        +LexemeC* c
        +Vocab vocab
        +attr_t orth
        +check_flag(int) bool
    }
    
    Vocab "1" *-- "1" StringStore : owns [spacy/vocab.pyx:82]
    Vocab "1" *-- "1" Vectors : owns [spacy/vocab.pyx:89]
    Vocab "1" ..> "*" Lexeme : produces
    Lexeme "1" o-- "1" LexemeC : wraps
```

Sources: [spacy/vocab.pyx:46-127](), [spacy/vocab.pxd:26-49](), [spacy/strings.pyx:62-64](), [spacy/strings.pyx:116-131]()

## StringStore: String Interning

The `StringStore` ([spacy/strings.pyx:116]()) implements string interning. It maps 64-bit hashes (produced by `hash_string` using MurmurHash3) to `Utf8Str` C-structs ([spacy/strings.pxd:17]()).

*   **Bidirectional Lookup**: `StringStore` allows looking up a hash from a string and vice versa ([spacy/strings.pyx:133-172]()).
*   **Symbols**: spaCy pre-defines a set of common symbols (like `IS_ALPHA`, `POS`, `NOUN`) in `spacy/symbols.py` to avoid redundant hashing for core attributes ([spacy/strings.pyx:147-150](), [spacy/symbols.pyx:3-115]()).
*   **Efficient Storage**: Small strings (up to 8 bytes) are stored inline in the `Utf8Str` union using the `s` member, while longer strings are allocated on the heap via the `p` pointer ([spacy/strings.pxd:17-20](), [spacy/strings.pyx:92-113]()).

Sources: [spacy/strings.pyx:116-185](), [spacy/strings.pyx:62-64](), [spacy/symbols.pyx:3-115](), [spacy/strings.pxd:17-20](), [spacy/strings.pyx:75-89]()

## Lexemes and LexemeC

A `Lexeme` is a "word type"—it contains information about a word that does not change regardless of context (e.g., whether it contains digits, its lowercase form).

### LexemeC Struct
The internal C-struct `LexemeC` ([spacy/vocab.pxd:12]()) stores these attributes as 64-bit integers (`attr_t`) or bitfields:
*   **Flags**: 64 bits of boolean flags (e.g., `IS_STOP`, `IS_ALPHA`) stored within the struct.
*   **Attributes**: `orth`, `lower`, `norm`, `shape`, `prefix`, `suffix` are all stored as `attr_t` (64-bit hashes).

### Attribute Accessors
Attributes are accessed via properties that resolve the hash back to a string using the `Vocab.strings` store. The `Vocab` coordinates this by providing `get_by_orth` to retrieve the underlying `LexemeC` pointer ([spacy/vocab.pxd:40]()).

Sources: [spacy/vocab.pxd:12-40](), [spacy/typedefs.pxd:1-9]()

## Word Vectors and Lookups

### Vectors
Vectors are managed by the `Vectors` class, which is owned by the `Vocab` ([spacy/vocab.pyx:89]()).
*   **Modes**: Supports `default` (hash-to-row) and `floret` (subword ngrams) modes ([spacy/vectors.pyx:36-42](), [spacy/vectors.pyx:109-125]()).
*   **Storage**: Vector data is typically stored in `vectors.data` as a `numpy` or `cupy` array ([spacy/vectors.pyx:129]()).
*   **String Integration**: When vectors are assigned to the `Vocab`, their associated strings are added to `Vocab.strings` to ensure consistency ([spacy/vocab.pyx:106-110]()).

### Lookups
The `Lookups` container ([spacy/lookups.py:162]()) holds large, sparse data tables like lemmatization dictionaries.
*   **Table Management**: Data is organized into `Table` objects ([spacy/lookups.py:44]()), which are `OrderedDict` subclasses.
*   **Efficiency**: Each `Table` includes a `BloomFilter` to quickly skip lookups for keys not present in the table ([spacy/lookups.py:49](), [spacy/lookups.py:127-129]()).

Sources: [spacy/vocab.pyx:89-110](), [spacy/vectors.pyx:36-130](), [spacy/lookups.py:44-77](), [spacy/lookups.py:162-176]()

## Memory Management & Efficiency

spaCy uses `cymem` for manual memory management of C-structs, allowing for high performance and low overhead.

### Memory Zones
The `Vocab.memory_zone()` ([spacy/vocab.pyx:131]()) context manager allows for temporary allocations. Any `Lexeme` or string added within a memory zone as "transient" is tied to a temporary `Pool`. When the context exits, the pool is cleared, freeing the memory.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant V as Vocab [spacy/vocab.pyx]
    participant S as StringStore [spacy/strings.pyx]
    participant P as cymem.Pool

    App->>V: with vocab.memory_zone()
    V->>P: Create temporary Pool [spacy/vocab.pyx:142]
    V->>S: Enter StringStore.memory_zone(mem) [spacy/strings.pyx:207]
    App->>V: vocab["rare_word"]
    V->>S: strings.add("rare_word", allow_transient=True)
    S->>P: Alloc memory for "rare_word"
    App->>V: End context
    V->>V: _clear_transient_orths() [spacy/vocab.pyx:156]
    V->>P: Clear Pool (Free transient strings/lexemes)
```

Sources: [spacy/vocab.pyx:131-158](), [spacy/strings.pyx:194-213](), [spacy/vocab.pyx:120-121](), [spacy/vocab.pxd:48-49]()

## Summary of Key Classes

| Class | Role | Key Functionality |
| :--- | :--- | :--- |
| `Vocab` | Coordinator | Manages `StringStore`, `Vectors`, and `LexemeC` allocations ([spacy/vocab.pyx:46]()). |
| `StringStore` | Interning | Maps `str` <-> `uint64` (hashes) using `hash_string` ([spacy/strings.pyx:116]()). |
| `Lookups` | Sparse Data | Manages large lookup tables with `BloomFilter` ([spacy/lookups.py:162]()). |
| `Vectors` | Semantic Storage | Manages dense word/subword vector tables ([spacy/vectors.pyx:109]()). |

Sources: [spacy/vocab.pyx:46](), [spacy/strings.pyx:116](), [spacy/lookups.py:162](), [spacy/vectors.pyx:109]()

---

# Page: Morphology System

# Morphology System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/ezorita.md](.github/contributors/ezorita.md)
- [spacy/attrs.pxd](spacy/attrs.pxd)
- [spacy/attrs.pyx](spacy/attrs.pyx)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyi](spacy/lexeme.pyi)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/parts_of_speech.pxd](spacy/parts_of_speech.pxd)
- [spacy/parts_of_speech.pyx](spacy/parts_of_speech.pyx)
- [spacy/strings.pyi](spacy/strings.pyi)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/symbols.pxd](spacy/symbols.pxd)
- [spacy/symbols.pyx](spacy/symbols.pyx)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_morphanalysis.py](spacy/tests/doc/test_morphanalysis.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/morphology/test_morph_converters.py](spacy/tests/morphology/test_morph_converters.py)
- [spacy/tokens/_retokenize.pyi](spacy/tokens/_retokenize.pyi)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/morphanalysis.pyi](spacy/tokens/morphanalysis.pyi)
- [spacy/tokens/morphanalysis.pyx](spacy/tokens/morphanalysis.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pxd](spacy/tokens/token.pxd)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [website/docs/api/morphology.mdx](website/docs/api/morphology.mdx)

</details>



## Purpose and Scope

The Morphology System provides efficient storage and retrieval of morphological features for linguistic annotations in spaCy. It implements a hash-based caching system that stores morphological analyses in Universal Dependencies (UD) FEATS format, allowing thousands of tokens to share identical morphological feature sets without duplication.

This document covers:
- The `Morphology` class and `MorphAnalysisC` C-level struct.
- Feature normalization and the UD FEATS format handling.
- Hash-based storage and memory efficiency via `PreshMap`.
- Integration with the `TokenC` data structure and the `MorphAnalysis` Python proxy.

**Sources**: [spacy/morphology.pyx:14-27](), [spacy/structs.pxd:60-66]()

---

## Architecture Overview

The morphology system uses a three-tier architecture: tokens store only morphology hashes, the `Morphology` object maps hashes to C-level `MorphAnalysisC` structs, and the `StringStore` interns all feature strings.

### System Components

Title: "Morphology Data Flow and Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace(Python)"
        PyToken["spacy.tokens.Token"]
        PyMorph["spacy.tokens.MorphAnalysis"]
        FeatDict["dict:{'Case':'Nom'}"]
    end

    subgraph "CodeEntitySpace(C/CythonInternals)"
        TokenC["struct TokenC"]
        MorphC["struct MorphAnalysisC"]
        MorphClass["class Morphology"]
        SStore["class StringStore"]
        PMap["class PreshMap"]
    end
    
    PyToken -- "wraps" --> TokenC
    PyMorph -- "wraps" --> MorphC
    
    TokenC -- "morph(uint64_t_hash)" --> PMap
    PMap -- "maps_to" --> MorphC
    
    MorphClass -- "manages" --> PMap
    MorphClass -- "interns_strings" --> SStore
    
    FeatDict -- "passed_to_add()" --> MorphClass
    MorphClass -- "creates" --> MorphC
```

**Sources**: [spacy/morphology.pyx:14-31](), [spacy/structs.pxd:36-66](), [spacy/tokens/token.pyx:104-117]()

---

## Core Data Structures

### MorphAnalysisC Struct

The `MorphAnalysisC` struct is a C-level structure that stores morphological features as parallel arrays of field and feature identifiers.

| Field | Type | Purpose |
|-------|------|---------|
| `key` | `hash_t` | Hash of the normalized FEATS string, used for lookups |
| `length` | `int` | Number of field-feature pairs |
| `fields` | `attr_t*` | Array of field identifiers (e.g., hash of "Case") |
| `features` | `attr_t*` | Array of feature identifiers (e.g., hash of "Case=Nom") |

**Sources**: [spacy/structs.pxd:60-66]()

### Morphology Class

The `Morphology` class manages the lifecycle of `MorphAnalysisC` objects using a `cymem.Pool` for memory and a `PreshMap` for O(1) lookups.

Title: "Morphology Internal Management"
```mermaid
graph LR
    subgraph "MorphologyClass[spacy/morphology.pyx]"
        Mem["mem:Pool"]
        Strings["strings:StringStore"]
        Tags["tags:PreshMap"]
    end
    
    subgraph "LogicFunctions"
        Add["add(features)"]
        Normalize["normalize_features()"]
        Create["create_morph_tag()"]
    end
    
    Add --> Normalize
    Normalize --> Strings
    Add --> Create
    Create --> Mem
    Create --> Tags
```

**Sources**: [spacy/morphology.pyx:28-32](), [spacy/morphology.pxd:11-14]()

---

## UD FEATS Format and Normalization

The morphology system follows the Universal Dependencies FEATS format.

### Format Specification

The `Morphology` class defines the following separators for string handling:

| Constant | Value | Purpose |
|-----------|-----------|---------|
| `FEATURE_SEP` | `\|` | Separates distinct features (e.g., `Case=Nom\|Number=Sing`) |
| `FIELD_SEP` | `=` | Separates field name from value (e.g., `Gender=Masc`) |
| `VALUE_SEP` | `,` | Separates multiple values for one field (e.g., `Case=Acc,Nom`) |
| `EMPTY_MORPH` | `_` | Placeholder for unset/empty morphology |

**Sources**: [spacy/morphology.pyx:22-26]()

### Normalization Process

To ensure that `Case=Nom|Number=Sing` and `Number=Sing|Case=Nom` result in the same hash, the system performs strict normalization:

1. **Attribute Normalization**: Converts `POS` values to their integer IDs using `POS_IDS` [spacy/morphology.pyx:105-112]().
2. **Value Sorting**: If a field has multiple values (separated by `,`), they are alphabetized [spacy/morphology.pyx:118-119]().
3. **Field Sorting**: All feature fields are sorted alphabetically before joining into the final FEATS string [spacy/morphology.pyx:91-95]().

**Sources**: [spacy/morphology.pyx:77-123]()

---

## Adding and Querying Features

### Addition Workflow

When `Morphology.add(features)` is called:
1. If the input is a string, it checks if it already exists in the `tags` map [spacy/morphology.pyx:45-50]().
2. It converts the input to a dictionary and normalizes it [spacy/morphology.pyx:77-88]().
3. It creates "intified" pairs of (FieldID, FeatureID) where FeatureID refers to the full `Field=Value` string [spacy/morphology.pyx:57-68]().
4. `create_morph_tag` allocates memory for the arrays using `self.mem.alloc` [spacy/morphology.pyx:133-140]().
5. The resulting `MorphAnalysisC` is inserted into the `PreshMap` [spacy/morphology.pyx:142-147]().

**Sources**: [spacy/morphology.pyx:38-75](), [spacy/morphology.pyx:125-140]()

### Feature Queries

The system provides high-performance Cython functions that operate directly on the `MorphAnalysisC` pointer.

| Function | Description |
|----------|-------------|
| `check_feature` | Checks if a specific feature ID exists in the `features` array [spacy/morphology.pxd:20](). |
| `list_features` | Returns a list of all features for the analysis [spacy/morphology.pxd:21](). |
| `get_by_field` | Returns a numpy array of all feature IDs matching a specific field ID [spacy/morphology.pxd:22](). |
| `get_n_by_field` | A `nogil` version that fills a provided buffer with matching feature IDs [spacy/morphology.pxd:23-27](). |

**Sources**: [spacy/morphology.pxd:20-27]()

---

## Integration with Tokens

### MorphAnalysis Python Proxy

Users interact with morphology via the `Token.morph` property, which returns a `MorphAnalysis` object. This object acts as a light wrapper around the underlying `MorphAnalysisC` struct hash.

Title: "MorphAnalysis Proxy Implementation"
```mermaid
graph TD
    Token["Token[spacy/tokens/token.pyx]"] -- "morph property" --> MA["MorphAnalysis[spacy/tokens/morphanalysis.pyx]"]
    MA -- "key" --> Hash["uint64_t hash"]
    MA -- "c" --> Struct["MorphAnalysisC (pointer lookup)"]
    
    subgraph "Accessors"
        Contains["__contains__(feat)"]
        Iter["__iter__()"]
        Get["get(field)"]
        ToString["__str__()"]
    end
    
    MA --> Contains
    MA --> Iter
    MA --> Get
    MA --> ToString
```

**Sources**: [spacy/tokens/token.pyx:104-117](), [spacy/structs.pxd:36-38](), [spacy/tokens/morphanalysis.pyx:1-40]()

### Memory Efficiency

By storing only a `uint64_t` hash (as `uint64_t morph`) on the `TokenC` struct [spacy/structs.pxd:38](), spaCy ensures that documents with millions of tokens only store unique morphological combinations once in the `Vocab.morphology` cache. When `get_token_attr` is called with the `MORPH` attribute, it returns this hash [spacy/tokens/doc.pyx:85-86]().

**Sources**: [spacy/structs.pxd:38](), [spacy/tokens/doc.pyx:85-86]()

---

## Serialization

The `Morphology` class implements `__reduce__` to support pickling. It exports a sorted list of all unique FEATS strings currently in the `StringStore` [spacy/morphology.pyx:33-36](). During unpickling, `unpickle_morphology` re-populates the cache by calling `add()` for each string [spacy/morphology.pyx:202-206]().

**Sources**: [spacy/morphology.pyx:33-36](), [spacy/morphology.pyx:202-206]()

---

# Page: Pipeline Components

# Pipeline Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/ml/models/__init__.py](spacy/ml/models/__init__.py)
- [spacy/ml/models/span_finder.py](spacy/ml/models/span_finder.py)
- [spacy/pipeline/__init__.py](spacy/pipeline/__init__.py)
- [spacy/pipeline/attributeruler.py](spacy/pipeline/attributeruler.py)
- [spacy/pipeline/dep_parser.pyx](spacy/pipeline/dep_parser.pyx)
- [spacy/pipeline/entityruler.py](spacy/pipeline/entityruler.py)
- [spacy/pipeline/lemmatizer.py](spacy/pipeline/lemmatizer.py)
- [spacy/pipeline/morphologizer.pyx](spacy/pipeline/morphologizer.pyx)
- [spacy/pipeline/multitask.pyx](spacy/pipeline/multitask.pyx)
- [spacy/pipeline/ner.pyx](spacy/pipeline/ner.pyx)
- [spacy/pipeline/pipe.pyx](spacy/pipeline/pipe.pyx)
- [spacy/pipeline/sentencizer.pyx](spacy/pipeline/sentencizer.pyx)
- [spacy/pipeline/senter.pyx](spacy/pipeline/senter.pyx)
- [spacy/pipeline/span_finder.py](spacy/pipeline/span_finder.py)
- [spacy/pipeline/spancat.py](spacy/pipeline/spancat.py)
- [spacy/pipeline/tagger.pyx](spacy/pipeline/tagger.pyx)
- [spacy/pipeline/textcat.py](spacy/pipeline/textcat.py)
- [spacy/pipeline/tok2vec.py](spacy/pipeline/tok2vec.py)
- [spacy/pipeline/transition_parser.pyx](spacy/pipeline/transition_parser.pyx)
- [spacy/tests/pipeline/test_attributeruler.py](spacy/tests/pipeline/test_attributeruler.py)
- [spacy/tests/pipeline/test_entity_ruler.py](spacy/tests/pipeline/test_entity_ruler.py)
- [spacy/tests/pipeline/test_lemmatizer.py](spacy/tests/pipeline/test_lemmatizer.py)
- [spacy/tests/pipeline/test_span_finder.py](spacy/tests/pipeline/test_span_finder.py)
- [spacy/tests/pipeline/test_spancat.py](spacy/tests/pipeline/test_spancat.py)
- [spacy/tests/pipeline/test_textcat.py](spacy/tests/pipeline/test_textcat.py)
- [website/docs/api/spancategorizer.mdx](website/docs/api/spancategorizer.mdx)
- [website/docs/api/spanfinder.mdx](website/docs/api/spanfinder.mdx)

</details>



## Purpose and Scope

Pipeline components are the core processing units in spaCy that analyze and annotate documents. Each component receives a `Doc` object, performs linguistic analysis, and returns the modified `Doc` for the next component in the pipeline. Components execute sequentially in the order they are added to the `Language` object, building up layers of linguistic annotations such as part-of-speech tags, syntactic dependencies, named entities, and custom attributes.

This page covers the component registration system, factory mechanism, pipeline management, and component execution flow. For details on specific built-in components, see:
- Tokenization: [Tokenizer](#3.1) — Explain the tokenization process, affix splitting, special cases, caching, and the multi-stage tokenization pipeline.
- Syntactic parsing: [Dependency Parser](#3.2) — Document the transition-based parser, ArcEager system, beam search, neural model integration, and training process.
- Entity recognition: [Named Entity Recognition & Rule-Based Matching](#3.3) — Cover entity recognition, Matcher, PhraseMatcher, EntityRuler, SpanRuler, and pattern-based annotation systems.
- Entity disambiguation: [Entity Linking](#3.4) — Explain the EntityLinker component, KnowledgeBase integration, candidate generation, and entity disambiguation.
- Morphological analysis: [Morphological Analysis & Tagging](#3.5) — Document morphological analysis, POS tagging, and how morphology integrates with tokens.

For information about the `Language` class that manages the pipeline, see [Language Pipeline](#2.1).

## Component Architecture

### Component Callables

All pipeline components must be callables with the signature `Callable[[Doc], Doc]`. Components receive a `Doc` object, modify it in place by adding annotations, and return the same `Doc` for the next component to process [spacy/pipeline/pipe.pyx:24-34]().

```mermaid
graph LR
    Input["Raw Doc"] --> Component["Component<br/>(Doc) -> Doc"]
    Component --> Output["Annotated Doc"]
    
    style Component stroke-width:2px
```

**Diagram: Basic Component Interface**

Components can be implemented as:
- **Function components**: Simple functions decorated with `@Language.component` [spacy/language.py:556-622]().
- **Class components**: Classes with `__call__` methods, registered via `@Language.factory` [spacy/language.py:466-553]().
- **Trainable components**: Classes inheriting from `TrainablePipe` with statistical models [spacy/pipeline/trainable_pipe.py:14-25]().

Sources: [spacy/language.py:74](), [spacy/pipeline/pipe.pyx:15-34](), [spacy/pipeline/trainable_pipe.py:14-25]()

### Component Types

```mermaid
graph TD
    [Component] --> [FunctionComponent]
    [Component] --> [FactoryComponent]
    
    [FunctionComponent] --> [StatelessFunction]
    
    [FactoryComponent] --> [TrainablePipe]
    [FactoryComponent] --> [RuleBasedPipe]
    
    [TrainablePipe] --> [NeuralModel]
    [RuleBasedPipe] --> [MatcherBased]
    
    subgraph "Code Entities"
    [NeuralModel] --- [Tagger]
    [NeuralModel] --- [TextCategorizer]
    [NeuralModel] --- [SpanCategorizer]
    [MatcherBased] --- [EntityRuler]
    [MatcherBased] --- [AttributeRuler]
    end
```

**Diagram: Pipeline Component Type Hierarchy**

Sources: [spacy/language.py:466-622](), [spacy/pipeline/trainable_pipe.py:14-25](), [spacy/pipeline/tagger.pyx:48-52](), [spacy/pipeline/textcat.py:89-93](), [spacy/pipeline/spancat.py:197-201](), [spacy/pipeline/entityruler.py:31-40](), [spacy/pipeline/attributeruler.py:51-56]()

## Component Registration System

### Factory Registration

The `@Language.factory` decorator registers component factories that create component instances. Factories receive the `nlp` object and component `name` as required arguments, plus optional configuration parameters [spacy/language.py:466-553]().

```mermaid
graph TB
    subgraph "Registration"
        [Decorator] --> [FactoryFunc]
        [FactoryFunc] --> [Registry]
    end
    
    subgraph "Metadata"
        [FactoryMeta] --- [DefaultConfig]
        [FactoryMeta] --- [Assigns]
        [FactoryMeta] --- [Requires]
    end
    
    subgraph "Storage"
        [Language._factory_meta]
        [registry.factories]
    end
    
    [FactoryFunc] --- [FactoryMeta]
    [FactoryMeta] --- [Language._factory_meta]
    [Registry] --- [registry.factories]
```

**Diagram: Component Factory Registration System**

The `@Language.factory` decorator performs the following operations:
1. Validates that factory function has `nlp` and `name` arguments [spacy/language.py:510-520]().
2. Creates a `FactoryMeta` object storing component metadata [spacy/language.py:532-540]().
3. Registers the factory in `registry.factories` with an internal name [spacy/language.py:542-544]().
4. Stores metadata in `Language._factory_meta` for retrieval [spacy/language.py:545]().

Sources: [spacy/language.py:466-553](), [spacy/language.py:154]()

### Component Registration

The `@Language.component` decorator provides a simplified registration path for stateless function components. It wraps the function in a factory that returns the function itself [spacy/language.py:556-622]().

```python
@Language.component("my_component")
def my_component(doc: Doc) -> Doc:
    # Modify doc
    return doc
```

Sources: [spacy/language.py:556-622]()

## Pipeline Management

### Adding Components

The `add_pipe` method is the primary interface for adding components to the pipeline. It creates a component instance from a factory and inserts it at the specified position [spacy/language.py:768-836]().

```mermaid
graph TB
    [nlp.add_pipe] --> [create_pipe]
    
    subgraph "Creation"
        [create_pipe] --> [registry.factories.get]
        [registry.factories.get] --> [registry.resolve]
        [registry.resolve] --> [ComponentInstance]
    end
    
    subgraph "Insertion"
        [nlp.add_pipe] --> [_get_pipe_index]
        [_get_pipe_index] --> [InsertAtIndex]
        [InsertAtIndex] --> [_link_components]
    end
```

**Diagram: add_pipe Component Creation and Insertion Flow**

The `add_pipe` method supports flexible positioning using `before`, `after`, `first`, or `last` [spacy/language.py:838-877]().

Sources: [spacy/language.py:768-877]()

### Batch Processing with nlp.pipe

For processing multiple texts efficiently, the `pipe` method batches documents and processes them through components that support batch processing [spacy/language.py:1042-1251]().

```mermaid
graph TB
    subgraph "Input Stream"
        [Texts] --> [Batching]
        [Batching] --> [DocBatches]
    end
    
    subgraph "Component Processing"
        [DocBatches] --> [HasPipeMethod]
        [HasPipeMethod] -- "Yes" --> [component.pipe]
        [HasPipeMethod] -- "No" --> [component.call]
    end
    
    subgraph "Output Stream"
        [ProcessedDocs] --> [IteratorDoc]
    end
```

**Diagram: Batch Processing with nlp.pipe**

Sources: [spacy/language.py:1042-1251](), [spacy/pipeline/pipe.pyx:36-54]()

## Built-in Components

spaCy provides several categories of built-in components, ranging from neural trainable pipes to rule-based logic.

### Trainable Components

| Component | Class | Model Architectures | Purpose |
|-----------|-------|---------------------|---------|
| `tok2vec` | `Tok2Vec` | `HashEmbedCNN`, `MultiHashEmbed` | Computes contextual token representations [spacy/pipeline/tok2vec.py:28-42]() |
| `tagger` | `Tagger` | `Tagger.v2` | Predicts coarse-grained POS tags [spacy/pipeline/tagger.pyx:48-52]() |
| `morphologizer` | `Morphologizer` | `Tagger.v2` | Predicts morphological features and POS [spacy/pipeline/morphologizer.pyx:71-84]() |
| `textcat` | `TextCategorizer` | `TextCatEnsemble`, `TextCatBOW` | Single-label text classification [spacy/pipeline/textcat.py:89-93]() |
| `spancat` | `SpanCategorizer` | `SpanCategorizer.v1` | Multi-label or multi-class span classification [spacy/pipeline/spancat.py:197-201]() |

### Rule-Based Components

| Component | Class | Primary Utility | Purpose |
|-----------|-------|-----------------|---------|
| `entity_ruler` | `EntityRuler` | `Matcher`, `PhraseMatcher` | Add spans to `Doc.ents` using rules [spacy/pipeline/entityruler.py:31-40]() |
| `attribute_ruler` | `AttributeRuler` | `Matcher` | Set token-level attributes via patterns [spacy/pipeline/attributeruler.py:51-56]() |

### Neural Model Bridge

The following diagram bridges the high-level component logic to the underlying Thinc model structures.

```mermaid
graph TD
    subgraph "Natural Language Space (Doc/Pipe)"
        [Tok2VecPipe]
        [TaggerPipe]
        [TextCatPipe]
        [SpanCatPipe]
    end

    subgraph "Code Entity Space (Thinc Models)"
        [MultiHashEmbed.v2]
        [MaxoutWindowEncoder.v2]
        [TaggerModel]
        [Tok2VecListener]
        [SpanCategorizer.v1]
    end

    [Tok2VecPipe] --> [MultiHashEmbed.v2]
    [Tok2VecPipe] --> [MaxoutWindowEncoder.v2]
    [TaggerPipe] --> [TaggerModel]
    [TaggerModel] --> [Tok2VecListener]
    [SpanCatPipe] --> [SpanCategorizer.v1]
    [Tok2VecListener] -.-> [Tok2VecPipe]
```

**Diagram: Bridge between Pipeline Components and Thinc Models**

Sources: [spacy/pipeline/tok2vec.py:28-42](), [spacy/pipeline/tagger.pyx:48-52](), [spacy/pipeline/textcat.py:16-43](), [spacy/pipeline/morphologizer.pyx:27-47](), [spacy/pipeline/spancat.py:19-44]()

## Component Lifecycle

### Initialization and Training
Trainable components must be initialized to infer model dimensions and set up labels. This is done via `nlp.initialize()` [spacy/language.py:1344-1476](). During training, components implement `update` to calculate gradients and update weights [spacy/pipeline/tagger.pyx:150-181](), [spacy/pipeline/textcat.py:182-217]().

### Serialization
Components implement `to_disk` and `from_disk` to save and load their state, including model weights and configuration [spacy/language.py:1948-2120](). Non-trainable components like `EntityRuler` also implement these to persist patterns [spacy/pipeline/entityruler.py:16]().

Sources: [spacy/language.py:1344-2120](), [spacy/pipeline/tagger.pyx:150-181](), [spacy/pipeline/textcat.py:182-217](), [spacy/pipeline/entityruler.py:16](), [spacy/pipeline/spancat.py:15-17]()

---

# Page: Tokenizer

# Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/svlandeg.md](.github/contributors/svlandeg.md)
- [spacy/lang/bo/__init__.py](spacy/lang/bo/__init__.py)
- [spacy/lang/bo/examples.py](spacy/lang/bo/examples.py)
- [spacy/lang/bo/lex_attrs.py](spacy/lang/bo/lex_attrs.py)
- [spacy/lang/bo/stop_words.py](spacy/lang/bo/stop_words.py)
- [spacy/lang/fr/_tokenizer_exceptions_list.py](spacy/lang/fr/_tokenizer_exceptions_list.py)
- [spacy/lang/fr/tokenizer_exceptions.py](spacy/lang/fr/tokenizer_exceptions.py)
- [spacy/lang/gd/__init__.py](spacy/lang/gd/__init__.py)
- [spacy/lang/gd/stop_words.py](spacy/lang/gd/stop_words.py)
- [spacy/lang/gd/tokenizer_exceptions.py](spacy/lang/gd/tokenizer_exceptions.py)
- [spacy/lang/hu/punctuation.py](spacy/lang/hu/punctuation.py)
- [spacy/lang/hu/tokenizer_exceptions.py](spacy/lang/hu/tokenizer_exceptions.py)
- [spacy/lang/tokenizer_exceptions.py](spacy/lang/tokenizer_exceptions.py)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/tests/doc/test_retokenize_merge.py](spacy/tests/doc/test_retokenize_merge.py)
- [spacy/tests/doc/test_retokenize_split.py](spacy/tests/doc/test_retokenize_split.py)
- [spacy/tests/lang/bo/__init__.py](spacy/tests/lang/bo/__init__.py)
- [spacy/tests/lang/bo/test_text.py](spacy/tests/lang/bo/test_text.py)
- [spacy/tests/lang/en/test_customized_tokenizer.py](spacy/tests/lang/en/test_customized_tokenizer.py)
- [spacy/tests/lang/fr/test_exceptions.py](spacy/tests/lang/fr/test_exceptions.py)
- [spacy/tests/lang/fr/test_text.py](spacy/tests/lang/fr/test_text.py)
- [spacy/tests/lang/kmr/test_text.py](spacy/tests/lang/kmr/test_text.py)
- [spacy/tests/serialize/test_serialize_tokenizer.py](spacy/tests/serialize/test_serialize_tokenizer.py)
- [spacy/tests/tokenizer/sun.txt](spacy/tests/tokenizer/sun.txt)
- [spacy/tests/tokenizer/test_explain.py](spacy/tests/tokenizer/test_explain.py)
- [spacy/tests/tokenizer/test_naughty_strings.py](spacy/tests/tokenizer/test_naughty_strings.py)
- [spacy/tests/tokenizer/test_tokenizer.py](spacy/tests/tokenizer/test_tokenizer.py)
- [spacy/tests/tokenizer/test_urls.py](spacy/tests/tokenizer/test_urls.py)
- [spacy/tests/tokenizer/test_whitespace.py](spacy/tests/tokenizer/test_whitespace.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/_retokenize.pyx](spacy/tokens/_retokenize.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



The Tokenizer is spaCy's text segmentation component that converts raw text strings into sequences of tokens stored in `Doc` objects. It implements a multi-stage pipeline combining rule-based affix splitting, special case handling, and intelligent caching to efficiently segment text while respecting language-specific tokenization rules.

For information about the Language pipeline that orchestrates the tokenizer, see [Language Pipeline](#2.1). For details on Doc/Token data structures, see [Data Structures](#2.2).

## Purpose and Scope

The Tokenizer system handles:
- **Text segmentation**: Breaking text into tokens based on whitespace, affixes, and special patterns.
- **Affix processing**: Splitting prefixes, suffixes, and infixes using compiled regex patterns.
- **Special case handling**: Applying exception rules for multi-word tokens and special token sequences.
- **Performance optimization**: Caching tokenization results to avoid redundant processing.
- **Vocabulary integration**: Creating lexeme lookups and managing string hashing.

Sources: [spacy/tokenizer.pyx:25-30](), [spacy/tokenizer.pyx:152-162]()

## Architecture Overview

The Tokenizer operates as a stateful component that maintains caches, special case rules, and references to the shared Vocabulary. It coordinates between multiple pattern matchers and the `Vocab` to produce efficient tokenization results.

Title: Tokenizer Architecture
```mermaid
graph TB
    subgraph "Tokenizer Core"
        Tokenizer["Tokenizer<br/>[spacy/tokenizer.pyx:25]"]
        vocab["Vocab<br/>self.vocab [spacy/vocab.pyx:46]"]
        mem["Memory Pool<br/>self.mem [cymem.Pool]"]
    end
    
    subgraph "Pattern Matchers"
        prefix_search["prefix_search<br/>_prefix_search [spacy/tokenizer.pxd:22]"]
        suffix_search["suffix_search<br/>_suffix_search [spacy/tokenizer.pxd:23]"]
        infix_finditer["infix_finditer<br/>_infix_finditer [spacy/tokenizer.pxd:24]"]
        token_match["token_match<br/>_token_match [spacy/tokenizer.pxd:19]"]
        url_match["url_match<br/>_url_match [spacy/tokenizer.pxd:20]"]
    end
    
    subgraph "Special Cases"
        rules["_rules<br/>self._rules [spacy/tokenizer.pxd:25]"]
        _special_matcher["_special_matcher<br/>PhraseMatcher [spacy/tokenizer.pxd:26]"]
        _specials["_specials<br/>PreshMap [spacy/tokenizer.pxd:16]"]
    end
    
    subgraph "Performance"
        _cache["_cache<br/>PreshMap [spacy/tokenizer.pxd:15]"]
        faster_heuristics["faster_heuristics<br/>_faster_heuristics [spacy/tokenizer.pxd:27]"]
        max_cache_size["max_cache_size<br/>int [spacy/tokenizer.pxd:28]"]
    end
    
    Tokenizer --> vocab
    Tokenizer --> mem
    Tokenizer --> prefix_search
    Tokenizer --> suffix_search
    Tokenizer --> infix_finditer
    Tokenizer --> token_match
    Tokenizer --> url_match
    Tokenizer --> rules
    Tokenizer --> _special_matcher
    Tokenizer --> _specials
    Tokenizer --> _cache
    Tokenizer --> faster_heuristics
    Tokenizer --> max_cache_size
    
    _special_matcher --> vocab
    rules -.loaded into.-> _special_matcher
    rules -.cached in.-> _specials
```

Sources: [spacy/tokenizer.pyx:25-73](), [spacy/tokenizer.pxd:13-28]()

## Tokenization Process Flow

Tokenization follows a two-phase process: affix-based tokenization followed by special case application. This design allows language-general rules to run first, with language-specific exceptions applied afterward.

Title: Tokenization Process Flow
```mermaid
graph TB
    Input["Raw Text String"]
    
    subgraph "Phase 1: Affix Tokenization"
        call["__call__()<br/>[spacy/tokenizer.pyx:152]"]
        tokenize_affixes["_tokenize_affixes()<br/>[spacy/tokenizer.pyx:165]"]
        split_whitespace["Split on Whitespace<br/>[spacy/tokenizer.pyx:186-203]"]
        hash_span["Hash String Span<br/>hash_string() [spacy/strings.pyx:62]"]
        try_cache["_try_specials_and_cache()<br/>[spacy/tokenizer.pyx:364]"]
        tokenize["_tokenize()<br/>[spacy/tokenizer.pyx:393]"]
        split_affixes["_split_affixes()<br/>[spacy/tokenizer.pyx:406]"]
        attach_tokens["_attach_tokens()<br/>[spacy/tokenizer.pyx:454]"]
        save_cached["_save_cached()<br/>[spacy/tokenizer.pyx:473]"]
    end
    
    subgraph "Phase 2: Special Cases"
        apply_special["_apply_special_cases()<br/>[spacy/tokenizer.pyx:243]"]
        find_matches["PhraseMatcher.find_matches()<br/>[spacy/tokenizer.pyx:257]"]
        filter_spans["_filter_special_spans()<br/>[spacy/tokenizer.pyx:287]"]
        prepare_spans["_prepare_special_spans()<br/>[spacy/tokenizer.pyx:303]"]
        retokenize["_retokenize_special_spans()<br/>[spacy/tokenizer.pyx:323]"]
    end
    
    Output["Doc Object<br/>with TokenC Array [spacy/tokens/doc.pxd]"]
    
    Input --> call
    call --> tokenize_affixes
    tokenize_affixes --> split_whitespace
    split_whitespace --> hash_span
    hash_span --> try_cache
    try_cache -->|Cache Miss| tokenize
    try_cache -->|Cache Hit| tokenize_affixes
    tokenize --> split_affixes
    split_affixes --> attach_tokens
    attach_tokens --> save_cached
    save_cached --> tokenize_affixes
    
    tokenize_affixes --> apply_special
    apply_special --> find_matches
    find_matches --> filter_spans
    filter_spans --> prepare_spans
    prepare_spans --> retokenize
    
    retokenize --> Output
```

Sources: [spacy/tokenizer.pyx:152-210](), [spacy/tokenizer.pyx:243-285](), [spacy/strings.pyx:62-68]()

### Phase 1: Affix Tokenization

The affix tokenization phase processes text segments through pattern matching and cache lookups:

| Step | Function | Purpose |
|------|----------|---------|
| 1. Whitespace Split | `_tokenize_affixes` | Segment text on whitespace boundaries using `uc.isspace()` [spacy/tokenizer.pyx:186-203]() |
| 2. Hash Lookup | `hash_string()` | Generate 64-bit hash for cache key [spacy/strings.pyx:62]() |
| 3. Cache Check | `_try_specials_and_cache()` | Check `_specials` and `_cache` PreshMaps [spacy/tokenizer.pyx:364]() |
| 4. Affix Splitting | `_split_affixes()` | Apply prefix/suffix/infix patterns [spacy/tokenizer.pyx:406]() |
| 5. Token Attachment | `_attach_tokens()` | Create tokens from lexemes [spacy/tokenizer.pyx:454]() |
| 6. Cache Save | `_save_cached()` | Store result in `_cache` [spacy/tokenizer.pyx:473]() |

The tokenizer maintains two separate caches:
- `_specials`: Contains pre-tokenized special case patterns (never evicted) [spacy/tokenizer.pxd:16]().
- `_cache`: Contains affix-tokenized results (size-limited LRU cache) [spacy/tokenizer.pxd:15]().

Sources: [spacy/tokenizer.pyx:165-210](), [spacy/tokenizer.pyx:364-391](), [spacy/tokenizer.pxd:15-16]()

### Phase 2: Special Case Application

After affix tokenization, the tokenizer applies special cases to handle multi-word expressions and exceptions:

Title: Special Case Retokenization Logic
```mermaid
graph LR
    Doc["Initial Doc<br/>[spacy/tokens/doc.pxd]"]
    
    subgraph "Special Case Matching"
        PhraseMatcher["PhraseMatcher.find_matches()<br/>[spacy/matcher/phrasematcher.pyx]"]
        Filter["_filter_special_spans()<br/>[spacy/tokenizer.pyx:287]"]
        Prepare["_prepare_special_spans()<br/>[spacy/tokenizer.pyx:303]"]
    end
    
    subgraph "Retokenization"
        Check["Check if modify_in_place<br/>[spacy/tokenizer.pyx:276]"]
        InPlace["Modify TokenC array<br/>in place"]
        Allocate["Allocate new array<br/>copy back"]
        Apply["_retokenize_special_spans()<br/>[spacy/tokenizer.pyx:323]"]
    end
    
    FinalDoc["Final Doc<br/>with special cases applied"]
    
    Doc --> PhraseMatcher
    PhraseMatcher --> Filter
    Filter --> Prepare
    Prepare --> Check
    Check -->|"Size never increases"| InPlace
    Check -->|"Size may increase"| Allocate
    InPlace --> Apply
    Allocate --> Apply
    Apply --> FinalDoc
```

Sources: [spacy/tokenizer.pyx:243-285](), [spacy/tokenizer.pyx:287-362]()

## Affix-Based Tokenization

Affix tokenization uses three types of compiled regex patterns to segment tokens:

### Pattern Types

**Prefix Patterns** (`prefix_search`):
- Matches text at the start of a token (e.g., `"`, `'`, `(`, `£`, `$`).
- Applied iteratively until no match or special case encountered.
- Managed via `prefix_search` property [spacy/tokenizer.pyx:94-101]().

**Suffix Patterns** (`suffix_search`):
- Matches text at the end of a token (e.g., `"`, `'`, `)`, `.`, `,`, `!`).
- Applied iteratively after prefix removal.
- Managed via `suffix_search` property [spacy/tokenizer.pyx:103-110]().

**Infix Patterns** (`infix_finditer`):
- Finds splitting points within a token (e.g., hyphens, slashes).
- Creates multiple tokens from a single segment.
- Managed via `infix_finditer` property [spacy/tokenizer.pyx:112-119]().

Sources: [spacy/tokenizer.pyx:94-119]()

### Affix Splitting Algorithm

The `_split_affixes()` method implements an iterative algorithm that alternates between prefix and suffix removal. It checks against `_specials` and `token_match` to avoid splitting tokens that should remain whole.

Sources: [spacy/tokenizer.pyx:406-452]()

## Special Cases and Exceptions

Special cases override the default tokenization for specific text sequences. They are defined in the `rules` dictionary and loaded into both the `_specials` cache and the `_special_matcher` PhraseMatcher.

### Special Case Structure

Each special case maps a text string to a list of token specifications, typically including the `ORTH` (original text) and `NORM` (normalized form).

```python
# Example special case structure (conceptual)
# rules = { "don't": [{ORTH: "do"}, {ORTH: "n't", NORM: "not"}] }
```

Sources: [spacy/tokenizer.pyx:31-59](), [spacy/lang/tokenizer_exceptions.py:63-72]()

### Loading Special Cases

The `_load_special_cases()` method processes rules during initialization, creating `TokenC` arrays for the cached entries.

Sources: [spacy/tokenizer.pyx:494-569]()

## Caching Mechanism

The tokenizer implements a two-tier caching system to avoid redundant processing.

### Cache Structure

| Cache | Type | Purpose | Eviction Policy |
|-------|------|---------|-----------------|
| `_specials` | `PreshMap` | Special case tokens [spacy/tokenizer.pxd:16]() | Never evicted |
| `_cache` | `PreshMap` | Affix-tokenized results [spacy/tokenizer.pxd:15]() | LRU with `max_cache_size` [spacy/tokenizer.pyx:73]() |

Both caches use the 64-bit hash of the input string as the key, computed by `hash_string()` from the `StringStore` [spacy/strings.pyx:62]().

### Cache Data Structure

The `_Cached` struct stores tokenization results in a union to minimize memory usage:

Title: Cache Data Layout
```mermaid
graph TB
    subgraph "_Cached Struct [spacy/vocab.pxd:20]"
        data["LexemesOrTokens data<br/>union [spacy/vocab.pxd:15]"]
        is_lex["bint is_lex<br/>flag"]
        length["int length<br/>token count"]
    end
    
    subgraph "Union: LexemesOrTokens [spacy/vocab.pxd:15]"
        lexemes["const LexemeC* const* lexemes<br/>Lexeme pointers"]
        tokens["const TokenC* tokens<br/>Token structs"]
    end
    
    data -.points to.-> lexemes
    data -.points to.-> tokens
    is_lex -.determines which.-> data
```

Sources: [spacy/vocab.pxd:15-23](), [spacy/tokenizer.pyx:473-493]()

## Integration with Language Data

The Tokenizer is created during Language initialization. Each language subclass defines default tokenization patterns.

### Default Patterns

| Attribute | Purpose |
|-----------|---------|
| `prefixes` | Prefix regex patterns |
| `suffixes` | Suffix regex patterns |
| `infixes` | Infix regex patterns |
| `tokenizer_exceptions` | Special case rules (e.g. `BASE_EXCEPTIONS` [spacy/lang/tokenizer_exceptions.py:60]()) |
| `token_match` | Custom token matcher |
| `url_match` | URL pattern matcher (e.g. `URL_MATCH` [spacy/lang/tokenizer_exceptions.py:57]()) |

Sources: [spacy/lang/tokenizer_exceptions.py:1-60](), [spacy/lang/fr/tokenizer_exceptions.py:30-79]()

## Memory Management

The tokenizer allocates memory from two pools:

1. **Tokenizer Memory Pool** (`self.mem`): Used for cache entries and internal data structures. It is a `cymem.Pool` instance [spacy/tokenizer.pyx:60]().
2. **Vocab Memory Pool** (`vocab.mem`): Used for lexeme storage and shared resources [spacy/vocab.pyx:80]().

The `Vocab` also supports a `memory_zone` context manager which allows programmatic management of temporary resources during high-volume processing [spacy/vocab.pyx:131-158]().

Sources: [spacy/tokenizer.pyx:60](), [spacy/vocab.pyx:80-98](), [spacy/vocab.pyx:131-158]()

## Retokenization

spaCy provides a `Retokenizer` helper for modifying an existing `Doc` object, allowing for merging or splitting tokens after the initial tokenization phase.

Title: Retokenizer Flow
```mermaid
graph TB
    subgraph "Retokenizer [spacy/tokens/_retokenize.pyx:23]"
        merge["merge(span, attrs)<br/>[spacy/tokens/_retokenize.pyx:42]"]
        split["split(token, orths, heads, attrs)<br/>[spacy/tokens/_retokenize.pyx:63]"]
        exit["__exit__()<br/>[spacy/tokens/_retokenize.pyx:110]"]
    end
    
    subgraph "C-Level Implementation"
        c_merge["_merge(doc, merges)<br/>[spacy/tokens/_retokenize.pyx:138]"]
        c_split["_split(doc, index, orths, heads, attrs)"]
    end
    
    merge --> exit
    split --> exit
    exit --> c_merge
    exit --> c_split
```

Sources: [spacy/tokens/_retokenize.pyx:23-135](), [spacy/tokens/_retokenize.pyx:138-160]()

---

# Page: Dependency Parser

# Dependency Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/lang/kmr/__init__.py](spacy/lang/kmr/__init__.py)
- [spacy/lang/kmr/examples.py](spacy/lang/kmr/examples.py)
- [spacy/lang/kmr/lex_attrs.py](spacy/lang/kmr/lex_attrs.py)
- [spacy/lang/kmr/stop_words.py](spacy/lang/kmr/stop_words.py)
- [spacy/lang/tn/__init__.py](spacy/lang/tn/__init__.py)
- [spacy/ml/featureextractor.py](spacy/ml/featureextractor.py)
- [spacy/ml/parser_model.pyx](spacy/ml/parser_model.pyx)
- [spacy/pipeline/_edit_tree_internals/__init__.py](spacy/pipeline/_edit_tree_internals/__init__.py)
- [spacy/pipeline/_edit_tree_internals/edit_trees.pxd](spacy/pipeline/_edit_tree_internals/edit_trees.pxd)
- [spacy/pipeline/_edit_tree_internals/edit_trees.pyx](spacy/pipeline/_edit_tree_internals/edit_trees.pyx)
- [spacy/pipeline/_parser_internals/_state.pxd](spacy/pipeline/_parser_internals/_state.pxd)
- [spacy/pipeline/_parser_internals/arc_eager.pyx](spacy/pipeline/_parser_internals/arc_eager.pyx)
- [spacy/pipeline/_parser_internals/ner.pyx](spacy/pipeline/_parser_internals/ner.pyx)
- [spacy/pipeline/_parser_internals/nonproj.hh](spacy/pipeline/_parser_internals/nonproj.hh)
- [spacy/pipeline/_parser_internals/nonproj.pxd](spacy/pipeline/_parser_internals/nonproj.pxd)
- [spacy/pipeline/_parser_internals/nonproj.pyx](spacy/pipeline/_parser_internals/nonproj.pyx)
- [spacy/pipeline/_parser_internals/stateclass.pyx](spacy/pipeline/_parser_internals/stateclass.pyx)
- [spacy/pipeline/_parser_internals/transition_system.pxd](spacy/pipeline/_parser_internals/transition_system.pxd)
- [spacy/pipeline/_parser_internals/transition_system.pyx](spacy/pipeline/_parser_internals/transition_system.pyx)
- [spacy/pipeline/edit_tree_lemmatizer.py](spacy/pipeline/edit_tree_lemmatizer.py)
- [spacy/pipeline/transition_parser.pxd](spacy/pipeline/transition_parser.pxd)
- [spacy/tests/doc/test_add_entities.py](spacy/tests/doc/test_add_entities.py)
- [spacy/tests/lang/kmr/__init__.py](spacy/tests/lang/kmr/__init__.py)
- [spacy/tests/lang/test_initialize.py](spacy/tests/lang/test_initialize.py)
- [spacy/tests/parser/test_add_label.py](spacy/tests/parser/test_add_label.py)
- [spacy/tests/parser/test_arc_eager_oracle.py](spacy/tests/parser/test_arc_eager_oracle.py)
- [spacy/tests/parser/test_ner.py](spacy/tests/parser/test_ner.py)
- [spacy/tests/parser/test_neural_parser.py](spacy/tests/parser/test_neural_parser.py)
- [spacy/tests/parser/test_nn_beam.py](spacy/tests/parser/test_nn_beam.py)
- [spacy/tests/parser/test_nonproj.py](spacy/tests/parser/test_nonproj.py)
- [spacy/tests/parser/test_parse.py](spacy/tests/parser/test_parse.py)
- [spacy/tests/parser/test_preset_sbd.py](spacy/tests/parser/test_preset_sbd.py)
- [spacy/tests/pipeline/test_edit_tree_lemmatizer.py](spacy/tests/pipeline/test_edit_tree_lemmatizer.py)
- [spacy/tokens/graph.pyx](spacy/tokens/graph.pyx)

</details>



## Purpose and Scope

The Dependency Parser is a **transition-based syntactic parser** that analyzes grammatical structure by predicting head-dependent relationships between words in a sentence. This document covers the parser's architecture, the ArcEager transition system, state management, neural model integration, beam search capabilities, and the training process.

For information about other pipeline components, see [Pipeline Components](). For details on how the parser is configured and trained via CLI, see [Training Workflow](). For information about the Language pipeline that manages the parser, see [Language Pipeline]().

---

## Architecture Overview

The dependency parser is implemented as a **transition-based parser** using the ArcEager transition system. It processes documents by maintaining a parsing state and predicting a sequence of actions (transitions) that incrementally build the dependency tree.

### High-Level Parser Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        Doc["Doc object<br/>(tokens from Tokenizer)"]
        Tensor["Token embeddings<br/>(from tok2vec/transformer)"]
    end
    
    subgraph "Parser Component"
        Parser["DependencyParser<br/>spacy.pipeline.dep_parser.DependencyParser"]
        Model["Neural Model<br/>DEFAULT_PARSER_MODEL"]
        Moves["Transition System<br/>ArcEager"]
    end
    
    subgraph "State Management"
        StateClass["StateClass<br/>spacy.pipeline._parser_internals.stateclass.StateClass"]
        StateC["StateC struct<br/>(C++ core state)"]
        TokenC["TokenC array<br/>(C-level token data)"]
    end
    
    subgraph "Prediction Loop"
        ScorePred["Score predictions<br/>(action probabilities)"]
        ActionSelect["Action selection<br/>(greedy or beam)"]
        StateUpdate["State transition<br/>(apply action)"]
    end
    
    subgraph "Output"
        AnnotatedDoc["Doc with dependencies<br/>(head, dep annotations)"]
    end
    
    Doc --> Parser
    Tensor --> Model
    Parser --> Model
    Parser --> Moves
    
    Model --> ScorePred
    Moves --> StateClass
    StateClass --> StateC
    StateC --> TokenC
    
    ScorePred --> ActionSelect
    ActionSelect --> StateUpdate
    Moves --> StateUpdate
    StateClass --> StateUpdate
    
    StateUpdate --> StateClass
    StateUpdate --> AnnotatedDoc
    
    Parser -.manages.-> StateClass
```

**Sources:** [spacy/pipeline/dep_parser.py:8-9](), [spacy/pipeline/transition_parser.py:8](), [spacy/pipeline/_parser_internals/stateclass.pxd:18-23](), [spacy/pipeline/_parser_internals/_state.pxd:29-42]()

The parser operates in three phases:
1. **State Initialization**: Create `StateClass` objects from `Doc` tokens.
2. **Iterative Prediction**: Neural model scores actions → select highest-scoring valid action → update state via `action.do(state.c, action.label)`.
3. **Finalization**: Write dependency annotations back to the `Doc` object. Non-projective trees are handled via deprojectivization post-processing [spacy/pipeline/_parser_internals/nonproj.pyx:91-96]().

---

## Transition System: ArcEager

The ArcEager transition system is a set of actions that build dependency trees through a sequence of state transitions. It maintains a stack and buffer of tokens and predicts arc attachments incrementally.

### ArcEager Actions

```mermaid
graph LR
    subgraph "ArcEager Transition System"
        Actions["ArcEager.get_actions()"]
        
        subgraph "Action Types"
            Shift["SHIFT (S)<br/>(move buffer to stack)"]
            Reduce["REDUCE (D)<br/>(pop from stack)"]
            Left["LEFT (L)<br/>(attach left, add label)"]
            Right["RIGHT (R)<br/>(attach right, add label)"]
            Break["BREAK (B)<br/>(sentence break)"]
        end
        
        subgraph "Action Registry"
            ActionID["Action ID → int"]
            ActionName["Action name → str"]
            ActionLabel["Dependency label"]
        end
    end
    
    Actions --> Shift
    Actions --> Reduce
    Actions --> Left
    Actions --> Right
    Actions --> Break
    
    Left --> ActionID
    Right --> ActionID
    Left --> ActionLabel
    Right --> ActionLabel
```

**Sources:** [spacy/pipeline/_parser_internals/arc_eager.pyx:30-46](), [spacy/pipeline/_parser_internals/arc_eager.pyx:21-22]()

### Action Definitions

| Action ID | Action Name | Move Code | Effect |
|-----------|-------------|-----------|--------|
| 0 | `SHIFT` | `S` | Move token from buffer to stack. |
| 1 | `REDUCE` | `D` | Pop top of stack (if head is already attached). |
| 2 | `LEFT` | `L` | Attach stack top as dependent of buffer[0] with a specific label. |
| 3 | `RIGHT` | `R` | Attach buffer[0] as dependent of stack top with a specific label. |
| 4 | `BREAK` | `B` | Marks a sentence boundary. |

**Sources:** [spacy/pipeline/_parser_internals/arc_eager.pyx:30-46]()

---

## State Management

The parser tracks the parsing state through the `StateClass` wrapper, which provides a Python interface to the underlying C++ `StateC` class.

### StateClass Structure

| Method/Property | Return Type | Purpose |
|-----------------|-------------|---------|
| `stack` | `vector[int]` | Indices of tokens currently in the stack [spacy/pipeline/_parser_internals/_state.pxd:32](). |
| `S(i)` | `int` | Returns the index of the $i$-th token from the top of the stack [spacy/pipeline/_parser_internals/_state.pxd:134-139](). |
| `B(i)` | `int` | Returns the index of the $i$-th token in the buffer [spacy/pipeline/_parser_internals/_state.pxd:141-151](). |
| `H(child)` | `int` | Returns the current head index for a given child token [spacy/pipeline/_parser_internals/_state.pxd:182-186](). |
| `is_final()` | `bool` | Returns True if the parsing sequence for the document is complete. |

**Sources:** [spacy/pipeline/_parser_internals/_state.pxd:29-152](), [spacy/pipeline/_parser_internals/stateclass.pxd:18-23]()

### Context Token Extraction
The neural model uses `StateC.set_context_tokens` to extract specific token indices relative to the current state (e.g., `S(0)`, `B(0)`, `B(1)`) to generate features for the prediction step.

**Sources:** [spacy/pipeline/_parser_internals/_state.pxd:63-132]()

---

## Neural Model Integration

The parser uses a neural network to score possible actions. The default model is registered via `DEFAULT_PARSER_MODEL`.

### Model Architecture

```mermaid
graph TB
    subgraph "ML Components"
        ParserModel["Model Architecture<br/>spacy.TransitionBasedParser.v2"]
        
        subgraph "Neural Logic"
            Tok2Vec["Tok2Vec Model<br/>(DEFAULT_TOK2VEC_MODEL)"]
            LowerModel["Parser Logic<br/>(Hidden Layers)"]
        end
    end
    
    subgraph "Prediction Flow"
        Predict["parser.model.predict()"]
        Scores["Scores per Action"]
        ValidActions["Valid Action Filter"]
    end
    
    Tok2Vec --> LowerModel
    LowerModel --> Predict
    Predict --> Scores
    Scores --> ValidActions
```

**Sources:** [spacy/pipeline/dep_parser.py:9-10](), [spacy/tests/parser/test_neural_parser.py:6-8](), [spacy/tests/parser/test_neural_parser.py:46-51]()

### Inference and Pruning
The model produces scores for every registered move. Pruning ensures that actions invalid for the current state (e.g., `REDUCE` on an empty stack) are not selected. Unseen classes are often set to a minimum score value `MIN_SCORE` [spacy/pipeline/_parser_internals/arc_eager.pyx:25]().

---

## Beam Search

The parser supports beam search to explore multiple parsing hypotheses, improving accuracy over greedy decoding.

### Beam Parsing Logic
Beam search is managed by the `beam_parse` method in components like `EntityRecognizer` (which shares the transition parser infrastructure). It uses a `Beam` object from Thinc to track the top-k states.

```python
# beam parse invocation in tests
ner.beam_parse(docs, drop=0.0, beam_width=beam_width, beam_density=beam_density)
```

**Sources:** [spacy/tests/parser/test_ner.py:207-226](), [spacy/pipeline/_parser_internals/ner.pyx:7]()

---

## Training Process

Training involves finding the sequence of actions that leads to the gold-standard dependency tree while minimizing a log-loss objective.

### Oracle and Gold States
The parser uses an **Oracle** to determine the correct action at any given state. The `ArcEagerGold` class tracks the "cost" of each action relative to the gold tree.

| Component | Purpose |
|-----------|---------|
| `create_gold_state` | Allocates memory for gold heads, labels, and child counts [spacy/pipeline/_parser_internals/arc_eager.pyx:71-83](). |
| `update_gold_state` | Updates the status of children in the stack vs buffer to calculate transition costs [spacy/pipeline/_parser_internals/arc_eager.pyx:158-171](). |
| `push_cost` / `pop_cost` | Internal C functions calculating the penalty for specific transitions [spacy/pipeline/_parser_internals/arc_eager.pyx:153-154](). |

**Sources:** [spacy/pipeline/_parser_internals/arc_eager.pyx:71-155](), [spacy/pipeline/_parser_internals/arc_eager.pyx:158-197](), [spacy/pipeline/_parser_internals/arc_eager.pyx:199-214]()

### Loss Function and Updates
The `update` method processes a batch of `Example` objects. It calculates the gradient of the loss with respect to the scores and updates the model weights using an optimizer like `Adam`.

**Sources:** [spacy/tests/parser/test_parse.py:81-90](), [spacy/tests/parser/test_neural_parser.py:86-94](), [spacy/pipeline/edit_tree_lemmatizer.py:86-111]()

---

# Page: Named Entity Recognition & Rule-Based Matching

# Named Entity Recognition & Rule-Based Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/peter-exos.md](.github/contributors/peter-exos.md)
- [spacy/matcher/dependencymatcher.pyx](spacy/matcher/dependencymatcher.pyx)
- [spacy/matcher/levenshtein.pyx](spacy/matcher/levenshtein.pyx)
- [spacy/matcher/matcher.pxd](spacy/matcher/matcher.pxd)
- [spacy/matcher/matcher.pyi](spacy/matcher/matcher.pyi)
- [spacy/matcher/matcher.pyx](spacy/matcher/matcher.pyx)
- [spacy/matcher/phrasematcher.pxd](spacy/matcher/phrasematcher.pxd)
- [spacy/matcher/phrasematcher.pyx](spacy/matcher/phrasematcher.pyx)
- [spacy/ml/models/__init__.py](spacy/ml/models/__init__.py)
- [spacy/ml/models/span_finder.py](spacy/ml/models/span_finder.py)
- [spacy/pipeline/__init__.py](spacy/pipeline/__init__.py)
- [spacy/pipeline/attributeruler.py](spacy/pipeline/attributeruler.py)
- [spacy/pipeline/entityruler.py](spacy/pipeline/entityruler.py)
- [spacy/pipeline/lemmatizer.py](spacy/pipeline/lemmatizer.py)
- [spacy/pipeline/span_finder.py](spacy/pipeline/span_finder.py)
- [spacy/pipeline/spancat.py](spacy/pipeline/spancat.py)
- [spacy/tests/matcher/test_dependency_matcher.py](spacy/tests/matcher/test_dependency_matcher.py)
- [spacy/tests/matcher/test_levenshtein.py](spacy/tests/matcher/test_levenshtein.py)
- [spacy/tests/matcher/test_matcher_api.py](spacy/tests/matcher/test_matcher_api.py)
- [spacy/tests/matcher/test_matcher_logic.py](spacy/tests/matcher/test_matcher_logic.py)
- [spacy/tests/matcher/test_pattern_validation.py](spacy/tests/matcher/test_pattern_validation.py)
- [spacy/tests/matcher/test_phrase_matcher.py](spacy/tests/matcher/test_phrase_matcher.py)
- [spacy/tests/pipeline/test_attributeruler.py](spacy/tests/pipeline/test_attributeruler.py)
- [spacy/tests/pipeline/test_entity_ruler.py](spacy/tests/pipeline/test_entity_ruler.py)
- [spacy/tests/pipeline/test_lemmatizer.py](spacy/tests/pipeline/test_lemmatizer.py)
- [spacy/tests/pipeline/test_span_finder.py](spacy/tests/pipeline/test_span_finder.py)
- [spacy/tests/pipeline/test_spancat.py](spacy/tests/pipeline/test_spancat.py)
- [website/docs/api/dependencymatcher.mdx](website/docs/api/dependencymatcher.mdx)
- [website/docs/api/spancategorizer.mdx](website/docs/api/spancategorizer.mdx)
- [website/docs/api/spanfinder.mdx](website/docs/api/spanfinder.mdx)
- [website/docs/usage/rule-based-matching.mdx](website/docs/usage/rule-based-matching.mdx)
- [website/docs/usage/v3-5.mdx](website/docs/usage/v3-5.mdx)
- [website/src/components/list.js](website/src/components/list.js)
- [website/src/styles/list.module.sass](website/src/styles/list.module.sass)

</details>



Named Entity Recognition (NER) and rule-based matching are complementary approaches for identifying and extracting structured information from text. spaCy provides both statistical components and powerful rule-based matching systems (`Matcher`, `PhraseMatcher`, `EntityRuler`, `SpanRuler`, `SpanCategorizer`) that can be used independently or in combination to identify spans of interest.

## 1. Core Matching Engines

spaCy provides three primary low-level matching engines implemented in Cython for high performance.

### 1.1 Matcher (Token-based)
The `Matcher` operates over sequences of tokens using a domain-specific language (DSL) defined as lists of dictionaries. Each dictionary represents one token and its attributes.

- **Implementation**: Uses a power-set of attributes to quickly filter candidates before performing full pattern matching. [spacy/matcher/matcher.pyx:32-37]()
- **Quantifiers**: Supports RegEx-style operators like `!`, `?`, `+`, `*`, and range quantifiers `{n,m}`. [spacy/matcher/matcher.pyx:90-99]()
- **Fuzzy Matching**: Supports `FUZZY` operators using Levenshtein distance comparison. [spacy/matcher/matcher.pyx:44-46](), [spacy/matcher/levenshtein.pyx:1-10]()
- **Greedy Matching**: Allows filtering matches by "FIRST" or "LONGEST" non-overlapping sets per key. [spacy/matcher/matcher.pyx:101-105]()

### 1.2 PhraseMatcher (String-based)
The `PhraseMatcher` is optimized for matching large terminology lists (gazetteers). Instead of token patterns, it accepts `Doc` objects as patterns.

- **Algorithm**: Uses a Trie-based matching algorithm (adapted from FlashText) for $O(n)$ complexity relative to the document length, regardless of the number of patterns. [spacy/matcher/phrasematcher.pyx:18-29]()
- **Attributes**: Can match on specific attributes like `ORTH`, `LOWER`, or `LEMMA`. [spacy/matcher/phrasematcher.pyx:50-62]()

### 1.3 DependencyMatcher
Matches patterns within the dependency tree rather than linear token sequences.

- **Operators**: Supports tree operators like `<` (head of), `>` (governs), `<<` (ancestor of), and `$-` (immediate left sibling). [spacy/matcher/dependencymatcher.pyx:70-91]()
- **Structure**: Patterns are defined as anchor nodes with relations to other nodes using `RIGHT_ID`, `LEFT_ID`, and `REL_OP`. [spacy/matcher/dependencymatcher.pyx:113-158]()

Sources: [spacy/matcher/matcher.pyx:32-113](), [spacy/matcher/phrasematcher.pyx:18-63](), [spacy/matcher/dependencymatcher.pyx:19-91]()

## 2. Rule-Based Pipeline Components

These components wrap the matching engines into standard spaCy `Pipe` objects that can be added to the pipeline via `nlp.add_pipe`.

### 2.1 EntityRuler
The `EntityRuler` manages both a `Matcher` and a `PhraseMatcher` to assign entities to `doc.ents`.

- **Data Flow**:
    1. Receives a `Doc` via `__call__`. [spacy/pipeline/entityruler.py:112-126]()
    2. Runs internal `Matcher` and `PhraseMatcher` in `match()`. [spacy/pipeline/entityruler.py:128-133]()
    3. Filters overlapping matches, preferring the longest match. [spacy/pipeline/entityruler.py:137-139]()
    4. Updates `doc.ents` in `set_annotations()`. If `overwrite_ents` is `False`, it respects existing entities. [spacy/pipeline/entityruler.py:141-161]()

### 2.2 AttributeRuler
Used to set token-level attributes (like `TAG`, `POS`, `MORPH`, `LEMMA`) based on patterns. It is often used to correct systematic errors in statistical taggers.

- **Pattern Logic**: Uses an internal `Matcher` to find tokens and applies a dictionary of attributes to the matched span at a specific index. [spacy/pipeline/attributeruler.py:51-56](), [spacy/pipeline/attributeruler.py:147-167]()
- **Compatibility**: Supports importing patterns from legacy `tag_map` and `morph_rules` formats. [spacy/pipeline/attributeruler.py:169-192]()

Sources: [spacy/pipeline/entityruler.py:31-161](), [spacy/pipeline/attributeruler.py:51-167]()

## 3. Span Categorization (SpanCat)

The `SpanCategorizer` is a trainable pipeline component designed to label spans of text, specifically supporting overlapping and nested spans, which the standard `EntityRecognizer` cannot handle.

- **Architecture**: It uses a `Suggester` function to propose candidate spans, which are then scored by a Thinc `Model`. [spacy/pipeline/spancat.py:197-217]()
- **Suggesters**: Common suggesters include `ngram_suggester` (all spans up to a certain length) and `preset_spans_suggester` (spans already on the `Doc`). [spacy/pipeline/spancat.py:84-158]()
- **Storage**: Unlike NER which uses `doc.ents`, SpanCat stores results in `doc.spans[spans_key]`. [spacy/pipeline/spancat.py:211-215]()

### SpanCat Data Flow Diagram
This diagram maps the transformation from proposed text spans to classified span groups.

```mermaid
graph TD
    subgraph "Natural Language Space"
        doc["Doc object"]
        tokens["Tokens 0..N"]
    end

    subgraph "Code Entity Space (SpanCategorizer)"
        suggester["Suggester (e.g., ngram_suggester)"]
        ragged["thinc.types.Ragged (indices)"]
        model["thinc.api.Model (scorer)"]
        scores["thinc.types.Floats2d"]
        
        doc --> suggester
        suggester -->|"outputs"| ragged
        ragged -->|"input to"| model
        model -->|"predicts"| scores
        scores -->|"filtered by threshold"| final_spans["doc.spans['sc']"]
    end
```
Sources: [spacy/pipeline/spancat.py:84-110](), [spacy/pipeline/spancat.py:203-240](), [spacy/pipeline/spancat.py:408-430]()

## 4. Statistical Named Entity Recognition

The `EntityRecognizer` (NER) is a transition-based parser that uses a neural network to predict entity boundaries and labels.

### 4.1 Transitions & Actions
The NER uses the `BiluoPushDown` transition system. [spacy/pipeline/_parser_internals/ner.pyx:14]()

| Tag | Meaning | BILUO Representation |
| --- | --- | --- |
| **B** | Beginning | `B-LABEL` |
| **I** | Inside | `I-LABEL` |
| **L** | Last | `L-LABEL` |
| **U** | Unit (Single) | `U-LABEL` |
| **O** | Outside | `O` |

Sources: [spacy/training/example.py:17](), [spacy/pipeline/_parser_internals/ner.pyx:14](), [spacy/tests/parser/test_ner.py:105-115]()

### 4.2 NER Architecture Diagram
This diagram bridges the Natural Language space to the internal transition states used by the `EntityRecognizer`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        raw_text["'Apple is looking at buying U.K. startup'"]
        tokens["[Apple, is, looking, at, buying, U.K., startup]"]
    end

    subgraph "Code Entity Space (EntityRecognizer)"
        direction TB
        predictor["spacy.pipeline.ner.EntityRecognizer"]
        moves["spacy.pipeline._parser_internals.ner.BiluoPushDown"]
        state["spacy.pipeline._parser_internals.stateclass.StateClass"]
        
        predictor -->|"calls"| moves
        moves -->|"updates"| state
        state -->|"predicts"| action["Action: B-ORG, U-GPE, etc."]
    end

    raw_text -->|"Tokenizer"| tokens
    tokens -->|"Input to"| predictor
    action -->|"Sets"| doc_ents["doc.ents"]
```
Sources: [spacy/pipeline/ner.pyx:13-15](), [spacy/pipeline/transition_parser.pxd](), [spacy/pipeline/_parser_internals/ner.pyx:14]()

## 5. Implementation Details

### Pattern Preprocessing
When patterns are added to a `Matcher`, they are normalized and interned into the `Vocab`.

- `_preprocess_pattern`: Converts string attributes (like "LOWER") to their integer IDs from `spacy.attrs`. [spacy/matcher/matcher.pyx:133-139]()
- `init_pattern`: Cython function that allocates memory in the `Pool` for the pattern structure. [spacy/matcher/matcher.pyx:140]()

### EntityRuler Annotation Logic
The `EntityRuler` must handle conflicts between rules and existing annotations.

```mermaid
graph TD
    subgraph "spacy.pipeline.entityruler.EntityRuler.set_annotations"
        start["Start Loop: matches"]
        check_overlap{"Overlap with doc.ents?"}
        overwrite_check{"self.overwrite == True?"}
        create_span["Create Span(doc, start, end)"]
        filter_ents["Remove overlapping existing ents"]
        update_ents["doc.ents = entities + new_entities"]
        
        start --> check_overlap
        check_overlap -- "Yes" --> overwrite_check
        check_overlap -- "No" --> create_span
        overwrite_check -- "Yes" --> create_span
        overwrite_check -- "No" --> start
        create_span --> filter_ents
        filter_ents --> update_ents
        update_ents --> start
    end
```
Sources: [spacy/pipeline/entityruler.py:141-161]()

## 6. Comparison Table: Rule-Based Components

| Component | Target Data | Engine | Primary Use Case |
| --- | --- | --- | --- |
| `EntityRuler` | `doc.ents` | `Matcher` + `PhraseMatcher` | Named Entity Recognition (non-overlapping) |
| `SpanRuler` | `doc.spans` | `Matcher` + `PhraseMatcher` | Overlapping spans, nested entities |
| `AttributeRuler` | `Token` attrs | `Matcher` | Fixing POS/Lemma/Tag errors |
| `DependencyMatcher` | `(match_id, indices)` | `Matcher` (internal) | Semantic relations, complex syntax |

Sources: [spacy/pipeline/entityruler.py:31-40](), [spacy/pipeline/attributeruler.py:51-56](), [spacy/matcher/dependencymatcher.pyx:19-30](), [spacy/tests/pipeline/test_entity_ruler.py:8]()

---

# Page: Entity Linking

# Entity Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/ml/models/entity_linker.py](spacy/ml/models/entity_linker.py)
- [spacy/pipeline/entity_linker.py](spacy/pipeline/entity_linker.py)
- [spacy/tests/pipeline/test_entity_linker.py](spacy/tests/pipeline/test_entity_linker.py)
- [spacy/tests/serialize/test_serialize_kb.py](spacy/tests/serialize/test_serialize_kb.py)

</details>



## Purpose and Scope

This document covers the `EntityLinker` pipeline component, which links named entity mentions in text to unique identifiers in a knowledge base (KB). The `EntityLinker` component performs entity disambiguation by generating candidate entities for each mention and scoring them based on prior probabilities and contextual similarity.

For information about entity recognition (detecting entity spans), see [Named Entity Recognition & Rule-Based Matching](#3.3). For general pipeline component architecture, see [Language Pipeline](#2.1). For training workflows, see [Training Workflow](#4.3).

---

## System Architecture

The Entity Linking system consists of three main subsystems: the **KnowledgeBase** (stores entities and their mappings), the **EntityLinker** component (performs disambiguation), and the **Model Architecture** (computes contextual encodings).

### Entity Linking Data Flow
The following diagram maps the high-level logic to specific code entities within the `spacy.pipeline.entity_linker` and `spacy.kb` modules.

```mermaid
graph TB
    subgraph "Input Layer"
        Doc["Doc object"]
        Entities["doc.ents<br/>[spacy.tokens.Span]"]
    end
    
    subgraph "Knowledge Base"
        KB["InMemoryLookupKB<br/>[spacy.kb.kb_in_memory]"]
        Entities_KB["Entity Vectors<br/>entity_id → vector"]
        Aliases["Alias Mappings<br/>text → [Candidate]"]
        PriorProbs["Prior Probabilities<br/>Candidate.prior_prob"]
    end
    
    subgraph "EntityLinker Component"
        CandGen["get_candidates()<br/>get_candidates_batch()"]
        Model["NEL Model<br/>build_nel_encoder()"]
        Scorer["Scoring System<br/>prior + context similarity"]
        Threshold["threshold filter"]
    end
    
    subgraph "Output"
        KBIDs["token.ent_kb_id_"]
        NIL["EntityLinker.NIL"]
    end
    
    Doc --> Entities
    Entities --> CandGen
    KB --> CandGen
    Aliases --> CandGen
    CandGen --> Scorer
    Entities --> Model
    Model --> Scorer
    Entities_KB --> Scorer
    PriorProbs --> Scorer
    Scorer --> Threshold
    Threshold --> KBIDs
    Threshold --> NIL
```

**Sources:** [spacy/pipeline/entity_linker.py:51-132](), [spacy/ml/models/entity_linker.py:30-47](), [spacy/tests/pipeline/test_entity_linker.py:38-47]()

---

## Knowledge Base System

### KnowledgeBase Structure

The `KnowledgeBase` abstract class defines the interface for storing and retrieving entity information. The primary implementation is `InMemoryLookupKB`, which stores entities, aliases, and their relationships in memory.

| Component | Type | Purpose |
|-----------|------|---------|
| **Entities** | `entity_id → (freq, vector)` | Store unique entity identifiers with their frequency and vector representation [spacy/tests/serialize/test_serialize_kb.py:37-40]() |
| **Aliases** | `alias → [Candidate]` | Map surface forms (text mentions) to candidate entities with prior probabilities [spacy/tests/serialize/test_serialize_kb.py:42-49]() |
| **Vocab** | `Vocab` | Shared vocabulary for string interning [spacy/pipeline/entity_linker.py:61]() |
| **entity_vector_length** | `int` | Dimensionality of entity vectors (must match model output) [spacy/pipeline/entity_linker.py:69]() |

**Sources:** [spacy/pipeline/entity_linker.py:129](), [spacy/tests/serialize/test_serialize_kb.py:35-50]()

### Entity and Alias Management

Entities are added to the KB with three components: a unique identifier, frequency count, and vector representation:

```python
# From test examples
kb.add_entity(entity="Q53", freq=33, entity_vector=[0, 5, 3])
kb.add_alias(alias="guy", entities=["Q53", "Q007"], probabilities=[0.3, 0.3])
```

The KB validates that:
- Entity vectors match `entity_vector_length` [spacy/tests/serialize/test_serialize_kb.py:28-29]()
- Prior probabilities sum to ≤ 1.0 [spacy/tests/serialize/test_serialize_kb.py:42-48]()
- Alias strings are non-empty [spacy/tests/pipeline/test_entity_linker.py:68-69]()

**Sources:** [spacy/tests/serialize/test_serialize_kb.py:35-50](), [spacy/tests/pipeline/test_entity_linker.py:60-80]()

### Candidate Objects

The `Candidate` class represents a potential entity for a given mention:

| Attribute | Type | Description |
|-----------|------|-------------|
| `entity_` | `str` | Entity identifier (e.g., "Q2146908") |
| `entity` | `int` | Hashed entity ID |
| `alias_` | `str` | Surface form text |
| `prior_prob` | `float` | Prior probability $P(entity|alias)$ |
| `entity_freq` | `float` | Entity frequency in KB |
| `entity_vector` | `List[float]` | Entity encoding vector |

Candidates are retrieved using `get_candidates(kb, span)` or `get_candidates_batch(kb, spans)` functions.

**Sources:** [spacy/ml/models/entity_linker.py:120-127](), [spacy/tests/serialize/test_serialize_kb.py:68-83]()

---

## EntityLinker Component

### Component Configuration

The `EntityLinker` class inherits from `TrainablePipe` and is registered as a factory component. Key initialization parameters are defined in the `__init__` method.

```mermaid
graph LR
    subgraph "EntityLinker Config [spacy/pipeline/entity_linker.py:59-80]"
        VectorLen["entity_vector_length"]
        NSents["n_sents"]
        InclPrior["incl_prior"]
        InclContext["incl_context"]
        LabelsDiscard["labels_discard"]
        UseGold["use_gold_ents"]
        BatchSize["candidates_batch_size"]
        Threshold["threshold"]
    end
    
    VectorLen --> KB["KnowledgeBase"]
    NSents --> Model["NEL Model"]
    InclPrior --> Scoring["Scoring System"]
    InclContext --> Scoring
    LabelsDiscard --> Predict["predict()"]
    UseGold --> Training["Training Mode"]
    BatchSize --> Predict
    Threshold --> Predict
```

**Sources:** [spacy/pipeline/entity_linker.py:59-132]()

### Component Initialization

The `EntityLinker` requires initialization with a KB before use. Two initialization patterns:

| Pattern | Method | Use Case |
|---------|--------|----------|
| **Callable KB** | `set_kb(kb_loader)` | Dynamically creates KB from vocab at runtime [spacy/pipeline/entity_linker.py:168-175]() |
| **Direct KB** | `initialize(get_examples=...)` | Loads pre-built KB during initialization via `kb_loader` [spacy/pipeline/entity_linker.py:188-190]() |

The component validates that the knowledge base is not empty during initialization [spacy/pipeline/entity_linker.py:176-181]().

---

## Candidate Generation System

### Default Candidate Generation

The default candidate generation uses case-sensitive alias lookup through the `get_candidates` function:

```mermaid
graph TD
    Span["Span object"]
    Text["span.text"]
    KB["KnowledgeBase"]
    
    Span --> Text
    Text --> Lookup["kb.get_alias_candidates(text)"]
    KB --> Lookup
    Lookup --> Candidates["Iterable[Candidate]"]
```

**Sources:** [spacy/ml/models/entity_linker.py:120-127](), [spacy/tests/serialize/test_serialize_kb.py:68-70]()

---

## Prediction and Disambiguation

### Prediction Pipeline Flow

The `predict()` method processes documents in batches, generating KB IDs for each entity:

```mermaid
graph TD
    Start["predict(docs) [spacy/pipeline/entity_linker.py:340]"]
    
    Start --> IterDocs["Iterate documents"]
    IterDocs --> GetEnts["doc.ents"]
    
    GetEnts --> BatchEnts["Batch entities"]
    
    BatchEnts --> FilterLabels{"Label in<br/>labels_discard?"}
    FilterLabels -->|"Yes"| AssignNIL["Assign NIL"]
    FilterLabels -->|"No"| GenCands["get_candidates_batch()"]
    
    GenCands --> CheckCands{"Candidates<br/>exist?"}
    CheckCands -->|"No"| AssignNIL
    CheckCands -->|"Yes"| Score["Score Candidates"]
    
    Score --> PriorScore["prior_probs"]
    Score --> ContextScore{"incl_context?"}
    
    ContextScore -->|"Yes"| ComputeSim["Compute Context Similarity"]
    ContextScore -->|"No"| CombineScores
    
    ComputeSim --> ModelPredict["model.predict()"]
    ModelPredict --> CosineSim["CosineDistance()"]
    CosineSim --> CombineScores["Score Combination"]
    
    CombineScores --> CheckThreshold{"threshold filter"}
    CheckThreshold --> ArgMax["Select best candidate"]
    
    ArgMax --> Append["Set ent_kb_id_"]
```

**Sources:** [spacy/pipeline/entity_linker.py:340-460]()

### Context Encoding

When `incl_context=True`, the model computes contextual encodings for entity disambiguation:

1.  **Sentence Extraction**: `span_maker_forward` identifies the sentence(s) containing the entity [spacy/ml/models/entity_linker.py:56-85]().
2.  **Context Window**: Extracts `n_sents` sentences before and after the entity [spacy/ml/models/entity_linker.py:77-79]().
3.  **Model Prediction**: `build_nel_encoder` returns a vector representing the local context [spacy/ml/models/entity_linker.py:30-47]().
4.  **Similarity Calculation**: `CosineDistance` compares the context vector with candidate entity vectors [spacy/pipeline/entity_linker.py:128]().

**Sources:** [spacy/pipeline/entity_linker.py:128](), [spacy/ml/models/entity_linker.py:30-91]()

---

## Training Process

### Loss Computation

The `get_loss()` method computes the distance between predicted context encodings and target entity vectors:

1.  **Extract Targets**: Retrieves gold entity vectors from the KB for entities in `Example` objects [spacy/pipeline/entity_linker.py:314-318]().
2.  **Compute Distance**: Uses `CosineDistance.get_loss()` between model output and target vectors [spacy/pipeline/entity_linker.py:328-331]().
3.  **Gradient Calculation**: Returns the scalar loss and gradients for the backward pass [spacy/pipeline/entity_linker.py:337-338]().

**Sources:** [spacy/pipeline/entity_linker.py:300-338]()

### Update Flow

The `update()` method performs one training step:

1.  **Forward Pass**: Calls `model.begin_update` on the input documents [spacy/pipeline/entity_linker.py:284]().
2.  **Loss Calculation**: Calls `get_loss` with the resulting encodings [spacy/pipeline/entity_linker.py:287]().
3.  **Backward Pass**: Executes the callback to propagate gradients back through the model [spacy/pipeline/entity_linker.py:291]().
4.  **Optimization**: Updates model weights using the provided optimizer [spacy/pipeline/entity_linker.py:292]().

**Sources:** [spacy/pipeline/entity_linker.py:253-298]()

---

## Model Architecture

### NEL Encoder Structure

The default entity linking model (`build_nel_encoder`) combines token embeddings with span extraction:

```mermaid
graph TB
    Docs["List[Doc]"]
    
    Docs --> Tok2Vec["tok2vec model<br/>[spacy.ml.models.tok2vec]"]
    Docs --> SpanMaker["build_span_maker()<br/>[spacy.ml.models.entity_linker]"]
    
    Tok2Vec --> List2Ragged["list2ragged()"]
    List2Ragged --> ExtractSpans["extract_spans()"]
    SpanMaker --> ExtractSpans
    
    ExtractSpans --> ReduceMean["reduce_mean()"]
    ReduceMean --> Maxout["residual(Maxout)"]
    Maxout --> Linear["Linear output layer"]
    
    Linear --> Output["Context Encodings"]
```

**Sources:** [spacy/ml/models/entity_linker.py:30-47]()

---

## Serialization

### Knowledge Base Serialization

The KB serialization involves saving entity data, alias mappings, and string tables:

-   `to_disk(path)`: Writes KB contents and the vocabulary's `StringStore` to the specified directory [spacy/tests/serialize/test_serialize_kb.py:118-134]().
-   `from_disk(path)`: Loads KB contents and strings back into memory [spacy/tests/serialize/test_serialize_kb.py:136-152]().

**Sources:** [spacy/tests/serialize/test_serialize_kb.py:113-152](), [spacy/pipeline/entity_linker.py:483-567]()

### KB Loading Utilities

| Function | Purpose |
|----------|---------|
| `load_kb(kb_path)` | Returns a loader that reads a KB from disk [spacy/ml/models/entity_linker.py:93-101]() |
| `empty_kb(vector_length)` | Returns a loader that creates a new empty `InMemoryLookupKB` [spacy/ml/models/entity_linker.py:111-117]() |
| `empty_kb_for_config()` | Factory for config-based empty KB creation [spacy/ml/models/entity_linker.py:104-108]() |

**Sources:** [spacy/ml/models/entity_linker.py:93-118]()

---

# Page: Morphological Analysis & Tagging

# Morphological Analysis & Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/ml/featureextractor.py](spacy/ml/featureextractor.py)
- [spacy/ml/parser_model.pyx](spacy/ml/parser_model.pyx)
- [spacy/pipeline/_edit_tree_internals/__init__.py](spacy/pipeline/_edit_tree_internals/__init__.py)
- [spacy/pipeline/_edit_tree_internals/edit_trees.pxd](spacy/pipeline/_edit_tree_internals/edit_trees.pxd)
- [spacy/pipeline/_edit_tree_internals/edit_trees.pyx](spacy/pipeline/_edit_tree_internals/edit_trees.pyx)
- [spacy/pipeline/dep_parser.pyx](spacy/pipeline/dep_parser.pyx)
- [spacy/pipeline/edit_tree_lemmatizer.py](spacy/pipeline/edit_tree_lemmatizer.py)
- [spacy/pipeline/functions.py](spacy/pipeline/functions.py)
- [spacy/pipeline/morphologizer.pyx](spacy/pipeline/morphologizer.pyx)
- [spacy/pipeline/multitask.pyx](spacy/pipeline/multitask.pyx)
- [spacy/pipeline/ner.pyx](spacy/pipeline/ner.pyx)
- [spacy/pipeline/pipe.pyx](spacy/pipeline/pipe.pyx)
- [spacy/pipeline/sentencizer.pyx](spacy/pipeline/sentencizer.pyx)
- [spacy/pipeline/senter.pyx](spacy/pipeline/senter.pyx)
- [spacy/pipeline/tagger.pyx](spacy/pipeline/tagger.pyx)
- [spacy/pipeline/textcat.py](spacy/pipeline/textcat.py)
- [spacy/pipeline/tok2vec.py](spacy/pipeline/tok2vec.py)
- [spacy/pipeline/transition_parser.pxd](spacy/pipeline/transition_parser.pxd)
- [spacy/pipeline/transition_parser.pyx](spacy/pipeline/transition_parser.pyx)
- [spacy/tests/pipeline/test_edit_tree_lemmatizer.py](spacy/tests/pipeline/test_edit_tree_lemmatizer.py)
- [spacy/tests/pipeline/test_functions.py](spacy/tests/pipeline/test_functions.py)
- [spacy/tests/pipeline/test_morphologizer.py](spacy/tests/pipeline/test_morphologizer.py)
- [spacy/tests/pipeline/test_senter.py](spacy/tests/pipeline/test_senter.py)
- [spacy/tests/pipeline/test_tagger.py](spacy/tests/pipeline/test_tagger.py)
- [spacy/tests/pipeline/test_textcat.py](spacy/tests/pipeline/test_textcat.py)
- [spacy/tokens/graph.pyx](spacy/tokens/graph.pyx)

</details>



This page describes spaCy's part-of-speech tagging and morphological analysis systems. These components analyze tokens to determine their syntactic roles (POS tags) and grammatical properties (morphological features).

## Overview

spaCy provides two primary components for handling part-of-speech tagging and morphological analysis:

1.  **Tagger**: Assigns fine-grained part-of-speech tags (stored in `TokenC.tag`) to tokens. [spacy/pipeline/tagger.pyx:48-52]()
2.  **Morphologizer**: A combined component that assigns both coarse-grained POS tags (`TokenC.pos`) and morphological features (`TokenC.morph`). [spacy/pipeline/morphologizer.pyx:71-84]()
3.  **Morphology**: The underlying storage system that indexes `MorphAnalysisC` structures by hash to save memory on `Token` objects. [spacy/morphology.pyx:14-21]()

### Data Flow & Component Interaction

The tagging system typically relies on a `Tok2Vec` layer to produce context-aware embeddings before classification.

```mermaid
graph TD
    subgraph "Natural Language Space"
        text["'She reads books'"]
    end

    subgraph "Code Entity Space"
        doc["Doc Object"]
        tok2vec["Tok2Vec (Pipe)"]
        tagger["Tagger (TrainablePipe)"]
        morphologizer["Morphologizer (Tagger)"]
        morph_table["Morphology (Class)"]
        token_c["TokenC (Struct)"]
    end

    text --> doc
    doc --> tok2vec
    tok2vec -->|"doc.tensor"| tagger
    tok2vec -->|"doc.tensor"| morphologizer
    
    tagger -->|"sets doc.c[i].tag"| token_c
    morphologizer -->|"sets doc.c[i].pos"| token_c
    morphologizer -->|"sets doc.c[i].morph"| token_c
    
    token_c -->|"morph hash lookup"| morph_table
```

Sources: [spacy/pipeline/tagger.pyx:48-70](), [spacy/pipeline/morphologizer.pyx:71-113](), [spacy/pipeline/tok2vec.py:28-42](), [spacy/structs.pxd:36-58]()

## Tagger Component

The `Tagger` is a `TrainablePipe` that predicts a single discrete label for each token. [spacy/pipeline/tagger.pyx:48-52]()

### Implementation Details
- **Prediction**: The `predict` method applies the model to a batch of `Doc` objects, returning the index of the highest-scoring tag for each token. [spacy/pipeline/tagger.pyx:100-118]()
- **Annotation**: The `set_annotations` method maps the predicted IDs back to string labels via `self.labels` and interns them into the `Vocab.strings` to update `TokenC.tag`. [spacy/pipeline/tagger.pyx:129-149]()
- **Model Architecture**: By default, it uses `spacy.Tagger.v2`, which chains a `Tok2Vec` layer with a linear output layer and softmax activation. [spacy/pipeline/tagger.pyx:23-37]()
- **Label Smoothing**: Supports label smoothing to improve generalization during training by adjusting the target distribution. [spacy/pipeline/tagger.pyx:79-81]()

Sources: [spacy/pipeline/tagger.pyx:48-149](), [spacy/pipeline/tagger.pyx:23-37](), [spacy/pipeline/tagger.pyx:79-81]()

## Morphology System

The morphology system uses a central `Morphology` class to store unique combinations of morphological features. [spacy/morphology.pyx:14-21]()

### MorphAnalysisC Structure
The C-level representation of a morphological analysis is defined in `structs.pxd`:
```cython
cdef struct MorphAnalysisC:
    hash_t key        # The hash of the normalized UFEATS string
    int length        # Number of features
    attr_t* fields    # Array of field IDs (e.g., Case, Number)
    attr_t* features  # Array of feature IDs (e.g., Case=Nom)
```
Sources: [spacy/structs.pxd:60-65]()

### Storage Logic
1.  **Normalization**: Features are normalized into a sorted UD FEATS string (e.g., `Case=Nom|Number=Sing`). [spacy/morphology.pyx:77-96]()
2.  **Hashing**: The `Morphology.add` method calculates a hash for the normalized string. [spacy/morphology.pyx:38-75]()
3.  **Deduplication**: Unique `MorphAnalysisC` pointers are stored in a `PreshMap` (`self.tags`), keyed by their string hash. [spacy/morphology.pyx:142-148]()

```mermaid
sequenceDiagram
    participant T as Token
    participant M as Morphology Class
    participant S as StringStore
    
    T->>M: get(token.morph)
    M->>M: lookup hash in self.tags (PreshMap)
    M->>S: resolve tag.key to String
    S-->>M: "Gender=Masc|Number=Sing"
    M-->>T: return string
```

Sources: [spacy/morphology.pyx:14-31](), [spacy/morphology.pyx:149-154](), [spacy/morphology.pxd:11-18]()

## Morphologizer Component

The `Morphologizer` inherits from `Tagger` but handles complex labels that encapsulate both the coarse-grained POS and multiple morphological features. [spacy/pipeline/morphologizer.pyx:71-84]()

### Joint Prediction
Instead of predicting POS and Morphology separately, the Morphologizer predicts a single "super-label" (e.g., `POS=NOUN|Number=Plur`).
- **Label Splitting**: During `add_label` or `initialize`, the component splits these strings. The `POS` part is mapped to `Universal POS` IDs via `spacy.parts_of_speech.IDS`, while the remainder is added to the `Morphology` table. [spacy/pipeline/morphologizer.pyx:125-151]()
- **Annotation Logic**: In `set_annotations`, it updates both `doc.c[i].pos` and `doc.c[i].morph` simultaneously. [spacy/pipeline/morphologizer.pyx:225-264]()

### Configuration Options
| Option | Description |
| --- | --- |
| `overwrite` | If `True`, existing annotations on the `Doc` are replaced. Defaults to `True`. [spacy/pipeline/morphologizer.pyx:80]() |
| `extend` | If `True`, new morphological features are merged with existing ones rather than replacing them entirely. [spacy/pipeline/morphologizer.pyx:109]() |

Sources: [spacy/pipeline/morphologizer.pyx:89-113](), [spacy/pipeline/morphologizer.pyx:225-264](), [spacy/pipeline/morphologizer.pyx:16-16]()

## Integration with Tok2Vec

Both components typically consume tensors produced by a `Tok2Vec` pipe. spaCy uses a `Tok2VecListener` pattern to allow multiple components to share a single subnetwork. [spacy/pipeline/tok2vec.py:28-42]()

1.  The `Tok2Vec` component runs first and sets `doc.tensor`. [spacy/pipeline/tok2vec.py:123-133]()
2.  Downstream components like `Tagger` or `Morphologizer` use a `Tok2VecListener` to read this tensor. [spacy/pipeline/tok2vec.py:34-36]()
3.  During training, `Tok2Vec.update` coordinates backpropagation from all listening components to the shared weights. [spacy/pipeline/tok2vec.py:164-173]()

Sources: [spacy/pipeline/tok2vec.py:28-42](), [spacy/pipeline/tok2vec.py:123-133](), [spacy/pipeline/tok2vec.py:164-173]()

## Scoring & Evaluation

Evaluation is handled via the `Scorer` class. The `Morphologizer` provides a specific scorer that evaluates:
- **POS accuracy**: Coarse-grained tag correctness (`pos`).
- **Morph accuracy**: Exact match of the full morphological string (`morph`).
- **Per-feature accuracy**: Granular performance for individual features (e.g., just `Gender` or `Number`). [spacy/pipeline/morphologizer.pyx:52-64]()

The `Tagger` uses `tagger_score` which evaluates fine-grained tag accuracy. [spacy/pipeline/tagger.pyx:40-42]()

Sources: [spacy/pipeline/morphologizer.pyx:52-68](), [spacy/pipeline/tagger.pyx:40-46]()

---

# Page: Training & Configuration

# Training & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [licenses/3rd_party_licenses.txt](licenses/3rd_party_licenses.txt)
- [spacy/cli/debug_config.py](spacy/cli/debug_config.py)
- [spacy/cli/init_config.py](spacy/cli/init_config.py)
- [spacy/cli/init_pipeline.py](spacy/cli/init_pipeline.py)
- [spacy/cli/templates/quickstart_training.jinja](spacy/cli/templates/quickstart_training.jinja)
- [spacy/default_config.cfg](spacy/default_config.cfg)
- [spacy/matcher/dependencymatcher.pyi](spacy/matcher/dependencymatcher.pyi)
- [spacy/matcher/polyleven.c](spacy/matcher/polyleven.c)
- [spacy/pipeline/_edit_tree_internals/schemas.py](spacy/pipeline/_edit_tree_internals/schemas.py)
- [spacy/schemas.py](spacy/schemas.py)
- [spacy/tests/doc/test_array.py](spacy/tests/doc/test_array.py)
- [spacy/tests/doc/test_token_api.py](spacy/tests/doc/test_token_api.py)
- [spacy/tests/pipeline/test_initialize.py](spacy/tests/pipeline/test_initialize.py)
- [spacy/tests/pipeline/test_pipe_factories.py](spacy/tests/pipeline/test_pipe_factories.py)
- [spacy/tests/pipeline/test_tok2vec.py](spacy/tests/pipeline/test_tok2vec.py)
- [spacy/tests/serialize/test_serialize_config.py](spacy/tests/serialize/test_serialize_config.py)
- [spacy/tests/test_misc.py](spacy/tests/test_misc.py)
- [spacy/tests/training/test_augmenters.py](spacy/tests/training/test_augmenters.py)
- [spacy/tests/training/test_new_example.py](spacy/tests/training/test_new_example.py)
- [spacy/tests/training/test_training.py](spacy/tests/training/test_training.py)
- [spacy/tests/util.py](spacy/tests/util.py)
- [spacy/tokens/doc.pyi](spacy/tokens/doc.pyi)
- [spacy/training/alignment.py](spacy/training/alignment.py)
- [spacy/training/alignment_array.pxd](spacy/training/alignment_array.pxd)
- [spacy/training/alignment_array.pyx](spacy/training/alignment_array.pyx)
- [spacy/training/augment.py](spacy/training/augment.py)
- [spacy/training/corpus.py](spacy/training/corpus.py)
- [spacy/training/example.pyi](spacy/training/example.pyi)
- [spacy/training/example.pyx](spacy/training/example.pyx)
- [spacy/training/initialize.py](spacy/training/initialize.py)
- [spacy/training/iob_utils.py](spacy/training/iob_utils.py)
- [spacy/training/loggers.py](spacy/training/loggers.py)
- [spacy/training/loop.py](spacy/training/loop.py)

</details>



## Purpose and Scope

This document covers spaCy's training and configuration systems, including configuration file generation, the training workflow, evaluation, and debugging tools. It explains how to prepare pipelines for training, execute training runs, and evaluate model performance.

For information about individual pipeline components (tagger, parser, NER, etc.), see [Pipeline Components](#3). For the build and packaging systems used after training, see [Build & Distribution](#5). For runtime pipeline execution and management, see [Language Pipeline](#2.1).

## Configuration System Overview

spaCy uses a declarative configuration system based on `.cfg` files (parsed as Thinc `Config` objects) that define all training parameters, pipeline architecture, and hyperparameters. The configuration system integrates with a registry mechanism that allows referencing registered functions and architectures.

### Configuration File Structure

A training configuration consists of several top-level sections:

| Section | Purpose |
|---------|---------|
| `[paths]` | File paths for training/dev data, vectors, and pretrained weights |
| `[system]` | System settings like random seed and GPU allocator |
| `[nlp]` | Language, pipeline components, and tokenizer configuration |
| `[components]` | Component-specific settings and model architectures |
| `[training]` | Training hyperparameters, optimizer, batcher, and callbacks |
| `[initialize]` | Initialization settings for vocab, vectors, and components |
| `[corpora]` | Data readers for training and development corpora |
| `[pretraining]` | Optional pretraining configuration |

**Diagram: Configuration Structure and Relationships**

```mermaid
graph TB
    subgraph "Configuration Sections"
        Paths["[paths]<br/>train, dev, vectors"]
        System["[system]<br/>seed, gpu_allocator"]
        NLP["[nlp]<br/>lang, pipeline"]
        Components["[components]<br/>Component configs"]
        Training["[training]<br/>Hyperparameters"]
        Initialize["[initialize]<br/>Initialization"]
        Corpora["[corpora]<br/>Data readers"]
    end
    
    subgraph "File System"
        ConfigFile["config.cfg"]
        DefaultConfig["default_config.cfg"]
        Template["quickstart_training.jinja"]
    end
    
    subgraph "Schema Validation"
        ConfigSchema["ConfigSchema"]
        ConfigSchemaTraining["ConfigSchemaTraining"]
        ConfigSchemaPretrain["ConfigSchemaPretrain"]
    end
    
    Template -->|"renders"| ConfigFile
    DefaultConfig -->|"base settings"| ConfigFile
    ConfigFile -->|"interpolates"| Paths
    ConfigFile --> System
    ConfigFile --> NLP
    ConfigFile --> Components
    ConfigFile --> Training
    ConfigFile --> Initialize
    ConfigFile --> Corpora
    
    Training -.->|validates against| ConfigSchemaTraining
    ConfigFile -.->|validates against| ConfigSchema
    
    Paths -->|"${paths.train}"| Corpora
    System -->|"${system.seed}"| Training
    Components -->|interpolation| Training
```

Sources: [spacy/cli/templates/quickstart_training.jinja:7-14](), [spacy/default_config.cfg:1-140](), [spacy/schemas.py:378-474](), [spacy/training/initialize.py:53-53]()

### Configuration Generation Workflow

**Diagram: Configuration Generation and Initialization Flow**

```mermaid
graph LR
    subgraph "Generation Phase"
        User["User Requirements<br/>lang, components,<br/>optimize, hardware"]
        Quickstart["quickstart_training.jinja"]
        BaseConfig["base.cfg"]
    end
    
    subgraph "Fill Phase"
        FillCmd["spacy init fill-config"]
        LoadModel["load_model_from_config()<br/>auto_fill=True"]
        Registry["util.registry"]
        CompleteConfig["config.cfg"]
    end
    
    subgraph "Initialization"
        InitNLP["init_nlp()"]
        FixSeed["fix_random_seed()"]
        InitComp["nlp.initialize()"]
    end
    
    User --> Quickstart
    Quickstart -->|renders| BaseConfig
    
    BaseConfig --> FillCmd
    FillCmd --> LoadModel
    LoadModel --> Registry
    Registry -->|"resolves @architectures,<br/>@factories, etc."| CompleteConfig
    
    CompleteConfig --> InitNLP
    InitNLP --> FixSeed
    InitNLP --> InitComp
```

Sources: [spacy/cli/templates/quickstart_training.jinja:1-36](), [spacy/training/initialize.py:35-53](), [spacy/cli/init_config.py:159-201](), [spacy/cli/init_pipeline.py:141-141]()

The `quickstart_training.jinja` template generates a starter configuration by rendering parameters like `lang`, `components`, and `optimize`. The template system automatically selects appropriate architectures:
- **efficiency**: Uses CPU-optimized architectures like `spacy.HashEmbedCNN.v1` [spacy/cli/templates/quickstart_training.jinja:10-14]().
- **accuracy**: Prefers transformer-based architectures (e.g., `spacy-transformers.TransformerModel.v3`) when GPU hardware is available [spacy/cli/templates/quickstart_training.jinja:42-49]().

The `init_nlp` function resolves the configuration using `registry.resolve` and validates it against `ConfigSchemaTraining` before initializing the pipeline [spacy/training/initialize.py:53-53]().

### Registry System Integration

The configuration system integrates with spaCy's registry through special `@` keys that reference registered functions. These are used extensively in components and training logic:

| Registry | Purpose | Example |
|----------|---------|---------|
| `@architectures` | Neural network architectures | `spacy.Tagger.v2`, `spacy.TransitionBasedParser.v2` |
| `@readers` | Data corpus readers | `spacy.Corpus.v1`, `spacy.JsonlCorpus.v1` |
| `@batchers` | Batching strategies | `spacy.batch_by_words.v1` |
| `@optimizers` | Optimization algorithms | `Adam.v1` |
| `@loggers` | Training loggers | `spacy.ConsoleLogger.v1` |

Sources: [spacy/cli/templates/quickstart_training.jinja:61-61](), [spacy/training/corpus.py:22-22](), [spacy/default_config.cfg:103-114](), [spacy/training/initialize.py:25-25]()

## Training Workflow

### Training Command Execution

**Diagram: Training Command Flow (CLI → loop.train → loop.train_while_improving)**

```mermaid
graph TD
    CLI["spacy train config.cfg"]
    InitNLP["init_nlp(config)"]
    TrainLoop["loop.train()"]
    
    subgraph "Training Iteration"
        BatchGen["create_train_batches()"]
        UpdateLoop["train_while_improving()"]
        Update["nlp.update()"]
        Eval["create_evaluation_callback()"]
    end
    
    subgraph "Persistence"
        SaveBest["save_checkpoint(is_best=True)"]
        ToDisk["nlp.to_disk()"]
    end
    
    CLI --> InitNLP
    InitNLP --> TrainLoop
    TrainLoop --> BatchGen
    BatchGen --> UpdateLoop
    UpdateLoop --> Update
    UpdateLoop --> Eval
    Eval -->|if improvement| SaveBest
    SaveBest --> ToDisk
```

Sources: [spacy/cli/init_pipeline.py:105-143](), [spacy/training/initialize.py:35-110](), [spacy/training/loop.py:35-181]()

The training process follows these steps:

1. **Initialization** (`init_nlp`): Loads the config, sets random seeds via `fix_random_seed`, and sets the GPU allocator if required [spacy/training/initialize.py:35-46]().
2. **Data Preparation**: Resolves the `train_corpus` and `dev_corpus` readers from the config [spacy/training/initialize.py:67-67]().
3. **Training Loop** (`train`): Orchestrates the optimization steps using `train_while_improving`. It manages "frozen" components that should not be updated and "annotating" components that provide features during training [spacy/training/initialize.py:70-72]().
4. **Checkpointing**: The training loop manages saving the best performing model to `model-best` and the final state to `model-last`.

### Config Overrides

Config values can be overridden via command-line arguments using dot notation. The `spacy train` command (and related `init` commands) allow passing these overrides which are handled during config loading [spacy/cli/init_pipeline.py:135-139]().

### Training Loop Structure

The core training loop iterates over batches generated by the `batcher` (e.g., `minibatch_by_words`) [spacy/tests/test_misc.py:29-29](). Key elements include:

| Component | Purpose | Config Key |
|-----------|---------|------------|
| `optimizer` | Updates model weights (e.g., Adam) | `[training.optimizer]` |
| `patience` | Steps to continue without improvement | `[training.patience]` |
| `max_epochs` | Number of passes over data (0 = unlimited) | `[training.max_epochs]` |
| `eval_frequency` | Steps between evaluations | `[training.eval_frequency]` |

Sources: [spacy/default_config.cfg:76-83](), [spacy/training/initialize.py:68-70]()

## CLI Commands

### Core Training Commands

spaCy provides a suite of CLI commands for the training lifecycle:

- **`spacy train`**: The primary command to train a pipeline from a config file.
- **`spacy init config`**: Generates a starter config file based on requirements [spacy/cli/init_config.py:50-91]().
- **`spacy init fill-config`**: Fills a partial config with default values from the registry [spacy/cli/init_config.py:119-156]().
- **`spacy init nlp`**: Initializes a pipeline from a config and saves it to disk [spacy/cli/init_pipeline.py:110-143]().

### Data Management

Data must be converted to spaCy's binary `.spacy` format using the `DocBin` class for efficient training [spacy/training/corpus.py:10-19]().
- **`Corpus`**: The standard reader for `.spacy` files [spacy/training/corpus.py:109-147]().
- **`Example`**: The core data structure for training, pairing a `predicted` Doc with a `reference` Doc [spacy/training/example.pyx:78-86]().

## Evaluation and Metrics

### Scoring System

Evaluation is performed using callbacks defined in `[training.logger]`. The standard `ConsoleLogger` prints progress to stdout [spacy/default_config.cfg:99-100]().
Metrics are calculated by comparing the `predicted` and `reference` documents within an `Example` [spacy/training/example.pyx:166-188]().

### Score Weights

The `[training.score_weights]` config determines how individual component scores are aggregated to find the "best" model checkpoint [spacy/default_config.cfg:85-85]().

## Serialization and Model Loading

### Model Serialization

Trained pipelines are saved to disk using `nlp.to_disk(output_path)`. This includes:
- `config.cfg`: The full configuration including resolved defaults.
- `meta.json`: Model metadata.
- Component-specific binary data (e.g., weights).

Sources: [spacy/cli/init_pipeline.py:142-142](), [spacy/tests/pipeline/test_pipe_factories.py:40-41]()

### Model Loading

Models are loaded via `spacy.load()` or `util.load_model_from_config()`. Overrides can be provided during loading to change settings like `batch_size` or custom attributes without retraining [spacy/tests/pipeline/test_pipe_factories.py:42-44](), [spacy/tests/serialize/test_serialize_config.py:209-211]().

For details on specific commands, see [Command Line Interface](#4.1).
For configuration details, see [Configuration System](#4.2).
For the complete training loop, see [Training Workflow](#4.3).
For saving and loading models, see [Serialization & Model Loading](#4.4).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__main__.py](spacy/__main__.py)
- [spacy/cli/__init__.py](spacy/cli/__init__.py)
- [spacy/cli/_util.py](spacy/cli/_util.py)
- [spacy/cli/convert.py](spacy/cli/convert.py)
- [spacy/cli/debug_data.py](spacy/cli/debug_data.py)
- [spacy/cli/debug_model.py](spacy/cli/debug_model.py)
- [spacy/cli/download.py](spacy/cli/download.py)
- [spacy/cli/evaluate.py](spacy/cli/evaluate.py)
- [spacy/cli/find_function.py](spacy/cli/find_function.py)
- [spacy/cli/info.py](spacy/cli/info.py)
- [spacy/cli/package.py](spacy/cli/package.py)
- [spacy/cli/pretrain.py](spacy/cli/pretrain.py)
- [spacy/cli/profile.py](spacy/cli/profile.py)
- [spacy/cli/project/__init__.py](spacy/cli/project/__init__.py)
- [spacy/cli/project/assets.py](spacy/cli/project/assets.py)
- [spacy/cli/project/clone.py](spacy/cli/project/clone.py)
- [spacy/cli/project/document.py](spacy/cli/project/document.py)
- [spacy/cli/project/dvc.py](spacy/cli/project/dvc.py)
- [spacy/cli/project/pull.py](spacy/cli/project/pull.py)
- [spacy/cli/project/push.py](spacy/cli/project/push.py)
- [spacy/cli/project/remote_storage.py](spacy/cli/project/remote_storage.py)
- [spacy/cli/project/run.py](spacy/cli/project/run.py)
- [spacy/cli/validate.py](spacy/cli/validate.py)
- [spacy/displacy/__init__.py](spacy/displacy/__init__.py)
- [spacy/displacy/render.py](spacy/displacy/render.py)
- [spacy/displacy/templates.py](spacy/displacy/templates.py)
- [spacy/tests/test_cli.py](spacy/tests/test_cli.py)
- [spacy/tests/test_cli_app.py](spacy/tests/test_cli_app.py)
- [spacy/tests/test_displacy.py](spacy/tests/test_displacy.py)
- [website/docs/api/cli.mdx](website/docs/api/cli.mdx)
- [website/docs/api/language.mdx](website/docs/api/language.mdx)
- [website/docs/api/top-level.mdx](website/docs/api/top-level.mdx)
- [website/docs/usage/memory-management.mdx](website/docs/usage/memory-management.mdx)
- [website/docs/usage/visualizers.mdx](website/docs/usage/visualizers.mdx)

</details>



This page documents spaCy's command line interface (CLI), a comprehensive set of tools for working with spaCy models and pipelines. The CLI enables users to train models, evaluate performance, package trained pipelines, convert data formats, and manage spaCy projects.

## CLI Architecture Overview

The spaCy CLI is implemented using the [Typer](https://typer.tiangolo.com/) library. The main entry point is `spacy/__main__.py`, which calls `setup_cli()` to initialize the command registry [spacy/__main__.py:1-4](). The CLI is organized into a main application and several sub-command groups (e.g., `debug`, `init`, `benchmark`, `project`) defined in `spacy/cli/_util.py` [spacy/cli/_util.py:62-70]().

### Natural Language to Code Entity Mapping: CLI Entry

The following diagram maps user-facing CLI commands to their internal Python function implementations and file locations.

```mermaid
flowchart LR
    subgraph "CLI Command Space"
        cmd_train["spacy train"]
        cmd_eval["spacy evaluate"]
        cmd_conv["spacy convert"]
        cmd_pkg["spacy package"]
        cmd_debug["spacy debug data"]
        cmd_init["spacy init config"]
        cmd_dl["spacy download"]
    end

    subgraph "Code Entity Space"
        func_train["train_cli()<br>spacy/cli/train.py"]
        func_eval["evaluate_cli()<br>spacy/cli/evaluate.py"]
        func_conv["convert_cli()<br>spacy/cli/convert.py"]
        func_pkg["package_cli()<br>spacy/cli/package.py"]
        func_debug["debug_data_cli()<br>spacy/cli/debug_data.py"]
        func_init["init_config_cli()<br>spacy/cli/init_config.py"]
        func_dl["download_cli()<br>spacy/cli/download.py"]
    end

    cmd_train --> func_train
    cmd_eval --> func_eval
    cmd_conv --> func_conv
    cmd_pkg --> func_pkg
    cmd_debug --> func_debug
    cmd_init --> func_init
    cmd_dl --> func_dl
```
Sources: [spacy/cli/evaluate.py:15-19](), [spacy/cli/convert.py:47-48](), [spacy/cli/package.py:21-22](), [spacy/cli/debug_data.py:63-71](), [spacy/cli/download.py:24-28]()

## Core Training Commands

### Train (`spacy train`)
The `train` command is the primary interface for pipeline optimization. It reads a `config.cfg` file, initializes the NLP object, and enters the training loop.

- **Config Overrides**: Supports overriding any config setting via `--section.key value` syntax, parsed by `parse_config_overrides` [spacy/cli/_util.py:81-100]().
- **Custom Code**: The `--code` argument allows importing Python files to register custom architectures or lifecycle hooks before training begins [spacy/cli/_util.py:186-200]().

### Pretrain (`spacy pretrain`)
Used to initialize `tok2vec` weights using an approximate language-modelling objective. It saves weights to `.bin` files after each epoch [spacy/cli/pretrain.py:56-76]().

- **Objectives**: Supports vector-based and character-based objectives [spacy/cli/pretrain.py:58-60]().
- **Resume**: Allows resuming from existing weights via `--resume-path` and `--epoch-resume` [spacy/cli/pretrain.py:38-49]().

Sources: [spacy/cli/pretrain.py:21-107](), [spacy/cli/_util.py:81-200]()

## Data and Evaluation

### Evaluate (`spacy evaluate`)
Computes accuracy metrics for a trained model against a `DocBin` dataset [spacy/cli/evaluate.py:87-112]().

- **Visualization**: Can generate HTML renderings of parses using `displacy` if `--displacy-path` is provided [spacy/cli/evaluate.py:160-176]().
- **Scoring**: Supports per-component scores and detailed PRF (Precision, Recall, F-score) breakdowns for entities (`ents_per_type`) and morphological features (`morph_per_feat`) [spacy/cli/evaluate.py:184-205]().

### Convert (`spacy convert`)
Converts third-party formats (CoNLL-U, IOB, NER, JSON) into spaCy's internal binary format (`.spacy`) [spacy/cli/convert.py:26-33]().

- **Converters**: Implementation logic resides in `spacy.training.converters`, such as `conllu_to_docs` or `iob_to_docs` [spacy/cli/convert.py:13-18]().
- **Auto-detection**: The CLI can attempt to guess the input format based on file extensions or content samples via `_get_converter` and `autodetect_ner_format` [spacy/cli/convert.py:109-217]().

Sources: [spacy/cli/evaluate.py:15-181](), [spacy/cli/convert.py:47-126]()

## Debugging and Validation

### Debug Data (`spacy debug data`)
Performs sanity checks on training/dev corpora. It identifies common issues like:
- **Label Consistency**: Low-frequency labels (below `NEW_LABEL_THRESHOLD`) or labels present in dev but not train [spacy/cli/debug_data.py:48-52](), [spacy/cli/debug_data.py:189-200]().
- **Overlap**: Examples existing in both training and evaluation sets [spacy/cli/debug_data.py:183-187]().
- **Initialization**: Validates if the pipeline can be initialized with the provided data using `nlp.initialize` [spacy/cli/debug_data.py:153-154]().

### Debug Config (`spacy debug config`)
Validates the `config.cfg` against the expected schema and resolves registered functions to ensure the pipeline can be instantiated [spacy/cli/__init__.py:13]().

Sources: [spacy/cli/debug_data.py:123-202](), [spacy/cli/_util.py:143-181]()

## Packaging and Distribution

### Package (`spacy package`)
Generates an installable Python package (sdist or wheel) from a trained model directory [spacy/cli/package.py:76-90]().

- **Metadata**: Merges information from `meta.json` and the pipeline config via `get_meta` [spacy/cli/package.py:155-159]().
- **Build Formats**: Supports `sdist` and `wheel` builds using the `build` package [spacy/cli/package.py:91-106]().
- **Code Inclusion**: Allows bundling custom code modules via `--code` which are imported in the package `__init__.py` [spacy/cli/package.py:85-87]().

### Download (`spacy download`)
A wrapper around `pip install` that resolves model shortcuts (e.g., `en_core_web_sm`) to full package names and versions compatible with the current spaCy installation [spacy/cli/download.py:57-105]().

- **Compatibility**: Fetches compatibility tables from `about.__compatibility__` [spacy/cli/download.py:136-155]().
- **Installer**: Defaults to `pip` but can fall back to `uv` if available [spacy/cli/download.py:192-197]().

Sources: [spacy/cli/package.py:21-122](), [spacy/cli/download.py:24-105]()

## Internal Data Flow

The following diagram illustrates how the CLI processes a configuration file and overrides to produce a running system.

```mermaid
flowchart TD
    subgraph "Input Processing"
        config_file["config.cfg"]
        cli_args["CLI --overrides"]
        env_vars["SPACY_CONFIG_OVERRIDES"]
    end

    subgraph "Core Logic: spacy/cli/_util.py"
        parse_func["parse_config_overrides()"]
        valid_func["show_validation_error()"]
        import_func["import_code()"]
    end

    subgraph "Execution"
        util_load["util.load_config()"]
        init_nlp["util.load_model_from_config()"]
        train_loop["spacy.training.loop.train()"]
    end

    cli_args --> parse_func
    env_vars --> parse_func
    parse_func --> util_load
    config_file --> util_load
    util_load --> valid_func
    valid_func --> import_func
    import_func --> init_nlp
    init_nlp --> train_loop
```
Sources: [spacy/cli/_util.py:81-100](), [spacy/cli/_util.py:143-200](), [spacy/cli/pretrain.py:83-90]()

## Configuration System Integration

The CLI is heavily integrated with the `Thinc` configuration system.

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Overrides** | `_parse_overrides` | Converts CLI strings like `--nlp.batch_size 1000` into nested dictionaries using `srsly.json_loads` [spacy/cli/_util.py:103-139](). |
| **Validation** | `show_validation_error` | A context manager that catches `ConfigValidationError` and prints human-readable hints [spacy/cli/_util.py:143-181](). |
| **Code Import** | `import_code` | Dynamically imports Python modules to populate the `registry` before config resolution [spacy/cli/_util.py:186-200](). |
| **GPU Setup** | `setup_gpu` | Calls `thinc.api.require_gpu` based on the `--gpu-id` flag [spacy/cli/_util.py:264-277](). |
| **Project Integration** | `project_cli` | Wraps `weasel` for project management tasks like `run`, `pull`, and `push` [spacy/cli/_util.py:24-67](). |

Sources: [spacy/cli/_util.py:103-277](), [spacy/cli/evaluate.py:100-101]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/init_config.py](spacy/cli/init_config.py)
- [spacy/cli/templates/quickstart_training.jinja](spacy/cli/templates/quickstart_training.jinja)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/default_config.cfg](spacy/default_config.cfg)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/pipeline/_edit_tree_internals/schemas.py](spacy/pipeline/_edit_tree_internals/schemas.py)
- [spacy/schemas.py](spacy/schemas.py)
- [spacy/tests/pipeline/test_initialize.py](spacy/tests/pipeline/test_initialize.py)
- [spacy/tests/pipeline/test_pipe_factories.py](spacy/tests/pipeline/test_pipe_factories.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_config.py](spacy/tests/serialize/test_serialize_config.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/test_misc.py](spacy/tests/test_misc.py)
- [spacy/util.py](spacy/util.py)

</details>



The spaCy Configuration System is a robust framework for defining, managing, and validating machine learning pipeline configurations through structured `.cfg` files. It leverages the `thinc.config` engine to allow users to declaratively specify architectures, components, training hyperparameters, and data resources. This system serves as the primary interface for the spaCy CLI and ensures that experiments are reproducible by capturing every setting required to recreate a pipeline.

## Core Concepts

The system is built on several functional pillars that bridge the gap between static configuration and live Python objects.

1.  **Registry System**: A mechanism (using `catalogue`) to reference Python functions or classes by string names in the config. [spacy/util.py:181-209]()
2.  **Variable Interpolation**: A syntax for referencing values across different sections to prevent duplication, typically using `${section.key}`. [spacy/util.py:645-660]()
3.  **Auto-fill & Defaults**: A process that expands a "base" config into a "full" config by pulling default values from registered functions. [spacy/cli/init_config.py:159-202]()
4.  **Schema Validation**: Strict type and structure checking using `pydantic` models to catch errors before execution. [spacy/schemas.py:54-70]()

### Architecture Overview

The following diagram illustrates how the Configuration System transforms a static file into a functional `Language` object.

**Config Resolution Flow**
```mermaid
graph TD
    subgraph "InputLayer"
        [CFG] "config.cfg (INI/TOML)"
        [BaseCFG] "base_config.cfg (Partial)"
    end

    subgraph "ProcessingLayer"
        [Load] "spacy.util.load_config()"
        [Fill] "spacy.cli.init_config.fill_config()"
        [Interp] "thinc.api.Config.interpolate()"
        [Resolve] "thinc.config.Config.resolve()"
    end

    subgraph "RegistryLayer"
        [Reg] "spacy.util.registry"
        [Fact] "@Language.factory"
        [Arch] "@spacy.util.registry.architectures"
    end

    subgraph "ExecutionLayer"
        [NLP] "spacy.language.Language"
        [Pipe] "Pipeline Components"
    end

    [BaseCFG] --> [Fill]
    [Fill] --> [CFG]
    [CFG] --> [Load]
    [Load] --> [Interp]
    [Interp] --> [Resolve]
    [Resolve] -- "Lookup" --> [Reg]
    [Reg] -- "Instantiate" --> [NLP]
    [NLP] -- "Init" --> [Pipe]
```
Sources: [spacy/util.py:645-660](), [spacy/cli/init_config.py:159-202](), [spacy/language.py:194-205]()

## Configuration Structure

A spaCy config is divided into top-level sections. The `CONFIG_SECTION_ORDER` defines the standard sequence for these blocks. [spacy/util.py:89-89]()

| Section | Key Functions/Classes | Purpose |
| :--- | :--- | :--- |
| `[paths]` | N/A | Defines reusable strings for data locations. [spacy/cli/templates/quickstart_training.jinja:7-14]() |
| `[system]` | N/A | Global settings like `gpu_allocator`. [spacy/cli/templates/quickstart_training.jinja:16-21]() |
| `[nlp]` | `Language` | Pipeline order, language code, and batch size. [spacy/language.py:194-205]() |
| `[components]` | `@Language.factory` | Detailed settings and architectures for every pipe. [spacy/language.py:153-154]() |
| `[corpora]` | `Reader` | Readers for training and evaluation data. [spacy/schemas.py:49-49]() |
| `[training]` | `Optimizer`, `Batcher` | Hyperparameters, frozen components, and scorers. [spacy/schemas.py:48-50]() |
| `[initialize]` | `init_nlp` | Resources needed at setup (lookups, vectors). [spacy/training/initialize.py:10-11]() |

Sources: [spacy/util.py:89-89](), [spacy/cli/templates/quickstart_training.jinja:7-250](), [spacy/schemas.py:48-50](), [spacy/language.py:194-205]()

## The Registry System

The registry is the heart of the configuration system. It allows the config to point to code using the `@` prefix. `spacy.util.registry` extends `thinc.registry` to include NLP-specific catalogs like `languages`, `architectures`, and `factories`. [spacy/util.py:181-209]()

### Component Factories
When a component is added, spaCy looks up the factory in `registry.factories`.
- `@Language.component`: Used for simple, function-based components that don't require complex configuration. [spacy/tests/pipeline/test_pipe_factories.py:50-52]()
- `@Language.factory`: Used for classes or functions that require access to the `nlp` object and support configuration via `default_config`. [spacy/tests/pipeline/test_pipe_factories.py:210-218]()

Sources: [spacy/util.py:181-209](), [spacy/tests/pipeline/test_pipe_factories.py:50-218]()

## Variable Interpolation

To avoid repeating values, spaCy supports interpolation using `${section.key}` syntax. This is handled by Thinc's `Config` class, which is imported into the spaCy namespace. [spacy/__init__.py:11-11]()

```ini
[nlp]
lang = "en"

[initialize.lookups]
@misc = "spacy.LookupsDataLoader.v1"
lang = ${nlp.lang}
```
Sources: [spacy/errors.py:112-114](), [spacy/language.py:94-94]()

## Validation and Auto-fill

spaCy uses `pydantic` to ensure that the values provided in the config match the expected types in the code.

### Validation Logic
The `get_arg_model` function generates a pydantic model dynamically by inspecting function signatures. [spacy/schemas.py:81-124]() This is used by `validate_init_settings` to check `[initialize]` blocks against their corresponding `initialize` methods. [spacy/schemas.py:127-156]()

**Validation Data Flow**
```mermaid
graph LR
    subgraph "CodeSpace"
        [Func] "Python Function\n(e.g. spacy.pipeline.Tagger)"
        [Sig] "inspect.signature(Func)"
    end

    subgraph "SchemaSpace"
        [Model] "spacy.schemas.get_arg_model()"
        [Check] "pydantic.BaseModel.model_validate()"
    end

    subgraph "ConfigSpace"
        [UserVal] "User Config Value"
    end

    [Func] --> [Sig]
    [Sig] --> [Model]
    [UserVal] --> [Check]
    [Model] --> [Check]
    [Check] -- "Failure" --> [Error] "thinc.api.ConfigValidationError"
```
Sources: [spacy/schemas.py:81-124](), [spacy/schemas.py:127-156](), [spacy/errors.py:153-155]()

### Auto-fill Mechanism
The `fill_config` function in `spacy/cli/init_config.py` allows users to provide a partial config and automatically populate it with defaults from registered functions.
1. It loads the base config using `util.load_config`. [spacy/cli/init_config.py:171-171]()
2. It calls `util.load_model_from_config` with `auto_fill=True`, which resolves the registry functions and extracts their default parameters. [spacy/cli/init_config.py:172-172]()
3. It merges these defaults back into the configuration object. [spacy/cli/init_config.py:176-180]()

Sources: [spacy/cli/init_config.py:159-202](), [spacy/util.py:645-660]()

## Config Overrides

The CLI supports overriding config values at runtime using the `--section.key value` syntax. This is processed by `parse_config_overrides`. [spacy/cli/_util.py:108-127]()

- **Environment Variables**: Overrides can be read from `SPACY_CONFIG_OVERRIDES`. [spacy/util.py:178-178]()
- **CLI Arguments**: The `train` command uses `parse_config_overrides(ctx.args)` to apply runtime changes before initialization. [spacy/cli/train.py:71-73]()

Sources: [spacy/cli/train.py:71-73](), [spacy/cli/_util.py:108-127](), [spacy/util.py:177-178]()

## Implementation Details

### Key Classes
- `thinc.api.Config`: The primary container for configuration data, supporting `merge`, `to_str`, and `interpolate`. [spacy/language.py:36-36](), [spacy/cli/init_config.py:184-186]()
- `spacy.schemas.ConfigSchema`: The top-level Pydantic schema for validating the entire configuration structure. [spacy/schemas.py:25-31]()

### Key Functions
- `spacy.util.load_config`: Loads a `.cfg` file, applies overrides, and handles interpolation. [spacy/util.py:645-660]()
- `spacy.language.Language.from_config`: Creates a `Language` instance and its pipeline from a `Config` object. [spacy/language.py:194-205]()
- `spacy.cli._util.show_validation_error`: A context manager that catches `ConfigValidationError` and prints a human-readable summary. [spacy/cli/_util.py:142-184]()

Sources: [spacy/language.py:36-36](), [spacy/util.py:645-660](), [spacy/schemas.py:25-31](), [spacy/cli/_util.py:142-184]()

---

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [licenses/3rd_party_licenses.txt](licenses/3rd_party_licenses.txt)
- [spacy/cli/debug_config.py](spacy/cli/debug_config.py)
- [spacy/cli/init_pipeline.py](spacy/cli/init_pipeline.py)
- [spacy/default_config_pretraining.cfg](spacy/default_config_pretraining.cfg)
- [spacy/matcher/dependencymatcher.pyi](spacy/matcher/dependencymatcher.pyi)
- [spacy/matcher/polyleven.c](spacy/matcher/polyleven.c)
- [spacy/scorer.py](spacy/scorer.py)
- [spacy/tests/doc/test_array.py](spacy/tests/doc/test_array.py)
- [spacy/tests/doc/test_token_api.py](spacy/tests/doc/test_token_api.py)
- [spacy/tests/pipeline/test_tok2vec.py](spacy/tests/pipeline/test_tok2vec.py)
- [spacy/tests/test_scorer.py](spacy/tests/test_scorer.py)
- [spacy/tests/training/test_augmenters.py](spacy/tests/training/test_augmenters.py)
- [spacy/tests/training/test_corpus.py](spacy/tests/training/test_corpus.py)
- [spacy/tests/training/test_new_example.py](spacy/tests/training/test_new_example.py)
- [spacy/tests/training/test_readers.py](spacy/tests/training/test_readers.py)
- [spacy/tests/training/test_rehearse.py](spacy/tests/training/test_rehearse.py)
- [spacy/tests/training/test_training.py](spacy/tests/training/test_training.py)
- [spacy/tests/util.py](spacy/tests/util.py)
- [spacy/tokens/doc.pyi](spacy/tokens/doc.pyi)
- [spacy/training/__init__.py](spacy/training/__init__.py)
- [spacy/training/alignment.py](spacy/training/alignment.py)
- [spacy/training/alignment_array.pxd](spacy/training/alignment_array.pxd)
- [spacy/training/alignment_array.pyx](spacy/training/alignment_array.pyx)
- [spacy/training/augment.py](spacy/training/augment.py)
- [spacy/training/converters/conll_ner_to_docs.py](spacy/training/converters/conll_ner_to_docs.py)
- [spacy/training/converters/conllu_to_docs.py](spacy/training/converters/conllu_to_docs.py)
- [spacy/training/converters/iob_to_docs.py](spacy/training/converters/iob_to_docs.py)
- [spacy/training/converters/json_to_docs.py](spacy/training/converters/json_to_docs.py)
- [spacy/training/corpus.py](spacy/training/corpus.py)
- [spacy/training/example.pyi](spacy/training/example.pyi)
- [spacy/training/example.pyx](spacy/training/example.pyx)
- [spacy/training/initialize.py](spacy/training/initialize.py)
- [spacy/training/iob_utils.py](spacy/training/iob_utils.py)
- [spacy/training/loggers.py](spacy/training/loggers.py)
- [spacy/training/loop.py](spacy/training/loop.py)
- [spacy/training/pretrain.py](spacy/training/pretrain.py)
- [website/docs/api/corpus.mdx](website/docs/api/corpus.mdx)

</details>



## Purpose and Scope

This document details the complete workflow for training a spaCy pipeline, covering the process from data preparation and configuration to the execution of the training loop, evaluation, and model serialization. It explains the interaction between core classes like `Language`, `Scorer`, `Example`, and `Corpus`.

---

## Training Workflow Overview

The training workflow is a multi-stage process managed by the `spacy train` command, which coordinates the initialization of the pipeline and the execution of the optimization loop.

### Core Data Flow

```mermaid
graph TD
    subgraph "Data Preparation"
        Raw["Raw Data (CoNLL-U, JSONL)"]
        Convert["spacy convert"]
        DocBin["spacy.tokens.DocBin (.spacy)"]
    end

    subgraph "Initialization [spacy.training.initialize]"
        Config["config.cfg"]
        InitNLP["init_nlp()"]
        InitVocab["init_vocab()"]
        LoadVectors["load_vectors_into_model()"]
    end

    subgraph "Training Loop [spacy.training.loop]"
        Train["train()"]
        TW["train_while_improving()"]
        Batcher["training.batcher"]
        Update["spacy.language.Language.update()"]
    end

    subgraph "Evaluation [spacy.scorer]"
        Scorer["spacy.scorer.Scorer.score()"]
        PRF["spacy.scorer.PRFScore"]
        Metrics["Scores (F-score, Accuracy)"]
    end

    Raw --> Convert
    Convert --> DocBin
    DocBin --> Train
    Config --> InitNLP
    InitNLP --> InitVocab
    InitVocab --> LoadVectors
    LoadVectors --> Train
    Train --> TW
    TW --> Batcher
    Batcher --> Update
    Update --> Scorer
    Scorer --> PRF
    PRF --> Metrics
```

**Sources:** [spacy/training/initialize.py:35-110](), [spacy/training/loop.py:35-150](), [spacy/scorer.py:111-158]()

---

## Data Representation: The Example Class

The `Example` class is the central data structure used during training. It pairs a "predicted" `Doc` (the current state of the model's predictions) with a "reference" `Doc` (the gold-standard ground truth).

| Property | Type | Description |
|----------|------|-------------|
| `predicted` | `Doc` | The `Doc` object the model will process and update. [spacy/training/example.pyx:91-93]() |
| `reference` | `Doc` | The `Doc` object containing gold annotations. [spacy/training/example.pyx:101-103]() |
| `alignment` | `Alignment` | Mapping between tokens in `predicted` and `reference` if tokenizations differ. [spacy/training/example.pyx:134-164]() |

The `Example` class handles the complexities of aligning different tokenizations via `Alignment.from_strings`, which is critical when training on data where the model's tokenizer doesn't match the gold standard. It provides fast-path methods like `_get_aligned_vectorized` for performance-critical token attributes.

**Sources:** [spacy/training/example.pyx:78-165](), [spacy/training/example.pyx:166-190](), [spacy/training/corpus.py:169-183]()

---

## Initialization Phase

Initialization sets up the `Language` object's vocabulary, weights, and component-specific labels before the first training step.

### Initialization Sequence

1.  **`init_nlp`**: Resolves the `[training]` section of the config, fixes random seeds via `fix_random_seed`, and sets the GPU allocator. [spacy/training/initialize.py:35-46]()
2.  **`load_model_from_config`**: Instantiates the `Language` class and adds components. [spacy/training/initialize.py:49-50]()
3.  **`init_vocab`**: Populates the `Vocab` with lexical attributes and loads word vectors. [spacy/training/initialize.py:113-141]()
4.  **`nlp.initialize`**: Calls the `initialize` method on every pipeline component, allowing them to infer label sets from a data sample. [spacy/training/initialize.py:90-94]()

### Vectors Loading
Vectors are loaded into the `Vocab` using the `Vectors` class. The `init_vectors_cli` command facilitates converting Word2Vec formats into spaCy-compatible `nlp` objects.

```mermaid
graph LR
    subgraph "spacy.vectors.Vectors"
        V["Vectors Class"]
        K2R["key2row (Dict)"]
        Data["data (ndarray)"]
    end
    
    subgraph "spacy.training.initialize"
        CV["convert_vectors()"]
        LV["load_vectors_into_model()"]
    end

    subgraph "spacy.cli.init_pipeline"
        IVC["init_vectors_cli()"]
    end

    IVC --> CV
    CV --> V
    LV --> V
    V --> K2R
    V --> Data
```

**Sources:** [spacy/training/initialize.py:153-172](), [spacy/cli/init_pipeline.py:24-85](), [spacy/cli/init_pipeline.py:105-144]()

---

## The Training Loop

The training loop is orchestrated by `train_while_improving` in `spacy/training/loop.py`.

### Loop Logic
1.  **Batching**: The `train_corpus` yields `Example` objects, which are grouped by the `batcher` defined in the config. [spacy/training/loop.py:218-222]()
2.  **Update**: For each batch, `nlp.update` is called. This descends into each component's `update` method. [spacy/training/loop.py:230-245]()
3.  **Optimization**: The `Optimizer` (typically Adam) updates the weights based on the calculated gradients. [spacy/training/loop.py:246-247]()
4.  **Evaluation**: Every `eval_frequency` steps, the `evaluate` callback runs the `Scorer` on the `dev_corpus`. [spacy/training/loop.py:265-280]()

### Gradient Accumulation
If `accumulate_gradient` is > 1, the optimizer only steps after multiple batches have been processed, effectively increasing the batch size without increasing memory usage. [spacy/training/loop.py:246-255]()

**Sources:** [spacy/training/loop.py:153-290](), [spacy/training/corpus.py:109-148]()

---

## Evaluation and Scoring

The `Scorer` class computes performance metrics for the pipeline. It iterates through the pipeline and calls the `score` method of each component.

### Scorer Implementation

```mermaid
graph TD
    subgraph "spacy.scorer.Scorer"
        S["Scorer.score(examples)"]
    end

    subgraph "Component Scorers"
        TS["tokenizer.score()"]
        NS["ner.score()"]
        PS["parser.score()"]
    end

    subgraph "Metric Calculators"
        PRF["spacy.scorer.PRFScore (P, R, F)"]
        ROC["spacy.scorer.ROAUCScore (Binary)"]
    end

    S --> TS
    S --> NS
    S --> PS
    TS --> PRF
    NS --> PRF
    PS --> PRF
```

### Key Metric Classes
- **`PRFScore`**: Calculates Precision, Recall, and F-score. It supports set-based scoring via `score_set`. [spacy/scorer.py:31-80]()
- **`ROAUCScore`**: Calculates the Area Under the Receiver Operating Characteristic Curve for binary classification. [spacy/scorer.py:82-108]()
- **`Scorer.score_tokenization`**: Specifically evaluates token-level accuracy and character span PRF. [spacy/scorer.py:161-209]()

**Sources:** [spacy/scorer.py:111-158](), [spacy/scorer.py:161-209](), [spacy/tests/test_scorer.py:97-125]()

---

## Data Augmentation

The `spacy.training.augment` module provides utilities to increase data variety during training. Augmenters are registered functions that take an `Example` and yield one or more modified `Example` objects.

| Augmenter | Description |
|-----------|-------------|
| `lower_casing_augmenter` | Randomly lowercases the input text. [spacy/training/augment.py:118-125]() |
| `orth_variants_augmenter` | Replaces words with spelling variants (e.g., punctuation or case). [spacy/training/augment.py:137-161]() |
| `combined_augmenter` | Applies multiple augmentation strategies (lowercase, orth variants, whitespace) in sequence. [spacy/training/augment.py:46-82]() |

**Sources:** [spacy/training/augment.py:13-43](), [spacy/training/corpus.py:165-167]()

---

## Logging and Checkpointing

Training progress is tracked via loggers, and models are serialized at intervals.

### Logging
The `console_logger_v3` handles output to the terminal and JSONL files. It tracks losses for each pipe and scores based on `score_weights`. [spacy/training/loggers.py:48-115]()

### Model Serialization
During training, `spacy` maintains two primary model directories:
1.  **`model-best`**: The version of the model that achieved the highest score according to `training.score_weights`. [spacy/training/loop.py:31-32]()
2.  **`model-last`**: The state of the model at the end of the most recent epoch/step. [spacy/training/loop.py:79]()

The `save_checkpoint` closure in the training loop handles saving to disk. It uses `nlp.use_params(optimizer.averages)` to ensure that if weight averaging is enabled, the averaged weights are what get saved. [spacy/training/loop.py:77-85]()

**Sources:** [spacy/training/loop.py:75-85](), [spacy/training/loop.py:138-148](), [spacy/training/loggers.py:116-160]()

---

# Page: Serialization & Model Loading

# Serialization & Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/convert.py](spacy/cli/convert.py)
- [spacy/cli/download.py](spacy/cli/download.py)
- [spacy/cli/evaluate.py](spacy/cli/evaluate.py)
- [spacy/cli/info.py](spacy/cli/info.py)
- [spacy/cli/package.py](spacy/cli/package.py)
- [spacy/cli/profile.py](spacy/cli/profile.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/cli/validate.py](spacy/cli/validate.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/kb/__init__.py](spacy/kb/__init__.py)
- [spacy/kb/kb.pxd](spacy/kb/kb.pxd)
- [spacy/language.py](spacy/language.py)
- [spacy/matcher/__init__.py](spacy/matcher/__init__.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_doc.py](spacy/tests/serialize/test_serialize_doc.py)
- [spacy/tests/serialize/test_serialize_docbin.py](spacy/tests/serialize/test_serialize_docbin.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tokens/__init__.pxd](spacy/tokens/__init__.pxd)
- [spacy/tokens/__init__.py](spacy/tokens/__init__.py)
- [spacy/tokens/_serialize.py](spacy/tokens/_serialize.py)
- [spacy/util.py](spacy/util.py)

</details>



## Purpose and Scope

This document covers spaCy's serialization and model loading systems, which handle saving trained models to disk and loading them back into memory. This includes the `to_disk`/`from_disk` and `to_bytes`/`from_bytes` methods, the `spacy.load()` API, config overrides, and version compatibility checks.

For information about the training workflow and model packaging, see [Training Workflow](4.3) and [Model Packaging](5.2). For configuration system details, see [Configuration System](4.2).

---

## Serialization Methods

spaCy implements a consistent serialization interface across its core components. Every major component (`Language`, `Vocab`, pipeline components, etc.) provides four methods for persistence:

| Method | Purpose | Returns | Use Case |
|--------|---------|---------|----------|
| `to_disk(path, exclude)` | Save state to directory | `None` | Persistent storage, model deployment |
| `from_disk(path, exclude)` | Load state from directory | `self` (modified) | Model loading, deserialization |
| `to_bytes(exclude)` | Serialize to bytes | `bytes` | Network transfer, in-memory caching |
| `from_bytes(bytes_data, exclude)` | Deserialize from bytes | `self` (modified) | Network transfer, in-memory caching |

The `exclude` parameter allows selective serialization/deserialization of components. Common exclusions include `"vocab"`, `"strings"`, `"vectors"`, and specific pipeline component names.

**Sources:** [spacy/language.py:1297-1568](), [spacy/vocab.py:519-576]()

---

## Model Loading Workflow

### spacy.load() Entry Point

```mermaid
graph TD
    A["spacy.load(name)"] --> B{Type Check}
    B -->|"'blank:lang'"| C["util.get_lang_class(lang)()"]
    B -->|Package name| D["util.load_model_from_package()"]
    B -->|Path exists| E["util.load_model_from_path()"]
    B -->|Invalid| F["Raise IOError"]
    
    D --> G["Import package module"]
    G --> H["Call package.load()"]
    H --> I["util.load_model_from_init_py()"]
    I --> E
    
    E --> J["Read meta.json"]
    E --> K["util.load_config()"]
    K --> L["Apply overrides"]
    L --> M["util.load_model_from_config()"]
    M --> N["Language.from_config()"]
    N --> O["nlp.from_disk()"]
    O --> P["Return Language object"]
    
    C --> P
```

**Diagram: Model Loading Decision Tree**

The loading process starts with `spacy.load()` [spacy/__init__.py:50-81](), which delegates to `util.load_model()` [spacy/util.py:492-531](). The workflow varies based on input type:

1. **Blank model shortcut**: `spacy.blank("en")` → creates empty `Language` instance using `util.get_lang_class` [spacy/__init__.py:84-102]().
2. **Package name**: `"en_core_web_sm"` → imports as Python package [spacy/util.py:534-560]().
3. **Path**: `Path("/path/to/model")` → loads directly from directory [spacy/util.py:563-606]().

**Sources:** [spacy/__init__.py:50-102](), [spacy/util.py:492-606]()

---

### Loading from Directory

The `load_model_from_path()` function follows this sequence:

```mermaid
graph LR
    A["Model Directory"] --> B["meta.json"]
    A --> C["config.cfg"]
    A --> D["vocab/"]
    A --> E["tokenizer/"]
    A --> F["Component dirs"]
    
    B --> G["Parse metadata"]
    C --> H["util.load_config()"]
    H --> I["Apply dot notation overrides"]
    I --> J["util.load_model_from_config()"]
    
    J --> K["util.get_lang_class(lang)"]
    K --> L["Language.from_config()"]
    L --> M["Create components"]
    M --> N["nlp.from_disk()"]
    
    N --> D
    N --> E
    N --> F
    
    D --> O["StringStore"]
    D --> P["Vectors"]
    E --> Q["Tokenizer rules"]
    F --> R["Component weights"]
    
    O --> S["Loaded Language"]
    P --> S
    Q --> S
    R --> S
```

**Diagram: Directory-Based Loading Process**

**Sources:** [spacy/util.py:563-656]()

---

## Serialization Format

### Directory Structure

A serialized spaCy model follows this structure:

```
model_directory/
├── config.cfg              # Complete pipeline configuration
├── meta.json               # Model metadata (version, lang, pipeline)
├── vocab/
│   ├── strings.json        # StringStore (string ↔ hash mapping)
│   ├── vectors             # Word vectors (if present)
│   ├── vectors.cfg         # Vector configuration
│   └── lookups/            # Lemmatizer and norm tables
├── tokenizer/
│   └── (tokenizer state)   # Special cases, rules
└── [component_name]/       # One directory per pipeline component
    ├── cfg                 # Component config (duplicate of config.cfg section)
    ├── model               # Thinc model weights (binary)
    └── (component-specific files)
```

**Sources:** [spacy/language.py:1297-1379](), [spacy/vocab.py:519-537]()

---

### Language.to_disk() Implementation

The `Language.to_disk()` method orchestrates serialization:

```python
# Simplified flow from spacy/language.py:1297-1379
def to_disk(path, exclude=tuple()):
    # 1. Create directory
    # 2. Serialize metadata
    path / "meta.json" ← self.meta (JSON)
    
    # 3. Serialize config
    path / "config.cfg" ← self.config (Config format)
    
    # 4. Serialize vocab (unless excluded)
    if "vocab" not in exclude:
        self.vocab.to_disk(path / "vocab")
    
    # 5. Serialize tokenizer (unless excluded)
    if "tokenizer" not in exclude:
        self.tokenizer.to_disk(path / "tokenizer")
    
    # 6. Serialize each component
    for name, component in self.pipeline:
        if name not in exclude:
            component.to_disk(path / name)
```

**Sources:** [spacy/language.py:1297-1379]()

---

### Language.from_disk() Implementation

The `Language.from_disk()` method deserializes a saved pipeline:

```python
# Simplified flow from spacy/language.py:1381-1482
def from_disk(path, exclude=tuple(), overrides={}):
    # 1. Validate path exists
    
    # 2. Load vocab (unless excluded)
    if "vocab" not in exclude:
        self.vocab.from_disk(path / "vocab")
    
    # 3. Load tokenizer (unless excluded)
    if "tokenizer" not in exclude:
        self.tokenizer.from_disk(path / "tokenizer")
    
    # 4. Load each component
    for name, component in self.pipeline:
        if name not in exclude:
            component.from_disk(path / name)
    
    # 5. Apply config overrides (for fine-tuning)
    self._link_components()  # Wire up listener relationships
    
    return self
```

The method modifies the `Language` instance in-place and returns `self` for method chaining.

**Sources:** [spacy/language.py:1381-1482]()

---

## Config Overrides

Config overrides allow runtime modification of model settings without changing saved files. This is crucial for environment-specific adjustments or A/B testing.

### Override Mechanisms

```mermaid
graph TD
    A["Config Override Sources"] --> B["Environment Variable"]
    A --> C["Function Argument"]
    A --> D["File Merge"]
    
    B --> E["SPACY_CONFIG_OVERRIDES"]
    E --> F["Parsed as JSON"]
    
    C --> G["config parameter"]
    G --> H["Dict or Config object"]
    
    D --> I["Additional .cfg file"]
    
    F --> J["util.dict_to_dot()"]
    H --> J
    I --> J
    
    J --> K["Dot notation format"]
    K --> L["'nlp.batch_size': 128"]
    K --> M["'components.ner.model.hidden_width': 64"]
    
    L --> N["util.load_config()"]
    M --> N
    N --> O["Config.from_disk(overrides=...)"]
    O --> P["Merged config"]
```

**Diagram: Config Override Processing**

**Sources:** [spacy/util.py:752-776](), [spacy/util.py:596-597](), [spacy/util.py:177-178]()

---

### Dot Notation Syntax

Overrides use dot notation to specify nested config paths. The `dict_to_dot()` and `dot_to_dict()` functions convert between nested dicts and dot notation [spacy/util.py:1471-1543]().

```python
# Example of dot notation
overrides = {
    "nlp.batch_size": 256,
    "components.ner.model.hidden_width": 128
}
```

**Sources:** [spacy/util.py:1471-1543]()

---

## Vocab and StringStore Serialization

### StringStore Format

The `StringStore` serializes as a sorted JSON array of strings. Existing strings are preserved during loading to prevent data loss if the vocab was populated before deserialization.

**Sources:** [spacy/strings.py:320-364]()

---

### Vocab Serialization Components

The `Vocab` serializes three main components:

```mermaid
graph TD
    A["Vocab.to_disk(path)"] --> B["strings.json"]
    A --> C["vectors + vectors.cfg"]
    A["Vocab.to_disk(path)"] --> D["lookups/"]
    
    B --> E["StringStore.to_disk()"]
    C --> F["Vectors.to_disk()"]
    D --> G["Lookups.to_disk()"]
    
    E --> H["JSON array of strings"]
    F --> I["vectors binary file"]
    F --> J["vectors.cfg metadata"]
    G --> K["lexeme_norm table"]
    G --> L["Other lookup tables"]
```

**Diagram: Vocab Serialization Structure**

The `exclude` parameter can skip `"strings"`, `"vectors"`, or `"lookups"` [spacy/vocab.py:519-537]().

**Sources:** [spacy/vocab.py:519-576]()

---

### Memory Zones and Transient Data

The `Vocab` supports memory zones for temporary string allocations. Strings added with `allow_transient=True` during a memory zone are automatically cleaned up, preventing memory bloat during large-scale processing.

```python
# spacy/vocab.py:131-158
@contextmanager
def memory_zone(self, mem: Optional[Pool] = None) -> Iterator[Pool]:
    if mem is None:
        mem = Pool()
    with ExitStack() as stack:
        contexts = [stack.enter_context(self.strings.memory_zone(mem))]
        # ... enter other contexts ...
        self.mem = mem
        try:
            yield mem
        finally:
            self._clear_transient_orths()
            self.mem = self._non_temp_mem
```

**Sources:** [spacy/vocab.py:131-158](), [spacy/vocab.py:250-254]()

---

## DocBin Serialization

The `DocBin` class provides an efficient way to serialize a collection of `Doc` objects into a single binary blob.

```python
# spacy/tokens/_serialize.py:19-49
class DocBin:
    """Pack Doc objects for binary serialization.
    Produces gzipped msgpack containing:
    - attrs: List[uint64]
    - tokens: bytes (numpy array)
    - spaces: bytes (numpy array)
    - strings: List[str]
    """
```

It is significantly faster and more compact than pickling, as it interns strings across the entire collection [spacy/tokens/_serialize.py:42-45](). When deserializing, `DocBin.get_docs(vocab)` uses the provided `Vocab` to restore `Doc` objects [spacy/tokens/_serialize.py:129-160]().

**Sources:** [spacy/tokens/_serialize.py:19-160]()

---

## Version Compatibility

spaCy checks version compatibility during model loading by comparing the `spacy_version` in `meta.json` against the installed version using `SpecifierSet` [spacy/util.py:814-837]().

```mermaid
graph TD
    A["util.load_model_from_path()"] --> B["Read meta.json"]
    B --> C["Extract spacy_version"]
    
    C --> D["util.is_compatible_version()"]
    D --> E{Parse version strings}
    E -->|Valid| G["Check SpecifierSet"]
    
    G --> H{Version in range?}
    H -->|Yes| I["Load model"]
    H -->|No| J["Warning W095"]
```

**Diagram: Version Compatibility Flow**

**Sources:** [spacy/util.py:814-837](), [spacy/errors.py:153-158]()

---

## Summary

spaCy's serialization system provides:

1. **Consistent Interface**: All components implement `to_disk`/`from_disk` and `to_bytes`/`from_bytes`.
2. **Selective Serialization**: `exclude` parameter allows partial saves/loads.
3. **Config Overrides**: Runtime configuration changes via dicts or environment variables.
4. **Version Safety**: Automatic compatibility checking with warnings.
5. **Efficient Batching**: `DocBin` for high-performance serialization of many documents.

**Sources:** [spacy/language.py:1297-1568](), [spacy/util.py:492-749](), [spacy/tokens/_serialize.py:19-160]()

---

# Page: Build & Distribution

# Build & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/spacy_universe_alert.py](.github/spacy_universe_alert.py)
- [.github/workflows/cibuildwheel.yml](.github/workflows/cibuildwheel.yml)
- [.github/workflows/explosionbot.yml](.github/workflows/explosionbot.yml)
- [.github/workflows/issue-manager.yml](.github/workflows/issue-manager.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/spacy_universe_alert.yml](.github/workflows/spacy_universe_alert.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/universe_validation.yml](.github/workflows/universe_validation.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [spacy/about.py](spacy/about.py)
- [spacy/cli/convert.py](spacy/cli/convert.py)
- [spacy/cli/download.py](spacy/cli/download.py)
- [spacy/cli/evaluate.py](spacy/cli/evaluate.py)
- [spacy/cli/info.py](spacy/cli/info.py)
- [spacy/cli/package.py](spacy/cli/package.py)
- [spacy/cli/profile.py](spacy/cli/profile.py)
- [spacy/cli/validate.py](spacy/cli/validate.py)
- [spacy/compat.py](spacy/compat.py)

</details>



This document covers the systems responsible for building, packaging, and distributing the spaCy library. It explains how spaCy's Python and Cython code is compiled into platform-specific binary wheels, how dependencies are managed, and how the automated CI/CD pipeline publishes releases to PyPI. This includes the build system configuration, Cython compilation, multi-platform wheel generation, and the automated release workflow.

For details on packaging trained models (not the library itself), see [Model Packaging](#5.2). For information on the build system implementation details, see [Build System](#5.1). For CI/CD workflow specifics, see [CI/CD Pipeline](#5.3).

## Build & Distribution Architecture

The spaCy build and distribution process transforms source code into installable Python packages through multiple stages. The system handles Cython compilation, platform-specific optimization, and automated multi-platform builds.

```mermaid
graph TB
    subgraph "Source Code"
        PythonSrc["Python Modules<br/>spacy/**/*.py"]
        CythonSrc["Cython Modules<br/>spacy/**/*.pyx"]
        Headers["Header Files<br/>*.pxd, *.pxi"]
        Configs["Config Files<br/>setup.py<br/>setup.cfg<br/>pyproject.toml"]
    end
    
    subgraph "Build Configuration"
        SetupPy["setup.py<br/>setup_package()"]
        PyProject["pyproject.toml<br/>[build-system]"]
        SetupCfg["setup.cfg<br/>[metadata][options]"]
        About["spacy/about.py<br/>__version__"]
    end
    
    subgraph "Compilation Stage"
        Cythonize["Cythonize<br/>*.pyx → *.cpp"]
        CompileExt["build_ext_subclass<br/>C++ Compilation"]
        LinkLibs["Link Extensions<br/>*.so / *.pyd"]
    end
    
    subgraph "Artifacts"
        SourceDist["Source Distribution<br/>spacy-X.Y.Z.tar.gz"]
        BinaryWheel["Binary Wheels<br/>spacy-X.Y.Z-*.whl"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI<br/>pypi.org/project/spacy"]
    end
    
    PythonSrc --> SetupPy
    CythonSrc --> SetupPy
    Headers --> SetupPy
    Configs --> SetupPy
    
    About --> SetupPy
    PyProject --> SetupPy
    SetupCfg --> SetupPy
    
    SetupPy --> Cythonize
    Cythonize --> CompileExt
    CompileExt --> LinkLibs
    
    LinkLibs --> SourceDist
    LinkLibs --> BinaryWheel
    
    SourceDist --> PyPI
    BinaryWheel --> PyPI
```

**Build & Distribution Architecture**

The build process starts with source code (Python, Cython, and headers) combined with configuration files. The `setup_package()` function in [setup.py:167-217]() orchestrates compilation through `cythonize` and `build_ext_subclass`, producing source distributions and binary wheels that are published to PyPI.

Sources: [setup.py:167-217](), [pyproject.toml:1-11](), [setup.cfg:1-71]()

## Build System Entry Point

The build system is defined in [setup.py:167-217](), which serves as the entry point for all build operations. The `setup_package()` function orchestrates the build process.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `setup_package()` | Main build orchestrator | Initializes version info, copies files, configures extensions [setup.py:167-217]() |
| `build_ext_subclass` | Custom build command | Applies platform-specific compiler flags, handles parallel builds [setup.py:105-111]() |
| `write_git_info_py()` | Version tracking | Embeds git commit hash in build [setup.py:116-157]() |
| `clean()` | Cleanup utility | Removes compiled artifacts (`.so`, `.cpp`, `.html`) [setup.py:160-164]() |

The build configuration specifies 70 Cython modules in `MOD_NAMES` [setup.py:24-70]() that must be compiled, including core components like `spacy.tokens.doc` [setup.py:58](), `spacy.vocab` [setup.py:30](), `spacy.tokenizer` [setup.py:55](), and pipeline components like `spacy.pipeline.dep_parser` [setup.py:37]() and `spacy.pipeline.ner` [setup.py:41]().

Sources: [setup.py:24-70](), [setup.py:105-111](), [setup.py:116-157](), [setup.py:167-217]()

## Dependency Management

spaCy's dependencies are specified across multiple configuration files to handle different build stages and runtime requirements.

```mermaid
graph LR
    subgraph "Build-Time Dependencies"
        BuildReq["pyproject.toml<br/>[build-system]<br/>requires"]
        SetupReq["setup.cfg<br/>setup_requires"]
    end
    
    subgraph "Core Dependencies"
        Cython["cython>=3.0,<4.0"]
        Numpy["numpy>=2.0.0,<3.0.0"]
        OurLibs["cymem, preshed,<br/>murmurhash, thinc"]
    end
    
    subgraph "Runtime Dependencies"
        InstallReq["setup.cfg<br/>install_requires"]
        RequirementsTxt["requirements.txt"]
    end
    
    subgraph "Optional Dependencies"
        ExtrasReq["setup.cfg<br/>[options.extras_require]"]
        CUDA["cuda, cuda12x"]
        Transformers["transformers"]
        Languages["ja, ko, th"]
    end
    
    BuildReq --> Cython
    BuildReq --> Numpy
    BuildReq --> OurLibs
    
    SetupReq --> Cython
    SetupReq --> Numpy
    SetupReq --> OurLibs
    
    Cython --> InstallReq
    OurLibs --> InstallReq
    
    InstallReq --> RequirementsTxt
    
    ExtrasReq --> CUDA
    ExtrasReq --> Transformers
    ExtrasReq --> Languages
```

**Dependency Configuration Flow**

Dependencies are organized by usage context. Build-time dependencies in `pyproject.toml` [pyproject.toml:2-10]() are needed before compilation begins. Runtime dependencies in `setup.cfg` [setup.cfg:46-70]() are installed when users run `pip install spacy`. Optional extras provide GPU support, transformer integration, and language-specific tokenizers.

### Build-Time Dependencies

Build-time dependencies are specified in [pyproject.toml:1-11]():

- **setuptools**: Build backend
- **cython>=3.0,<4.0**: Cython compiler for `.pyx` files
- **numpy>=2.0.0,<3.0.0**: Required for C extension compilation (headers)
- **cymem, preshed, murmurhash, thinc**: spaCy's C extension libraries, needed for compilation

These dependencies must be installed before `setup.py` executes, as enforced by PEP 517/518 build isolation.

### Runtime Dependencies

Runtime dependencies are specified in [setup.cfg:46-70]() under `install_requires`:

| Dependency Category | Packages | Purpose |
|---------------------|----------|---------|
| **Core Cython Libraries** | `cymem`, `preshed`, `murmurhash` | Memory pools, hash tables, string hashing [setup.cfg:50-52]() |
| **ML Framework** | `thinc>=8.3.12,<8.4.0` | Neural network backend [setup.cfg:53]() |
| **Utilities** | `wasabi`, `srsly`, `catalogue` | Logging, serialization, function registry [setup.cfg:54-56]() |
| **CLI/Config** | `typer`, `weasel`, `jinja2`, `confection` | CLI, project management, templates, config [setup.cfg:57-67]() |
| **Data Processing** | `numpy`, `tqdm`, `requests` | Array operations, progress bars, HTTP [setup.cfg:61-65]() |
| **Validation** | `pydantic>=2.0.0,<3.0.0` | Configuration validation [setup.cfg:66]() |

### Optional Dependencies

Optional dependencies in [setup.cfg:76-128]() enable additional functionality:

- **CUDA Support** (`cuda`, `cuda12x`): GPU acceleration via CuPy [setup.cfg:81-116]()
- **Transformers** (`transformers`): Integration with `spacy-transformers` [setup.cfg:79-80]()
- **Apple Silicon** (`apple`): Optimized operations via `thinc-apple-ops` [setup.cfg:119-120]()
- **Language-Specific** (`ja`, `ko`, `th`): Japanese (SudachiPy), Korean (Natto-py), Thai (PyThaiNLP) tokenizers [setup.cfg:122-128]()

Sources: [pyproject.toml:1-11](), [setup.cfg:46-128](), [requirements.txt:1-40]()

## Cython Compilation Process

spaCy uses Cython extensively for performance-critical code. The compilation process transforms `.pyx` files into platform-specific binary extensions.

```mermaid
graph TB
    subgraph "Cython Source Files"
        PYX["*.pyx Files<br/>70 modules listed<br/>in MOD_NAMES"]
        PXD["*.pxd Headers<br/>Type definitions"]
        PXI["*.pxi Includes<br/>Shared code"]
    end
    
    subgraph "Cythonize Stage"
        CythonCompiler["cythonize()<br/>from Cython.Build"]
        Directives["COMPILER_DIRECTIVES<br/>language_level: -3<br/>embedsignature: True"]
        Options["Options.docstrings = True"]
    end
    
    subgraph "C++ Generation"
        CPP["*.cpp Files<br/>Generated C++ code"]
        IncludeDirs["Include Directories<br/>numpy.get_include()<br/>get_path('include')"]
    end
    
    subgraph "Platform Compilation"
        MSVC["MSVC Compiler<br/>/Ox /EHsc"]
        GCC["GCC/Clang<br/>-O2 -std=c++11"]
        CompileArgs["COMPILE_OPTIONS<br/>LINK_OPTIONS"]
    end
    
    subgraph "Binary Extensions"
        LinuxSO["*.so (Linux)"]
        MacOSSO["*.so (macOS)"]
        WinPYD["*.pyd (Windows)"]
    end
    
    PYX --> CythonCompiler
    PXD --> CythonCompiler
    PXI --> CythonCompiler
    
    Directives --> CythonCompiler
    Options --> CythonCompiler
    
    CythonCompiler --> CPP
    IncludeDirs --> CPP
    
    CPP --> MSVC
    CPP --> GCC
    CompileArgs --> MSVC
    CompileArgs --> GCC
    
    MSVC --> WinPYD
    GCC --> LinuxSO
    GCC --> MacOSSO
```

**Cython Compilation Pipeline**

The compilation starts with Cython source files (`.pyx`, `.pxd`, `.pxi`) processed by `cythonize()` [setup.py:208]() with specific compiler directives [setup.py:77-82](). This generates C++ code that is then compiled with platform-specific compilers (MSVC on Windows, GCC/Clang on Unix) to produce binary extensions.

### Compiler Configuration

The build system configures compiler behavior through several dictionaries in [setup.py:71-82]():

**Compile Options** (`COMPILE_OPTIONS` [setup.py:71-75]()):
- **MSVC**: `/Ox` (maximum optimization), `/EHsc` (exception handling)
- **GCC/Clang/Other**: `-O2` (optimization level 2), `-Wno-strict-prototypes`, `-Wno-unused-function`

**Link Options** (`LINK_OPTIONS` [setup.py:76]()):
- MSVC/MinGW: `-std=c++11` (C++11 standard required)

**Compiler Directives** (`COMPILER_DIRECTIVES` [setup.py:77-82]()):
- `language_level: -3`: Use Python 3 semantics
- `embedsignature: True`: Include function signatures in docstrings
- `annotation_typing: False`: Disable type annotation processing
- `profile: sys.version_info < (3, 12)`: Enable profiling for Python < 3.12

The `build_ext_subclass` class in [setup.py:105-111]() applies these options and supports parallel compilation via the `SPACY_NUM_BUILD_JOBS` environment variable [setup.py:107-108]().

### Extension Module Setup

Each Cython module is configured as an `Extension` object in [setup.py:197-206]():

```python
for name in MOD_NAMES:
    mod_path = name.replace(".", "/") + ".pyx"
    ext = Extension(
        name,
        [mod_path],
        language="c++",
        include_dirs=include_dirs,
        extra_compile_args=["-std=c++11"],
    )
    ext_modules.append(ext)
```

The `spacy.matcher.levenshtein` module receives special treatment in [setup.py:186-196](), as it includes a C source file `polyleven.c` and uses C (not C++) as its language.

Sources: [setup.py:71-111](), [setup.py:186-206]()

## Version Management

spaCy embeds version information from multiple sources to track releases and builds.

| File | Purpose | Key Information |
|------|---------|-----------------|
| `spacy/about.py` | Release version | `__version__ = "3.8.16"` [spacy/about.py:3]() |
| `spacy/git_info.py` | Build commit hash | `GIT_VERSION` (generated at build time) [setup.py:151]() |
| `setup.cfg` | Package metadata | Author, license, classifiers, Python version support [setup.cfg:1-34]() |

The `write_git_info_py()` function in [setup.py:116-157]() generates `spacy/git_info.py` at build time:

1. Attempts to run `git rev-parse --short HEAD` to get current commit [setup.py:134]()
2. Falls back to reading existing `git_info.py` if building from source distribution [setup.py:141]()
3. Writes `GIT_VERSION` constant to `spacy/git_info.py` [setup.py:153-157]()

Version constraints for Python are specified in [setup.cfg:34](): `python_requires = >=3.9,<3.15`, with wheel builds supporting Python 3.9-3.14 as indicated by classifiers in [setup.cfg:20-25]().

Sources: [spacy/about.py:1-5](), [setup.py:116-157](), [setup.cfg:20-34]()

## Multi-Platform Build Configuration

spaCy supports multiple operating systems and Python versions through automated wheel builds. Configuration is managed in [pyproject.toml:13-63]().

### cibuildwheel Configuration

The `[tool.cibuildwheel]` section configures automated multi-platform builds:

```mermaid
graph TB
    subgraph "Build Configuration"
        BuildSpec["build = '*'<br/>Build all platforms"]
        SkipSpec["skip patterns<br/>cp39* *-win32 *i686*<br/>cp3??t-* *cp310-win_arm64"]
        Archs["archs = ['native']"]
    end
    
    subgraph "Platform Images"
        ManyLinux["manylinux_2_28<br/>x86_64, aarch64"]
        MuslLinux["musllinux_1_2<br/>Alpine-based"]
        MacOS["macOS<br/>native compiler"]
        Windows["Windows<br/>MSVC"]
    end
    
    subgraph "Build Environment"
        Constraints["PIP_CONSTRAINT =<br/>build-constraints.txt"]
        BeforeBuild["pip install -r requirements.txt<br/>python setup.py clean"]
        BeforeAll["Install Rust toolchain"]
    end
    
    subgraph "Wheel Repair"
        AuditWheel["auditwheel (Linux)<br/>Bundle shared libraries"]
        DelocateWheel["delocate-wheel (macOS)<br/>Fix library paths"]
    end
    
    BuildSpec --> ManyLinux
    BuildSpec --> MuslLinux
    BuildSpec --> MacOS
    BuildSpec --> Windows
    
    SkipSpec --> ManyLinux
    SkipSpec --> Windows
    
    Constraints --> BeforeBuild
    BeforeAll --> BeforeBuild
    
    ManyLinux --> AuditWheel
    MacOS --> DelocateWheel
```

**Multi-Platform Build Flow**

cibuildwheel builds wheels for multiple platforms using Docker containers (Linux), native compilers (macOS/Windows), and specific base images. The configuration skips certain platforms (Python 3.9, 32-bit Windows, i686 architectures) [pyproject.toml:15]() and repairs wheels to bundle dependencies.

### Build Matrix

| Setting | Value | Purpose |
|---------|-------|---------|
| `build` | `"*"` | Build for all available platforms [pyproject.toml:14]() |
| `skip` | `"cp39* *-win32 *i686* cp3??t-* *cp310-win_arm64"` | Skip specific Python/Arch combinations [pyproject.toml:15]() |
| `archs` | `["native"]` | Build for native architecture only [pyproject.toml:18]() |
| `dependency-versions` | `"pinned"` | Use exact versions from constraints [pyproject.toml:22]() |

### Container Images

For Linux builds, [pyproject.toml:39-54]() specifies container images:

- **manylinux_2_28**: Used for `x86_64` and `aarch64` [pyproject.toml:41-43]().
- **manylinux2014**: Used for `i686`, `ppc64le`, `s390x` [pyproject.toml:42-48]().
- **musllinux_1_2**: Used for Alpine-based distributions across multiple architectures [pyproject.toml:50-54]().

### Build Lifecycle Hooks

[pyproject.toml:28-29]() defines hooks executed during builds:

- `before-all`: Installs Rust toolchain via `rustup.rs` [pyproject.toml:28]()
- `before-build`: Installs `requirements.txt` and runs `setup.py clean` [pyproject.toml:29]()

### Wheel Repair Commands

Platform-specific wheel repair ensures binary dependencies are bundled:

- **Linux** [pyproject.toml:57](): `auditwheel repair -w {dest_dir} {wheel}`
- **macOS** [pyproject.toml:60](): `delocate-wheel --require-archs {delocate_archs} -w {dest_dir} -v {wheel}`

Sources: [pyproject.toml:13-63]()

## CI/CD Workflow

spaCy uses GitHub Actions workflows to automate builds and releases.

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to branches"]
        PR["Pull Request"]
    end
    
    subgraph "Test Workflow"
        TestsYML[".github/workflows/tests.yml"]
        ValidateJob["Validate Job<br/>Ruff format/isort"]
        TestJob["Test Job<br/>Multi-OS / Multi-Python"]
    end
    
    subgraph "Test Steps"
        Checkout["Checkout Code"]
        InstallDeps["Install dependencies<br/>requirements.txt"]
        BuildSdist["Build sdist<br/>python -m build --sdist"]
        InstallSdist["Install from sdist<br/>pip install dist/*.tar.gz"]
        RunPytest["Run CPU tests<br/>pytest --pyargs spacy"]
    end
    
    Push --> TestsYML
    PR --> TestsYML
    
    TestsYML --> ValidateJob
    ValidateJob --> TestJob
    
    TestJob --> Checkout
    Checkout --> InstallDeps
    InstallDeps --> BuildSdist
    BuildSdist --> InstallSdist
    InstallSdist --> RunPytest
```

**CI/CD Test Pipeline**

The test process involves validation (linting) and functional testing across Ubuntu, Windows, and macOS for Python 3.10 through 3.14 [.github/workflows/tests.yml:53-54](). It verifies the integrity of the build by creating a source distribution (sdist), installing from it, and running the full test suite [.github/workflows/tests.yml:72-160]().

### Build Constraints and Reproducibility

The build environment variable `PIP_CONSTRAINT = "build-constraints.txt"` in [pyproject.toml:23]() ensures reproducible builds by pinning dependency versions during wheel compilation.

The `SPACY_NUM_BUILD_JOBS` environment variable in [setup.py:107-108]() controls parallel compilation. This is used in the test workflow to speed up installation from source distributions [.github/workflows/tests.yml:95]().

Sources: [pyproject.toml:23](), [setup.py:107-108](), [.github/workflows/tests.yml:1-167]()

## Entry Points and CLI Registration

The CLI command `spacy` is registered as a console script in [setup.cfg:72-74]():

```ini
[options.entry_points]
console_scripts =
    spacy = spacy.cli:setup_cli
```

This makes the `spacy` command available system-wide after installation, calling the `setup_cli()` function from the `spacy.cli` module. For details on CLI commands, see [Command Line Interface](#4.1).

Sources: [setup.cfg:72-74]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [build-constraints.txt](build-constraints.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [spacy/about.py](spacy/about.py)
- [spacy/compat.py](spacy/compat.py)
- [spacy/tests/package/test_requirements.py](spacy/tests/package/test_requirements.py)
- [website/docs/usage/index.mdx](website/docs/usage/index.mdx)
- [website/netlify.toml](website/netlify.toml)
- [website/next.config.mjs](website/next.config.mjs)
- [website/public/images/spacy-extension-demo.gif](website/public/images/spacy-extension-demo.gif)
- [website/src/components/embed.js](website/src/components/embed.js)
- [website/src/styles/embed.module.sass](website/src/styles/embed.module.sass)

</details>



## Purpose and Scope

This document explains spaCy's build system, which compiles Cython modules into platform-specific binary extensions and packages them for distribution. The build system transforms Python and Cython source code into installable wheels that include optimized C++ extensions.

This page covers:
- **Cython compilation pipeline** from `.pyx` to `.so`/`.pyd` files.
- **Build configuration** via `setup.py`, `pyproject.toml`, and `setup.cfg`.
- **Platform-specific compilation** with optimized compiler flags.
- **Dependency management** for build-time and runtime requirements.
- **Local development builds** for contributors.

---

## Build Process Overview

spaCy's build process transforms Cython source files into compiled extensions. This is necessary because spaCy uses Cython extensively for performance-critical components like tokenization, parsing, and C-level data structures.

### Build Process Flow

Title: "spaCy Build Pipeline"
```mermaid
graph TD
    Source["Source Files<br/>.pyx, .pxd, .pxi"]
    SetupPy["setup.py<br/>setup_package()"]
    Cythonize["Cythonize<br/>cythonize()"]
    CppFiles[".cpp Files<br/>Generated C++ Code"]
    Compile["C++ Compiler<br/>Platform-Specific"]
    Extensions["Binary Extensions<br/>.so (Linux/macOS)<br/>.pyd (Windows)"]
    Wheel["Built Wheel<br/>spacy-*.whl"]
    
    Source --> SetupPy
    SetupPy --> Cythonize
    Cythonize --> CppFiles
    CppFiles --> Compile
    Compile --> Extensions
    Extensions --> Wheel
    
    SetupPy -.reads.-> PyProject["pyproject.toml<br/>Build Requirements"]
    SetupPy -.reads.-> SetupCfg["setup.cfg<br/>Metadata & Dependencies"]
    SetupPy -.includes.-> About["spacy/about.py<br/>Version & Metadata"]
```

The build orchestrator in `setup_package` at [setup.py:167-219]() manages this workflow by:
1. Writing git version information via `write_git_info_py` [setup.py:116-158]().
2. Collecting version and metadata from `spacy/about.py` [spacy/about.py:1-5]().
3. Setting up include directories for `numpy` and Python headers [setup.py:181-184]().
4. Creating `Extension` objects for each Cython module [setup.py:186-206]().
5. Running `cythonize()` to generate C++ code [setup.py:208]().
6. Invoking the C++ compiler with platform-specific flags via `build_ext_subclass` [setup.py:105-111]().

Sources: [setup.py:116-219](), [spacy/about.py:1-5](), [pyproject.toml:1-11](), [setup.cfg:1-70]()

---

## Cython Module Compilation

### Module Inventory
spaCy defines a large number of Cython modules that must be compiled. These are listed in `MOD_NAMES` [setup.py:24-70]().

| Category | Key Modules | File Path Pattern |
| :--- | :--- | :--- |
| **Data Structures** | `strings`, `lexeme`, `vocab`, `morphology` | `spacy/*.pyx` |
| **Documents** | `tokens.doc`, `tokens.span`, `tokens.token` | `spacy/tokens/*.pyx` |
| **Pipeline** | `pipeline.dep_parser`, `pipeline.ner`, `pipeline.tagger` | `spacy/pipeline/*.pyx` |
| **Internals** | `pipeline._parser_internals.stateclass` | `spacy/pipeline/_parser_internals/*.pyx` |
| **Matchers** | `matcher.matcher`, `matcher.phrasematcher` | `spacy/matcher/*.pyx` |

### Extension Configuration
Each module is configured as an `Extension` object. Most modules use C++ [setup.py:202](), but the Levenshtein matcher specifically uses C to wrap `polyleven.c` [setup.py:186-196]().

Compiler directives are defined in `COMPILER_DIRECTIVES` [setup.py:77-82]():
* `language_level`: `-3` (Python 3).
* `embedsignature`: `True` (Include signatures in docstrings).
* `profile`: Enabled if Python version is `< 3.12` [setup.py:81]().

Title: "Cython to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        DocObj["Document Object"]
        VocabObj["Vocabulary System"]
        ParserObj["Dependency Parser"]
    end

    subgraph "Code Entity Space"
        DocPYX["spacy/tokens/doc.pyx"]
        VocabPYX["spacy/vocab.pyx"]
        ParserPYX["spacy/pipeline/dep_parser.pyx"]
        
        DocC["spacy/tokens/doc.cpp"]
        VocabC["spacy/vocab.cpp"]
        ParserC["spacy/pipeline/dep_parser.cpp"]
    end

    DocObj --> DocPYX
    VocabObj --> VocabPYX
    ParserObj --> ParserPYX

    DocPYX -- "cythonize()" --> DocC
    VocabPYX -- "cythonize()" --> VocabC
    ParserPYX -- "cythonize()" --> ParserC
```

Sources: [setup.py:24-82](), [setup.py:186-208]()

---

## Platform-Specific Builds

### Compiler Flags
The `COMPILE_OPTIONS` and `LINK_OPTIONS` dictionaries [setup.py:71-76]() define flags for different environments:

* **MSVC (Windows)**: Uses `/Ox` (full optimization) and `/EHsc` (exception handling) [setup.py:72]().
* **Mingw32/Other (Linux/macOS)**: Uses `-O2` and suppresses common Cython warnings like `-Wno-strict-prototypes` [setup.py:73-74]().

### Parallel Compilation
The build system supports parallel execution via the `SPACY_NUM_BUILD_JOBS` environment variable [setup.py:107-108](). If set, it overrides the default `setuptools` behavior in the `build_extensions` method of `build_ext_subclass` [setup.py:106-110]().

### Compatibility Helpers
The `spacy/compat.py` file provides runtime helpers to detect the operating system [spacy/compat.py:50-52]():
* `is_windows`: `sys.platform.startswith("win")` [spacy/compat.py:50]()
* `is_linux`: `sys.platform.startswith("linux")` [spacy/compat.py:51]()
* `is_osx`: `sys.platform == "darwin"` [spacy/compat.py:52]()

Sources: [setup.py:71-110](), [spacy/compat.py:50-52]()

---

## Dependency Management

spaCy manages dependencies across several files to ensure consistency between development, build-time, and runtime.

### Build-Time Dependencies
Defined in `pyproject.toml` [pyproject.toml:1-11]() and `setup.cfg` [setup.cfg:37-45](). These are required to compile spaCy from source:
* `setuptools`
* `cython >= 3.0, < 4.0`
* `numpy >= 2.0.0, < 3.0.0`
* Core Explosion libraries: `cymem`, `preshed`, `murmurhash`, `thinc`.

### Runtime Dependencies
Defined in `setup.cfg` under `install_requires` [setup.cfg:46-70]().
* **Explosion Stack**: `spacy-legacy`, `spacy-loggers`, `murmurhash`, `cymem`, `preshed`, `thinc`, `wasabi`, `srsly`, `catalogue`, `weasel`, `confection`.
* **Third Party**: `typer`, `tqdm`, `numpy`, `requests`, `pydantic`, `jinja2`.

### Optional Extras
spaCy provides several "extras" for specialized environments [setup.cfg:75-128]():
* `cuda*`: Various versions of `cupy` for GPU support [setup.cfg:81-118]().
* `transformers`: `spacy-transformers` [setup.cfg:79-80]().
* `apple`: `thinc-apple-ops` for M-series chip optimization [setup.cfg:119-120]().
* `ja`, `ko`, `th`: Language-specific segmenter dependencies (e.g., `sudachipy`, `natto-py`) [setup.cfg:121-128]().

Title: "Dependency Flow from Build to Runtime"
```mermaid
graph TD
    subgraph "Build Phase"
        B1["cython"]
        B2["numpy"]
        B3["thinc (headers)"]
    end

    subgraph "Installation Phase"
        R1["spacy-legacy"]
        R2["srsly"]
        R3["catalogue"]
        R4["pydantic"]
    end

    subgraph "Runtime Phase"
        E1["cupy (Optional GPU)"]
        E2["spacy-lookups-data (Optional)"]
    end

    B1 & B2 & B3 -->|"Required for setup.py"| Build["spacy binary extensions"]
    Build -->|"Packaged into"| Wheel["Wheel Distribution"]
    Wheel -->|"Requires"| R1 & R2 & R3 & R4
    R1 & R2 & R3 & R4 -.->|"May trigger"| E1 & E2
```

Sources: [pyproject.toml:1-11](), [setup.cfg:31-128](), [requirements.txt:1-40](), [spacy/tests/package/test_requirements.py:5-91]()

---

## Build Configuration Files

### setup.py
The primary entry point for the build process. It contains logic for:
* **Git Info**: `write_git_info_py` captures the commit hash [setup.py:116-158]().
* **Cleaning**: The `clean` function deletes `.so`, `.cpp`, and `.html` files [setup.py:160-165]().
* **Extension Setup**: Iterates through `MOD_NAMES` to create `Extension` objects [setup.py:197-206]().

### setup.cfg
Contains static metadata and package options [setup.cfg:1-148]().
* **Metadata**: Title, version, license (MIT), and long description from README [setup.cfg:1-30]().
* **Entry Points**: Defines the `spacy` CLI command via `spacy.cli:setup_cli` [setup.cfg:72-74]().
* **Tool Config**: Configures `pytest`, `mypy`, and library versions [setup.cfg:135-148]().

### pyproject.toml
Defines the build system backend (`setuptools.build_meta`) [pyproject.toml:11]() and provides configuration for `cibuildwheel` [pyproject.toml:13-63]().
* **cibuildwheel**: Sets up the environment for multi-platform wheel generation, including `before-build` steps to install requirements and clean the environment [pyproject.toml:29](). It also specifies platform images for `manylinux` and `musllinux` [pyproject.toml:39-54]().

### Makefile
A utility for local development [Makefile:1-64]().
* `$(VENV)/bin/pex`: Creates a virtual environment and installs `pip`, `setuptools`, `pex`, and `wheel` [Makefile:49-53]().
* `test`: Runs the test suite using `pytest.pex` [Makefile:56-58]().
* `clean`: Wipes the environment, build artifacts, and calls `setup.py clean` [Makefile:60-64]().

Sources: [setup.py:1-219](), [setup.cfg:1-148](), [pyproject.toml:1-63](), [Makefile:1-64]()

---

# Page: Model Packaging

# Model Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/cli/convert.py](spacy/cli/convert.py)
- [spacy/cli/download.py](spacy/cli/download.py)
- [spacy/cli/evaluate.py](spacy/cli/evaluate.py)
- [spacy/cli/info.py](spacy/cli/info.py)
- [spacy/cli/init_config.py](spacy/cli/init_config.py)
- [spacy/cli/package.py](spacy/cli/package.py)
- [spacy/cli/profile.py](spacy/cli/profile.py)
- [spacy/cli/templates/quickstart_training.jinja](spacy/cli/templates/quickstart_training.jinja)
- [spacy/cli/validate.py](spacy/cli/validate.py)
- [spacy/default_config.cfg](spacy/default_config.cfg)
- [spacy/pipeline/_edit_tree_internals/schemas.py](spacy/pipeline/_edit_tree_internals/schemas.py)
- [spacy/schemas.py](spacy/schemas.py)
- [spacy/tests/pipeline/test_initialize.py](spacy/tests/pipeline/test_initialize.py)
- [spacy/tests/pipeline/test_pipe_factories.py](spacy/tests/pipeline/test_pipe_factories.py)
- [spacy/tests/serialize/test_serialize_config.py](spacy/tests/serialize/test_serialize_config.py)
- [spacy/tests/test_misc.py](spacy/tests/test_misc.py)

</details>



## Purpose and Scope

This document covers the model packaging system in spaCy, which transforms trained pipeline artifacts into distributable Python packages. Model packaging converts the output of `spacy train` (model files, configuration, vocabulary) into a standard Python package that can be installed via `pip` and loaded with `spacy.load()`.

For information about the build system and compilation process, see [Build System](#5.1). For CI/CD automation and release workflows, see [CI/CD Pipeline](#5.3). For training models before packaging, see [Training Workflow](#4.3).

## Package Architecture

The packaging system converts trained model artifacts into a structured Python package with metadata, dependencies, and entry points.

**Package Structure Flow**

```mermaid
graph TB
    subgraph "Input: Trained Model Directory"
        [ModelDir] --> [Config]
        [ModelDir] --> [Vocab]
        [ModelDir] --> [Weights]
        [ModelDir] --> [MetaIn]
        
        [ModelDir]["Model Directory (spacy train output)"]
        [Config]["config.cfg"]
        [Vocab]["vocab/"]
        [Weights]["*.bin files"]
        [MetaIn]["meta.json"]
    end
    
    subgraph "Packaging Process"
        [PackageFunc]["package()<br/>spacy/cli/package.py"]
        [GetMeta]["get_meta()<br/>spacy/cli/package.py"]
        [GenReadme]["generate_readme()<br/>spacy/cli/package.py"]
        [GetDeps]["get_third_party_dependencies()<br/>spacy/cli/package.py"]
    end
    
    subgraph "Output: Python Package"
        [PkgDir]["lang_name-version/"]
        [SetupPy]["setup.py"]
        [MetaOut]["meta.json"]
        [InitPy]["lang_name/__init__.py"]
        [ModelData]["lang_name/lang_name-version/"]
        [Readme]["README.md"]
        [Manifest]["MANIFEST.in"]
    end
    
    subgraph "Distribution Artifacts"
        [Sdist]["*.tar.gz (sdist)"]
        [Wheel]["*.whl (wheel)"]
    end
    
    [ModelDir] --> [PackageFunc]
    [Config] --> [GetMeta]
    [MetaIn] --> [GetMeta]
    
    [PackageFunc] --> [GetMeta]
    [PackageFunc] --> [GenReadme]
    [PackageFunc] --> [GetDeps]
    
    [GetMeta] --> [MetaOut]
    [GenReadme] --> [Readme]
    [PackageFunc] --> [SetupPy]
    [PackageFunc] --> [InitPy]
    [PackageFunc] --> [Manifest]
    
    [PkgDir] --> [Sdist]
    [PkgDir] --> [Wheel]
```

Sources: [spacy/cli/package.py:109-122](), [spacy/cli/package.py:263-270](), [spacy/cli/package.py:340-345](), [spacy/cli/package.py:400-405]()

## The spacy package Command

The `package_cli()` function provides the command-line interface for packaging models.

**Command Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_dir` | Path | Directory containing trained pipeline data |
| `output_dir` | Path | Parent directory for output package |
| `--code` | str | Comma-separated paths to Python files with custom code |
| `--meta-path` | Path | Path to custom `meta.json` file |
| `--create-meta` | bool | Create `meta.json` interactively |
| `--name` | str | Override package name |
| `--version` | str | Override package version |
| `--build` | str | Formats to build: "sdist", "wheel", or both |
| `--force` | bool | Overwrite existing output |
| `--require-parent` | bool | Include parent package (spaCy) in requirements |

Sources: [spacy/cli/package.py:21-75]()

**Example Usage:**

```bash
# Basic packaging
python -m spacy package ./model ./packages

# With custom code and wheel distribution
python -m spacy package ./model ./packages --code custom.py --build sdist,wheel

# Override metadata
python -m spacy package ./model ./packages --name my_model --version 1.0.0
```

Sources: [spacy/cli/package.py:76-90]()

## Package Metadata Schema

The `ModelMetaSchema` defines required and optional metadata fields for packaged models. Validation is performed using the `validate` helper which wraps Pydantic [spacy/schemas.py:54-70]().

**Metadata Structure**

```mermaid
graph LR
    subgraph "ModelMetaSchema"
        [Required]["Required Fields: lang, name, version"]
        [Optional]["Optional Fields: description, author, email, url, license"]
        [Technical]["Technical Fields: spacy_version, parent_package, requirements"]
        [Pipeline]["Pipeline Info: pipeline, components, labels"]
        [Training]["Training Data: sources, vectors, performance"]
    end
    
    subgraph "Generation"
        [GetMetaFunc]["get_meta()<br/>spacy/cli/package.py"]
        [LoadModel]["util.load_model_from_path()"]
        [GetDepsFunc]["get_third_party_dependencies()"]
    end
    
    subgraph "Validation"
        [ValidateFunc]["validate()<br/>spacy/schemas.py"]
        [ModelMetaSchema]["ModelMetaSchema class"]
    end
    
    [LoadModel] --> [GetMetaFunc]
    [GetDepsFunc] --> [GetMetaFunc]
    [GetMetaFunc] --> [ValidateFunc]
    [ModelMetaSchema] --> [ValidateFunc]
```

**Required Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `lang` | str | Two-letter language code (e.g., "en") |
| `name` | str | Model name |
| `version` | str | Model version (semver format) |
| `spacy_version` | str | Compatible spaCy version range |

Sources: [spacy/schemas.py:54-70](), [spacy/cli/package.py:340-374]()

## Dependency Management

The packaging system automatically detects third-party dependencies from the pipeline configuration by inspecting registered functions.

**Dependency Detection Flow**

```mermaid
graph TD
    [Config] --> [GetDeps]
    
    [Config]["config.cfg (Pipeline Config)"]
    [GetDeps]["get_third_party_dependencies()<br/>spacy/cli/package.py"]
    
    subgraph "Resolution"
        [GetDeps] --> [WalkDict]
        [WalkDict] --> [FindRegistry]
        [FindRegistry] --> [GetModule]
        
        [WalkDict]["util.walk_dict()"]
        [FindRegistry]["util.registry.find()"]
        [GetModule]["func_info.get('module')"]
    end
    
    subgraph "Distribution Lookup"
        [GetModule] --> [PkgDist]
        [PkgDist] --> [GetVersion]
        
        [PkgDist]["util.packages_distributions()"]
        [GetVersion]["util.get_package_version()"]
    end
    
    [GetVersion] --> [Result]
    [Result]["requirements list<br/>['package>=x.y.0']"]
```

The dependency detection process:

1. **Registry Traversal**: Walks through `nlp` and `components` sections of config to find all `@registry` references.
2. **Module Resolution**: Uses `util.registry.find()` to locate the registered function and extract its module [spacy/cli/package.py:280-290]().
3. **Package Mapping**: Maps Python modules to their distribution packages using `importlib_metadata` [spacy/cli/package.py:295-305]().
4. **Filtering**: Excludes core packages (`spacy`, `thinc`, `srsly`, etc.) and packages already in meta [spacy/cli/package.py:310-318]().

Sources: [spacy/cli/package.py:263-320](), [spacy/compat.py:10-10]()

## Package Structure Generation

The `package()` function orchestrates the creation of the package directory structure.

**Generated Package Layout**

```
output_dir/
└── lang_name-version/              # Main package directory
    ├── setup.py                    # Installation script (TEMPLATE_SETUP)
    ├── MANIFEST.in                 # Packaging manifest (TEMPLATE_MANIFEST)
    ├── meta.json                   # Package metadata
    ├── README.md                   # Generated documentation
    └── lang_name/                  # Python package
        ├── __init__.py             # Package entry point (TEMPLATE_INIT)
        └── lang_name-version/      # Model data
            ├── config.cfg          # Pipeline configuration
            ├── meta.json           # Model metadata
            ├── vocab/             # Vocabulary files
            └── *.bin              # Component weights
```

**Package Components**

```mermaid
graph TB
    subgraph "Templates"
        [TplSetup]["TEMPLATE_SETUP<br/>package.py"]
        [TplManifest]["TEMPLATE_MANIFEST<br/>package.py"]
        [TplInit]["TEMPLATE_INIT<br/>package.py"]
    end
    
    subgraph "Generated Files"
        [SetupPy]["setup.py"]
        [ManifestIn]["MANIFEST.in"]
        [InitPy]["__init__.py"]
        [MetaJson]["meta.json"]
        [ReadmeMd]["README.md"]
    end
    
    subgraph "File Creation"
        [CreateFile]["create_file()<br/>package.py"]
        [GenReadme]["generate_readme()<br/>package.py"]
    end
    
    [TplSetup] --> [SetupPy]
    [TplManifest] --> [ManifestIn]
    [TplInit] --> [InitPy]
    
    [GenReadme] --> [ReadmeMd]
    [CreateFile] --> [SetupPy]
    [CreateFile] --> [ManifestIn]
    [CreateFile] --> [InitPy]
    [CreateFile] --> [ReadmeMd]
```

Sources: [spacy/cli/package.py:515-555](), [spacy/cli/package.py:570-613](), [spacy/cli/package.py:400-444]()

## Custom Code Integration

The packaging system supports including custom Python code (registered functions) in the package via the `--code` flag.

**Implementation Logic:**
1. **Verification**: The system imports the file temporarily to verify that the registered functions are valid [spacy/cli/package.py:148-150]().
2. **Inclusion**: The files are copied into the top-level package directory [spacy/cli/package.py:188-198]().
3. **Registration**: The generated `__init__.py` imports these modules so that custom components are registered when the model is loaded [spacy/cli/package.py:602-613]().

Sources: [spacy/cli/package.py:145-152](), [spacy/cli/package.py:188-198]()

## Distribution Format Generation

The packaging system can generate both source distributions (sdist) and binary wheels.

**Build Execution:**

1. **Check for build package**: Verifies `python-build` or the `wheel` package is installed [spacy/cli/package.py:127-131]().
2. **Create sdist**: Runs `python -m build . --sdist` in the package directory [spacy/cli/package.py:205-215]().
3. **Create wheel**: Runs `python -m build . --wheel` in the package directory [spacy/cli/package.py:220-235]().

**Distribution Formats:**

| Format | Suffix | Description |
|--------|--------|-------------|
| Source Distribution | `.tar.gz` | Contains source code, requires compilation at install time |
| Wheel | `-py3-none-any.whl` | Pre-built binary, platform-independent for pure Python |

Sources: [spacy/cli/package.py:200-241](), [spacy/cli/_util.py:18-18]()

## Package Name Validation

The packaging system validates package names to ensure they conform to Python package standards (PEP 426) and can be imported as Python modules.

**Validation Rules:**
* Must be a valid Python identifier [spacy/cli/package.py:167-175]().
* Must match the PEP 426 permitted package name regex: `^([A-Z0-9]|[A-Z0-9][A-Z0-9._-]*[A-Z0-9])$` [spacy/cli/package.py:507-512]().

Sources: [spacy/cli/package.py:507-512](), [spacy/cli/package.py:167-184]()

## Installation and Loading

Once packaged, models can be installed and loaded like any Python package. The `spacy download` command automates the fetching of these packages from the Explosion model repository [spacy/cli/download.py:57-101]().

**Installation Flow**

```mermaid
graph LR
    subgraph "Package Distribution"
        [PyPI]["PyPI Registry"]
        [LocalWheel]["Local Wheel"]
        [GitHub]["GitHub Release"]
    end
    
    subgraph "Package Installation"
        [PipInstall]["pip install"]
        [EntryPoint]["spacy_models entry point"]
    end
    
    subgraph "Model Loading"
        [LoadByName]["spacy.load('name')"]
        [GetPath]["util.get_package_path()"]
        [LoadInit]["load_model_from_init_py()"]
    end
    
    [PyPI] --> [PipInstall]
    [LocalWheel] --> [PipInstall]
    [GitHub] --> [PipInstall]
    
    [PipInstall] --> [EntryPoint]
    [EntryPoint] --> [LoadByName]
    [LoadByName] --> [GetPath]
    [GetPath] --> [LoadInit]
```

Sources: [spacy/cli/package.py:515-591](), [spacy/cli/download.py:99-101](), [spacy/cli/info.py:126-133]()

## Error Handling and Validation

The packaging system includes comprehensive validation at multiple stages.

**Validation Points:**

| Stage | Check | Location |
|-------|-------|----------|
| Input validation | Paths exist, `meta.json` present | [spacy/cli/package.py:138-158]() |
| Name validation | Valid identifier, PEP 426 compliant | [spacy/cli/package.py:166-184]() |
| Build check | `build` module available for wheels | [spacy/cli/package.py:127-131]() |
| Import verification | Custom code imports successfully | [spacy/cli/package.py:145-152]() |

Sources: [spacy/cli/package.py:109-241](), [spacy/cli/package.py:507-512]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/spacy_universe_alert.py](.github/spacy_universe_alert.py)
- [.github/workflows/cibuildwheel.yml](.github/workflows/cibuildwheel.yml)
- [.github/workflows/explosionbot.yml](.github/workflows/explosionbot.yml)
- [.github/workflows/issue-manager.yml](.github/workflows/issue-manager.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/spacy_universe_alert.yml](.github/workflows/spacy_universe_alert.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/universe_validation.yml](.github/workflows/universe_validation.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [spacy/about.py](spacy/about.py)
- [spacy/compat.py](spacy/compat.py)
- [spacy/tests/vocab_vectors/test_vocab_api.py](spacy/tests/vocab_vectors/test_vocab_api.py)

</details>



This document describes spaCy's automated Continuous Integration and Continuous Deployment (CI/CD) infrastructure. It covers the GitHub Actions workflows that build multi-platform wheels, the `cibuildwheel` configuration that orchestrates cross-platform compilation, the build scripts that compile Cython extensions, and the release process.

## Overview

spaCy's CI/CD pipeline automates the creation of platform-specific wheels containing compiled Cython extensions for Windows, macOS, and Linux across multiple Python versions. The pipeline is triggered by git tags matching specific patterns and produces distributable wheel files that are uploaded to GitHub releases and optionally published to PyPI.

**Sources:** [.github/workflows/cibuildwheel.yml:1-22](), [setup.cfg:9-26]()

## Build Trigger Mechanism

### Git Tag-Based Triggering

The build workflow activates when tags matching specific patterns are pushed to the repository. The workflow responds to two tag patterns:

| Tag Pattern | Purpose | Example |
|-------------|---------|---------|
| `release-v[0-9]+.[0-9]+.[0-9]+**` | Official releases | `release-v3.8.16` |
| `prerelease-v[0-9]+.[0-9]+.[0-9]+**` | Pre-release builds | `prerelease-v3.9.0rc1` |

The workflow file `.github/workflows/cibuildwheel.yml` uses GitHub Actions' event syntax to filter push events:

Title: Build Trigger Logic
```mermaid
flowchart TB
    GitPush["Git Push Event"]
    TagCheck{"Tag Pattern<br/>Match?"}
    BuildTrigger["Trigger<br/>build_wheels Job"]
    Ignore["Ignore Event"]
    
    GitPush --> TagCheck
    TagCheck -->|"release-v*<br/>or<br/>prerelease-v*"| BuildTrigger
    TagCheck -->|"No Match"| Ignore
    
    BuildTrigger --> ExternalWorkflow["explosion/gha-cibuildwheel<br/>@main"]
```

The workflow delegates to an external reusable workflow hosted in the `explosion/gha-cibuildwheel` repository, passing configuration parameters:

- `wheel-name-pattern: "spacy-*.whl"` - Identifies spaCy wheel files [ .github/workflows/cibuildwheel.yml:20]()
- `pure-python: false` - Indicates compiled extensions are present [ .github/workflows/cibuildwheel.yml:21]()

**Sources:** [.github/workflows/cibuildwheel.yml:3-21]()

## Cibuildwheel Configuration

### Platform Matrix

The `pyproject.toml` file contains the `[tool.cibuildwheel]` section that defines the multi-platform build matrix:

Title: Cibuildwheel Matrix Configuration
```mermaid
graph TB
    subgraph "Build Configuration"
        ConfigRoot["[tool.cibuildwheel]"]
        BuildPattern["build = '*'"]
        SkipPattern["skip = 'cp39* *-win32 *i686*<br/>cp3??t-* *cp310-win_arm64'"]
    end
    
    subgraph "Platform-Specific Overrides"
        Linux["[tool.cibuildwheel.linux]<br/>auditwheel repair"]
        MacOS["[tool.cibuildwheel.macos]<br/>delocate-wheel"]
        Windows["[tool.cibuildwheel.windows]"]
    end
    
    subgraph "Container Images"
        Manylinux["manylinux_2_28<br/>x86_64/aarch64"]
        Musllinux["musllinux_1_2<br/>x86_64/aarch64"]
    end
    
    ConfigRoot --> BuildPattern
    ConfigRoot --> SkipPattern
    ConfigRoot --> Linux
    ConfigRoot --> MacOS
    ConfigRoot --> Windows
    
    Linux --> Manylinux
    Linux --> Musllinux
```

The skip pattern excludes:
- Python 3.9 builds (`cp39*`) [pyproject.toml:15]()
- 32-bit Windows builds (`*-win32`) [pyproject.toml:15]()
- 32-bit Linux builds (`*i686*`) [pyproject.toml:15]()
- Free-threaded Python builds (`cp3??t-*`) [pyproject.toml:15]()
- Windows ARM64 Python 3.10 (`*cp310-win_arm64`) [pyproject.toml:15]()

Note that for modern builds, `manylinux_2_28` is used for `x86_64` and `aarch64` to support `numpy >= 2.3` [pyproject.toml:39-43]().

**Sources:** [pyproject.toml:13-62]()

### Build Environment Configuration

| Configuration Key | Value | Purpose |
|-------------------|-------|---------|
| `archs` | `["native"]` | Build for native architecture [pyproject.toml:18]() |
| `dependency-versions` | `"pinned"` | Use exact dependency versions [pyproject.toml:22]() |
| `environment` | `{ PIP_CONSTRAINT = "build-constraints.txt" }` | Apply version constraints [pyproject.toml:23]() |
| `container-engine` | `"docker"` | Use Docker for Linux builds [pyproject.toml:37]() |

The `before-all` hook installs Rust (required for some dependencies):
`curl https://sh.rustup.rs -sSf | sh -s -- -y --profile minimal --default-toolchain stable` [pyproject.toml:28]()

The `before-build` hook prepares the build environment:
`pip install -r requirements.txt && python setup.py clean` [pyproject.toml:29]()

**Sources:** [pyproject.toml:18-37]()

## Build Orchestration

### Setup.py Build Flow

The `setup.py` script orchestrates the complete build process:

Title: setup.py Build Sequence
```mermaid
flowchart TD
    Entry["setup_package()"]
    GitInfo["write_git_info_py()<br/>Generate spacy/git_info.py"]
    ReadAbout["Read spacy/about.py<br/>Extract __version__"]
    CopyFiles["Copy Files<br/>setup.cfg/pyproject.toml/requirements.txt"]
    
    DefineModules["Define MOD_NAMES List<br/>70 Cython modules"]
    CreateExtensions["Create Extension Objects<br/>with include_dirs"]
    Cythonize["cythonize()<br/>*.pyx → *.cpp"]
    Setup["setup()<br/>setuptools entry point"]
    
    Entry --> GitInfo
    GitInfo --> ReadAbout
    ReadAbout --> CopyFiles
    CopyFiles --> DefineModules
    DefineModules --> CreateExtensions
    CreateExtensions --> Cythonize
    Cythonize --> Setup
    
    subgraph "Extension Configuration"
        IncludeDirs["include_dirs:<br/>numpy.get_include()<br/>get_path('include')"]
        CompileOpts["COMPILE_OPTIONS:<br/>msvc: /Ox /EHsc<br/>gcc: -O2 -Wno-strict-prototypes"]
        LinkOpts["LINK_OPTIONS:<br/>-std=c++11"]
    end
    
    CreateExtensions -.-> IncludeDirs
    CreateExtensions -.-> CompileOpts
    CreateExtensions -.-> LinkOpts
```

**Sources:** [setup.py:167-221]()

### Git Version Embedding

The `write_git_info_py()` function captures the current git commit hash and embeds it in the build:

Title: write_git_info_py Logic
```mermaid
flowchart LR
    CheckGit{".git<br/>Directory<br/>Exists?"}
    RunGitCmd["git rev-parse<br/>--short HEAD"]
    ReadExisting["Read Existing<br/>spacy/git_info.py"]
    UseUnknown["git_version =<br/>'Unknown'"]
    WriteFile["Write<br/>spacy/git_info.py<br/>GIT_VERSION = '...'"]
    
    CheckGit -->|Yes| RunGitCmd
    CheckGit -->|No, Source Dist| ReadExisting
    CheckGit -->|No, Fresh| UseUnknown
    
    RunGitCmd --> WriteFile
    ReadExisting --> WriteFile
    UseUnknown --> WriteFile
```

This allows the installed package to report its exact build commit via `spacy.git_info.GIT_VERSION` [setup.py:151]().

**Sources:** [setup.py:116-158]()

### Cython Module Compilation

The build compiles 70 Cython modules defined in the `MOD_NAMES` list [setup.py:24-70](). Each module is converted from `.pyx` source to C++ and then compiled into a platform-specific binary.

| Module Category | Examples |
|-----------------|----------|
| Core Structures | `spacy.vocab`, `spacy.strings`, `spacy.lexeme` |
| Tokens | `spacy.tokens.doc`, `spacy.tokens.span`, `spacy.tokens.token` |
| Pipeline Components | `spacy.pipeline.dep_parser`, `spacy.pipeline.ner`, `spacy.pipeline.tagger` |
| Matchers | `spacy.matcher.matcher`, `spacy.matcher.phrasematcher` |

**Sources:** [setup.py:24-70]()

### Compiler Configuration

The `build_ext_subclass` class customizes compilation options based on the detected compiler [setup.py:105-111]().

Title: Compiler Option Selection
```mermaid
graph TD
    BuildExt["build_ext_subclass"]
    DetectCompiler["Detect self.compiler.compiler_type"]
    
    MSVC["MSVC<br/>compile: /Ox /EHsc<br/>link: -std=c++11"]
    MinGW["mingw32<br/>compile: -O2 -Wno-strict-prototypes<br/>link: -std=c++11"]
    Other["Other (GCC/Clang)<br/>compile: -O2 -Wno-strict-prototypes<br/>link: -std=c++11"]
    
    ParallelJobs["Check SPACY_NUM_BUILD_JOBS<br/>Environment Variable"]
    SetParallel["self.parallel = N"]
    
    BuildExt --> DetectCompiler
    BuildExt --> ParallelJobs
    
    DetectCompiler --> MSVC
    DetectCompiler --> MinGW
    DetectCompiler --> Other
    
    ParallelJobs -->|Set| SetParallel
```

The environment variable `SPACY_NUM_BUILD_JOBS` controls parallel compilation [setup.py:107-108]().

**Sources:** [setup.py:71-111]()

## Build Dependencies

### Build-System Requirements

The `pyproject.toml` file specifies dependencies required during wheel building [pyproject.toml:1-11]().

Title: Build-Time Dependency Graph
```mermaid
graph TB
    subgraph "Build System Requirements"
        BuildReqs["[build-system]<br/>requires = [...]"]
        Setuptools["setuptools"]
        Cython["cython>=3.0,<4.0"]
        NumPy["numpy>=2.0.0,<3.0.0"]
    end
    
    subgraph "Cython Extensions"
        Cymem["cymem>=2.0.2,<2.1.0<br/>Memory pools"]
        Preshed["preshed>=3.0.2,<3.1.0<br/>Hash tables"]
        Murmurhash["murmurhash>=0.28.0,<1.1.0<br/>String hashing"]
        Thinc["thinc>=8.3.12,<8.4.0<br/>ML framework"]
    end
    
    BuildReqs --> Setuptools
    BuildReqs --> Cython
    BuildReqs --> NumPy
    BuildReqs --> Cymem
    BuildReqs --> Preshed
    BuildReqs --> Murmurhash
    BuildReqs --> Thinc
```

**Sources:** [pyproject.toml:1-11](), [setup.py:181-184]()

## Validation and Tests

### Automated Testing

The `tests.yml` workflow runs on every push and pull request [ .github/workflows/tests.yml:3-21](). It validates the codebase across multiple OS and Python versions [ .github/workflows/tests.yml:53-54]().

**Key Steps:**
1. **Validation:** Runs `ruff format` and `ruff check` [ .github/workflows/tests.yml:39-45]().
2. **Mypy:** Static type checking [ .github/workflows/tests.yml:76-78]().
3. **Sdist Install:** Builds a source distribution, uninstalls local code, and installs from the sdist to ensure package integrity [ .github/workflows/tests.yml:72-96]().
4. **CLI Tests:** Validates `spacy download`, `spacy train`, and `spacy assemble` commands [ .github/workflows/tests.yml:101-152]().
5. **Pytest:** Runs the full test suite [ .github/workflows/tests.yml:158-167]().

**Sources:** [.github/workflows/tests.yml:25-167]()

### Dependency Consistency

Dependency definitions are maintained across multiple files to support different installation and build contexts:
- `requirements.txt`: Development and testing dependencies [requirements.txt:1-37]().
- `setup.cfg`: Runtime and build-time requirements for legacy setuptools [setup.cfg:37-70]().
- `pyproject.toml`: Modern build-system requirements [pyproject.toml:1-10]().

**Sources:** [requirements.txt:1-37](), [setup.cfg:37-70](), [pyproject.toml:1-10]()

## Release and Publishing

### GitHub Release Attachment

After building, wheels are automatically attached to the GitHub release. The workflow uses `contents: write` permission to upload artifacts [ .github/workflows/cibuildwheel.yml:17]().

### Smoke and Upgrade Testing

Before final release, the pipeline performs automated smoke tests [ .github/workflows/cibuildwheel.yml:25-64]() and upgrade tests [ .github/workflows/cibuildwheel.yml:66-114]().

Title: Release Validation Flow
```mermaid
flowchart TD
    BuildWheels["build_wheels Job"]
    SmokeTest["Smoke Test<br/>(Install + Model Load)"]
    UpgradeTest["Upgrade Test<br/>(Prev Version -> New Version)"]
    
    BuildWheels --> SmokeTest
    BuildWheels --> UpgradeTest
    
    subgraph "Smoke Test Detail"
        InstallWheel["pip install spacy-*.whl"]
        VerifyImport["python -c 'import spacy'"]
        LoadModel["python -m spacy download en_core_web_sm"]
    end
    
    subgraph "Upgrade Test Detail"
        InstallOld["pip install spacy<new_version"]
        UpgradeNew["pip install spacy-*.whl"]
        CheckModel["Verify model still loads"]
    end
    
    SmokeTest --- InstallWheel
    UpgradeTest --- InstallOld
```

**Sources:** [.github/workflows/cibuildwheel.yml:25-114]()

## Version Management

The package version is defined in `spacy/about.py` [spacy/about.py:3]().

```python
__version__ = "3.8.16"
```

This version string is read by `setup.py` [setup.py:172-174]() and used to tag the build artifacts.

**Sources:** [spacy/about.py:1-5](), [setup.py:172-174]()

---

# Page: Extension & Community

# Extension & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/contributors/bodak.md](.github/contributors/bodak.md)
- [.github/contributors/hlasse.md](.github/contributors/hlasse.md)
- [.github/contributors/mariosasko.md](.github/contributors/mariosasko.md)
- [.github/contributors/meghanabhange.md](.github/contributors/meghanabhange.md)
- [.github/contributors/philipvollet.md](.github/contributors/philipvollet.md)
- [.github/contributors/shigapov.md](.github/contributors/shigapov.md)
- [.github/contributors/zaibacu.md](.github/contributors/zaibacu.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/util.py](spacy/util.py)
- [website/UNIVERSE.md](website/UNIVERSE.md)
- [website/docs/api/large-language-models.mdx](website/docs/api/large-language-models.mdx)
- [website/docs/usage/101/_vectors-similarity.mdx](website/docs/usage/101/_vectors-similarity.mdx)
- [website/docs/usage/large-language-models.mdx](website/docs/usage/large-language-models.mdx)
- [website/docs/usage/processing-pipelines.mdx](website/docs/usage/processing-pipelines.mdx)
- [website/docs/usage/spacy-101.mdx](website/docs/usage/spacy-101.mdx)
- [website/meta/universe.json](website/meta/universe.json)
- [website/pages/index.tsx](website/pages/index.tsx)
- [website/src/components/main.js](website/src/components/main.js)
- [website/src/components/title.js](website/src/components/title.js)
- [website/src/styles/title.module.sass](website/src/styles/title.module.sass)
- [website/src/templates/docs.js](website/src/templates/docs.js)
- [website/src/templates/universe.js](website/src/templates/universe.js)

</details>



This page covers spaCy's extensibility mechanisms and community ecosystem. It explains how developers can extend spaCy's functionality through custom components, custom attributes, and the registry system, as well as how to participate in the spaCy community through the Universe catalog and contributions.

For information about building and distributing models, see [Build & Distribution](#5).

## Overview

spaCy provides three primary extension mechanisms to customize behavior without modifying the core library:

1.  **Component Registration**: Register custom pipeline components using `@Language.factory` or `@Language.component` decorators [spacy/language.py:1008-1065]().
2.  **Registry System**: Centralized registration of functions, architectures, and other resources via `spacy.util.registry` [spacy/util.py:181-209]().
3.  **Custom Attributes**: Extend `Doc`, `Span`, and `Token` objects with custom properties via the `Underscore` class [spacy/language.py:57]().

The spaCy Universe serves as a catalog for discovering and sharing these community extensions, plugins, and resources [website/meta/universe.json:1-90]().

## Extension System

The extension system allows users to integrate custom logic into the spaCy pipeline. For details, see [Extension System](#6.1).

### Component Registration
spaCy uses a decorator-based system to register components. The `@Language.factory` decorator is used for stateful components that require configuration, while `@Language.component` is for simple, stateless functions [spacy/language.py:1008-1065](). Registered factories are stored in `Language.factories` [spacy/language.py:153]().

### Custom Attributes
Users can add data to `Doc`, `Token`, and `Span` objects using the `set_extension` method. These attributes are accessed through the `._` property [spacy/language.py:57]().

```python
from spacy.tokens import Doc
# Check if extension exists before setting
if not Doc.has_extension("my_attr"):
    Doc.set_extension("my_attr", default=None)
```
Sources: [spacy/language.py:57](), [spacy/language.py:1008-1065]()

### Large Language Models (LLMs)
The `spacy-llm` package provides a specialized extension for integrating LLMs into pipelines. It uses the `LLMWrapper` class [website/docs/api/large-language-models.mdx:19-26]() and specific factories like `llm_ner` or `llm_textcat` [website/docs/api/large-language-models.mdx:22-24]().

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **LLM Component** | `LLMWrapper` | Main class for LLM integration [website/docs/api/large-language-models.mdx:19]() |
| **NER Factory** | `llm_ner` | Factory for LLM-based Named Entity Recognition [website/docs/api/large-language-models.mdx:22]() |
| **Task Registry** | `@llm_tasks` | Registry for defining LLM prompting/parsing [website/docs/usage/large-language-models.mdx:106]() |

Sources: [website/docs/api/large-language-models.mdx:12-26](), [website/docs/usage/large-language-models.mdx:95-112]()

## spaCy Universe

The spaCy Universe is a curated catalog of community-contributed projects, including standalone packages, plugins, and educational materials. For details, see [spaCy Universe](#6.2).

### universe.json Structure
The catalog is maintained in `website/meta/universe.json`, which defines project metadata such as `id`, `title`, `slogan`, and `github` repository [website/meta/universe.json:1-90]().

**Bridge: Universe Metadata to Code Execution**
This diagram shows how a project listed in the Universe (like `TeNs`) maps to actual code integration via `nlp.add_pipe`.

```mermaid
graph TD
    subgraph "Universe Entry (universe.json)"
        U_ID["id: 'TeNs'"]
        U_PIP["pip: 'temporal-normalization-spacy'"]
        U_CODE["code_example"]
    end

    subgraph "Code Implementation Space"
        ADD_PIPE["nlp.add_pipe('temporal_normalization')"]
        REG_COMP["create_normalized_component"]
        DOC_EXT["doc._.time_series"]
    end

    U_ID --> ADD_PIPE
    U_CODE --> ADD_PIPE
    ADD_PIPE --> REG_COMP
    REG_COMP --> DOC_EXT
```
Sources: [website/meta/universe.json:4-51](), [website/meta/universe.json:73-90]()

## Contribution Guidelines

spaCy is open-source and welcomes contributions. For details, see [Contribution Guidelines](#6.3).

### Getting Started
Contributors are encouraged to search existing issues before reporting new bugs [CONTRIBUTING.md:18-25](). The `help wanted (easy)` label is used for issues suitable for new contributors [CONTRIBUTING.md:79-86]().

### Development Requirements
To contribute code, users must fork the repository and build spaCy from source [CONTRIBUTING.md:130-131](). All pull requests must follow the project's checklist, confirming the right to submit under the MIT license and ensuring tests pass [CONTRIBUTING.md:12-13]().

### Contributor Agreement
Contributors must sign the spaCy Contributor Agreement (SCA). This is done by adding a markdown file to the `.github/contributors/` directory [.github/contributors/shigapov.md:1-14](). 

**Bridge: Contribution Workflow**
This diagram maps the contribution process to specific file-based entities in the repository.

```mermaid
graph LR
    subgraph "Issue Tracking"
        ISSUE["GitHub Issue"]
        LABEL["'help wanted (easy)'"]
    end

    subgraph "Submission Files"
        SCA[".github/contributors/username.md"]
        PR_TEMP[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph "CI/CD & Review"
        TEST["pytest"]
        CONV["Code Conventions"]
    end

    ISSUE --> LABEL
    LABEL --> SCA
    SCA --> PR_TEMP
    PR_TEMP --> TEST
    TEST --> CONV
```
Sources: [CONTRIBUTING.md:79-86](), [.github/contributors/shigapov.md:1-14](), [CONTRIBUTING.md:12-13]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/pipeline/functions.py](spacy/pipeline/functions.py)
- [spacy/tests/doc/test_underscore.py](spacy/tests/doc/test_underscore.py)
- [spacy/tests/pipeline/test_functions.py](spacy/tests/pipeline/test_functions.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tokens/underscore.py](spacy/tokens/underscore.py)
- [spacy/util.py](spacy/util.py)

</details>



## Purpose and Scope

This document covers spaCy's extension mechanisms that allow users to customize and extend the library without modifying the core codebase. The extension system consists of three main areas:

1.  **Component Registration**: Registering custom pipeline components via decorators.
2.  **Attribute Extensions**: Adding custom properties to `Doc`, `Span`, and `Token` objects.
3.  **Registry System**: Central registration for architectures, scorers, and other functions.

For information about creating and training specific pipeline components (parser, NER, etc.), see [Pipeline Components](). For configuration and training workflows, see [Configuration System]().

## Architecture Overview

The extension system bridges user-defined code with the internal `Language` pipeline and data structures.

### Extension System Data Flow
Title: Extension System Data Flow
```mermaid
graph TB
    subgraph "User Code Space"
        CustomComponent["Custom Component<br/>@Language.factory"]
        CustomAttr["Custom Attributes<br/>Doc.set_extension()"]
        CustomArch["Custom Architecture<br/>@registry.architectures"]
    end
    
    subgraph "Code Entity Space: Registration"
        Registry["spacy.util.registry<br/>Central Registry"]
        FactoryMeta["spacy.language.FactoryMeta<br/>Component Metadata"]
        Underscore["spacy.tokens.underscore.Underscore<br/>Extension Management"]
    end
    
    subgraph "Code Entity Space: Pipeline"
        Language["spacy.language.Language<br/>nlp object"]
        CreatePipe["Language.create_pipe()<br/>Factory Instantiation"]
        AddPipe["Language.add_pipe()<br/>Pipeline Insertion"]
        Components["Language._components<br/>List[Tuple[str, Callable]]"]
    end
    
    subgraph "Data Structure Space"
        Doc["spacy.tokens.Doc._<br/>Custom Attributes"]
        Span["spacy.tokens.Span._<br/>Custom Attributes"]
        Token["spacy.tokens.Token._<br/>Custom Attributes"]
    end
    
    CustomComponent --> Registry
    CustomArch --> Registry
    CustomAttr --> Underscore
    
    Registry --> CreatePipe
    CreatePipe --> AddPipe
    AddPipe --> Components
    FactoryMeta --> CreatePipe
    
    Underscore --> Doc
    Underscore --> Span
    Underscore --> Token
    
    Components --> Doc
```

**Sources**: [spacy/language.py:153-155](), [spacy/util.py:181-209](), [spacy/language.py:656-727](), [spacy/language.py:768-836](), [spacy/tokens/underscore.py:13-40]()

## Component Registration

spaCy provides two decorators for registering custom pipeline components: `@Language.component` for simple stateless functions and `@Language.factory` for components that require configuration or initialization.

### Function Components

Function components are registered with `@Language.component` and must accept a `Doc` object and return a modified `Doc`.

### Function Component Registration Flow
Title: Function Component Registration Flow
```mermaid
graph LR
    Decorator["@Language.component('name')"]
    Function["def custom_component(doc: Doc) -> Doc"]
    Registry["spacy.util.registry.factories<br/>['name']"]
    AddPipe["Language.add_pipe('name')"]
    Pipeline["Language._components<br/>('name', callable)"]
    
    Decorator --> Function
    Function --> Registry
    Registry --> AddPipe
    AddPipe --> Pipeline
```

**Sources**: [spacy/language.py:555-622](), [spacy/tests/pipeline/test_pipe_methods.py:23-30]()

**Key Implementation Details**:
*   The decorator wraps the function in a factory: `factory_func(nlp, name: str) -> PipeCallable` [spacy/language.py:593-594]().
*   The internal factory name follows the pattern `{cls.lang}.{name}` or just `{name}` if no language class is specified [spacy/language.py:596]().
*   The component is automatically registered in `registry.factories` [spacy/language.py:531]().
*   Metadata tracking via `FactoryMeta` records `assigns`, `requires`, `retokenizes` attributes [spacy/language.py:532-540]().

### Factory Components

Factory components are classes or functions that require configuration parameters. They provide flexibility for stateful components.

### Factory Instantiation Flow
Title: Factory Instantiation Flow
```mermaid
graph TB
    subgraph "Registration"
        Decorator["@Language.factory('name',<br/>default_config={...})"]
        Class["class CustomComponent:<br/>__init__(nlp, name, **config)<br/>__call__(doc)"]
    end
    
    subgraph "Factory Resolution"
        FactoryMeta["spacy.language.FactoryMeta<br/>Metadata storage"]
        RegistryEntry["spacy.util.registry.factories<br/>[internal_name] = factory_func"]
    end
    
    subgraph "Instantiation"
        CreatePipe["Language.create_pipe()<br/>config merging"]
        Resolve["spacy.util.registry.resolve()<br/>dependency injection"]
        Instance["Component Instance"]
    end
    
    Decorator --> Class
    Decorator --> FactoryMeta
    Class --> RegistryEntry
    FactoryMeta --> Language._factory_meta
    
    RegistryEntry --> CreatePipe
    CreatePipe --> Resolve
    Resolve --> Instance
```

**Sources**: [spacy/language.py:465-553](), [spacy/language.py:656-727](), [spacy/pipeline/functions.py:77-133]()

**Registration Process**:
1.  **Factory Definition**: `name`, `default_config`, `assigns`, `requires`, and `retokenizes` are defined in the decorator [spacy/language.py:465-499]().
2.  **Internal Registration**: Validates the signature (must have `nlp` and `name`) [spacy/language.py:524-526](). It stores `FactoryMeta` in `cls._factory_meta` [spacy/language.py:532-541]().
3.  **Component Creation**: `Language.create_pipe` merges user config with `default_config` [spacy/language.py:698-699](), resolves the factory from the registry [spacy/language.py:713](), and validates the final configuration against the signature using `spacy.schemas.validate_init_settings` [spacy/language.py:714-715]().

## Attribute Extensions

The extension system allows adding custom attributes to `Doc`, `Span`, and `Token` objects via the `._` namespace, implemented by the `Underscore` class [spacy/tokens/underscore.py:13]().

### Extension Types

There are four mutually exclusive extension types managed by the `Underscore` class:

| Type | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Default** | Stores a static value in `doc.user_data`. | `self._doc.user_data[key] = value` [spacy/tokens/underscore.py:81]() |
| **Getter** | Computes a value dynamically via a callable. | `getter(self._obj)` [spacy/tokens/underscore.py:51]() |
| **Setter** | Custom logic for assigning values via a callable. | `setter(self._obj, value)` [spacy/tokens/underscore.py:79]() |
| **Method** | Adds a callable method (partial function) to the object. | `functools.partial(method, self._obj)` [spacy/tokens/underscore.py:53]() |

**Sources**: [spacy/tokens/underscore.py:46-81](), [spacy/tokens/underscore.py:106-124]()

**Validation and Behavior**:
*   Extensions handle mutable default arguments (dict, list, set) by copying them on access to prevent shared state between instances [spacy/tokens/underscore.py:67-72]().
*   `Underscore._get_key` generates a unique key for `doc.user_data` based on the attribute name and the span/token boundaries [spacy/tokens/underscore.py:92-93]().
*   Extensions are registered via `Doc.set_extension`, `Span.set_extension`, or `Token.set_extension`.

## Registry System

The registry system, implemented in `spacy.util.registry`, provides centralized registration for various components using `catalogue`.

### Available Registries

| Registry Name | Code Entity | Purpose |
| :--- | :--- | :--- |
| `languages` | `registry.languages` | Language class implementations [spacy/util.py:182]() |
| `architectures` | `registry.architectures` | Thinc model architectures [spacy/util.py:183]() |
| `tokenizers` | `registry.tokenizers` | Tokenizer factory functions [spacy/util.py:184]() |
| `factories` | `registry.factories` | Internal registry for pipeline components [spacy/util.py:203]() |
| `scorers` | `registry.scorers` | Scoring functions for evaluation [spacy/util.py:195]() |
| `readers` | `registry.readers` | Data loading functions [spacy/util.py:192]() |
| `callbacks` | `registry.callbacks` | Functions to manipulate nlp objects [spacy/util.py:190]() |

**Sources**: [spacy/util.py:181-209]()

### Registry Logic and Resolution

The registry handles the resolution of configurations into Python objects.

### Config Resolution to Code Entities
Title: Config Resolution to Code Entities
```mermaid
graph TD
    Config["Config File<br/>[components.ner.model]<br/>@architectures = 'spacy.TransitionBasedParser.v2'"]
    RegistryResolve["spacy.util.registry.resolve()"]
    Catalogue["catalogue.Registry"]
    Func["Registered Python Function"]
    Instance["Instantiated Object"]

    Config --> RegistryResolve
    RegistryResolve --> Catalogue
    Catalogue --> Func
    Func --> Instance
```

**Sources**: [spacy/util.py:254-289](), [spacy/language.py:707-726]()

## Pipeline Extension Patterns

### Insertion and Positioning

When using `Language.add_pipe`, users can control the component's position using `before`, `after`, `first`, or `last` [spacy/language.py:768-782]().

**Sources**: [spacy/language.py:768-836](), [spacy/tests/pipeline/test_pipe_methods.py:165-195]()

### Pipeline Analysis

The `spacy.pipe_analysis` module (exposed via `nlp.analyze_pipes`) uses `FactoryMeta` to validate the pipeline [spacy/language.py:46]().

*   **assigns**: Checks which attributes (e.g., `token.pos`, `doc.ents`) are set by the component [spacy/language.py:534]().
*   **requires**: Checks which attributes must be present before the component runs [spacy/language.py:535]().
*   **retokenizes**: Flags components that change the token count (e.g., merging tokens) [spacy/language.py:537]().

**Sources**: [spacy/language.py:46](), [spacy/language.py:532-540](), [spacy/language.py:624-641]()

### Serialization and Model Loading

Custom components must be registered *before* loading a model that uses them. The `spacy.util.load_model` function relies on the registry being populated to instantiate the pipeline correctly [spacy/util.py:514-540]().

**Sources**: [spacy/__init__.py:50-81](), [spacy/util.py:514-540](), [spacy/language.py:186-193]()

---

# Page: spaCy Universe

# spaCy Universe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/bodak.md](.github/contributors/bodak.md)
- [.github/contributors/hlasse.md](.github/contributors/hlasse.md)
- [.github/contributors/mariosasko.md](.github/contributors/mariosasko.md)
- [.github/contributors/meghanabhange.md](.github/contributors/meghanabhange.md)
- [.github/contributors/philipvollet.md](.github/contributors/philipvollet.md)
- [.github/contributors/shigapov.md](.github/contributors/shigapov.md)
- [.github/contributors/zaibacu.md](.github/contributors/zaibacu.md)
- [netlify.toml](netlify.toml)
- [website/UNIVERSE.md](website/UNIVERSE.md)
- [website/meta/universe.json](website/meta/universe.json)
- [website/src/components/code.js](website/src/components/code.js)
- [website/src/components/infobox.js](website/src/components/infobox.js)
- [website/src/components/juniper.js](website/src/components/juniper.js)
- [website/src/components/landing.js](website/src/components/landing.js)
- [website/src/components/main.js](website/src/components/main.js)
- [website/src/components/table.js](website/src/components/table.js)
- [website/src/images/spacy-irl.jpg](website/src/images/spacy-irl.jpg)
- [website/src/styles/accordion.module.sass](website/src/styles/accordion.module.sass)
- [website/src/styles/alert.module.sass](website/src/styles/alert.module.sass)
- [website/src/styles/code.module.sass](website/src/styles/code.module.sass)
- [website/src/styles/footer.module.sass](website/src/styles/footer.module.sass)
- [website/src/styles/infobox.module.sass](website/src/styles/infobox.module.sass)
- [website/src/styles/landing.module.sass](website/src/styles/landing.module.sass)
- [website/src/styles/layout.sass](website/src/styles/layout.sass)
- [website/src/styles/table.module.sass](website/src/styles/table.module.sass)
- [website/src/templates/docs.js](website/src/templates/docs.js)
- [website/src/templates/models.js](website/src/templates/models.js)
- [website/src/templates/universe.js](website/src/templates/universe.js)

</details>



The spaCy Universe is a community-driven catalog and showcase of resources, extensions, plugins, tools, and educational materials developed with or for spaCy. It serves as a centralized directory for users to discover projects that extend spaCy's functionality or demonstrate industrial applications.

## Purpose and Catalog Structure

The Universe is designed to highlight high-quality projects, provide a platform for community members to share work, and help users discover tools that enhance NLP workflows. It is implemented as a JSON-backed database integrated into the spaCy website [website/UNIVERSE.md:5-12]().

### Universe JSON Database

The primary data store is located at [website/meta/universe.json:1-2](). It consists of a single JSON object containing a `resources` array. Each resource represents a project, plugin, or educational resource.

**Data Architecture: From JSON to UI Entities**

```mermaid
graph TD
    subgraph "Data Layer (Code Space)"
        JSON["website/meta/universe.json"]
        RES["resources: Array<Object>"]
        CAT["category: Array<String>"]
    end

    subgraph "Validation & Logic (Code Space)"
        FilterFunc["filterResources() in website/src/templates/universe.js"]
        SlugMap["pageContext.slug in website/src/templates/universe.js"]
    end

    subgraph "Presentation Layer (User Space)"
        Grid["Grid Component in website/src/templates/universe.js"]
        ProjectPage["Project Component in website/src/templates/universe.js"]
        Sidebar["Sidebar Component in website/src/templates/universe.js"]
    end

    JSON -->|contains| RES
    RES -->|contains| CAT
    RES -->|input to| FilterFunc
    FilterFunc -->|populates| Grid
    RES -->|maps to| ProjectPage
    CAT -->|generates| Sidebar
    SlugMap -->|determines| ProjectPage
```

Sources: [website/meta/universe.json:1-3](), [website/src/templates/universe.js:27-53]()

### Resource Object Schema

Each entry in the `resources` array must follow a specific schema to be rendered correctly by the React frontend. The schema is defined in the project's documentation for contributors [website/UNIVERSE.md:52-79]().

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | Yes | Unique identifier for URL routing [website/meta/universe.json:4]() |
| `title` | string | Yes | Display name. Defaults to `id` if omitted [website/UNIVERSE.md:85]() |
| `slogan` | string | Yes | Short summary for card views [website/meta/universe.json:8]() |
| `description`| string | Yes | Markdown-supported long description [website/meta/universe.json:9]() |
| `category` | string[] | Yes | List of categories (e.g., "pipeline", "standalone") [website/meta/universe.json:59-62]() |
| `github` | string | No | GitHub repo in `user/repo` format [website/UNIVERSE.md:88]() |
| `pip` | string | No | PyPI package name for install instructions [website/meta/universe.json:11]() |
| `code_example`| string[] | No | Lines of Python code for the detail page [website/meta/universe.json:12-52]() |
| `author` | string | Yes | Name of the maintainer [website/meta/universe.json:54]() |
| `type` | string | No | Set to `"education"` for books/courses [website/UNIVERSE.md:102]() |

Sources: [website/meta/universe.json:1-71](), [website/UNIVERSE.md:82-104]()

## Web Interface Implementation

### Component Architecture

The Universe interface is built using React and Next.js. The `UniverseContent` component manages the state between the global catalog and individual project pages [website/src/templates/universe.js:33-40]().

**Component Data Flow**

```mermaid
graph TD
    subgraph "Component Structure (website/src/templates/universe.js)"
        Main["UniverseContent Template"]
        ProjectComp["Project Component"]
        GridView["Grid Component"]
        CardComp["Card Component"]
    end

    subgraph "Data Properties"
        ActiveData["activeData: Object"]
        FilteredRes["filteredResources: Array"]
        CodeEx["code_example: Array"]
    end

    Main -->|checks pageContext| ActiveData
    ActiveData -->|if exists| ProjectComp
    Main -->|if no activeData| GridView
    GridView -->|maps items to| CardComp
    ProjectComp -->|renders| CodeEx
```

Sources: [website/src/templates/universe.js:33-62](), [website/src/templates/universe.js:112-121]()

### Routing and Redirects

The website handles legacy Universe URLs and specific project routing through Netlify redirects. For example, old resource links are redirected to `/universe` [netlify.toml:52](), and specific project IDs are handled via query parameters [netlify.toml:59]().

Sources: [netlify.toml:52-62]()

## Community Contributions

### Submission Process

The Universe is open to community submissions via Pull Requests to the spaCy repository. The database is open-source and collected in a simple JSON file [website/UNIVERSE.md:10-13]().

1. **Fork** the repository and edit `website/meta/universe.json` [website/UNIVERSE.md:47-49]().
2. **Sign the SCA**: Contributors must sign the spaCy Contributor Agreement by adding their profile to `.github/contributors/` [ .github/contributors/shigapov.md:1-5]().
3. **Verify JSON**: Use a linter to ensure the markup is correct before submission [website/UNIVERSE.md:49-50]().

### Requirements for Inclusion

To maintain the quality of the catalog, projects are expected to meet certain standards [website/UNIVERSE.md:18-44]():

*   **Open Source**: Libraries and packages should be open-source with a user-friendly license [website/UNIVERSE.md:22-24]().
*   **Documentation**: Must include at least a basic `README` with usage instructions [website/UNIVERSE.md:24]().
*   **Public Access**: Demos and visualizers must be available via a public URL [website/UNIVERSE.md:30]().
*   **Educational Content**: Books must be available for purchase/download (not just pre-order) [website/UNIVERSE.md:34]().

**Contribution Workflow**

```mermaid
sequenceDiagram
    participant User as Contributor
    participant Repo as spaCy GitHub Repo
    participant Web as spaCy Website (React)

    User->>Repo: PR: Add entry to universe.json
    User->>Repo: PR: Add .github/contributors/name.md
    Note over Repo: Maintainer Review
    Repo->>Repo: Merge PR
    Repo->>Web: Rebuild Site
    Web->>Web: filterResources() updates UI
```

Sources: [website/UNIVERSE.md:45-80](), [website/src/templates/universe.js:27-31](), [.github/contributors/shigapov.md:1-15]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTOR_AGREEMENT.md](.github/CONTRIBUTOR_AGREEMENT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/contributors/Bharat123rox.md](.github/contributors/Bharat123rox.md)
- [.github/contributors/Poluglottos.md](.github/contributors/Poluglottos.md)
- [.github/contributors/munozbravo.md](.github/contributors/munozbravo.md)
- [.github/contributors/skrcode.md](.github/contributors/skrcode.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [extra/DEVELOPER_DOCS/Code Conventions.md](extra/DEVELOPER_DOCS/Code Conventions.md)
- [extra/DEVELOPER_DOCS/Language.md](extra/DEVELOPER_DOCS/Language.md)
- [extra/DEVELOPER_DOCS/README.md](extra/DEVELOPER_DOCS/README.md)
- [spacy/lang/es/lex_attrs.py](spacy/lang/es/lex_attrs.py)
- [spacy/tests/README.md](spacy/tests/README.md)
- [spacy/tests/lang/en/test_tokenizer.py](spacy/tests/lang/en/test_tokenizer.py)
- [spacy/tests/lang/es/test_text.py](spacy/tests/lang/es/test_text.py)
- [spacy/tests/lang/hi/test_text.py](spacy/tests/lang/hi/test_text.py)
- [spacy/tests/lang/it/test_text.py](spacy/tests/lang/it/test_text.py)
- [website/docs/api/large-language-models.mdx](website/docs/api/large-language-models.mdx)
- [website/docs/usage/101/_vectors-similarity.mdx](website/docs/usage/101/_vectors-similarity.mdx)
- [website/docs/usage/large-language-models.mdx](website/docs/usage/large-language-models.mdx)
- [website/docs/usage/processing-pipelines.mdx](website/docs/usage/processing-pipelines.mdx)
- [website/docs/usage/spacy-101.mdx](website/docs/usage/spacy-101.mdx)
- [website/pages/index.tsx](website/pages/index.tsx)
- [website/src/components/title.js](website/src/components/title.js)
- [website/src/styles/title.module.sass](website/src/styles/title.module.sass)

</details>



## Purpose and Scope

This document provides the technical requirements and workflow for contributing code to the spaCy repository. It covers the contributor agreement, development environment setup, code quality standards, testing procedures, and the pull request submission process. spaCy is an industrial-strength library designed for production use, and as such, maintains strict standards for performance (via Cython), stability, and code consistency.

---

## Contributor Agreement

### Legal Requirements

All contributors must sign the spaCy Contributor Agreement (SCA) before their first pull request can be merged. The SCA is based on the Oracle Contributor Agreement and governs intellectual property rights for contributed materials.

**Agreement Template**: [.github/CONTRIBUTOR_AGREEMENT.md:1-106]()

The SCA file must be:
- Named with your GitHub username: `.github/contributors/{username}.md` [.github/CONTRIBUTOR_AGREEMENT.md:13-15]()
- Included in your first pull request under the `.github/contributors/` folder [.github/CONTRIBUTOR_AGREEMENT.md:12-13]()
- Completed with required contributor details in the provided table [.github/CONTRIBUTOR_AGREEMENT.md:97-106]()

### Key Terms

| Aspect | Requirement |
|--------|-------------|
| **Ownership** | Joint ownership of contributions with ExplosionAI GmbH [.github/CONTRIBUTOR_AGREEMENT.md:29-30]() |
| **License Grant** | Perpetual, irrevocable, worldwide, no-charge, royalty-free license [.github/CONTRIBUTOR_AGREEMENT.md:31-35]() |
| **Patent Grant** | Non-exclusive license for any patents covering the contribution [.github/CONTRIBUTOR_AGREEMENT.md:53-62]() |
| **Originality** | All contributions must be original work of authorship [.github/CONTRIBUTOR_AGREEMENT.md:71-72]() |

The agreement distinguishes between individual contributors signing for themselves and corporate contributors signing on behalf of an employer [.github/CONTRIBUTOR_AGREEMENT.md:90-95]().

Sources: [.github/CONTRIBUTOR_AGREEMENT.md:1-106](), [.github/contributors/Poluglottos.md:1-106]()

---

## Development Workflow

### Issues and Bug Reports

Before submitting a new issue, contributors should:
1. Search existing issues to see if the problem has been reported [CONTRIBUTING.md:20-22]().
2. Use the CLI to provide environment details: `python -m spacy info --markdown` [CONTRIBUTING.md:51-53]().
3. Check model compatibility using `python -m spacy validate` [CONTRIBUTING.md:55-58]().
4. Provide a minimal reproducible example, extracting only relevant code parts [CONTRIBUTING.md:44-49]().

### Submitting a Pull Request

The PR process follows a standard fork-and-pull model. The `PULL_REQUEST_TEMPLATE.md` requires a summary of changes and a checklist confirmation of the following:
- Right to submit under the project's MIT license [.github/PULL_REQUEST_TEMPLATE.md:17]().
- All tests (new and existing) passed [.github/PULL_REQUEST_TEMPLATE.md:18]().
- Documentation updates are included if required [.github/PULL_REQUEST_TEMPLATE.md:19]().

### Contribution Lifecycle Diagram
"Natural Language Space" (Process) to "Code Entity Space" (Files/Commands)

```mermaid
graph TB
    subgraph "Contribution Process"
        Fork["Fork & Clone Repo"]
        Branch["Create Feature Branch"]
        SCA["Add .github/contributors/user.md"]
        Code["Implement Changes"]
        Test["Run pytest"]
        Lint["Run black & flake8"]
        Push["Push to Fork"]
        PR["Open Pull Request"]
    end

    subgraph "Code Entities & Commands"
        CmdFork["git clone"]
        FileSCA[".github/CONTRIBUTOR_AGREEMENT.md"]
        CmdTest["pytest spacy"]
        CmdLint["flake8 spacy"]
        FilePR[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    Fork --> CmdFork
    SCA --> FileSCA
    Test --> CmdTest
    Lint --> CmdLint
    PR --> FilePR
```

Sources: [CONTRIBUTING.md:18-53](), [.github/PULL_REQUEST_TEMPLATE.md:1-19](), [extra/DEVELOPER_DOCS/Code Conventions.md:19-50]()

---

## Testing Requirements

### Framework and Guidelines

spaCy uses the `pytest` framework for testing [spacy/tests/README.md:5](). Tests for specific modules are located in directories of the same name within `spacy/tests/` [spacy/tests/README.md:7]().

**Testing Best Practices**:
- **Regression Tests**: For bug fixes, create a test named `test_issue[NUMBER]` in the `regression` directory [spacy/tests/README.md:43-44]().
- **Fixtures**: Use global fixtures from `conftest.py` (e.g., `en_tokenizer`, `en_vocab`) [spacy/tests/README.md:83-92]().
- **Manual Doc Construction**: Avoid loading heavy models; use `Doc(vocab, words=words, ...)` to create test data [spacy/tests/README.md:108-117]().
- **Parametrization**: Use `@pytest.mark.parametrize` to test multiple cases efficiently [spacy/tests/README.md:55-62]().

### Code Quality
- **Auto-formatting**: `black` is required for `.py` files [extra/DEVELOPER_DOCS/Code Conventions.md:19-22]().
- **Linting**: `flake8` is used to catch unused imports (`F401`) and other style violations [extra/DEVELOPER_DOCS/Code Conventions.md:44-60]().

### Linguistic Validation Diagram
"Natural Language Space" (Attributes) to "Code Entity Space" (Functions/Tests)

```mermaid
graph LR
    subgraph "Linguistic Attribute"
        Num["Is it a number?"]
    end

    subgraph "Code Implementation"
        Attr["LIKE_NUM"]
        Func["like_num(text)"]
        LexAttrs["LEX_ATTRS"]
    end

    subgraph "Verification"
        TestFile["spacy/tests/lang/es/test_text.py"]
    end

    Num --> Attr
    Attr --> Func
    Func --> LexAttrs
    LexAttrs --> |"Validated by"| TestFile
```

Sources: [spacy/tests/README.md:1-125](), [extra/DEVELOPER_DOCS/Code Conventions.md:19-60](), [spacy/lang/es/lex_attrs.py:84-103]()

---

## Code Conventions

### Implementation Philosophy

1. **Smaller Core**: Features that can live as separate packages should remain external [CONTRIBUTING.md:94-99]().
2. **Avoid Heavy Dependencies**: Libraries like PyTorch or TensorFlow should not be default dependencies [CONTRIBUTING.md:108-112]().
3. **Opinionated Design**: Avoid having multiple ways of doing the same thing [CONTRIBUTING.md:114-122]().

### Technical Standards

- **Compatibility**: Code must support Python 3.6+ [extra/DEVELOPER_DOCS/Code Conventions.md:15-18]().
- **Documentation**: All functions must have inline docstrings [extra/DEVELOPER_DOCS/Code Conventions.md:77-82]().
- **Naming**: Use `_` for unused variables during unpacking [extra/DEVELOPER_DOCS/Code Conventions.md:55-57]().
- **Type Hints**: spaCy uses type hints for better developer experience and validation [extra/DEVELOPER_DOCS/Code Conventions.md:9]().

### Registry and Component Workflow

```mermaid
graph TD
    subgraph "Registry System (Code Entities)"
        Fact["@Language.factory"]
        Comp["@Language.component"]
    end

    subgraph "Config File (INI)"
        CFG["config.cfg"]
        CompSec["[components.my_component]"]
    end

    CFG --> CompSec
    CompSec --> |"factory = 'my_factory'"| Fact
    CompSec --> |"component = 'my_comp'"| Comp
```

Sources: [CONTRIBUTING.md:89-122](), [extra/DEVELOPER_DOCS/Code Conventions.md:1-117](), [website/docs/usage/processing-pipelines.mdx:169-194]()

---

## Documentation and Website

The documentation and website (spacy.io) are managed within the `website/` directory.

- **Technology Stack**: Built with Node.js and Next.js [website/pages/index.tsx:1-30]().
- **Content**: Documentation content is stored as Markdown/MDX in `website/docs/` [website/docs/api/large-language-models.mdx:1-10]().
- **Components**: The site uses custom React components for layouts, buttons, and titles [website/src/components/title.js:1-15]().
- **LLM Integration**: New documentation for `spacy-llm` is located in `website/docs/usage/large-language-models.mdx` [website/docs/usage/large-language-models.mdx:1-17]().

Sources: [website/pages/index.tsx:1-105](), [website/src/components/title.js:1-105](), [website/docs/usage/large-language-models.mdx:1-85]()

---

# Page: Internals & Optimization

# Internals & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/ml/models/parser.py](spacy/ml/models/parser.py)
- [spacy/ml/models/tagger.py](spacy/ml/models/tagger.py)
- [spacy/ml/models/textcat.py](spacy/ml/models/textcat.py)
- [spacy/ml/models/tok2vec.py](spacy/ml/models/tok2vec.py)
- [spacy/ml/tb_framework.py](spacy/ml/tb_framework.py)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/pipeline/textcat_multilabel.py](spacy/pipeline/textcat_multilabel.py)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/test_models.py](spacy/tests/test_models.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)
- [website/docs/api/architectures.mdx](website/docs/api/architectures.mdx)
- [website/docs/api/legacy.mdx](website/docs/api/legacy.mdx)

</details>



This page provides a deep dive into spaCy's performance-critical implementation details and memory management strategies. Understanding these internals is essential for contributors working on performance-sensitive code and for advanced users who need to optimize their pipelines for production use.

For information about the core data structures, see [Data Structures](#2.2). For the vocabulary system details, see [Vocabulary System](#2.3).

## Memory Management

spaCy's memory management system is designed to minimize allocations and maximize data sharing across documents. The architecture uses several complementary strategies to achieve high performance with low memory overhead. For details, see [Memory Management](#7.1).

### Memory Architecture Overview

```mermaid
graph TD
    subgraph "Shared Resources (Vocab Space)"
        Vocab["Vocab Class"]
        StringStore["StringStore<br/>(Hash-to-String Map)"]
        LexemeTable["_by_orth<br/>(PreshMap)"]
        Morphology["Morphology Class<br/>(MorphAnalysisC Cache)"]
    end
    
    subgraph "Per-Document Memory (Doc Space)"
        Doc1["Doc Instance"]
        Doc2["Doc Instance"]
        Pool1["cymem.Pool (Doc 1)"]
        Pool2["cymem.Pool (Doc 2)"]
        TokenC1["TokenC Struct Array"]
        TokenC2["TokenC Struct Array"]
    end
    
    Vocab --> StringStore
    Vocab --> LexemeTable
    Vocab --> Morphology
    
    Doc1 --> Pool1
    Doc1 --> TokenC1
    Doc2 --> Pool2
    Doc2 --> TokenC2
    
    TokenC1 -. "lex pointer" .-> LexemeTable
    TokenC2 -. "lex pointer" .-> LexemeTable
    TokenC1 -. "morph hash" .-> Morphology
    TokenC2 -. "morph hash" .-> Morphology
```

**Memory Architecture**

The memory system separates shared resources (managed by `Vocab`) from per-document data (managed by `Doc`). Each `Doc` uses a `Pool` from the `cymem` library for C-level allocations [spacy/tokens/doc.pyx:235-240](), while `TokenC` structs reference shared `LexemeC` data rather than duplicating it [spacy/tokens/token.pyx:113-116](). The `Vocab` instance provides access to the `StringStore` and owns underlying C-data shared between `Doc` objects [spacy/vocab.pyx:46-52]().

Sources: [spacy/vocab.pyx:46-99](), [spacy/vocab.pyx:130-156](), [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:113-116](), [spacy/structs.pxd:1-20]()

### Vocabulary Memory Zones

The `Vocab` implements a memory zone system for processing large volumes of text with bounded memory:

```mermaid
graph LR
    subgraph "Permanent Storage"
        NormalMem["Vocab._non_temp_mem<br/>(Permanent Pool)"]
        PermanentLex["LexemeC (Permanent)"]
        NormalMem --> PermanentLex
    end
    
    subgraph "memory_zone Context"
        TempMem["Vocab.mem<br/>(Temporary Pool)"]
        TransientLex["LexemeC (Transient)"]
        TransientKeys["StringStore._transient_keys"]
        TempMem --> TransientLex
        TransientLex --> TransientKeys
    end
    
    NormalMem -. "Swapped for" .-> TempMem
    TransientKeys -. "Cleared on exit" .-> PermanentLex
```

**Memory Zone Lifecycle**

The `memory_zone` context manager temporarily redirects allocations to a temporary pool [spacy/vocab.pyx:131-158](). This system allows services to process large volumes of text with a defined memory budget by freeing resources allocated within the block at its conclusion [spacy/vocab.pyx:132-140](). The `StringStore` also supports memory zones to handle transient string data, ensuring that strings added during a specific processing block do not leak into the permanent vocabulary [spacy/strings.pyx:195-212]().

Sources: [spacy/vocab.pyx:130-158](), [spacy/strings.pyx:195-212](), [spacy/vocab.pyi:40-50]()

## Cython Implementation

spaCy achieves C-like performance through extensive use of Cython for performance-critical code paths. This section documents the C-level structures, optimization patterns, and `nogil` usage. For details, see [Cython Implementation](#7.2).

### C-Level Struct Definitions

spaCy's core data structures are defined as C structs for maximum performance:

```mermaid
graph TD
    subgraph "TokenC (spacy/structs.pxd)"
        TokenC["TokenC Struct"]
        TokenLex["lex: LexemeC*"]
        TokenMorph["morph: uint64_t"]
        TokenHead["head: int"]
        TokenDep["dep: attr_t"]
    end
    
    subgraph "LexemeC (spacy/structs.pxd)"
        LexemeC["LexemeC Struct"]
        LexOrth["orth: attr_t"]
        LexLower["lower: attr_t"]
        LexNorm["norm: attr_t"]
        LexFlags["flags: flags_t"]
    end
    
    subgraph "MorphAnalysisC (spacy/morphology.pxd)"
        MorphC["MorphAnalysisC Struct"]
        MorphKey["key: hash_t"]
        MorphFields["fields: attr_t*"]
        MorphFeatures["features: attr_t*"]
    end
    
    TokenC --> TokenLex
    TokenC --> TokenMorph
    TokenLex -. "pointer" .-> LexemeC
    TokenMorph -. "hash key" .-> MorphC
```

**Core C Structures**

The primary C structures form the foundation of spaCy's data model. `TokenC` contains per-token data and references shared `LexemeC` data via a pointer [spacy/tokens/token.pyx:115-116](). `MorphAnalysisC` stores morphological features indexed by hash to save space on individual tokens, using `attr_t*` arrays for field-value pairs [spacy/morphology.pyx:14-21](), [spacy/morphology.pyx:132-140]().

Sources: [spacy/lexeme.pxd:24-35](), [spacy/morphology.pyx:14-21](), [spacy/tokens/doc.pyx:130-136](), [spacy/morphology.pxd:5-15]()

### Attribute Access Optimization

Attribute access is optimized through C-level getter functions with `nogil`. The `Lexeme` class provides static methods to interact with `LexemeC` structs directly in C space, avoiding Python object overhead [spacy/lexeme.pxd:38-90]().

| Method | Type | Description |
|-------|------|-------------|
| `get_struct_attr` | `nogil` | Retrieves attributes like `ORTH`, `LOWER`, `NORM` from `LexemeC*` [spacy/lexeme.pxd:57-82]() |
| `set_struct_attr` | `nogil` | Sets attributes in `LexemeC*` [spacy/lexeme.pxd:38-55]() |
| `c_check_flag` | `nogil` | Efficient bitwise check for boolean flags (up to 64 flags) [spacy/lexeme.pxd:85-90]() |
| `get_token_attr` | `nogil` | Unified getter for `TokenC` and its underlying `LexemeC` [spacy/tokens/doc.pyx:74-107]() |

Sources: [spacy/lexeme.pxd:38-90](), [spacy/tokens/doc.pyx:74-107]()

## Error Handling & Validation

spaCy maintains a centralized system for managing errors and warnings to provide clear feedback to developers. For details, see [Error Handling & Validation](#7.3).

### Centralized Error Registry

All user-facing errors and warnings are imported from `spacy.errors`. This ensures consistency across the library [spacy/tokens/doc.pyx:52](). For example, `Doc` initialization validates slice indices and raises `IndexError` using standard error codes like `E026` [spacy/tokens/doc.pyx:67-72](). The `Morphology` class issues warnings (e.g., `W100`) when encountering invalid morphological feature formats [spacy/morphology.pyx:53]().

Sources: [spacy/tokens/doc.pyx:52-72](), [spacy/tokens/token.pyx:40](), [spacy/morphology.pyx:52-54]()

### Performance Considerations in Tokenization

The `Tokenizer` uses a `PreshMap` for caching tokenization results to avoid redundant regex execution [spacy/tokenizer.pyx:61](). It also employs "faster heuristics" to restrict the final Matcher-based pass for rules to those containing affixes or spaces [spacy/tokenizer.pyx:69]().

| Component | Logic | Performance Impact |
|-----------|-------|--------------------|
| `_cache` | `PreshMap` | O(1) lookup for previously seen strings [spacy/tokenizer.pyx:61]() |
| `_specials` | `PreshMap` | Fast exception handling for special cases [spacy/tokenizer.pyx:62]() |
| `nogil` | `hash_utf8` | Thread-safe string hashing without Python overhead [spacy/strings.pyx:67-68]() |
| `max_cache_size` | LRU-like | Prevents unbounded memory growth in the tokenizer cache [spacy/tokenizer.pyx:73]() |

Sources: [spacy/tokenizer.pyx:31-73](), [spacy/tokenizer.pyx:165-200](), [spacy/strings.pyx:67-68]()

## Optimization Patterns

### String Interning and Hashing
The `StringStore` ensures that every unique string is stored exactly once. It uses `murmurhash` for 64-bit hashing, which can be performed without the Global Interpreter Lock (GIL) [spacy/strings.pyx:10-15](), [spacy/strings.pyx:67-68]().

```python
# Internal hashing without GIL
cdef hash_t hash_utf8(char* utf8_string, int length) nogil:
    return hash64(utf8_string, length, 1)
```

Sources: [spacy/strings.pyx:62-73](), [spacy/strings.pyx:116-151]()

### Memory Pools (cymem)
Most core classes own a `cymem.Pool`. This allows for bulk allocation of C structs that are automatically freed when the Python object is garbage collected, simplifying memory management in Cython.

| Class | Memory Management Strategy |
|-------|---------------------------|
| `Vocab` | Owns `self.mem = Pool()` for shared lexemes [spacy/vocab.pyx:80]() |
| `Doc` | Allocates `TokenC` array using its pool [spacy/tokens/doc.pyx:235]() |
| `Tokenizer` | Uses pool for caching and special case management [spacy/tokenizer.pyx:60]() |
| `Morphology` | Uses pool for `MorphAnalysisC` struct allocations [spacy/morphology.pyx:29]() |

Sources: [spacy/vocab.pyx:80](), [spacy/tokenizer.pyx:60](), [spacy/morphology.pyx:29](), [spacy/tokens/doc.pyx:235]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/Jan-711.md](.github/contributors/Jan-711.md)
- [.github/contributors/jklaise.md](.github/contributors/jklaise.md)
- [spacy/lang/de/stop_words.py](spacy/lang/de/stop_words.py)
- [spacy/lang/gu/stop_words.py](spacy/lang/gu/stop_words.py)
- [spacy/lang/ml/stop_words.py](spacy/lang/ml/stop_words.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/lookups.py](spacy/lookups.py)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/tests/doc/test_creation.py](spacy/tests/doc/test_creation.py)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/vocab_vectors/test_lookups.py](spacy/tests/vocab_vectors/test_lookups.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



This page documents spaCy's memory management system, including memory pools, shared resources, caching strategies, and garbage collection mechanisms. For information about the data structures themselves (Doc, Span, Token), see [Data Structures](#2.2). For information about the Vocabulary system and string interning, see [Vocabulary System](#2.3).

## Overview and Architecture

spaCy uses a sophisticated memory management system built on **cymem** memory pools to achieve high performance and memory efficiency. The core principles are:

- **Memory Pools**: Arena-style allocation for C-level structs using `cymem.Pool` [spacy/tokenizer.pyx:60-60]().
- **Shared Resources**: Lexemes, strings, and morphological features shared across documents via `Vocab` [spacy/vocab.pyx:46-49]().
- **Memory Zones**: Temporary allocation contexts for processing large text volumes with bounded memory [spacy/vocab.pyx:131-140]().
- **Reference-based Design**: Documents reference shared lexemes rather than duplicating data [spacy/lexeme.pyx:51-62]().

Title: Memory Management Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        NLP["Language (nlp)"]
        Docs["Doc Objects"]
    end
    
    subgraph "Memory Managers"
        Vocab["Vocab<br/>(Central Manager)"]
        StringStore["StringStore<br/>(String Interning)"]
        Morphology["Morphology<br/>(Feature Cache)"]
    end
    
    subgraph "Memory Pools (cymem.Pool)"
        VocabMem["Vocab.mem<br/>(Permanent)"]
        VocabTempMem["Vocab._non_temp_mem<br/>(Reference)"]
        DocMem["Doc.mem<br/>(Per-document)"]
        TokenizerMem["Tokenizer.mem<br/>(Cache storage)"]
        StringMem["StringStore.mem<br/>(UTF-8 strings)"]
    end
    
    subgraph "C-Level Storage"
        LexemeC["LexemeC structs<br/>(Immutable word data)"]
        TokenC["TokenC arrays<br/>(Mutable annotations)"]
        Utf8Str["Utf8Str structs<br/>(String data)"]
    end
    
    NLP --> Vocab
    Docs --> DocMem
    Vocab --> VocabMem
    Vocab --> VocabTempMem
    Vocab --> StringStore
    Vocab --> Morphology
    
    StringStore --> StringMem
    
    VocabMem --> LexemeC
    DocMem --> TokenC
    StringMem --> Utf8Str
    
    TokenC -.references.-> LexemeC
```

**Memory Management Components**

Sources: [spacy/vocab.pyx:46-99](), [spacy/strings.pyx:116-132](), [spacy/tokenizer.pyx:25-73]()

## Memory Pools with cymem

spaCy uses **cymem** (`cymem.Pool`) for efficient C-level memory allocation. Memory pools provide arena-style allocation where many small objects are allocated from a contiguous block, and the entire pool is freed at once.

### Pool Usage Patterns

Every major component maintains its own memory pool:

| Component | Pool Variable | Purpose | Scope |
|-----------|--------------|---------|-------|
| `Vocab` | `self.mem` | Lexeme storage | Process lifetime [spacy/vocab.pyx:80-80]() |
| `Vocab` | `self._non_temp_mem` | Reference to permanent pool | Used to detect memory zones [spacy/vocab.pyx:98-98]() |
| `Tokenizer` | `self.mem` | Cached tokenization results | Tokenizer lifetime [spacy/tokenizer.pyx:60-60]() |
| `StringStore` | `self.mem` | UTF-8 string storage | StringStore lifetime [spacy/strings.pyx:126-126]() |
| `Morphology` | `self.mem` | Morphological tag storage | Morphology lifetime [spacy/morphology.pyx:29-29]() |

**Key Characteristics**:
- **Fast Allocation**: Pool allocation is O(1) with minimal overhead.
- **Batch Deallocation**: Entire pool freed at once when the Python object is destroyed.
- **No Fragmentation**: Contiguous memory blocks prevent fragmentation.
- **C-Level Efficiency**: Direct struct allocation without Python overhead.

Title: Memory Pool Lifecycle
```mermaid
graph LR
    subgraph "Python Object Lifecycle"
        Create["vocab = Vocab()"]
        Use["vocab.get('word')"]
        Destroy["del vocab / gc"]
    end
    
    subgraph "Memory Pool Operations"
        Init["Pool.__init__()<br/>Allocate arena"]
        Alloc["pool.alloc()<br/>Bump pointer"]
        Free["Pool.__dealloc__()<br/>Free entire arena"]
    end
    
    subgraph "C Memory"
        Arena["Contiguous Memory Block"]
        Lex1["LexemeC"]
        Lex2["LexemeC"]
        Lex3["LexemeC"]
    end
    
    Create --> Init
    Init --> Arena
    Use --> Alloc
    Alloc --> Lex1
    Alloc --> Lex2
    Alloc --> Lex3
    Destroy --> Free
    Free --> Arena
```

Sources: [spacy/vocab.pyx:53-99](), [spacy/strings.pyx:121-132](), [spacy/tokenizer.pyx:60-60](), [spacy/morphology.pyx:29-29]()

## Memory Zones

**Memory zones** are temporary allocation contexts that allow processing large text volumes with bounded memory. Allocations made within a memory zone are freed when the context exits.

### Memory Zone Mechanism

Title: Memory Zone Allocation Sequence
```mermaid
sequenceDiagram
    participant App as Application Code
    participant Vocab as Vocab
    participant Pool as Temporary Pool
    participant Store as StringStore
    
    App->>Vocab: with vocab.memory_zone()
    Vocab->>Pool: Create Pool()
    Vocab->>Vocab: Save self.mem = temp_pool
    Vocab->>Store: Enter memory_zone(temp_pool)
    
    App->>Vocab: Process text
    Vocab->>Pool: Allocate transient lexemes
    Store->>Pool: Allocate transient strings
    
    App->>Vocab: Exit context
    Vocab->>Vocab: _clear_transient_orths()
    Vocab->>Vocab: Restore self.mem = _non_temp_mem
    Pool->>Pool: Pool destroyed (all memory freed)
```

### Implementation Details

The `memory_zone()` context manager temporarily replaces the vocab's memory pool:

[spacy/vocab.pyx:131-155]()

Key mechanics:
1. **Temporary Pool Creation**: A new `Pool` is created for the zone [spacy/vocab.pyx:141-142]().
2. **Pool Swapping**: `self.mem` is temporarily replaced with the zone's pool [spacy/vocab.pyx:152-152]().
3. **Transient Tracking**: Lexemes created in the zone are tracked for cleanup [spacy/vocab.pyx:156-156]().
4. **Nested Contexts**: `ExitStack` manages nested memory zones for `StringStore`, `Morphology`, and `Vectors` [spacy/vocab.pyx:146-151]().
5. **Cleanup**: On exit, transient entries are removed and the pool is freed [spacy/vocab.pyx:156-157]().

Sources: [spacy/vocab.pyx:131-158](), [spacy/strings.pyx:195-212]()

## Shared Resources in Vocab

The `Vocab` serves as spaCy's central memory manager, providing **shared resources** that are referenced by documents rather than duplicated.

Title: Shared Resources Association
```mermaid
graph TB
    subgraph "Vocab (Central Manager)"
        VocabMem["mem: Pool<br/>(Permanent storage)"]
        ByOrth["_by_orth: PreshMap<br/>(Lexeme index)"]
        Strings["strings: StringStore<br/>(String interning)"]
        Morph["morphology: Morphology<br/>(Feature cache)"]
        Vectors["vectors: Vectors<br/>(Word embeddings)"]
    end
    
    subgraph "Shared Lexemes"
        Lex1["LexemeC: 'cat'<br/>orth, norm, flags..."]
        Lex2["LexemeC: 'dog'<br/>orth, norm, flags..."]
        Lex3["LexemeC: 'run'<br/>orth, norm, flags..."]
    end
    
    subgraph "Documents"
        Doc1["Doc 1"]
        Doc2["Doc 2"]
    end
    
    VocabMem --> Lex1
    VocabMem --> Lex2
    VocabMem --> Lex3
    
    ByOrth --> Lex1
    ByOrth --> Lex2
    ByOrth --> Lex3
    
    Doc1 -.references.-> Lex1
    Doc1 -.references.-> Lex2
    Doc2 -.references.-> Lex2
    Doc2 -.references.-> Lex3
```

### Lexeme Sharing

**Lexemes** (`LexemeC` structs) store immutable word-type data and are shared across all documents. Each `Lexeme` object is initialized by retrieving a pointer to the underlying C struct from the `Vocab` via its `orth` ID [spacy/lexeme.pyx:51-62]().

**Memory Benefit**: If the word "the" appears 1000 times across documents, only **one** `LexemeC` is allocated in the `Vocab` pool. 

Sources: [spacy/vocab.pyx:46-52](), [spacy/lexeme.pyx:51-62](), [spacy/lexeme.pxd:24-35]()

### String Interning in StringStore

The `StringStore` provides **string interning**—converting strings to 64-bit integer hashes and storing the reverse mapping. 

[spacy/strings.pyx:116-120]()

The `StringStore` allocates UTF-8 byte arrays in its memory pool using a compact encoding `Utf8Str`. Small strings are stored inline in the `Utf8Str.s` array, while larger ones use the `Utf8Str.p` pointer for heap allocation within the pool [spacy/strings.pyx:92-113]().

Sources: [spacy/strings.pyx:116-172](), [spacy/strings.pyx:92-113]()

## Caching Strategies

spaCy employs multiple caching layers to avoid redundant work:

### Tokenizer Cache

The `Tokenizer` caches tokenization results to avoid re-tokenizing identical strings. This is managed via a `PreshMap` [spacy/tokenizer.pyx:60-62]().

Title: Tokenizer Caching Flow
```mermaid
graph LR
    subgraph "Tokenization Flow"
        Input["Input string"]
        Hash["Hash string"]
        CheckCache["Check _cache"]
        CheckSpecial["Check _specials"]
        Tokenize["Tokenize with rules"]
        Store["Store in cache"]
        Return["Return tokens"]
    end
    
    Input --> Hash
    Hash --> CheckCache
    CheckCache -->|Hit| Return
    CheckCache -->|Miss| CheckSpecial
    CheckSpecial -->|Hit| Return
    CheckSpecial -->|Miss| Tokenize
    Tokenize --> Store
    Store --> Return
```

**Cache Management**:
- **Maximum size**: Configurable via `max_cache_size` (default 10,000) [spacy/tokenizer.pyx:73-73]().
- **Invalidation**: When tokenizer rules change, the cache is flushed via `_flush_cache()` [spacy/tokenizer.pyx:127-131]().

Sources: [spacy/tokenizer.pyx:31-73](), [spacy/tokenizer.pyx:121-131](), [spacy/tokenizer.pyx:193-196]()

## Transient vs. Permanent Allocations

spaCy distinguishes between **permanent** and **transient** allocations.

### Allocation Types

| Type | Lifetime | Storage | Cleanup |
|------|----------|---------|---------|
| **Permanent** | Process lifetime | `Vocab._non_temp_mem` | When `Vocab` is destroyed |
| **Transient** | Memory zone | Temporary `Pool` | At context exit [spacy/vocab.pyx:156-157]() |

### Implementation of Transience

When `Vocab.mem` is not the same object as `_non_temp_mem`, the system is in a memory zone [spacy/vocab.pyx:120-121](). 

Strings added to the `StringStore` can be marked as transient using the `allow_transient` flag in the `add` method [spacy/strings.pyx:131-131](). Transient strings are tracked in `_transient_keys` and cleared when the memory zone context is exited [spacy/strings.pyx:211-212]().

Sources: [spacy/vocab.pyx:120-121](), [spacy/vocab.pyx:131-158](), [spacy/strings.pyx:195-212]()

## Memory Optimization Best Practices

### For Library Users

1. **Reuse Vocab**: Share a single `Vocab` across all documents to maximize lexeme sharing [spacy/tokens/doc.pyx:202-221]().
2. **Use Memory Zones**: Wrap large-scale processing in `vocab.memory_zone()` to reclaim memory from rare words encountered during processing [spacy/vocab.pyx:138-140]().
3. **Doc-level Garbage Collection**: The `Doc` object holds the `TokenC` array. Once a `Doc` is out of scope, its `Pool` is deallocated, freeing all token-level annotations [spacy/tokens/doc.pyx:130-136]().

### For Library Developers

1. **Allocate from Pool**: Always use `self.mem.alloc()` for C structs to ensure they are managed by spaCy's lifecycle and arena allocation [spacy/tokenizer.pyx:60-60]().
2. **Use nogil**: Perform C-level operations without the Global Interpreter Lock where possible, such as in `hash_utf8`, to improve multi-threaded performance [spacy/strings.pyx:67-68]().
3. **Avoid Duplication**: Use `StringStore` to convert repeated strings into 64-bit hashes [spacy/strings.pyx:116-120]().

Sources: [spacy/vocab.pyx:131-140](), [spacy/strings.pyx:67-68](), [spacy/tokens/doc.pyx:130-136]()

---

# Page: Cython Implementation

# Cython Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/munozbravo.md](.github/contributors/munozbravo.md)
- [extra/DEVELOPER_DOCS/Code Conventions.md](extra/DEVELOPER_DOCS/Code Conventions.md)
- [extra/DEVELOPER_DOCS/Language.md](extra/DEVELOPER_DOCS/Language.md)
- [extra/DEVELOPER_DOCS/README.md](extra/DEVELOPER_DOCS/README.md)
- [spacy/attrs.pxd](spacy/attrs.pxd)
- [spacy/attrs.pyx](spacy/attrs.pyx)
- [spacy/lang/es/lex_attrs.py](spacy/lang/es/lex_attrs.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/ml/__init__.py](spacy/ml/__init__.py)
- [spacy/ml/_character_embed.py](spacy/ml/_character_embed.py)
- [spacy/ml/callbacks.py](spacy/ml/callbacks.py)
- [spacy/ml/extract_ngrams.py](spacy/ml/extract_ngrams.py)
- [spacy/ml/models/parser.py](spacy/ml/models/parser.py)
- [spacy/ml/models/tagger.py](spacy/ml/models/tagger.py)
- [spacy/ml/models/textcat.py](spacy/ml/models/textcat.py)
- [spacy/ml/models/tok2vec.py](spacy/ml/models/tok2vec.py)
- [spacy/ml/tb_framework.py](spacy/ml/tb_framework.py)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/parts_of_speech.pxd](spacy/parts_of_speech.pxd)
- [spacy/parts_of_speech.pyx](spacy/parts_of_speech.pyx)
- [spacy/pipeline/textcat_multilabel.py](spacy/pipeline/textcat_multilabel.py)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/symbols.pxd](spacy/symbols.pxd)
- [spacy/symbols.pyx](spacy/symbols.pyx)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/lang/en/test_tokenizer.py](spacy/tests/lang/en/test_tokenizer.py)
- [spacy/tests/lang/es/test_text.py](spacy/tests/lang/es/test_text.py)
- [spacy/tests/lang/hi/test_text.py](spacy/tests/lang/hi/test_text.py)
- [spacy/tests/lang/it/test_text.py](spacy/tests/lang/it/test_text.py)
- [spacy/tests/test_models.py](spacy/tests/test_models.py)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pxd](spacy/tokens/token.pxd)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [website/docs/api/architectures.mdx](website/docs/api/architectures.mdx)
- [website/docs/api/legacy.mdx](website/docs/api/legacy.mdx)

</details>



## Purpose and Scope

This page documents spaCy's extensive use of Cython for performance-critical components. Cython allows spaCy to write Python-like code that compiles to optimized C/C++ extensions, achieving near-native performance while maintaining Python's ease of use. This page covers the C-level data structures (`TokenC`, `LexemeC`, `MorphAnalysisC`), Python wrappers, `nogil` optimizations, and performance patterns used throughout the codebase.

## Core C-Level Structs

spaCy uses three primary C structs for efficient data storage and memory layout. These structs are defined in `spacy/structs.pxd` and form the backbone of the library's performance.

### Struct Hierarchy

The following diagram bridges the "Natural Language Space" (Tokens, Lexemes) to the "Code Entity Space" (C Structs).

**Natural Language to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Word["Word Type<br/>(Lexical Entry)"]
        Occurrence["Word Occurrence<br/>(In Context)"]
        Subsequence["Text Span<br/>(Entities/Phrases)"]
        Analysis["Morphological Analysis"]
    end
    
    subgraph "Code Entity Space (spacy/structs.pxd)"
        LexemeC["LexemeC<br/>structs.pxd:10-24<br/>---<br/>flags: flags_t<br/>orth: attr_t<br/>lower: attr_t<br/>norm: attr_t"]
        TokenC["TokenC<br/>structs.pxd:36-58<br/>---<br/>lex: LexemeC*<br/>pos: univ_pos_t<br/>tag: attr_t<br/>head: int<br/>dep: attr_t"]
        SpanC["SpanC<br/>structs.pxd:26-34<br/>---<br/>start: int<br/>end: int<br/>label: attr_t"]
        MorphC["MorphAnalysisC<br/>structs.pxd:60-66<br/>---<br/>fields: attr_t*<br/>features: attr_t*"]
    end
    
    Word -.-> LexemeC
    Occurrence -.-> TokenC
    Subsequence -.-> SpanC
    Analysis -.-> MorphC
    
    TokenC -->|"lex pointer"| LexemeC
    TokenC -->|"morph hash"| MorphC
```
Sources: [spacy/structs.pxd:10-66](), [spacy/tokens/doc.pyx:130-135]()

### TokenC: Token-Level Storage
The `TokenC` struct stores all mutable, document-specific annotations for a single token. These are stored in contiguous arrays within a `Doc` object.

| Field | Type | Purpose |
|-------|------|---------|
| `lex` | `const LexemeC*` | Pointer to shared, immutable lexical data [spacy/structs.pxd:37]() |
| `morph` | `uint64_t` | Hash key for morphological analysis [spacy/structs.pxd:38]() |
| `pos` | `univ_pos_t` | Coarse-grained POS tag (e.g., NOUN) [spacy/structs.pxd:39]() |
| `tag` | `attr_t` | Fine-grained POS tag (e.g., NNP) [spacy/structs.pxd:41]() |
| `head` | `int` | Relative offset to the dependency head [spacy/structs.pxd:45]() |
| `dep` | `attr_t` | Dependency relation label [spacy/structs.pxd:46]() |
| `sent_start` | `int` | Sentence boundary marker [spacy/structs.pxd:53]() |
| `ent_iob` | `int` | Entity IOB tag [spacy/structs.pxd:54]() |

Sources: [spacy/structs.pxd:36-58]()

### LexemeC: Lexical Type Storage
The `LexemeC` struct stores information that is independent of context and shared across all documents.

```cython
cdef struct LexemeC:
    flags_t flags    # Boolean flags (is_alpha, is_digit, etc.)
    attr_t lang      # Language ID
    attr_t id        # Lexeme ID for vectors
    attr_t length    # Character length
    attr_t orth      # Original orthographic form
    attr_t lower     # Lowercase form
    attr_t norm      # Normalized form
```
Sources: [spacy/structs.pxd:10-24]()

## Python Wrappers and Access Patterns

Python-level objects like `Doc`, `Token`, and `Span` are essentially thin wrappers or "views" over the C-level arrays.

**Wrapper Implementation Diagram**
```mermaid
graph TB
    subgraph "Python API (spacy/tokens/)"
        DocObj["Doc Object<br/>doc.pyx:130<br/>---<br/>c: TokenC* array<br/>mem: Pool"]
        TokenObj["Token Object<br/>token.pyx:44<br/>---<br/>c: TokenC* pointer<br/>i: int index"]
        SpanObj["Span Object<br/>span.pyx:24<br/>---<br/>c: SpanC struct<br/>doc: Doc reference"]
    end
    
    subgraph "Memory Management"
        CymemPool["cymem.Pool<br/>doc.pyx:253"]
        TokenArray["Contiguous TokenC Array<br/>doc.pyx:265"]
    end
    
    DocObj --> CymemPool
    DocObj --> TokenArray
    TokenObj -->|"points into"| TokenArray
    SpanObj --> DocObj
```
Sources: [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:104-117](), [spacy/tokens/span.pyx:83-126]()

### Efficient Attribute Access
To maintain performance, spaCy uses GIL-free C functions to retrieve attributes from the structs. The `get_token_attr` function is a primary example:

```cython
cdef attr_t get_token_attr(const TokenC* token, attr_id_t feat_name) noexcept nogil:
    if feat_name == LEMMA:
        return token.lemma
    elif feat_name == POS:
        return token.pos
    elif feat_name == MORPH:
        return token.morph
    # ...
    else:
        return Lexeme.get_struct_attr(token.lex, feat_name)
```
Sources: [spacy/tokens/doc.pyx:74-107]()

## Morphology System Implementation

The morphology system uses `MorphAnalysisC` to store complex feature sets (e.g., `Number=Sing|Person=3`) efficiently.

### Data Flow for Morphological Analysis
```mermaid
graph LR
    Input["UD FEATS String<br/>'Case=Nom|Number=Sing'"]
    
    subgraph "Morphology.add()<br/>morphology.pyx:38"
        Parse["feats_to_dict()<br/>morphology.pyx:157"]
        Create["create_morph_tag()<br/>morphology.pyx:125"]
        Insert["insert()<br/>morphology.pyx:142"]
    end
    
    Storage["PreshMap tags<br/>morphology.pxd:14"]
    
    Input --> Parse
    Parse --> Create
    Create --> Insert
    Insert --> Storage
```
Sources: [spacy/morphology.pyx:38-75](), [spacy/morphology.pyx:125-148](), [spacy/morphology.pxd:11-18]()

### C-Level Morphological Operations
The system provides `nogil` functions to query features without Python overhead:

- `check_feature`: Checks if a specific feature exists in a `MorphAnalysisC` struct [spacy/morphology.pxd:20]().
- `get_n_by_field`: Fills a C array with results for a specific field (e.g., all values for "Case") [spacy/morphology.pxd:23-27]().

## Performance Patterns and nogil

### Contiguous Memory and Padding
The `Doc` object allocates its `TokenC` array with padding to allow safe neighbor access (e.g., `token.nbor()`) without constant bounds checking. The constant `PADDING` is defined as 5 [spacy/tokens/doc.pyx:57]().

```cython
# From doc.pyx:253-265
self.mem = Pool()
data_start = <TokenC*>self.mem.alloc(size + (PADDING*2), sizeof(TokenC))
# ... initialization ...
self.c = data_start + PADDING
```
Sources: [spacy/tokens/doc.pyx:57](), [spacy/tokens/doc.pyx:253-265]()

### Lexeme Attribute Management
The `Lexeme` class provides static methods for getting and setting attributes directly on the `LexemeC` struct, optimized with `nogil`. This includes handling bitwise flags for boolean attributes like `IS_ALPHA` or `IS_DIGIT` [spacy/lexeme.pxd:38-98]().

```cython
@staticmethod
cdef inline attr_t get_struct_attr(const LexemeC* lex, attr_id_t feat_name) noexcept nogil:
    if feat_name < (sizeof(flags_t) * 8):
        if Lexeme.c_check_flag(lex, feat_name):
            return 1
        else:
            return 0
    elif feat_name == ORTH:
        return lex.orth
    # ...
```
Sources: [spacy/lexeme.pxd:57-82]()

### nogil Loop Pattern
A common pattern in spaCy is iterating over the `TokenC` array in a `nogil` block for maximum speed. For instance, `get_token_attr` is frequently used in loops to extract features for model input or matching without the Python GIL [spacy/tokens/doc.pyx:74]().

Sources: [spacy/tokens/doc.pyx:74-107](), [spacy/lexeme.pxd:85-90]()

## Summary of Cython Usage

| Feature | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Primary Storage** | `TokenC`, `LexemeC`, `SpanC` | `spacy/structs.pxd` |
| **Memory Management** | `cymem.Pool` | `spacy/tokens/doc.pyx` |
| **String Interning** | `StringStore` | `spacy/morphology.pyx` |
| **Fast Attribute Access** | `get_token_attr` | `spacy/tokens/doc.pyx` |
| **Morphology Lookup** | `PreshMap` | `spacy/morphology.pxd` |

Sources: [spacy/structs.pxd:1-66](), [spacy/tokens/doc.pyx:253](), [spacy/morphology.pyx:28-31](), [spacy/tokens/doc.pyx:74](), [spacy/morphology.pxd:14]()

---

# Page: Error Handling & Validation

# Error Handling & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/init_config.py](spacy/cli/init_config.py)
- [spacy/cli/templates/quickstart_training.jinja](spacy/cli/templates/quickstart_training.jinja)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/default_config.cfg](spacy/default_config.cfg)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/pipe_analysis.py](spacy/pipe_analysis.py)
- [spacy/pipeline/_edit_tree_internals/schemas.py](spacy/pipeline/_edit_tree_internals/schemas.py)
- [spacy/schemas.py](spacy/schemas.py)
- [spacy/tests/pipeline/test_analysis.py](spacy/tests/pipeline/test_analysis.py)
- [spacy/tests/pipeline/test_initialize.py](spacy/tests/pipeline/test_initialize.py)
- [spacy/tests/pipeline/test_pipe_factories.py](spacy/tests/pipeline/test_pipe_factories.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_config.py](spacy/tests/serialize/test_serialize_config.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/test_misc.py](spacy/tests/test_misc.py)
- [spacy/util.py](spacy/util.py)

</details>



This document covers spaCy's error handling and validation systems, which ensure data integrity, configuration correctness, and graceful error reporting. It details the structured error message system, configuration validation mechanisms, schema-based validation, and pipeline validation strategies used throughout the codebase.

For information about memory management and optimization, see [Memory Management](). For Cython implementation details, see [Cython Implementation]().

---

## Overview

spaCy employs a multi-layered validation and error handling strategy that operates at different stages of the pipeline lifecycle:

- **Compile-time validation**: Schema validation of configuration files and component definitions via Pydantic [spacy/schemas.py:54-70]().
- **Initialization-time validation**: Validation of pipeline components, training settings, and data formats [spacy/language.py:46-53]().
- **Runtime validation**: Input validation, type checking, and constraint enforcement during processing (e.g., `max_length` checks) [spacy/language.py:160-185]().
- **Development-time validation**: Data debugging utilities and pipeline analysis tools [spacy/pipe_analysis.py:46-47]().

The error handling system is designed to provide clear, actionable error messages with error codes that link to documentation, making debugging easier for users.

**Key Design Principles:**
- All errors have unique codes (e.g., `E001`, `W086`) for easy reference [spacy/errors.py:6-12]().
- Validation errors include context and suggestions for fixes [spacy/schemas.py:64-70]().
- Config validation provides detailed error locations using dot notation [spacy/schemas.py:68-70]().
- Schema validation uses Pydantic for type safety and automatic documentation [spacy/schemas.py:18-30]().

---

## Error Message System

spaCy uses a centralized error message system in `spacy/errors.py` that provides consistent, well-documented errors and warnings across the codebase.

### Error Code Metaclass

The `ErrorsWithCodes` metaclass automatically formats error messages with their codes by overriding `__getattribute__` [spacy/errors.py:6-13]().

**Error System Architecture**
```mermaid
graph TB
    subgraph "Error Message System"
        ["ErrorsWithCodes Metaclass"]
        ["Errors Class E001-E999"]
        ["Warnings Class W001-W999"]
        
        ["ErrorsWithCodes Metaclass"] -->|"defines __getattribute__"| ["Errors Class E001-E999"]
        ["ErrorsWithCodes Metaclass"] -->|"defines __getattribute__"| ["Warnings Class W001-W999"]
        
        ["Errors Class E001-E999"] -->|"formatted as"| ErrorMsg["[E001] Error message"]
        ["Warnings Class W001-W999"] -->|"formatted as"| WarnMsg["[W086] Warning message"]
    end
    
    subgraph "Usage in Code"
        RaiseError["raise ValueError(Errors.E001)"]
        WarnUser["warnings.warn(Warnings.W086)"]
        
        ErrorMsg --> RaiseError
        WarnMsg --> WarnUser
    end
```

**Sources:** [spacy/errors.py:6-13](), [spacy/errors.py:50-51](), [spacy/errors.py:226-227]()

### Error and Warning Classes

The `Errors` and `Warnings` classes contain all error and warning messages. The `Errors` class contains terminal failures, while `Warnings` contains non-terminal issues like `W030` (misaligned entities) [spacy/errors.py:98-102]().

| Error Type | Range | Purpose | Example |
|------------|-------|---------|---------|
| `E001-E099` | Component errors | Pipeline component issues | `E002`: Component factory not found |
| `E100-E199` | Data structure errors | Doc/Token/Span issues | `E130`: Unicode configuration error |
| `W001-W099` | Usage warnings | Deprecated or suboptimal usage | `W005`: Doc not parsed for displaCy |
| `W100-W199` | Data warnings | Data quality issues | `W108`: Lemmatizer without POS |

**Sources:** [spacy/errors.py:50-224](), [spacy/errors.py:226-1017]()

### Default Warning Configuration

The `setup_default_warnings()` function configures Python's warning system to filter spaCy-specific warnings appropriately, such as ignoring specific NumPy size changes or showing matcher warnings only once [spacy/errors.py:15-30]().

**Sources:** [spacy/errors.py:15-29](), [spacy/errors.py:31-45]()

---

## Configuration Validation

Configuration validation ensures that `config.cfg` files are well-formed and contain valid values before pipeline initialization.

### Config Loading and Validation

Configuration files are loaded via `util.load_config` [spacy/util.py:752-776]() and validated using Thinc's Config system. The `Language` class uses these configs to build the pipeline [spacy/language.py:194-195]().

**Config Validation Flow**
```mermaid
graph TB
    subgraph "Config Loading Pipeline"
        ["util.load_config"]
        ReadFile["Read config.cfg file"]
        ApplyOverrides["Apply overrides"]
        InterpolateVars["Interpolate variables"]
        
        ["util.load_config"] --> ReadFile
        ReadFile --> ApplyOverrides
        ApplyOverrides --> InterpolateVars
    end
    
    subgraph "Validation Layers"
        SectionOrder["Validate section order"]
        RequiredSections["Check required sections"]
        SchemaValidation["Schema validation"]
        
        InterpolateVars --> SectionOrder
        SectionOrder --> RequiredSections
        RequiredSections --> SchemaValidation
    end
```

**Sources:** [spacy/util.py:752-776](), [spacy/language.py:194-195](), [spacy/util.py:87-89]()

---

## Schema-Based Validation

spaCy uses Pydantic for schema-based validation of configurations, component settings, and training parameters.

### Schema Validation Architecture

```mermaid
graph TB
    subgraph "Schema Hierarchy"
        ["pydantic.BaseModel"]
        
        ["ConfigSchemaNlp"]
        ["ConfigSchemaInit"]
        ["ConfigSchemaTraining"]
        ["TokenPatternSchema"]
        
        ["pydantic.BaseModel"] --> ["ConfigSchemaNlp"]
        ["pydantic.BaseModel"] --> ["ConfigSchemaInit"]
        ["pydantic.BaseModel"] --> ["ConfigSchemaTraining"]
        ["pydantic.BaseModel"] --> ["TokenPatternSchema"]
    end
    
    subgraph "Validation Functions"
        ["validate(schema, obj)"]
        ["get_arg_model(func)"]
        ["validate_init_settings(func, settings)"]
        
        ["ConfigSchemaNlp"] --> ["validate(schema, obj)"]
        ["pydantic.BaseModel"] --> ["get_arg_model(func)"]
        ["get_arg_model(func)"] --> ["validate_init_settings(func, settings)"]
    end
```

**Sources:** [spacy/schemas.py:54-70](), [spacy/schemas.py:81-124](), [spacy/schemas.py:127-155]()

### Core Validation Function

The `validate()` function provides a simple interface for schema validation, returning a list of error messages [spacy/schemas.py:54-70]().

### Function Argument Validation

The `get_arg_model()` function generates Pydantic models from function signatures for runtime validation, specifically handling Cython functions where standard introspection might fail [spacy/schemas.py:81-124]().

### Initialization Settings Validation

The `validate_init_settings()` function validates the `[initialize]` config block against the expected arguments in the method signature [spacy/schemas.py:127-155]().

---

## Pipeline Validation

Pipeline validation ensures that components are compatible and have all required attributes.

### Pipeline Analysis

The `analyze_pipes()` function performs comprehensive pipeline analysis, checking for required attributes and potential conflicts [spacy/pipe_analysis.py:14-68]().

**Pipeline Analysis Flow**
```mermaid
graph TB
    subgraph "Pipeline Analysis Flow"
        ["analyze_pipes(nlp)"]
        
        GetComponents["Get all components"]
        CheckAssigns["Check assigns attributes"]
        CheckRequires["Check requires attributes"]
        CheckScores["Check score metrics"]
        
        ["analyze_pipes(nlp)"] --> GetComponents
        GetComponents --> CheckAssigns
        CheckAssigns --> CheckRequires
        CheckRequires --> CheckScores
    end
```

**Sources:** [spacy/pipe_analysis.py:14-68](), [spacy/language.py:46-47]()

---

## Data Validation

Data validation ensures that training data and annotations are correctly formatted.

### Training Example Validation

The `validate_examples()` function validates training examples for consistency, checking token alignment and annotation format [spacy/training/initialize.py:58]().

**Sources:** [spacy/training/initialize.py:58](), [spacy/language.py:58]()

### Token Pattern Validation

Matcher patterns are validated against the `TokenPatternSchema` to ensure valid attribute keys and operators are used [spacy/schemas.py:161-171]().

---

## Runtime Error Handling & Listeners

### Component Error Handlers

The `Language` pipeline execution can use custom error handlers. If a component fails during a `pipe` operation, spaCy can catch the exception and use a handler to log or raise the error [spacy/language.py:153-154]().

### Listeners Architecture

The Listeners architecture allows multiple components to share a single "backbone" model (like a Transformer or Tok2Vec). Validation ensures that listeners are correctly connected to their upstream components.

**Listener Connection Validation**
```mermaid
graph LR
    subgraph "Code Entity Space"
        NLP["Language Object"]
        Tok2Vec["Tok2Vec Component"]
        Listener["TransformerListener"]
        NER["NER Component"]
    end

    NLP --> Tok2Vec
    Tok2Vec -->|"provides vectors"| Listener
    Listener --> NER
    
    subgraph "Validation Logic"
        CheckFrozen["Check if component is frozen"]
        CheckRetrain["W086: Listener needs frozen component"]
        CheckDegrade["W087: Frozen listener needs component"]
    end

    CheckFrozen -.-> Listener
    CheckRetrain -.-> Listener
```

**Sources:** [spacy/errors.py:120-135](), [spacy/cli/templates/quickstart_training.jinja:65-70]()

### Training Validation

During training, the system validates the relationship between frozen and trainable components. For example, if a component is frozen but its listener is being trained, a warning `W086` or `W087` is issued [spacy/errors.py:120-135]().

---

## Summary

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Error Messages** | Centralized error codes | `ErrorsWithCodes`, `Errors`, `Warnings` |
| **Config Validation** | Configuration file safety | `load_config`, `ConfigSchemaNlp` |
| **Schema Validation** | Type-safe settings | Pydantic, `validate_init_settings` |
| **Pipeline Validation** | Component compatibility | `analyze_pipes`, `validate_attrs` |
| **Data Validation** | Training data integrity | `validate_examples`, `TokenPatternSchema` |
| **Listener Validation** | Backbone model integrity | `TransformerListener`, `W086`, `W087` |

**Sources:** [spacy/errors.py](), [spacy/schemas.py](), [spacy/language.py](), [spacy/util.py]()

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/mpuig.md](.github/contributors/mpuig.md)
- [spacy/lang/bn/__init__.py](spacy/lang/bn/__init__.py)
- [spacy/lang/ca/__init__.py](spacy/lang/ca/__init__.py)
- [spacy/lang/ca/lex_attrs.py](spacy/lang/ca/lex_attrs.py)
- [spacy/lang/ca/punctuation.py](spacy/lang/ca/punctuation.py)
- [spacy/lang/ca/syntax_iterators.py](spacy/lang/ca/syntax_iterators.py)
- [spacy/lang/ca/tokenizer_exceptions.py](spacy/lang/ca/tokenizer_exceptions.py)
- [spacy/lang/da/__init__.py](spacy/lang/da/__init__.py)
- [spacy/lang/de/__init__.py](spacy/lang/de/__init__.py)
- [spacy/lang/el/__init__.py](spacy/lang/el/__init__.py)
- [spacy/lang/en/__init__.py](spacy/lang/en/__init__.py)
- [spacy/lang/es/__init__.py](spacy/lang/es/__init__.py)
- [spacy/lang/fr/__init__.py](spacy/lang/fr/__init__.py)
- [spacy/lang/hu/__init__.py](spacy/lang/hu/__init__.py)
- [spacy/lang/id/__init__.py](spacy/lang/id/__init__.py)
- [spacy/lang/it/__init__.py](spacy/lang/it/__init__.py)
- [spacy/lang/ja/__init__.py](spacy/lang/ja/__init__.py)
- [spacy/lang/ja/tag_map.py](spacy/lang/ja/tag_map.py)
- [spacy/lang/nb/__init__.py](spacy/lang/nb/__init__.py)
- [spacy/lang/nl/__init__.py](spacy/lang/nl/__init__.py)
- [spacy/lang/pl/__init__.py](spacy/lang/pl/__init__.py)
- [spacy/lang/pt/__init__.py](spacy/lang/pt/__init__.py)
- [spacy/lang/ru/__init__.py](spacy/lang/ru/__init__.py)
- [spacy/lang/ru/lemmatizer.py](spacy/lang/ru/lemmatizer.py)
- [spacy/lang/ru/stop_words.py](spacy/lang/ru/stop_words.py)
- [spacy/lang/ru/tokenizer_exceptions.py](spacy/lang/ru/tokenizer_exceptions.py)
- [spacy/lang/sv/__init__.py](spacy/lang/sv/__init__.py)
- [spacy/lang/th/__init__.py](spacy/lang/th/__init__.py)
- [spacy/lang/uk/__init__.py](spacy/lang/uk/__init__.py)
- [spacy/lang/uk/lemmatizer.py](spacy/lang/uk/lemmatizer.py)
- [spacy/lang/zh/__init__.py](spacy/lang/zh/__init__.py)
- [spacy/ml/models/multi_task.py](spacy/ml/models/multi_task.py)
- [spacy/tests/conftest.py](spacy/tests/conftest.py)
- [spacy/tests/lang/ca/__init__.py](spacy/tests/lang/ca/__init__.py)
- [spacy/tests/lang/ca/test_exception.py](spacy/tests/lang/ca/test_exception.py)
- [spacy/tests/lang/ca/test_prefix_suffix_infix.py](spacy/tests/lang/ca/test_prefix_suffix_infix.py)
- [spacy/tests/lang/ca/test_text.py](spacy/tests/lang/ca/test_text.py)
- [spacy/tests/lang/it/test_prefix_suffix_infix.py](spacy/tests/lang/it/test_prefix_suffix_infix.py)
- [spacy/tests/lang/ja/test_lemmatization.py](spacy/tests/lang/ja/test_lemmatization.py)
- [spacy/tests/lang/ja/test_morphologizer_factory.py](spacy/tests/lang/ja/test_morphologizer_factory.py)
- [spacy/tests/lang/ja/test_tokenizer.py](spacy/tests/lang/ja/test_tokenizer.py)
- [spacy/tests/lang/ko/test_lemmatization.py](spacy/tests/lang/ko/test_lemmatization.py)
- [spacy/tests/lang/pl/test_text.py](spacy/tests/lang/pl/test_text.py)
- [spacy/tests/lang/ru/test_lemmatizer.py](spacy/tests/lang/ru/test_lemmatizer.py)
- [spacy/tests/lang/uk/test_lemmatizer.py](spacy/tests/lang/uk/test_lemmatizer.py)
- [spacy/tests/lang/zh/__init__.py](spacy/tests/lang/zh/__init__.py)
- [spacy/tests/lang/zh/test_serialize.py](spacy/tests/lang/zh/test_serialize.py)
- [spacy/tests/lang/zh/test_text.py](spacy/tests/lang/zh/test_text.py)
- [spacy/tests/lang/zh/test_tokenizer.py](spacy/tests/lang/zh/test_tokenizer.py)
- [spacy/tests/training/test_pretraining.py](spacy/tests/training/test_pretraining.py)

</details>



spaCy is designed to be a multilingual library, supporting a wide range of languages through a modular architecture. Each language is represented by a specific subclass of `Language`, which encapsulates the rules, data, and logic necessary to process text in that language. This includes everything from basic tokenization rules to language-specific pipeline components like lemmatizers. spaCy currently supports tokenization and training for over 70 languages.

### Multilingual Architecture

The core of spaCy's language support lies in the `spacy.lang` module. Every supported language has its own directory containing a `Language` subclass and a `Defaults` class (or a configuration block). The `Language` subclass defines the language code (e.g., `en`, `de`, `zh`), while the `Defaults` class provides the specific data required for the `Tokenizer` and other components.

#### Language to Code Entity Mapping

The following diagram illustrates how natural language concepts are mapped to specific classes and files within the spaCy codebase.

**Bridging Language Concepts to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["English (en)"]
        B["Chinese (zh)"]
        C["Russian (ru)"]
        D["Thai (th)"]
        E["Japanese (ja)"]
    end

    subgraph "Code Entity Space"
        direction TB
        L_EN["class English(Language)"]
        L_ZH["class Chinese(Language)"]
        L_RU["class Russian(Language)"]
        L_TH["class Thai(Language)"]
        L_JA["class Japanese(Language)"]
        
        D_EN["class EnglishDefaults(BaseDefaults)"]
        D_ZH["DEFAULT_CONFIG (str)"]
        D_TH["class ThaiDefaults(BaseDefaults)"]
        
        T_ZH["class ChineseTokenizer(DummyTokenizer)"]
        T_TH["class ThaiTokenizer(DummyTokenizer)"]
        T_JA["class JapaneseTokenizer(DummyTokenizer)"]
        LEM_RU["class RussianLemmatizer(Lemmatizer)"]
    end

    A --> L_EN
    B --> L_ZH
    C --> L_RU
    D --> L_TH
    E --> L_JA
    
    L_EN --> D_EN
    L_ZH --> D_ZH
    L_ZH --> T_ZH
    L_RU --> LEM_RU
    L_TH --> D_TH
    L_TH --> T_TH
    L_JA --> T_JA

    style L_EN stroke-dasharray: 5 5
    style L_ZH stroke-dasharray: 5 5
    style L_RU stroke-dasharray: 5 5
    style L_TH stroke-dasharray: 5 5
    style L_JA stroke-dasharray: 5 5
```
**Sources:** [spacy/lang/en/__init__.py:22-24](), [spacy/lang/zh/__init__.py:56-57](), [spacy/lang/ru/lemmatizer.py:14-14](), [spacy/lang/th/__init__.py:47-49](), [spacy/lang/ja/__init__.py:42-42]()

### Language Data & Tokenizer Exceptions

Each language requires specific data to handle linguistic nuances during tokenization and initial processing. This data is typically stored in the `Defaults` class of the language module. Key data types include:

*   **Tokenizer Exceptions:** Rules for splitting or merging specific strings (e.g., "don't" in English) [spacy/lang/en/__init__.py:15-15]().
*   **Punctuation Rules:** Regular expressions for prefixes, suffixes, and infixes [spacy/lang/id/__init__.py:11-13]().
*   **Stop Words:** Lists of common words usually filtered out in NLP tasks [spacy/lang/da/__init__.py:14-14]().
*   **Lexical Attributes:** Functions to calculate properties like `is_num` or `like_url` based on the token text [spacy/lang/en/__init__.py:17-17]().

For example, the English implementation `EnglishDefaults` inherits from `BaseDefaults` to wire these constants into the pipeline [spacy/lang/en/__init__.py:14-20]().

For details on how these data structures are organized and applied, see **[Language Data & Tokenizer Exceptions](#8.1)**.

**Sources:** [spacy/lang/en/__init__.py:14-20](), [spacy/lang/id/__init__.py:9-16](), [spacy/lang/da/__init__.py:9-15]()

### Specialized Tokenization

While many Western languages use a standard rule-based tokenizer, some languages require external libraries or specialized logic to handle scripts without whitespace or complex segmentation needs.

*   **Chinese (`zh`):** Uses a `ChineseTokenizer` that supports different segmenters like `jieba`, `pkuseg`, or character-based splitting [spacy/lang/zh/__init__.py:56-75]().
*   **Thai (`th`):** Implements a `ThaiTokenizer` that wraps the `PyThaiNLP` library [spacy/lang/th/__init__.py:23-38]().
*   **Japanese (`ja`):** Uses a `JapaneseTokenizer` wrapping `SudachiPy`, supporting multiple split modes (A, B, or C) to handle sub-tokens [spacy/lang/ja/__init__.py:42-91]().
*   **External Dependencies:** Languages like Japanese and Korean require external packages, which are verified in tests via `pytest.importorskip` [spacy/tests/conftest.py:251-266]().

**Sources:** [spacy/lang/zh/__init__.py:39-47](), [spacy/lang/th/__init__.py:23-38](), [spacy/lang/ja/__init__.py:42-91](), [spacy/tests/conftest.py:251-266]()

### Language-Specific Components

Beyond tokenization, some languages implement custom versions of standard pipeline components. A common example is the `Lemmatizer`.

*   **Russian & Ukrainian:** These languages share a `RussianLemmatizer` base that integrates with `pymorphy2` or `pymorphy3` to handle complex Slavic morphology [spacy/lang/ru/lemmatizer.py:14-53](), [spacy/lang/uk/lemmatizer.py:10-20]().
*   **English:** Uses an `EnglishLemmatizer` which is registered as a factory via `@English.factory` [spacy/lang/en/__init__.py:27-48]().
*   **Polish:** Implements a `PolishLemmatizer` using a `pos_lookup` mode by default [spacy/lang/pl/__init__.py:31-52]().

**Pipeline Component Registration**
```mermaid
graph LR
    subgraph "Registry System"
        R["@Language.factory"]
    end

    subgraph "Language Modules"
        EN["spacy.lang.en"]
        RU["spacy.lang.ru"]
        UK["spacy.lang.uk"]
        PL["spacy.lang.pl"]
    end

    EN -- "lemmatizer" --> R
    RU -- "lemmatizer" --> R
    UK -- "lemmatizer" --> R
    PL -- "lemmatizer" --> R

    R --> C["Pipeline Initialization"]
```
**Sources:** [spacy/lang/en/__init__.py:27-37](), [spacy/lang/ru/lemmatizer.py:14-24](), [spacy/lang/uk/lemmatizer.py:10-20](), [spacy/lang/pl/__init__.py:31-41]()

### Adding a New Language

Adding support for a new language involves creating a new directory in `spacy/lang`, defining the `Language` and `Defaults` classes, and providing the necessary linguistic data files. This process ensures that the new language can be instantiated using `spacy.blank("code")` and used to train new models. The language must also be registered in the language registry to be accessible via `util.get_lang_class` [spacy/tests/conftest.py:4-5]().

For a step-by-step guide on the implementation requirements and registration process, see **[Adding a New Language](#8.2)**.

**Sources:** [spacy/lang/id/__init__.py:19-21](), [spacy/lang/th/__init__.py:47-49](), [spacy/tests/conftest.py:54-56]()

---

# Page: Language Data & Tokenizer Exceptions

# Language Data & Tokenizer Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/aajanki.md](.github/contributors/aajanki.md)
- [.github/contributors/alexcombessie.md](.github/contributors/alexcombessie.md)
- [.github/contributors/aniruddha-adhikary.md](.github/contributors/aniruddha-adhikary.md)
- [.github/contributors/erip.md](.github/contributors/erip.md)
- [.github/contributors/idoshr.md](.github/contributors/idoshr.md)
- [.github/contributors/jonesmartins.md](.github/contributors/jonesmartins.md)
- [.github/contributors/mauryaland.md](.github/contributors/mauryaland.md)
- [spacy/lang/bn/__init__.py](spacy/lang/bn/__init__.py)
- [spacy/lang/bn/punctuation.py](spacy/lang/bn/punctuation.py)
- [spacy/lang/bn/stop_words.py](spacy/lang/bn/stop_words.py)
- [spacy/lang/bn/tokenizer_exceptions.py](spacy/lang/bn/tokenizer_exceptions.py)
- [spacy/lang/char_classes.py](spacy/lang/char_classes.py)
- [spacy/lang/da/__init__.py](spacy/lang/da/__init__.py)
- [spacy/lang/de/__init__.py](spacy/lang/de/__init__.py)
- [spacy/lang/de/punctuation.py](spacy/lang/de/punctuation.py)
- [spacy/lang/de/syntax_iterators.py](spacy/lang/de/syntax_iterators.py)
- [spacy/lang/de/tokenizer_exceptions.py](spacy/lang/de/tokenizer_exceptions.py)
- [spacy/lang/el/syntax_iterators.py](spacy/lang/el/syntax_iterators.py)
- [spacy/lang/en/__init__.py](spacy/lang/en/__init__.py)
- [spacy/lang/en/lex_attrs.py](spacy/lang/en/lex_attrs.py)
- [spacy/lang/en/punctuation.py](spacy/lang/en/punctuation.py)
- [spacy/lang/en/stop_words.py](spacy/lang/en/stop_words.py)
- [spacy/lang/en/syntax_iterators.py](spacy/lang/en/syntax_iterators.py)
- [spacy/lang/en/tokenizer_exceptions.py](spacy/lang/en/tokenizer_exceptions.py)
- [spacy/lang/es/__init__.py](spacy/lang/es/__init__.py)
- [spacy/lang/es/stop_words.py](spacy/lang/es/stop_words.py)
- [spacy/lang/es/syntax_iterators.py](spacy/lang/es/syntax_iterators.py)
- [spacy/lang/es/tokenizer_exceptions.py](spacy/lang/es/tokenizer_exceptions.py)
- [spacy/lang/fa/syntax_iterators.py](spacy/lang/fa/syntax_iterators.py)
- [spacy/lang/fi/lex_attrs.py](spacy/lang/fi/lex_attrs.py)
- [spacy/lang/fi/punctuation.py](spacy/lang/fi/punctuation.py)
- [spacy/lang/fi/stop_words.py](spacy/lang/fi/stop_words.py)
- [spacy/lang/fi/tokenizer_exceptions.py](spacy/lang/fi/tokenizer_exceptions.py)
- [spacy/lang/fr/__init__.py](spacy/lang/fr/__init__.py)
- [spacy/lang/fr/punctuation.py](spacy/lang/fr/punctuation.py)
- [spacy/lang/fr/stop_words.py](spacy/lang/fr/stop_words.py)
- [spacy/lang/fr/syntax_iterators.py](spacy/lang/fr/syntax_iterators.py)
- [spacy/lang/he/stop_words.py](spacy/lang/he/stop_words.py)
- [spacy/lang/hu/__init__.py](spacy/lang/hu/__init__.py)
- [spacy/lang/hu/stop_words.py](spacy/lang/hu/stop_words.py)
- [spacy/lang/id/__init__.py](spacy/lang/id/__init__.py)
- [spacy/lang/id/syntax_iterators.py](spacy/lang/id/syntax_iterators.py)
- [spacy/lang/it/__init__.py](spacy/lang/it/__init__.py)
- [spacy/lang/it/stop_words.py](spacy/lang/it/stop_words.py)
- [spacy/lang/ko/lex_attrs.py](spacy/lang/ko/lex_attrs.py)
- [spacy/lang/ko/stop_words.py](spacy/lang/ko/stop_words.py)
- [spacy/lang/lex_attrs.py](spacy/lang/lex_attrs.py)
- [spacy/lang/nb/__init__.py](spacy/lang/nb/__init__.py)
- [spacy/lang/nb/punctuation.py](spacy/lang/nb/punctuation.py)
- [spacy/lang/nb/syntax_iterators.py](spacy/lang/nb/syntax_iterators.py)
- [spacy/lang/nb/tokenizer_exceptions.py](spacy/lang/nb/tokenizer_exceptions.py)
- [spacy/lang/nl/__init__.py](spacy/lang/nl/__init__.py)
- [spacy/lang/nl/stop_words.py](spacy/lang/nl/stop_words.py)
- [spacy/lang/pl/__init__.py](spacy/lang/pl/__init__.py)
- [spacy/lang/pt/__init__.py](spacy/lang/pt/__init__.py)
- [spacy/lang/pt/tokenizer_exceptions.py](spacy/lang/pt/tokenizer_exceptions.py)
- [spacy/lang/punctuation.py](spacy/lang/punctuation.py)
- [spacy/lang/sv/__init__.py](spacy/lang/sv/__init__.py)
- [spacy/lang/sv/syntax_iterators.py](spacy/lang/sv/syntax_iterators.py)
- [spacy/lang/sv/tokenizer_exceptions.py](spacy/lang/sv/tokenizer_exceptions.py)
- [spacy/lang/th/__init__.py](spacy/lang/th/__init__.py)
- [spacy/tests/lang/bn/test_tokenizer.py](spacy/tests/lang/bn/test_tokenizer.py)
- [spacy/tests/lang/de/test_exceptions.py](spacy/tests/lang/de/test_exceptions.py)
- [spacy/tests/lang/de/test_prefix_suffix_infix.py](spacy/tests/lang/de/test_prefix_suffix_infix.py)
- [spacy/tests/lang/de/test_text.py](spacy/tests/lang/de/test_text.py)
- [spacy/tests/lang/en/test_exceptions.py](spacy/tests/lang/en/test_exceptions.py)
- [spacy/tests/lang/en/test_sbd.py](spacy/tests/lang/en/test_sbd.py)
- [spacy/tests/lang/en/test_text.py](spacy/tests/lang/en/test_text.py)
- [spacy/tests/lang/es/test_noun_chunks.py](spacy/tests/lang/es/test_noun_chunks.py)
- [spacy/tests/lang/fi/test_text.py](spacy/tests/lang/fi/test_text.py)
- [spacy/tests/lang/fi/test_tokenizer.py](spacy/tests/lang/fi/test_tokenizer.py)
- [spacy/tests/lang/he/test_tokenizer.py](spacy/tests/lang/he/test_tokenizer.py)
- [spacy/tests/lang/hu/test_tokenizer.py](spacy/tests/lang/hu/test_tokenizer.py)
- [spacy/tests/lang/it/test_stopwords.py](spacy/tests/lang/it/test_stopwords.py)
- [spacy/tests/lang/test_attrs.py](spacy/tests/lang/test_attrs.py)
- [spacy/tests/tokenizer/test_exceptions.py](spacy/tests/tokenizer/test_exceptions.py)

</details>



Language data in spaCy provides the necessary linguistic resources to customize the behavior of the `Tokenizer` and other components for specific languages. This data includes rules for splitting tokens (prefixes, suffixes, infixes), hard-coded exceptions for abbreviations and contractions, and metadata like stop words and lexical attribute getters.

## 1. Core Language Data Structures

The customization of a `Language` instance is driven by several key data structures defined in `spacy/lang`. These structures are passed to the `Tokenizer` during initialization to ensure that language-specific nuances (like English contractions or Thai word segmentation) are handled correctly.

### 1.1 Tokenizer Exceptions
Exceptions are hard-coded maps where a single string is explicitly split into a sequence of token dictionaries. Each dictionary defines the `ORTH` (the verbatim text) and optionally the `NORM` (normalized form) of the resulting tokens.

*   **`BASE_EXCEPTIONS`**: Shared exceptions across many languages, such as emoticons and basic whitespace handling [spacy/lang/tokenizer_exceptions.py:60-251]().
*   **Language-Specific Exceptions**: Defined in `tokenizer_exceptions.py` within each language folder (e.g., `spacy/lang/en/tokenizer_exceptions.py`). These handle:
    *   **Contractions**: e.g., English "don't" → `[{ORTH: "do"}, {ORTH: "n't", NORM: "not"}]` [spacy/lang/en/tokenizer_exceptions.py:252-255]().
    *   **Abbreviations**: e.g., Spanish "Ud." → `[{ORTH: "Ud.", NORM: "usted"}]` [spacy/lang/es/tokenizer_exceptions.py:20]().
    *   **Clitics**: e.g., Swedish verbs merged with pronouns like "driveru" → `[{ORTH: "driver"}, {ORTH: "u", NORM: "du"}]` [spacy/lang/sv/tokenizer_exceptions.py:10-23]().
*   **Exclusion Logic**: Some languages like Polish filter `BASE_EXCEPTIONS` to remove specific patterns, such as those ending in a period [spacy/lang/pl/__init__.py:12-14]().

### 1.2 Punctuation Rules
Punctuation handling is governed by regular expressions defined in `punctuation.py` and supported by `char_classes.py`.
1.  **Prefixes**: Characters at the beginning (e.g., `$`, `(`, `"`) [spacy/lang/lex_attrs.py:65-69]().
2.  **Suffixes**: Characters at the end (e.g., `!`, `)`, `,`) [spacy/lang/lex_attrs.py:72-74]().
3.  **Infixes**: Characters that split a string in the middle (e.g., `-`, `/`, `...`).

### 1.3 Lexical Attributes (`lex_attrs.py`)
Lexical attributes are functions that compute properties of a string without needing context. These are stored in the `LEX_ATTRS` dictionary [spacy/lang/lex_attrs.py:190-213]().

| Attribute | Function | Description |
| :--- | :--- | :--- |
| `IS_PUNCT` | `is_punct` | Checks if all chars are Unicode punctuation category "P" [spacy/lang/lex_attrs.py:25-29](). |
| `LIKE_NUM` | `like_num` | Detects digits, fractions, and language-specific number words [spacy/lang/lex_attrs.py:39-50](). |
| `LIKE_URL` | `like_url` | Uses protocol checks and TLD matching to identify URLs [spacy/lang/lex_attrs.py:89-114](). |
| `SHAPE` | `word_shape` | Transforms string into a representation of its orthography (e.g., "Spacy" -> "Xxxxx") [spacy/lang/lex_attrs.py:117-141](). |

**Sources:**
* [spacy/lang/tokenizer_exceptions.py:1-257]()
* [spacy/lang/lex_attrs.py:1-213]()
* [spacy/lang/en/tokenizer_exceptions.py:1-267]()
* [spacy/lang/pl/__init__.py:12-14]()

---

## 2. Data Flow: From Raw Text to Tokens

The `Tokenizer` uses language data in a specific order of precedence. It first checks for special case exceptions before falling back to regex-based splitting. For languages like Thai, the default tokenizer is replaced by a `ThaiTokenizer` which utilizes external libraries like `pythainlp` for segmentation [spacy/lang/th/__init__.py:23-38]().

### Tokenization Logic Diagram
The following diagram illustrates how the `Tokenizer` utilizes the data defined in the `lang` module.

**Tokenizer Execution Flow**
```mermaid
graph TD
    A["Raw Text String"] --> B{"Special Case?"}
    B -- "Match in TOKENIZER_EXCEPTIONS" --> C["Apply Exception Map (ORTH/NORM)"]
    B -- "No Match" --> D["Apply Prefix Rules"]
    D --> E["Apply Suffix Rules"]
    E --> F["Apply Infix Rules"]
    F --> G["URL Matcher Check (URL_MATCH)"]
    G -- "Match Found" --> H["Keep as Single Token"]
    G -- "No Match" --> I["Final Token Stream"]
    C --> I
    H --> I
```

**Sources:**
* [spacy/lang/lex_attrs.py:89-114]()
* [spacy/lang/tokenizer_exceptions.py:9-57]()
* [spacy/lang/en/tokenizer_exceptions.py:252-255]()
* [spacy/lang/th/__init__.py:35-38]()

---

## 3. Character Classes & Regex Components

To maintain consistency across languages, spaCy defines reusable character sets in `spacy/lang/char_classes.py`. These constants are used to build the complex regexes for prefixes, suffixes, and infixes.

### Key Character Sets
*   **Scripts**: Defines ranges for `_hebrew`, `_hindi`, `_latin_standard`, `_cjk`, `_ethiopic`, `_bengali`, `_kannada`, `_tamil`, `_telugu`, and `_hangul` [spacy/lang/char_classes.py:5-46]().
*   **Diacritics**: Extensive lists for Latin supplements and extended sets (A through E) used in languages like French, Polish, and Vietnamese [spacy/lang/char_classes.py:39-123]().
*   **Helper Functions**: `split_chars`, `merge_chars`, and `group_chars` facilitate the transformation of these ranges into valid regex components [spacy/lang/char_classes.py:1-3]().

### Language-Specific Implementation
Each language class (e.g., `English`, `German`, `Indonesian`) defines a `Defaults` class inheriting from `BaseDefaults` to register these rules [spacy/lang/en/__init__.py:14-24](), [spacy/lang/id/__init__.py:9-21]().

**Sources:**
* [spacy/lang/char_classes.py:1-142]()
* [spacy/lang/en/__init__.py:14-24]()
* [spacy/lang/id/__init__.py:9-21]()

---

## 4. System Mapping: Natural Language to Code Entities

This section bridges the linguistic concepts to the specific code entities that implement them within the spaCy architecture.

**Entity Mapping: Language Data to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["Contractions/Abbreviations"]
        Punct["Punctuation Rules"]
        Stop["Stop Words"]
        Attr["Lexical Properties"]
        Chunks["Noun Phrases"]
    end

    subgraph "Code Entity Space (spacy/lang/)"
        Direction --> Exc["tokenizer_exceptions.py (_exc)"]
        Punct --> Rules["punctuation.py (TOKENIZER_PREFIXES)"]
        Stop --> SW["stop_words.py (STOP_WORDS)"]
        Attr --> LA["lex_attrs.py (LEX_ATTRS)"]
        Chunks --> SI["syntax_iterators.py (noun_chunks)"]
    end

    subgraph "Core Engine"
        Exc --> T["Tokenizer Class"]
        Rules --> T
        LA --> V["Vocab Class"]
        SI --> D["Doc.noun_chunks"]
    end
```

### Key Functions and Classes
*   **`update_exc`**: A utility function used to merge the `BASE_EXCEPTIONS` with language-specific dictionaries [spacy/lang/en/tokenizer_exceptions.py:4]().
*   **`noun_chunks`**: Language-specific iterators that yield base noun phrases based on dependency labels. For Spanish, this includes logic to eliminate left-attached prepositions like "de" or "del" [spacy/lang/es/syntax_iterators.py:8-74]().
*   **`BaseDefaults`**: The base class for language-specific configuration, providing a unified interface for the tokenizer and lexical attributes [spacy/lang/en/__init__.py:14-20]().

**Sources:**
* [spacy/lang/en/tokenizer_exceptions.py:4]()
* [spacy/lang/lex_attrs.py:190-213]()
* [spacy/lang/es/syntax_iterators.py:8-76]()
* [spacy/lang/en/__init__.py:14-20]()

---

## 5. Summary Table: Language Customization Files

| File | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `char_classes.py` | Low-level regex building blocks | `_latin_standard`, `_cjk`, `_bengali` [spacy/lang/char_classes.py:7-33]() |
| `tokenizer_exceptions.py` | Explicit string-to-token mappings | `_exc`, `BASE_EXCEPTIONS`, `ORTH`, `NORM` [spacy/lang/en/tokenizer_exceptions.py:7-11]() |
| `punctuation.py` | Regex patterns for splitting | `TOKENIZER_PREFIXES`, `TOKENIZER_SUFFIXES`, `TOKENIZER_INFIXES` [spacy/lang/id/punctuation.py:3]() |
| `lex_attrs.py` | Non-contextual token attributes | `LEX_ATTRS`, `is_stop`, `like_num`, `like_url` [spacy/lang/lex_attrs.py:190-213]() |
| `stop_words.py` | List of high-frequency words | `STOP_WORDS` [spacy/lang/en/stop_words.py:9]() |
| `syntax_iterators.py` | Context-aware phrase extraction | `noun_chunks`, `SYNTAX_ITERATORS` [spacy/lang/es/syntax_iterators.py:76]() |

**Sources:**
* [spacy/lang/char_classes.py:1-142]()
* [spacy/lang/tokenizer_exceptions.py:1-257]()
* [spacy/lang/lex_attrs.py:190-213]()
* [spacy/lang/en/__init__.py:1-20]()
* [spacy/lang/es/syntax_iterators.py:8-76]()

---

# Page: Adding a New Language

# Adding a New Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributors/b1uec0in.md](.github/contributors/b1uec0in.md)
- [.github/contributors/cedar101.md](.github/contributors/cedar101.md)
- [.github/contributors/mpuig.md](.github/contributors/mpuig.md)
- [.github/contributors/munozbravo.md](.github/contributors/munozbravo.md)
- [.github/contributors/osori.md](.github/contributors/osori.md)
- [extra/DEVELOPER_DOCS/Code Conventions.md](extra/DEVELOPER_DOCS/Code Conventions.md)
- [extra/DEVELOPER_DOCS/Language.md](extra/DEVELOPER_DOCS/Language.md)
- [extra/DEVELOPER_DOCS/README.md](extra/DEVELOPER_DOCS/README.md)
- [spacy/lang/ca/__init__.py](spacy/lang/ca/__init__.py)
- [spacy/lang/ca/lemmatizer.py](spacy/lang/ca/lemmatizer.py)
- [spacy/lang/ca/lex_attrs.py](spacy/lang/ca/lex_attrs.py)
- [spacy/lang/ca/punctuation.py](spacy/lang/ca/punctuation.py)
- [spacy/lang/ca/syntax_iterators.py](spacy/lang/ca/syntax_iterators.py)
- [spacy/lang/ca/tokenizer_exceptions.py](spacy/lang/ca/tokenizer_exceptions.py)
- [spacy/lang/el/__init__.py](spacy/lang/el/__init__.py)
- [spacy/lang/es/lemmatizer.py](spacy/lang/es/lemmatizer.py)
- [spacy/lang/es/lex_attrs.py](spacy/lang/es/lex_attrs.py)
- [spacy/lang/fr/lemmatizer.py](spacy/lang/fr/lemmatizer.py)
- [spacy/lang/ja/__init__.py](spacy/lang/ja/__init__.py)
- [spacy/lang/ja/tag_map.py](spacy/lang/ja/tag_map.py)
- [spacy/lang/ko/__init__.py](spacy/lang/ko/__init__.py)
- [spacy/lang/ko/examples.py](spacy/lang/ko/examples.py)
- [spacy/lang/ko/punctuation.py](spacy/lang/ko/punctuation.py)
- [spacy/lang/ko/tag_map.py](spacy/lang/ko/tag_map.py)
- [spacy/lang/nl/lemmatizer.py](spacy/lang/nl/lemmatizer.py)
- [spacy/lang/pl/lemmatizer.py](spacy/lang/pl/lemmatizer.py)
- [spacy/lang/ru/__init__.py](spacy/lang/ru/__init__.py)
- [spacy/lang/ru/lemmatizer.py](spacy/lang/ru/lemmatizer.py)
- [spacy/lang/ru/stop_words.py](spacy/lang/ru/stop_words.py)
- [spacy/lang/ru/tokenizer_exceptions.py](spacy/lang/ru/tokenizer_exceptions.py)
- [spacy/lang/uk/__init__.py](spacy/lang/uk/__init__.py)
- [spacy/lang/uk/lemmatizer.py](spacy/lang/uk/lemmatizer.py)
- [spacy/lang/zh/__init__.py](spacy/lang/zh/__init__.py)
- [spacy/ml/models/multi_task.py](spacy/ml/models/multi_task.py)
- [spacy/tests/conftest.py](spacy/tests/conftest.py)
- [spacy/tests/lang/ca/__init__.py](spacy/tests/lang/ca/__init__.py)
- [spacy/tests/lang/ca/test_exception.py](spacy/tests/lang/ca/test_exception.py)
- [spacy/tests/lang/ca/test_prefix_suffix_infix.py](spacy/tests/lang/ca/test_prefix_suffix_infix.py)
- [spacy/tests/lang/ca/test_text.py](spacy/tests/lang/ca/test_text.py)
- [spacy/tests/lang/en/test_tokenizer.py](spacy/tests/lang/en/test_tokenizer.py)
- [spacy/tests/lang/es/test_text.py](spacy/tests/lang/es/test_text.py)
- [spacy/tests/lang/hi/test_text.py](spacy/tests/lang/hi/test_text.py)
- [spacy/tests/lang/it/test_prefix_suffix_infix.py](spacy/tests/lang/it/test_prefix_suffix_infix.py)
- [spacy/tests/lang/it/test_text.py](spacy/tests/lang/it/test_text.py)
- [spacy/tests/lang/ja/test_lemmatization.py](spacy/tests/lang/ja/test_lemmatization.py)
- [spacy/tests/lang/ja/test_morphologizer_factory.py](spacy/tests/lang/ja/test_morphologizer_factory.py)
- [spacy/tests/lang/ja/test_tokenizer.py](spacy/tests/lang/ja/test_tokenizer.py)
- [spacy/tests/lang/ko/__init__.py](spacy/tests/lang/ko/__init__.py)
- [spacy/tests/lang/ko/test_lemmatization.py](spacy/tests/lang/ko/test_lemmatization.py)
- [spacy/tests/lang/ko/test_tokenizer.py](spacy/tests/lang/ko/test_tokenizer.py)
- [spacy/tests/lang/pl/test_text.py](spacy/tests/lang/pl/test_text.py)
- [spacy/tests/lang/ru/test_lemmatizer.py](spacy/tests/lang/ru/test_lemmatizer.py)
- [spacy/tests/lang/test_lemmatizers.py](spacy/tests/lang/test_lemmatizers.py)
- [spacy/tests/lang/uk/test_lemmatizer.py](spacy/tests/lang/uk/test_lemmatizer.py)
- [spacy/tests/lang/zh/__init__.py](spacy/tests/lang/zh/__init__.py)
- [spacy/tests/lang/zh/test_serialize.py](spacy/tests/lang/zh/test_serialize.py)
- [spacy/tests/lang/zh/test_text.py](spacy/tests/lang/zh/test_text.py)
- [spacy/tests/lang/zh/test_tokenizer.py](spacy/tests/lang/zh/test_tokenizer.py)
- [spacy/tests/training/test_pretraining.py](spacy/tests/training/test_pretraining.py)

</details>



Adding a new language to spaCy involves creating a language-specific subclass, defining linguistic rules (like tokenization exceptions and stop words), and potentially integrating external segmenters for languages that do not use whitespace (e.g., Japanese, Chinese, or Korean).

## 1. High-Level Architecture

The integration of a new language is centered around the `Language` class and its `Defaults`. The system uses a registry-based approach to resolve language-specific components at runtime.

### Data Flow: Language Initialization
The following diagram shows how a language class is instantiated and how it pulls in its specific data.

**Language Class Construction**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["util.get_lang_class(lang_id)"] --> B["Language Subclass (e.g., Japanese)"]
        B --> C["BaseDefaults"]
        C --> D["stop_words.py"]
        C --> E["tokenizer_exceptions.py"]
        C --> F["punctuation.py"]
        B --> G["@tokenizers registry"]
    end

    subgraph "Natural Language Space"
        H["'ja' / 'ko' / 'en'"] -.-> A
        I["Stop Word List"] -.-> D
        J["Special Abbreviations"] -.-> E
    end
```
**Sources:** [spacy/lang/ja/__init__.py:11-32](), [spacy/lang/ko/__init__.py:85-96](), [spacy/tests/conftest.py:4-5]()

---

## 2. Creating the Language Class

Every language must have a directory in `spacy/lang/` named after its ISO code (e.g., `spacy/lang/ko/` for Korean). The `__init__.py` file defines the `Defaults` and the `Language` subclass.

### Step 1: Define Defaults
The `Defaults` class (inheriting from `BaseDefaults`) holds the static linguistic data.

| Attribute | Description | Example Source |
| --- | --- | --- |
| `tokenizer_exceptions` | Dictionary of special cases (e.g., "don't" -> "do", "n't") | [spacy/lang/ru/__init__.py:17-17]() |
| `stop_words` | A set of high-frequency words to be ignored | [spacy/lang/ja/__init__.py:20-20]() |
| `lex_attr_getters` | Functions to compute attributes like `IS_PUNCT` | [spacy/lang/ko/__init__.py:87-87]() |
| `infixes` / `suffixes` | Regular expressions for the tokenizer | [spacy/lang/ko/__init__.py:90-91]() |

### Step 2: Define the Language Subclass
The subclass must set the `lang` property and point to its `Defaults`.

```python
# Example: spacy/lang/ko/__init__.py
class KoreanDefaults(BaseDefaults):
    config = load_config_from_str(DEFAULT_CONFIG)
    lex_attr_getters = LEX_ATTRS
    stop_words = STOP_WORDS
    writing_system = {"direction": "ltr", "has_case": False, "has_letters": False}
    infixes = TOKENIZER_INFIXES

class Korean(Language):
    lang = "ko"
    Defaults = KoreanDefaults
```
**Sources:** [spacy/lang/ko/__init__.py:85-96](), [spacy/lang/ru/__init__.py:24-26]()

---

## 3. Implementing Tokenization

For many languages, the standard `spacy.Tokenizer` is sufficient. However, for languages requiring morphological segmentation (like Japanese or Korean), you must implement a custom tokenizer.

### Custom Tokenizer Factory
Custom tokenizers are registered using the `@registry.tokenizers` decorator. This allows the `config.cfg` to specify which tokenizer to use.

**Tokenizer Implementation Pattern**
```mermaid
graph LR
    subgraph "Code Entity Space"
        NLP["Language(vocab)"] --> FACT["tokenizer_factory"]
        FACT --> TOK["CustomTokenizer(DummyTokenizer)"]
        TOK --> EXT["External Library (e.g., MeCab, Sudachi)"]
        TOK -- "__call__(text)" --> DOC["Doc Object"]
    end

    subgraph "External Dependencies"
        EXT --- NAT["natto-py (MeCab)"]
        EXT --- SUD["SudachiPy"]
    end
```
**Sources:** [spacy/lang/ja/__init__.py:35-53](), [spacy/lang/ko/__init__.py:30-54](), [spacy/lang/zh/__init__.py:49-53]()

### Implementation Example: Korean
The Korean tokenizer uses `natto-py` to interface with MeCab. It overrides `__call__` to convert external tool output into a spaCy `Doc` object [spacy/lang/ko/__init__.py:51-64]().

Key requirements for custom tokenizers:
1. **Inheritance**: Inherit from `DummyTokenizer` [spacy/lang/zh/__init__.py:56-56]().
2. **Serialization**: Implement `to_disk`/`from_disk` and `to_bytes`/`from_bytes` if the tokenizer has state or configuration [spacy/lang/ja/__init__.py:161-175]().
3. **Doc Creation**: Use `Doc(self.vocab, words=words, spaces=spaces)` to ensure the `Doc` is correctly backed by the shared `Vocab` [spacy/lang/zh/__init__.py:95-95]().

---

## 4. Language-Specific Lemmatization

If a language requires logic beyond simple lookup tables, you can implement a custom lemmatizer component.

For example, the `RussianLemmatizer` inherits from the base `Lemmatizer` and integrates `pymorphy3` for morphological analysis [spacy/lang/ru/lemmatizer.py:14-24](). Other languages like Ukrainian can then inherit from the Russian implementation to share logic while changing the underlying dictionary [spacy/lang/uk/lemmatizer.py:10-31]().

**Sources:** [spacy/lang/ru/lemmatizer.py:14-53](), [spacy/lang/uk/lemmatizer.py:10-45]()

---

## 5. Testing the New Language

Tests should be added to `spacy/tests/lang/`.

### Tokenizer Tests
Ensure that specific strings are tokenized into the expected list of words. Use `@pytest.mark.parametrize` for exhaustive coverage.

```python
# Example: spacy/tests/lang/ja/test_tokenizer.py
TOKENIZER_TESTS = [
    ("日本語だよ", ['日本', '語', 'だ', 'よ']),
    ("吾輩は猫である。", ['吾輩', 'は', '猫', 'で', 'ある', '。']),
]

@pytest.mark.parametrize("text,expected_tokens", TOKENIZER_TESTS)
def test_ja_tokenizer(ja_tokenizer, text, expected_tokens):
    tokens = [token.text for token in ja_tokenizer(text)]
    assert tokens == expected_tokens
```
**Sources:** [spacy/tests/lang/ja/test_tokenizer.py:8-14](), [spacy/tests/lang/ja/test_tokenizer.py:70-73]()

### Integration via Conftest
To make the new language available as a fixture in tests, register its tokenizer in `spacy/tests/conftest.py`.

```python
@pytest.fixture(scope="session")
def ko_tokenizer():
    pytest.importorskip("natto")
    return get_lang_class("ko")().tokenizer
```
**Sources:** [spacy/tests/conftest.py:262-265](), [spacy/tests/conftest.py:51-61]()

### Verification Checklist
1. **Naughty Strings**: Verify the tokenizer handles complex whitespace and edge cases using `NAUGHTY_STRINGS` [spacy/tests/lang/ja/test_tokenizer.py:101-104]().
2. **Serialization**: Test that the `Language` object can be saved to and loaded from disk without losing language-specific settings [spacy/lang/zh/__init__.py:149-175]().
3. **POS/Tag Mapping**: If using a custom segmenter, verify that `token.pos_` and `token.tag_` are correctly mapped from the segmenter's output [spacy/tests/lang/ja/test_tokenizer.py:24-30]().

**Sources:** [spacy/tests/lang/ja/test_tokenizer.py:101-104](), [spacy/lang/zh/__init__.py:149-175](), [spacy/lang/ko/__init__.py:55-62]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spacy/__init__.py](spacy/__init__.py)
- [spacy/attrs.pxd](spacy/attrs.pxd)
- [spacy/attrs.pyx](spacy/attrs.pyx)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/glossary.py](spacy/glossary.py)
- [spacy/language.py](spacy/language.py)
- [spacy/lexeme.pxd](spacy/lexeme.pxd)
- [spacy/lexeme.pyx](spacy/lexeme.pyx)
- [spacy/morphology.pxd](spacy/morphology.pxd)
- [spacy/morphology.pyx](spacy/morphology.pyx)
- [spacy/parts_of_speech.pxd](spacy/parts_of_speech.pxd)
- [spacy/parts_of_speech.pyx](spacy/parts_of_speech.pyx)
- [spacy/pipeline/pipe.pyi](spacy/pipeline/pipe.pyi)
- [spacy/strings.pxd](spacy/strings.pxd)
- [spacy/strings.pyx](spacy/strings.pyx)
- [spacy/structs.pxd](spacy/structs.pxd)
- [spacy/symbols.pxd](spacy/symbols.pxd)
- [spacy/symbols.pyx](spacy/symbols.pyx)
- [spacy/tests/doc/test_doc_api.py](spacy/tests/doc/test_doc_api.py)
- [spacy/tests/doc/test_span.py](spacy/tests/doc/test_span.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/tests/vocab_vectors/test_memory_zone.py](spacy/tests/vocab_vectors/test_memory_zone.py)
- [spacy/tokenizer.pxd](spacy/tokenizer.pxd)
- [spacy/tokenizer.pyx](spacy/tokenizer.pyx)
- [spacy/tokens/doc.pxd](spacy/tokens/doc.pxd)
- [spacy/tokens/doc.pyx](spacy/tokens/doc.pyx)
- [spacy/tokens/span.pxd](spacy/tokens/span.pxd)
- [spacy/tokens/span.pyx](spacy/tokens/span.pyx)
- [spacy/tokens/token.pxd](spacy/tokens/token.pxd)
- [spacy/tokens/token.pyx](spacy/tokens/token.pyx)
- [spacy/typedefs.pxd](spacy/typedefs.pxd)
- [spacy/util.py](spacy/util.py)
- [spacy/vocab.pxd](spacy/vocab.pxd)
- [spacy/vocab.pyi](spacy/vocab.pyi)
- [spacy/vocab.pyx](spacy/vocab.pyx)

</details>



This page provides a reference for codebase-specific terms, abbreviations, and domain concepts used throughout the spaCy repository. It is intended to help onboarding engineers navigate the transition between linguistic concepts and their specific implementations in Cython and Python.

## Core Data Structures

The "Big Three" of spaCy data structures are the `Doc`, `Span`, and `Token`. These are Python-level views into highly optimized C-level memory.

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Doc** | A container for accessing linguistic annotations for a sequence of tokens. It owns the memory for the `TokenC` array. | [spacy/tokens/doc.pyx:130-146]() |
| **Token** | An individual word, punctuation symbol, or whitespace. It is a view into a specific index of a `Doc`. | [spacy/tokens/token.pyx:44-49]() |
| **Span** | A slice from a `Doc` object (e.g., `doc[start:end]`). Used for entities, sentences, and noun chunks. | [spacy/tokens/span.pyx:24-28]() |
| **Lexeme** | A word-type entry in the `Vocab`. Unlike a `Token`, a `Lexeme` has no context (no POS tag, no dependency head). | [spacy/lexeme.pyx:43-50]() |
| **Vocab** | The storage container for lexical types (`Lexeme`) and the `StringStore`. It allows sharing data across multiple `Doc` objects. | [spacy/vocab.pyx:46-52]() |

### Data Flow: Text to Code Entities

The following diagram illustrates how raw text is transformed into the primary code entities within the spaCy architecture.

**Text to Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TEXT["Raw String: 'Apple is tasty'"]
    end

    subgraph "CodeEntitySpace"
        NLP["Language (spacy/language.py)"]
        TOKENIZER["Tokenizer (spacy/tokenizer.pyx)"]
        DOC_OBJ["Doc (spacy/tokens/doc.pyx)"]
        VOCAB_OBJ["Vocab (spacy/vocab.pyx)"]
        STR_STORE["StringStore (spacy/strings.pyx)"]
        TOK_C["TokenC Struct (spacy/structs.pxd)"]
        LEX_C["LexemeC Struct (spacy/structs.pxd)"]
    end

    TEXT -->|"nlp.__call__"| NLP
    NLP -->|"tokenizer.__call__"| TOKENIZER
    TOKENIZER -->|"creates"| DOC_OBJ
    DOC_OBJ -->|"references"| VOCAB_OBJ
    DOC_OBJ -->|"owns TokenC array"| TOK_C
    TOK_C -->|"points to"| LEX_C
    LEX_C -->|"orth ID lookup"| STR_STORE
```
Sources: [spacy/language.py:138-150](), [spacy/tokenizer.pyx:25-30](), [spacy/tokens/doc.pyx:130-146](), [spacy/vocab.pyx:46-52](), [spacy/lexeme.pyx:43-50]()

## Memory and Optimization Jargon

spaCy uses specific patterns to maintain its "industrial-strength" performance, largely relying on Cython and manual memory management.

### String Interning & StringStore
To save memory, spaCy avoids storing the same string multiple times. Instead, every unique string is mapped to a 64-bit hash (an `attr_t`).
*   **StringStore**: A lookup table that maps strings to hashes and vice versa. [spacy/strings.pyx:116-120]()
*   **ORTH**: The attribute ID for the verbatim text of a token. [spacy/tokens/token.pyx:30]()

### Memory Zones
A mechanism to handle temporary allocations during high-volume processing.
*   **Pool (cymem)**: spaCy uses `cymem.Pool` to track C-level memory allocations and ensure they are freed when the Python object is garbage collected. [spacy/vocab.pyx:80]()
*   **memory_zone**: A context manager that allows resources (like new strings or lexemes) to be allocated into a temporary pool that is cleared at the end of the block. [spacy/vocab.pyx:131-158](), [spacy/strings.pyx:195-210]()

### C-Level Structs
Most core logic happens in `nogil` blocks operating on these structs:
*   **TokenC**: The C-struct representing a token's data (POS, head, dep, etc.). [spacy/tokens/doc.pyx:133-135]()
*   **LexemeC**: The C-struct for lexical types, stored in the `Vocab`. [spacy/lexeme.pyx:60-62]()
*   **MorphAnalysisC**: Stores morphological features in a packed format. [spacy/morphology.pyx:125-131]()

**Internal Data Hierarchy**
```mermaid
graph LR
    subgraph "PythonLayer"
        DOC["Doc Object"]
        TOK["Token Object"]
    end

    subgraph "CythonLayer"
        MEM["cymem.Pool"]
        TC_ARRAY["TokenC* array"]
        LC_STRUCT["LexemeC* struct"]
        SS["StringStore Map"]
    end

    DOC -->|"owns"| TC_ARRAY
    TOK -->|"c pointer to"| TC_ARRAY
    TC_ARRAY -->|"lex pointer"| LC_STRUCT
    LC_STRUCT -->|"orth attr_t"| SS
    MEM -->|"allocates"| TC_ARRAY
    MEM -->|"allocates"| LC_STRUCT
```
Sources: [spacy/tokens/doc.pyx:130-146](), [spacy/tokens/token.pyx:104-116](), [spacy/lexeme.pyx:51-63](), [spacy/vocab.pyx:80-98]()

## Pipeline and Training Concepts

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Component** | A function or object that takes a `Doc`, modifies it, and returns it. | [spacy/language.py:74]() |
| **Factory** | A registered function that creates a pipeline component instance from a configuration. | [spacy/language.py:153-154]() |
| **Registry** | A `catalogue`-powered system for mapping string names in config files to Python functions/classes. | [spacy/util.py:181-209]() |
| **Example** | A data structure holding a "reference" `Doc` (truth) and a "predicted" `Doc`, used during training. | [spacy/language.py:58]() |
| **Listener** | A mechanism where multiple components share a single sub-network (like a `Tok2Vec`), updating it once per batch. | [spacy/errors.py:120-135]() |

## Domain Specific Terms

*   **Affix**: General term for prefixes, suffixes, and infixes handled by the `Tokenizer`. [spacy/tokenizer.pyx:165-170]()
*   **IOB/BILUO**: Schemes for encoding entity boundaries. spaCy internally uses `ENT_IOB`. [spacy/tokens/doc.pyx:29](), [spacy/tokens/token.pyx:39]()
*   **Noun Chunks**: "Base noun phrases"—flat phrases which have a noun as their head. Computed via `syntax_iterators`. [spacy/vocab.pyx:73-75]()
*   **UFEATS**: Universal Dependencies format for morphological features (e.g., `Gender=Masc\|Number=Sing`). [spacy/morphology.pyx:40-45]()
*   **Special Case**: A rule for the tokenizer to handle specific strings (like "don't" or "U.S.") that shouldn't follow standard prefix/suffix rules. [spacy/tokenizer.pyx:71-72]()

Sources: [spacy/tokenizer.pyx:31-59](), [spacy/morphology.pyx:14-27](), [spacy/tokens/doc.pyx:64-65](), [spacy/util.py:83-90]()