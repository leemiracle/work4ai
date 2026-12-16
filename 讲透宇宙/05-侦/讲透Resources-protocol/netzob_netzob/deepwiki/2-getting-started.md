<!-- source: DeepWiki mcp.deepwiki.com · repo netzob/netzob · page 2 Getting Started · fetched 2026-11-16 -->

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

