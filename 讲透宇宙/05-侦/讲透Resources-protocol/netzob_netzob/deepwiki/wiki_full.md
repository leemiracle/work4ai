# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-actions.yml](.github/workflows/github-actions.yml)
- [README.rst](README.rst)
- [doc/documentation/source/conf.py](doc/documentation/source/conf.py)
- [doc/documentation/source/favicon.ico](doc/documentation/source/favicon.ico)
- [doc/documentation/source/index.rst](doc/documentation/source/index.rst)
- [doc/documentation/source/installation/python.rst](doc/documentation/source/installation/python.rst)
- [doc/documentation/source/language_specification/fuzzing.rst](doc/documentation/source/language_specification/fuzzing.rst)
- [doc/documentation/source/language_specification/fuzzing_automata.rst](doc/documentation/source/language_specification/fuzzing_automata.rst)
- [netzob](netzob)
- [requirements.txt](requirements.txt)
- [resources/__init__.py](resources/__init__.py)
- [resources/sdist/__init__.py](resources/sdist/__init__.py)
- [resources/sdist/babel_extract.py](resources/sdist/babel_extract.py)
- [resources/sdist/manpage_command.py](resources/sdist/manpage_command.py)
- [resources/sdist/test_command.py](resources/sdist/test_command.py)
- [setup.cfg](setup.cfg)
- [src/netzob/Common/CommandLine.py](src/netzob/Common/CommandLine.py)
- [src/netzob/Common/LoggingConfiguration.py](src/netzob/Common/LoggingConfiguration.py)
- [src/netzob/NetzobInteractiveSessionController.py](src/netzob/NetzobInteractiveSessionController.py)

</details>



This page provides instructions for installing Netzob and getting started with basic usage. Netzob is a Python library for reverse engineering, modeling, traffic generation, and fuzzing of communication protocols. For more advanced topics like protocol inference or fuzzing, see the corresponding wiki pages ([Protocol Inference](#4), [Protocol Fuzzing](#6)).

## System Requirements

Netzob requires Python 3.8 or newer and several system dependencies for compilation and network packet handling.

Sources: [README.rst:100-101]()

## Installation

### Installing System Dependencies

First, ensure you have the necessary system dependencies installed:

```bash
apt-get install -y python3 python3-dev python3-setuptools virtualenv build-essential libpcap-dev libgraph-easy-perl libffi-dev
```

Sources: [README.rst:106-108](), [.github/workflows/github-actions.yml:22]()

### Creating a Virtual Environment

It's recommended to use a virtual environment:

```bash
mkdir venv
virtualenv venv
source venv/bin/activate
```

Sources: [README.rst:110-114](), [doc/documentation/source/installation/python.rst:23-27]()

### Installing from PyPI

The recommended way to install Netzob is from PyPI:

```bash
pip3 install netzob
```

Sources: [README.rst:121](), [doc/documentation/source/installation/python.rst:34]()

### Installing from Source

If you want to install from source:

```bash
# Install Cython first (required by setup.py)
pip3 install Cython==0.29.32
# Install Netzob
pip3 install -e .
```

Sources: [README.rst:128-129](), [doc/documentation/source/installation/python.rst:41-42]()

## Basic Usage

### Python API

The primary way to use Netzob is as a Python library. Import all Netzob components with:

```python
from netzob.all import *
```

This imports all the necessary classes and functions for working with Netzob.

Sources: [README.rst:136](), [doc/documentation/source/installation/python.rst:49]()

### Command Line Interface

Netzob provides a command-line interface for interactive use:

```bash
netzob
```

This starts the Netzob interactive session controller, which provides a Python shell with Netzob already imported. The controller will use IPython if available, or fall back to the standard Python console.

Sources: [README.rst:143](), [netzob:92-94](), [src/netzob/NetzobInteractiveSessionController.py:53-56]()

## Netzob Architecture Overview

### Main Components

The following diagram shows the main components of Netzob and how they interact:

```mermaid
graph TD
    Netzob["Netzob"] --> ProtocolModeling["Protocol Modelization"]
    Netzob --> ProtocolInference["Protocol Inference"]
    Netzob --> TrafficGeneration["Traffic Generation"]
    Netzob --> ProtocolFuzzing["Protocol Fuzzing"]
    Netzob --> ImportExport["Import/Export"]
    
    ProtocolModeling --> Symbol["Symbol class"]
    ProtocolModeling --> Field["Field class"]
    ProtocolModeling --> Relationship["Relationship classes"]
    
    ProtocolInference --> VocabInference["Format class"]
    ProtocolInference --> DataAlignment["DataAlignment class"]
    ProtocolInference --> GrammarInference["GrammarInferer class"]
    
    TrafficGeneration --> Actor["Actor class"]
    TrafficGeneration --> Channels["AbstractChannel classes"]
    
    ProtocolFuzzing --> FormatFuzzing["Preset.fuzz() method"]
    ProtocolFuzzing --> StateFuzzing["Automata.mutate() method"]
    
    ImportExport --> Import["PCAPImporter class"]
    ImportExport --> Export["WiresharkDissector class"]
```

Sources: [doc/documentation/source/index.rst:28-57](), [README.rst:38-67]()

## Protocol Modelization Basics

At the core of Netzob is its protocol modelization system, which uses symbols and fields to represent message formats. These components are defined in the `netzob.Model.Vocabulary` package.

### Symbol and Field Structure

The following diagram shows the relationship between symbols, fields, variables, and types in the Netzob data model:

```mermaid
graph TD
    Symbol["Symbol"] --> Field["Field"]
    Field --> Domain["Domain"]
    Domain --> Variable["AbstractVariable"]
    Variable --> Type["AbstractType"]
    
    Field --> RawField["RawField"]
    Field --> AggregateField["AggregateField"]
    Field --> AlternativeField["AlternativeField"]
    
    Variable --> RawVariable["RawVariable"]
    Variable --> SizeVariable["SizeVariable"]
    Variable --> CRC32Variable["CRC32Variable"]
    Variable --> RepeatVariable["RepeatVariable"]
    Variable --> ChecksumVariable["ChecksumVariable"]
    
    Type --> RawType["Raw"]
    Type --> ASCIIType["ASCII"]
    Type --> BitArrayType["BitArray"]
    Type --> IPv4Type["IPv4"]
    Type --> DecimalType["Decimal"]
```

Sources: Architecture diagrams provided in the task

### Simple Protocol Modelization Example

Here's a simple example of how to model the Ethernet IEEE 802.3 protocol using Netzob:

```python
from netzob.all import *

# Create fields for our message
eth_length = Field(bitarray('0000000000000000'), "eth.length")
eth_llc = Field(Raw(nbBytes=3), "eth.llc")  # IEEE 802.2 header
eth_payload = Field(Raw(), name="eth.payload")
eth_padding = Field(Padding([eth_length, eth_llc, eth_payload],
                           data=Raw(nbBytes=1),
                           modulo=8*60),
                   "eth.padding")

eth_crc_802_3 = Field(bitarray('00000000000000000000000000000000'), "eth.crc")
eth_crc_802_3.domain = CRC32([eth_length, eth_llc, eth_payload, eth_padding],
                            dataType=Raw(nbBytes=4, unitSize=UnitSize.SIZE_32))

eth_length.domain = Size([eth_llc, eth_payload], dataType=uint16(), factor=1./8)

symbol = Symbol(name="ethernet_802_3",
               fields=[eth_length, eth_llc, eth_payload, eth_padding, eth_crc_802_3])
print(symbol.str_structure())
```

The output shows the structure of the symbol:

```
ethernet_802_3
|--  eth.length
     |--   Size(['eth.llc', 'eth.payload']) - Type:Integer(0,65535)
|--  eth.llc
     |--   Data (Raw(nbBytes=3))
|--  eth.payload
     |--   Data (Raw(nbBytes=(0,8192)))
|--  eth.padding
     |--   Padding(['eth.length', 'eth.llc', 'eth.payload']) - Type:Raw(nbBytes=1)
|--  eth.crc
     |--   Relation(['eth.length', 'eth.llc', 'eth.payload', 'eth.padding']) - Type:Raw(nbBytes=4)
```

Sources: [doc/documentation/source/index.rst:73-115]()

## Working with Channels

Netzob provides several communication channels that can be used with actors to simulate clients and servers. Here's a simple example of creating a TCP client:

```python
from netzob.all import *

# Create a symbol
data = Field(ASCII("Hello, world!"))
symbol = Symbol(name="HelloMessage", fields=[data])

# Create a TCP client
channel = TCPClient(remoteIP="127.0.0.1", remotePort=8888)
client = Actor(symbol, channel)

# Start the client and send a message
client.openChannel()
client.sendMessage(symbol)
client.closeChannel()
```

Sources: Based on the architecture diagrams and [doc/documentation/source/index.rst:154-178]()

## Next Steps

Now that you understand the basics of Netzob, you can explore more advanced topics:

- More detailed protocol modelization in [Protocol Modelization](#3.1)
- How to infer protocols from captured traffic in [Protocol Inference](#4)
- Advanced traffic generation and simulation in [Traffic Generation and Simulation](#5)
- Protocol fuzzing techniques in [Protocol Fuzzing](#6)

For dependency-related issues, check the `DepCheck` class at [netzob:64-68]() which validates required dependencies when starting Netzob.

---

# Page: Core Architecture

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

# Page: Protocol Modelization

# Protocol Modelization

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
- [src/netzob/Common/Utils/DataAlignment/DataAlignment.py](src/netzob/Common/Utils/DataAlignment/DataAlignment.py)
- [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py](src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py)
- [src/netzob/Common/Utils/DataAlignment/__init__.py](src/netzob/Common/Utils/DataAlignment/__init__.py)

</details>



Protocol Modelization is the foundational system in Netzob that enables users to define and represent message formats and structures of communication protocols. It provides a flexible framework for describing both the vocabulary (message format) and grammar (protocol state machine) of protocols, allowing users to model everything from simple text-based protocols to complex binary formats with variable-length fields and intricate relationships.

For information about protocol state machines and grammar, see [Protocol Inference](#4).

## Overview of Protocol Modelization

Protocol Modelization in Netzob is built around hierarchical structures of symbols and fields with relationships between them. This hierarchy allows representation of a wide variety of protocol structures.

```mermaid
graph TD
    A["Protocol Model"] --> B["Symbol"]
    A --> C["Relationships"]
    
    B --> B1["Fields"]
    B1 --> B2["Raw Field"]
    B1 --> B3["Aggregate Field"]
    B1 --> B4["Alternative Field"]
    
    C --> C1["Size Relationship"]
    C --> C2["Checksum Relationship"]
    C --> C3["CRC32 Relationship"]
    C --> C4["Padding Relationship"]
    
    D["Field Domain"] --> B1
    D --> D1["Data Types"]
    D1 --> D1a["Raw"]
    D1 --> D1b["Integer"]
    D1 --> D1c["String"]
    D1 --> D1d["BitArray"]
    D1 --> D1e["IPv4"]
    
    E["Variables"] --> D
    E --> E1["Raw Variable"]
    E --> E2["Aggregate Variable"]
    E --> E3["Alternative Variable"]
    E --> E4["Size Variable"]
    E --> E5["CRC32 Variable"]
```

Sources: README.rst lines 40-42, high-level architecture diagrams

## Core Components

### Symbols

A Symbol represents a message type in a protocol. Symbols are the highest-level containers in the protocol modelization system, representing a complete message format. Each symbol contains one or more fields that define its structure.

### Fields

Fields are the building blocks of symbols. They represent distinct parts of a message, such as headers, payloads, or specific protocol elements. Fields can be structured hierarchically:

- **Raw Field**: Contains raw data with a specified type
- **Aggregate Field**: Contains multiple sub-fields grouped together
- **Alternative Field**: Represents a choice between multiple possible field structures

Each field has a domain that defines what values it can contain.

```mermaid
graph TD
    A["Symbol"] --> B["Field Structure"]
    B --> C["Field 1"]
    B --> D["Field 2"]
    B --> E["Field 3"]
    
    C --> C1["Domain"]
    D --> D1["Domain"]
    E --> D2["Domain"]
    
    C1 --> C2["Possible Values/Types"]
    D1 --> D2["Possible Values/Types"]
    D2 --> D3["Possible Values/Types"]
```

Sources: High-level architecture diagrams

### Relationships

Relationships define how fields relate to one another within a symbol. These are crucial for modeling many protocols where certain fields describe properties of other fields:

- **Size Relationship**: One field specifies the size of another field
- **CRC32 Relationship**: A field contains a CRC32 checksum of other fields
- **Checksum Relationship**: A field contains a checksum of other fields
- **Padding Relationship**: A field provides padding to ensure alignment or minimum size

These relationships enable accurate representation of complex protocols where fields depend on each other.

## Modeling Process

The typical process for creating a protocol model in Netzob involves:

1. Defining individual fields with appropriate types
2. Establishing relationships between fields
3. Combining fields into a symbol
4. Using the symbol for parsing, generation, or analysis

## Example: Ethernet IEEE 802.3 Modelization

The following example from the Netzob documentation shows how to model the Ethernet IEEE 802.3 protocol:

```python
eth_length = Field(bitarray('0000000000000000'), "eth.length")
eth_llc = Field(Raw(nbBytes=3), "eth.llc")  # IEEE 802.2 header
eth_payload = Field(Raw(), name="eth.payload")
eth_padding = Field(Padding([eth_length,
                             eth_llc,
                             eth_payload],
                            data=Raw(nbBytes=1),
                            modulo=8*60),
                    "eth.padding")

eth_crc_802_3 = Field(bitarray('00000000000000000000000000000000'), "eth.crc")
eth_crc_802_3.domain = CRC32([eth_length,
                              eth_llc,
                              eth_payload,
                              eth_padding],
                             dataType=Raw(nbBytes=4,
                                          unitSize=UnitSize.SIZE_32))

eth_length.domain = Size([eth_llc, eth_payload],
                         dataType=uint16(), factor=1./8)

symbol = Symbol(name="ethernet_802_3",
                fields=[eth_length,
                        eth_llc,
                        eth_payload,
                        eth_padding,
                        eth_crc_802_3])
```

This example shows:
1. Definition of individual fields with appropriate types
2. Creation of multiple relationships:
   - A size relationship between `eth_length` and the LLC and payload fields
   - A CRC32 relationship between `eth_crc_802_3` and all other fields
   - A padding relationship to ensure minimum frame size
3. Combination of all fields into a symbol representing the Ethernet frame

Sources: doc/documentation/source/index.rst lines 74-115

## Data Alignment

Data Alignment is a critical component of protocol modelization that allows messages to be parsed and structured according to a defined symbol. This functionality is essential for both protocol reverse engineering and verification of protocol models.

```mermaid
graph TD
    A["DataAlignment"] --> B["Message Data"]
    A --> C["Symbol Definition"]
    
    A --> D["Parsing Engine"]
    D --> E["MessageParser"]
    
    D --> F["Aligned Messages"]
    F --> G["Field 1 Values"]
    F --> H["Field 2 Values"]
    F --> I["Field 3 Values"]
```

The `DataAlignment` class provides functionality to align raw message data according to a specified field structure:

```python
from netzob.all import *
from netzob.Common.Utils.DataAlignment.DataAlignment import DataAlignment

# Example messages
contents = ['hello user123 hello', 'hello admin hello']

# Define symbol structure
fields = [Field("hello ", name="f0"), 
          Field(String(nbChars=(5,10)), name="f1"), 
          Field(" hello", name="f2")]
symbol = Symbol(fields=fields)

# Align messages according to the symbol
alignedData = DataAlignment.align(contents, symbol, encoded=True)
```

For large datasets, Netzob provides the `ParallelDataAlignment` class that performs alignment operations in parallel using multiple threads:

```python
from netzob.Common.Utils.DataAlignment.ParallelDataAlignment import ParallelDataAlignment

# Align larger datasets in parallel
pAlignment = ParallelDataAlignment(field=symbol, depth=None)
alignedData = pAlignment.execute(largeDataset)
```

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:53-337](), [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py:62-341]()

### Alignment Parameters

The data alignment process accepts several parameters:

| Parameter | Description |
|-----------|-------------|
| data | The list of messages to align |
| field | The symbol or field structure to align against |
| depth | Maximum field depth to consider (None for unlimited) |
| encoded | Whether to apply encoding functions to the result |
| memory | A memory object for variable value persistence |

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:132-141]()

## Working with Protocol Models

Once a protocol has been modeled, the model can be used for various purposes:

### Message Parsing

Protocol models can be used to parse raw messages into structured data according to the defined fields:

```python
# Parse a message according to a symbol
parsed_message = symbol.abstract(raw_message)
```

### Message Generation

Protocol models can be used to generate valid messages according to the defined structure:

```python
# Generate a message based on the symbol definition
generated_message = symbol.specialize()
```

### Protocol Analysis

Protocol models serve as the foundation for protocol analysis, allowing messages to be decomposed and examined in a structured way.

## Conclusion

Netzob's Protocol Modelization system provides a powerful framework for representing the structure of communication protocols through symbols, fields, and relationships. This system serves as the foundation for Netzob's other capabilities, including protocol inference, traffic generation, and fuzzing.

By creating accurate protocol models, users can:
- Reverse engineer undocumented protocols
- Generate protocol-compliant messages
- Analyze protocol behavior
- Create protocol fuzzers for security testing

For information about using these models for traffic generation, see [Traffic Generation](#5).

Sources: README.rst lines 40-42, doc/documentation/source/index.rst lines 29-32

---

# Page: Data Alignment

# Data Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/argsFactories/factory.c](lib/argsFactories/factory.c)
- [lib/includes/Interface.h](lib/includes/Interface.h)
- [lib/includes/Needleman.h](lib/includes/Needleman.h)
- [lib/includes/Py_lib/commonPythonLib.h](lib/includes/Py_lib/commonPythonLib.h)
- [lib/includes/Py_lib/libInterface.h](lib/includes/Py_lib/libInterface.h)
- [lib/includes/Py_lib/libNeedleman.h](lib/includes/Py_lib/libNeedleman.h)
- [lib/includes/Py_lib/libScoreComputation.h](lib/includes/Py_lib/libScoreComputation.h)
- [lib/includes/clusterBySnappy.h](lib/includes/clusterBySnappy.h)
- [lib/includes/commonLib.h](lib/includes/commonLib.h)
- [lib/includes/factory.h](lib/includes/factory.h)
- [lib/includes/scoreComputation.h](lib/includes/scoreComputation.h)
- [lib/interface/Interface.c](lib/interface/Interface.c)
- [lib/interface/Py_lib/libInterface.c](lib/interface/Py_lib/libInterface.c)
- [lib/libNeedleman/Needleman.c](lib/libNeedleman/Needleman.c)
- [lib/libNeedleman/Py_lib/libNeedleman.c](lib/libNeedleman/Py_lib/libNeedleman.c)
- [lib/libNeedleman/Py_lib/libScoreComputation.c](lib/libNeedleman/Py_lib/libScoreComputation.c)
- [lib/libNeedleman/scoreComputation.c](lib/libNeedleman/scoreComputation.c)
- [lib/tools/getBID.c](lib/tools/getBID.c)
- [src/netzob/Common/C_Extensions/WrapperArgsFactory.py](src/netzob/Common/C_Extensions/WrapperArgsFactory.py)
- [src/netzob/Common/C_Extensions/WrapperMessage.py](src/netzob/Common/C_Extensions/WrapperMessage.py)
- [src/netzob/Common/C_Extensions/__init__.py](src/netzob/Common/C_Extensions/__init__.py)
- [src/netzob/Common/DepCheck.py](src/netzob/Common/DepCheck.py)
- [src/netzob/Common/Utils/DataAlignment/DataAlignment.py](src/netzob/Common/Utils/DataAlignment/DataAlignment.py)
- [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py](src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py)
- [src/netzob/Common/Utils/DataAlignment/__init__.py](src/netzob/Common/Utils/DataAlignment/__init__.py)

</details>



## Purpose and Overview

Data alignment in Netzob is a core component that enables the comparison and structuring of protocol messages according to field specifications. It identifies common patterns, variations, and structural similarities across messages, which is essential for protocol reverse engineering and modeling.

This page covers the data alignment system in Netzob, including its architecture, implementation, and usage. For information about protocol modelization (the input to data alignment), see [Protocol Modelization](#3.1). For information about vocabulary inference (which uses data alignment), see [Vocabulary Inference](#4.1).

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:53-337]()

## Architecture and Components

Data alignment in Netzob consists of several components that work together to align protocol messages based on field specifications. The system uses both Python components and optimized C extensions for performance-critical operations.

```mermaid
graph TD
    subgraph "Data Alignment System"
        A["DataAlignment"] --> |Uses| B["C Extensions"]
        A --> |Has parallel version| C["ParallelDataAlignment"]
        C --> |Uses| A
        
        B --> B1["_libNeedleman"]
        B --> B2["_libScoreComputation"]
        B --> B3["_libInterface"]
        
        B1 --> B1a["alignMessages()"]
        B1 --> B1b["alignTwoMessages()"]
        
        B2 --> B2a["computeSimilarityMatrix()"]
        
        D["MessageParser"] --> |Used by| A
    end
    
    E["AbstractField"] --> |Input to| A
    F["Memory"] --> |Optional input to| A
    
    A --> G["MatrixList"]
```

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:53-337](), [lib/libNeedleman/Needleman.c:41-695]()

### Key Components

1. **DataAlignment**: The main Python class that handles message alignment based on field specifications.

2. **ParallelDataAlignment**: A parallel version of DataAlignment that distributes the workload across multiple threads for better performance.

3. **C Extensions**:
   - **_libNeedleman**: Implements the Needleman-Wunsch sequence alignment algorithm
   - **_libScoreComputation**: Computes similarity scores between messages
   - **_libInterface**: Handles serialization and deserialization of messages

4. **MessageParser**: Parses raw data according to field definitions

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:53-337](), [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py:50-341](), [lib/libNeedleman/Needleman.c:41-695](), [lib/libNeedleman/scoreComputation.c:40-109](), [lib/interface/Interface.c:41-266]()

## Alignment Process

The data alignment process takes raw protocol messages and aligns them according to field specifications. This allows for the identification of common structures and variations across different messages.

```mermaid
sequenceDiagram
    participant User
    participant DataAlignment as "DataAlignment"
    participant MessageParser as "MessageParser"
    participant C_Extensions as "C Extensions"
    
    User->>DataAlignment: align(data, field)
    DataAlignment->>MessageParser: parseRaw(data, leafFields)
    MessageParser-->>DataAlignment: alignedMsg
    
    loop For each field
        DataAlignment->>DataAlignment: Apply encoding functions
    end
    
    DataAlignment-->>User: MatrixList of aligned data
    
    Note over User,C_Extensions: Internal sequence alignment uses<br/>Needleman-Wunsch algorithm
```

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:142-185](), [lib/libNeedleman/Needleman.c:138-695]()

### Alignment Algorithm

The core alignment uses the Needleman-Wunsch algorithm, implemented in C for performance. This algorithm:

1. Builds a scoring matrix between two sequences
2. Performs a traceback to find the optimal alignment
3. Identifies matching regions and differences

The implementation has several optimizations:
- Parallel computation of the scoring matrix
- Block-based processing to improve cache efficiency
- Semantic tag matching to improve alignment quality

Sources: [lib/libNeedleman/Needleman.c:138-695]()

## DataAlignment Class

The `DataAlignment` class is the primary interface for message alignment in Netzob. It takes raw data and a field specification, then produces an aligned representation.

```mermaid
classDiagram
    class DataAlignment {
        +data: List
        +field: AbstractField
        +depth: int
        +encoded: bool
        +styled: bool
        +memory: Memory
        +messageParser: MessageParser
        +execute()
        +align(data, field, depth, encoded, memory, messageParser)
    }
    
    DataAlignment --> AbstractField: field
    DataAlignment --> MessageParser: messageParser
    DataAlignment --> Memory: memory
```

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| data | list | The list of data to align (as bytes or strings) |
| field | AbstractField | The field specification for alignment |
| depth | int | Maximum field depth to consider (None for unlimited) |
| encoded | bool | Whether to encode results following field definitions |
| styled | bool | Whether to apply visualization filters |
| memory | Memory | Optional memory for variable persistence |
| messageParser | MessageParser | Parser for interpreting messages |

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:133-140](), [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:189-212]()

### Usage Example

Here's a basic example of using data alignment:

```python
from netzob.all import *
import random
import string

# Create sample data
contents = ['hello {0} hello'.format(''.join([random.choice(string.ascii_letters) 
                                    for y in range(random.randint(5,10))])) for x in range(10)]

# Define the field structure
fields = [Field("hello ", name="f0"), 
          Field(String(nbChars=(5,10)), name="f1"), 
          Field(" hello", name="f2")]
symbol = Symbol(fields=fields)

# Align the data
alignedData = DataAlignment.align(contents, symbol, encoded=True)
```

The result is a `MatrixList` showing how each message aligns with the field structure:

```
f0       | f1       | f2      
-------- | -------- | --------
'hello ' | 'abcdef' | ' hello'
'hello ' | 'ghijkl' | ' hello'
...
```

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:75-106]()

## Parallel Data Alignment

For improved performance when aligning large sets of data, Netzob provides the `ParallelDataAlignment` class. This class distributes the alignment work across multiple processes, significantly improving performance on multi-core systems.

```mermaid
graph TD
    A["ParallelDataAlignment.execute()"] --> B["Create thread pool"]
    B --> C["Distribute data to threads"]
    C --> D["_executeDataAlignment() per thread"]
    D --> E["DataAlignment.align() per chunk"]
    E --> F["Collect results"]
    F --> G["Create MatrixList"]
    G --> H["Return aligned data"]
```

### Performance Comparison

Parallel data alignment can provide significant performance improvements, especially for large datasets:

| Method | Number of Messages | Processing Time |
|--------|-------------------|----------------|
| Single-threaded | 1000 | Baseline |
| Multi-threaded | 1000 | Up to 4x faster on a quad-core system |

Sources: [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py:50-341](), [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py:72-100]()

## C Extensions for Performance

The performance-critical parts of the alignment system are implemented as C extensions:

```mermaid
graph TD
    subgraph "Python Layer"
        A["DataAlignment"]
        B["ParallelDataAlignment"]
    end
    
    subgraph "C Extensions"
        C["libNeedleman"]
        D["libScoreComputation"]
        E["libInterface"]
    end
    
    subgraph "Core Algorithms"
        F["alignMessages()"]
        G["alignTwoMessages()"]
        H["computeSimilarityMatrix()"]
    end
    
    A --> C
    A --> D
    A --> E
    
    C --> F
    C --> G
    D --> H
    
    B --> A
```

### Needleman-Wunsch Algorithm

The core alignment algorithm is based on the Needleman-Wunsch algorithm for sequence alignment, which:

1. Constructs a scoring matrix between two sequences
2. Uses dynamic programming to fill the matrix
3. Performs a traceback to find the optimal alignment
4. Identifies common patterns and divergences

The implementation has been optimized for performance with:
- Block-based matrix computation
- Parallel processing of independent matrix cells
- Semantic tag awareness for improved alignment quality

Sources: [lib/libNeedleman/Needleman.c:138-695](), [lib/libScoreComputation/scoreComputation.c:40-109]()

## Integration with Protocol Inference

Data alignment is a fundamental component used in protocol inference, particularly in vocabulary inference. It enables:

1. **Format discovery**: Identifying field boundaries in raw protocol messages
2. **Field value analysis**: Determining constant, variable, and related fields
3. **Message clustering**: Grouping similar messages based on structural similarity

```mermaid
graph TD
    A["Protocol Inference"] --> B["Vocabulary Inference"]
    B --> C["Data Alignment"]
    B --> D["Format Discovery"]
    B --> E["Field Relationship"]
    
    C --> D
    C --> E
    
    F["Protocol Modelization"] --> |Input| C
    C --> |Feedback to| F
    
    G["Symbol"] --> |Used in| C
    H["Field"] --> |Used in| C
```

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:53-337]()

## Advanced Features

### Semantic Tag Support

The alignment system supports semantic tags, which provide contextual information about message parts. This improves alignment quality by giving higher weight to semantically similar regions.

### Memory for Variable Persistence

The alignment system can use a memory object to store and retrieve variable values during specialization and abstraction of symbols.

### Customizable Depth

You can control the depth of the field hierarchy to consider during alignment, allowing for focused analysis on specific protocol layers.

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:262-277](), [lib/libNeedleman/Needleman.c:510-528]()

## Summary

The data alignment system in Netzob provides powerful capabilities for protocol analysis by:

1. Aligning messages according to field specifications
2. Identifying common patterns and variations
3. Supporting complex protocol structures
4. Offering optimized performance through C extensions
5. Providing parallel processing capabilities for large datasets

It serves as a foundational component for protocol inference and modeling, enabling the reverse engineering of complex communication protocols.

Sources: [src/netzob/Common/Utils/DataAlignment/DataAlignment.py:53-337](), [src/netzob/Common/Utils/DataAlignment/ParallelDataAlignment.py:50-341]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/netzob/Common/Utils/Decorators.py](src/netzob/Common/Utils/Decorators.py)
- [src/netzob/Common/Utils/MatrixList.py](src/netzob/Common/Utils/MatrixList.py)
- [src/netzob/Common/Utils/TypedList.py](src/netzob/Common/Utils/TypedList.py)
- [src/netzob/Model/Vocabulary/Preset.py](src/netzob/Model/Vocabulary/Preset.py)

</details>



This page documents the type system used in Netzob for protocol modeling and data representation. The type system provides a foundation for defining and constraining data structures in network protocols, ensuring type safety, and enabling conversions between different data formats.

## Overview

The Netzob type system provides a hierarchy of data types to represent various kinds of protocol fields. These types are used throughout the application to define the structure of messages, validate data, and convert between different formats.

The type system serves multiple purposes:

1. Define the domain of possible values for fields in protocol models
2. Enable type checking and validation during protocol operations
3. Support conversion between different data representations
4. Provide a foundation for other systems such as fuzzing and protocol inference

For information about how types are used within protocol models, see [Protocol Modelization](#3.1).

Sources: [src/netzob/Model/Vocabulary/Preset.py:58-67](). [src/netzob/Common/Utils/TypedList.py:48-53]().

## Type Hierarchy

The type system is built around a class hierarchy with `AbstractType` as the foundation. Concrete types implement specific data formats and constraints.

```mermaid
classDiagram
    direction TD
    class "AbstractType" {
        +generate()
        +canParse()
        +parse()
        +convert()
    }
    
    AbstractType <|-- "Raw"
    AbstractType <|-- "Integer"
    AbstractType <|-- "String"
    AbstractType <|-- "BitArray" 
    AbstractType <|-- "HexaString"
    AbstractType <|-- "IPv4"
    AbstractType <|-- "Timestamp"
    
    class "Integer" {
        +sign: Sign
        +unitSize: UnitSize
        +interval: tuple
    }
    
    class "String" {
        +encoding: str
        +nbChars: tuple
    }
    
    class "Raw" {
        +nbBytes: tuple
    }
    
    class "BitArray" {
        +nbBits: tuple
    }
    
    class "HexaString" {
        +nbBytes: tuple
    }
    
    class "IPv4" {
        +networkMask: int
    }
    
    class "Timestamp" {
        +format: str
    }
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:57-66]().

### AbstractType

The `AbstractType` is the base class for all types in the system. It defines the core interface that all concrete types must implement, including methods for:
- Generating values
- Parsing raw data
- Checking if data can be parsed
- Converting between different representations

### Concrete Types

The Netzob type system provides several built-in concrete types:

| Type | Description | Constraints |
|------|-------------|------------|
| Raw | Binary data without interpretation | Number of bytes |
| Integer | Numeric values | Sign, unit size, interval |
| String | Text data | Encoding, character count |
| BitArray | Bit-level data | Number of bits |
| HexaString | Hexadecimal string representation | Number of bytes |
| IPv4 | IPv4 addresses | Network mask |
| Timestamp | Time values | Format |

Sources: [src/netzob/Model/Vocabulary/Preset.py:57-67](), [src/netzob/Model/Vocabulary/Preset.py:417-426]().

## Type Checking and Validation

Netzob provides several mechanisms for type checking and validation:

### The typeCheck Decorator

The `typeCheck` decorator provides runtime type checking for function arguments, ensuring that the expected types are passed to functions.

```python
@typeCheck(str)
def example_function(text):
    # This function will only accept strings
    pass
```

The decorator verifies that arguments match the specified types before executing the function, raising a `TypeError` if validation fails.

Sources: [src/netzob/Common/Utils/Decorators.py:146-196]().

### TypedList

The `TypedList` class provides a list implementation that enforces type checking on its members. It ensures that all elements added to the list are of the specified type.

```python
# Create a list that only accepts strings
string_list = TypedList(str)
string_list.append("valid")  # OK
string_list.append(42)       # TypeError
```

Sources: [src/netzob/Common/Utils/TypedList.py:48-101]().

## Type Interactions

The following diagram illustrates how the type system interacts with other components in Netzob:

```mermaid
graph TD
    subgraph "Type System"
        A["AbstractType"] --> B["Concrete Types"]
        B --> B1["Integer"]
        B --> B2["String"]
        B --> B3["Raw"]
        B --> B4["BitArray"]
        B --> B5["HexaString"]
        B --> B6["IPv4"]
        B --> B7["Timestamp"]
    end
    
    subgraph "Domain System"
        C["Domain"] --> D["Variable"]
        D --> D1["Data Variable"]
        D --> D2["Size Variable"]
        D --> D3["Checksum Variable"]
    end
    
    subgraph "Field System"
        E["Field"] --> F["Definition"]
        E --> G["Constraints"]
    end
    
    subgraph "Utilities"
        H["TypedList"]
        I["typeCheck Decorator"]
        J["TypeConverter"]
    end
    
    B --"defines data type"--> D
    D --"uses"--> B
    F --"references"--> D
    G --"constrains"--> B
    H --"validates"--> B
    I --"validates"--> B
    J --"converts between"--> B
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:54-78](), [src/netzob/Common/Utils/TypedList.py:48-53](), [src/netzob/Common/Utils/Decorators.py:146-196]().

## Type System Usage

The type system is used in several ways throughout Netzob:

### Field Definition

Types are used to define the domain of possible values for fields in protocol models:

```python
from netzob.all import *

# Define a field with an 8-bit integer type
field = Field(name="counter", domain=Integer(unitSize=UnitSize.SIZE_8))

# Define a field with a string type
field = Field(name="command", domain=String(nbChars=(1, 10)))

# Define a field with a raw binary type
field = Field(name="payload", domain=Raw(nbBytes=(0, 100)))
```

### Data Validation

The type system validates data to ensure it conforms to the expected format:

```python
# Check if data can be parsed as an integer
integer_type = Integer(unitSize=UnitSize.SIZE_16)
if integer_type.canParse(data):
    parsed_value = integer_type.parse(data)
```

### Type Conversion

Types provide methods to convert between different representations:

```python
# Convert between different types
integer_type = Integer(unitSize=UnitSize.SIZE_32)
raw_data = integer_type.generate()
string_type = String()
string_value = string_type.convert(raw_data)
```

### Integration with Fuzzing

The type system integrates with the fuzzing system through a mapping between types and their corresponding mutators:

```mermaid
graph TD
    subgraph "Type System"
        A["AbstractType"] --> B1["Integer"]
        A --> B2["String"]
        A --> B3["Raw"]
        A --> B4["BitArray"]
    end
    
    subgraph "Fuzzing System"
        C["DomainMutator"] --> D1["IntegerMutator"]
        C --> D2["StringMutator"]
        C --> D3["RawMutator"]
        C --> D4["BitArrayMutator"]
    end
    
    B1 --"mapped to"--> D1
    B2 --"mapped to"--> D2
    B3 --"mapped to"--> D3
    B4 --"mapped to"--> D4
    
    E["Preset"] --"configures"--> C
    E --"uses"--> A
```

The `Preset` class maintains a mapping between types and their mutators, allowing different types to be fuzzed in different ways based on their characteristics.

Sources: [src/netzob/Model/Vocabulary/Preset.py:417-426](), [src/netzob/Model/Vocabulary/Preset.py:1547-1572]().

## Special Data Structures

In addition to the core type system, Netzob provides specialized data structures that work with types:

### MatrixList

The `MatrixList` class extends the standard Python list to represent data as a matrix (a list of lists) with a formatted string representation. It's particularly useful for displaying tabular data with column headers.

```python
# Create a matrix list with headers
matrix = MatrixList()
matrix.headers = ["Field 1", "Field 2", "Field 3"]
matrix.append(["Value 1", "Value 2", "Value 3"])
matrix.append(["Value 4", "Value 5", "Value 6"])
print(matrix)  # Displays a formatted table
```

Sources: [src/netzob/Common/Utils/MatrixList.py:49-104]().

## Type System Implementation

The type system is implemented through several key files:

1. `AbstractType.py` - Defines the base abstract type class
2. Concrete type implementation files (Integer.py, String.py, etc.)
3. Type utilities like TypedList.py and Decorators.py

The `typeCheck` decorator from Decorators.py plays a crucial role in enforcing type safety throughout the codebase:

```python
def typeCheck(*types):
    """Decorator which reduces the amount of code to type-check attributes."""
    def _typeCheck_(func):
        def wrapped_f(*args, **kwargs):
            arguments = args[1:]
            if len(arguments) == len(types):
                # Replace "SELF" with args[0] type
                final_types = []
                for type in types:
                    if type == "SELF":
                        final_types.append(args[0].__class__)
                    else:
                        final_types.append(type)

                for i, argument in enumerate(arguments):
                    if argument is not None and not isinstance(argument, final_types[i]):
                        raise TypeError(
                            "Invalid type for arguments, expecting: {0} and received {1}".
                            format(', '.join([t.__name__ for t in final_types
                                              ]), argument.__class__.__name__))
            return func(*args, **kwargs)

        if 'NETZOB_NO_TYPECHECK' in os.environ:
            return func
        return wraps(func)(wrapped_f)
    return _typeCheck_
```

Sources: [src/netzob/Common/Utils/Decorators.py:146-196]().

## Conclusion

The Netzob type system provides a flexible and extensible foundation for representing and validating different kinds of data in protocol models. It integrates with other components of the system, particularly the protocol modelization and fuzzing systems, to enable type-safe operations on protocol data.

The system balances flexibility with strong type checking, allowing for precise definition of protocol structures while maintaining the ability to handle the diverse and sometimes ambiguous data formats found in real-world protocols.

---

# Page: Protocol Inference

# Protocol Inference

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
- [src/netzob/Inference/Grammar/GenericMAT.py](src/netzob/Inference/Grammar/GenericMAT.py)
- [src/netzob/Inference/Vocabulary/EntropyMeasurement.py](src/netzob/Inference/Vocabulary/EntropyMeasurement.py)
- [src/netzob/Inference/Vocabulary/Search/all.py](src/netzob/Inference/Vocabulary/Search/all.py)
- [src/netzob/Inference/Vocabulary/all.py](src/netzob/Inference/Vocabulary/all.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py)
- [test/src/test_netzob/suite_DocTests.py](test/src/test_netzob/suite_DocTests.py)

</details>



## Overview

Protocol Inference is a core capability of Netzob that enables the automated reverse engineering of communication protocols through analysis of captured network traffic. This system allows users to infer both the message format (vocabulary) and behavioral state machine (grammar) of unknown protocols, making it possible to understand, simulate, and fuzz proprietary or undocumented protocols.

For protocol modeling using an already-understood protocol, see [Protocol Modelization](#3.1). For using inferred protocols to generate traffic, see [Traffic Generation and Simulation](#5).

## Protocol Inference Architecture

Netzob's protocol inference system consists of two primary components:

```mermaid
graph TD
    A["Protocol Inference"] --> B["Vocabulary Inference"]
    A --> C["Grammar Inference"]
    
    B --> D["Format"]
    B --> E["DataAlignment"]
    B --> F["EntropyMeasurement"]
    B --> G["RelationFinder"]
    B --> H["CorrelationFinder"]
    
    D --> D1["Field Splitting"]
    D --> D2["Field Clustering"]
    
    D1 --> D1a["FieldSplitStatic"]
    D1 --> D1b["FieldSplitAligned"]
    D1 --> D1c["FieldSplitDelimiter"]
    
    D2 --> D2a["ClusterByAlignment"]
    D2 --> D2b["ClusterByKeyField"]
    D2 --> D2c["ClusterBySize"]
    D2 --> D2d["ClusterByApplicativeData"]
    
    E --> E1["NeedlemanWunsch Algorithm"]
    E --> E2["ParallelDataAlignment"]
    
    C --> I["GrammarInferer"]
    C --> J["Angluin L*"]
    C --> K["Equivalence Oracle"]
    
    I --> J
    I --> K
    
    J --> L["Membership Query"]
    J --> M["MQCache"]
    
    K --> N["WMethodNetworkEquivalenceOracle"]
```

Sources: [README.rst:40-47](), [src/netzob/Inference/Vocabulary/all.py:30-36]()

## Vocabulary Inference

Vocabulary inference is the process of analyzing message structures to identify fields and patterns in the protocol's messages. It helps reconstruct the format of messages exchanged in a communication.

### Key Components

| Component | Purpose |
|-----------|---------|
| Format | Main coordinator for format message inference operations |
| DataAlignment | Aligns messages to identify common patterns and field boundaries |
| EntropyMeasurement | Identifies encrypted or compressed fields through entropy analysis |
| RelationFinder | Discovers relationships between fields (e.g., size fields, checksums) |
| CorrelationFinder | Identifies correlations between different message fields |

Sources: [src/netzob/Inference/Vocabulary/all.py:33-36]()

### Field Operations

Field operations help transform raw messages into structured representations by:

1. **Field Splitting** - Separating messages into meaningful fields using various techniques:
   - Static splitting based on common patterns
   - Alignment-based splitting using sequence alignment algorithms
   - Delimiter-based splitting using known separators

2. **Field Clustering** - Grouping similar messages together based on different criteria:
   - Alignment-based clustering
   - Key field clustering (based on command fields)
   - Size-based clustering
   - Application data clustering

Sources: [test/src/test_netzob/suite_DocTests.py:47-63]()

### Entropy Measurement

The `EntropyMeasurement` class provides tools to identify encrypted or compressed data within messages by calculating Shannon entropy for different parts of messages.

```python
# Example usage of entropy measurement
from netzob.all import *

# Create some messages
messages = [RawMessage(data) for data in captured_data]

# Measure entropy across message positions
entropy_values = [value for value in EntropyMeasurement.measure_entropy(messages)]

# High entropy values (close to 8.0) often indicate encrypted or compressed data
```

Key methods:
- `measure_entropy(messages)` - Calculate entropy for each byte position across messages
- `measure_values_entropy(values)` - Calculate entropy on arbitrary values

Sources: [src/netzob/Inference/Vocabulary/EntropyMeasurement.py:43-165]()

### Data Alignment

Data alignment is crucial for identifying field boundaries in protocol messages. Netzob uses the Needleman-Wunsch sequence alignment algorithm (implemented in C for performance) to align messages and discover common patterns.

```mermaid
graph LR
    A["Raw Messages"] --> B["DataAlignment"]
    B --> C["Aligned Messages"]
    C --> D["Field Identification"]
    D --> E["Symbol Creation"]
    
    B --> F["NeedlemanWunsch<br>Algorithm"]
    B --> G["ParallelDataAlignment<br>(Multi-threaded)"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:39-40]()

### Message Format Discovery Workflow

The following diagram illustrates the typical workflow for vocabulary inference:

```mermaid
sequenceDiagram
    participant User
    participant Format
    participant DataAlignment
    participant FieldOperations
    participant Symbol
    
    User->>Format: Import messages
    Format->>DataAlignment: Align messages
    DataAlignment->>Format: Return alignments
    Format->>FieldOperations: Split fields
    FieldOperations->>Format: Return field structure
    Format->>FieldOperations: Cluster messages
    FieldOperations->>Format: Return symbols
    Format->>Symbol: Create protocol symbols
    Symbol->>User: Return inferred message formats
```

Sources: [test/src/test_netzob/suite_DocTests.py:47-63]()

## Grammar Inference

Grammar inference builds on vocabulary inference by discovering the protocol's state machine - the rules that govern valid message sequences. Netzob implements Angluin's L* algorithm for learning protocol state machines.

### Key Components

| Component | Purpose |
|-----------|---------|
| GrammarInferer | Coordinates the grammar inference process |
| Angluin | Implements Angluin's L* learning algorithm |
| GenericMAT | Generic Minimal Adequate Teacher for protocol learning |
| EquivalenceOracle | Verifies the correctness of the learned automaton |

Sources: [test/src/test_netzob/suite_DocTests.py:78-83](), [src/netzob/Inference/Grammar/GenericMAT.py:54-178]()

### Angluin's L* Algorithm

The L* algorithm learns a state machine by:
1. Making membership queries to determine if a sequence is valid
2. Building a hypothesis automaton
3. Using an equivalence oracle to check if the automaton is correct
4. Refining the automaton based on counterexamples

```mermaid
graph TD
    A["Initialize"] --> B["Build Observation Table"]
    B --> C["Make Table Closed and Consistent"]
    C --> D["Build Hypothesis Automaton"]
    D --> E["Equivalence Query"]
    E -->|"Counterexample"| F["Add Counterexample to Table"]
    F --> C
    E -->|"Equivalent"| G["Final Automaton"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:79-82]()

### Generic Minimal Adequate Teacher (GenericMAT)

The `GenericMAT` class enables interaction with a target protocol implementation during the learning process. It:
- Sends sequences of symbols to the target
- Records responses
- Provides this information to the learning algorithm

```python
# Example of using GenericMAT
from netzob.all import *

# Create channels for communication
client_channel = TCPClient(remoteIP="127.0.0.1", remotePort=8888)
abstraction_layer = AbstractionLayer(client_channel, symbols)

# Create the MAT
mat = GenericMAT(abstraction_layer)

# Start the target and learning process
mat.start_target()
# Use the MAT for learning...
mat.stop_target()
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:54-178]()

### Equivalence Oracles

Equivalence oracles determine whether a learned automaton correctly represents the target protocol. Netzob implements:

- `WMethodNetworkEquivalenceOracle` - Uses the W-method to generate test cases
- Network oracles that interact with real implementations

Sources: [test/src/test_netzob/suite_DocTests.py:82]()

### Grammar Learning Workflow

```mermaid
sequenceDiagram
    participant User
    participant GrammarInferer
    participant Angluin
    participant GenericMAT
    participant Target
    
    User->>GrammarInferer: Start inference with symbols
    GrammarInferer->>Angluin: Initialize learner
    GrammarInferer->>GenericMAT: Initialize teacher
    loop Learning Process
        Angluin->>GenericMAT: Membership query
        GenericMAT->>Target: Send query
        Target->>GenericMAT: Response
        GenericMAT->>Angluin: Query result
        Angluin->>Angluin: Update observation table
    end
    Angluin->>GrammarInferer: Hypothesis automaton
    GrammarInferer->>Target: Equivalence testing
    Target->>GrammarInferer: Counterexample or confirmation
    GrammarInferer->>User: Return inferred automaton
```

Sources: [test/src/test_netzob/suite_DocTests.py:78-83]()

## Advanced Features

### Encoding Functions

Netzob supports the detection and handling of encoded data through encoding functions:

- `Base64EncodingFunction` - Handles base64-encoded fields
- `ZLibEncodingFunction` - Handles zlib-compressed fields

These functions can be used to visualize the decoded content during analysis or to properly handle encoded data during inference.

Sources: [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py:29-34](), [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py:54-134](), [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py:54-145]()

### Search Engine

The `SearchEngine` helps find specific patterns or fields within messages:

```python
# Example of using the search engine
from netzob.all import *
from netzob.Inference.Vocabulary.Search import SearchTask

# Create search tasks
search_task = SearchTask(pattern=b"HTTP")

# Execute search
search_results = SearchEngine.search([search_task], messages)
```

Sources: [src/netzob/Inference/Vocabulary/Search/all.py:32]()

## Integration with Other Netzob Features

Protocol inference results can be used with other Netzob components:

1. **Traffic Generation** - Use inferred symbols and automata to simulate client or server behavior
2. **Protocol Fuzzing** - Fuzz inferred fields or state transitions to discover vulnerabilities
3. **Export** - Export inferred protocols to formats like Wireshark dissectors

Sources: [README.rst:40-67]()

## Conclusion

The Protocol Inference system in Netzob provides powerful capabilities for reverse engineering unknown protocols by combining vocabulary and grammar inference. By leveraging techniques from bioinformatics (sequence alignment) and automata theory (L* algorithm), Netzob can reconstruct protocol specifications from observed traffic, enabling security analysis, interoperability testing, and documentation of proprietary protocols.

---

# Page: Vocabulary Inference

# Vocabulary Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/netzob/Inference/Grammar/GenericMAT.py](src/netzob/Inference/Grammar/GenericMAT.py)
- [src/netzob/Inference/Vocabulary/EntropyMeasurement.py](src/netzob/Inference/Vocabulary/EntropyMeasurement.py)
- [src/netzob/Inference/Vocabulary/Search/all.py](src/netzob/Inference/Vocabulary/Search/all.py)
- [src/netzob/Inference/Vocabulary/all.py](src/netzob/Inference/Vocabulary/all.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py)
- [test/src/test_netzob/suite_DocTests.py](test/src/test_netzob/suite_DocTests.py)

</details>



## Purpose and Scope

This document details the Vocabulary Inference system in Netzob, which is responsible for automatically identifying and extracting message formats from captured network traffic. Vocabulary Inference forms a critical foundation of the protocol reverse engineering process, focusing on discovering the structure of individual messages rather than their sequencing (for the latter, see [Grammar Inference](#4.2)).

The Vocabulary Inference system enables users to:
- Identify common patterns across related messages
- Segment messages into meaningful fields
- Discover relationships between fields within messages
- Detect encoded, compressed, or encrypted sections
- Cluster similar messages into message types

Sources: [src/netzob/Inference/Vocabulary/all.py:33-36]()

## Architecture Overview

Vocabulary Inference consists of several interconnected components that work together to analyze and structure protocol messages.

### System Components Diagram

```mermaid
graph TD
    VI["Vocabulary Inference"]
    VI --> Format["Format Operations"]
    VI --> RelationFinder["Relation Finder"]
    VI --> CorrelationFinder["Correlation Finder"]
    VI --> EntropyMeasurement["Entropy Measurement"]
    VI --> Search["Search Engine"]
    
    Format --> FieldSplitStatic["Field Split Static"]
    Format --> FieldSplitAligned["Field Split Aligned"]
    Format --> FieldSplitDelimiter["Field Split Delimiter"]
    Format --> ClusterByAlignment["Cluster By Alignment"]
    Format --> ClusterBySize["Cluster By Size"]
    Format --> ClusterByKeyField["Cluster By Key Field"]
    Format --> FindKeyFields["Find Key Fields"]
    Format --> FieldReseter["Field Reseter"]
    
    EntropyMeasurement --> EncodingFunctions["Encoding Functions"]
    EncodingFunctions --> Base64["Base64 Encoding"]
    EncodingFunctions --> ZLib["ZLib Encoding"]
```

Sources: [src/netzob/Inference/Vocabulary/all.py:33-36](), [test/src/test_netzob/suite_DocTests.py:46-60]()

## Core Components

### Format

The Format module is the main entry point for format operations in vocabulary inference. It provides methods to discover message structures through various techniques like field splitting, alignment, and clustering.

### RelationFinder

RelationFinder identifies relationships between fields within messages, such as size fields, checksums, or other dependencies. These relationships are essential for understanding the protocol's internal structure.

### CorrelationFinder

CorrelationFinder discovers correlations between fields across different messages, helping identify session identifiers, sequence numbers, and other fields that maintain state across multiple messages.

### EntropyMeasurement

The EntropyMeasurement class provides utilities for measuring Shannon entropy across messages, which helps identify encrypted or compressed sections of data.

```mermaid
graph LR
    Messages["Protocol Messages"] --> EntropyAnalysis["Entropy Analysis"]
    EntropyAnalysis --> HighEntropy["High Entropy Regions"]
    EntropyAnalysis --> LowEntropy["Low Entropy Regions"]
    HighEntropy --> EncodingDetection["Encoding/Encryption Detection"]
    LowEntropy --> StructuredData["Structured Data Analysis"]
    EncodingDetection --> Base64Detection["Base64 Detection"]
    EncodingDetection --> ZLibDetection["Compression Detection"]
    StructuredData --> FieldStructure["Field Structure Analysis"]
```

Sources: [src/netzob/Inference/Vocabulary/EntropyMeasurement.py:42-165]()

## Entropy Measurement

The EntropyMeasurement class helps identify encrypted or compressed sections within messages by calculating Shannon entropy. High entropy values typically indicate encryption or compression, while lower values suggest structured or plain text data.

Key methods:

- `measure_entropy(messages)`: Calculates entropy for each byte position across multiple messages
- `measure_values_entropy(values)`: Provides entropy measurements for arbitrary values

Example use case from the documentation:

```python
# Detecting randomly generated fields
messages = [RawMessage(next(s.specialize())) for x in range(1000)]
bytes_entropy = [byte_entropy for byte_entropy in EntropyMeasurement.measure_entropy(messages)]
# High entropy values (> 7) typically indicate random/encrypted data
```

Sources: [src/netzob/Inference/Vocabulary/EntropyMeasurement.py:44-166]()

## Encoding Functions

Encoding functions help in recognizing and properly displaying encoded sections within messages. The system includes support for:

### Base64 Encoding/Decoding

The Base64EncodingFunction can encode or decode Base64 data within messages, helping to reveal the actual content of Base64-encoded fields.

```python
# Example showing decoded data
f1.addEncodingFunction(Base64EncodingFunction(encode_data=False))
```

### ZLib Compression/Decompression

The ZLibEncodingFunction handles compressed data within protocol messages, allowing for compression or decompression during analysis.

```python
# Example showing decompressed data
f1.addEncodingFunction(ZLibEncodingFunction(compress_data=False))
```

Sources: [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py:54-134](), [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py:54-145]()

## Message Format Analysis Process

The following diagram illustrates the typical workflow when inferring message formats:

```mermaid
graph TD
    Messages["Raw Messages"] --> Alignment["Data Alignment"]
    Alignment --> EntropyAnalysis["Entropy Analysis"]
    EntropyAnalysis --> FieldSplit["Field Splitting"]
    FieldSplit --> RelationDiscovery["Relation Discovery"]
    RelationDiscovery --> Clustering["Message Clustering"]
    Clustering --> FinalFormat["Inferred Format"]
    
    subgraph "Field Split Methods"
        FieldSplitStatic["Static Split"]
        FieldSplitAligned["Aligned Split"]
        FieldSplitDelimiter["Delimiter Split"]
    end
    
    subgraph "Clustering Methods"
        ClusterAlignment["By Alignment"]
        ClusterSize["By Size"]
        ClusterKeyField["By Key Field"]
        ClusterApplicative["By Applicative Data"]
    end
    
    FieldSplit --> FieldSplitStatic
    FieldSplit --> FieldSplitAligned
    FieldSplit --> FieldSplitDelimiter
    
    Clustering --> ClusterAlignment
    Clustering --> ClusterSize
    Clustering --> ClusterKeyField
    Clustering --> ClusterApplicative
```

Sources: [test/src/test_netzob/suite_DocTests.py:46-60](), [test/src/test_netzob/suite_DocTests.py:137-172]()

## Integration with Protocol Inference

Vocabulary Inference serves as the foundation for the broader Protocol Inference system. The formats discovered through Vocabulary Inference can be used in Grammar Inference to learn the protocol's state machine.

```mermaid
graph TD
    RawData["Raw Protocol Data"] --> VocabInference["Vocabulary Inference"]
    VocabInference --> MessageFormat["Message Format Definition"]
    MessageFormat --> SymbolDefinition["Symbol Definition"]
    SymbolDefinition --> GrammarInference["Grammar Inference"]
    GrammarInference --> ProtocolAutomaton["Protocol Automaton"]
    
    VocabInference --> Fields["Field Identification"]
    VocabInference --> Relations["Field Relations"]
    
    subgraph "Vocabulary Layer"
        MessageFormat
        SymbolDefinition
        Fields
        Relations
    end
    
    subgraph "Grammar Layer"
        GrammarInference
        ProtocolAutomaton
    end
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:55-178]()

## Usage Example

Below is a conceptual example of how the Vocabulary Inference components work together:

1. **Start with raw messages** captured from network traffic
2. **Measure entropy** to identify potential encrypted or compressed regions
3. **Apply encoding functions** where appropriate to decode content
4. **Split fields** using static, aligned, or delimiter-based approaches
5. **Find relations** between fields to understand dependencies
6. **Cluster messages** by alignment, size, or key fields to identify message types
7. **Create symbols** that represent the discovered message formats

## Practical Applications

The Vocabulary Inference system is particularly useful for:

- Reverse engineering undocumented proprietary protocols
- Understanding and documenting network protocols without specifications
- Analyzing malware communication protocols
- Developing protocol fuzzing strategies based on inferred formats
- Creating protocol dissectors for network analysis tools

Sources: [test/src/test_netzob/suite_DocTests.py:124-173]()

---

# Page: Grammar Inference

# Grammar Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/netzob/Inference/Grammar/GrammarInferer.py](src/netzob/Inference/Grammar/GrammarInferer.py)

</details>



## Purpose and Scope

This document covers Netzob's grammar inference system, which enables the automatic learning of protocol state machines from observed network traffic. Grammar inference focuses on discovering the temporal rules governing protocol communication, such as request-response patterns, session establishment sequences, and state transitions. For information about inferring message formats and structures, see the [Vocabulary Inference](#4.1) page.

## Overview

Grammar inference in Netzob implements Angluin's L* algorithm to learn the state machine of a protocol through active interaction with an oracle (typically a real implementation of the protocol). This process allows for the automatic discovery of protocol states and transitions, which is essential for protocol simulation, fuzzing, and reverse engineering.

```mermaid
graph TD
    A["Grammar Inference"] --> B["GrammarInferer"]
    B --> C["Learning Algorithm (Angluin L*)"]
    B --> D["MQ Cache"]
    B --> E["Equivalence Oracle"]
    
    C --> F["Membership Queries"]
    C --> G["Hypothesis Generation"]
    C --> H["Counter-example Processing"]
    
    E --> I["W-Method Network Equivalence Oracle"]
    
    J["Oracle"] --> F
    
    B -.-> K["Inferred Automaton"]
    
    classDef default font-size:14px;
```

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:48-52]()

## Key Components

### Grammar Inferer

The `GrammarInferer` class is the main entry point for grammar inference operations. It orchestrates the entire inference process, including initialization, learning, and validation of the hypothetical automaton.

```mermaid
classDiagram
    class GrammarInferer {
        -vocabulary
        -inputDictionary
        -oracle
        -equivalenceOracle
        -resetScript
        -learner
        -inferedAutomaton
        -hypotheticalAutomaton
        +run()
        +infer()
        +getInferedAutomaton()
        +getHypotheticalAutomaton()
        +getSubmitedQueries()
    }
    
    GrammarInferer --|> Thread
    GrammarInferer --> "1" Angluin: learner
    GrammarInferer --> "1" MQCache: cache
    
    class Angluin {
        +learn()
        +getInferedAutomata()
        +addCounterExamples()
        +getSubmitedQueries()
    }
    
    class MQCache {
        +lookupQuery()
        +storeQuery()
    }
    
    classDef default font-size:14px;
```

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:52-96]()

### Core Components Relationship

| Component | Description | Role in Grammar Inference |
|-----------|-------------|---------------------------|
| `GrammarInferer` | Main orchestration class | Coordinates the learning process and provides the interface to the inference system |
| `Angluin` | Implementation of Angluin's L* algorithm | The learning algorithm that builds the state machine |
| `MQCache` | Cache for membership queries | Optimizes performance by avoiding repeated queries |
| `Oracle` | Interface to the target protocol | Answers membership queries about the protocol |
| `EquivalenceOracle` | Validates hypothetical automata | Finds counter-examples that disprove the current hypothesis |

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:53-69]()

## Inference Process

The grammar inference process in Netzob follows a methodical approach to discover a protocol's state machine:

```mermaid
sequenceDiagram
    participant User
    participant GrammarInferer
    participant Angluin
    participant Oracle
    participant EquivalenceOracle
    participant MQCache
    
    User->>GrammarInferer: initialize(vocabulary, inputDictionary, oracle)
    User->>GrammarInferer: run()
    activate GrammarInferer
    
    GrammarInferer->>MQCache: create()
    GrammarInferer->>Angluin: initialize(vocabulary, inputDictionary, oracle)
    
    loop Until equivalent or stopped
        GrammarInferer->>Angluin: learn()
        activate Angluin
        
        loop Membership queries
            Angluin->>MQCache: lookupQuery(query)
            
            alt Query in cache
                MQCache-->>Angluin: result
            else Query not in cache
                Angluin->>Oracle: submitQuery(query)
                Oracle-->>Angluin: result
                Angluin->>MQCache: storeQuery(query, result)
            end
        end
        
        Angluin-->>GrammarInferer: hypotheticalAutomaton
        deactivate Angluin
        
        GrammarInferer->>EquivalenceOracle: findCounterExample(hypotheticalAutomaton)
        activate EquivalenceOracle
        
        loop Equivalence test
            EquivalenceOracle->>MQCache: lookupQuery(query)
            alt Query in cache
                MQCache-->>EquivalenceOracle: result
            else Query not in cache
                EquivalenceOracle->>Oracle: submitQuery(query)
                Oracle-->>EquivalenceOracle: result
                EquivalenceOracle->>MQCache: storeQuery(query, result)
            end
        end
        
        alt Counter-example found
            EquivalenceOracle-->>GrammarInferer: counterExample
            GrammarInferer->>Angluin: addCounterExamples(counterExample)
        else No counter-example
            EquivalenceOracle-->>GrammarInferer: null
            Note over GrammarInferer: Automaton is equivalent
        end
        deactivate EquivalenceOracle
    end
    
    GrammarInferer-->>User: inferedAutomaton
    deactivate GrammarInferer
```

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:95-161]()

### Detailed Workflow

1. **Initialization**: The process starts by creating a `GrammarInferer` with the necessary components: vocabulary, input dictionary, oracle, and equivalence oracle.

2. **Learning Loop**: The inference enters a loop where:
   - The Angluin learner generates a hypothesis automaton
   - The equivalence oracle tests the hypothesis for correctness
   - If a counter-example is found, it's fed back to improve the hypothesis
   - This continues until no counter-examples are found or the process is stopped

3. **Finalizing**: Once the learning process is complete, the inferred automaton is available for use in other Netzob components, visualization, or export.

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:109-146]()

## Implementation Details

### Angluin's L* Algorithm

Netzob implements the Angluin L* algorithm for learning protocol state machines. This algorithm works by:

1. Constructing an observation table based on membership queries
2. Building a hypothesis automaton from this table
3. Using an equivalence oracle to find counter-examples
4. Refining the hypothesis using these counter-examples

The implementation in Netzob uses a variant called Mealy L*Star, which is adapted for learning Mealy machines (a type of finite state machine used to model protocols).

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:40-42](), [src/netzob/Inference/Grammar/GrammarInferer.py:105-109]()

### Membership Queries and Caching

To optimize the learning process, Netzob implements an MQ (Membership Query) cache that stores the results of previous queries to the oracle. This significantly reduces the number of actual interactions with the protocol implementation, improving efficiency.

```mermaid
graph TD
    A["Membership Query"] --> B["MQCache.lookupQuery()"]
    B -->|"Query in cache"| C["Return cached result"]
    B -->|"Query not in cache"| D["Submit query to Oracle"]
    D --> E["Store result in cache"]
    E --> F["Return result"]
    
    classDef default font-size:14px;
```

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:101-103]()

### Equivalence Oracle

The equivalence oracle is responsible for determining whether the hypothetical automaton accurately represents the target protocol. In Netzob, this is typically implemented as a network equivalence oracle that tests the hypothesis against a real protocol implementation.

The most common implementation is the W-Method Network Equivalence Oracle, which generates a set of test cases designed to distinguish between the hypothesis automaton and the true protocol state machine.

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:129-142]()

## Usage Example

Below is a simplified example of how to use the grammar inference system in Netzob:

```python
# Import required components
from netzob.all import *
from netzob.Inference.Grammar.GrammarInferer import GrammarInferer
from netzob.Inference.Grammar.Angluin import MealyLSTAR
from netzob.Inference.Grammar.Oracle import NetworkOracle
from netzob.Inference.Grammar.EquivalenceOracle import WMethodNetworkEquivalenceOracle

# Define the vocabulary (symbols) from previously inferred format
symbols = [symbol1, symbol2, symbol3]  # These would be defined beforehand
vocabulary = Vocabulary(symbols)

# Create input dictionary (mapping from abstract messages to concrete representations)
inputDictionary = {...}  # Define dictionary mapping symbols to concrete messages

# Create network oracle (interface to the target protocol implementation)
oracle = NetworkOracle(targetIP, targetPort)

# Create equivalence oracle
equivalenceOracle = WMethodNetworkEquivalenceOracle(targetIP, targetPort)

# Define callbacks for monitoring the inference process
def on_query_submitted(query):
    print(f"Query submitted: {query}")

def on_hypothesis_generated(automaton):
    print(f"New hypothesis generated with {len(automaton.getStates())} states")

# Create and start the grammar inferer
inferer = GrammarInferer(vocabulary, 
                         inputDictionary, 
                         oracle, 
                         equivalenceOracle, 
                         resetScript=None,  # Optional script to reset the target
                         cb_submitedQuery=on_query_submitted,
                         cb_hypotheticalAutomaton=on_hypothesis_generated)

# Start the inference process
inferer.start()

# Wait for the process to complete
inferer.join()

# Get the inferred automaton
automaton = inferer.getInferedAutomaton()

# Visualize or export the automaton
dot_code = automaton.getDotCode()
```

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:53-75](), [src/netzob/Inference/Grammar/GrammarInferer.py:145-146]()

## Integration with Other Netzob Components

Grammar inference is a key part of Netzob's protocol analysis workflow, typically used after vocabulary inference has identified the message formats. The resulting state machine can be used for:

1. **Protocol Simulation**: Combined with the inferred message formats, the state machine enables Netzob to simulate both client and server sides of a protocol.

2. **Fuzzing**: The state machine guides the fuzzing process by ensuring that test cases follow valid protocol sequences.

3. **Visualization**: The inferred automaton can be visualized using Dot code, providing insights into the protocol's structure.

4. **Protocol Documentation**: The state machine serves as formal documentation of the protocol's behavior and constraints.

```mermaid
graph TD
    A["Raw Traffic Capture"] --> B["Vocabulary Inference"]
    B --> C["Message Format Models"]
    C --> D["Grammar Inference"]
    D --> E["Protocol State Machine"]
    
    E --> F["Protocol Simulation"]
    E --> G["Protocol Fuzzing"]
    E --> H["Visualization/Documentation"]
    
    C -.-> D
    
    classDef default font-size:14px;
```

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:145-166]()

## Limitations and Considerations

When using the grammar inference system in Netzob, be aware of these important considerations:

1. **Active Learning Requirement**: The Angluin L* algorithm requires active interaction with the protocol implementation, which may not always be possible.

2. **Oracle Quality**: The accuracy of the inferred state machine depends heavily on the quality of the oracle's responses.

3. **Complexity**: Protocol state machines can be complex, and learning them may require a large number of queries.

4. **Non-Determinism**: Real protocols may exhibit non-deterministic behavior that is challenging to capture in a state machine model.

5. **Input Dictionary Completeness**: The input dictionary must cover all relevant protocol messages for comprehensive learning.

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:149-155]()

## Performance Optimization

To improve the performance of grammar inference:

1. **Use the MQ Cache**: This is done automatically by the `GrammarInferer` to avoid redundant queries.

2. **Limit the Input Alphabet**: Start with a minimal set of protocol messages and gradually expand as needed.

3. **Implement an Efficient Oracle**: The oracle's response time significantly impacts overall performance.

4. **Select an Appropriate Equivalence Oracle**: Different equivalence oracles have different trade-offs between thoroughness and efficiency.

Sources: [src/netzob/Inference/Grammar/GrammarInferer.py:101-103](), [src/netzob/Inference/Grammar/GrammarInferer.py:158-160]()

---

# Page: Traffic Generation and Simulation

# Traffic Generation and Simulation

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
- [src/netzob/Inference/Grammar/GenericMAT.py](src/netzob/Inference/Grammar/GenericMAT.py)
- [src/netzob/Inference/Vocabulary/EntropyMeasurement.py](src/netzob/Inference/Vocabulary/EntropyMeasurement.py)
- [src/netzob/Inference/Vocabulary/Search/all.py](src/netzob/Inference/Vocabulary/Search/all.py)
- [src/netzob/Inference/Vocabulary/all.py](src/netzob/Inference/Vocabulary/all.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py)
- [test/src/test_netzob/suite_DocTests.py](test/src/test_netzob/suite_DocTests.py)

</details>



## Purpose and Overview

Traffic Generation and Simulation in Netzob enables users to simulate protocol communication by acting as clients, servers, or both. Using protocol models that have been either manually defined or automatically inferred, Netzob can generate realistic network traffic that conforms to these models. This capability is essential for testing protocol implementations, validating security controls, and experimenting with custom protocols.

This page focuses on the components and usage of Netzob's traffic generation system. For information about protocol modeling, see [Protocol Modelization](#3.1), and for protocol inference, see [Protocol Inference](#4).

Sources: [README.rst:48-52](), [doc/documentation/source/index.rst:38-42]()

## Architecture of the Traffic Generation System

The traffic generation system in Netzob is organized around three primary components:

1. **Actor**: Coordinates communication based on an automaton (state machine)
2. **Channel**: Handles the actual network communication (TCP, UDP, etc.)
3. **Abstraction Layer**: Bridges between protocol symbols and raw communication

```mermaid
graph TD
    A["Traffic Generation System"] --> B["Actor"]
    A --> C["Channels"]
    A --> D["Abstraction Layer"]
    
    B --> B1["Protocol Automaton"]
    B --> B2["Callbacks"]
    
    C --> C1["TCP Client/Server"]
    C --> C2["UDP Client/Server"]
    C --> C3["SSL Client"]
    C --> C4["Debug Channel"]
    
    D --> D1["Symbol Translation"]
    D --> D2["Message Handling"]
    
    B1 --> E["States"]
    B1 --> F["Transitions"]
    
    B --"manages"--> C
    B --"uses"--> D
    D --"communicates through"--> C
```

Sources: [test/src/test_netzob/suite_DocTests.py:257-267]()

## Core Components

### Actor

The `Actor` class is the central component of the traffic generation system. It orchestrates communication based on an automaton (state machine) that defines the protocol behavior. The actor can simulate either a client or a server, or even both simultaneously.

An actor uses a communication channel to exchange messages and an abstraction layer to translate between protocol symbols and raw network data.

```mermaid
classDiagram
    class Actor {
        +AbstractChannel channel
        +AbstractionLayer abstraction_layer
        +Automata automata
        +initiate()
        +run(cb_select_data)
        +stop()
    }
    
    Actor --> "1" AbstractChannel: uses
    Actor --> "1" AbstractionLayer: translates through
    Actor --> "1" Automata: follows
    
    class Automata {
        +State initialState
        +addState(state)
        +addTransition(transition)
    }
    
    class AbstractionLayer {
        +writeSymbol(symbol)
        +readSymbols()
    }
    
    class AbstractChannel {
        +open()
        +close()
        +read()
        +write()
    }
```

Actors can be configured with callbacks to customize behavior at specific points in the communication process, such as when selecting data to send or upon receiving specific messages.

Sources: [test/src/test_netzob/suite_DocTests.py:258](), [doc/documentation/source/index.rst:166-178]()

### Communication Channels

Netzob supports various communication channels that allow actors to interact with other systems:

- **TCP Channels**: `TCPClient` and `TCPServer` for TCP/IP communication
- **UDP Channels**: `UDPClient` and `UDPServer` for UDP/IP communication
- **SSL Channel**: `SSLClient` for secure communications
- **Debug Channel**: `DebugChannel` for testing without actual network traffic

Channels implement the `AbstractChannel` interface, which provides methods for opening and closing connections, as well as reading and writing data.

Example channel hierarchy:

```mermaid
graph TD
    A["AbstractChannel"] --> B["TCPClient"]
    A --> C["TCPServer"]
    A --> D["UDPClient"]
    A --> E["UDPServer"]
    A --> F["SSLClient"]
    A --> G["DebugChannel"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:259-267]()

### Abstraction Layer

The `AbstractionLayer` class bridges the gap between high-level protocol symbols and the low-level binary data exchanged over channels. It handles the translation of symbols to raw data and vice versa, ensuring that the actor can work with meaningful protocol elements rather than raw bytes.

```mermaid
graph TD
    A["AbstractionLayer"] --> B["writeSymbol()"]
    A --> C["readSymbols()"]
    
    B --"Converts"--> D["Symbol to Raw Data"]
    C --"Converts"--> E["Raw Data to Symbol"]
    
    F["MessageParser"] --"Used by"--> C
    G["MessageSpecializer"] --"Used by"--> B
```

Sources: [test/src/test_netzob/suite_DocTests.py:212-213]()

## Setting Up a Traffic Simulation

To set up a traffic simulation in Netzob, you need to:

1. Create the protocol model (Symbols and Fields)
2. Define the protocol grammar (Automata with States and Transitions)
3. Set up the communication channel
4. Create an abstraction layer
5. Configure and run the actor

### Basic Setup Process

Here's a high-level overview of the typical setup process:

```mermaid
sequenceDiagram
    participant User
    participant Symbol
    participant Automata
    participant Channel
    participant Actor
    
    User->>Symbol: Define protocol symbols
    User->>Automata: Create automaton
    User->>Automata: Add states
    User->>Automata: Add transitions between states
    User->>Channel: Configure channel (TCP, UDP, etc.)
    User->>Actor: Create actor with channel & automaton
    User->>Actor: Start actor
    Actor->>Channel: Open channel
    Actor->>Automata: Execute transitions
    Actor->>Channel: Exchange data
    User->>Actor: Stop actor
    Actor->>Channel: Close channel
```

## Common Use Cases

### Client-Server Simulation

Netzob can simulate both clients and servers, allowing for complete protocol simulation. You can:

1. Create separate actors for client and server roles
2. Use distinct automatons for each role
3. Connect them using appropriate channels (e.g., TCP client to TCP server)

### Protocol Testing

The traffic generation system can be used to test protocol implementations by:

1. Defining edge cases in the protocol model
2. Creating automatons that explore different protocol paths
3. Checking for expected responses from the system under test

### Integration with Fuzzing

Netzob's traffic generation can be combined with its fuzzing capabilities to:

1. Generate intentionally malformed messages
2. Test protocol robustness and security
3. Identify potential vulnerabilities

For more information on fuzzing, see [Protocol Fuzzing](#6).

## Examples

The Netzob documentation includes several examples of actor usage for different scenarios:

- Common automaton for client and server
- Dedicated automatons for client and server
- Modifying emitted symbols through callbacks
- Handling timeouts and unexpected messages
- Multiple actors on the same channel

These examples can be found in the Netzob documentation, as referenced in the [Traffic Generation section of the documentation index](#5).

## Advanced Features

### Callbacks

Actors support various callbacks that allow customizing behavior:

- Symbol selection callbacks
- Transition selection callbacks
- Error handling callbacks

### Multiple Actors

Multiple actors can be run simultaneously, either:
- On separate channels (simulating different network connections)
- On the same channel (simulating multiple entities on a shared medium)

### Error Handling

The Actor system includes mechanisms for handling various errors:
- Read timeouts
- Unexpected symbols
- Unknown messages
- Channel downs

## Table of Available Channels

| Channel Type | Client Side | Server Side | Description |
|--------------|-------------|-------------|-------------|
| TCP | TCPClient | TCPServer | Standard TCP/IP communication |
| UDP | UDPClient | UDPServer | Connectionless UDP/IP communication |
| SSL | SSLClient | - | Secure communications over SSL/TLS |
| Debug | DebugChannel | - | In-memory channel for testing |

Sources: [test/src/test_netzob/suite_DocTests.py:259-267]()

## Relationship with Protocol Modelization

Traffic generation relies heavily on the protocol models created using Netzob's modelization capabilities. These models define:

1. The structure of protocol messages (Fields and Symbols)
2. The protocol's behavior (States and Transitions)
3. The relationships between message elements

For detailed information on how to create protocol models, see [Protocol Modelization](#3.1).

---

# Page: Communication Channels

# Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/netzob/Inference/Grammar/GenericMAT.py](src/netzob/Inference/Grammar/GenericMAT.py)
- [src/netzob/Inference/Vocabulary/EntropyMeasurement.py](src/netzob/Inference/Vocabulary/EntropyMeasurement.py)
- [src/netzob/Inference/Vocabulary/Search/all.py](src/netzob/Inference/Vocabulary/Search/all.py)
- [src/netzob/Inference/Vocabulary/all.py](src/netzob/Inference/Vocabulary/all.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py)
- [test/src/test_netzob/suite_DocTests.py](test/src/test_netzob/suite_DocTests.py)

</details>



Communication channels in Netzob provide the underlying transport mechanisms for exchanging protocol messages. These channels enable the simulation of network communications, protocol testing, and fuzzing by providing standardized interfaces to various communication methods like TCP, UDP, SSL, and others.

For information about using channels with Actors for protocol simulation, see [Traffic Generation and Simulation](#5).

## Channel Architecture

Netzob's communication channels follow a consistent architecture with a common base class and specialized implementations for different protocols.

### Channel Class Hierarchy

```mermaid
classDiagram
    class "AbstractChannel" {
        +openChannel()
        +closeChannel()
        +read()
        +write()
        +sendReceive()
    }
    "AbstractChannel" <|-- "IPChannel"
    "AbstractChannel" <|-- "RawEthernetChannel"
    "AbstractChannel" <|-- "DebugChannel"
    "IPChannel" <|-- "TCPClient"
    "IPChannel" <|-- "TCPServer"
    "IPChannel" <|-- "UDPClient"
    "IPChannel" <|-- "UDPServer"
    "IPChannel" <|-- "SSLClient"
    "IPChannel" <|-- "RawIPClient"
```

Sources: [test/src/test_netzob/suite_DocTests.py:256-268]()

### Channel Integration with Netzob Architecture

```mermaid
flowchart TD
    A["Actor"] --> B["AbstractionLayer"]
    B --> C["Channel"]
    C --> C1["TCPServer/Client"]
    C --> C2["UDPServer/Client"] 
    C --> C3["SSLClient"]
    C --> C4["DebugChannel"]
    C --> C5["RawIP/Ethernet"]
    
    D["Symbol"] --> B
    E["Protocol"] --> A
    A --> F["Message"]
    F --> G["Communication Flow"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:256-268](), [src/netzob/Inference/Grammar/GenericMAT.py:58-78]()

## Available Channel Types

Netzob supports various channel types for different communication protocols and testing scenarios.

### Network Channels

| Channel Type | Description | Use Cases |
|--------------|-------------|-----------|
| TCPClient | Implements a TCP client | General-purpose TCP protocols |
| TCPServer | Implements a TCP server | Receiving TCP connections |
| UDPClient | Implements a UDP client | Stateless, lightweight protocols |
| UDPServer | Implements a UDP server | Receiving UDP datagrams |
| SSLClient | Implements an SSL client | Secure communications |
| RawIPClient | Implements a raw IP client | Low-level IP protocol testing |
| RawEthernetChannel | Implements Ethernet-level communications | Link-layer protocol analysis |

### Special Channels

| Channel Type | Description | Use Cases |
|--------------|-------------|-----------|
| DebugChannel | Channel for debugging purposes | Testing without network communication |

Sources: [test/src/test_netzob/suite_DocTests.py:256-268]()

## Channel Usage

Channels in Netzob are typically used in conjunction with the AbstractionLayer, which handles the conversion between raw data and Symbol objects.

### Opening and Closing Channels

Channels must be explicitly opened before use and closed after use:

```python
# Create a TCP client channel
channel = TCPClient(remoteIP="127.0.0.1", remotePort=8888, timeout=1.0)

# Open the channel
channel.openChannel()

# Use the channel
...

# Close the channel when done
channel.closeChannel()
```

### Communication Examples

Channels can be used either directly or through the AbstractionLayer:

#### Direct Channel Usage

```python
# Write data to a channel
channel.write(b"Hello, world!")

# Read data from a channel
data = channel.read()
```

#### Using Channels with AbstractionLayer

```python
# Create a channel
client_channel = TCPClient(remoteIP="127.0.0.1", remotePort=8888, timeout=1.0)

# Create an abstraction layer with the channel and symbols
abstraction_layer = AbstractionLayer(client_channel, symbols=[s_a, s_b, s_c])

# Open the channel
abstraction_layer.openChannel()

# Write a symbol
abstraction_layer.writeSymbol(s_a)

# Read symbols
symbols, data = abstraction_layer.readSymbols()

# Close the channel
abstraction_layer.closeChannel()
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:58-78](), [src/netzob/Inference/Grammar/GenericMAT.py:92-177]()

## Communication Flow

The following diagram illustrates the typical flow of data through Netzob's communication channels when performing protocol simulation:

```mermaid
sequenceDiagram
    participant A as "Actor"
    participant AL as "AbstractionLayer"
    participant C as "Channel"
    participant T as "Target System"
    
    A->>AL: Create with channel and symbols
    AL->>C: openChannel()
    C->>T: Establish connection
    
    A->>AL: writeSymbol(symbol)
    AL->>C: write(raw_data)
    C->>T: Send data
    
    T->>C: Send response
    C->>AL: read() returns raw_data
    AL->>A: readSymbols() returns symbols
    
    A->>AL: closeChannel()
    AL->>C: closeChannel()
    C->>T: Close connection
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:92-131]()

## Channel Configuration Parameters

Each channel type has specific configuration parameters that can be set during initialization:

### TCP Channels

| Parameter | Description |
|-----------|-------------|
| localIP | Local IP address for binding (server) |
| localPort | Local port for binding (server) |
| remoteIP | Remote IP address to connect to (client) |
| remotePort | Remote port to connect to (client) |
| timeout | Socket timeout in seconds |

### UDP Channels

| Parameter | Description |
|-----------|-------------|
| localIP | Local IP address for binding |
| localPort | Local port for binding |
| remoteIP | Remote IP address to send to |
| remotePort | Remote port to send to |
| timeout | Socket timeout in seconds |

### SSL Client Channel

| Parameter | Description |
|-----------|-------------|
| remoteIP | Remote IP address to connect to |
| remotePort | Remote port to connect to |
| timeout | Socket timeout in seconds |
| sslContext | SSL context configuration |

Sources: [test/src/test_netzob/suite_DocTests.py:256-268](), [src/netzob/Inference/Grammar/GenericMAT.py:58-78]()

## Error Handling

Channels can encounter various errors, including:

- Connection failures
- Timeout errors
- Channel down conditions

Netzob provides mechanisms to handle these errors, such as the `ChannelDownException`:

```python
try:
    abstractionLayer.writeSymbol(symbol)
except ChannelDownException as e:
    logger.debug("Channel is Down")
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:142-145]()

## Integration with Other Components

Channels are a core component of Netzob's protocol simulation capabilities and integrate with other key components:

### Using Channels with Actors

```mermaid
flowchart LR
    S1["Symbol 1"] --> A["Actor"]
    S2["Symbol 2"] --> A
    A --> AL["AbstractionLayer"]
    AL --> C["Channel"]
    C --> T["Target System"]
```

Actors encapsulate the communication logic for protocol simulation, using channels to send and receive data:

```python
# Create a TCP server actor
server = Actor(TCPServer(localIP="127.0.0.1", localPort=8888), symbols)

# Start the actor
server.start()

# Stop the actor when done
server.stop()
```

Sources: [test/src/test_netzob/suite_DocTests.py:258-262]()

### Using Channels for Protocol Learning

Channels are also used during protocol inference, particularly when implementing equivalence oracles for grammar inference algorithms:

```python
# Create a channel to communicate with the target system
channel = TCPClient(remoteIP="127.0.0.1", remotePort=8888)

# Create an abstraction layer
abstraction_layer = AbstractionLayer(channel, symbols)

# Create a MAT (Minimal Adequate Teacher) using the abstraction layer
mat = GenericMAT(abstraction_layer)

# Use the MAT to learn the protocol
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:55-81]()

## Advanced Channel Features

### Encoding Functions

Channels can be augmented with encoding functions to handle specific data transformations like Base64 or ZLib compression:

```python
from netzob.Model.Vocabulary.Functions.EncodingFunctions.Base64EncodingFunction import Base64EncodingFunction
from netzob.Model.Vocabulary.Functions.EncodingFunctions.ZLibEncodingFunction import ZLibEncodingFunction

# Apply Base64 encoding to a field
field.addEncodingFunction(Base64EncodingFunction())

# Apply ZLib compression to a field
field.addEncodingFunction(ZLibEncodingFunction(compression_level=9))
```

Sources: [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py:54-134](), [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py:54-145]()

### Network Analysis 

Channels can be used in conjunction with entropy measurement for analyzing network traffic:

```python
# Measure entropy across messages
entropy_values = [value for value in EntropyMeasurement.measure_entropy(messages)]

# Look for high entropy regions that might indicate encryption or compression
for i, value in enumerate(entropy_values):
    if value > 7.0:
        print(f"Position {i} has high entropy ({value}), likely encrypted or compressed")
```

Sources: [src/netzob/Inference/Vocabulary/EntropyMeasurement.py:43-165]()

---

# Page: Protocol Fuzzing

# Protocol Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [README.rst](README.rst)
- [doc/documentation/source/conf.py](doc/documentation/source/conf.py)
- [doc/documentation/source/favicon.ico](doc/documentation/source/favicon.ico)
- [doc/documentation/source/index.rst](doc/documentation/source/index.rst)
- [doc/documentation/source/installation/python.rst](doc/documentation/source/installation/python.rst)
- [doc/documentation/source/language_specification/fuzzing.rst](doc/documentation/source/language_specification/fuzzing.rst)
- [doc/documentation/source/language_specification/fuzzing_automata.rst](doc/documentation/source/language_specification/fuzzing_automata.rst)
- [requirements.txt](requirements.txt)
- [src/netzob/Common/Utils/Decorators.py](src/netzob/Common/Utils/Decorators.py)
- [src/netzob/Common/Utils/MatrixList.py](src/netzob/Common/Utils/MatrixList.py)
- [src/netzob/Common/Utils/TypedList.py](src/netzob/Common/Utils/TypedList.py)
- [src/netzob/Model/Vocabulary/Preset.py](src/netzob/Model/Vocabulary/Preset.py)

</details>



## Purpose and Scope

Protocol Fuzzing in Netzob is a key capability that helps security evaluators create custom fuzzers for proprietary or undocumented protocols. This page covers the fuzzing mechanisms provided by Netzob, including message format fuzzing and protocol state machine fuzzing. For information about protocol modeling that forms the foundation for fuzzing, see [Protocol Modelization](#3.1). For details about traffic generation that can use fuzzing results, see [Traffic Generation and Simulation](#5).

## Overview of Protocol Fuzzing

Protocol fuzzing is the process of sending intentionally malformed data to protocol implementations to discover vulnerabilities or edge cases. Netzob provides a comprehensive fuzzing framework that supports both message format fuzzing (modifying field values) and automata fuzzing (manipulating protocol state transitions).

The core of Netzob's fuzzing capability is built around two main approaches:

1. **Message Format Fuzzing**: Alters field values within a symbol to generate invalid or unexpected data
2. **State Machine Fuzzing**: Manipulates the protocol's automata to explore different state transitions

### Key Fuzzing Components

```mermaid
graph TD
    A["Protocol Fuzzing"] --> B["Message Format Fuzzing"]
    A --> C["Automata Fuzzing"]
    
    B --> D["Preset"]
    B --> E["Mutators"]
    
    D --> D1["Fixed Values"]
    D --> D2["Fuzzing Configuration"]
    
    E --> E1["TypeMutators"]
    E --> E2["FieldMutators"]
    
    E1 --> E11["IntegerMutator"]
    E1 --> E12["StringMutator"]
    E1 --> E13["RawMutator"]
    E1 --> E14["Others..."]
    
    E2 --> E21["DomainMutator"]
    E2 --> E22["AltMutator"]
    E2 --> E23["AggMutator"]
    E2 --> E24["RepeatMutator"]
    
    C --> F["Automata.mutate()"]
    F --> F1["State Mutation"]
    F --> F2["Transition Mutation"]
```

Sources: [README.rst:53-56](), [src/netzob/Model/Vocabulary/Preset.py:84-86]()

## Message Format Fuzzing

Message format fuzzing in Netzob is primarily handled through the `Preset` class, which enables configuration of field values during symbol specialization. The `Preset` class can be used both for setting fixed values and for defining fuzzing strategies.

### Fuzzing Modes

Netzob supports two fundamental fuzzing modes:

| Mode | Description |
|------|-------------|
| `FuzzingMode.GENERATE` | Directly produces random messages without starting from a valid base |
| `FuzzingMode.MUTATE` | First generates a legitimate message from a symbol, then applies mutations to it |

Sources: [src/netzob/Model/Vocabulary/Preset.py:483-490]()

### Architecture of Message Format Fuzzing

```mermaid
graph LR
    A["Symbol"] --> B["Preset"]
    B --> C["Mutators"]
    
    C --> D["DomainMutator"]
    D --> D1["IntegerMutator"]
    D --> D2["StringMutator"]
    D --> D3["RawMutator"]
    D --> D4["IPv4Mutator"]
    D --> D5["TimestampMutator"]
    D --> D6["BitArrayMutator"]
    D --> D7["HexaStringMutator"]
    
    C --> E["VariableNodeMutators"]
    E --> E1["AltMutator"]
    E --> E2["AggMutator"]
    E --> E3["RepeatMutator"]
    
    B --> F["Generator"]
    F --> F1["xorshift (default)"]
    F --> F2["determinist"]
    F --> F3["custom generator"]
    
    B --> G["Symbol.specialize()"]
    G --> H["Fuzzed Messages"]
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:69-82](), [src/netzob/Model/Vocabulary/Preset.py:416-426]()

### Basic Fuzzing Example

To fuzz a field in a symbol:

```python
from netzob.all import *

# Create a symbol with one field
f_data = Field(domain=int8())
symbol = Symbol(fields=[f_data])

# Create a preset for the symbol
preset = Preset(symbol)

# Configure fuzzing for the field
preset.fuzz(f_data)

# Generate a fuzzed message
next(symbol.specialize(preset))
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:957-962]()

### Type-Specific Fuzzing Options

Netzob provides specialized fuzzing capabilities for different data types:

#### Integer Fuzzing Options

| Option | Description |
|--------|-------------|
| `interval` | The scope of values to generate (default, full, or custom range) |
| `lengthBitSize` | Bit size for storing generated values (8, 16, 24, 32, 64) |

#### String Fuzzing Options

| Option | Description |
|--------|-------------|
| `endChar` | Terminal character(s) for the string |
| `interval` | Range for string length |
| `lengthBitSize` | Bit size for encoding the length |
| `naughtyStrings` | List of potentially dangerous strings |

#### Raw Data Fuzzing Options

| Option | Description |
|--------|-------------|
| `interval` | Range for data length |
| `lengthBitSize` | Bit size for encoding the length |

Sources: [src/netzob/Model/Vocabulary/Preset.py:538-570](), [src/netzob/Model/Vocabulary/Preset.py:579-627](), [src/netzob/Model/Vocabulary/Preset.py:656-687]()

### Advanced Fuzzing Configuration

#### Controlling the Number of Mutations

```python
# Set a maximum number of mutations (absolute limit)
preset.fuzz(symbol, counterMax=80)

# Set a maximum number of mutations (as a ratio of total possible values)
preset.fuzz(symbol, counterMax=0.001)  # 0.1% of all possible values
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:1160-1176]()

#### Using a Custom Generator

```python
# Use a custom generator function
def my_callable():
    return random.choice([b'\x41', b'\x42', b'\x43'])
    
preset[f1] = my_callable

# Use a custom iterator
my_iter = iter([b'\x41', b'\x42', b'\x43'])
preset[f1] = my_iter
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:327-336](), [src/netzob/Model/Vocabulary/Preset.py:305-315]()

## Automata Fuzzing

In addition to message format fuzzing, Netzob supports fuzzing of protocol state machines through the `Automata.mutate()` method. This allows exploring different state transitions and protocol behaviors.

### Automata Fuzzing Process

```mermaid
graph TD
    A["Protocol State Machine"] --> B["Automata.mutate()"]
    B --> C["State Mutation"]
    B --> D["Transition Mutation"]
    
    C --> C1["Add States"]
    C --> C2["Remove States"]
    C --> C3["Modify States"]
    
    D --> D1["Add Transitions"]
    D --> D2["Remove Transitions"]
    D --> D3["Modify Transition Conditions"]
    
    B --> E["Mutated Automata"]
    E --> F["Actor"]
    F --> G["Traffic Generation"]
```

Sources: [doc/documentation/source/language_specification/fuzzing_automata.rst:3-8]()

## Integration with Other Netzob Components

Netzob's fuzzing capability is designed to integrate seamlessly with other components of the framework, particularly with Actors for communication and with the protocol modelization system.

### Fuzzing with Actors

Actors can use fuzzed messages at specific states in an automaton, allowing fine-tuned fuzzing strategies:

```mermaid
graph LR
    A["Preset"] --> B["Symbol"]
    A --> C["Fuzzing Configuration"]
    
    B --> D["Actor"]
    C --> D
    
    D --> E["Automaton"]
    D --> F["Channel"]
    
    F --> G["Network"]
    
    E --> E1["States"]
    E --> E2["Transitions"]
    
    E1 --> E11["State with Fuzzing"]
    E11 --> H["Fuzzed Message"]
```

Sources: [doc/documentation/source/index.rst:196-203]()

## Advanced Techniques

### Fuzzing Specific Fields at Specific States

Netzob allows targeting fuzzing to specific fields at specific states in an automaton:

```python
# Create a symbol with two fields
f1 = Field(name="header", domain=int8())
f2 = Field(name="payload", domain=Raw())
symbol = Symbol([f1, f2])

# Create an automaton with states
automaton = Automata()
state1 = State("INIT")
state2 = State("READY")
automaton.addState(state1)
automaton.addState(state2)

# Configure fuzzing for the payload field only
preset = Preset(symbol)
preset.fuzz(f2)  # Only fuzz the payload

# Create an actor that will use fuzzing only in state2
actor = Actor(automaton, [symbol], preset=preset, fuzzing_state=state2)
```

### Combining Message Format and Automata Fuzzing

For comprehensive protocol testing, both message format and automata fuzzing can be combined:

```python
# Create a symbol and configure fuzzing
symbol = Symbol([Field(Raw())])
preset = Preset(symbol)
preset.fuzz(symbol)

# Create and mutate an automaton
automaton = Automata()
# ... define states and transitions
automaton.mutate()

# Use both in an actor
actor = Actor(automaton, [symbol], preset=preset)
```

## Conclusion

Protocol fuzzing in Netzob provides a powerful way to test protocol implementations by generating invalid or unexpected data. By leveraging both message format fuzzing and automata fuzzing, security researchers can thoroughly test protocol implementations to find vulnerabilities or edge cases.

The flexible configuration options allow for fine-tuned control over the fuzzing process, from simple random value generation to complex targeted fuzzing at specific protocol states.

---

# Page: Presets and Mutators

# Presets and Mutators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [src/netzob/Common/Utils/Decorators.py](src/netzob/Common/Utils/Decorators.py)
- [src/netzob/Common/Utils/MatrixList.py](src/netzob/Common/Utils/MatrixList.py)
- [src/netzob/Common/Utils/TypedList.py](src/netzob/Common/Utils/TypedList.py)
- [src/netzob/Model/Vocabulary/Preset.py](src/netzob/Model/Vocabulary/Preset.py)

</details>



This page documents Netzob's preset and mutator system, which enables protocol fuzzing and message generation with controlled field values. Presets allow users to fix values for specific fields during message generation, while mutators implement various fuzzing strategies to generate test cases for protocol implementations.

For information about general protocol fuzzing strategies, see [Protocol Fuzzing](#6).

## Overview

The preset and mutator system provides two key capabilities:

1. **Value Fixing**: Precisely control the value of specific fields during message generation
2. **Protocol Fuzzing**: Generate protocol-aware test cases to discover vulnerabilities in implementations

These capabilities are implemented through two main components:

```mermaid
graph TD
    A["Preset"] -- "uses" --> B["Mutators"]
    A -- "applied to" --> C["Symbol/Field"]
    A -- "controls" --> D["Message Generation"]
    B -- "implements" --> E["Fuzzing Strategies"]
    
    subgraph "Mutator Types"
        F["DomainMutator"] --- G["IntegerMutator"]
        F --- H["StringMutator"]
        F --- I["RawMutator"]
        F --- J["ComplexMutators"]
        J --- K["AltMutator"]
        J --- L["AggMutator"]
        J --- M["RepeatMutator"]
    end
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:83-2154]()

## Preset System

The `Preset` class serves as the main interface for configuring field values during message generation. It works like a Python dictionary, mapping fields or variables to specific values or fuzzing strategies.

### Key Features

- **Field Value Fixing**: Define exact values for fields during message generation
- **Variable Value Fixing**: Set values for specific variables within fields
- **Fuzzing Configuration**: Apply fuzzing strategies to fields, variables, or types
- **Access by Name**: Reference fields/variables by object reference or by name

```mermaid
classDiagram
    class Preset {
        +symbol: AbstractField
        +name: str
        +mappingTypesMutators: Dict
        +mappingFieldsMutators: Dict
        +__init__(symbol, name)
        +__setitem__(key, value)
        +fuzz(key, value, mode, generator, seed, counterMax)
        +unset(key)
        +clear()
        +update(new_preset)
        +copy()
    }
    
    Preset -- AbstractField: applied to
    Preset -- Mutator: uses
    
    class Mutator {
        +domain: AbstractVariable
        +mode: FuzzingMode
        +generator
        +seed: int
    }
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:83-104](), [src/netzob/Model/Vocabulary/Preset.py:428-459]()

### Using Presets

Presets allow you to control message generation in several ways:

1. **Setting fixed values for fields**:

```python
# Create a preset for the symbol
preset = Preset(symbol)
# Fix the value of a field (multiple ways)
preset[field] = b'\x41'        # Using field object
preset["field_name"] = b'\x41' # Using field name
preset[variable] = b'\x41'     # Using variable object
```

2. **Using dynamic value generators**:

```python
# Use a generator function
preset[field] = (x for x in [b'\x41', b'\x42', b'\x43'])
# Use a callable
preset[field] = lambda: random.choice([b'\x41', b'\x42', b'\x43'])
```

3. **Clearing and updating presets**:

```python
# Clear all preset values
preset.clear()
# Update from another preset
preset.update(another_preset)
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:1193-1246](), [src/netzob/Model/Vocabulary/Preset.py:1299-1373]()

## Mutators

Mutators are the components that implement fuzzing strategies for different data types. Each mutator specializes in generating test values for a specific type of data.

### Mutator Hierarchy

```mermaid
graph TD
    DM["DomainMutator"] --> IM["IntegerMutator"]
    DM --> SM["StringMutator"]
    DM --> RM["RawMutator"]
    DM --> HSM["HexaStringMutator"]
    DM --> BAM["BitArrayMutator"]
    DM --> IPv4M["IPv4Mutator"]
    DM --> TM["TimestampMutator"]
    
    DM --> NM["Node Mutators"]
    NM --> AM["AltMutator"]
    NM --> AgM["AggMutator"]
    NM --> ReM["RepeatMutator"]
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:414-427](), [src/netzob/Model/Vocabulary/Preset.py:68-81]()

### Mutator Types

Netzob provides different mutators for different data types:

| Mutator Type | Target Data Type | Description |
|--------------|------------------|-------------|
| IntegerMutator | Integer | Generates integer values within specified ranges |
| StringMutator | String | Generates string values with optional dangerous strings |
| RawMutator | Raw | Generates random byte sequences |
| HexaStringMutator | HexaString | Generates random hexadecimal strings |
| BitArrayMutator | BitArray | Generates random bit arrays |
| IPv4Mutator | IPv4 | Generates IPv4 addresses |
| TimestampMutator | Timestamp | Generates timestamp values |
| AltMutator | Alt | Handles alternative variable nodes |
| AggMutator | Agg | Handles aggregate variable nodes |
| RepeatMutator | Repeat | Handles repeated variable nodes |

Sources: [src/netzob/Model/Vocabulary/Preset.py:414-427](), [src/netzob/Model/Vocabulary/Preset.py:68-81]()

## Fuzzing Configuration

The `fuzz()` method of the `Preset` class is the main entry point for configuring fuzzing strategies.

### Fuzzing Modes

Fuzzing can operate in different modes:

- **GENERATE**: Directly produces a random message (default)
- **MUTATE**: Generates a legitimate message first, then applies mutations
- **FIXED**: Uses a fixed value (same as using preset[field] = value)

```mermaid
graph LR
    A["Preset.fuzz()"] --> B{FuzzingMode}
    B --> C["GENERATE"]
    B --> D["MUTATE"]
    B --> E["FIXED"]
    
    C --> F["Generate random value"]
    D --> G["Generate valid value"]
    D --> H["Apply mutations"]
    E --> I["Use fixed value"]
    
    subgraph "Parameters"
        J["key: Target field/variable"]
        K["mode: Fuzzing mode"]
        L["generator: Value generator"]
        M["seed: Random seed"]
        N["counterMax: Max mutations"]
        O["options: Type-specific options"]
    end
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:458-1191]()

### Fuzzing Generators

Two main generator types are available:

1. **xorshift**: Efficient pseudo-random number generator (default)
2. **determinist**: Produces deterministic values useful for testing interval boundaries

### Type-Specific Fuzzing Options

Different data types support different fuzzing options:

#### Integer Options

- **interval**: The scope of values to generate
- **lengthBitSize**: Size in bits of memory for encoding generated values

#### String Options

- **endChar**: Character(s) which will end the string
- **interval**: The scope of values to generate
- **lengthBitSize**: Size in bits of memory for encoding length
- **naughtyStrings**: List of potentially dangerous strings

#### Complex Type Options (Alt, Agg, Repeat)

- **mutateChild**: Whether to also fuzz children variables
- **mappingTypesMutators**: Override for default mutator mapping
- **maxDepth**: Limit recursive calls to the mutator (for Alt)
- **interval**: The scope of values to generate (for Repeat)

Sources: [src/netzob/Model/Vocabulary/Preset.py:533-925]()

## Fuzzing Workflow

The following diagram illustrates how fuzzing is applied during message generation:

```mermaid
sequenceDiagram
    participant User
    participant Preset
    participant Symbol
    participant Field
    participant Mutator
    
    User->>Preset: Create preset(symbol)
    User->>Preset: fuzz(field, options)
    Preset->>Preset: Create appropriate mutator
    User->>Symbol: specialize(preset)
    Symbol->>Field: specialize(preset)
    Field->>Preset: Get value/mutator for field
    Preset->>Mutator: Generate value
    Mutator-->>Preset: Return fuzzing value
    Preset-->>Field: Return value
    Field-->>Symbol: Return specialized data
    Symbol-->>User: Return generated message
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:1247-1298](), [src/netzob/Model/Vocabulary/Preset.py:458-1191]()

## Limiting Fuzzing Runs

When fuzzing, it's often desirable to limit the number of test cases generated:

- **counterMax parameter**: Limits the number of mutations to produce
  - Can be an absolute integer value
  - Can be a float (0.0-1.0) representing a percentage of possible values
- **setFuzzingCounterMax()**: Sets a global limit for all mutators

```python
# Limit to 1000 mutations
preset.fuzz(field, counterMax=1000)

# Limit to 0.1% of possible values
preset.fuzz(field, counterMax=0.001)

# Set global limit
preset.setFuzzingCounterMax(1000)
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:1810-1837](), [src/netzob/Model/Vocabulary/Preset.py:505-513]()

## Example Usage

Here are some common usage patterns for the preset and mutator system:

### Fixed Value Preset

```python
from netzob.all import *

# Create fields and symbol
f_dport = Field(name="udp.dport", domain=Integer(unitSize=UnitSize.SIZE_8))
f_payload = Field(name="udp.payload", domain=Raw(nbBytes=2))
symbol_udp = Symbol(name="udp", fields=[f_dport, f_payload])

# Create preset with fixed values
preset = Preset(symbol_udp)
preset[f_dport] = 11
preset[f_payload] = b"\xaa\xbb"

# Generate message
message = next(symbol_udp.specialize(preset))
# Result: b'\x00\x0b\xaa\xbb'
```

### Fuzzing Example

```python
from netzob.all import *

# Create field and symbol
f_data = Field(domain=int16(interval=(1, 4)))
symbol = Symbol(name="sym", fields=[f_data])

# Configure fuzzing
preset = Preset(symbol)
preset.fuzz(f_data, interval=(20, 32000))

# Generate fuzzed messages
for i in range(10):
    message = next(symbol.specialize(preset))
    # Use message for testing
```

### Advanced Fuzzing

```python
from netzob.all import *

# Create complex field structure
f_data1 = Field(name="data1", domain=int8(interval=(1, 4)))
f_data2 = Field(name="data2", domain=int8(interval=(5, 8)))
f_agg = Field(name="agg", domain=Agg([f_data1, f_data2]))
symbol = Symbol(name="sym", fields=[f_agg])

# Configure custom mutator mapping
preset = Preset(symbol)
mapping = {}
mapping[Integer] = {'generator':'determinist'}
preset.fuzz(f_agg, mappingTypesMutators=mapping)

# Generate fuzzed messages with deterministic integer values
message = next(symbol.specialize(preset))
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:135-158](), [src/netzob/Model/Vocabulary/Preset.py:966-997](), [src/netzob/Model/Vocabulary/Preset.py:1082-1110]()

## Integration with Other Components

The preset and mutator system integrates with other Netzob components:

```mermaid
graph TD
    A["Symbol"] -- "uses" --> B["Preset"]
    B -- "configures" --> C["Field Specialization"]
    B -- "uses" --> D["Mutators"]
    A -- "outputs" --> E["Generated Messages"]
    F["Protocol Testing"] -- "uses" --> E
    G["Vulnerability Discovery"] -- "uses" --> E
    
    subgraph "Symbol System"
        A
        C
    end
    
    subgraph "Preset System"
        B
        D
    end
    
    subgraph "Applications"
        F
        G
    end
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:83-104]()

## Best Practices

When using presets and mutators, consider these best practices:

1. **Start with precise values**: Begin with fixed preset values to establish a baseline before fuzzing
2. **Use proper generators**: 
   - Use 'xorshift' generator for broad coverage
   - Use 'determinist' generator to test boundary conditions
3. **Limit test cases**: Use counterMax to avoid generating too many test cases
4. **Target specific fields**: Fuzz one field at a time to better isolate issues
5. **Combine with assertions**: Use field relations (size, checksum) to maintain valid protocol structure while fuzzing

Sources: [src/netzob/Model/Vocabulary/Preset.py:933-1178]()

---

# Page: C Extensions

# C Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.txt](AUTHORS.txt)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.rst](NEWS.rst)
- [lib/argsFactories/factory.c](lib/argsFactories/factory.c)
- [lib/includes/Interface.h](lib/includes/Interface.h)
- [lib/includes/Needleman.h](lib/includes/Needleman.h)
- [lib/includes/Py_lib/commonPythonLib.h](lib/includes/Py_lib/commonPythonLib.h)
- [lib/includes/Py_lib/libInterface.h](lib/includes/Py_lib/libInterface.h)
- [lib/includes/Py_lib/libNeedleman.h](lib/includes/Py_lib/libNeedleman.h)
- [lib/includes/Py_lib/libScoreComputation.h](lib/includes/Py_lib/libScoreComputation.h)
- [lib/includes/clusterBySnappy.h](lib/includes/clusterBySnappy.h)
- [lib/includes/commonLib.h](lib/includes/commonLib.h)
- [lib/includes/factory.h](lib/includes/factory.h)
- [lib/includes/scoreComputation.h](lib/includes/scoreComputation.h)
- [lib/interface/Interface.c](lib/interface/Interface.c)
- [lib/interface/Py_lib/libInterface.c](lib/interface/Py_lib/libInterface.c)
- [lib/libNeedleman/Needleman.c](lib/libNeedleman/Needleman.c)
- [lib/libNeedleman/Py_lib/libNeedleman.c](lib/libNeedleman/Py_lib/libNeedleman.c)
- [lib/libNeedleman/Py_lib/libScoreComputation.c](lib/libNeedleman/Py_lib/libScoreComputation.c)
- [lib/libNeedleman/scoreComputation.c](lib/libNeedleman/scoreComputation.c)
- [lib/tools/getBID.c](lib/tools/getBID.c)
- [pyproject.toml](pyproject.toml)
- [resources/quality/git-hooks/pre-commit.py](resources/quality/git-hooks/pre-commit.py)
- [setup.py](setup.py)
- [src/netzob/Common/C_Extensions/WrapperArgsFactory.py](src/netzob/Common/C_Extensions/WrapperArgsFactory.py)
- [src/netzob/Common/C_Extensions/WrapperMessage.py](src/netzob/Common/C_Extensions/WrapperMessage.py)
- [src/netzob/Common/C_Extensions/__init__.py](src/netzob/Common/C_Extensions/__init__.py)
- [src/netzob/Common/DepCheck.py](src/netzob/Common/DepCheck.py)
- [src/netzob/release.py](src/netzob/release.py)

</details>



The C Extensions in Netzob provide high-performance implementations of computationally intensive operations that are critical for protocol analysis and inference. These modules are implemented in C to achieve significantly better performance than equivalent Python implementations, enabling efficient processing of large protocol traces.

For information about building these extensions, see [Build System](#8.1).

## Overview and Architecture

Netzob's C Extensions include several modules that handle performance-critical operations:

```mermaid
graph TD
    A["Python API"] --> B["C Extensions"]
    B --> C["_libNeedleman"]
    B --> D["_libScoreComputation"]
    B --> E["_libInterface"]
    B --> F["_libRelation"]
    B --> G["xorshift (Cython)"]
    
    C --> H["Sequence Alignment"]
    D --> I["Similarity Computation"]
    E --> J["Data Serialization/Deserialization"]
    F --> K["Relationship Detection"]
    G --> L["Random Number Generation"]
```

These extensions are defined in the `setup.py` file and compiled during Netzob installation. They are integrated with the Python codebase through wrapper classes that handle data conversion between Python and C.

Sources: [setup.py:135-177](setup.py:135-177)

## Core C Extensions

### _libNeedleman

The `_libNeedleman` extension implements the Needleman-Wunsch algorithm, which is fundamental for sequence alignment of protocol messages. This algorithm identifies common patterns and differences between messages.

Key functions:
- `alignMessages`: Aligns multiple messages to find common patterns
- `alignTwoMessages`: Aligns exactly two messages using dynamic programming
- `getSimilarityScore`: Computes similarity between message elements

```mermaid
graph LR
    A["Python Code"] --> B["_libNeedleman.alignMessages()"]
    A --> C["_libNeedleman.alignTwoMessages()"]
    
    B --> D["Analyze multiple messages"]
    C --> E["Compare two messages"]
    
    D --> F["Sequence alignment"]
    E --> F
    
    F --> G["Identify static/dynamic regions"]
    G --> H["Return aligned result"]
    H --> A
```

The Needleman-Wunsch algorithm works by:
1. Creating a scoring matrix between sequences
2. Finding the optimal alignment path through the matrix
3. Constructing an aligned result that identifies static (common) and dynamic (variable) regions

Sources: [lib/libNeedleman/Needleman.c:41-135](lib/libNeedleman/Needleman.c:41-135), [lib/libNeedleman/Needleman.c:138-695](lib/libNeedleman/Needleman.c:138-695)

### _libScoreComputation

The `_libScoreComputation` extension calculates similarity scores between messages, which is essential for clustering and classification of protocol messages.

Key function:
- `computeSimilarityMatrix`: Computes a pairwise similarity matrix for all messages

```mermaid
graph TD
    A["Python Code"] --> B["_libScoreComputation.computeSimilarityMatrix()"]
    B --> C["For each message pair"]
    C --> D["Align messages"]
    D --> E["Compute similarity score"]
    E --> F["Store in matrix"]
    F --> G["Return similarity matrix"]
    G --> A
```

The similarity computation process:
1. Compares each pair of messages using Needleman-Wunsch alignment
2. Calculates a similarity score based on the alignment
3. Stores scores in a matrix that can be used for clustering
4. Provides progress updates through a callback mechanism

Sources: [lib/libNeedleman/scoreComputation.c:50-109](lib/libNeedleman/scoreComputation.c:50-109)

### _libInterface

The `_libInterface` extension provides utilities for efficient data transfer between Python and C code.

Key functions:
- `deserializeMessages`: Converts serialized message data into C structures
- `deserializeGroups`: Converts serialized group data into C structures
- `serializeMessage`: Converts C message structures back to Python objects

```mermaid
graph TD
    A["Python Objects"] --> B["_libInterface.deserializeMessages()"]
    A --> C["_libInterface.deserializeGroups()"]
    
    B --> D["C Message Structures"]
    C --> E["C Group Structures"]
    
    D --> F["C Processing"]
    E --> F
    
    F --> G["_libInterface.serializeMessage()"]
    G --> H["Python Objects"]
```

The interface functions parse binary data according to specific formats and construct appropriate C structures, enabling efficient processing in the C extensions.

Sources: [lib/interface/Interface.c:64-266](lib/interface/Interface.c:64-266)

### _libRelation

The `_libRelation` extension is used for detecting relationships between different parts of a protocol, such as dependencies between fields.

```mermaid
graph LR
    A["Python Code"] --> B["_libRelation"]
    B --> C["Analyze field relationships"]
    C --> D["Identify dependencies"]
    D --> E["Return relationship data"]
    E --> A
```

Sources: [setup.py:171-177](setup.py:171-177)

### xorshift (Cython)

The `xorshift` extension is a Cython implementation of the xorshift random number generator, used for fuzzing and other operations that require fast random number generation.

Sources: [setup.py:179-181](setup.py:179-181)

## Data Structures

The C extensions work with several key data structures:

| Structure | Description | Used In |
|-----------|-------------|---------|
| `t_message` | Represents a protocol message with its content and metadata | All extensions |
| `t_group` | Represents a group of related messages | _libInterface, _libNeedleman |
| `t_groups` | Represents multiple groups of messages | _libInterface |
| `t_score` | Contains different similarity scores | _libNeedleman, _libScoreComputation |
| `t_semanticTag` | Associates semantic information with message parts | All extensions |

Sources: [lib/includes/commonLib.h:45-97](lib/includes/commonLib.h:45-97)

## Integration with Python

### WrapperArgsFactory and WrapperMessage

To facilitate the integration between Python and C code, Netzob uses two wrapper classes:

1. `WrapperArgsFactory`: Prepares arguments for C extensions based on the target function
2. `WrapperMessage`: Wraps message objects for use in C extensions

```mermaid
graph TD
    A["Python Code"] --> B["WrapperArgsFactory"]
    B --> C["Function-specific argument preparation"]
    C --> D["WrapperMessage"]
    D --> E["Prepare data format for C"]
    E --> F["C Extensions"]
    F --> G["Process data"]
    G --> H["Return results to Python"]
```

The `WrapperArgsFactory` determines the appropriate wrapper method based on the target C function, while the `WrapperMessage` handles the conversion of Python message objects to a format usable by the C extensions.

Sources: [src/netzob/Common/C_Extensions/WrapperArgsFactory.py:37-72](src/netzob/Common/C_Extensions/WrapperArgsFactory.py:37-72), [src/netzob/Common/C_Extensions/WrapperMessage.py:38-57](src/netzob/Common/C_Extensions/WrapperMessage.py:38-57)

### Dependency Checking

The `DepCheck` module ensures that the required C extensions are available and compatible with the Python code.

```mermaid
graph TD
    A["DepCheck.checkRequiredDependency()"] --> B["checkCExtensions()"]
    B --> C["Import _libNeedleman"]
    B --> D["Import _libScoreComputation"]
    B --> E["Import _libInterface"]
    
    C --> F["Check BID"]
    D --> F
    E --> F
    
    F --> G["BID matches?"]
    G -->|Yes| H["Return True"]
    G -->|No| I["Return False"]
```

Each C extension is assigned a Binary Identifier (BID) during compilation, which is used to verify compatibility between the Python code and the C extensions.

Sources: [src/netzob/Common/DepCheck.py:42-163](src/netzob/Common/DepCheck.py:42-163)

## Building the C Extensions

The C extensions are built during the Netzob installation process using the `setup.py` script. The build process supports different compilation profiles:

1. **Development Profile**:
   - No optimization (`-O0`)
   - Includes debugging symbols (`-g`)
   - Treats warnings as errors (`-Werror`)

2. **Release Profile**:
   - Enables optimization (`-O2`)
   - Strips debugging symbols

```mermaid
graph TD
    A["setup.py"] --> B["Determine compilation profile"]
    B --> C["Development"]
    B --> D["Release"]
    
    C --> E["-O0 -Werror -g flags"]
    D --> F["-O2 flags"]
    
    E --> G["Define extension modules"]
    F --> G
    
    G --> H["Generate BID"]
    H --> I["Compile extensions"]
    I --> J["Install extensions"]
```

A unique Binary Identifier (BID) is generated during compilation to ensure compatibility between the Python code and the C extensions.

Sources: [setup.py:57-102](setup.py:57-102), [setup.py:133-177](setup.py:133-177)

## Performance Benefits

The C extensions provide significant performance improvements over equivalent Python implementations:

1. **Sequence Alignment**: The Needleman-Wunsch algorithm in C is orders of magnitude faster than Python, especially for large messages with thousands of bytes.

2. **Similarity Computation**: Computing pairwise similarities for hundreds or thousands of messages is optimized in C.

3. **Data Serialization**: Efficient conversion between Python and C data structures minimizes overhead in data processing.

For large protocol traces with thousands of messages, these performance improvements can reduce analysis time from hours to minutes.

## Summary

The C extensions in Netzob provide critical performance optimizations for computationally intensive operations in protocol analysis. By implementing key algorithms in C while maintaining a friendly Python interface, Netzob achieves both performance and usability.

Sources: [setup.py:228-236](setup.py:228-236)

---

# Page: Needleman-Wunsch Algorithm

# Needleman-Wunsch Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/argsFactories/factory.c](lib/argsFactories/factory.c)
- [lib/includes/Interface.h](lib/includes/Interface.h)
- [lib/includes/Needleman.h](lib/includes/Needleman.h)
- [lib/includes/Py_lib/commonPythonLib.h](lib/includes/Py_lib/commonPythonLib.h)
- [lib/includes/Py_lib/libInterface.h](lib/includes/Py_lib/libInterface.h)
- [lib/includes/Py_lib/libNeedleman.h](lib/includes/Py_lib/libNeedleman.h)
- [lib/includes/Py_lib/libScoreComputation.h](lib/includes/Py_lib/libScoreComputation.h)
- [lib/includes/clusterBySnappy.h](lib/includes/clusterBySnappy.h)
- [lib/includes/commonLib.h](lib/includes/commonLib.h)
- [lib/includes/factory.h](lib/includes/factory.h)
- [lib/includes/scoreComputation.h](lib/includes/scoreComputation.h)
- [lib/interface/Interface.c](lib/interface/Interface.c)
- [lib/interface/Py_lib/libInterface.c](lib/interface/Py_lib/libInterface.c)
- [lib/libNeedleman/Needleman.c](lib/libNeedleman/Needleman.c)
- [lib/libNeedleman/Py_lib/libNeedleman.c](lib/libNeedleman/Py_lib/libNeedleman.c)
- [lib/libNeedleman/Py_lib/libScoreComputation.c](lib/libNeedleman/Py_lib/libScoreComputation.c)
- [lib/libNeedleman/scoreComputation.c](lib/libNeedleman/scoreComputation.c)
- [lib/tools/getBID.c](lib/tools/getBID.c)
- [src/netzob/Common/C_Extensions/WrapperArgsFactory.py](src/netzob/Common/C_Extensions/WrapperArgsFactory.py)
- [src/netzob/Common/C_Extensions/WrapperMessage.py](src/netzob/Common/C_Extensions/WrapperMessage.py)
- [src/netzob/Common/C_Extensions/__init__.py](src/netzob/Common/C_Extensions/__init__.py)
- [src/netzob/Common/DepCheck.py](src/netzob/Common/DepCheck.py)

</details>



## Purpose and Scope

This document describes the Needleman-Wunsch algorithm implementation in Netzob, which is used for sequence alignment of protocol messages. The algorithm serves as a critical component in the data alignment system, enabling the identification of common patterns across protocol messages. For information about the overall data alignment system, see [Data Alignment](#3.2).

## Overview

The Needleman-Wunsch algorithm is a dynamic programming algorithm used for optimal global sequence alignment. In Netzob, it's used to align binary protocol messages, identifying common patterns and variable regions across messages. This alignment is fundamental to protocol inference, as it helps determine message formats and field boundaries.

The implementation is primarily written in C for performance reasons, with Python wrappers to interface with the rest of the Netzob codebase.

Sources: [lib/libNeedleman/Needleman.c:1-798](), [lib/includes/Needleman.h:1-75]()

## Algorithm Architecture

```mermaid
graph TD
    subgraph "Python Interface Layer"
        A["WrapperArgsFactory"] --> B["WrapperMessage"]
        C["Python Callback Functions"] --- A
    end
    
    subgraph "C Implementation Layer"
        D["alignMessages()"] --> E["alignTwoMessages()"]
        E --> F["getSimilarityScore()"]
        E --> G["getScoreRatio()"]
        E --> H["getScoreDynSize()"]
        E --> I["computeDistance()"]
    end
    
    subgraph "Score Computation Layer"
        J["computeSimilarityMatrix()"]
    end
    
    A --> D
    A --> J
    B --> D
    B --> J
```

Sources: [lib/libNeedleman/Needleman.c:38-135](), [lib/libNeedleman/Needleman.c:138-695](), [lib/libScoreComputation/scoreComputation.c:41-109](), [src/netzob/Common/C_Extensions/WrapperArgsFactory.py:37-73]()

## Core Algorithm Implementation

The Needleman-Wunsch algorithm implementation in Netzob consists of several key components:

### Message Data Structure

Messages in Netzob are represented using the following C structure:

```c
typedef struct {
  unsigned int len;             // Length of the message
  unsigned char *alignment;     // Message content
  unsigned char *mask;          // Mask indicating dynamic/static parts
  t_semanticTag **semanticTags; // Semantic tags for each byte
  char* uid;                    // Unique identifier
  t_score *score;               // Score information
} t_message;
```

Sources: [lib/includes/commonLib.h:47-65]()

### Alignment Process

```mermaid
flowchart TD
    subgraph "Multi-Message Alignment"
        A["Input Messages"] --> B["alignMessages()"]
        B --> C["First message becomes current"]
        C --> D["Align with next message"]
        D --> E["Result becomes current"]
        E -->|"More messages?"| D
        E -->|"No more messages"| F["Final alignment"]
    end
    
    subgraph "Two-Message Alignment"
        G["Two messages"] --> H["alignTwoMessages()"]
        H --> I["Create scoring matrix"]
        I --> J["Fill matrix using dynamic programming"]
        J --> K["Traceback to find alignment"]
        K --> L["Compute similarity scores"]
        L --> M["Return alignment and regex"]
    end
    
    D --> H
```

Sources: [lib/libNeedleman/Needleman.c:41-135](), [lib/libNeedleman/Needleman.c:138-695]()

### Matrix Computation and Scoring

The algorithm creates a dynamic programming matrix and fills it based on sequence similarity:

1. **Matrix Initialization**: A matrix of size (length1+1)×(length2+1) is created
2. **Scoring Parameters**:
   - Match: +5 points
   - Semantic Match: +30 points (when semantic tags match)
   - Mismatch: -5 points
   - Gap: 0 points

3. **Filling the Matrix**: For performance, the matrix is filled diagonally in blocks (size BLEN=10)

4. **Traceback**: The algorithm traverses the matrix to find the optimal alignment

Sources: [lib/libNeedleman/Needleman.c:144-264](), [lib/includes/commonLib.h:87-92]()

### Similarity Scoring

Three different scores are computed for each alignment:

1. **Score Ratio (s1)**: Percentage of static (matching) content vs. dynamic content
2. **Dynamic Size Score (s2)**: Measure of similarity in the variable regions
3. **Alignment Score (s3)**: Normalized score based on the maximum value in the alignment matrix

The final distance is computed as a weighted Euclidean distance of these scores:

```c
float computeDistance(t_score * score) {
  float result = 0;
  result = sqrt((1.0 * pow(score->s1,2) + 1.0 * pow(score->s2,2) + 1.0 * pow(score->s3,2))/3.0);
  return result;
}
```

Sources: [lib/libNeedleman/Needleman.c:698-729](), [lib/libNeedleman/Needleman.c:730-740](), [lib/libNeedleman/Needleman.c:749-753]()

## Optimization Techniques

### Block-Based Matrix Computation

Instead of computing the matrix row by row or column by column, the implementation uses a diagonal block-based approach for better cache locality and parallel processing potential:

```mermaid
graph TD
    subgraph "Diagonal Block Processing"
        A["Matrix"] --> B["Divide into blocks (BLEN×BLEN)"]
        B --> C["Process diagonals of blocks"]
        C --> D["Process each block in diagonal"]
    end
    
    subgraph "Block Computation"
        E["Block"] --> F["Compute all cells"]
        F --> G["Track maximum score"]
    end
    
    C --> E
```

The diagonal processing pattern improves locality of reference and allows for better memory access patterns.

Sources: [lib/libNeedleman/Needleman.c:191-264]()

### Semantic Tag Matching

The algorithm gives a higher score when semantic tags match between sequences, which helps preserve field boundaries during alignment:

```c
short int getSimilarityScore(t_message * message1, t_message * message2, unsigned int i, unsigned j) {
  short int result = 0;
  char * msg1SemanticTag = "None";
  char * msg2SemanticTag = "None";

  // Retrieve semantic token of messages
  if (message1->semanticTags != NULL && i < message1->len && message1->semanticTags[i] != NULL && message1->semanticTags[i]->name != NULL) {
    msg1SemanticTag = message1->semanticTags[i]->name;
  }
  if (message2->semanticTags != NULL && j < message2->len && message2->semanticTags[j] != NULL && message2->semanticTags[j]->name != NULL) {
    msg2SemanticTag = message2->semanticTags[j]->name;
  }
  
  // Compute if it's semantically close
  if (strcmp(msg1SemanticTag, "None") != 0 && strcmp(msg1SemanticTag, msg2SemanticTag) == 0) {
    result = SEMANTIC_MATCH;
  }
  
  if ((message1->mask[i - 1] == 0) && (message2->mask[j - 1] == 0) && (message1->alignment[i - 1] == message2->alignment[j - 1])) {
    result += MATCH;
  } else {
    result += MISMATCH;
  }
  return result;
}
```

Sources: [lib/libNeedleman/Needleman.c:756-778]()

## Integration with Python

The C implementation is wrapped for use in Python through several wrapper classes and functions:

```mermaid
flowchart TD
    subgraph "Python Layer"
        A["WrapperArgsFactory"] --> B["WrapperMessage"]
        C["Python API"] --> A
    end
    
    subgraph "C Extension Layer"
        D["py_alignMessages()"] --> E["alignMessages()"]
        F["py_alignTwoMessages()"] --> G["alignTwoMessages()"]
        H["py_computeSimilarityMatrix()"] --> I["computeSimilarityMatrix()"]
    end
    
    subgraph "Data Transfer"
        J["parseArgs()"] --> K["parseMessage()"]
        L["serializeMessage()"]
    end
    
    A --> D
    A --> F
    A --> H
    B --> K
    D --> J
    F --> J
    H --> J
    E --> L
    G --> L
```

### Python Wrapper Functions

Key wrapper functions include:

1. **py_alignMessages**: Python wrapper for aligning multiple messages
2. **py_alignTwoMessages**: Python wrapper for aligning two messages
3. **py_computeSimilarityMatrix**: Python wrapper for computing similarity matrices

Sources: [lib/libNeedleman/Py_lib/libNeedleman.c:73-164](), [lib/libNeedleman/Py_lib/libNeedleman.c:170-283](), [lib/libNeedleman/Py_lib/libScoreComputation.c:72-174]()

### Data Serialization

Data is serialized between Python and C using specialized functions:

- **deserializeMessages**: Deserializes serialized message data from Python to C
- **serializeMessage**: Serializes message results from C back to Python
- **parseMessage**: Parses Python message objects to their C representation

Sources: [lib/interface/Interface.c:64-110](), [lib/interface/Interface.c:262-267](), [lib/argsFactories/factory.c:152-201]()

## Usage in Protocol Inference

The Needleman-Wunsch implementation is a key component in Netzob's protocol inference capabilities:

### Message Format Identification

By aligning messages, common patterns and variable fields can be identified:

```
Message 1: 01 02 03 AA BB 04 05
Message 2: 01 02 03 CC DD 04 05
Alignment: 01 02 03 -- -- 04 05
```

This helps identify format elements such as headers, payloads, and checksums.

### Similarity Matrix Generation

The algorithm can generate similarity matrices between all messages in a dataset:

```python
# Example Python usage (pseudocode)
from netzob.all import *
messages = [RawMessage(data=b"\x01\x02\x03\x04"), RawMessage(data=b"\x01\x02\xFF\x04")]
similarity_matrix = ScoreComputation.computeSimilarityMatrix(messages)
```

The resulting matrix can be used for clustering messages into symbols representing different message types.

Sources: [lib/libScoreComputation/scoreComputation.c:41-109]()

## Verification and Dependency

The C extensions, including the Needleman-Wunsch implementation, are verified during Netzob startup to ensure compatibility:

```python
def checkCExtensions():
    # Verify we can load the lib Needleman
    try:
        from netzob import _libNeedleman
    except ImportError as e:
        logging.error("Impossible to import the libNeedleman: %s", e)
        return False
    
    # Get the Binary IDentifier and check compatibility
    try:
        BIDNeedleman = _libNeedleman.getBID()
        if BIDNeedleman != NetzobResources.BID and NetzobResources.BID != "$BID":
            logging.error("Binary Identifier is %s (expected %s).",
                          BIDNeedleman, NetzobResources.BID)
            logging.error(
                "The loaded libNeedleman library is deprecated, please rebuild it."
            )
            return False
    except AttributeError:
        logging.error(
            "The _libNeedleman imported is not the expected one and does not provide all the required methods."
        )
        return False
    
    # Similar checks for other related libraries...
```

Sources: [src/netzob/Common/DepCheck.py:49-77]()

## Conclusion

The Needleman-Wunsch algorithm implementation in Netzob is a critical component for protocol reverse engineering. By efficiently aligning binary protocol messages, it enables the identification of message formats, field boundaries, and similarities between messages. The optimized C implementation with Python bindings provides both performance and ease of use within the Netzob framework.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-actions.yml](.github/workflows/github-actions.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [AUTHORS.txt](AUTHORS.txt)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.rst](NEWS.rst)
- [pyproject.toml](pyproject.toml)
- [resources/quality/git-hooks/pre-commit.py](resources/quality/git-hooks/pre-commit.py)
- [setup.py](setup.py)
- [src/netzob/release.py](src/netzob/release.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to Netzob. It covers the development environment setup, build system, coding standards, testing process, and release management. For information about the core architecture of Netzob, see [Core Architecture](#3).

## Development Environment Setup

To set up a development environment for Netzob, you'll need to install some system dependencies and then configure your Python environment.

### System Dependencies

```bash
sudo apt-get install python3 python3-dev python3-setuptools virtualenv build-essential libpcap-dev libgraph-easy-perl libffi-dev
```

### Python Environment 

```bash
# Clone the repository
git clone https://github.com/netzob/netzob.git
cd netzob

# Create and activate a virtual environment
virtualenv -p python3 venv
source venv/bin/activate

# Install Cython (required before installing Netzob)
pip install Cython==0.29.32

# Install Netzob in development mode
pip install -e .
```

Sources: [.github/workflows/github-actions.yml:21-27](), [setup.py:36-37]()

## Build System Architecture

The Netzob build system is based on setuptools and compiles several C extensions for performance-critical components.

### Build System Overview

```mermaid
flowchart TD
    A["setup.py"] --> B["Python Modules"]
    A --> C["C Extensions"]
    A --> D["Package Metadata"]
    
    C --> C1["_libNeedleman"]
    C --> C2["_libScoreComputation"]
    C --> C3["_libInterface"]
    C --> C4["_libRelation"]
    C --> C5["xorshift.pyx (Cython)"]
    
    D --> D1["release.py"]
    D --> D2["MANIFEST.in"]
    D --> D3["pyproject.toml"]
    
    B --> B1["netzob package"]
    
    E["Compilation Profiles"] --> A
    E --> E1["devel: -O0 -g -Werror"]
    E --> E2["release: -O2"]
```

The build system uses setuptools and Cython to compile Python code and C extensions. The compilation process can be configured with different profiles:

- **devel**: No optimization, includes debugging symbols, treats warnings as errors
- **release**: Optimization level 2, recommended for production

You can set the compilation profile using the `NETZOB_COMPILE_PROFILE` environment variable.

Sources: [setup.py:56-102](), [setup.py:134-181](), [pyproject.toml:1-4]()

### C Extensions

Netzob includes several C extensions for performance-critical components:

| Extension | Purpose | Source Files |
|-----------|---------|--------------|
| _libNeedleman | Implements the Needleman-Wunsch algorithm for sequence alignment | [lib/libNeedleman/Needleman.c]() |
| _libScoreComputation | Computes similarity scores for message alignment | [lib/libNeedleman/scoreComputation.c]() |
| _libInterface | Provides interface between Python and C code | [lib/interface/Interface.c]() |
| _libRelation | Handles relationship identification between message fields | [lib/libRelation/relation.c]() |
| xorshift | Fast random number generation (Cython) | [src/netzob/Fuzzing/Generators/xorshift.pyx]() |

Sources: [setup.py:136-181]()

## Code Organization and Dependencies

### Package Structure

```mermaid
flowchart TD
    A["netzob"] --> B["Protocol Modelization"]
    A --> C["Protocol Inference"]
    A --> D["Traffic Generation"]
    A --> E["Import/Export"]
    A --> F["Fuzzing"]
    
    B --> B1["Symbol"]
    B --> B2["Field"]
    B --> B3["Variable"]
    
    C --> C1["Vocabulary Inference"]
    C --> C2["Grammar Inference"]
    
    D --> D1["Actor"]
    D --> D2["Channel"]
    
    E --> E1["PCAP Importer"]
    E --> E2["Raw Importer"]
    
    F --> F1["Mutators"]
    F --> F2["Generators"]
```

### Dependencies

Netzob relies on several external dependencies for its functionality:

```
getmac==0.8.3        # MAC address operations
bintrees==2.2.0      # Efficient binary tree operations  
bitarray==0.8.1      # Efficient array of booleans
colorama==0.4.6      # Terminal color support
minepy==1.2.6        # Mutual information estimation
pylstar==0.1.2       # L* algorithm implementation
impacket==0.10.0     # Network protocol handling
netaddr==0.8.0       # Network address manipulation
pcapy-ng==1.0.9      # PCAP file processing
pythoncrc==1.21      # CRC computation
numpy==1.24.1        # Numerical computing
sphinx==4.5.0        # Documentation generation
sphinx_book_theme==0.3.3  # Documentation theme
```

Sources: [setup.py:187-202]()

## Contributing Guidelines

### Code Quality Standards

Netzob uses a pre-commit hook to ensure code quality. The hook checks for:

1. PEP8 compliance (except line length)
2. No CRLF line endings (only LF)
3. Proper license headers
4. No merge conflict markers
5. Modern class declarations

To install the pre-commit hook:

```bash
cp resources/quality/git-hooks/pre-commit.py .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Sources: [resources/quality/git-hooks/pre-commit.py:1-274]()

### Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Pre-commit Hook"]
    E --> F["Run Tests"]
    F --> G["Create Pull Request"]
    G --> H["CI Pipeline Runs"]
    H --> I["Review and Address Feedback"]
    I --> J["Changes Merged"]
    
    E -- "Issues Found" --> D
    F -- "Tests Fail" --> D
    H -- "CI Fails" --> D
```

Sources: [resources/quality/git-hooks/pre-commit.py:1-274](), [.gitlab-ci.yml:1-163](), [.github/workflows/github-actions.yml:1-44]()

### Commit Guidelines

When making commits to Netzob:

1. Use clear, descriptive commit messages
2. Ensure all tests pass
3. Include tests for new functionality
4. Update documentation for API changes
5. Keep commits focused on a single change

Sources: [resources/quality/git-hooks/pre-commit.py:71-95]()

## Testing and Continuous Integration

### Running Tests

To run the test suite:

```bash
python setup.py test
```

For coverage reporting:

```bash
coverage run setup.py test
coverage report --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
coverage html --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
```

Sources: [.gitlab-ci.yml:102-105](), [.github/workflows/github-actions.yml:28-31]()

### Continuous Integration

Netzob uses both GitLab CI/CD and GitHub Actions for continuous integration:

```mermaid
flowchart TD
    A["Push / Pull Request"] --> B["CI Pipeline"]
    
    B --> C["Lint"]
    B --> D["Build"]
    B --> E["Test"]
    B --> F["Deploy"]
    
    C --> C1["flake8 linting"]
    
    D --> D1["Build for current host"]
    D --> D2["Build for all platforms"]
    
    E --> E1["Run test suite"]
    E --> E2["Generate coverage report"]
    
    F --> F1["Deploy application"]
    F --> F2["Deploy documentation"]
```

The CI pipeline includes:

1. **Lint Stage**: Code quality checks using flake8
2. **Build Stage**: Compiles Netzob for current and target platforms
3. **Test Stage**: Runs the test suite and generates coverage reports
4. **Deploy Stage**: Deploys the application and documentation (only for master/develop branches)

Sources: [.gitlab-ci.yml:1-163](), [.github/workflows/github-actions.yml:1-44]()

## Release Process

### Version Numbering

Netzob follows a version numbering scheme:

- Format: `MAJOR.MINOR.PATCH[.devN]`
- Example: `2.0.1.dev0` (development version after 2.0.0)
- Each version has a name (e.g., "ClimbingSquirrel")

Development versions have the `.devN` suffix. The version number is updated during the last commit before a tag release.

Sources: [src/netzob/release.py:38-46]()

### Release Steps

1. Update version number in `src/netzob/release.py`
2. Update the changelog in `NEWS.rst`
3. Update `AUTHORS.txt` if needed
4. Create a tag with the version number
5. Build and upload packages to PyPI

Sources: [src/netzob/release.py:38-46](), [NEWS.rst:1-232](), [AUTHORS.txt:1-48]()

## Documentation

Documentation is built using Sphinx:

```bash
sphinx-build -b html doc/documentation/source/ doc/documentation/build/
```

The documentation is automatically built and deployed to GitHub Pages during the CI process.

Sources: [.github/workflows/github-actions.yml:32-43]()

## Project Contributors

The main authors of Netzob are:
- Georges Bossert
- Frédéric Guihéry

Additional contributors are listed in the [AUTHORS.txt]() file.

Sources: [src/netzob/release.py:66-85](), [AUTHORS.txt:1-48]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.txt](AUTHORS.txt)
- [MANIFEST.in](MANIFEST.in)
- [NEWS.rst](NEWS.rst)
- [pyproject.toml](pyproject.toml)
- [resources/quality/git-hooks/pre-commit.py](resources/quality/git-hooks/pre-commit.py)
- [setup.py](setup.py)
- [src/netzob/release.py](src/netzob/release.py)

</details>



This page documents the build system used by Netzob, focusing on how the project is compiled, packaged, and installed. The build system handles C extension compilation, package metadata configuration, and dependency management. For details on testing and CI/CD pipelines, see [Testing and CI/CD](#8.2).

## Overview

Netzob's build system is primarily based on `setuptools` with a custom configuration that manages:

1. C extensions for performance-critical components
2. Compilation profiles with different optimization levels
3. Package metadata and dependencies
4. Cython-compiled modules for efficient implementations

```mermaid
graph TD
    A["setup.py"] --> B["C Extensions"]
    A --> C["Python Modules"]
    A --> D["Package Metadata"]
    
    B --> B1["libNeedleman"]
    B --> B2["libScoreComputation"]
    B --> B3["libInterface"]
    B --> B4["libRelation"]
    B --> B5["xorshift"]
    
    E["Compilation Profile"] --> A
    F["MANIFEST.in"] --> A
    G["pyproject.toml"] --> A
    
    H["src/netzob/release.py"] --> D
    
    I["Pre-commit Hook"] -.-> J["Quality Check"]
    J -.-> A
```

Sources: [setup.py:31-266](), [MANIFEST.in:1-15](), [pyproject.toml:1-4](), [src/netzob/release.py:1-133]()

## Build System Components

### Compilation Profiles

Netzob supports different compilation profiles that affect how C extensions are compiled:

| Profile | Description | Compiler Flags |
|---------|-------------|----------------|
| devel   | Development build with debugging symbols | -O0 -Werror -pedantic-errors -g |
| release | Production build with optimization (default) | -O2 |
| no-verify | Disables source code static analysis | Omits warning flags |

The compilation profile can be specified using the environment variable `NETZOB_COMPILE_PROFILE`.

```python
# Example of setting compilation profile
# export NETZOB_COMPILE_PROFILE="devel"  # For development builds
# export NETZOB_COMPILE_PROFILE="release"  # For optimized builds
```

Sources: [setup.py:57-102]()

### C Extensions

The build system compiles several C extensions that provide optimized implementations of performance-critical components:

```mermaid
graph LR
    A["C Extensions"] --> B["libNeedleman"]
    A --> C["libScoreComputation"]
    A --> D["libInterface"]
    A --> E["libRelation"]
    A --> F["xorshift (Cython)"]
    
    B --> B1["Message Alignment"]
    B --> B2["Sequence Alignment"]
    
    C --> C1["Similarity Matrix"]
    
    D --> D1["Message Serialization"]
    D --> D2["Message Deserialization"]
    
    E --> E1["Field Relation Finding"]
    
    F --> F1["Random Number Generation"]
```

Sources: [setup.py:105-181]()

#### C Extension Details

| Extension | Purpose | Key Source Files |
|-----------|---------|------------------|
| libNeedleman | Implements the Needleman-Wunsch algorithm for sequence alignment | lib/libNeedleman/Needleman.c, lib/libNeedleman/scoreComputation.c |
| libScoreComputation | Optimized computation of similarity matrices | lib/libNeedleman/scoreComputation.c |
| libInterface | Serialization/deserialization of messages | lib/interface/Interface.c |
| libRelation | Finding relationships between fields | lib/libRelation/relation.c |
| xorshift | Fast random number generation via Cython | src/netzob/Fuzzing/Generators/xorshift.pyx |

Sources: [setup.py:135-181]()

## Package Configuration

### Dependencies

Netzob's dependencies are defined in the `get_dependencies()` function in setup.py. These include libraries for:

- Network protocols handling (impacket, pcapy-ng)
- Data structures (bintrees, bitarray)
- Scientific computation (numpy)
- Protocol inference algorithms (pylstar)
- Utilities (colorama, netaddr, etc.)

```python
# Key dependencies
getmac==0.8.3
bintrees==2.2.0
bitarray==0.8.1
colorama==0.4.6
minepy==1.2.6
pylstar==0.1.2
impacket==0.10.0
netaddr==0.8.0
pcapy-ng==1.0.9
pythoncrc==1.21
numpy==1.24.1
sphinx==4.5.0
sphinx_book_theme==0.3.3
```

Sources: [setup.py:187-204]()

### Package Metadata

Package metadata is defined in `src/netzob/release.py` and used by setup.py:

- Package name and version
- Author information
- Description and keywords
- License information
- Platform compatibility

The version numbering follows the format `MAJOR.MINOR.PATCH[.dev0]`, where `.dev0` indicates a development version.

Sources: [src/netzob/release.py:1-133](), [setup.py:228-265]()

## Build Process

### Building Netzob

The build process follows these general steps:

1. Configuration of C extensions with appropriate compile flags
2. Compilation of C extensions
3. Compilation of Cython modules
4. Generation of package metadata
5. Creation of distribution packages

To build Netzob:

```bash
# Development install
pip install -e .

# Build distribution packages
python setup.py sdist bdist_wheel
```

Sources: [setup.py:228-265]()

### MANIFEST.in Configuration

The `MANIFEST.in` file controls which files are included in the source distribution:

- Documentation files (AUTHORS.txt, COPYING.txt, README.rst, etc.)
- Resource files (recursive-include resources *)
- Library files (recursive-include lib *)
- Cython files (global-include *.pyx)

It also excludes temporary files, compiled Python files, logs, and other unnecessary artifacts.

Sources: [MANIFEST.in:1-15]()

### PEP 517/518 Support

Netzob uses `pyproject.toml` to declare its build system requirements according to PEP 517/518:

```toml
[build-system]
requires = ["setuptools>=42", "wheel", "Cython==0.29.32"]
build-backend = 'setuptools.build_meta'
```

This ensures that the correct versions of setuptools, wheel, and Cython are available during the build process.

Sources: [pyproject.toml:1-4]()

## Development Tools

### Pre-commit Hook

Netzob includes a pre-commit hook script that performs quality checks before allowing commits:

```mermaid
graph TD
    A["pre-commit.py"] --> B["File Analysis"]
    B --> C["PEP8 Check"]
    B --> D["CRLF Check"]
    B --> E["Conflict Check"]
    B --> F["Header Check"]
    B --> G["Class Declaration Check"]
    
    C --> H["Results Verification"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H -->|Success| I["Commit Allowed"]
    H -->|Failure| J["Commit Rejected"]
```

The pre-commit hook checks:
- PEP8 compliance for Python files
- Line endings (no CRLF)
- Proper license headers
- Absence of conflict markers
- Class declaration format

Sources: [resources/quality/git-hooks/pre-commit.py:1-274]()

## Unique IDs in Compiled Extensions

The build system generates a random Binary Identifier (BID) for each build using UUID:

```python
# Generate the random binary identifier BID
macros = [('BID', '"{0}"'.format(str(uuid.uuid4())))]
```

This identifier is embedded in the compiled extensions and can be used to uniquely identify a specific build of Netzob.

Sources: [setup.py:132-133]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/github-actions.yml](.github/workflows/github-actions.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [src/netzob/Inference/Grammar/GenericMAT.py](src/netzob/Inference/Grammar/GenericMAT.py)
- [src/netzob/Inference/Vocabulary/EntropyMeasurement.py](src/netzob/Inference/Vocabulary/EntropyMeasurement.py)
- [src/netzob/Inference/Vocabulary/Search/all.py](src/netzob/Inference/Vocabulary/Search/all.py)
- [src/netzob/Inference/Vocabulary/all.py](src/netzob/Inference/Vocabulary/all.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py)
- [test/src/test_netzob/suite_DocTests.py](test/src/test_netzob/suite_DocTests.py)

</details>



This document describes the testing framework and continuous integration/continuous deployment (CI/CD) systems used in the Netzob project. It covers how tests are organized, how to run them locally, and how the automated CI/CD pipelines work to ensure code quality and reliable deployments.

## Testing Framework

Netzob employs extensive testing to ensure the functionality of its various components. The primary testing approach is through doctests embedded in module docstrings.

### DocTests Organization

Doctests in Netzob serve both as documentation and functional tests. They demonstrate how to use functions and classes while validating their behavior. The tests are organized in a comprehensive suite that covers most of the codebase.

```mermaid
graph TD
    A["Test Suite"] --> B["Common Types"]
    A --> C["Vocabulary Modules"]
    A --> D["Grammar Modules"]
    A --> E["Fuzzing Modules"]
    A --> F["Protocol Simulation"]
    A --> G["Import/Export Modules"]
    
    B --> B1["AbstractType"]
    B --> B2["String"]
    B --> B3["Integer"]
    B --> B4["BitArray"]
    B --> B5["Raw"]
    B --> B6["HexaString"]
    B --> B7["IPv4"]
    B --> B8["Timestamp"]
    
    C --> C1["Protocol"]
    C --> C2["Field"]
    C --> C3["Symbol"]
    C --> C4["DataAlignment"]
    C --> C5["Format"]
    
    D --> D1["State"]
    D --> D2["Transition"]
    D --> D3["Automata"]
    
    E --> E1["Preset"]
    E --> E2["Mutator"]
    E --> E3["Generator"]
    
    F --> F1["Actor"]
    F --> F2["Channel Types"]
    
    G --> G1["PCAPImporter"]
    G --> G2["FileImporter"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:109-279]()

The `getSuite()` function collects all tests from the specified modules and creates a test suite that can be executed by the standard Python testing frameworks.

### Test Suite Configuration

The core test modules and classes that are tested include:

| Category | Key Components |
|----------|----------------|
| Types | AbstractType, String, Integer, BitArray, Raw, HexaString, IPv4, Timestamp |
| Vocabulary | Protocol, Field, Symbol, DataAlignment, Format, Session |
| Grammar | State, Transition, Automata |
| Fuzzing | Preset, Mutator, Generator |
| Simulation | Actor, TCPServer, TCPClient, UDPServer, UDPClient, SSLClient |
| Import/Export | PCAPImporter, FileImporter |

Sources: [test/src/test_netzob/suite_DocTests.py:109-279]()

### Running Tests Locally

To execute the test suite locally, you can use the standard Python `setup.py` command:

```
python setup.py test
```

This command will execute all doctests in the codebase, providing feedback on any failures.

## Continuous Integration

Netzob employs multiple CI systems to ensure code quality and functionality across different environments:

### GitLab CI/CD Pipeline

The GitLab CI/CD pipeline consists of several stages for thorough code validation and deployment.

```mermaid
flowchart TD
    A["GitLab CI Pipeline"] --> B["Lint Stage"]
    A --> C["Build Stage"]
    A --> D["Test Stage"]
    A --> E["Deploy Stage"]
    
    B --> B1["flake8 Job"]
    
    C --> C1["build:host Job"]
    C --> C2["build:full Job\n(only master and develop)"]
    
    D --> D1["test:host Job"]
    
    E --> E1["deploy Job\n(only master and develop)"]
    E --> E2["deploy-htmlcov Job\n(only master and develop)"]
    
    C1 --> D1
    D1 --> E2
    C1 --> E1
```

Sources: [.gitlab-ci.yml:1-163]()

#### Lint Stage

The linting stage runs the `flake8` static code analyzer to check for code style and potential programming errors.

```yaml
flake8:
  image: hoto/flake8
  stage: lint
  allow_failure: true
  script:
    - flake8 --ignore=E3,E5,W2,W3 netzob/src/netzob/
```

Sources: [.gitlab-ci.yml:49-56]()

#### Build Stage

The build stage has two jobs:

1. `build:host`: Builds the package on the GitLab runner's host machine
2. `build:full`: Builds the package in an Ubuntu 16.04 Docker container (only for master and develop branches)

Sources: [.gitlab-ci.yml:58-94]()

#### Test Stage

The test stage runs the tests and generates coverage reports:

```yaml
test:host:
  stage: test
  script:
    - sudo apt-get install --no-install-recommends -y libgraph-easy-perl
    - *use_virtualenv_definition
    - 'sudo setcap cap_net_raw=ep $(readlink -f $(type -p python3))'
    - find build -name '*.so' | while read f; do d=$(echo "$f" | cut -d/ -f3-); cp -v "$f" "src/$d"; done
    - coverage3 run setup.py test
    - coverage3 report --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
    - coverage3 html --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
```

Sources: [.gitlab-ci.yml:96-111]()

#### Deploy Stage

The deploy stage installs the package and deploys the coverage reports:

1. `deploy`: Installs the package on the host machine
2. `deploy-htmlcov`: Deploys the coverage reports to a web server

Sources: [.gitlab-ci.yml:134-162]()

### GitHub Actions Workflow

Netzob also utilizes GitHub Actions for CI, primarily focused on pull requests.

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["Set up Python\n(3.8 and 3.10)"]
    B --> C["Install Netzob"]
    C --> D["Run Tests"]
    D --> E["Generate Documentation"]
    E --> F["Deploy to GitHub Pages"]
```

Sources: [.github/workflows/github-actions.yml:1-44]()

The GitHub Actions workflow:
1. Sets up Python environments (testing with both 3.8 and 3.10)
2. Installs Netzob and its dependencies
3. Runs the test suite
4. Generates documentation using Sphinx
5. Deploys the documentation to GitHub Pages

Sources: [.github/workflows/github-actions.yml:13-43]()

## Code Coverage

Code coverage is an important metric used in the Netzob project to ensure adequate test coverage. The GitLab CI/CD pipeline generates coverage reports using the `coverage3` tool:

```yaml
coverage3 run setup.py test
coverage3 report --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
coverage3 html --include=src/netzob/* --omit='src/netzob/Inference/*,src/netzob/Import/*'
```

Sources: [.gitlab-ci.yml:104-106]()

The coverage reports are then deployed to a web server for easy access:

```yaml
deploy-htmlcov:
  stage: deploy
  only:
    - master
    - develop
  script:
    - sudo rm -rf /var/www/html/netzob-coverage
    - sudo install -d /var/www/html/netzob-coverage
    - sudo cp -r htmlcov/* /var/www/html/netzob-coverage/
```

Sources: [.gitlab-ci.yml:150-162]()

## Test Implementation Structure

The testing implementation in Netzob is primarily based on Python's built-in `doctest` module, which extracts and runs tests from docstrings.

```mermaid
graph TD
    A["suite_DocTests.py"] --> B["getSuite() function"]
    B --> C["Module List"]
    C --> D["DocTest Suite"]
    C --> E["Unit Test Suite"]
    
    B --> F["setUp_doctest function"]
    F --> G["Apply Configuration"]
    
    D --> H["Run DocTests"]
    E --> I["Run Unit Tests"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:108-290]()

The `getSuite()` function:
1. Defines a list of modules to test
2. Creates a function to set up the test environment
3. Creates a test suite
4. Adds both doctests and unit tests for each module to the suite
5. Returns the complete suite for execution

Sources: [test/src/test_netzob/suite_DocTests.py:108-290]()

## Adding New Tests

New functionality in Netzob should be accompanied by appropriate tests. The preferred method is to include doctests in the docstrings of functions and classes. These tests serve both as documentation and validation of functionality.

Example doctest from the `EntropyMeasurement` class:

```python
>>> import binascii
>>> from netzob.all import *
>>> fake_random_values = [b"00000906", b"00110906", b"00560902", b"00ff0901"]
>>> messages = [RawMessage(binascii.unhexlify(val)) for val in fake_random_values]
>>> [byte_entropy for byte_entropy in EntropyMeasurement.measure_entropy(messages)]
[0.0, 2.0, 0.0, 1.5]
```

Sources: [src/netzob/Inference/Vocabulary/EntropyMeasurement.py:50-55]()

### Testing Guidelines

When adding new tests to Netzob, consider the following guidelines:

1. Include doctests in class and function docstrings to demonstrate usage and validate behavior
2. Test both normal and edge cases
3. Ensure tests are deterministic and don't depend on environment-specific factors
4. For complex functionality that can't be easily tested with doctests, consider adding separate test modules
5. To include new modules in the test suite, add them to the module list in `getSuite()`

## CI/CD Configuration

### GitLab CI/CD

The GitLab CI/CD configuration defines reusable templates for common operations:

| Template | Purpose |
|----------|---------|
| fetch_deps_definition | Sets up SSH and installs basic Python dependencies |
| setup_virtualenv_definition | Creates a Python virtual environment |
| use_virtualenv_definition | Activates the virtual environment |
| apt_sys_deps_definition | Installs system dependencies in Docker |
| apt_sys_deps_definition_nodocker | Installs system dependencies on a host |
| python_script_definition | Installs Netzob and builds packages |

Sources: [.gitlab-ci.yml:11-44]()

### GitHub Actions

The GitHub Actions configuration uses standard GitHub-provided actions:

- `actions/checkout@v3` - Checks out the repository
- `actions/setup-python@v4` - Sets up Python environments
- `peaceiris/actions-gh-pages@v3` - Deploys to GitHub Pages

Sources: [.github/workflows/github-actions.yml:14-43]()

## Debugging Failed Tests

When tests fail in the CI pipeline, you can:

1. Check the CI job logs for detailed error information
2. Run the tests locally to reproduce the issue
3. Review the coverage reports to understand which parts of the code are being tested
4. For GitHub Actions failures, check the workflow run details on the GitHub repository

## Summary

The Netzob project employs a comprehensive testing and CI/CD infrastructure to ensure code quality and reliability:

1. DocTests for functional testing of individual components
2. GitLab CI/CD for linting, building, testing, and deployment
3. GitHub Actions for additional CI, particularly for pull requests
4. Coverage reporting to assess test coverage and identify untested code paths

This infrastructure helps maintain the quality of the codebase as it evolves and ensures that changes don't break existing functionality.