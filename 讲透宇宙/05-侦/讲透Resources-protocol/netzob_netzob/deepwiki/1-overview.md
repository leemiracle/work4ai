<!-- source: DeepWiki mcp.deepwiki.com · repo netzob/netzob · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [doc/documentation/source/conf.py](doc/documentation/source/conf.py)
- [doc/documentation/source/favicon.ico](doc/documentation/source/favicon.ico)
- [doc/documentation/source/index.rst](doc/documentation/source/index.rst)
- [doc/documentation/source/installation/python.rst](doc/documentation/source/installation/python.rst)
- [doc/documentation/source/language_specification/fuzzing.rst](doc/documentation/source/language_specification/fuzzing.rst)
- [doc/documentation/source/language_specification/fuzzing_automata.rst](doc/documentation/source/language_specification/fuzzing_automata.rst)
- [requirements.txt](requirements.txt)

</details>



Netzob is an open-source tool for reverse engineering, modelization, traffic generation, and fuzzing of communication protocols. This page provides a high-level overview of Netzob's architecture, capabilities, and core components.

## Purpose and Scope

Netzob is designed to help security researchers, network engineers, and protocol analysts understand, model, and simulate various types of protocols. It is suitable for:

- Reverse engineering network protocols
- Analyzing structured files 
- Examining system and process flows (IPC and communication with drivers and devices)
- Handling diverse protocol types:
  - Text protocols (HTTP, IRC)
  - Delimiter-based protocols
  - Fixed fields protocols (IP, TCP)
  - Variable-length fields protocols (TLV-based)

The tool brings academic research into practical application by implementing bio-informatic and grammatical inference algorithms in a semi-automatic manner, supporting both passive analysis (observing traffic) and active learning (interacting with systems).

Sources: [README.rst:13-33](), [doc/documentation/source/index.rst:7-26]()

## Core Features

Netzob is organized around five primary capabilities:

| Feature | Description |
|---------|-------------|
| **Protocol Modelization** | Define message formats (vocabulary) and state machines (grammar) of protocols |
| **Protocol Inference** | Automatically discover message formats and protocol behavior through analysis |
| **Traffic Generation** | Simulate protocol clients and servers to interact with live systems |
| **Protocol Fuzzing** | Create test cases for security evaluation by manipulating protocol messages and state machines |
| **Import/Export** | Import from various sources (PCAP, raw files) and export to formats like Wireshark/Scapy dissectors |

Sources: [README.rst:35-67](), [doc/documentation/source/index.rst:28-57]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    subgraph "Netzob Core Components"
        A["Netzob"] --> B["Protocol Modelization"]
        A --> C["Protocol Inference"]
        A --> D["Traffic Generation"]
        A --> E["Protocol Fuzzing"]
        A --> F["Import/Export"]
        
        B -.-> C
        C -.-> B
        B -.-> D
        B -.-> E
        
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
    end
```

The architecture is centered around protocol modeling, with the Symbol and Field classes forming the foundation for all other functionality. The protocol modelization system enables the other components to work with structured protocol data.

Sources: [README.rst:35-67](), [doc/documentation/source/index.rst:28-57]()

### Data Model and Type System

```mermaid
graph LR
    subgraph "Protocol Data Model"
        A["Symbol"] --> B["Fields"]
        B --> C["Domain"]
        C --> D["Variables"]
        D --> E["Types"]
        
        B --> B1["RawField"]
        B --> B2["AggregateField"]
        B --> B3["AlternativeField"]
        
        D --> D1["RawVariable"]
        D --> D2["AggregateVariable"]
        D --> D3["AlternativeVariable"]
        D --> D4["RepeatVariable"]
        D --> D5["SizeVariable"]
        D --> D6["CRC32Variable"]
        D --> D7["ChecksumVariable"]
        
        E --> E1["Raw"]
        E --> E2["ASCII"]
        E --> E3["BitArray"]
        E --> E4["Decimal"]
        E --> E5["IPv4"]
        
        F["TypeConverter"] -.-> E
        G["EncodingFunctions"] -.-> E
        
        H["Preset"] -.-> A
        H -.-> B
        H -.-> D
    end
```

The data model consists of several key components:

- **Symbol**: Represents a message template in a protocol
- **Field**: Defines a portion of the message structure (can be nested)
- **Variable**: Specifies the possible values a field can take
- **Type**: Provides interpretation of raw bytes as specific data types

Sources: [doc/documentation/source/index.rst:67-115]()

## Protocol Inference Components

```mermaid
graph TD
    subgraph "Protocol Inference System"
        A["Protocol Inference"] --> B["Vocabulary Inference"]
        A --> C["Grammar Inference"]
        
        B --> D["Data Alignment"]
        B --> E["Format"]
        B --> F["Entropy Measurement"]
        B --> G["Relation Finder"]
        
        C --> I["Grammar Inferer"]
        C --> J["Angluin L*"]
        C --> K["Equivalence Oracle"]
        
        I --> M["Membership Query"]
        I --> N["MQCache"]
        
        K --> O["Network Oracle"]
        
        D --> D1["Needleman-Wunsch Algorithm"]
    end
```

Netzob can automatically infer protocol structures through:

- **Vocabulary Inference**: Analyzes message samples to identify field boundaries and formats
- **Grammar Inference**: Learns the state machine governing protocol behavior using algorithms like Angluin L*
- **Data Alignment**: Uses sequence alignment algorithms (implemented in C for performance) to align similar messages

Sources: [doc/documentation/source/index.rst:145-153]()

## Traffic Generation and Fuzzing

```mermaid
graph TD
    subgraph "Simulation and Fuzzing System"
        A["Actor"] --> B["Automata"]
        A --> C["Channel"]
        
        B --> D["State"]
        B --> E["Transition"]
        
        C --> F["TCP Channel"]
        C --> G["UDP Channel"]
        C --> H["SSL Channel"]
        C --> I["RawIP Channel"]
        
        J["Preset"] --> K["Fixed Value"]
        J --> L["Fuzzing Strategy"]
        
        L --> M["Mutator"]
        M --> N["PseudoRandomIntegerMutator"]
        M --> O["DeterministIntegerMutator"]
        
        P["Fuzzing"] --> Q["Message Format Fuzzing"]
        P --> R["State Machine Fuzzing"]
        
        A -.-> J
        A -.-> P
    end
```

Netzob provides capabilities for:

- **Traffic Generation**: Using actors that follow automata-defined state machines to interact with real systems
- **Protocol Fuzzing**: Creating test cases that manipulate either message formats or state machines through preset configurations and mutation strategies

Sources: [doc/documentation/source/index.rst:154-176](), [doc/documentation/source/language_specification/fuzzing.rst:3-15](), [doc/documentation/source/language_specification/fuzzing_automata.rst:1-8]()

## Usage

Netzob is designed to be used as a Python library. After installation, you can import all Netzob functionality with:

```python
from netzob.all import *
```

Netzob also provides a CLI for interactive exploration:

```bash
$ netzob
```

Installation requirements include Python 3.8+ and several system dependencies. For detailed installation instructions, see [Getting Started](#2).

Sources: [README.rst:91-144](), [doc/documentation/source/installation/python.rst:1-67]()

## Related Components

For more detailed information on specific Netzob components, refer to:
- [Protocol Modelization](#3.1) - Detailed explanation of the protocol modeling system
- [Data Alignment](#3.2) - How the data alignment system works for matching protocol messages
- [Type System](#3.3) - Information about data types and type conversion
- [Protocol Inference](#4) - Details on how Netzob infers protocols from captured traffic
- [Traffic Generation](#5) - How to simulate protocol clients and servers
- [Protocol Fuzzing](#6) - How to fuzz protocol implementations to find vulnerabilities

Sources: [README.rst:81-86]()

---

