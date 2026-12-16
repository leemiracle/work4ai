<!-- source: DeepWiki mcp.deepwiki.com · repo netzob/netzob · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.txt](AUTHORS.txt)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.rst](NEWS.rst)
- [README.rst](README.rst)
- [doc/documentation/source/conf.py](doc/documentation/source/conf.py)
- [doc/documentation/source/favicon.ico](doc/documentation/source/favicon.ico)
- [doc/documentation/source/index.rst](doc/documentation/source/index.rst)
- [doc/documentation/source/installation/python.rst](doc/documentation/source/installation/python.rst)
- [doc/documentation/source/language_specification/fuzzing.rst](doc/documentation/source/language_specification/fuzzing.rst)
- [doc/documentation/source/language_specification/fuzzing_automata.rst](doc/documentation/source/language_specification/fuzzing_automata.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [resources/quality/git-hooks/pre-commit.py](resources/quality/git-hooks/pre-commit.py)
- [setup.py](setup.py)
- [src/netzob/release.py](src/netzob/release.py)

</details>



This page provides an overview of the main architectural components of Netzob and how they interact with each other. It serves as a foundation for understanding the overall structure before diving into specific subsystems. For installation instructions, see [Getting Started](#2).

## System Overview

Netzob is designed to support protocol reverse engineering, modeling, traffic generation, and fuzzing through a modular architecture. The following diagram illustrates the high-level architecture of Netzob:

```mermaid
graph TD
    A["Netzob Core"] --> B["Protocol Modelization"]
    A --> C["Protocol Inference"]
    A --> D["Traffic Generation"]
    A --> E["Protocol Fuzzing"]
    A --> F["Import/Export"]
    
    B --> B1["Symbol"]
    B --> B2["Field"]
    B --> B3["Relationship"]
    
    C --> C1["Vocabulary Inference"]
    C --> C2["Grammar Inference"]
    
    D --> D1["Actor"]
    D --> D2["Channels"]
    
    E --> E1["Message Format Fuzzing"]
    E --> E2["State Machine Fuzzing"]
    
    F --> F1["Import"]
    F --> F2["Export"]
```

Sources: [README.rst:14-67](), [setup.py:134-177]()

## Core Components

### Symbol and Field System

At the heart of Netzob's architecture is the Symbol and Field system, which forms the foundation of protocol modelization. A Symbol represents a message type in a protocol, while Fields define the structure of these messages.

```mermaid
graph TD
    A["Symbol"] --> B["Fields"]
    B --> B1["Raw Field"]
    B --> B2["Aggregate Field"]
    B --> B3["Alternative Field"]
    
    B --> C["Domain"]
    C --> D["Variables"]
    
    D --> D1["Raw Variable"]
    D --> D2["Aggregate Variable"]
    D --> D3["Alternative Variable"]
    D --> D4["Repeat Variable"]
    D --> D5["Size Variable"]
    D --> D6["CRC32 Variable"]
    D --> D7["Checksum Variable"]

    B3 -.-> |"can contain"| B
    B2 -.-> |"can contain"| B
```

Sources: [doc/documentation/source/index.rst:31-32](), [doc/documentation/source/index.rst:67-115]()

The Field system allows for the precise modeling of protocol messages with support for:
- Hierarchical message structures
- Relationship fields (size, checksum, etc.)
- Variable data types
- Complex field arrangements

### Data Type System

Netzob features a robust type system that allows for conversion between different data representations and supports multiple encoding formats.

```mermaid
graph LR
    A["Domain"] --> B["Variables"]
    B --> C["Types"]
    
    C --> C1["Raw"]
    C --> C2["ASCII"]
    C --> C3["BitArray"]
    C --> C4["Decimal"]
    C --> C5["IPv4"]
    
    D["TypeConverter"] -.-> C
    E["EncodingFunctions"] -.-> C
    
    E --> E1["Base64EncodingFunction"]
    E --> E2["ZLibEncodingFunction"]
```

Sources: [README.rst:16-22]()

### Protocol Inference System

The Protocol Inference system consists of two main components: Vocabulary Inference and Grammar Inference.

```mermaid
graph TD
    A["Protocol Inference"] --> B["Vocabulary Inference"]
    A --> C["Grammar Inference"]
    
    B --> D["Data Alignment"]
    B --> E["Format Analysis"]
    B --> F["Entropy Measurement"]
    B --> G["Relation Finder"]
    
    C --> I["Grammar Inferer"]
    I --> J["Angluin L* Algorithm"]
    I --> K["Oracle"]
    I --> L["Equivalence Oracle"]
    
    D --> D1["Needleman-Wunsch Algorithm"]
    D1 --> D2["C Implementation"]
```

Sources: [setup.py:136-146](), [README.rst:34-38](), [doc/documentation/source/index.rst:34-37]()

The Vocabulary Inference component analyzes message formats using techniques like data alignment and entropy measurement, while the Grammar Inference component learns the state machine of a protocol using algorithms like Angluin's L*.

### Traffic Generation and Simulation

Netzob provides simulation capabilities through the Actor component, which allows for the creation of protocol clients and servers.

```mermaid
graph TD
    A["Traffic Generation"] --> B["Actor"]
    A --> C["Channels"]
    
    C --> C1["TCP Server/Client"]
    C --> C2["UDP Server/Client"]
    C --> C3["SSL Client"]
    C --> C4["RawIP Client"]
    
    B --> D["State Machine"]
    D --> E["Transitions"]
    E --> F["Symbols"]
```

Sources: [README.rst:39-43](), [doc/documentation/source/index.rst:38-42](), [doc/documentation/source/index.rst:154-178]()

The Actor component allows for the simulation of protocol endpoints based on the message format (Symbol/Field) and state machine (Grammar) models.

### Protocol Fuzzing System

Netzob's fuzzing capabilities are built into both the message format and state machine components.

```mermaid
graph TD
    A["Protocol Fuzzing"] --> B["Message Format Fuzzing"]
    A --> C["State Machine Fuzzing"]
    
    B --> D["Preset"]
    D --> D1["Fixed Value"]
    D --> D2["Fuzzing Strategy"]
    
    D2 --> E["Mutators"]
    E --> E1["PseudoRandomIntegerMutator"]
    E --> E2["DeterministIntegerMutator"]
    
    C --> F["Automata.mutate()"]
```

Sources: [README.rst:44-46](), [doc/documentation/source/index.rst:43-46](), [doc/documentation/source/language_specification/fuzzing.rst:1-16](), [doc/documentation/source/language_specification/fuzzing_automata.rst:1-12]()

The Preset class configures message format fuzzing, while the Automata class provides methods for state machine fuzzing.

### Import/Export System

Netzob supports importing data from various sources and exporting protocol models to different formats.

```mermaid
graph TD
    A["Import/Export"] --> B["Import"]
    A --> C["Export"]
    
    B --> B1["PCAP Files"]
    B --> B2["Raw Files"]
    B --> B3["Network Capture"]
    
    C --> C1["Wireshark Dissectors"]
    C --> C2["Scapy Dissectors"]
    C --> C3["XML"]
```

Sources: [README.rst:47-53](), [doc/documentation/source/index.rst:47-57](), [doc/documentation/source/index.rst:205-222]()

## C Extensions for Performance

Netzob uses C extensions for performance-critical operations, particularly for data alignment algorithms like Needleman-Wunsch.

```mermaid
graph TD
    A["C Extensions"] --> B["libNeedleman"]
    A --> C["libScoreComputation"]
    A --> D["libInterface"]
    A --> E["libRelation"]
    A --> F["xorshift"]
    
    B --> B1["alignMessages()"]
    B --> B2["alignTwoMessages()"]
    
    C --> C1["computeSimilarityMatrix()"]
    
    D --> D1["deserializeMessages()"]
    D --> D2["deserializeGroups()"]
    
    G["WrapperArgsFactory"] -.-> A
    H["WrapperMessage"] -.-> A
```

Sources: [setup.py:134-181]()

The C extensions provide significant performance improvements for computationally intensive operations like sequence alignment and similarity scoring.

## Build System

Netzob's build system is designed to compile the C extensions and package the Python modules.

```mermaid
graph TD
    A["setup.py"] --> B["C Extensions"]
    A --> C["Python Modules"]
    A --> D["Package Metadata"]
    
    B --> E["Compilation Profiles"]
    E --> E1["Development"]
    E --> E2["Release"]
    
    D --> D1["release.py"]
    D --> D2["MANIFEST.in"]
    D --> D3["pyproject.toml"]
```

Sources: [setup.py:57-102](), [release.py:29-45](), [MANIFEST.in:1-14](), [pyproject.toml:1-3]()

The build system supports different compilation profiles for development and release, with various compiler flags and optimizations.

## Integration Between Components

The following diagram illustrates how the different components of Netzob interact during typical workflows:

```mermaid
flowchart TD
    A["Import Data"] --> B["Vocabulary Inference"]
    B --> C["Message Format Model"]
    C --> D["Grammar Inference"]
    D --> E["State Machine Model"]
    
    C --> F["Traffic Generation"]
    E --> F
    F --> G["Network Simulation"]
    
    C --> H["Message Format Fuzzing"]
    E --> I["State Machine Fuzzing"]
    H --> J["Protocol Fuzzer"]
    I --> J
    
    C --> K["Export Models"]
    E --> K
```

Sources: [README.rst:14-67](), [doc/documentation/source/index.rst:28-57]()

This workflow represents a typical usage of Netzob, from importing communication traces to modeling, simulation, and fuzzing.

## Command Line Interface

Netzob provides a command-line interface for interactive use:

```mermaid
graph TD
    A["netzob script"] --> B["CommandLine"]
    A --> C["LoggingConfiguration"]
    A --> D["NetzobInteractiveSessionController"]
    
    D --> E["IPython Shell"]
    D --> F["Interactive Console"]
    
    B --> G["Public API"]
    G --> H["from netzob.all import *"]
```

Sources: [README.rst:131-143](), [doc/documentation/source/installation/python.rst:44-56]()

The CLI provides an interactive environment for working with Netzob's API, allowing for experimentation and script development.

## Conclusion

Netzob's core architecture is built around a modular design that separates concerns between protocol modelization, inference, simulation, and fuzzing. The Symbol and Field system forms the foundation, with various components building on this to provide advanced functionality. Performance-critical operations are implemented as C extensions to ensure efficiency.

For more detailed information on specific components, refer to the following pages:
- [Protocol Modelization](#3.1) - Details on the Symbol and Field system
- [Data Alignment](#3.2) - Information on the alignment algorithms
- [Type System](#3.3) - Overview of the type system and conversion utilities
- [Protocol Inference](#4) - Details on vocabulary and grammar inference
- [Traffic Generation and Simulation](#5) - Information on the Actor component and channels
- [Protocol Fuzzing](#6) - Details on fuzzing capabilities

---

