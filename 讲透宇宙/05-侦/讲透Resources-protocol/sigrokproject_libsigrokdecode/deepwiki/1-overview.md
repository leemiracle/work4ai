<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/libsigrokdecode · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [README](README)
- [configure.ac](configure.ac)
- [decoder.c](decoder.c)
- [exception.c](exception.c)
- [libsigrokdecode.pc.in](libsigrokdecode.pc.in)
- [log.c](log.c)
- [module_sigrokdecode.c](module_sigrokdecode.c)
- [srd.c](srd.c)
- [util.c](util.c)
- [version.c](version.c)
- [version.h.in](version.h.in)

</details>



Libsigrokdecode is a shared library that provides the protocol decoding infrastructure for the sigrok project. It serves as a bridge between frontend applications and Python-based protocol decoders (PDs), enabling the analysis of digital logic signals captured by various hardware devices.

This document introduces the libsigrokdecode architecture, its core components, and how they interact to decode digital protocols. For information about specific protocol decoders, see [Protocol Decoders](#3). For details on the Python integration, see [Python Integration](#2.4).

## Architecture Overview

Libsigrokdecode consists of four primary subsystems:

1. **Core Library Framework**: Provides initialization, decoder management, and session handling
2. **Python Integration**: Embeds a Python interpreter to execute protocol decoders
3. **Protocol Decoder System**: Defines the structure and lifecycle of protocol decoders
4. **Data Flow System**: Manages how captured data moves through the decoding pipeline

```mermaid
graph TD
    Frontend["Frontend Application"] --> |"Uses"| SRD["libsigrokdecode API"]
    
    subgraph "Core Library Components"
        SRD --> Init["Library Initialization\n(srd_init)"]
        SRD --> DecoderMgmt["Decoder Management\n(srd_decoder_*)"]
        SRD --> SessionMgmt["Session Management\n(srd_session_*)"]
    end
    
    subgraph "Python Integration"
        DecoderMgmt --- PyBridge["Python Bridge"]
        PyBridge --- PyInterp["Embedded Python\nInterpreter"]
    end
    
    subgraph "Protocol Decoders"
        PyInterp --- BaseDecoder["Decoder Base Class"]
        BaseDecoder --- PDInstances["Protocol Decoder\nInstances"]
    end
    
    SessionMgmt --- DataFlow["Data Flow\nProcessing"]
    DataFlow --- PDInstances
    
    PDInstances --> Output["Decoded Output\n(Annotations, Binary, etc.)"]
    Output --> Frontend["Frontend Application"]
```

Sources: [srd.c:18-96], [decoder.c:20-38], [Makefile.am:36-48]

## Library Initialization and Configuration

The library must be initialized before use with `srd_init()`, which:

1. Initializes the embedded Python interpreter
2. Sets up protocol decoder search paths
3. Prepares the decoder infrastructure

When no longer needed, `srd_exit()` shuts down the library and frees resources.

```mermaid
sequenceDiagram
    participant App as Frontend Application
    participant SRD as libsigrokdecode
    participant PySys as Python System
    
    App->>SRD: srd_init()
    SRD->>SRD: print_versions()
    SRD->>PySys: PyImport_AppendInittab("sigrokdecode")
    SRD->>PySys: Py_InitializeEx(0)
    SRD->>SRD: Add decoder search paths
    SRD->>PySys: Setup Python environment
    SRD-->>App: SRD_OK
    
    Note over App,PySys: Library Usage
    
    App->>SRD: srd_exit()
    SRD->>SRD: Free sessions
    SRD->>SRD: Unload decoders
    SRD->>PySys: Py_Finalize()
    SRD-->>App: SRD_OK
```

Sources: [srd.c:219-371], [configure.ac:98-109]

## Protocol Decoder Management

Protocol decoders are Python modules that implement signal decoding logic. Libsigrokdecode manages these decoders with functions to load, list, and unload them:

- `srd_decoder_load()`: Loads a specific decoder
- `srd_decoder_load_all()`: Loads all available decoders
- `srd_decoder_list()`: Lists all loaded decoders
- `srd_decoder_unload()`: Unloads a specific decoder
- `srd_decoder_unload_all()`: Unloads all decoders

When a decoder is loaded, all its metadata (ID, name, description, channels, options, etc.) is extracted and stored in a C structure for easy access.

```mermaid
graph LR
    subgraph "Decoder Management"
        Load["srd_decoder_load()"] --> |"Import Python module"| PyMod["Python Decoder Module"]
        PyMod --> |"Extract metadata"| DecStruct["struct srd_decoder"]
        Load --> |"Add to"| DecList["Decoder List"]
        
        List["srd_decoder_list()"] --> DecList
        
        Unload["srd_decoder_unload()"] --> |"Remove from"| DecList
        Unload --> |"Free resources"| PyMod
    end
```

Sources: [decoder.c:58-1312], [srd.c:353-368]

## Session Management

Sessions encapsulate the decoding process, allowing multiple independent decoding operations to run simultaneously. Key functions include:

- `srd_session_new()`: Creates a new decoding session
- `srd_session_start()`: Starts the decoding process
- `srd_session_send()`: Sends data to be decoded
- `srd_session_destroy()`: Cleans up session resources

Each session can contain multiple decoder instances, potentially arranged in a stacked configuration where one decoder's output feeds another's input.

Sources: [Makefile.am:38], [srd.c:32-33], [decoder.c:48-50]

## Python Integration

Libsigrokdecode embeds a Python interpreter to execute the protocol decoders. It creates a Python module called "sigrokdecode" that provides the base `Decoder` class and constants for all protocol decoders.

The integration includes:
- Python environment initialization
- Type conversion between C and Python
- Exception handling
- Data passing between C and Python code

```mermaid
graph TD
    subgraph "C Library"
        CSide["libsigrokdecode Core"] --> |"Calls"| PyC["Python/C API"]
        PyC --> |"Initialize"| PyInterp["Python Interpreter"]
        PyC --> |"Load"| SRDMod["sigrokdecode Module"]
    end
    
    subgraph "Python Environment"
        PyInterp --> PySys["Python System"]
        SRDMod --> BaseDecoder["srd.Decoder Base Class"]
        BaseDecoder --> |"Inherited by"| PDImplementations["Protocol Decoder Implementations"]
    end
    
    CSide --> |"Type conversion"| DataConv["Data Conversion"]
    DataConv --> PyData["Python Data"]
    DataConv --> CData["C Data"]
```

Sources: [module_sigrokdecode.c:20-88], [util.c:20-518], [exception.c:20-172]

## Data Flow

Data flows through the system in the following sequence:

1. The frontend application sends captured data to libsigrokdecode
2. The library routes data to the appropriate session and decoder instances
3. Python decoder classes process the data through their `decode()` method
4. Decoders produce output data (annotations, binary data, etc.)
5. Output data is made available to the frontend application

```mermaid
flowchart TD
    Input["Input Data\n(Digital Samples)"] --> |"srd_session_send()"| Session["Session"]
    
    Session --> |"route to"| Instance["Decoder Instance"]
    Instance --> |"create"| Thread["Worker Thread"]
    
    Thread --> |"call"| PyDecode["Python decode() Method"]
    PyDecode --> |"Process"| Data["Data Processing"]
    
    Data --> |"generate"| Output["Output Data"]
    Output --> |"Decoder.put()"| Callback["Output Callback"]
    
    Callback --> Annotations["Annotations"]
    Callback --> Binary["Binary Data"]
    Callback --> Python["Python Objects"]
    Callback --> Meta["Metadata"]
```

Sources: [Makefile.am:38], [decoder.c:48-50]

## Protocol Decoders

Protocol decoders are Python classes that inherit from the `srd.Decoder` base class. They implement methods to decode specific protocols such as UART, SPI, I2C, and many others.

Key characteristics of protocol decoders:
- They follow a defined lifecycle (reset, start, decode)
- They can be stacked (output of one decoder becomes input for another)
- They produce various types of output (annotations, binary data, etc.)
- They are configurable through options and channels

```mermaid
graph TD
    subgraph "Protocol Decoder Structure"
        Base["srd.Decoder Base Class"] --> |"implements"| Methods["Decoder Methods"]
        Methods --> Reset["reset()"]
        Methods --> Start["start()"]
        Methods --> Decode["decode()"]
        
        Base --> |"defines"| Properties["Decoder Properties"]
        Properties --> ID["id"]
        Properties --> Name["name, longname"]
        Properties --> Desc["desc"]
        Properties --> Channels["channels, optional_channels"]
        Properties --> Options["options"]
        Properties --> Outputs["outputs, annotations, binary"]
    end
    
    subgraph "Decoder Hierarchy"
        Base --> |"inherited by"| LowLevel["Low-level Protocol Decoders"]
        LowLevel --> UART["UART"]
        LowLevel --> SPI["SPI"]
        LowLevel --> I2C["I2C"]
        
        UART --> |"stacked on"| HighLevel["High-level Protocol Decoders"]
        SPI --> |"stacked on"| HighLevel
        I2C --> |"stacked on"| HighLevel
    end
```

Sources: [decoder.c:79-101], [decoder.c:749-768]

## Summary

Libsigrokdecode provides a flexible and powerful architecture for digital protocol decoding. By bridging C applications with Python-based decoders, it enables efficient and extensible signal analysis.

The library's core strengths include:

- Modular design that separates core functionality from protocol-specific logic
- Python-based protocol decoders that are easy to develop and extend
- Support for stacked decoders to handle complex multi-layer protocols
- Versatile output formats for various frontend applications

This overview provides an introduction to the key components and concepts of libsigrokdecode. For more detailed information on specific aspects, refer to the appropriate sections in this wiki.

Sources: [README:9-11], [srd.c:37-76], [configure.ac:22-26]

---

