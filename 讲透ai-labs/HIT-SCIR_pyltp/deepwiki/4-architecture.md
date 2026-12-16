<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/pyltp · page 4 Architecture · fetched 2026-11-19 -->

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

