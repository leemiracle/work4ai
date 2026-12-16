# Page: Overview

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

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [README](README)
- [configure.ac](configure.ac)
- [libsigrokdecode.pc.in](libsigrokdecode.pc.in)
- [srd.c](srd.c)
- [tests/lib.h](tests/lib.h)
- [version.c](version.c)
- [version.h.in](version.h.in)

</details>



This page explains how to build and install libsigrokdecode from source. Libsigrokdecode is a shared library that provides the basic API for running protocol decoders in the sigrok project. For general information about libsigrokdecode, see [Overview](#1).

## System Requirements

Before building libsigrokdecode, ensure your system has the necessary dependencies installed.

### Required Dependencies

The following dependencies are required to build libsigrokdecode:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| gcc/clang | 4.0+ | C compiler |
| make | - | Build automation tool |
| pkg-config | 0.22+ | Package configuration information helper |
| glib | 2.34+ | Core utility library |
| Python | 3.2+ | Interpreter for protocol decoders |

### Optional Dependencies

The following dependencies are optional:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| check | 0.9.4+ | Unit testing framework |
| doxygen | - | Documentation generation |
| graphviz | - | Graph visualization for documentation |

### Build Tools for Git Version

If building from a Git checkout (rather than a release tarball), you'll also need:

| Tool | Minimum Version | Purpose |
|------|-----------------|---------|
| git | - | Version control system |
| autoconf | 2.63+ | Generate configure script |
| automake | 1.11+ | Generate Makefiles |
| libtool | - | Shared library support |

Sources: [README:27-42](), [configure.ac:19-97]()

## Build Process Overview

The build process follows the standard autotools workflow:

```mermaid
flowchart TD
    A["Get Source Code"] --> B["Configure Build (./configure)"]
    B --> C["Compile (make)"]
    C --> D["Run Tests (make check)"]
    D --> E["Install (make install)"]
    
    subgraph "Configuration Phase"
        B --> B1["Check Dependencies"]
        B --> B2["Create config.h"]
        B --> B3["Generate Makefiles"]
    end
    
    subgraph "Build Phase"
        C --> C1["Compile C Sources"]
        C --> C2["Link Library"]
    end
    
    subgraph "Installation Phase"
        E --> E1["Install Library"]
        E --> E2["Install Headers"]
        E --> E3["Install Protocol Decoders"]
        E --> E4["Install pkg-config File"]
    end
```

Sources: [README:44-58](), [Makefile.am:35-55](), [Makefile.am:108-114]()

## Getting the Source Code

You can obtain the libsigrokdecode source code in two ways:

### Release Tarball

Download the latest release tarball from the sigrok website.

### Git Repository

Clone the Git repository:

```
$ git clone git://sigrok.org/libsigrokdecode
$ cd libsigrokdecode
```

Sources: [README:47-50]()

## Building from Source

### From Git Repository

If you're building from a Git checkout, you need to generate the configure script first:

```
$ ./autogen.sh
```

### Configuration

Configure the build with default options:

```
$ ./configure
```

#### Configuration Options

The `configure` script supports several options:

| Option | Description |
|--------|-------------|
| `--prefix=PATH` | Installation prefix (default: `/usr/local`) |
| `--disable-shared` | Build static library instead of shared |
| `--enable-static` | Build static library |
| `--enable-irmp` | Enable IRMP support library (default: yes) |

To see all available options:

```
$ ./configure --help
```

### Compiling

After configuration, build the library:

```
$ make
```

You can specify the number of parallel jobs to speed up the build:

```
$ make -j4
```

### Testing

Run the test suite to verify the build:

```
$ make check
```

Sources: [README:51-58](), [configure.ac:19-97](), [configure.ac:149-154](), [Makefile.am:77-92]()

## Installation

### Standard Installation

Install the library system-wide (may require root privileges):

```
$ make install
```

### Custom Installation Path

To install to a custom location, use the `--prefix` option during configuration:

```
$ ./configure --prefix=/custom/path
$ make
$ make install
```

### Installation Components

The installation process installs the following components:

```mermaid
graph TD
    subgraph "Installation Structure"
        A["PREFIX"] --> B["lib/"]
        A --> C["include/"]
        A --> D["share/"]
        
        B --> B1["libsigrokdecode.so"]
        B --> B2["libirmp.so (if enabled)"]
        B --> B3["pkgconfig/libsigrokdecode.pc"]
        
        C --> C1["libsigrokdecode/"]
        C1 --> C2["libsigrokdecode.h"]
        C1 --> C3["version.h"]
        
        D --> D1["sigrokdecode/"]
        D1 --> D2["decoders/"]
        D2 --> D3["Protocol Decoder 1"]
        D2 --> D4["Protocol Decoder 2"]
        D2 --> D5["..."]
    end
```

The installation includes:
- Library binaries (`.so` files)
- Header files for development
- Protocol decoders
- pkg-config file for building applications

Sources: [Makefile.am:108-114](), [Makefile.am:35-55](), [Makefile.am:72-73]()

## Build System Architecture

Libsigrokdecode uses the GNU Autotools build system (autoconf, automake, and libtool) to provide a portable and configurable build process.

```mermaid
flowchart TB
    subgraph "Build System Files"
        A["configure.ac"] --> B["autogen.sh"]
        C["Makefile.am"] --> B
        B --> D["configure"]
        B --> E["Makefile.in"]
        
        D --> F["config.h"]
        D --> G["Makefile"]
        D --> H["version.h"]
        D --> I["libsigrokdecode.pc"]
    end
    
    subgraph "Source Files"
        J["C Source Files\n(srd.c, session.c, etc.)"]
        K["Header Files\n(libsigrokdecode.h, etc.)"]
    end
    
    subgraph "Build Products"
        L["libsigrokdecode.la\n(Libtool Library)"]
        M["libsigrokdecode.so\n(Shared Library)"]
    end
    
    G --> L
    J --> L
    K --> L
    L --> M
```

### Key Build System Components

- **configure.ac**: Contains autoconf setup, checks for dependencies, and configures build options
- **Makefile.am**: Specifies build targets, sources, and installation rules
- **autogen.sh**: Generates configure script and Makefile.in
- **configure**: Generated script that checks dependencies and creates Makefiles
- **config.h**: Generated header with platform-specific defines
- **version.h**: Generated header with version information

Sources: [configure.ac:19-97](), [Makefile.am:19-114](), [version.h.in:21-70]()

## Library Versioning

Libsigrokdecode uses two different version numbering systems:

1. **Package Version**: The release version number in "major.minor.micro" format (e.g., "0.6.0").
2. **Library Version**: The libtool version number in "current:revision:age" format (e.g., "4:0:0").

```mermaid
graph TD
    A["Version Information"] --> B["Package Version"]
    A --> C["Library Version"]
    
    B --> D["SRD_PACKAGE_VERSION_MAJOR"]
    B --> E["SRD_PACKAGE_VERSION_MINOR"]
    B --> F["SRD_PACKAGE_VERSION_MICRO"]
    
    C --> G["SRD_LIB_VERSION_CURRENT"]
    C --> H["SRD_LIB_VERSION_REVISION"]
    C --> I["SRD_LIB_VERSION_AGE"]
```

The library version follows the libtool versioning scheme:
- **current**: Incremented when the interface changes
- **revision**: Incremented when the implementation changes but interface remains the same
- **age**: Incremented when new interfaces are added, but compatibility is maintained

Sources: [configure.ac:23-73](), [version.c:20-179](), [version.h.in:21-70]()

## Search Path Configuration

Libsigrokdecode searches for protocol decoders in several locations:

```mermaid
flowchart TD
    A["Protocol Decoder Search Paths"] --> B["Environment Variable\nSIGROKDECODE_DIR"]
    A --> C["Environment Variable\nSIGROKDECODE_PATH"]
    A --> D["Path specified in srd_init()"]
    A --> E["XDG user data directory"]
    A --> F["XDG system data directories"]
    A --> G["Hardcoded DECODERS_DIR"]
    
    B --> H["Protocol Decoders"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```

The search order is designed to prefer user-specific locations over system-wide installations, allowing for easier development and testing.

Sources: [srd.c:98-305]()

## Testing the Installation

After installation, you can verify that the library is correctly installed by:

1. Checking that the library is in the library path:
   ```
   $ ldconfig -p | grep sigrokdecode
   ```

2. Checking that the pkg-config file is found:
   ```
   $ pkg-config --modversion libsigrokdecode
   ```

3. Running sigrok applications that use libsigrokdecode, if available.

Sources: [Makefile.am:77-92](), [tests/lib.h:1-32]()

## Troubleshooting

### Missing Dependencies

If the configure script fails with errors about missing dependencies, install the required packages using your system's package manager.

### Python Version Issues

Ensure you have Python 3.2 or later installed. The configure script searches for various Python executables (python3.8, python3.7, etc.). If your Python executable has a different name, you may need to set the PYTHON3 environment variable:

```
$ PYTHON3=/path/to/python3 ./configure
```

### Installation Permission Issues

If installation fails due to permission issues, you can either:
- Run `make install` with sudo: `sudo make install`
- Install to a user-writable location: `./configure --prefix=$HOME/.local`

Sources: [configure.ac:98-116](), [README:44-58]()

---

# Page: Core Library Architecture

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [README](README)
- [configure.ac](configure.ac)
- [decoder.c](decoder.c)
- [exception.c](exception.c)
- [instance.c](instance.c)
- [libsigrokdecode-internal.h](libsigrokdecode-internal.h)
- [libsigrokdecode.h](libsigrokdecode.h)
- [libsigrokdecode.pc.in](libsigrokdecode.pc.in)
- [log.c](log.c)
- [module_sigrokdecode.c](module_sigrokdecode.c)
- [session.c](session.c)
- [srd.c](srd.c)
- [type_decoder.c](type_decoder.c)
- [util.c](util.c)
- [version.c](version.c)
- [version.h.in](version.h.in)

</details>



The Core Library Architecture of libsigrokdecode provides the foundation for protocol decoding in the sigrok project. It handles initialization, Python integration, decoder management, session handling, and the data pipeline between the C core and Python-based protocol decoders.

This page details the internal structure and components of the libsigrokdecode core library itself. For information about protocol decoders, see [Protocol Decoders](#3), and for initialization details, see [Initialization and Configuration](#2.1).

## Architecture Overview

libsigrokdecode consists of a C core library that embeds a Python interpreter to run protocol decoders written in Python. The architecture bridges the gap between captured binary data and human-readable protocol information.

```mermaid
graph TD
    Frontend["Frontend Application"] --> |"Uses API"| Core["Core Library"]
    Core --> |"Manages"| Session["Decoder Sessions"]
    Core --> |"Initializes"| PyInterp["Python Interpreter"]
    Core --> |"Loads"| Decoders["Protocol Decoders"]
    Session --> |"Creates"| Instances["Decoder Instances"]
    Instances --> |"Execute"| PyDecoders["Python Decoder Objects"]
    PyDecoders --> |"Generate"| Output["Decode Output"]
    Output --> |"Delivered via"| Callbacks["Output Callbacks"]
    
    classDef core fill:#f9f,stroke:#333,stroke-width:1px;
    class Core core;
```

Sources: [srd.c:219-321](), [session.c:61-76](), [decoder.c:826-1074](), [instance.c:323-446]()

## Key Components

The core library consists of several key components that work together:

### Library Initialization System

The initialization system sets up the environment required for protocol decoding, including initializing the Python interpreter, registering the sigrokdecode Python module, and setting up decoder search paths.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Core as "libsigrokdecode"
    participant Py as "Python Interpreter"
    participant FS as "File System"
    
    App->>Core: srd_init()
    Core->>Py: PyImport_AppendInittab()
    Core->>Py: Py_InitializeEx()
    Core->>FS: Search for decoders
    Core->>Core: Set up search paths
    Core-->>App: Return SRD_OK
    App->>Core: srd_decoder_load_all()
    Core->>FS: Iterate through paths
    Core->>Core: Load each decoder
    Core-->>App: Return SRD_OK
```

Sources: [srd.c:219-321](), [decoder.c:1276-1287]()

### Decoder Management System

The decoder management system handles loading, unloading, and accessing protocol decoders. Each decoder is represented by a `struct srd_decoder` which contains metadata about the decoder and references to its Python implementation.

```mermaid
classDiagram
    class srd_decoder {
        char* id
        char* name
        char* longname
        char* desc
        char* license
        GSList* inputs
        GSList* outputs
        GSList* tags
        GSList* channels
        GSList* opt_channels
        GSList* annotations
        GSList* annotation_rows
        GSList* binary
        PyObject* py_mod
        PyObject* py_dec
    }
    
    class DecoderManager {
        GSList* pd_list
        srd_decoder_load()
        srd_decoder_unload()
        srd_decoder_list()
        srd_decoder_load_all()
    }
    
    DecoderManager --> "0..*" srd_decoder: manages
```

Sources: [decoder.c:43](), [decoder.c:826-1074](), [decoder.c:1276-1287]()

### Session Management System

Sessions encapsulate a decoding context, with one or more decoder instances and output callbacks. The session system manages the lifecycle of decoding sessions.

```mermaid
classDiagram
    class srd_session {
        int session_id
        GSList* di_list
        GSList* callbacks
    }
    
    class SessionManager {
        GSList* sessions
        srd_session_new()
        srd_session_start()
        srd_session_send()
        srd_session_destroy()
    }
    
    SessionManager --> "0..*" srd_session: manages
    srd_session --> "0..*" srd_decoder_inst: contains
```

Sources: [session.c:43-44](), [session.c:61-76](), [session.c:227-342]()

### Instance Management System

Decoder instances represent a specific configuration of a protocol decoder. Instances can be stacked to form protocol decoder pipelines.

```mermaid
classDiagram
    class srd_decoder_inst {
        struct srd_decoder* decoder
        struct srd_session* sess
        PyObject* py_inst
        char* inst_id
        GSList* pd_output
        int* dec_channelmap
        GSList* next_di
        uint64_t abs_cur_samplenum
    }
    
    class InstanceManager {
        srd_inst_new()
        srd_inst_option_set()
        srd_inst_channel_set_all()
        srd_inst_stack()
        srd_inst_decode()
    }
    
    InstanceManager --> "0..*" srd_decoder_inst: manages
    srd_decoder_inst --> "1" srd_decoder: uses
    srd_decoder_inst --> "0..*" srd_decoder_inst: stacks
```

Sources: [instance.c:323-446](), [instance.c:521-564]()

### Python Integration System

The Python integration system bridges the gap between the C library and Python-based protocol decoders.

```mermaid
classDiagram
    class SigrokdecodeModule {
        PyObject* mod_sigrokdecode
        PyInit_sigrokdecode()
    }
    
    class PythonBridge {
        py_str_as_str()
        py_attr_as_str()
        py_import_by_name()
    }
    
    class DecoderClass {
        Decoder_put()
        Decoder_register()
        Decoder_wait()
    }
    
    SigrokdecodeModule --> DecoderClass: defines
    SigrokdecodeModule --> PythonBridge: uses
```

Sources: [module_sigrokdecode.c:30](), [module_sigrokdecode.c:42-86](), [type_decoder.c:399-562]()

## Data Flow

The core library processes data through a pipeline from raw input to decoded output:

```mermaid
flowchart TD
    subgraph "Frontend"
        Input["Input Data"]
        Results["Decoded Results"]
    end
    
    subgraph "libsigrokdecode Core"
        Session["Session"]
        Instances["Decoder Instances"]
        OutputCB["Output Callbacks"]
    end
    
    subgraph "Python Environment"
        PyDecoder["Python Decoder Objects"]
        DecodeMethods["decode() Methods"]
    end
    
    Input --> |"srd_session_send()"| Session
    Session --> |"srd_inst_decode()"| Instances
    Instances --> |"Execute"| PyDecoder
    PyDecoder --> |"Call"| DecodeMethods
    DecodeMethods --> |"Decoder.put()"| OutputCB
    OutputCB --> Results
```

Sources: [session.c:227-342](), [instance.c:323-446](), [type_decoder.c:399-562]()

## Memory Management

The core library manages memory for decoder instances, Python objects, and decode output:

1. **Library-Managed Objects**: Structures like `srd_decoder`, `srd_session`, and `srd_decoder_inst` are managed by the library.
2. **Python Objects**: Python objects are managed through reference counting, with appropriate `Py_INCREF` and `Py_DECREF` calls.
3. **GIL Management**: The Python Global Interpreter Lock (GIL) is properly acquired and released around Python API calls.

```mermaid
sequenceDiagram
    participant C as "C Code"
    participant GIL as "Python GIL"
    participant Py as "Python Objects"
    
    C->>GIL: PyGILState_Ensure()
    C->>Py: Create/Access Python Objects
    C->>Py: Py_INCREF() / Py_DECREF()
    C->>GIL: PyGILState_Release()
```

Sources: [decoder.c:172-174](), [util.c:41-54](), [type_decoder.c:414-560]()

## Threading Model

libsigrokdecode uses a worker thread for each decoder instance to handle decoding:

```mermaid
flowchart TD
    Main["Main Thread"] --> |"Creates"| Session["Session Thread"]
    Session --> |"Creates"| Worker["Decoder Worker Thread"]
    Worker --> |"Processes"| Data["Sample Data"]
    Worker --> |"Signals"| Main
    Main --> |"Reports"| Results["Decoded Results"]
```

Sources: [instance.c:449-483](), [instance.c:1566-1681]()

## API Boundary

The core library exposes a public API defined in libsigrokdecode.h with functions marked with `SRD_API`:

| Category | Functions |
| --- | --- |
| Initialization | `srd_init()`, `srd_exit()` |
| Decoder Management | `srd_decoder_load()`, `srd_decoder_list()`, `srd_decoder_load_all()` |
| Session Management | `srd_session_new()`, `srd_session_start()`, `srd_session_send()` |
| Instance Management | `srd_inst_new()`, `srd_inst_option_set()`, `srd_inst_stack()` |
| Logging | `srd_log_loglevel_set()`, `srd_log_callback_set()` |

Private API functions used internally are marked with `SRD_PRIV`.

Sources: [libsigrokdecode.h:74-416](), [srd.c:219-425](), [decoder.c:74-1287](), [session.c:61-345]()

## Error Handling

Error handling follows a consistent pattern:

1. Functions return `SRD_OK` on success
2. Negative error codes are returned on failure
3. Python exceptions are caught and translated to C error codes
4. Errors are logged using the logging system

```mermaid
flowchart TD
    Function["API Function"] --> Check["Parameter/State Check"]
    Check --> |"Invalid"| LogError["Log Error"]
    LogError --> ReturnError["Return SRD_ERR_*"]
    Check --> |"Valid"| Operation["Perform Operation"]
    Operation --> |"Error"| HandleError["Handle Error"]
    HandleError --> LogError
    Operation --> |"Success"| ReturnOK["Return SRD_OK"]
```

Sources: [libsigrokdecode.h:66-74](), [exception.c:89-171](), [decoder.c:826-1074]()

## Python/C Type Conversion

The core library includes a comprehensive type conversion system for passing data between C and Python:

| C Type | Python Type | Conversion Functions |
| --- | --- | --- |
| char* | PyObject* (Unicode) | `py_str_as_str()`, `PyUnicode_FromString()` |
| GSList* | PyList* | `py_attr_as_strlist()` |
| GVariant* | PyObject* | `py_obj_to_variant()` |
| struct srd_channel* | PyDict* | `convert_annotation()` |

Sources: [util.c:357-386](), [util.c:115-161](), [util.c:401-466]()

## Conclusion

The core library architecture of libsigrokdecode provides a flexible and efficient framework for protocol decoding, bridging the gap between C and Python. It handles all the complexity of Python integration, memory management, and threading, presenting a clean API to frontend applications while enabling the development of protocol decoders in Python.

---

# Page: Initialization and Configuration

# Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [README](README)
- [configure.ac](configure.ac)
- [libsigrokdecode.pc.in](libsigrokdecode.pc.in)
- [srd.c](srd.c)
- [version.c](version.c)
- [version.h.in](version.h.in)

</details>



This document details the initialization and configuration processes of libsigrokdecode, explaining how the library sets up its environment, prepares the Python interpreter, and configures search paths for protocol decoders. For information about decoder management after initialization, see [Decoder Management](#2.2).

## Overview

The libsigrokdecode library requires proper initialization before any decoding functionality can be used. This initialization process includes setting up the embedded Python interpreter (since protocol decoders are written in Python), configuring search paths for finding protocol decoders, and preparing the internal library state.

```mermaid
flowchart TD
    A["Application"] --> B["srd_init()"]
    
    subgraph "Initialization Process"
        B --> C["Initialize Python Interpreter"]
        C --> D["Configure Search Paths"]
        D --> E["Register Protocol Decoders"]
        E --> F["Prepare Session Handling"]
    end
    
    F --> G["libsigrokdecode Ready"]
    
    G --> H["Application Uses Decoders"]
    H --> I["srd_exit()"]
    I --> J["Resources Released"]
```

Sources: [srd.c:219-322](), [srd.c:344-371]()

## Initialization Function

The primary entry point for initialization is the `srd_init()` function. This function must be called before any other libsigrokdecode functions.

### Function Signature

```c
SRD_API int srd_init(const char *path);
```

The `path` parameter is optional (can be NULL) and specifies an additional directory containing protocol decoders to be added to the Python search path.

### Return Values

- `SRD_OK` upon success
- `SRD_ERR_PYTHON` if Python interpreter errors occur
- `SRD_ERR_DECODERS_DIR` if the decoders directory cannot be accessed
- `SRD_ERR_MALLOC` if memory allocation fails

### Key Initialization Steps

The initialization process follows these steps:

1. Verifies the library is not already initialized
2. Logs version information
3. Registers the "sigrokdecode" module with the Python interpreter
4. Initializes the Python interpreter
5. Sets up search paths for protocol decoders
6. Prepares session handling

Sources: [srd.c:219-322]()

## Python Interpreter Setup

Since protocol decoders are written in Python, libsigrokdecode embeds a Python interpreter.

```mermaid
flowchart TD
    A["srd_init()"] --> B["Register sigrokdecode Module"]
    B --> C["PyImport_AppendInittab()"]
    C --> D["Initialize Python"]
    D --> E["Py_InitializeEx(0)"]
    E --> F["Initialize Threading"]
    F --> G["PyEval_InitThreads()"]
    G --> H["Release GIL"]
    H --> I["PyEval_SaveThread()"]
```

The initialization does the following:

1. Registers the "sigrokdecode" Python module via `PyImport_AppendInittab("sigrokdecode", PyInit_sigrokdecode)`
2. Initializes the Python interpreter with `Py_InitializeEx(0)`
3. Sets up Python threading support
4. Releases the Global Interpreter Lock (GIL) to allow threading

Sources: [srd.c:236-315]()

## Search Path Configuration

Protocol decoders are searched for in multiple locations. The search path configuration is a critical part of the initialization process.

```mermaid
flowchart TD
    A["Search Path Configuration"] --> B{"Path Types"}
    
    B --> C["System Data Directories"]
    B --> D["Hardcoded Decoders Directory"]
    B --> E["User Data Directory"]
    B --> F["User-Specified Path"]
    B --> G["Environment Variables"]
    
    G --> G1["SIGROKDECODE_DIR"]
    G --> G2["SIGROKDECODE_PATH"]
    
    C --> H["Add to Python sys.path"]
    D --> H
    E --> H
    F --> H
    G1 --> H
    G2 --> H
```

### Search Path Order

Paths are searched in the following order (with earlier entries taking precedence):

1. Paths specified in environment variables (`SIGROKDECODE_DIR`, `SIGROKDECODE_PATH`)
2. Path specified by the user via the `srd_init()` parameter
3. User data directory (`$XDG_DATA_HOME/sigrok/decoders` or similar)
4. Hardcoded decoders directory (if defined during build)
5. System data directories (`$XDG_DATA_DIRS/sigrok/decoders` or similar)

This order ensures that user-specified decoders can override system decoders, allowing for customization and development.

Sources: [srd.c:242-303](), [configure.ac:24-30](), [Makefile.am:24-30]()

## Adding Custom Search Paths

Applications can add additional search paths for protocol decoders using the `srd_decoder_searchpath_add()` function. This is useful for applications that have custom decoders in non-standard locations.

```mermaid
flowchart LR
    A["srd_decoder_searchpath_add()"] --> B["Get Python GIL"]
    B --> C["Get sys.path"]
    C --> D["Insert Path at Position 0"]
    D --> E["Release GIL"]
    E --> F["Store Path in searchpaths List"]
```

The function adds a path to both:
- The Python `sys.path` list (at position 0 to take precedence)
- The internal `searchpaths` list used by libsigrokdecode

Sources: [srd.c:390-425]()

## Environment Variables

The following environment variables affect the initialization and configuration of libsigrokdecode:

| Environment Variable | Purpose |
|----------------------|---------|
| `SIGROKDECODE_DIR` | Specifies a directory containing protocol decoders (highest priority) |
| `SIGROKDECODE_PATH` | Specifies multiple directories containing protocol decoders (colon-separated on UNIX, semicolon-separated on Windows) |

Sources: [srd.c:282-303]()

## Build-Time Configuration

Several configuration options are set at build time through the build system:

```mermaid
flowchart TD
    A["Build Configuration"] --> B["Configure Script"]
    B --> C["Determine System Paths"]
    C --> D["Set DECODERS_DIR Macro"]
    D --> E["Generate Makefile"]
    E --> F["Build Library"]
    F --> G["Install Decoders"]
```

The configure script determines:
- The location where decoders will be installed (typically `$prefix/share/sigrok/decoders`)
- Whether to hardcode this path (not done on Windows)
- Python version and path

Sources: [configure.ac:98-115](), [Makefile.am:24-114]()

## Retrieving Search Paths

Applications can retrieve the current list of protocol decoder search paths using the `srd_searchpaths_get()` function. This returns a GSList of strings containing all configured search paths.

```c
SRD_API GSList *srd_searchpaths_get(void);
```

Sources: [srd.c:434-442]()

## Cleanup and Shutdown

When libsigrokdecode is no longer needed, the application must call `srd_exit()` to properly clean up resources.

```mermaid
flowchart TD
    A["srd_exit()"] --> B["Destroy All Sessions"]
    B --> C["Unload All Decoders"]
    C --> D["Free Search Paths"]
    D --> E["Acquire Python GIL"]
    E --> F["Finalize Python Interpreter"]
    F --> G["Reset Library State"]
```

The `srd_exit()` function:
1. Destroys all active sessions
2. Unloads all protocol decoders
3. Frees the search path list
4. Finalizes the Python interpreter
5. Resets internal state

Sources: [srd.c:344-371]()

## Version Information

Applications can retrieve version information about libsigrokdecode using various functions:

| Function | Purpose |
|----------|---------|
| `srd_package_version_string_get()` | Returns the package version (e.g., "0.6.0") |
| `srd_lib_version_string_get()` | Returns the library version (e.g., "4:0:0") |
| `srd_package_version_major_get()` | Returns the major package version |
| `srd_package_version_minor_get()` | Returns the minor package version |
| `srd_package_version_micro_get()` | Returns the micro package version |

Sources: [version.c:58-147]()

## Complete Initialization Example

Here's a typical sequence for initializing and later cleaning up libsigrokdecode:

```c
/* Initialize libsigrokdecode with a custom decoder path */
int ret = srd_init("/path/to/custom/decoders");
if (ret != SRD_OK) {
    /* Handle error */
    return;
}

/* Use libsigrokdecode functionality */
/* ... */

/* Clean up when done */
srd_exit();
```

This example initializes the library with a custom decoder path, uses the library for decoding, and properly cleans up when finished.

Sources: [srd.c:219-371]()

---

# Page: Decoder Management

# Decoder Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder.c](decoder.c)
- [exception.c](exception.c)
- [log.c](log.c)
- [module_sigrokdecode.c](module_sigrokdecode.c)
- [util.c](util.c)

</details>



## Purpose and Overview

This page documents the protocol decoder management system within libsigrokdecode. It covers how protocol decoders (PDs) are loaded, unloaded, and accessed by the library. The decoder management system acts as a bridge between the C library core and the Python-based protocol decoders, providing functions to discover, load, and manage the decoder modules.

For information about using these decoders in a session, see [Session and Instance Handling](#2.3). For details on how protocol decoders themselves are implemented, see [Protocol Decoders](#3).

## Decoder Management Architecture

Protocol decoders in libsigrokdecode are Python modules that implement specific decoding algorithms. The decoder management system maintains a global list of loaded decoders and provides an API to interact with them.

```mermaid
flowchart TD
    subgraph "Decoder Management System"
        Registry["Global Decoder Registry<br>(pd_list)"]
        
        subgraph "Loading Functions" 
            LoadSingle["srd_decoder_load()"]
            LoadAll["srd_decoder_load_all()"]
            LoadPath["srd_decoder_load_all_path()"]
            LoadZip["srd_decoder_load_all_zip_path()"]
        end
        
        subgraph "Unloading Functions"
            UnloadSingle["srd_decoder_unload()"]
            UnloadAll["srd_decoder_unload_all()"]
        end
        
        subgraph "Access Functions"
            GetList["srd_decoder_list()"]
            GetById["srd_decoder_get_by_id()"]
            GetDoc["srd_decoder_doc_get()"]
        end
        
        LoadSingle --> Registry
        LoadAll --> LoadPath
        LoadPath --> LoadSingle
        LoadPath --> LoadZip
        LoadZip --> LoadSingle
        
        Registry --> GetList
        Registry --> GetById
        Registry --> GetDoc
        
        Registry --> UnloadSingle
        UnloadAll --> UnloadSingle
    end
    
    subgraph "Python Integration"
        PyImport["Python Import System"]
        PythonModule["Protocol Decoder Python Module"]
        DecoderClass["Decoder Class"]
    end
    
    subgraph "File System"
        SearchPaths["Search Paths"]
        DecoderDirs["Decoder Directories"]
        ZipArchives["Zip Archives"]
    end
    
    LoadSingle --> PyImport
    PyImport --> PythonModule
    PythonModule --> DecoderClass
    
    SearchPaths --> DecoderDirs
    SearchPaths --> ZipArchives
    DecoderDirs --> LoadPath
    ZipArchives --> LoadZip
```

Sources: [decoder.c:43-44](), [decoder.c:75-78](), [decoder.c:89-101](), [decoder.c:826-1074](), [decoder.c:1276-1287]()

## Protocol Decoder Structure

Each protocol decoder is represented by a `struct srd_decoder` which contains metadata about the decoder, references to Python objects, and information about its inputs, outputs, and configuration options.

```mermaid
classDiagram
    class srd_decoder {
        +char* id
        +char* name
        +char* longname
        +char* desc
        +char* license
        +GSList* inputs
        +GSList* outputs
        +GSList* tags
        +PyObject* py_mod
        +PyObject* py_dec
        +GSList* channels
        +GSList* opt_channels
        +GSList* options
        +GSList* annotations
        +GSList* annotation_rows
        +GSList* binary
        +GSList* logic_output_channels
    }
    
    class srd_channel {
        +char* id
        +char* name
        +char* desc
        +int order
    }
    
    class srd_decoder_option {
        +char* id
        +char* desc
        +GVariant* def
        +GSList* values
    }
    
    class srd_decoder_annotation_row {
        +char* id
        +char* desc
        +GSList* ann_classes
    }
    
    srd_decoder "1" --> "*" srd_channel : contains
    srd_decoder "1" --> "*" srd_decoder_option : contains
    srd_decoder "1" --> "*" srd_decoder_annotation_row : contains
```

Sources: [decoder.c:103-194]()

## Loading Protocol Decoders

Protocol decoders can be loaded individually (by name) or in bulk (all available decoders). The loading process extracts metadata, verifies required methods, and populates the decoder structure.

### Loading Process

```mermaid
sequenceDiagram
    participant App as Application
    participant DM as Decoder Manager
    participant PyInt as Python Interpreter
    participant FS as File System
    
    App->>DM: srd_decoder_load("protocol_name")
    DM->>DM: Check library initialization
    DM->>PyInt: Import Python module
    PyInt->>FS: Search module in paths
    FS-->>PyInt: Return module file
    PyInt-->>DM: Python module object
    
    DM->>PyInt: Get "Decoder" class from module
    PyInt-->>DM: Decoder class object
    
    DM->>PyInt: Verify class is subclass of srd.Decoder
    DM->>PyInt: Verify API version (must be 3)
    DM->>PyInt: Verify required methods (reset, start, decode)
    
    DM->>PyInt: Extract metadata (id, name, longname, etc.)
    DM->>PyInt: Extract channels information
    DM->>PyInt: Extract options and defaults
    DM->>PyInt: Extract annotations, binary classes, etc.
    
    DM->>DM: Verify no duplicate IDs/names
    DM->>DM: Add decoder to pd_list
    DM-->>App: Return SRD_OK
```

Sources: [decoder.c:826-1074](), [util.c:36-55]()

### Key Loading Functions

- `srd_decoder_load(const char *module_name)`: Loads a single decoder by module name
- `srd_decoder_load_all()`: Loads all decoders from configured search paths
- `srd_decoder_load_all_path(char *path)`: Loads all decoders from a specific path
- `srd_decoder_load_all_zip_path(char *zip_path)`: Loads decoders from a ZIP archive

The loading process performs extensive validation to ensure the decoder meets all requirements:

1. Verifies the decoder class is a subclass of `sigrokdecode.Decoder`
2. Checks API version compatibility (only version 3 is supported)
3. Confirms the presence of required methods (`reset()`, `start()`, `decode()`)
4. Extracts metadata and configuration 
5. Validates for duplicate IDs in channels, options, annotations, etc.

Sources: [decoder.c:826-1074](), [decoder.c:1276-1287]()

## Working with Loaded Decoders

Once decoders are loaded, the management system provides functions to access and work with them.

### Accessing Decoders

- `srd_decoder_list()`: Returns a GSList of all loaded decoders
- `srd_decoder_get_by_id(const char *id)`: Returns a specific decoder by ID
- `srd_decoder_doc_get(const struct srd_decoder *dec)`: Returns the docstring of a decoder

```mermaid
flowchart LR
    subgraph "Application"
        App["Frontend Application"]
    end
    
    subgraph "Decoder Management"
        PDList["pd_list (GSList*)"]
        GetList["srd_decoder_list()"]
        GetById["srd_decoder_get_by_id(id)"]
        GetDoc["srd_decoder_doc_get(dec)"]
    end
    
    subgraph "Protocol Decoders"
        PD1["struct srd_decoder (UART)"]
        PD2["struct srd_decoder (I2C)"]
        PD3["struct srd_decoder (SPI)"]
        PDN["..."]
    end
    
    App --> GetList
    App --> GetById
    App --> GetDoc
    
    GetList --> PDList
    GetById --> PDList
    GetDoc --> PD1
    
    PDList --> PD1
    PDList --> PD2
    PDList --> PD3
    PDList --> PDN
```

Sources: [decoder.c:75-78](), [decoder.c:89-101](), [decoder.c:1086-1121]()

## Unloading Protocol Decoders

The decoder management system also provides functions to unload decoders:

- `srd_decoder_unload(struct srd_decoder *dec)`: Unloads a specific decoder
- `srd_decoder_unload_all()`: Unloads all loaded decoders

When unloading a decoder, all instances of the decoder are also freed, and the decoder is removed from the global list.

```mermaid
sequenceDiagram
    participant App as Application
    participant DM as Decoder Manager
    participant SM as Session Manager
    participant PyInt as Python Interpreter
    
    App->>DM: srd_decoder_unload(decoder)
    DM->>DM: Check library initialization
    
    DM->>SM: Free all instances of decoder
    
    DM->>DM: Remove decoder from pd_list
    DM->>DM: decoder_free(decoder)
    
    DM->>PyInt: Acquire Python GIL
    DM->>PyInt: Decrease reference count for Python objects
    DM->>PyInt: Release Python GIL
    
    DM->>DM: Free all GSList resources
    DM->>DM: Free all string resources
    DM->>DM: Free decoder structure
    
    DM-->>App: Return SRD_OK
```

The `decoder_free()` function handles the proper cleanup of all resources associated with a decoder:

1. Python object references are decreased (using Python's reference counting)
2. All GSLists (options, channels, annotations, etc.) are freed
3. All string resources are freed
4. The decoder structure itself is freed

Sources: [decoder.c:1132-1160](), [decoder.c:1303-1310](), [decoder.c:165-194]()

## Protocol Decoder Attributes

Protocol decoders have various attributes that define their capabilities and requirements. These attributes are extracted during the loading process and stored in the `struct srd_decoder`.

| Attribute | Description | Extraction Function |
|-----------|-------------|---------------------|
| id | Unique identifier | `py_attr_as_str()` |
| name | Short display name | `py_attr_as_str()` |
| longname | Longer display name | `py_attr_as_str()` |
| desc | Description of the decoder | `py_attr_as_str()` |
| license | License information | `py_attr_as_str()` |
| inputs | List of input types | `py_attr_as_strlist()` |
| outputs | List of output types | `py_attr_as_strlist()` |
| tags | List of tags for categorization | `py_attr_as_strlist()` |
| channels | Required input channels | `get_channels()` |
| opt_channels | Optional input channels | `get_channels()` |
| options | Configuration options | `get_options()` |
| annotations | Annotation classes | `get_annotations()` |
| annotation_rows | Annotation row groupings | `get_annotation_rows()` |
| binary | Binary output classes | `get_binary_classes()` |
| logic_output_channels | Logic output channels | `get_logic_output_channels()` |

Sources: [decoder.c:197-706](), [util.c:70-164]()

## Exception Handling in Decoder Management

The decoder management system includes robust exception handling to catch and report Python exceptions that may occur during loading or working with decoders.

The `srd_exception_catch()` function captures Python exceptions, formats them with traceback information, and logs them with appropriate error messages. This ensures that Python errors don't crash the application and provides useful debugging information.

Sources: [exception.c:89-172]()

## Integration with Library Initialization

The decoder management system relies on the library being properly initialized before use. The `srd_check_init()` function is used to verify this before performing decoder operations.

```c
static gboolean srd_check_init(void)
{
    if (max_session_id < 0) {
        srd_err("Library is not initialized.");
        return FALSE;
    } else
        return TRUE;
}
```

All decoder management functions check this before proceeding, ensuring the library is in a valid state.

Sources: [decoder.c:57-64]()

---

# Page: Session and Instance Handling

# Session and Instance Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instance.c](instance.c)
- [libsigrokdecode-internal.h](libsigrokdecode-internal.h)
- [libsigrokdecode.h](libsigrokdecode.h)
- [session.c](session.c)
- [type_decoder.c](type_decoder.c)

</details>



## Overview

The libsigrokdecode library implements session and instance handling to manage the lifecycle of protocol decoders and their interaction with sample data. This document describes how decoding sessions are created and managed, how decoder instances operate within sessions, and how data flows through the system.

For information about the core protocol decoders themselves, see [Protocol Decoders](#3). For details on Python integration that enables decoder functionality, see [Python Integration](#2.4).

Sources: [libsigrokdecode.h:31-32](), [session.c:20-40]()

## Session Architecture

A session serves as a container for decoder instances and manages their execution. It acts as a bridge between frontend applications that provide sample data and the decoder instances that process this data.

### Session Structure

```mermaid
graph TD
    subgraph "Session Structure"
        Session["srd_session"] --> SessionID["session_id"]
        Session --> DecoderList["di_list (GSList*)"]
        Session --> CallbackList["callbacks (GSList*)"]
        
        DecoderList --> DecoderInst1["Decoder Instance 1"]
        DecoderList --> DecoderInst2["Decoder Instance 2"]
        DecoderList --> DecoderInstN["Decoder Instance N"]
        
        CallbackList --> Callback1["PD Callback 1"]
        CallbackList --> Callback2["PD Callback 2"]
        CallbackList --> CallbackN["PD Callback N"]
    end
```

Sources: [libsigrokdecode.h:31-81](), [session.c:41-47]()

### Session Lifecycle

```mermaid
flowchart TD
    Create["Create Session\nsrd_session_new()"] --> Configure["Configure Session\nsrd_session_metadata_set()"]
    Configure --> Start["Start Session\nsrd_session_start()"]
    Start --> SendData["Send Data\nsrd_session_send()"]
    SendData --> |"More data"| SendData
    SendData --> |"No more data"| SendEOF["Send EOF\nsrd_session_send_eof()"]
    SendEOF --> |"Optional"| Reset["Terminate & Reset\nsrd_session_terminate_reset()"]
    Reset --> |"Continue using session"| Configure
    SendEOF --> Destroy["Destroy Session\nsrd_session_destroy()"]
    Reset --> Destroy
```

Sources: [session.c:61-375]()

## Decoder Instance Management

Decoder instances represent instantiated protocol decoders that perform the actual decoding of logic samples. Each decoder instance is associated with exactly one session and can be stacked on top of other instances to form processing pipelines.

### Decoder Instance Structure

```mermaid
graph TD
    subgraph "Decoder Instance Structure"
        DI["srd_decoder_inst"] --> Decoder["decoder: struct srd_decoder*"]
        DI --> Session["sess: struct srd_session*"]
        DI --> PyInst["py_inst: Python decoder object"]
        DI --> InstID["inst_id: Instance identifier"]
        DI --> ChannelMap["dec_channelmap: Input channel mapping"]
        DI --> NextDI["next_di: Stacked decoders"]
        DI --> ThreadHandle["thread_handle: Worker thread"]
        DI --> DataMutex["data_mutex: Synchronization"]
        DI --> Conditions["Condition variables"]
    end
```

Sources: [libsigrokdecode.h:250-307](), [instance.c:40-47]()

### Instance Lifecycle

```mermaid
flowchart TD
    Create["Create Instance\nsrd_inst_new()"] --> SetOptions["Set Options\nsrd_inst_option_set()"]
    SetOptions --> SetChannels["Set Channels\nsrd_inst_channel_set_all()"]
    SetChannels --> Stack["Stack Decoders\nsrd_inst_stack()"]
    Stack --> Start["Start Instance\nsrd_inst_start()"]
    Start --> Decode["Decode Data\nsrd_inst_decode()"]
    Decode --> |"More data"| Decode
    Decode --> |"No more data"| TermReset["Terminate & Reset\nsrd_inst_terminate_reset()"]
    TermReset --> |"Reuse instance"| SetOptions
    TermReset --> Free["Free Instance\nsrd_inst_free()"]
```

Sources: [instance.c:335-447](), [instance.c:682-721](), [instance.c:1185-1257]()

## Decoder Stacking

Decoder instances can be stacked to form processing pipelines where the output of one decoder becomes the input of another. This enables hierarchical protocol analysis where higher-level protocols build on lower-level ones.

```mermaid
graph TD
    subgraph "Decoder Stacking"
        Session["srd_session"] --> DI_UART["UART Decoder Instance"]
        
        DI_UART --> |"next_di"| DI_MIDI["MIDI Decoder Instance"]
        DI_UART --> |"next_di"| DI_MODBUS["Modbus Decoder Instance"]
        
        DI_UART -.-> |"SRD_OUTPUT_PYTHON"| DI_MIDI
        DI_UART -.-> |"SRD_OUTPUT_PYTHON"| DI_MODBUS
        
        Session --> |"di_list"| DI_SPI["SPI Decoder Instance"]
        DI_SPI --> |"next_di"| DI_SDCARD["SD Card Decoder Instance"]
    end
```

Sources: [instance.c:521-565]()

## Threading Model and Data Flow

Decoder instances operate within worker threads to process data asynchronously, allowing the frontend to continue operation while decoding happens in the background.

```mermaid
sequenceDiagram
    participant Frontend
    participant Session
    participant Instance
    participant WorkerThread
    participant PyDecoder

    Frontend->>Session: srd_session_send()
    Session->>Instance: srd_inst_decode()
    
    alt First call
        Instance->>WorkerThread: Create worker thread
    end
    
    Instance->>Instance: Lock data_mutex
    Instance->>Instance: Set sample data fields
    Instance->>WorkerThread: Signal got_new_samples_cond
    Instance->>Instance: Unlock data_mutex
    
    WorkerThread->>WorkerThread: Wait for samples
    Note over WorkerThread: g_cond_wait(&got_new_samples_cond)
    
    WorkerThread->>PyDecoder: call decode()
    PyDecoder->>PyDecoder: Process samples
    PyDecoder->>PyDecoder: Decoder.put() output
    
    WorkerThread->>Instance: Set handled_all_samples = TRUE
    WorkerThread->>Instance: Signal handled_all_samples_cond
    
    Instance->>Instance: Wait for handled_all_samples
    Note over Instance: g_cond_wait(&handled_all_samples_cond)
    
    Instance->>Session: Return result
    Session->>Frontend: Return result
```

Sources: [instance.c:1038-1133](), [instance.c:1185-1257](), [type_decoder.c:406-562]()

## Data Processing Mechanism

The core mechanism that handles data processing in libsigrokdecode revolves around the `srd_inst_decode()` function and the worker thread that executes the Python decoder's `decode()` method.

### Worker Thread Creation and Sample Processing

When `srd_inst_decode()` is called for the first time, it creates a worker thread for the decoder instance. This worker thread executes the `di_thread()` function, which calls the Python decoder's `decode()` method. The worker thread continues to run as long as the decoder instance exists.

```mermaid
flowchart TB
    subgraph "Sample Processing Flow"
        Send["srd_session_send()"] --> Decode["srd_inst_decode()"]
        Decode --> CheckThread{"Thread exists?"}
        CheckThread -->|"No"| CreateThread["Create worker thread\ng_thread_new()"]
        CreateThread --> PushData["Push data to thread"]
        CheckThread -->|"Yes"| PushData
        
        PushData --> LockMutex["Lock data_mutex"]
        LockMutex --> SetData["Set sample data\nstart/end sample numbers\nbuffer pointer"]
        SetData --> SignalThread["Signal thread\ng_cond_signal(got_new_samples_cond)"]
        SignalThread --> UnlockMutex["Unlock data_mutex"]
        
        UnlockMutex --> WaitProcessing["Wait for processing\ng_cond_wait(handled_all_samples_cond)"]
        
        subgraph "Worker Thread"
            WaitSamples["Wait for samples\ng_cond_wait(got_new_samples_cond)"] --> FindMatch["find_match()"]
            FindMatch --> UpdateCurSample["Update current sample"]
            UpdateCurSample --> SetHandled["Set handled_all_samples = TRUE"]
            SetHandled --> SignalMain["Signal main thread\ng_cond_signal(handled_all_samples_cond)"]
            SignalMain --> WaitSamples
        end
    end
```

Sources: [instance.c:1185-1257](), [instance.c:1038-1133](), [instance.c:924-1025]()

### Condition Handling

Decoder instances use conditions to wait for specific patterns in the input data. The `process_samples_until_condition_match()` function processes samples until a condition matches or all samples have been processed.

```mermaid
flowchart TB
    subgraph "Condition Matching"
        Process["process_samples_until_condition_match()"] --> FindMatch["find_match()"]
        FindMatch --> CondCheck{"Condition list?"}
        CondCheck -->|"Empty/NULL"| AutoMatch["Automatic match"]
        CondCheck -->|"Has conditions"| ProcessSamples["Process samples"]
        
        ProcessSamples --> CheckSample["Check current sample"]
        CheckSample --> TermCheck["Check conditions"]
        TermCheck --> |"Match found"| SetMatchArray["Update match_array"]
        TermCheck --> |"No match"| NextSample["Next sample"]
        NextSample --> |"More samples"| CheckSample
        NextSample --> |"All samples processed"| Return["Return"]
        
        SetMatchArray --> CheckAllConds{"At least one\ncondition matched?"}
        CheckAllConds -->|"Yes"| ReturnMatch["Return match"]
        CheckAllConds -->|"No"| NextSample
    end
```

Sources: [instance.c:924-1025](), [instance.c:814-889]()

## Key API Functions

| Function | Description |
|----------|-------------|
| `srd_session_new()` | Creates a new decoding session |
| `srd_session_metadata_set()` | Sets metadata like sample rate |
| `srd_session_start()` | Starts all decoders in a session |
| `srd_session_send()` | Sends sample data to decoder instances |
| `srd_session_send_eof()` | Signals end of data stream |
| `srd_session_terminate_reset()` | Terminates and resets decoder instances |
| `srd_session_destroy()` | Destroys a session and all resources |
| `srd_inst_new()` | Creates a new decoder instance |
| `srd_inst_option_set()` | Sets decoder options |
| `srd_inst_channel_set_all()` | Maps decoder channels to input channels |
| `srd_inst_stack()` | Stacks one decoder on another |
| `srd_pd_output_callback_add()` | Registers callback for decoder output |

Sources: [libsigrokdecode.h:350-368](), [libsigrokdecode.h:379-390]()

## Integration with Python Decoders

The actual protocol decoding logic is implemented in Python classes that derive from the `srd.Decoder` base class. The C code in libsigrokdecode manages the lifecycle of these Python objects and handles data transfer between C and Python environments.

```mermaid
graph TD
    subgraph "C/Python Integration"
        Session["C: srd_session"] --> Instance["C: srd_decoder_inst"]
        Instance -->|"py_inst"| PyDecoder["Python: sigrokdecode.Decoder"]
        
        Instance -->|"srd_inst_decode()"| Thread["Worker Thread"]
        Thread -->|"PyObject_CallMethod()"| PyDecode["Python: decode()"]
        
        PyDecode -->|"wait()"| PyWait["Python: Decoder.wait()"]
        PyWait -->|"C implementation"| Wait["C: Decoder_wait()"]
        
        PyDecode -->|"put()"| PyPut["Python: Decoder.put()"]
        PyPut -->|"C implementation"| Put["C: Decoder_put()"]
        
        Put -->|"SRD_OUTPUT_PYTHON"| NextInst["Next stacked instance"]
        Put -->|"Other output types"| Callback["Output callbacks"]
    end
```

Sources: [type_decoder.c:406-562](), [type_decoder.c:982-1135]()

## Conclusion

The session and instance handling system in libsigrokdecode provides a flexible framework for protocol decoding. Sessions manage the overall decoding process, while decoder instances perform the actual decoding in worker threads. Decoder stacking allows for complex protocol analysis, and the integration with Python enables easy development of new protocol decoders.

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder.c](decoder.c)
- [exception.c](exception.c)
- [log.c](log.c)
- [module_sigrokdecode.c](module_sigrokdecode.c)
- [util.c](util.c)

</details>



This page details how libsigrokdecode integrates with the Python interpreter to execute protocol decoders. The integration layer bridges the gap between the C-based core library and the Python-based protocol decoders, allowing seamless data exchange and function calls between the two environments.

For information about protocol decoders themselves, see [Protocol Decoders](#3).

## Overview

The Python integration system in libsigrokdecode creates a bidirectional bridge between the C library and Python-based decoders. It embeds a Python interpreter, loads decoder modules, and manages the data flow between the C and Python environments.

```mermaid
flowchart TD
    subgraph "C Environment"
        Core["libsigrokdecode Core"]
        Init["Python Initialization"]
        API["Python/C API Functions"]
        ExcHandler["Exception Handler"]
        TypeConv["Type Conversion"]
    end
    
    subgraph "Python Environment"
        PyMod["sigrokdecode Python Module"]
        BaseDecoder["srd.Decoder Base Class"]
        DecoderImpl["Protocol Decoder Implementations"]
    end
    
    Core --> Init
    Init --> PyMod
    API <--> PyMod
    API <--> BaseDecoder
    BaseDecoder <-- "inherits from" --> DecoderImpl
    ExcHandler --> Core
    TypeConv <--> API
```

Sources: [module_sigrokdecode.c](), [decoder.c:740-768]()

## Python Interpreter Management

The library embeds a Python interpreter directly into the libsigrokdecode process. This approach allows for high-performance decoding while still providing the flexibility of Python for implementing decoders.

### Initialization

The Python interpreter is initialized during the library startup process. The library:

1. Initializes the Python interpreter
2. Sets up Python search paths for decoder modules
3. Creates the sigrokdecode Python module
4. Registers protocol decoders

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SRD as "libsigrokdecode"
    participant PyInterp as "Python Interpreter"
    participant PyMod as "sigrokdecode Module"
    
    App->>SRD: srd_init()
    SRD->>PyInterp: Py_Initialize()
    SRD->>PyInterp: Setup search paths
    SRD->>PyMod: Create module
    PyMod-->>PyInterp: Register sigrokdecode module
    SRD->>SRD: Scan for decoders
    SRD-->>App: Return status
```

Sources: [decoder.c:40-55](), [module_sigrokdecode.c:42-86]()

### Thread Safety and GIL Management

The Python Global Interpreter Lock (GIL) is carefully managed to ensure thread safety. Functions that interact with the Python interpreter acquire and release the GIL as needed:

```mermaid
flowchart LR
    Enter["C Function Entry"] --> AcquireGIL["PyGILState_Ensure()"]
    AcquireGIL --> PyOperations["Python Operations"]
    PyOperations --> ReleaseGIL["PyGILState_Release()"]
    ReleaseGIL --> Exit["C Function Exit"]
```

Sources: [util.c:36-55](), [decoder.c:165-175]()

## The sigrokdecode Python Module

The library creates a Python module called `sigrokdecode` that serves as the interface between protocol decoders and the C library.

### Module Structure

The module contains:

1. The `Decoder` base class that all protocol decoders must inherit from
2. Constants for output types (e.g., `OUTPUT_ANN`, `OUTPUT_BINARY`)
3. Configuration constants (e.g., `SRD_CONF_SAMPLERATE`)

```mermaid
classDiagram
    class sigrokdecode {
        +Decoder class
        +OUTPUT_ANN: int
        +OUTPUT_PYTHON: int
        +OUTPUT_BINARY: int
        +OUTPUT_LOGIC: int
        +OUTPUT_META: int
        +SRD_CONF_SAMPLERATE: int
    }
    
    class Decoder {
        +api_version: int
        +id: str
        +name: str
        +longname: str
        +desc: str
        +reset() void
        +start() void
        +decode(data) void
    }
    
    sigrokdecode -- Decoder
```

Sources: [module_sigrokdecode.c:34-86]()

## Protocol Decoder Loading

The library implements a system to discover, load, and validate protocol decoders.

### Decoder Discovery

Decoders are discovered by scanning designated search paths. The library supports both direct file system access and ZIP imports.

```mermaid
flowchart TD
    SRDInit["srd_init()"] --> SetupPaths["Setup Search Paths"]
    SetupPaths --> ScanPaths["Scan Paths for Decoders"]
    ScanPaths --> LoadAll["srd_decoder_load_all()"]
    LoadAll --> ForEachPath["For each path"]
    ForEachPath --> TryDir["Try as directory"]
    ForEachPath --> TryZip["Try as ZIP file"]
    TryDir --> LoadDecoders["Load decoder modules"]
    TryZip --> LoadDecoders
```

Sources: [decoder.c:1275-1287](), [decoder.c:1162-1267]()

### Decoder Loading Process

When loading a decoder, the library performs these steps:

1. Import the Python module
2. Verify it has a `Decoder` class that inherits from `sigrokdecode.Decoder`
3. Check the API version compatibility
4. Verify required methods (reset, start, decode) exist
5. Extract metadata (ID, name, description, etc.)
6. Extract optional characteristics (channels, options, annotations, etc.)

```mermaid
flowchart TD
    LoadDecoder["srd_decoder_load(module_name)"] --> Import["Import Python module"]
    Import --> CheckClass["Check for Decoder class"]
    CheckClass --> VerifyInheritance["Verify inheritance from sigrokdecode.Decoder"]
    VerifyInheritance --> CheckAPI["Check API version"]
    CheckAPI --> VerifyMethods["Verify required methods"]
    VerifyMethods --> ExtractMetadata["Extract metadata"]
    ExtractMetadata --> ExtractOptions["Extract options"]
    ExtractOptions --> ExtractChannels["Extract channels"]
    ExtractChannels --> ExtractAnnotations["Extract annotations"]
    ExtractAnnotations --> AddToList["Add to decoder list"]
```

Sources: [decoder.c:826-1074]()

## Data Conversion

A significant aspect of Python integration is converting data between C and Python formats. The library includes numerous utility functions for this purpose.

### C to Python Conversion

Data is converted from C to Python formats when sending configuration or sample data to decoders.

### Python to C Conversion

Python objects are converted to C types when retrieving metadata, annotations, or other outputs from decoders.

| C Function | Purpose |
|------------|---------|
| `py_str_as_str()` | Convert Python string to C string |
| `py_attr_as_str()` | Get Python object attribute as C string |
| `py_dictitem_as_str()` | Get Python dictionary item as C string |
| `py_strseq_to_char()` | Convert Python sequence of strings to C string array |
| `py_obj_to_variant()` | Convert Python object to GVariant |

Sources: [util.c:357-386](), [util.c:70-99](), [util.c:176-202](), [util.c:401-464](), [util.c:475-518]()

## Exception Handling

Python exceptions must be properly caught and converted to C error codes. The library implements a robust exception handling system.

### Exception Catching Mechanism

The `srd_exception_catch()` function:

1. Fetches the current Python exception
2. Formats it into a readable error message
3. Logs it through the libsigrokdecode logging system
4. Clears the Python exception state

```mermaid
flowchart TD
    ExceptionOccurs["Python Exception Occurs"] --> CatchFn["srd_exception_catch()"]
    CatchFn --> FetchExc["Fetch Exception"]
    FetchExc --> FormatMsg["Format Error Message"]
    FormatMsg --> LogMsg["Log via srd_err()"]
    LogMsg --> GetTraceback["Get Python Traceback"]
    GetTraceback --> FormatTrace["Format Traceback"]
    FormatTrace --> LogTrace["Log Traceback"]
    LogTrace --> ClearState["Clear Python Exception State"]
```

Sources: [exception.c:89-172]()

## Data Flow Between C and Python

The data flow between C and Python environments is critical to decoder operation.

```mermaid
sequenceDiagram
    participant App as "Frontend Application"
    participant Lib as "libsigrokdecode"
    participant Dec as "Python Decoder"
    
    App->>Lib: srd_session_send(data)
    Lib->>Lib: Process data
    Lib->>Dec: Execute decode() method
    Dec->>Dec: Process samples
    Dec->>Lib: Call put() with results
    Lib->>Lib: Convert Python objects to C
    Lib->>App: Return results through callbacks
```

Sources: [decoder.c:166-193]()

## Lifecycle of Python Objects

The library carefully manages Python object references to prevent memory leaks. Each Python object that's created or borrowed has its reference count managed through Py_INCREF and Py_DECREF macros.

```mermaid
flowchart LR
    CreateObj["Create Python Object"] --> IncRef["Py_INCREF (if needed)"]
    IncRef --> UseObj["Use Python Object"]
    UseObj --> DecRef["Py_DECREF"]
    DecRef --> CheckZero{"Refcount == 0?"}
    CheckZero -->|Yes| DestroyObj["Destroy Object"]
    CheckZero -->|No| ObjLives["Object Lives On"]
```

Sources: [decoder.c:172-174](), [util.c:49-50]()

## Putting It All Together

The Python integration system in libsigrokdecode enables the seamless operation of Python-based protocol decoders within a C application. This hybrid approach leverages Python's flexibility for implementing decoders while maintaining the performance characteristics of C for core operations.

When a protocol decoder is loaded and executed:

1. The C library embeds a Python interpreter
2. Python decoder modules are discovered and loaded
3. The C library passes sample data to the Python decoder
4. The Python decoder processes the data and returns results
5. The C library converts the results back to C format and passes them to the application

This architecture allows for a clean separation between the core library and protocol-specific decoding logic, making the system both powerful and extensible.

---

# Page: Data Flow and Conversion

# Data Flow and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instance.c](instance.c)
- [libsigrokdecode-internal.h](libsigrokdecode-internal.h)
- [libsigrokdecode.h](libsigrokdecode.h)
- [session.c](session.c)
- [type_decoder.c](type_decoder.c)

</details>



This document details how data flows through the libsigrokdecode system and the conversion mechanisms between C and Python environments. It explains the path sample data takes from frontend applications through the decoding pipeline, and how decoded results are converted and routed back to frontends or other decoders.

For information about the Python integration architecture, see [Python Integration](#2.4). For details on the protocol decoder implementation, see [Protocol Decoders](#3).

## Overview of Data Flow

The libsigrokdecode library processes sample data through a pipeline of decoder instances, converting data between C and Python representations as needed. Data begins as low-level sample buffers and is transformed into higher-level protocol information.

```mermaid
flowchart TD
    subgraph "Frontend"
        FrontendApp["Frontend Application"]
    end

    subgraph "libsigrokdecode"
        Session["srd_session"]
        DecoderInst["srd_decoder_inst"]
        PyInterface["Python Interface"]
        DecoderObj["Python Decoder Object"]
        
        Session -->|"srd_session_send()"| DecoderInst
        DecoderInst -->|"srd_inst_decode()"| PyInterface
        PyInterface -->|"decode() method"| DecoderObj
        DecoderObj -->|"put() method"| PyInterface
        PyInterface -->|"callback"| Session
    end

    subgraph "Output"
        ANN["Annotations"]
        BIN["Binary Data"]
        PY["Python Objects"]
        LOGIC["Logic Data"]
        META["Metadata"]
    end

    FrontendApp -->|"Sample Data"| Session
    PyInterface -->|"convert_*()"| Output
    Session -->|"callbacks"| FrontendApp
```

Sources: [session.c:262-279](), [instance.c:1185-1257](), [type_decoder.c:406-562]()

## Data Types and Structures

The system utilizes various data types to represent different forms of decoder output. Each output type has a specific structure and conversion mechanism.

### Core Data Structures

```mermaid
classDiagram
    class srd_proto_data {
        uint64_t start_sample
        uint64_t end_sample
        struct srd_pd_output* pdo
        void* data
    }
    
    class srd_proto_data_annotation {
        int ann_class
        char** ann_text
    }
    
    class srd_proto_data_binary {
        int bin_class
        uint64_t size
        const uint8_t* data
    }
    
    class srd_proto_data_logic {
        int logic_group
        uint64_t repeat_count
        const uint8_t* data
    }
    
    srd_proto_data --> srd_proto_data_annotation: data pointer
    srd_proto_data --> srd_proto_data_binary: data pointer
    srd_proto_data --> srd_proto_data_logic: data pointer
    srd_proto_data --> "GVariant*": data pointer for metadata
```

Sources: [libsigrokdecode.h:320-339]()

### Output Types

The library supports five distinct output types:

| Output Type | Constant | Description | Structure Used |
|-------------|----------|-------------|----------------|
| Annotations | `SRD_OUTPUT_ANN` | Human-readable text annotations with class information | `srd_proto_data_annotation` |
| Python Objects | `SRD_OUTPUT_PYTHON` | Python objects passed to stacked decoders | Direct Python object reference |
| Binary Data | `SRD_OUTPUT_BINARY` | Raw binary data classified by type | `srd_proto_data_binary` |
| Logic Data | `SRD_OUTPUT_LOGIC` | Logic output signals with repeat count | `srd_proto_data_logic` |
| Metadata | `SRD_OUTPUT_META` | Metadata values like int64 or double | `GVariant*` |

Sources: [libsigrokdecode.h:132-138](), [type_decoder.c:35-46]()

## Input Data Flow

The input data flow begins with the frontend application sending sample data to the library.

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Application"
    participant Session as "srd_session"
    participant DecoderInst as "srd_decoder_inst" 
    participant PyThread as "Decoder Thread"
    
    Frontend->>Session: srd_session_send(inbuf, unitsize)
    Note over Session: Process begins with absolute sample ranges
    Session->>DecoderInst: srd_inst_decode() for each decoder instance
    DecoderInst->>DecoderInst: Set data buffer parameters
    
    alt First call for this decoder instance
        DecoderInst->>PyThread: Create worker thread (g_thread_new)
    end
    
    DecoderInst->>PyThread: Signal new data available
    Note over DecoderInst, PyThread: data_mutex and condition variables synchronize access
    PyThread->>PyThread: find_match() looks for conditions
    PyThread->>DecoderInst: Signal handled_all_samples when done
    DecoderInst->>Session: Return SRD_OK when complete
    Session->>Frontend: Return SRD_OK when all decoders processed data
```

Sources: [session.c:262-279](), [instance.c:1185-1257]()

The input data processing works as follows:

1. The frontend calls `srd_session_send()` with a buffer of sample data, specifying absolute sample ranges.
2. For each decoder instance in the session, `srd_inst_decode()` is called.
3. The decoder instance sets up buffer parameters and signals the worker thread that new data is available.
4. The worker thread processes samples until conditions are matched or all samples are processed.
5. When processing is complete, the thread signals back to the main thread.

## Output Data Flow and Conversion

When a decoder processes data, it produces output that must be converted from Python objects to C structures and routed to appropriate destinations.

```mermaid
flowchart TD
    subgraph "Python Decoder"
        PyDecoder["Decoder.decode()"]
        PyPut["Decoder.put()"]
    end
    
    subgraph "C Type Conversion"
        ConvertAnn["convert_annotation()"]
        ConvertBin["convert_binary()"]
        ConvertLogic["convert_logic()"]
        ConvertMeta["convert_meta()"]
    end
    
    subgraph "Output Routing"
        Callbacks["Callbacks"]
        StackedDecoders["Stacked Decoders"]
    end
    
    PyDecoder -->|"Generate output"| PyPut
    PyPut -->|"SRD_OUTPUT_ANN"| ConvertAnn
    PyPut -->|"SRD_OUTPUT_BINARY"| ConvertBin
    PyPut -->|"SRD_OUTPUT_LOGIC"| ConvertLogic
    PyPut -->|"SRD_OUTPUT_META"| ConvertMeta
    PyPut -->|"SRD_OUTPUT_PYTHON"| StackedDecoders
    
    ConvertAnn --> Callbacks
    ConvertBin --> Callbacks
    ConvertLogic --> Callbacks
    ConvertMeta --> Callbacks
```

Sources: [type_decoder.c:406-562](), [type_decoder.c:56-397]()

### Type Conversion Process

The core of the data conversion process happens in the `Decoder_put()` function and its associated conversion functions:

1. A Python decoder calls `self.put(start_sample, end_sample, output_id, data)`
2. The C implementation of `Decoder_put()` identifies the output type and appropriate handler
3. Based on the output type, it calls the corresponding conversion function:
   - `convert_annotation()` for `SRD_OUTPUT_ANN`
   - `convert_binary()` for `SRD_OUTPUT_BINARY`
   - `convert_logic()` for `SRD_OUTPUT_LOGIC`
   - `convert_meta()` for `SRD_OUTPUT_META`
4. The conversion function transforms the Python data structure into the corresponding C structure
5. The converted data is passed to the registered callback function or to stacked decoders

### Annotation Conversion (SRD_OUTPUT_ANN)

Annotations are converted from Python list objects to `srd_proto_data_annotation` structures:

1. The Python list should have format `[annotation_class, [string, ...]]`
2. The first element (annotation class) is converted to an integer index
3. The second element (list of strings) is converted to a NULL-terminated array of C strings
4. The resulting structure is passed to the annotation callback

Sources: [type_decoder.c:56-125]()

### Binary Data Conversion (SRD_OUTPUT_BINARY)

Binary data is converted from Python lists to `srd_proto_data_binary` structures:

1. The Python list should have format `[binary_class, bytes]`
2. The first element (binary class) is converted to an integer index
3. The second element (bytes) is copied to a newly allocated buffer
4. The resulting structure is passed to the binary callback

Sources: [type_decoder.c:210-291]()

### Logic Data Conversion (SRD_OUTPUT_LOGIC)

Logic data is converted from Python lists to `srd_proto_data_logic` structures:

1. The Python list should have format `[logic_group, bytes]`
2. The first element (logic group) is converted to an integer index
3. The second element (bytes) is copied to a newly allocated buffer
4. The repeat count is calculated from the sample range
5. The resulting structure is passed to the logic callback

Sources: [type_decoder.c:127-208]()

### Metadata Conversion (SRD_OUTPUT_META)

Metadata is converted from Python objects to GVariant values:

1. The Python object type is checked against the registered metadata type
2. For integer types, the value is converted to a GVariant int64
3. For float types, the value is converted to a GVariant double
4. The resulting GVariant is passed to the metadata callback

Sources: [type_decoder.c:352-397]()

## Python Object Handling for Stacked Decoders

When using the `SRD_OUTPUT_PYTHON` output type, Python objects are passed directly to stacked decoders without conversion:

```mermaid
sequenceDiagram
    participant SourceDecoder as "Source Decoder"
    participant DecoderPut as "Decoder_put()"
    participant TargetDecoder as "Target Decoder"
    
    SourceDecoder->>DecoderPut: put(start, end, output_id, py_data)
    DecoderPut->>DecoderPut: Check output_type == SRD_OUTPUT_PYTHON
    DecoderPut->>DecoderPut: Find stacked decoders
    
    loop For each stacked decoder
        DecoderPut->>TargetDecoder: PyObject_CallMethod(py_inst, "decode", start, end, py_data)
        Note over TargetDecoder: Process Python object directly
    end
    
    opt If callback registered for SRD_OUTPUT_PYTHON
        DecoderPut->>DecoderPut: Call callback with Python object
    end
```

Sources: [type_decoder.c:477-501]()

This mechanism allows for efficient data transfer between stacked decoders without the overhead of converting to C structures and back. The Python objects can contain arbitrary data specialized for the protocol being decoded.

## Session Callbacks and Output Delivery

The final step in the data flow is delivering the processed data to registered callbacks:

1. The frontend registers output callbacks using `srd_pd_output_callback_add()`
2. Each callback is associated with a specific output type
3. When a decoder produces output, the appropriate callback is invoked
4. The callback receives a `srd_proto_data` structure containing the converted data

Sources: [session.c:393-433]()

This callback mechanism allows frontends to receive and present the decoded information in whatever format is most appropriate for their interface.

---

# Page: Protocol Decoders

# Protocol Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoder.c](decoder.c)
- [decoders/can/pd.py](decoders/can/pd.py)
- [decoders/i2c/pd.py](decoders/i2c/pd.py)
- [decoders/i2cfilter/pd.py](decoders/i2cfilter/pd.py)
- [decoders/i2s/pd.py](decoders/i2s/pd.py)
- [decoders/jtag/pd.py](decoders/jtag/pd.py)
- [decoders/onewire_link/pd.py](decoders/onewire_link/pd.py)
- [decoders/parallel/pd.py](decoders/parallel/pd.py)
- [decoders/spi/pd.py](decoders/spi/pd.py)
- [decoders/tlc5620/pd.py](decoders/tlc5620/pd.py)
- [decoders/uart/pd.py](decoders/uart/pd.py)
- [decoders/usb_packet/pd.py](decoders/usb_packet/pd.py)
- [decoders/usb_signalling/pd.py](decoders/usb_signalling/pd.py)
- [exception.c](exception.c)
- [log.c](log.c)
- [module_sigrokdecode.c](module_sigrokdecode.c)
- [util.c](util.c)

</details>



This page provides a comprehensive overview of the protocol decoder architecture, implementation, and usage within the libsigrokdecode project. Protocol decoders are the core components that transform raw digital signals into human-readable protocol information.

For information about the core library that manages these decoders, see [Core Library Architecture](#2).

## Protocol Decoder Architecture

Protocol decoders in libsigrokdecode are implemented as Python classes that inherit from the base `srd.Decoder` class. Each decoder is responsible for decoding a specific protocol (e.g., UART, SPI, I²C) from raw digital signals.

```mermaid
classDiagram
    class Decoder {
        +api_version: int
        +id: string
        +name: string
        +longname: string
        +desc: string
        +license: string
        +inputs: list
        +outputs: list
        +tags: list
        +channels: tuple
        +optional_channels: tuple
        +options: tuple
        +annotations: tuple
        +annotation_rows: tuple
        +binary: tuple
        +__init__()
        +reset()
        +start()
        +metadata(key, value)
        +decode()
    }
    
    class UARTDecoder {
        +api_version = 3
        +id = "uart"
        +name = "UART"
        +inputs = ["logic"]
        +outputs = ["uart"]
        +decode()
    }
    
    class SPIDecoder {
        +api_version = 3
        +id = "spi"
        +name = "SPI"
        +inputs = ["logic"]
        +outputs = ["spi"]
        +decode()
    }
    
    class I2CDecoder {
        +api_version = 3
        +id = "i2c"
        +name = "I²C"
        +inputs = ["logic"]
        +outputs = ["i2c"]
        +decode()
    }
    
    Decoder <|-- UARTDecoder
    Decoder <|-- SPIDecoder
    Decoder <|-- I2CDecoder
```

Sources: [decoder.c:94-113](decoder.c:94-113), [decoders/uart/pd.py:94-104](decoders/uart/pd.py:94-104), [decoders/spi/pd.py:76-86](decoders/spi/pd.py:76-86), [decoders/i2c/pd.py:69-75](decoders/i2c/pd.py:69-75)

## Protocol Decoder Lifecycle

Protocol decoders follow a specific lifecycle from instantiation to decoding:

```mermaid
graph TB
    A["Instantiation\n__init__()"] --> B["Reset\nreset()"]
    B --> C["Start\nstart()"]
    C --> D["Metadata\nmetadata()"]
    D --> E["Decoding\ndecode()"]
    E --> F{"Stop?"}
    F -->|"No"| E
    F -->|"Yes"| G["End"]
    
    subgraph "Initialization Phase"
    A
    B
    C
    D
    end
    
    subgraph "Processing Phase"
    E
    F
    end
```

Sources: [decoders/uart/pd.py:203-234](decoders/uart/pd.py:203-234), [decoders/spi/pd.py:128-155](decoders/spi/pd.py:128-155), [decoders/i2c/pd.py:112-135](decoders/i2c/pd.py:112-135)

## Required Attributes and Methods

Every protocol decoder must define certain attributes and methods:

### Required Attributes

| Attribute | Description | Example |
|-----------|-------------|---------|
| `api_version` | API version number | `3` |
| `id` | Unique identifier | `"uart"` |
| `name` | Human-readable name | `"UART"` |
| `longname` | Longer description | `"Universal Asynchronous Receiver/Transmitter"` |
| `desc` | Protocol description | `"Asynchronous, serial bus."` |
| `license` | License information | `"gplv2+"` |
| `inputs` | Input types accepted | `["logic"]` |
| `outputs` | Output types produced | `["uart"]` |
| `channels` | Required input channels | `[{'id': 'clk', 'name': 'CLK', 'desc': 'Clock'}]` |
| `optional_channels` | Optional input channels | `[{'id': 'rx', 'name': 'RX', 'desc': 'UART receive line'}]` |

Sources: [decoders/uart/pd.py:94-132](decoders/uart/pd.py:94-132), [decoders/spi/pd.py:76-126](decoders/spi/pd.py:76-126)

### Required Methods

| Method | Purpose | Description |
|--------|---------|-------------|
| `__init__()` | Constructor | Initializes the decoder |
| `reset()` | Reset state | Resets the decoder's internal state |
| `start()` | Start decoding | Registers outputs and prepares for decoding |
| `metadata()` | Set metadata | Receives metadata like sample rate |
| `decode()` | Main decoder | Core decoding implementation |

Sources: [decoders/uart/pd.py:203-635](decoders/uart/pd.py:203-635), [decoders/spi/pd.py:128-347](decoders/spi/pd.py:128-347)

## Decoder Stacking and Data Flow

A key feature of libsigrokdecode is the ability to stack decoders, where the output of one decoder becomes the input for another:

```mermaid
graph LR
    Logic["Logic Analyzer\nRaw Samples"] --> BaseProtocol["Base Protocol\nDecoders\n(UART/SPI/I2C/etc)"]
    BaseProtocol --> HighLevel["Higher-Level\nProtocol Decoders"]
    HighLevel --> Filter["Protocol Filters\nand Analyzers"]
    
    subgraph "Example Stack"
        direction TB
        Logic1["Logic Input"] --> UART["UART Decoder"]
        UART --> MIDI["MIDI Decoder"]
        
        Logic2["Logic Input"] --> SPI["SPI Decoder"]
        SPI --> SDCard["SD Card Decoder"]
        
        Logic3["Logic Input"] --> I2C["I2C Decoder"]
        I2C --> EEPROM["EEPROM Decoder"]
        I2C --> I2CFilter["I2C Filter"]
    end
```

Sources: [decoders/i2cfilter/pd.py:29-106](decoders/i2cfilter/pd.py:29-106), [decoder.c:1143-1159](decoder.c:1143-1159)

## Protocol Decoder Output Types

Protocol decoders can produce several types of output:

1. **Annotations**: Human-readable textual information
2. **Python Objects**: Structured data for other decoders
3. **Binary Data**: Raw binary output for saving or further processing
4. **Logic Signals**: Reconstructed logic signals

```mermaid
graph TD
    Decoder["Protocol Decoder"] --> Ann["Annotations\n(Human-readable text)"]
    Decoder --> Python["Python Objects\n(Structured data)"]
    Decoder --> Binary["Binary Data\n(Raw output)"]
    Decoder --> Meta["Meta output\n(e.g., Bitrate)"]
    
    subgraph "Output Registration"
        Start["decoder.start()"] --> RegAnn["register(OUTPUT_ANN)"]
        Start --> RegPy["register(OUTPUT_PYTHON)"]
        Start --> RegBin["register(OUTPUT_BINARY)"]
        Start --> RegMeta["register(OUTPUT_META)"]
    end
    
    subgraph "Output Usage"
        Put["put(ss, es, output, data)"]
    end
```

Sources: [decoders/uart/pd.py:225-227](decoders/uart/pd.py:225-227), [decoders/spi/pd.py:145-149](decoders/spi/pd.py:145-149), [decoders/i2c/pd.py:132-136](decoders/i2c/pd.py:132-136)

## Protocol Decoder Loading Process

The core library loads protocol decoders dynamically:

```mermaid
sequenceDiagram
    participant App as "Frontend Application"
    participant Core as "libsigrokdecode Core"
    participant Python as "Python Interpreter"
    participant PD as "Protocol Decoder Module"
    
    App->>Core: srd_init()
    Core->>Python: Initialize Python interpreter
    Core->>Core: Setup search paths
    App->>Core: srd_decoder_load_all()
    
    loop For each search path
        Core->>Core: Search for decoder modules
        Core->>Core: For each module directory
        Core->>Core: srd_decoder_load(module_name)
        Core->>Python: Import module
        Python->>PD: Load Python module
        PD-->>Python: Return module object
        Python-->>Core: Return module object
        Core->>Core: Verify Decoder class
        Core->>Core: Check API version
        Core->>Core: Extract decoder metadata
        Core->>Core: Add to decoder list
    end
    
    App->>Core: Create decoder instance
```

Sources: [decoder.c:826-1073](decoder.c:826-1073), [decoder.c:1276-1286](decoder.c:1276-1286)

## Common Protocol Decoders

LibSigrokDecode provides decoders for many common protocols, organized in categories:

### UART-based Decoders

UART (Universal Asynchronous Receiver/Transmitter) provides the foundation for many serial protocols:

```mermaid
graph TD
    UART["UART"] --> MIDI["MIDI"]
    UART --> Modbus["Modbus"]
    UART --> DMX["DMX-512"]
    UART --> LIN["LIN Bus"]
    UART --> HDLC["HDLC"]
```

Sources: [decoders/uart/pd.py:94-635](decoders/uart/pd.py:94-635)

### SPI-based Decoders

SPI (Serial Peripheral Interface) is used by many devices for high-speed synchronous communication:

```mermaid
graph TD
    SPI["SPI"] --> SDCard["SD Card"]
    SPI --> Flash["SPI Flash Memory"]
    SPI --> EEPROM["SPI EEPROM"]
    SPI --> LCD["LCD Displays"]
    SPI --> Sensors["Various Sensors"]
```

Sources: [decoders/spi/pd.py:76-347](decoders/spi/pd.py:76-347)

### I²C-based Decoders

I²C (Inter-Integrated Circuit) is common in embedded systems for connecting peripherals:

```mermaid
graph TD
    I2C["I²C"] --> EEPROM["I²C EEPROM"]
    I2C --> Sensors["Sensors (Temp, Pressure, etc.)"]
    I2C --> RTC["Real-Time Clocks"]
    I2C --> GPIO["GPIO Expanders"]
    I2C --> PMU["Power Management ICs"]
```

Sources: [decoders/i2c/pd.py:69-365](decoders/i2c/pd.py:69-365)

## Protocol Decoder API

### Data Output Methods

Protocol decoders use the `put()` method to output data with specific sample ranges:

```python
# Output annotation
self.put(start_sample, end_sample, self.out_ann, [annotation_class, texts])

# Output Python object
self.put(start_sample, end_sample, self.out_python, ['COMMAND', data])

# Output binary data
self.put(start_sample, end_sample, self.out_binary, [binary_class, byte_data])
```

Sources: [decoders/uart/pd.py:173-201](decoders/uart/pd.py:173-201), [decoders/spi/pd.py:156-196](decoders/spi/pd.py:156-196)

### The `decode()` Method

The `decode()` method is the heart of each protocol decoder:

```python
def decode(self):
    # Check for required configuration
    if not self.samplerate:
        raise SamplerateError('Cannot decode without samplerate.')
    
    # Main decoding loop
    while True:
        # Wait for specific conditions in the input signal
        condition = self.wait([{0: 'r'}, {1: 'f'}])
        
        # Process the data based on current state
        if self.state == 'IDLE':
            # Handle IDLE state
            pass
        elif self.state == 'DATA':
            # Handle DATA state
            pass
        
        # Output decoded information
        self.put(start, end, self.out_ann, [0, ['Decoded data', 'Data', 'D']])
```

Sources: [decoders/uart/pd.py:575-635](decoders/uart/pd.py:575-635), [decoders/spi/pd.py:316-347](decoders/spi/pd.py:316-347), [decoders/i2c/pd.py:316-365](decoders/i2c/pd.py:316-365)

## Creating Custom Protocol Decoders

To create a new protocol decoder:

1. Create a new directory under `decoders/`
2. Create a `pd.py` file with your decoder implementation
3. Inherit from `srd.Decoder`
4. Implement required attributes and methods
5. Test with sample data

### Minimum Decoder Template

```python
import sigrokdecode as srd

class Decoder(srd.Decoder):
    api_version = 3
    id = 'myprotocol'
    name = 'My Protocol'
    longname = 'My Protocol Decoder'
    desc = 'Decoder for My Protocol.'
    license = 'gplv2+'
    inputs = ['logic']
    outputs = ['myprotocol']
    channels = (
        {'id': 'data', 'name': 'DATA', 'desc': 'Data line'},
    )
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.state = 'IDLE'
        
    def start(self):
        self.out_ann = self.register(srd.OUTPUT_ANN)
        
    def decode(self):
        while True:
            # Implement decoding logic here
            pass
```

Sources: [decoders/uart/pd.py:94-635](decoders/uart/pd.py:94-635), [decoders/spi/pd.py:76-347](decoders/spi/pd.py:76-347)

## Protocol Decoder Registration and Discovery

The library uses a registration mechanism to discover and load protocol decoders:

```mermaid
flowchart TD
    Init["srd_init()"] --> SearchPaths["Setup Search Paths"]
    SearchPaths --> LoadAll["srd_decoder_load_all()"]
    LoadAll --> ScanDirs["Scan directories in search paths"]
    ScanDirs --> LoadMod["For each module:\nsrd_decoder_load()"]
    LoadMod --> PyImport["Import Python module"]
    PyImport --> CheckClass["Verify Decoder class"]
    CheckClass --> CheckAPI["Check API version"]
    CheckAPI --> ExtractMeta["Extract metadata"]
    ExtractMeta --> AddList["Add to decoder list"]
    
    subgraph "Search Hierarchy"
        SysPath["System path /usr/share/libsigrokdecode/decoders"]
        UserPath["User path ~/.local/share/libsigrokdecode/decoders"]
        CWD["Current working directory"]
    end
```

Sources: [decoder.c:1276-1286](decoder.c:1276-1286), [decoder.c:826-1073](decoder.c:826-1073)

## Protocol Decoder Stacking

One of the powerful features of libsigrokdecode is the ability to stack decoders:

```mermaid
graph TD
    subgraph "Protocol Stack Example"
        Logic["Logic Input"] --> UART["UART Decoder"]
        UART --> MIDI["MIDI Decoder"]
        
        SPI["SPI Decoder"] --> SDCard["SD Card Decoder"]
        
        I2C["I2C Decoder"] --> EEPROM["EEPROM Decoder"]
        I2C --> TempSensor["Temperature Sensor"]
        
        USB_Signal["USB Signalling"] --> USB_Packet["USB Packet"]
        USB_Packet --> USB_Device["USB Device Class"]
    end
    
    subgraph "Data Flow"
        D1["Decoder 1\nOutputs: ['proto1']"] --> D2["Decoder 2\nInputs: ['proto1']\nOutputs: ['proto2']"]
        D2 --> D3["Decoder 3\nInputs: ['proto2']"]
    end
```

Sources: [decoders/usb_packet/pd.py:175-1060](decoders/usb_packet/pd.py:175-1060), [decoders/i2cfilter/pd.py:29-106](decoders/i2cfilter/pd.py:29-106)

## Conclusion

Protocol decoders are the core components of libsigrokdecode that transform raw digital signals into human-readable protocol information. They are implemented as Python classes that follow a specific structure and API, allowing for easy extensibility and stacking for complex protocol analysis.

For information on writing new protocol decoders, see [Writing and Testing Protocol Decoders](#4.1).

---

# Page: Decoder Base Class and API

# Decoder Base Class and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/am230x/__init__.py](decoders/am230x/__init__.py)
- [decoders/am230x/pd.py](decoders/am230x/pd.py)
- [decoders/can/pd.py](decoders/can/pd.py)
- [decoders/edid/pd.py](decoders/edid/pd.py)
- [decoders/i2c/pd.py](decoders/i2c/pd.py)
- [decoders/i2cfilter/pd.py](decoders/i2cfilter/pd.py)
- [decoders/i2s/pd.py](decoders/i2s/pd.py)
- [decoders/jtag/pd.py](decoders/jtag/pd.py)
- [decoders/onewire_link/pd.py](decoders/onewire_link/pd.py)
- [decoders/parallel/pd.py](decoders/parallel/pd.py)
- [decoders/spdif/__init__.py](decoders/spdif/__init__.py)
- [decoders/spdif/pd.py](decoders/spdif/pd.py)
- [decoders/spi/pd.py](decoders/spi/pd.py)
- [decoders/timing/__init__.py](decoders/timing/__init__.py)
- [decoders/timing/pd.py](decoders/timing/pd.py)
- [decoders/tlc5620/pd.py](decoders/tlc5620/pd.py)
- [decoders/uart/pd.py](decoders/uart/pd.py)
- [decoders/usb_packet/pd.py](decoders/usb_packet/pd.py)
- [decoders/usb_signalling/pd.py](decoders/usb_signalling/pd.py)
- [decoders/xfp/pd.py](decoders/xfp/pd.py)

</details>



The Decoder Base Class serves as the foundation for all protocol decoders in libsigrokdecode. It defines a standard interface and provides common functionality that protocol decoder implementations must adhere to. This page documents the base class structure, API methods, and how to implement a protocol decoder using this framework.

For information about specific decoders like UART or SPI, see [Protocol Decoders](#3). For information about the Python integration system, see [Python Integration](#2.4).

## Class Structure and Attributes

Every protocol decoder must inherit from the `srd.Decoder` class and implement specific attributes and methods. The class attributes define metadata about the decoder and configure its inputs, outputs, and options.

```mermaid
classDiagram
    class Decoder {
        +api_version: int
        +id: str
        +name: str
        +longname: str
        +desc: str
        +license: str
        +inputs: list
        +outputs: list
        +tags: list
        +channels: tuple
        +optional_channels: tuple
        +options: tuple
        +annotations: tuple
        +annotation_rows: tuple
        +binary: tuple
        +__init__()
        +reset()
        +start()
        +metadata(key, value)
        +decode()
    }
    
    class UARTDecoder {
        +decode()
        +handle_bit()
        +wait_for_start_bit()
        +...
    }
    
    class SPIDecoder {
        +decode()
        +handle_bit()
        +putdata()
        +...
    }
    
    class I2CDecoder {
        +decode()
        +handle_address_or_data()
        +...
    }
    
    Decoder <|-- UARTDecoder
    Decoder <|-- SPIDecoder
    Decoder <|-- I2CDecoder
```

Sources: [decoders/uart/pd.py:94-133](). [decoders/spi/pd.py:76-103](). [decoders/i2c/pd.py:69-110]().

### Core Class Attributes

| Attribute | Type | Description | Required |
|-----------|------|-------------|----------|
| `api_version` | int | Protocol decoder API version | Yes |
| `id` | str | Unique identifier for the decoder | Yes |
| `name` | str | Short name of the decoder | Yes |
| `longname` | str | Full name of the decoder | Yes |
| `desc` | str | Short description of the decoder | Yes |
| `license` | str | License identifier (e.g., 'gplv2+') | Yes |
| `inputs` | list | List of input types (usually 'logic') | Yes |
| `outputs` | list | List of output types | Yes |
| `tags` | list | Categories for the decoder | Yes |

Sources: [decoders/uart/pd.py:94-103](). [decoders/spi/pd.py:76-85](). [decoders/i2c/pd.py:69-78]().

### Channel and Option Configuration

```mermaid
graph TD
    subgraph "Channel Configuration"
        Channels["channels: tuple"]
        OptChannels["optional_channels: tuple"]
    end
    
    subgraph "Option Configuration"
        Options["options: tuple"]
    end
    
    subgraph "Channel Example"
        ChanDef["{'id': 'scl', 'name': 'SCL', 'desc': 'Clock line'}"]
        Channels --> ChanDef
    end
    
    subgraph "Option Example"
        OptDef["{'id': 'baudrate', 'desc': 'Baud rate', 'default': 115200}"]
        Options --> OptDef
    end
```

Sources: [decoders/uart/pd.py:104-133](). [decoders/spi/pd.py:86-103](). [decoders/i2c/pd.py:79-86]().

| Attribute | Type | Description | Required |
|-----------|------|-------------|----------|
| `channels` | tuple | Required signal channels | Yes |
| `optional_channels` | tuple | Optional signal channels | No |
| `options` | tuple | User-configurable options | No |

Each channel or option is defined as a dictionary with keys:
- For channels: `id`, `name`, `desc`
- For options: `id`, `desc`, `default`, (optional) `values`

### Output Configuration

| Attribute | Type | Description | Required |
|-----------|------|-------------|----------|
| `annotations` | tuple | Text annotations for visualization | Yes |
| `annotation_rows` | tuple | Groups of annotations | Yes |
| `binary` | tuple | Binary output types | No |

Sources: [decoders/uart/pd.py:134-170](). [decoders/spi/pd.py:105-126](). [decoders/i2c/pd.py:87-110]().

## Decoder Lifecycle Methods

Every decoder must implement a specific set of methods that define its lifecycle and behavior.

```mermaid
sequenceDiagram
    participant F as Frontend
    participant D as Decoder Instance
    
    F->>D: __init__()
    Note over D: Initialize state
    F->>D: reset()
    Note over D: Reset decoder state
    F->>D: start()
    Note over D: Register outputs
    F->>D: metadata(key, value)
    Note over D: Configure with metadata
    F->>+D: decode()
    Note over D: Main decoding loop
    D-->>-F: Output annotations, data, etc.
```

Sources: [decoders/uart/pd.py:203-268](). [decoders/spi/pd.py:128-144](). [decoders/i2c/pd.py:112-134]().

### Core Methods

1. **`__init__(self)`** - Constructor, typically calls `self.reset()`.

2. **`reset(self)`** - Resets the decoder state to initial values.
   ```python
   def reset(self):
       self.samplerate = None
       self.state = 'IDLE'
       # Other state variables...
   ```

3. **`start(self)`** - Called before decoding starts. Register output types here.
   ```python
   def start(self):
       self.out_python = self.register(srd.OUTPUT_PYTHON)
       self.out_ann = self.register(srd.OUTPUT_ANN)
       self.out_binary = self.register(srd.OUTPUT_BINARY)
   ```

4. **`metadata(self, key, value)`** - Sets metadata needed for decoding (e.g., samplerate).
   ```python
   def metadata(self, key, value):
       if key == srd.SRD_CONF_SAMPLERATE:
           self.samplerate = value
           # Calculate timing parameters
   ```

5. **`decode(self)`** - Main decoding loop. Uses `wait()` to process input signals.
   ```python
   def decode(self):
       if not self.samplerate:
           raise SamplerateError('Cannot decode without samplerate.')
       
       while True:
           # Wait for specific conditions
           pins = self.wait(condition)
           # Process the condition
           self.process_data(pins)
           # Output results
           self.put(ss, es, self.out_ann, [ann_class, text])
   ```

Sources: [decoders/uart/pd.py:203-268](). [decoders/spi/pd.py:128-146](). [decoders/i2c/pd.py:112-134](). [decoders/can/pd.py:74-101]().

## Input Processing and Output Generation

Protocol decoders use the `wait()` method to receive input and the `put()` method to generate output.

### Input Processing with `wait()`

The `wait()` method suspends execution until a specified condition is met. Conditions can be:
- Specific signal edges (rising, falling, or any edge)
- Sample count skipping
- Combinations of multiple conditions

```python
# Wait for rising edge on clock
pins = self.wait({0: 'r'})

# Wait for falling edge on clock OR rising edge on data
pins = self.wait([{0: 'f'}, {1: 'r'}])

# Wait for specific number of samples
pins = self.wait({'skip': sample_count})
```

The `wait()` method returns the current pin values when the condition is met. The `matched` attribute indicates which condition was matched.

Sources: [decoders/uart/pd.py:497-510](). [decoders/spi/pd.py:270-311](). [decoders/i2c/pd.py:318-364]().

### Output Generation with `put()`

The `put()` method sends data to output channels:

```python
# Send annotation
self.put(start_sample, end_sample, self.out_ann, [annotation_class, texts])

# Send Python data
self.put(start_sample, end_sample, self.out_python, ['PACKET', data])

# Send binary data
self.put(start_sample, end_sample, self.out_binary, [binary_class, bytes])
```

Parameters:
- `start_sample` and `end_sample`: Sample numbers defining when the output data occurs
- Output destination (registered in `start()`)
- Data to output (format depends on output type)

Sources: [decoders/uart/pd.py:173-197](). [decoders/spi/pd.py:156-173](). [decoders/i2c/pd.py:138-145]().

## Stacked Decoders and Data Flow

Protocol decoders can be stacked, with the output of one decoder becoming the input of another. This allows building hierarchical decoders for complex protocols.

```mermaid
graph TD
    subgraph "Protocol Decoder Stacking"
        UART["UART Decoder<br>Base Protocol"]
        SPI["SPI Decoder<br>Base Protocol"]
        I2C["I2C Decoder<br>Base Protocol"]
        
        MIDI["MIDI Decoder"]
        Modbus["Modbus Decoder"]
        SDCard["SD Card Decoder"]
        SPIFlash["SPI Flash Decoder"]
        EEPROM["EEPROM Decoder"]
        
        UART -->|"OUTPUT_PYTHON"| MIDI
        UART -->|"OUTPUT_PYTHON"| Modbus
        SPI -->|"OUTPUT_PYTHON"| SDCard
        SPI -->|"OUTPUT_PYTHON"| SPIFlash
        I2C -->|"OUTPUT_PYTHON"| EEPROM
    end
```

A stacked decoder:
1. Takes a specific OUTPUT_PYTHON type as input
2. Processes that data
3. Produces its own outputs

Sources: Protocol Decoder Architecture diagram from the high-level overview.

### Input/Output Data Flow

```mermaid
flowchart LR
    subgraph "Base Decoder"
        Logic["Logic Input"] --> BaseDec["Base Decoder<br>Process"]
        BaseDec --> AnnBase["Annotations"]
        BaseDec --> PyBase["Python Output"]
        BaseDec --> BinBase["Binary Output"]
    end
    
    subgraph "Stacked Decoder"
        PyBase --> StackDec["Stacked Decoder<br>Process"]
        StackDec --> AnnStack["Annotations"]
        StackDec --> PyStack["Python Output"]
        StackDec --> BinStack["Binary Output"]
    end
```

Sources: [decoders/uart/pd.py:24-49](). [decoders/spi/pd.py:26-61](). [decoders/usb_packet/pd.py:25-85]().

## Implementing a Custom Decoder

To implement a custom protocol decoder:

1. Create a class inheriting from `srd.Decoder`
2. Define required class attributes
3. Implement required methods
4. Use `wait()` to process input
5. Use `put()` to generate output

### Minimal Decoder Example Structure

```python
import sigrokdecode as srd

class Decoder(srd.Decoder):
    api_version = 3
    id = 'myprotocol'
    name = 'MyProtocol'
    longname = 'My Protocol'
    desc = 'Description of my protocol.'
    license = 'gplv2+'
    inputs = ['logic']
    outputs = ['myprotocol']
    channels = (
        {'id': 'data', 'name': 'Data', 'desc': 'Data line'},
    )
    annotations = (
        ('data', 'Data'),
    )
    annotation_rows = (
        ('data', 'Data', (0,)),
    )
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.state = 'IDLE'
        
    def start(self):
        self.out_ann = self.register(srd.OUTPUT_ANN)
        
    def metadata(self, key, value):
        if key == srd.SRD_CONF_SAMPLERATE:
            self.samplerate = value
            
    def decode(self):
        while True:
            # Process input and generate output
            pins = self.wait({0: 'e'})  # Wait for edge on data line
            # Process data and output annotations
            self.put(self.samplenum, self.samplenum, self.out_ann, [0, ['Data']])
```

Source: Pattern observed in all decoder implementations.

## Common Patterns and Best Practices

1. **State Machine Pattern**: Most decoders implement a state machine in their `decode()` method, using `self.state` to track the current state.

2. **Sample Caching**: Store sample numbers where important events occur to correctly define the start/end points for annotations.

3. **Helper Methods**: Create helper methods for common tasks like outputting different types of annotations.

4. **Error Handling**: Include proper error handling for invalid configurations or malformed protocol data.

5. **Configuration Validation**: Validate configuration options and samplerate requirements early.

Sources: [decoders/uart/pd.py:428-482](). [decoders/spi/pd.py:270-347](). [decoders/i2c/pd.py:318-364]().

## Working with Annotations and Outputs

Protocol decoders can produce several types of outputs:

### Annotations

Used for visual display in frontends, defined in tuples:
```python
annotations = (
    ('bit', 'Bit'),
    ('byte', 'Byte'),
    ('word', 'Word'),
)
```

Grouped into rows for display organization:
```python
annotation_rows = (
    ('bits', 'Bits', (0,)),
    ('bytes', 'Bytes', (1,)),
    ('words', 'Words', (2,)),
)
```

### Binary Output

For saving decoded data to files:
```python
binary = (
    ('raw', 'Raw binary data'),
)
```

### Python Output

For stacked decoders, typically in structured formats documented in the decoder's header comments.

Sources: [decoders/uart/pd.py:134-170](). [decoders/spi/pd.py:105-126](). [decoders/i2c/pd.py:87-110]().

## Summary

The Decoder Base Class provides a standardized API for implementing protocol decoders in libsigrokdecode. By inheriting from this class and implementing the required methods, developers can create decoders for virtually any digital protocol that integrate seamlessly with the sigrok framework.

All decoders follow a similar pattern:
1. Define metadata through class attributes
2. Initialize and reset state
3. Register outputs and process inputs
4. Generate annotations and other outputs

This architecture allows for building complex protocol analyzer capabilities through a simple, extensible interface.

---

# Page: UART-based Decoders

# UART-based Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/can/pd.py](decoders/can/pd.py)
- [decoders/i2c/pd.py](decoders/i2c/pd.py)
- [decoders/i2cfilter/pd.py](decoders/i2cfilter/pd.py)
- [decoders/i2s/pd.py](decoders/i2s/pd.py)
- [decoders/jtag/pd.py](decoders/jtag/pd.py)
- [decoders/jtag_stm32/pd.py](decoders/jtag_stm32/pd.py)
- [decoders/midi/__init__.py](decoders/midi/__init__.py)
- [decoders/midi/lists.py](decoders/midi/lists.py)
- [decoders/midi/pd.py](decoders/midi/pd.py)
- [decoders/mlx90614/pd.py](decoders/mlx90614/pd.py)
- [decoders/onewire_link/pd.py](decoders/onewire_link/pd.py)
- [decoders/pan1321/pd.py](decoders/pan1321/pd.py)
- [decoders/parallel/pd.py](decoders/parallel/pd.py)
- [decoders/spi/pd.py](decoders/spi/pd.py)
- [decoders/tlc5620/pd.py](decoders/tlc5620/pd.py)
- [decoders/uart/pd.py](decoders/uart/pd.py)
- [decoders/usb_packet/pd.py](decoders/usb_packet/pd.py)
- [decoders/usb_signalling/pd.py](decoders/usb_signalling/pd.py)

</details>



This page documents UART-based decoders in libsigrokdecode, which build upon the core UART decoder to interpret higher-level protocols transmitted over UART connections. For information about other base-level protocol decoders like SPI or I2C, see [Protocol Decoders](#3).

## Overview

UART (Universal Asynchronous Receiver/Transmitter) provides a fundamental serial communication mechanism used in many embedded systems. The libsigrokdecode UART decoder processes raw digital signals and extracts meaningful UART frames, which then serve as input for higher-level protocol decoders.

Several protocols implemented in libsigrokdecode use UART as their physical layer, including MIDI, Bluetooth control interfaces, and other custom protocols.

## UART Decoder Architecture

The UART decoder is implemented in `decoders/uart/pd.py` and serves as a foundation for higher-level protocol decoders. It provides comprehensive configuration options for UART parameters and can handle both RX and TX channels.

```mermaid
graph TD
    Input["Logic Input"]
    UART["UART Decoder"]
    BitDetect["Bit Detection & Timing"]
    FrameProc["Frame Processing"]
    
    Output1["Python Output"]
    Output2["Annotations"]
    Output3["Binary Output"]
    
    HigherDecoder1["Protocol Decoder 1"]
    HigherDecoder2["Protocol Decoder 2"]
    
    Input --> UART
    UART --> BitDetect
    BitDetect --> FrameProc
    FrameProc --> Output1
    FrameProc --> Output2
    FrameProc --> Output3
    
    Output1 --> HigherDecoder1
    Output1 --> HigherDecoder2
```

Sources: [decoders/uart/pd.py:72-133](), [decoders/uart/pd.py:197-198]()

### Key Features

The UART decoder provides:

- Support for both RX and TX channels (can work with just one of them)
- Configurable parameters: baudrate, data bits, parity, stop bits, bit order
- Detection of framing errors, parity errors, and break conditions
- Binary output for raw data extraction
- Support for packet delimiting and framing
- Rich annotation system for visualization

Sources: [decoders/uart/pd.py:104-133]()

## Protocol Stacking Mechanism

The protocol stacking mechanism allows higher-level decoders to consume the output of the UART decoder. This creates a layered approach to protocol analysis.

```mermaid
graph TD
    subgraph "Core Layer"
        Logic["Logic Input"]
        UART["UART Decoder"]
    end
    
    subgraph "Protocol Layer"
        MIDI["MIDI Decoder"]
        PAN1321["PAN1321 Bluetooth"]
        Custom["Other UART Protocols"]
    end
    
    Logic --> UART
    UART --> MIDI
    UART --> PAN1321
    UART --> Custom
    
    style Logic fill:#f9f9f9,stroke:#333
    style UART fill:#f9f9f9,stroke:#333
    style MIDI fill:#f9f9f9,stroke:#333
    style PAN1321 fill:#f9f9f9,stroke:#333
    style Custom fill:#f9f9f9,stroke:#333
```

For a decoder to stack on UART, it must:
1. Declare `'uart'` as an input in its class definition
2. Register to receive Python output from the UART decoder
3. Process UART frames in its `decode()` method

Sources: [decoders/midi/__init__.py:20-26](), [decoders/pan1321/pd.py:33]()

## UART Output Format

The UART decoder produces standardized output that higher-level decoders consume:

```
[<ptype>, <rxtx>, <pdata>]
```

Where:
- `ptype`: Packet type ('STARTBIT', 'DATA', 'PARITYBIT', 'STOPBIT', etc.)
- `rxtx`: Direction (0 for RX, 1 for TX)
- `pdata`: Payload data, format depends on packet type

This format is documented in the UART decoder source code comments.

Sources: [decoders/uart/pd.py:24-48]()

## UART State Machine

The UART decoder implements a state machine to track the parsing of UART frames:

```mermaid
stateDiagram-v2
    [*] --> "WAIT FOR START BIT"
    "WAIT FOR START BIT" --> "GET START BIT": falling edge on line
    "GET START BIT" --> "GET DATA BITS": bit valid
    "GET START BIT" --> "WAIT FOR START BIT": invalid bit
    "GET DATA BITS" --> "GET PARITY BIT": if parity enabled
    "GET DATA BITS" --> "GET STOP BITS": if no parity
    "GET PARITY BIT" --> "GET STOP BITS"
    "GET STOP BITS" --> "WAIT FOR START BIT": frame complete
```

Sources: [decoders/uart/pd.py:428-481]()

## UART-based Protocol Decoders

### MIDI Decoder

The MIDI (Musical Instrument Digital Interface) decoder interprets UART frames as MIDI commands and data. MIDI communications use a fixed 31250 baud rate with 8N1 settings.

```mermaid
graph TD
    UARTFrame["UART Frame"]
    StatusByte["Status Byte (0x80-0xFF)"]
    DataBytes["Data Byte(s) (0x00-0x7F)"]
    
    NoteOn["Note On (0x90)"]
    NoteOff["Note Off (0x80)"]
    ControlChange["Control Change (0xB0)"]
    ProgramChange["Program Change (0xC0)"]
    
    UARTFrame --> StatusByte
    UARTFrame --> DataBytes
    
    StatusByte --> NoteOn
    StatusByte --> NoteOff
    StatusByte --> ControlChange
    StatusByte --> ProgramChange
```

The MIDI decoder handles:
- Channel voice messages (note on/off, control change, etc.)
- System exclusive messages
- System common messages
- System real-time messages

Sources: [decoders/midi/pd.py:27-146](), [decoders/midi/lists.py:22-56]()

### PAN1321 Bluetooth Module Decoder

The PAN1321 decoder processes UART frames to/from the Panasonic PAN1321 Bluetooth module, which uses AT commands for control.

```mermaid
graph TD
    UARTFrame["UART Frame"]
    Direction["RX/TX Direction"]
    
    ATCommands["Host AT Commands"]
    ModuleResponses["Module Responses"]
    
    JAAC["AT+JAAC (Accept connections)"]
    JSEC["AT+JSEC (Security settings)"]
    JSLN["AT+JSLN (Bluetooth name)"]
    
    ROK["ROK (Init OK)"]
    OK["OK (Command ACK)"]
    ERR["ERR (Error)"]
    
    UARTFrame --> Direction
    Direction --> ATCommands
    Direction --> ModuleResponses
    
    ATCommands --> JAAC
    ATCommands --> JSEC
    ATCommands --> JSLN
    
    ModuleResponses --> ROK
    ModuleResponses --> OK
    ModuleResponses --> ERR
```

The decoder provides:
- Parsing of AT commands sent to the module
- Interpretation of module responses
- Human-readable annotations of Bluetooth operations

Sources: [decoders/pan1321/pd.py:22-164]()

## Creating UART-based Decoders

To create a new decoder that builds upon UART:

1. Create a decoder class that declares `'uart'` as input:
   ```python
   class Decoder(srd.Decoder):
       api_version = 3
       id = 'your_decoder'
       name = 'Your Protocol'
       inputs = ['uart']
       outputs = []
   ```

2. Implement the `decode()` method to process UART frames:
   ```python
   def decode(self, ss, es, data):
       ptype, rxtx, pdata = data
       
       # Process UART packet based on your protocol
       if ptype == 'DATA':
           # Process data bytes
           pass
   ```

3. Add state tracking for your protocol's message flow

4. Register annotations and outputs as needed

By building on the UART decoder, you can focus on the protocol-specific details rather than the low-level signal processing.

Sources: [decoders/midi/pd.py:47-82](), [decoders/pan1321/pd.py:135-164]()

## Common Implementation Patterns

UART-based decoders typically follow these patterns:

| Pattern | Description | Example |
|---------|-------------|---------|
| State tracking | Maintaining state between UART frames | MIDI tracks command state to handle multi-byte commands |
| Packet accumulation | Building complete messages from multiple UART frames | PAN1321 accumulates frames until `\r\n` is received |
| Direction handling | Different processing for RX vs TX | PAN1321 differentiates between host commands and device responses |
| Command detection | Identifying command types | MIDI identifies command types from status bytes |

Sources: [decoders/midi/pd.py:51-55](), [decoders/pan1321/pd.py:45-47]()

## Performance Considerations

When implementing UART-based decoders, consider:

1. Efficient state tracking to minimize memory use
2. Handling edge cases like incomplete transmissions
3. Proper error reporting for protocol violations
4. Careful timing analysis for protocols with specific timing requirements

UART-based decoders provide a convenient way to implement higher-level protocol analysis by building on the robust signal processing capabilities of the core UART decoder.

---

# Page: SPI-based Decoders

# SPI-based Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/adns5020/pd.py](decoders/adns5020/pd.py)
- [decoders/arm_etmv3/pd.py](decoders/arm_etmv3/pd.py)
- [decoders/arm_itm/pd.py](decoders/arm_itm/pd.py)
- [decoders/arm_tpiu/pd.py](decoders/arm_tpiu/pd.py)
- [decoders/avr_isp/pd.py](decoders/avr_isp/pd.py)
- [decoders/ds1307/pd.py](decoders/ds1307/pd.py)
- [decoders/lm75/pd.py](decoders/lm75/pd.py)
- [decoders/modbus/__init__.py](decoders/modbus/__init__.py)
- [decoders/modbus/pd.py](decoders/modbus/pd.py)
- [decoders/mrf24j40/__init__.py](decoders/mrf24j40/__init__.py)
- [decoders/mrf24j40/lists.py](decoders/mrf24j40/lists.py)
- [decoders/mrf24j40/pd.py](decoders/mrf24j40/pd.py)
- [decoders/mxc6225xu/pd.py](decoders/mxc6225xu/pd.py)
- [decoders/nunchuk/pd.py](decoders/nunchuk/pd.py)
- [decoders/rgb_led_spi/pd.py](decoders/rgb_led_spi/pd.py)
- [decoders/rtc8564/pd.py](decoders/rtc8564/pd.py)
- [decoders/sdcard_spi/pd.py](decoders/sdcard_spi/pd.py)
- [decoders/spiflash/__init__.py](decoders/spiflash/__init__.py)
- [decoders/spiflash/lists.py](decoders/spiflash/lists.py)
- [decoders/spiflash/pd.py](decoders/spiflash/pd.py)
- [decoders/stepper_motor/__init__.py](decoders/stepper_motor/__init__.py)
- [decoders/stepper_motor/pd.py](decoders/stepper_motor/pd.py)

</details>



This document covers protocol decoders in libsigrokdecode that analyze SPI bus data to decode higher-level protocols. These decoders stack on top of the basic SPI protocol decoder and extract meaningful information from device-specific SPI transactions. For information about the general protocol decoder architecture, see [Core Library Architecture](#2) and [Protocol Decoders](#3). For details on the decoder base class, see [Decoder Base Class and API](#3.1).

## Common Architecture of SPI-based Decoders

All SPI-based decoders in libsigrokdecode follow a common architectural pattern where they receive SPI bus transactions and interpret them according to specific device protocols.

```mermaid
graph TD
    SPI_BUS["Physical SPI Bus"] --> SPIDecoder["SPI Decoder"]
    
    SPIDecoder --> |"Packets: CS-CHANGE, DATA, BITS"| SD_Card["SD Card SPI Decoder"]
    SPIDecoder --> |"Packets: CS-CHANGE, DATA, BITS"| SPI_Flash["SPI Flash Decoder"]
    SPIDecoder --> |"Packets: CS-CHANGE, DATA, BITS"| AVR_ISP["AVR ISP Decoder"]
    SPIDecoder --> |"Packets: CS-CHANGE, DATA, BITS"| RGB_LED["RGB LED SPI Decoder"]
    SPIDecoder --> |"Packets: CS-CHANGE, DATA, BITS"| Other_Decoders["Other SPI-based Decoders"]
    
    SD_Card --> |"Annotations"| UI["Visualization"]
    SPI_Flash --> |"Annotations"| UI
    AVR_ISP --> |"Annotations"| UI
    RGB_LED --> |"Annotations"| UI
    Other_Decoders --> |"Annotations"| UI
```

Sources: [decoders/sdcard_spi/pd.py:466-477](), [decoders/spiflash/pd.py:516-538](), [decoders/avr_isp/pd.py:247-279](), [decoders/rgb_led_spi/pd.py:51-72]()

### Decoding Process

SPI-based decoders typically implement a state machine to track the protocol state and process incoming SPI data accordingly:

```mermaid
stateDiagram-v2
    IDLE --> GET_COMMAND: MOSI data received
    GET_COMMAND --> HANDLE_COMMAND: Command recognized
    GET_COMMAND --> IDLE: Invalid command/Reset
    HANDLE_COMMAND --> PROCESS_DATA: Process command-specific data
    PROCESS_DATA --> OUTPUT_RESPONSE: Command complete
    OUTPUT_RESPONSE --> IDLE: CS deasserted
    PROCESS_DATA --> PROCESS_DATA: More data needed
```

Sources: [decoders/sdcard_spi/pd.py:465-519](), [decoders/spiflash/pd.py:516-538]()

### Decoder Implementation Structure

Most SPI-based decoders implement:

1. **Command handlers** - Functions to process specific commands (e.g., `handle_read`, `handle_write`)
2. **State tracking** - Variables to maintain protocol state between packets
3. **Output formatting** - Methods to convert raw data into human-readable annotations

## Key SPI-based Decoders

### SD Card (SPI Mode) Decoder

Decodes SD card protocol when operating in SPI mode, handling commands such as initialization, block read/write, and status polling.

```mermaid
graph TD
    subgraph "SD Card SPI Protocol States"
        IDLE["IDLE"] --> GET_CMD["GET COMMAND TOKEN"]
        GET_CMD --> |"Command byte received"| CMD_HANDLER["Command-specific handlers"]
        CMD_HANDLER --> |"e.g., CMD0"| RESET["Card Reset"]
        CMD_HANDLER --> |"e.g., CMD17"| READ["Read Block"]
        CMD_HANDLER --> |"e.g., CMD24"| WRITE["Write Block"]
        CMD_HANDLER --> RESPONSE["Get Response"]
        RESPONSE --> |"Response parsed"| IDLE
        READ --> |"Data block received"| IDLE
        WRITE --> |"Data sent + response"| IDLE
    end
```

**Key Components:**
- Command token parsing and validation
- Support for various SD card commands (CMD0, CMD1, CMD17, CMD24, etc.)
- Data block transfer handling
- CRC validation

Sources: [decoders/sdcard_spi/pd.py:30-146](), [decoders/sdcard_spi/pd.py:465-519]()

### SPI Flash Memory Decoder

Decodes SPI flash memory operations, supporting multiple vendor-specific implementations and commands.

```mermaid
graph TD
    subgraph "SPI Flash Command Handling"
        IDLE["IDLE"] --> CS_ASSERTED["CS Asserted"]
        CS_ASSERTED --> CMD_BYTE["Command Byte"]
        CMD_BYTE --> |"RDID (0x9F)"| READ_ID["Read Flash ID"]
        CMD_BYTE --> |"READ (0x03)"| READ_DATA["Read Data"]
        CMD_BYTE --> |"PP (0x02)"| PAGE_PROGRAM["Page Program"]
        CMD_BYTE --> |"WREN (0x06)"| WRITE_ENABLE["Write Enable"]
        CMD_BYTE --> |"SE (0x20)"| SECTOR_ERASE["Sector Erase"]
        
        READ_ID --> |"Device ID returned"| CS_DEASSERT["CS Deasserted"]
        READ_DATA --> |"Data bytes returned"| CS_DEASSERT
        PAGE_PROGRAM --> |"Data programmed"| CS_DEASSERT
        WRITE_ENABLE --> CS_DEASSERT
        SECTOR_ERASE --> CS_DEASSERT
        
        CS_DEASSERT --> IDLE
    end
```

**Key Features:**
- Extensive command set support (read, write, erase, status, etc.)
- Multiple chip vendor and model identification
- Write protection status tracking
- Address and data validation

Sources: [decoders/spiflash/pd.py:70-85](), [decoders/spiflash/pd.py:130-156](), [decoders/spiflash/lists.py:19-178]()

### AVR ISP (In-System Programming) Decoder

Decodes the Atmel AVR In-System Programming protocol used to program AVR microcontrollers.

```mermaid
graph TD
    subgraph "AVR ISP Command Structure"
        SPI_DATA["SPI Packet"] --> CMD_BYTE["Command Byte"]
        CMD_BYTE --> |"0xAC53xx"| PROG_ENABLE["Programming Enable"]
        CMD_BYTE --> |"0x30xxxx"| READ_SIG["Read Signature"]
        CMD_BYTE --> |"0xACAxxx"| CHIP_ERASE["Chip Erase"]
        CMD_BYTE --> |"0x50xxxx"| READ_FUSE["Read Fuse Bits"]
        
        PROG_ENABLE --> RESPONSE["Command Response"]
        READ_SIG --> RESPONSE
        CHIP_ERASE --> RESPONSE
        READ_FUSE --> RESPONSE
    end
```

**Main Features:**
- Programming enable command validation
- Device signature reading and validation
- Various memory operations (program, read, verify)
- Fuse and lock bit configuration

Sources: [decoders/avr_isp/pd.py:30-45](), [decoders/avr_isp/pd.py:80-245]()

### RGB LED SPI Decoder

A simple decoder that parses RGB color values sent over SPI to control LED displays.

```mermaid
graph LR
    subgraph "RGB LED SPI Decoder"
        SPI_DATA["SPI Data"] --> |"Collect 3 bytes"| RGB_VALUE["RGB Value (R,G,B)"]
        RGB_VALUE --> |"Format as"| HEX_COLOR["#RRGGBB Color Code"]
    end
```

**Key Aspects:**
- Collects sequential RGB color values (3 bytes per color)
- Outputs human-readable hexadecimal color codes

Sources: [decoders/rgb_led_spi/pd.py:25-72]()

## Implementation Patterns

### Common State Machine Pattern

Most SPI-based decoders use a state machine implementation pattern to track protocol state:

```mermaid
classDiagram
    class SPI_Decoder {
        +reset() void
        +start() void
        +decode(ss, es, data) void
        -state
        -process_command() void
        -handle_response() void
    }
    
    SPI_Decoder <|-- SDCardDecoder
    SPI_Decoder <|-- SPIFlashDecoder
    SPI_Decoder <|-- AVRISPDecoder
    
    class SDCardDecoder {
        -handle_command_token() void
        -handle_cmd0() void
        -handle_cmd17() void
        -handle_cmd24() void
    }
    
    class SPIFlashDecoder {
        -handle_rdid() void
        -handle_read() void
        -handle_pp() void
        -handle_se() void
    }
    
    class AVRISPDecoder {
        -handle_cmd_programming_enable() void
        -handle_cmd_read_signature_byte() void
        -handle_cmd_chip_erase() void
    }
```

Sources: [decoders/sdcard_spi/pd.py:30-73](), [decoders/spiflash/pd.py:71-115](), [decoders/avr_isp/pd.py:30-74]()

### Data Processing Flow

The general flow of data through SPI-based decoders follows this pattern:

```mermaid
flowchart TD
    SPI["SPI Decoder"] --> |"DATA/BITS/CS-CHANGE"| FILTER["Filter relevant packets"]
    FILTER --> |"Command byte"| CMD_IDENTIFY["Identify command"]
    CMD_IDENTIFY --> |"Known command"| HANDLER["Command-specific handler"]
    HANDLER --> |"Process data"| VALIDATE["Validate protocol requirements"]
    VALIDATE --> |"Create annotations"| OUTPUT["Output decoded information"]
    
    CMD_IDENTIFY --> |"Unknown command"| ERROR["Generate warning/error"]
    VALIDATE --> |"Invalid data"| ERROR
    ERROR --> OUTPUT
```

Sources: [decoders/sdcard_spi/pd.py:465-519](), [decoders/spiflash/pd.py:515-538]()

## Guidelines for Working with SPI-based Decoders

When working with or extending SPI-based decoders:

1. **State Tracking**: Carefully manage protocol state between packets, especially when commands span multiple SPI transactions.

2. **Error Handling**: Include robust error detection for protocol violations, unexpected data, or timing issues.

3. **Chip Select Handling**: Pay special attention to CS (chip select) transitions, as they often delimit commands.

4. **Annotation Organization**: Group annotations logically (commands, data, errors) for clear visualization.

5. **Protocol Documentation**: Check device datasheets for precise protocol details, as SPI implementations can vary between manufacturers.

## Adding a New SPI-based Decoder

To add a new SPI-based decoder:

1. Create a new folder under `decoders/` with your decoder name

2. Implement required methods:
   - `__init__()` and `reset()` for initialization
   - `start()` to register outputs
   - `decode()` to process incoming SPI data

3. Define appropriate annotations to present protocol information

4. Implement protocol-specific command handlers

Example skeleton (simplified):

```python
class Decoder(srd.Decoder):
    api_version = 3
    id = 'my_spi_device'
    name = 'My SPI Device'
    inputs = ['spi']
    outputs = []
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.state = 'IDLE'
        self.cmd_bytes = []
        
    def start(self):
        self.out_ann = self.register(srd.OUTPUT_ANN)
        
    def decode(self, ss, es, data):
        ptype, mosi, miso = data
        
        # Handle SPI data based on protocol state
        if self.state == 'IDLE':
            # Process command byte
            pass
        elif self.state == 'PROCESS_COMMAND':
            # Process command-specific data
            pass
```

## Summary

SPI-based decoders in libsigrokdecode provide valuable insight into device-specific protocols operating over the SPI bus. They share common architectural patterns while implementing specialized command handling for their target devices. These decoders transform low-level SPI bus transactions into meaningful protocol operations that help debug and analyze device communications.

---

# Page: I2C-based Decoders

# I2C-based Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/avr_isp/pd.py](decoders/avr_isp/pd.py)
- [decoders/ds1307/pd.py](decoders/ds1307/pd.py)
- [decoders/lm75/pd.py](decoders/lm75/pd.py)
- [decoders/mxc6225xu/pd.py](decoders/mxc6225xu/pd.py)
- [decoders/nunchuk/pd.py](decoders/nunchuk/pd.py)
- [decoders/pca9571/__init__.py](decoders/pca9571/__init__.py)
- [decoders/pca9571/pd.py](decoders/pca9571/pd.py)
- [decoders/rtc8564/pd.py](decoders/rtc8564/pd.py)
- [decoders/sdcard_spi/pd.py](decoders/sdcard_spi/pd.py)
- [decoders/tca6408a/pd.py](decoders/tca6408a/pd.py)

</details>



This page documents the I2C-based protocol decoders in the libsigrokdecode project. These decoders process I2C bus transactions and interpret them according to device-specific protocols, generating human-readable annotations about the data being exchanged. For information about the general decoder architecture, see [Protocol Decoders](#3).

## Overview

I2C-based decoders take I2C bus transactions as input and decode them into higher-level protocol-specific information. They're designed to stack on top of the core I2C protocol decoder, consuming its output and producing annotations that describe the meaning of the data in the context of a specific device's protocol.

```mermaid
flowchart TD
    I2C["I2C Input Data"] --> I2CDecoder["I2C Protocol Decoder"]
    I2CDecoder --> |"START/STOP/ADDRESS/DATA"| DeviceDecoder["I2C-based Device Decoder"]
    DeviceDecoder --> |"Annotations"| Output["Human-readable Protocol Information"]
    
    subgraph "I2C-based Device Decoders"
        RTC["RTC Decoders\n(DS1307, RTC8564)"]
        IO["I/O Expanders\n(TCA6408A, PCA9571)"]
        Sensors["Sensor Decoders\n(LM75, MXC6225XU)"]
        Controllers["Controller Decoders\n(Nunchuk)"]
    end
```

Sources: [decoders/ds1307/pd.py](), [decoders/rtc8564/pd.py](), [decoders/tca6408a/pd.py](), [decoders/pca9571/pd.py](), [decoders/lm75/pd.py](), [decoders/nunchuk/pd.py](), [decoders/mxc6225xu/pd.py]()

## Architecture of I2C-based Decoders

All I2C-based decoders share a common architecture, inheriting from the base `srd.Decoder` class and implementing specific methods to decode I2C transactions into device-specific information.

```mermaid
classDiagram
    class srd.Decoder {
        +api_version
        +id
        +name
        +longname
        +desc
        +license
        +inputs
        +outputs
        +tags
        +annotations
        +reset()
        +start()
        +decode(ss, es, data)
    }
    
    class I2CDeviceDecoder {
        +inputs = ["i2c"]
        +state machine
        +register handling
        +data parsing
        +reset()
        +start()
        +decode(ss, es, data)
    }
    
    srd.Decoder <|-- I2CDeviceDecoder
    I2CDeviceDecoder <|-- DS1307
    I2CDeviceDecoder <|-- RTC8564
    I2CDeviceDecoder <|-- TCA6408A
    I2CDeviceDecoder <|-- PCA9571
    I2CDeviceDecoder <|-- LM75
    I2CDeviceDecoder <|-- Nunchuk
    I2CDeviceDecoder <|-- MXC6225XU
```

Sources: [decoders/ds1307/pd.py:59-61](), [decoders/rtc8564/pd.py:30-32](), [decoders/tca6408a/pd.py:32-34](), [decoders/pca9571/pd.py:32-34](), [decoders/lm75/pd.py:61-63](), [decoders/nunchuk/pd.py:22-24](), [decoders/mxc6225xu/pd.py:61-63]()

### Common Structure

I2C-based decoders typically follow this common structure:

1. **Initialization and Setup**: Define decoder metadata, register annotations and outputs.
2. **State Machine**: Maintain the current state of the I2C transaction processing.
3. **Register Handlers**: Methods to process data for specific device registers.
4. **Decode Method**: Parse I2C commands and route them to appropriate handlers.

```mermaid
flowchart TD
    Start["decode(ss, es, data)"] --> ParseCmd["Parse I2C command\nand data"]
    ParseCmd --> StateMachine["State Machine"]
    
    StateMachine --> |"START"| IdleState["IDLE → GET SLAVE ADDR"]
    StateMachine --> |"ADDRESS WRITE"| GetRegAddr["GET SLAVE ADDR → GET REG ADDR"]
    StateMachine --> |"DATA WRITE"| WriteRegs["GET REG ADDR → WRITE REGS"]
    StateMachine --> |"START REPEAT"| ReadRegs["WRITE REGS → READ REGS"]
    StateMachine --> |"ADDRESS READ"| ReadRegs2["READ REGS → READ REGS2"]
    StateMachine --> |"DATA READ"| HandleData["Process register data"]
    StateMachine --> |"STOP"| ResetState["Reset to IDLE"]
    
    HandleData --> RegisterHandlers["Register-specific handlers"]
    RegisterHandlers --> OutputAnnotations["Output annotations"]
```

Sources: [decoders/ds1307/pd.py:173-270](), [decoders/rtc8564/pd.py:174-254](), [decoders/tca6408a/pd.py:110-157](), [decoders/pca9571/pd.py:98-122]()

## Common I2C Transaction Flow

I2C-based decoders process transactions that typically follow this pattern:

1. **START condition**: Begin an I2C transaction
2. **Slave Address**: Specify the device to communicate with
3. **Register Address**: Specify which register to read from or write to
4. **Data Transfer**: Read from or write to the specified register
5. **STOP condition**: End the I2C transaction

### State Machine Implementation

The decoders implement a state machine to track these stages of communication:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> GET_SLAVE_ADDR: START
    GET_SLAVE_ADDR --> GET_REG_ADDR: ADDRESS WRITE
    GET_REG_ADDR --> WRITE_REGS: DATA WRITE (register address)
    WRITE_REGS --> READ_REGS: START REPEAT
    WRITE_REGS --> WRITE_REGS: DATA WRITE (write data)
    WRITE_REGS --> IDLE: STOP
    READ_REGS --> READ_REGS2: ADDRESS READ
    READ_REGS2 --> READ_REGS2: DATA READ (read data)
    READ_REGS2 --> IDLE: STOP
```

Sources: [decoders/ds1307/pd.py:173-270](), [decoders/rtc8564/pd.py:174-254](), [decoders/lm75/pd.py:160-217]()

## Types of I2C-based Decoders

The libsigrokdecode project includes several types of I2C-based decoders:

| Category | Decoders | Description |
|----------|----------|-------------|
| Real-time Clocks | DS1307, RTC8564 | Decode date/time information and control registers from RTC chips |
| I/O Expanders | TCA6408A, PCA9571 | Decode I/O port operations for I2C-controlled GPIO expander chips |
| Temperature Sensors | LM75 | Decode temperature readings and configuration registers |
| Orientation Sensors | MXC6225XU | Decode acceleration and orientation data |
| Game Controllers | Nunchuk | Decode Nintendo Wii Nunchuk controller data |

Sources: [decoders/ds1307/pd.py:62-64](), [decoders/rtc8564/pd.py:32-35](), [decoders/tca6408a/pd.py:34-37](), [decoders/pca9571/pd.py:34-37](), [decoders/lm75/pd.py:43-46](), [decoders/nunchuk/pd.py:24-27](), [decoders/mxc6225xu/pd.py:63-66]()

## Example: Real-Time Clock Decoder

Let's examine the DS1307 decoder as an example of a typical I2C-based decoder:

```mermaid
flowchart TD
    Start["I2C Transaction"] --> DetectAddr["Detect DS1307 Address (0x68)"]
    DetectAddr --> |"Valid"| ReadWrite["Determine Read/Write Operation"]
    DetectAddr --> |"Invalid"| Warning["Output Warning"]
    
    ReadWrite --> |"Write"| GetReg["Get Register Address"]
    ReadWrite --> |"Read"| ProcessReg["Process Register Data"]
    
    GetReg --> WriteData["Write Data to Register"]
    WriteData --> DecodeReg["Decode Register Contents"]
    
    ProcessReg --> DecodeReg
    
    DecodeReg --> |"Seconds (0x00)"| SecondsReg["Process Seconds\nBit 7: Clock Halt\nBits 6-0: Seconds (BCD)"]
    DecodeReg --> |"Minutes (0x01)"| MinutesReg["Process Minutes\nBits 6-0: Minutes (BCD)"]
    DecodeReg --> |"Hours (0x02)"| HoursReg["Process Hours\n12/24 Hour Mode\nAM/PM Indicator"]
    DecodeReg --> |"Day (0x03)"| DayReg["Process Day of Week"]
    DecodeReg --> |"Date (0x04)"| DateReg["Process Date"]
    DecodeReg --> |"Month (0x05)"| MonthReg["Process Month"]
    DecodeReg --> |"Year (0x06)"| YearReg["Process Year"]
    DecodeReg --> |"Control (0x07)"| ControlReg["Process Control Register\nOutput, Square Wave"]
```

The decoder identifies DS1307 I2C transactions, decodes register contents, and outputs annotations that explain what each register value means, including:

- Time and date values in human-readable format
- Control register settings
- Bit-level explanations of register contents

Sources: [decoders/ds1307/pd.py:110-115](), [decoders/ds1307/pd.py:173-270]()

## Example: I/O Expander Decoder

The PCA9571 decoder demonstrates how to decode an I2C I/O expander:

```mermaid
flowchart TD
    Start["I2C Transaction"] --> DetectAddr["Detect PCA9571 Address (0x25)"]
    DetectAddr --> |"Valid"| ReadWrite["Determine Read/Write Operation"]
    DetectAddr --> |"Invalid"| Warning["Output Warning"]
    
    ReadWrite --> |"Write"| WriteData["Write Output Port Data"]
    ReadWrite --> |"Read"| ReadData["Read Output Port Data"]
    
    WriteData --> UpdateOutputs["Update Logic Output State"]
    WriteData --> OutputAnnotation["Generate Port Write Annotation"]
    
    ReadData --> VerifyData["Verify Against Last Written Value"]
    ReadData --> OutputAnnotation2["Generate Port Read Annotation"]
    
    VerifyData --> |"Mismatch"| Warning2["Generate Warning"]
```

The decoder tracks the state of the I/O pins and provides both annotations and logic outputs to represent the pin states.

Sources: [decoders/pca9571/pd.py:77-89](), [decoders/pca9571/pd.py:98-122]()

## Implementing a New I2C-based Decoder

To implement a new I2C-based decoder, follow these steps:

1. **Create Decoder Class**: Inherit from `srd.Decoder`
2. **Define Metadata**: Set `id`, `name`, `inputs`, etc.
3. **Define Annotations**: Configure what information will be shown
4. **Implement State Machine**: Process I2C commands through appropriate states
5. **Create Register Handlers**: Implement device-specific register processing
6. **Output Annotations**: Generate human-readable explanations of the data

The minimum requirements for an I2C-based decoder are:

```python
class Decoder(srd.Decoder):
    api_version = 3
    id = 'my_device'
    name = 'My Device'
    inputs = ['i2c']
    outputs = []
    
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.state = 'IDLE'
        
    def start(self):
        self.out_ann = self.register(srd.OUTPUT_ANN)
        
    def decode(self, ss, es, data):
        # Process I2C data
        pass
```

Sources: [decoders/ds1307/pd.py:59-74](), [decoders/pca9571/pd.py:32-51]()

## Common Patterns and Best Practices

When working with I2C-based decoders, consider these best practices:

1. **Validate Device Address**: Check that the I2C address matches the expected device
2. **Handle Bit-Level Details**: Decode individual bits in registers for complete information
3. **Provide Multiple Annotation Detail Levels**: From verbose to concise
4. **Maintain State Between Transactions**: Keep track of multi-packet exchanges
5. **Convert Raw Values**: Transform raw register values into human-readable formats (e.g., BCD to decimal)

Sources: [decoders/ds1307/pd.py:206-211](), [decoders/ds1307/pd.py:110-116](), [decoders/lm75/pd.py:84-90]()

## Available I2C-based Decoders

The libsigrokdecode project includes these I2C-based decoders:

| Decoder | Description | Device Address | Key Features |
|---------|-------------|----------------|-------------|
| DS1307 | Dallas/Maxim DS1307 RTC | 0x68 | Time/date decoding, control register |
| RTC8564 | Epson RTC-8564 JE/NB RTC | 0xA2/0xA3 | Time/date decoding, alarm functions |
| TCA6408A | TI TCA6408A I/O Expander | 0x20/0x21 | 8-bit I/O port operations |
| PCA9571 | NXP PCA9571 I/O Expander | 0x25 | 8-bit output port operations |
| LM75 | National LM75 Temperature Sensor | 0x48-0x4F | Temperature and configuration |
| Nunchuk | Nintendo Wii Nunchuk | 0x52 | Accelerometer, joystick, buttons |
| MXC6225XU | MEMSIC MXC6225XU Orientation Sensor | - | Acceleration, orientation detection |

Sources: [decoders/ds1307/pd.py:47](), [decoders/rtc8564/pd.py:195-197](), [decoders/tca6408a/pd.py:104-108](), [decoders/pca9571/pd.py:92-96](), [decoders/lm75/pd.py:88-90](), [decoders/nunchuk/pd.py](), [decoders/mxc6225xu/pd.py]()

## Conclusion

I2C-based decoders provide a powerful way to interpret data from a wide variety of I2C devices. They follow a common pattern but implement device-specific logic to decode registers and data formats. By stacking on top of the core I2C decoder, they transform low-level bus transactions into meaningful information about device operation.

To create new I2C-based decoders, use the existing decoders as templates and focus on implementing the device-specific register handling and data interpretation logic.

---

# Page: Infrared and Wireless Decoders

# Infrared and Wireless Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/dali/__init__.py](decoders/dali/__init__.py)
- [decoders/dali/lists.py](decoders/dali/lists.py)
- [decoders/dali/pd.py](decoders/dali/pd.py)
- [decoders/dsi/__init__.py](decoders/dsi/__init__.py)
- [decoders/dsi/pd.py](decoders/dsi/pd.py)
- [decoders/guess_bitrate/pd.py](decoders/guess_bitrate/pd.py)
- [decoders/ir_irmp/__init__.py](decoders/ir_irmp/__init__.py)
- [decoders/ir_irmp/irmp_library.py](decoders/ir_irmp/irmp_library.py)
- [decoders/ir_irmp/pd.py](decoders/ir_irmp/pd.py)
- [decoders/ir_nec/__init__.py](decoders/ir_nec/__init__.py)
- [decoders/ir_nec/pd.py](decoders/ir_nec/pd.py)
- [decoders/ir_rc5/pd.py](decoders/ir_rc5/pd.py)
- [decoders/mdio/__init__.py](decoders/mdio/__init__.py)
- [decoders/mdio/pd.py](decoders/mdio/pd.py)
- [irmp/irmp-main-sharedlib.c](irmp/irmp-main-sharedlib.c)
- [irmp/irmp-main-sharedlib.h](irmp/irmp-main-sharedlib.h)

</details>



This document covers the protocol decoders for infrared (IR) remote control signals and wireless communication protocols within libsigrokdecode. These decoders are specialized for analyzing common infrared remote control protocols (like NEC and RC-5), multi-protocol IR detection (IRMP), as well as wireless industrial protocols used in networking and lighting control systems.

For network communication protocols like SPI, I2C, and UART, see [Core Library Architecture](#2) and [Protocol Decoders](#3). For industrial bus protocols, see [Specialized Protocol Decoders](#3.6).

## Infrared Protocol Decoders

Infrared remote control decoders interpret the encoded signals sent by IR remote controls to control consumer electronics and other devices. These decoders reconstruct the commands and addresses from the IR signal's modulated pulses.

### IR Decoder Architecture

```mermaid
graph TD
    subgraph "IR Signal Input"
        RawSignal["Raw IR Signal"]
    end

    subgraph "IR Protocol Decoders"
        NEC["NEC Decoder"]
        RC5["RC-5 Decoder"]
        IRMP["IRMP Multi-Protocol Decoder"]
    end

    subgraph "Output"
        Address["Device Address"]
        Command["Command Code"]
        Protocol["Protocol Type"]
        Flags["Flags (Repeat, Release)"]
        Remote["Remote Control Info"]
    end

    RawSignal --> NEC & RC5 & IRMP
    
    NEC --> |"Decodes"| Address & Command & Remote
    RC5 --> |"Decodes"| Address & Command & Remote
    IRMP --> |"Detects"| Protocol
    IRMP --> |"Decodes"| Address & Command & Flags
    
    class NEC,RC5,IRMP protocol;
```

Sources: [decoders/ir_nec/pd.py:1-301](decoders/ir_nec/pd.py:1-301), [decoders/ir_rc5/pd.py:1-183](decoders/ir_rc5/pd.py:1-183), [decoders/ir_irmp/pd.py:1-140](decoders/ir_irmp/pd.py:1-140)

### NEC Protocol Decoder

The NEC protocol is one of the most common IR remote control protocols, using pulse-distance encoding where the information is encoded in the intervals between pulses.

```mermaid
sequenceDiagram
    participant IR as "IR Signal"
    participant Decoder as "NEC Decoder"
    participant Output as "Annotations"
    
    Note over IR,Decoder: Signal starts with Leader Code
    IR->>Decoder: Leader Code (13.5ms)
    Decoder->>Output: Leader Code Annotation
    
    Note over IR,Decoder: Data transmission (32 bits)
    IR->>Decoder: Address (8 bits)
    Decoder->>Output: Address Annotation
    IR->>Decoder: Address# Inverted (8 bits)
    Decoder->>Output: Address# Annotation
    IR->>Decoder: Command (8 bits)
    Decoder->>Output: Command Annotation
    IR->>Decoder: Command# Inverted (8 bits)
    Decoder->>Output: Command# Annotation
    
    Note over IR,Decoder: Frame ends with Stop Bit
    IR->>Decoder: Stop Bit (562µs)
    Decoder->>Output: Stop Bit Annotation
    Decoder->>Output: Remote Control Identification
```

Key characteristics of the NEC protocol decoder:

- Timing parameters for different parts of the signal (leader code, bits, etc.)
- State machine to track protocol phases (IDLE, ADDRESS, COMMAND, etc.)
- Error checking through inverted address and command verification
- Support for standard and extended formats
- Remote control identification based on address and command

Sources: [decoders/ir_nec/pd.py:20-36](decoders/ir_nec/pd.py:20-36), [decoders/ir_nec/pd.py:262-300](decoders/ir_nec/pd.py:262-300)

### RC-5 Protocol Decoder

The Philips RC-5 protocol uses a different encoding method called Manchester encoding, where each bit is represented by a transition.

```mermaid
graph TD
    subgraph "RC-5 Protocol Structure"
        Start1["Startbit 1"]
        Start2["Startbit 2<br>(or CMD[6]# in extended)"]
        Toggle["Toggle Bit"]
        Address["Address<br>(5 bits)"]
        Command["Command<br>(6 bits in standard,<br>7 bits in extended)"]
    end
    
    Start1 --> Start2 --> Toggle --> Address --> Command
    
    subgraph "State Machine"
        IDLE["IDLE"]
        MID0["MID0"]
        MID1["MID1"]
        START0["START0"]
        START1["START1"]
    end
    
    IDLE -->|"Edge detected"| MID1
    MID1 -->|"Short edge"| START1
    MID1 -->|"Long edge"| MID0
    MID0 -->|"Short edge"| START0
    MID0 -->|"Long edge"| MID1
    START1 -->|"Short edge"| MID1
    START0 -->|"Short edge"| MID0
```

The RC-5 decoder:
- Processes Manchester-encoded signals where each bit takes 1.78ms
- Uses a state machine to track signal phases and bit values
- Supports both standard and extended RC-5 formats
- Decodes system address and command values
- Includes toggle bit detection for key repeat identification

Sources: [decoders/ir_rc5/pd.py:20-183](decoders/ir_rc5/pd.py:20-183)

### IRMP Multi-Protocol Decoder

The IRMP (Infrared Multi Protocol) decoder is a comprehensive solution that can identify and decode signals from a wide variety of IR protocols.

```mermaid
graph TD
    subgraph "IRMP Python Module"
        PDClass["IR_IRMP Decoder Class"]
        IrmpLib["IrmpLibrary Python Class"]
    end
    
    subgraph "IRMP C Shared Library"
        LibModule["libirmp.so/dylib/dll"]
        Instance["irmp_instance"]
        LibAPI["Library API Functions"]
        CoreLogic["IR Protocol Detection Logic"]
    end
    
    PDClass -->|"instantiates"| IrmpLib
    IrmpLib -->|"loads"| LibModule
    IrmpLib -->|"calls API"| LibAPI
    LibAPI -->|"manages"| Instance
    Instance -->|"uses"| CoreLogic
    
    subgraph "Result Data"
        Protocol["Protocol Number/Name"]
        Address["Device Address"]
        Command["Command Code"]
        Flags["Repetition/Release Flags"]
        Timing["Start/End Sample Numbers"]
    end
    
    CoreLogic --> Protocol & Address & Command & Flags & Timing
```

The IRMP decoder system:
- Integrates with a C shared library (libirmp) for efficient protocol detection
- Supports a large number of IR protocols through a unified interface
- Provides thread-safe operation through mutex locking
- Returns comprehensive data including protocol type, address, command, flags, and timing
- Automatically adapts to signal polarity and sampling rate requirements

Sources: [decoders/ir_irmp/pd.py:21-139](decoders/ir_irmp/pd.py:21-139), [decoders/ir_irmp/irmp_library.py:20-168](decoders/ir_irmp/irmp_library.py:20-168), [irmp/irmp-main-sharedlib.h:1-161](irmp/irmp-main-sharedlib.h:1-161), [irmp/irmp-main-sharedlib.c:1-310](irmp/irmp-main-sharedlib.c:1-310)

## Wireless Communication Protocols

Beyond infrared remote controls, libsigrokdecode also supports several specialized wireless and industrial communication protocols.

### MDIO Protocol Decoder

The Management Data Input/Output (MDIO) protocol is used in Ethernet networks for communication between MAC and PHY devices.

```mermaid
graph LR
    subgraph "MDIO Frame Structure"
        Preamble["Preamble<br>(32+ bits of 1)"]
        ST["Start<br>(01 for C22, 00 for C45)"]
        OP["Operation<br>(01=write, 10=read)"]
        PHYAD["PHY Address<br>(5 bits)"]
        REGAD["Register Address<br>(5 bits)"]
        TA["Turnaround<br>(2 bits)"]
        DATA["Data<br>(16 bits)"]
    end
    
    Preamble --> ST --> OP --> PHYAD --> REGAD --> TA --> DATA
    
    subgraph "Decoder States"
        PRE["PRE"]
        ST_State["ST"]
        OP_State["OP"]
        PRTAD["PRTAD"]
        DEVAD["DEVAD"]
        TA_State["TA"]
        DATA_State["DATA"]
    end
    
    PRE --> ST_State --> OP_State --> PRTAD --> DEVAD --> TA_State --> DATA_State
```

The MDIO decoder:
- Processes the bidirectional management interface for Ethernet PHYs
- Supports both Clause 22 (traditional) and Clause 45 (extended) formats
- Decodes frame fields including addresses, operations, and data
- Identifies frame errors and illegal bus states
- Provides detailed annotations of all protocol elements

Sources: [decoders/mdio/pd.py:29-326](decoders/mdio/pd.py:29-326), [decoders/mdio/__init__.py:29-39](decoders/mdio/__init__.py:29-39)

### Lighting Control Protocols

Libsigrokdecode includes decoders for specialized lighting control protocols used in industrial and commercial applications.

```mermaid
graph TD
    subgraph "Lighting Control Protocols"
        DALI["DALI<br>(Digital Addressable Lighting Interface)"]
        DSI["DSI<br>(Digital Serial Interface)"]
    end
    
    subgraph "Common Characteristics"
        Manchester["Manchester/Biphase Encoding"]
        FixedBitrate["Fixed Bitrate"]
        ForwardFrames["Forward/Backward Frames"]
    end
    
    DALI & DSI --> Manchester & FixedBitrate & ForwardFrames
    
    subgraph "DALI Features"
        AddressMode["Individual/Group Addressing"]
        Commands["Extensive Command Set"]
        DeviceTypes["Multiple Device Types"]
        ScenesGroups["Scenes and Groups Support"]
    end
    
    subgraph "DSI Features"
        SimpleDimming["Simple Dimming"]
        LevelControl["Direct Level Control"]
    end
    
    DALI --> AddressMode & Commands & DeviceTypes & ScenesGroups
    DSI --> SimpleDimming & LevelControl
```

#### DALI Protocol Decoder

The Digital Addressable Lighting Interface (DALI) is a protocol for lighting control in commercial buildings.

Key features:
- Supports a wide range of lighting commands including direct level control, scenes, and groups
- Decodes both forward frames (controller to device) and backward frames (device responses)
- Manchester encoded with fixed bitrate (1200 baud)
- Identifies command types, addresses, and data values
- Comprehensive command and extended command decoding

Sources: [decoders/dali/pd.py:20-244](decoders/dali/pd.py:20-244), [decoders/dali/lists.py:20-98](decoders/dali/lists.py:20-98)

#### DSI Protocol Decoder

The Digital Serial Interface (DSI) is a simpler protocol focused on direct lighting control.

Key features:
- Simpler than DALI, primarily for dimming control
- Manchester encoded with fixed bitrate (600 baud)
- Decodes dimming levels as percentage values
- Processes both forward and backward frames

Sources: [decoders/dsi/pd.py:20-158](decoders/dsi/pd.py:20-158)

## Bitrate Detection Utility

A helpful utility for working with serial protocols is the Guess Bitrate decoder, which attempts to determine the bitrate of an unknown signal.

```mermaid
graph TB
    DataLine["Input Data Line"]
    EdgeDetection["Edge Detection"]
    MeasureWidth["Measure Pulse Width"]
    FindMinimum["Find Minimum Width"]
    CalculateRate["Calculate Bitrate"]
    Display["Display Bitrate Estimate"]
    
    DataLine --> EdgeDetection
    EdgeDetection --> MeasureWidth
    MeasureWidth --> FindMinimum
    FindMinimum --> CalculateRate
    CalculateRate --> Display
```

The Guess Bitrate decoder:
- Detects edges on the input signal
- Measures time between transitions
- Identifies the smallest consistent interval (assumed to be one bit time)
- Calculates and displays estimated bitrate
- Continuously updates as more signal is processed
- Useful for determining parameters of unknown IR or serial signals

Sources: [decoders/guess_bitrate/pd.py:20-79](decoders/guess_bitrate/pd.py:20-79)

## Common Implementation Patterns

The infrared and wireless decoders share several common implementation patterns:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| State Machine | Internal state variables transitioning based on input | Tracks protocol phases and decoding progress |
| Timing Parameters | Constants defining pulse/bit durations | Distinguishes protocol elements by their timing |
| Signal Polarity | Configurable option for active-high/active-low | Adapts to different hardware configurations |
| Error Detection | Checksum/redundancy verification | Validates signal integrity |
| Annotation System | Multiple detail levels for the same data | Provides appropriate information at different zoom levels |
| Sample Rate Adaptation | Calculations based on input sample rate | Ensures correct timing interpretation |

Sources: [decoders/ir_nec/pd.py:134-169](decoders/ir_nec/pd.py:134-169), [decoders/ir_rc5/pd.py:59-76](decoders/ir_rc5/pd.py:59-76), [decoders/mdio/pd.py:140-203](decoders/mdio/pd.py:140-203)

## Integration with Libsigrokdecode

All these decoders follow the standard libsigrokdecode plugin architecture, implementing the required methods:

```mermaid
graph TD
    subgraph "Decoder Class Core Methods"
        init["__init__()"]
        reset["reset()"]
        start["start()"]
        metadata["metadata()"]
        decode["decode()"]
    end
    
    subgraph "Input Processing"
        wait["self.wait()"]
        match["self.matched"]
    end
    
    subgraph "Output Generation"
        put["self.put()"]
        register["self.register()"]
    end
    
    init --> reset
    start --> |"registers outputs"| register
    metadata --> |"stores samplerate"| decode
    decode --> wait --> match
    decode --> put
```

Key integration points:
- All decoders extend the `srd.Decoder` class
- They implement the standard decoder lifecycle methods
- They register outputs (typically annotations)
- They process input signals through the `wait()` method
- They emit decoded data through the `put()` method

The IRMP decoder has an additional integration with external C code through Python's ctypes library, providing a bridge to the comprehensive IRMP protocol detection library.

Sources: [decoders/ir_nec/pd.py:48-58](decoders/ir_nec/pd.py:48-58), [decoders/ir_rc5/pd.py:26-57](decoders/ir_rc5/pd.py:26-57), [decoders/ir_irmp/pd.py:31-53](decoders/ir_irmp/pd.py:31-53)

---

# Page: Specialized Protocol Decoders

# Specialized Protocol Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/ds243x/__init__.py](decoders/ds243x/__init__.py)
- [decoders/ds243x/pd.py](decoders/ds243x/pd.py)
- [decoders/eeprom24xx/pd.py](decoders/eeprom24xx/pd.py)
- [decoders/em4100/__init__.py](decoders/em4100/__init__.py)
- [decoders/em4100/pd.py](decoders/em4100/pd.py)
- [decoders/jitter/__init__.py](decoders/jitter/__init__.py)
- [decoders/jitter/pd.py](decoders/jitter/pd.py)
- [decoders/pwm/__init__.py](decoders/pwm/__init__.py)
- [decoders/pwm/pd.py](decoders/pwm/pd.py)
- [decoders/rgb_led_ws281x/__init__.py](decoders/rgb_led_ws281x/__init__.py)
- [decoders/rgb_led_ws281x/pd.py](decoders/rgb_led_ws281x/pd.py)
- [decoders/t55xx/__init__.py](decoders/t55xx/__init__.py)
- [decoders/t55xx/pd.py](decoders/t55xx/pd.py)
- [decoders/usb_power_delivery/__init__.py](decoders/usb_power_delivery/__init__.py)
- [decoders/usb_power_delivery/pd.py](decoders/usb_power_delivery/pd.py)
- [decoders/usb_request/__init__.py](decoders/usb_request/__init__.py)
- [decoders/usb_request/pd.py](decoders/usb_request/pd.py)
- [decoders/wiegand/__init__.py](decoders/wiegand/__init__.py)
- [decoders/wiegand/pd.py](decoders/wiegand/pd.py)

</details>



This document covers specialized protocol decoders in libsigrokdecode that handle specific electronic communication protocols not covered in the standard UART, SPI, and I²C decoder sections. These decoders target unique protocols used in embedded systems, RFID, USB, LED control, and other specialized applications. For information about general decoder architecture, see [Protocol Decoders](#3.0), and for information about stacking decoders, see [Protocol Decoder Stacking](#3.7).

## 1. USB and Power Communication Protocols

Specialized decoders for USB-related protocols that extend beyond standard USB packet decoding.

### 1.1 USB Power Delivery (PD)

The USB Power Delivery decoder processes the USB PD protocol used in USB-C devices to negotiate power requirements. It decodes the Binary Mark Coding modulation used in USB PD communication.

```mermaid
flowchart TD
    Input["Input Signal"] --> BMC["BMC Decoding"]
    BMC --> PacketDetection["Packet Detection\n(SOP/HRST)"]
    PacketDetection --> HeaderDecoding["Header Decoding"]
    HeaderDecoding --> MessageProcessing["Message Processing"]
    MessageProcessing --> |"Control Message"| ControlOutput["Control Message Interpretation"]
    MessageProcessing --> |"Data Message"| DataOutput["Data Message Interpretation"]
    
    subgraph "PD Message Types"
        ControlOutput --> |"Types 0-21"| ControlTypes["GOOD CRC, ACCEPT, REJECT, etc."]
        DataOutput --> |"Types 1-15"| DataTypes["SOURCE CAP, REQUEST, VDM, etc."]
    end
```

Sources: [decoders/usb_power_delivery/pd.py:19-643]()

Key features:
- Decodes USB PD protocol at 600kHz datarate
- Handles both control and data messages
- Interprets vendor-defined messages
- Detects and processes source/sink capabilities and power requests
- Tracks negotiation of power profiles

The decoder handles multiple message types including:
- Power capability advertisement
- Power negotiation requests
- Vendor defined messages
- Control signals (accept, reject, etc.)

### 1.2 USB Request

The USB Request decoder operates on top of the USB packet decoder, interpreting higher-level USB transactions.

```mermaid
flowchart TD
    Packet["USB Packet\nDecoder"] --> USBRequest["USB Request Decoder"]
    
    subgraph "Request Types"
        USBRequest --> SETUP["SETUP Transactions"]
        USBRequest --> BULK["BULK Transfers"]
        USBRequest --> CONTROL["CONTROL Transfers"]
    end
    
    SETUP --> |"Device-to-Host"| IN_Request["IN Request"]
    SETUP --> |"Host-to-Device"| OUT_Request["OUT Request"]
    
    IN_Request --> DataStage["Data Stage"]
    IN_Request --> StatusStage["Status Stage"]
    
    OUT_Request --> DataStage
    OUT_Request --> StatusStage
```

Sources: [decoders/usb_request/pd.py:19-387]()

Features:
- Processes USB transactions and aggregates them into meaningful requests
- Supports SETUP, BULK, and CONTROL transfers
- Provides PCAP-format output for protocol analysis
- Tracks transactions by device address and endpoint
- Interprets transaction stages (setup, data, status)

## 2. Display and Visual Feedback Protocols

Decoders for protocols used in LED control and visual feedback systems.

### 2.1 RGB LED WS281x

Decodes the protocol used by WS281x RGB LED strips, commonly used in DIY electronics and maker projects.

```mermaid
flowchart LR
    subgraph "Protocol Timing"
        BitZero["Bit '0'\n(Short High, Long Low)"]
        BitOne["Bit '1'\n(Long High, Short Low)"]
        Reset["Reset Pulse\n(≥50μs Low)"]
    end
    
    subgraph "LED Components"
        G["Green Component"]
        R["Red Component"]
        B["Blue Component"]
        W["White Component\n(Some Models)"]
    end
    
    DIN["Serial Data Input"] --> TimingDecoder["Timing Decoder"]
    TimingDecoder --> BitDecoder["Bit Decoder"]
    BitDecoder --> ByteDecoder["Byte Decoder"]
    ByteDecoder --> ColorFormat["Color Format Decoder"]
    ColorFormat --> |"Component Detection"| ComponentOutput["RGB/RGBW Output"]
    ComponentOutput --> G
    ComponentOutput --> R
    ComponentOutput --> B
    ComponentOutput --> W
```

Sources: [decoders/rgb_led_ws281x/pd.py:19-199]()

Features:
- Decodes the timing-critical protocol for WS281x LEDs
- Supports various color component orders (RGB, GRB, etc.)
- Handles both RGB and RGBW formats
- Detects reset pulses for frame synchronization
- Customizable timing parameters

### 2.2 Pulse Width Modulation (PWM)

Decodes pulse width modulation signals commonly used for motor control, LED brightness, and similar analog-level control applications.

```mermaid
flowchart TD
    Input["PWM Input Signal"] --> EdgeDetection["Edge Detection"]
    EdgeDetection --> PeriodMeasurement["Period Measurement"]
    EdgeDetection --> DutyCycleMeasurement["Duty Cycle Measurement"]
    
    PeriodMeasurement --> FrequencyCalculation["Frequency Calculation"]
    DutyCycleMeasurement --> RatioCalculation["Duty Cycle Ratio"]
    
    FrequencyCalculation --> Output["Annotations\n- Frequency\n- Period\n- Duty Cycle"]
    RatioCalculation --> Output
```

Sources: [decoders/pwm/pd.py:19-168]()

Features:
- Calculates duty cycle percentage
- Measures signal period
- Computes PWM frequency
- Supports both active-high and active-low polarity
- Handles a wide range of frequencies

## 3. RFID and Access Control Protocols

Decoders for RFID tags and access control systems.

### 3.1 EM4100

Decodes the EM4100 RFID protocol used in proximity cards and tags.

```mermaid
flowchart TD
    RFSignal["RF Signal\n(100-150kHz)"] --> Decoder["EM4100 Decoder"]
    
    subgraph "EM4100 Structure"
        Header["9-bit Header"]
        Data["32-bit Data\n(8 nibbles)"]
        Parity["Row & Column Parity"]
        Trailer["Stop Bit"]
    end
    
    Decoder --> Manchester["Manchester Decoding"]
    Manchester --> |"Bit Detection"| BitStream["Bit Stream"]
    BitStream --> Structure["Protocol Structure Detection"]
    Structure --> Header
    Structure --> Data
    Structure --> Parity
    Structure --> Trailer
    Data --> TagID["Tag ID Output"]
```

Sources: [decoders/em4100/pd.py:19-239]()

Features:
- Manchester/biphase decoding at 100-150kHz
- Configurable polarity
- Customizable data rate settings
- Parity bit verification
- Tag ID extraction and display

### 3.2 T55xx

Decodes the T55xx protocol used in writable/programmable RFID transponders.

```mermaid
flowchart TD
    Input["RF Signal"] --> GapDetector["Gap Detector"]
    GapDetector --> StartGap["Start Gap Detection"]
    GapDetector --> WriteGap["Write Gap Detection"]
    
    WriteGap --> BitDecoder["Bit Decoder"]
    BitDecoder --> |"0"| BitZero["Bit '0'\n(16-31 cycles)"]
    BitDecoder --> |"1"| BitOne["Bit '1'\n(48-63 cycles)"]
    
    BitZero --> FieldParser["Field Parser"]
    BitOne --> FieldParser
    
    FieldParser --> Opcode["Opcode Field"]
    FieldParser --> Password["Password Field"]
    FieldParser --> Lock["Lock Bit"]
    FieldParser --> Data["Data Field"]
    FieldParser --> Address["Address Field"]
```

Sources: [decoders/t55xx/pd.py:19-327]()

Features:
- Pulse interval coding decoding
- Detects programming and standard read modes
- Configuration register decoding
- Password and lock bit detection
- Optional EM4100 compatibility detection

### 3.3 Wiegand Interface

Decodes the Wiegand protocol commonly used in access control systems.

```mermaid
flowchart LR
    D0["D0 Line"] --> EdgeDetect0["Edge Detection"]
    D1["D1 Line"] --> EdgeDetect1["Edge Detection"]
    
    EdgeDetect0 --> |"D0 Active"| BitDecoder["Bit Decoder"]
    EdgeDetect1 --> |"D1 Active"| BitDecoder
    
    BitDecoder --> |"D0 Active"| Bit0["Bit '0'"]
    BitDecoder --> |"D1 Active"| Bit1["Bit '1'"]
    
    Bit0 --> BitStream["Bit Stream"]
    Bit1 --> BitStream
    
    BitStream --> |"Accumulate"| CardData["Card Data"]
```

Sources: [decoders/wiegand/pd.py:19-149]()

Features:
- Two-wire interface decoding (D0/D1)
- Configurable active level
- Adjustable bit width timing
- State machine for stream processing
- Error detection for invalid states

## 4. Memory and Storage Protocols

Decoders for memory devices and storage protocols.

### 4.1 DS243x 1-Wire EEPROM

Decodes the protocol for Maxim DS2432/DS2433, which are 1-Wire EEPROM devices.

```mermaid
flowchart TD
    OneWire["1-Wire Network\nDecoder"] --> DS243x["DS243x Decoder"]
    
    subgraph "Commands"
        Write["Write Scratchpad"]
        Read["Read Scratchpad"]
        Copy["Copy Scratchpad"]
        ReadMem["Read Memory"]
        Secret["Load/Compute Secret\n(DS2432 only)"]
    end
    
    DS243x --> |"Command Decoding"| CommandDecoder["Command Decoder"]
    CommandDecoder --> Write
    CommandDecoder --> Read
    CommandDecoder --> Copy
    CommandDecoder --> ReadMem
    CommandDecoder --> Secret
    
    Write --> CRC["CRC Validation"]
    Read --> CRC
    ReadMem --> Output["Memory Data Output"]
```

Sources: [decoders/ds243x/pd.py:19-271]()

Features:
- Built on top of the 1-Wire network decoder
- Command interpretation for EEPROM operations
- CRC validation for data integrity
- Support for DS2432-specific security features
- Memory data extraction and display

### 4.2 24xx EEPROM

Decodes the protocol for 24xx series I²C EEPROMs from various manufacturers.

```mermaid
flowchart TD
    I2C["I²C Bus\nDecoder"] --> EEPROM24xx["24xx EEPROM Decoder"]
    
    subgraph "Operations"
        ByteWrite["Byte Write"]
        PageWrite["Page Write"]
        CurrentRead["Current Address Read"]
        RandomRead["Random Read"]
        SequentialRead["Sequential Read"]
        AckPolling["Acknowledge Polling"]
    end
    
    EEPROM24xx --> |"Decode"| ControlWord["Control Word\n(Chip Select + R/W)"]
    EEPROM24xx --> |"Decode"| WordAddr["Word Address"]
    EEPROM24xx --> |"Decode"| Data["Data Bytes"]
    
    ControlWord --> OperationDetector["Operation Detector"]
    WordAddr --> OperationDetector
    Data --> OperationDetector
    
    OperationDetector --> ByteWrite
    OperationDetector --> PageWrite
    OperationDetector --> CurrentRead
    OperationDetector --> RandomRead
    OperationDetector --> SequentialRead
    OperationDetector --> AckPolling
```

Sources: [decoders/eeprom24xx/pd.py:19-444]()

Features:
- Built on top of the I²C decoder
- Supports various 24xx models (different sizes/addresses)
- Detects read and write operations
- Page boundary violation detection
- Operation type annotation

## 5. Timing and Analysis Decoders

Decoders focused on timing measurement and signal analysis.

### 5.1 Jitter Analyzer

Measures timing jitter between two digital signals, useful for clock and signal integrity analysis.

```mermaid
flowchart TD
    ClockSignal["Clock Signal"] --> EdgeDetector1["Clock Edge Detector"]
    ResultingSignal["Resulting Signal"] --> EdgeDetector2["Signal Edge Detector"]
    
    EdgeDetector1 --> |"Clock Edge"| TimeMeasurement["Time Measurement"]
    EdgeDetector2 --> |"Signal Edge"| TimeMeasurement
    
    TimeMeasurement --> |"Calculate Delay"| JitterOutput["Jitter Value"]
    
    subgraph "Error Detection"
        TimeMeasurement --> |"Missing Clock"| ClockMiss["Clock Miss"]
        TimeMeasurement --> |"Missing Signal"| SignalMiss["Signal Miss"]
    end
    
    JitterOutput --> |"Format"| Annotations["Annotations\n- Time Values\n- ASCII Float Output"]
```

Sources: [decoders/jitter/pd.py:19-199]()

Features:
- Measures timing between clock and resulting signal edges
- Configurable edge polarity (rising, falling, both)
- Detects missed clock or signal transitions
- Outputs jitter values as annotations and binary data
- Provides statistical data through metadata output

## Summary of Specialized Decoders

The specialized protocol decoders in libsigrokdecode extend its capabilities beyond common communication bus protocols to handle a wide range of application-specific protocols. These decoders are implemented as Python classes that inherit from the base `srd.Decoder` class, following the standard decoder architecture.

| Protocol Category | Decoders | Key Applications |
|-------------------|----------|------------------|
| USB & Power | USB PD, USB Request | Power negotiation, USB transactions |
| Display & Visual | RGB LED WS281x, PWM | LED control, analog level control |
| RFID & Access | EM4100, T55xx, Wiegand | Security badges, access control |
| Memory & Storage | DS243x, 24xx EEPROM | Embedded storage, configuration memory |
| Timing Analysis | Jitter | Signal integrity, timing measurement |

```mermaid
flowchart TD
    Base["srd.Decoder Base Class"] --> USBPD["USB Power Delivery"]
    Base --> WS281x["RGB LED WS281x"]
    Base --> PWM["Pulse Width Modulation"]
    Base --> USBReq["USB Request"]
    Base --> Jitter["Jitter Analyzer"]
    Base --> EM4100["EM4100 RFID"]
    Base --> EEPROM24["24xx EEPROM"]
    Base --> Wiegand["Wiegand Interface"]
    Base --> DS243x["DS243x 1-Wire EEPROM"]
    Base --> T55xx["T55xx RFID"]
    
    subgraph "Core System Integration"
        PySigrok["sigrokdecode Python Module"]
        Base --> |"uses"| PySigrok
        PySigrok --> |"provides"| DataOutput["Protocol-specific\nOutput Formats"]
    end
```

Each specialized decoder follows a common pattern:
1. Register with the decoder framework via `api_version` and `id` attributes
2. Define input/output formats and channel requirements
3. Implement the decode logic in the `decode()` method
4. Process the incoming signal using state machines or pattern recognition
5. Generate protocol-specific annotations and binary output

These decoders can be used independently or combined with other decoders through stacking, allowing for complex protocol analysis workflows.

Sources: [decoders/usb_power_delivery/pd.py](), [decoders/rgb_led_ws281x/pd.py](), [decoders/pwm/pd.py](), [decoders/usb_request/pd.py](), [decoders/jitter/pd.py](), [decoders/em4100/pd.py](), [decoders/eeprom24xx/pd.py](), [decoders/wiegand/pd.py](), [decoders/ds243x/pd.py](), [decoders/t55xx/pd.py]()

---

# Page: Protocol Decoder Stacking

# Protocol Decoder Stacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/can/pd.py](decoders/can/pd.py)
- [decoders/i2c/pd.py](decoders/i2c/pd.py)
- [decoders/i2cfilter/pd.py](decoders/i2cfilter/pd.py)
- [decoders/i2s/pd.py](decoders/i2s/pd.py)
- [decoders/jtag/pd.py](decoders/jtag/pd.py)
- [decoders/onewire_link/pd.py](decoders/onewire_link/pd.py)
- [decoders/parallel/pd.py](decoders/parallel/pd.py)
- [decoders/spi/pd.py](decoders/spi/pd.py)
- [decoders/tlc5620/pd.py](decoders/tlc5620/pd.py)
- [decoders/uart/pd.py](decoders/uart/pd.py)
- [decoders/usb_packet/pd.py](decoders/usb_packet/pd.py)
- [decoders/usb_signalling/pd.py](decoders/usb_signalling/pd.py)
- [instance.c](instance.c)
- [libsigrokdecode-internal.h](libsigrokdecode-internal.h)
- [libsigrokdecode.h](libsigrokdecode.h)
- [session.c](session.c)
- [type_decoder.c](type_decoder.c)

</details>



Protocol Decoder Stacking is a powerful feature in libsigrokdecode that allows outputs from one protocol decoder to be fed as inputs to another, creating processing pipelines that transform low-level signal data into high-level protocol information. This page explains how the stacking mechanism works, how to use it, and provides examples of common stacking patterns.

For information about creating new protocol decoders, see [Writing and Testing Protocol Decoders](#4.1).

## Overview of Decoder Stacking

Protocol decoder stacking enables the creation of multi-layer protocol analysis pipelines where:

1. Low-level protocol decoders (like UART, SPI, I2C) interpret raw logic samples
2. Higher-level protocol decoders consume the outputs of these low-level decoders 
3. Each decoder in the stack further abstracts and interprets the data

This approach mirrors how protocols themselves are layered in real-world systems, with each layer building upon the layer beneath it.

```mermaid
graph TD
    subgraph "Protocol Decoder Stack"
        Raw["Raw Logic Samples"] --> BaseDecoder["Base Protocol Decoder\n(UART, SPI, I2C, etc.)"]
        BaseDecoder --> MidDecoder["Mid-level Protocol Decoder\n(e.g., MIDI over UART)"]
        MidDecoder --> HighDecoder["High-level Protocol Decoder\n(e.g., Application-specific)"]
    end
    
    subgraph "Output Types"
        BaseDecoder --> |"PYTHON/BINARY"| MidDecoder
        MidDecoder --> |"PYTHON/BINARY"| HighDecoder
        HighDecoder --> FinalOutput["Final Decoded Output"]
    end
    
    style Raw fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BaseDecoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MidDecoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style HighDecoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style FinalOutput fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [instance.c:508-565](), [type_decoder.c:399-562]()

## How Decoder Stacking Works

### Technical Implementation

The stacking mechanism is implemented through a linked list structure where each decoder instance can have references to one or more "next decoders" that receive its output. When a decoder processes data, it can send the results to these stacked decoders.

```mermaid
classDiagram
    class srd_decoder_inst {
        +struct srd_decoder *decoder
        +void *py_inst
        +char *inst_id
        +GSList *pd_output
        +GSList *next_di
        +process()
        +put()
    }
    
    srd_decoder_inst "1" --> "0..*" srd_decoder_inst : next_di
    
    class srd_session {
        +GSList *di_list
        +GSList *callbacks
    }
    
    srd_session "1" --> "1..*" srd_decoder_inst : di_list
```

Sources: [instance.c:508-565](), [libsigrokdecode.h:250-307]()

### Data Flow Between Decoders

When a decoder instance processes data, it can send various types of output:

1. **Python objects**: Custom data structures passed between decoders
2. **Annotations**: Human-readable text for display
3. **Binary data**: Raw binary output
4. **Logic data**: Generated logic signals
5. **Metadata**: Additional information about the decoded data

The `put()` method in each decoder is responsible for sending these outputs to stacked decoders or callbacks.

```mermaid
sequenceDiagram
    participant FE as Frontend
    participant PD1 as Base Decoder
    participant PD2 as Stacked Decoder
    
    FE->>PD1: srd_session_send(samples)
    activate PD1
    PD1->>PD1: decode()
    PD1->>PD2: self.put(OUTPUT_PYTHON, data)
    activate PD2
    PD2->>PD2: decode()
    deactivate PD2
    deactivate PD1
```

Sources: [type_decoder.c:399-562](), [decoders/uart/pd.py:173-197](), [decoders/spi/pd.py:156-196]()

## Creating Decoder Stacks

### API for Stacking Decoders

The primary function for stacking decoders is `srd_inst_stack()`, which takes a session and two decoder instances as parameters:

```c
int srd_inst_stack(struct srd_session *sess,
                  struct srd_decoder_inst *di_bottom,
                  struct srd_decoder_inst *di_top);
```

This function stacks `di_top` on top of `di_bottom`, allowing data to flow from the bottom decoder to the top decoder.

Sources: [instance.c:508-565]()

### Protocol Decoder Output Types

For stacking to work, decoders need to define their input and output types. This is done in the decoder class definition:

```python
class Decoder(srd.Decoder):
    # ...
    inputs = ['uart']  # This decoder accepts UART data
    outputs = ['midi']  # This decoder outputs MIDI data
    # ...
```

The mechanism that passes data from one decoder to others is implemented in the `Decoder_put()` function, which handles different output types:

```mermaid
flowchart TD
    Start["Decoder.put() called"] --> CheckType["Check output type"]
    CheckType --> |"SRD_OUTPUT_PYTHON"| Python["Process Python output"]
    CheckType --> |"SRD_OUTPUT_ANN"| Ann["Process Annotation"]
    CheckType --> |"SRD_OUTPUT_BINARY"| Bin["Process Binary data"]
    CheckType --> |"SRD_OUTPUT_LOGIC"| Logic["Process Logic data"]
    CheckType --> |"SRD_OUTPUT_META"| Meta["Process Metadata"]
    
    Python --> FindNext["Find next decoder instances"]
    FindNext --> CallDecode["Call next_di.decode(data)"]
    
    Ann --> Callbacks["Send to callbacks"]
    Bin --> Callbacks
    Logic --> Callbacks
    Meta --> Callbacks
```

Sources: [type_decoder.c:399-562](), [libsigrokdecode.h:132-138]()

## Common Stacking Patterns

### UART-based Stacks

UART is a common base protocol for many higher-level protocols. A typical stacking pattern is:

```mermaid
graph LR
    Logic["Logic Analyzer\nSamples"] --> UART["UART Decoder"]
    UART --> |"Bytes"| Protocol["Protocol-specific Decoder\n(MIDI, Modbus, etc.)"]
    
    subgraph "Example UART Stack"
        UART --> MIDI["MIDI Decoder"]
        UART --> Modbus["Modbus RTU Decoder"]
    end
    
    style Logic fill:#f9f9f9,stroke:#333,stroke-width:1px
    style UART fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Protocol fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MIDI fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Modbus fill:#f9f9f9,stroke:#333,stroke-width:1px
```

In the UART decoder, Python output data is formatted as:

```
['DATA', <rxtx>, <data_value>]
```

Where:
- `<rxtx>` indicates whether it's RX (0) or TX (1) data
- `<data_value>` is the actual byte value

Sources: [decoders/uart/pd.py:20-49](), [decoders/uart/pd.py:334-345]()

### SPI-based Stacks

SPI is another common base protocol. A typical stacking pattern is:

```mermaid
graph LR
    Logic["Logic Analyzer\nSamples"] --> SPI["SPI Decoder"]
    SPI --> |"MOSI/MISO data"| Protocol["Protocol-specific Decoder"]
    
    subgraph "Example SPI Stack"
        SPI --> SDCard["SD Card Decoder"]
        SPI --> Flash["SPI Flash Decoder"]
    end
    
    style Logic fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SPI fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Protocol fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SDCard fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Flash fill:#f9f9f9,stroke:#333,stroke-width:1px
```

The SPI decoder outputs Python data in the format:

```
['DATA', <mosi_data>, <miso_data>]
```

Where:
- `<mosi_data>` is the data sent from master to slave
- `<miso_data>` is the data sent from slave to master

Sources: [decoders/spi/pd.py:20-61](), [decoders/spi/pd.py:175-176]()

### I2C-based Stacks

I2C is also commonly used as a base protocol:

```mermaid
graph LR
    Logic["Logic Analyzer\nSamples"] --> I2C["I2C Decoder"]
    I2C --> |"Address/Data"| Protocol["Protocol-specific Decoder"]
    
    subgraph "Example I2C Stack"
        I2C --> EEPROM["EEPROM Decoder"]
        I2C --> Sensor["Sensor Decoder"]
    end
    
    style Logic fill:#f9f9f9,stroke:#333,stroke-width:1px
    style I2C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Protocol fill:#f9f9f9,stroke:#333,stroke-width:1px
    style EEPROM fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Sensor fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [decoders/i2c/pd.py:20-54]()

## Dealing with Stacked Decoder Data

### Converting Between Data Types

The core library provides functions to convert between different data types when passing data between decoders:

- `convert_annotation()`: Converts Python objects to annotation data
- `convert_binary()`: Converts Python objects to binary data
- `convert_logic()`: Converts Python objects to logic data
- `convert_meta()`: Converts Python objects to metadata

These functions handle the proper conversion of data types and ensure that they can be properly processed by the next decoder in the stack.

Sources: [type_decoder.c:48-397]()

### Finding Stacked Decoder Instances

When a decoder needs to send data to stacked decoders, it uses the `srd_inst_find_by_obj()` function to find the relevant decoder instance:

```c
static inline struct srd_decoder_inst *srd_inst_find_by_obj(
        const GSList *stack, const PyObject *obj)
{
    struct srd_decoder_inst *di;
    struct srd_session *sess;
    GSList *l;

    /* Performance shortcut: Handle the most common case first. */
    sess = sessions->data;
    di = sess->di_list->data;
    if (di->py_inst == obj)
        return di;

    di = NULL;
    for (l = sessions; di == NULL && l != NULL; l = l->next) {
        sess = l->data;
        di = srd_sess_inst_find_by_obj(sess, stack, obj);
    }

    return di;
}
```

Sources: [type_decoder.c:330-350]()

## Example: How Data Flows Through a Stack

Let's explore a complete example of data flowing through a UART → MIDI decoder stack:

```mermaid
sequenceDiagram
    participant Logic as Logic Analyzer
    participant UART as UART Decoder
    participant MIDI as MIDI Decoder
    participant UI as User Interface

    Logic->>UART: Raw samples
    activate UART
    Note over UART: Decodes UART frames
    UART->>UART: Converts samples to bytes
    UART->>MIDI: Sends bytes via OUTPUT_PYTHON
    deactivate UART
    activate MIDI
    Note over MIDI: Interprets bytes as MIDI messages
    MIDI->>MIDI: Processes MIDI protocol
    MIDI->>UI: Outputs MIDI message annotations
    deactivate MIDI
```

1. The UART decoder receives raw logic samples from the analyzer
2. It decodes these into UART frames and extracts bytes
3. The bytes are sent to the MIDI decoder using `self.put(self.out_python, ['DATA', rxtx, data])`
4. The MIDI decoder receives these bytes via its `decode()` method
5. It processes the bytes according to the MIDI protocol
6. The MIDI decoder outputs annotations for display

Sources: [decoders/uart/pd.py:334-345](), [type_decoder.c:399-562]()

## Best Practices for Stacked Decoders

When creating or using stacked decoders, consider these best practices:

1. **Document I/O formats**: Each decoder should clearly document its output format to facilitate stacking.

2. **Match input/output types**: When stacking decoders, ensure that the output type of the base decoder matches the input type expected by the stacked decoder.

3. **Error handling**: Stacked decoders should handle cases where the underlying decoder produces incomplete or erroneous data.

4. **Performance considerations**: Be aware that deeply stacked decoders can impact performance, as each decoder in the stack adds processing overhead.

5. **State management**: Stacked decoders should maintain their state independently and not rely on the state of underlying decoders.

Sources: [instance.c:508-565](), [type_decoder.c:399-562]()

## Debugging Stacked Decoders

When debugging issues with stacked decoders, you can:

1. Enable debug output to see the data flow between decoders
2. Check if the output format of the base decoder matches what the stacked decoder expects
3. Verify that the decoders are properly connected in the stack
4. Test each decoder individually before stacking them

Sources: [instance.c:508-565](), [type_decoder.c:399-562]()

## Implementation Details

### Stacking Function

The core function that implements decoder stacking is `srd_inst_stack()`:

```c
SRD_API int srd_inst_stack(struct srd_session *sess,
        struct srd_decoder_inst *di_bottom,
        struct srd_decoder_inst *di_top)
{
    if (!sess)
        return SRD_ERR_ARG;

    if (!di_bottom || !di_top) {
        srd_err("Invalid from/to instance pair.");
        return SRD_ERR_ARG;
    }

    if (g_slist_find(sess->di_list, di_top)) {
        /* Remove from the unstacked list. */
        sess->di_list = g_slist_remove(sess->di_list, di_top);
    }

    /*
     * Check if there's at least one matching input/output pair
     * for the stacked PDs. We warn if that's not the case, but it's
     * not a hard error for the time being.
     */
    gboolean at_least_one_match = FALSE;
    for (GSList *out = di_bottom->decoder->outputs; out; out = out->next) {
        const char *o = out->data;
        for (GSList *in = di_top->decoder->inputs; in; in = in->next) {
            const char *i = in->data;
            if (!strcmp(o, i)) {
                at_least_one_match = TRUE;
                break;
            }
        }
    }

    /* Stack on top of source di. */
    di_bottom->next_di = g_slist_append(di_bottom->next_di, di_top);

    return SRD_OK;
}
```

Sources: [instance.c:508-565]()

### Data Passing Mechanism

The core mechanism for passing data between stacked decoders is in the `Decoder_put` function, particularly the `SRD_OUTPUT_PYTHON` case:

```c
case SRD_OUTPUT_PYTHON:
    for (l = di->next_di; l; l = l->next) {
        next_di = l->data;
        srd_spew("Instance %s put %" PRIu64 "-%" PRIu64 " %s "
             "on oid %d (%s) to instance %s.", di->inst_id,
             start_sample,
             end_sample, output_type_name(pdo->output_type),
             output_id, pdo->proto_id, next_di->inst_id);
        py_res = PyObject_CallMethod(next_di->py_inst, "decode",
            "KKO", start_sample, end_sample, py_data);
        if (!py_res) {
            srd_exception_catch("Calling %s decode() failed",
                        next_di->inst_id);
        }
        Py_XDECREF(py_res);
    }
```

Sources: [type_decoder.c:477-492]()

## Conclusion

Protocol Decoder Stacking is a powerful feature that enables complex, multi-layered protocol analysis. By understanding how decoders can be stacked and how data flows between them, you can effectively analyze complex protocols and create custom stacking arrangements to suit your specific needs.

For information on creating your own protocol decoders that can participate in stacking, refer to [Writing and Testing Protocol Decoders](#4.1).

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/lib.h](tests/lib.h)

</details>



This page provides a comprehensive guide for developers who want to work on libsigrokdecode itself, covering both development setup and testing procedures. For specific information about writing and testing protocol decoders, see [Writing and Testing Protocol Decoders](#4.1). For contribution guidelines, see [Contributing Guidelines](#4.2).

## Development Environment Setup

Setting up a proper development environment is crucial for working effectively with libsigrokdecode. The project uses a standard autotools-based build system with specific dependencies related to signal processing and Python integration.

### Prerequisites

Before starting development on libsigrokdecode, you'll need the following components:

- C compiler (GCC or Clang)
- Python development files (Python 3.x)
- Autotools (autoconf, automake, libtool)
- pkg-config
- Check library (for testing)
- Git (for version control)

### Build Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Run ./autogen.sh"]
    C --> D["Run ./configure with Development Options"]
    D --> E["Run make"]
    E --> F["Run make check"]
    F --> G["Development Ready"]
    
    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
```

The typical workflow for setting up a development environment involves:

1. Cloning the repository: `git clone https://github.com/sigrokproject/libsigrokdecode.git`
2. Running `./autogen.sh` to generate the configure script
3. Running `./configure` with appropriate development flags (e.g., `--enable-debug`)
4. Building the library with `make`
5. Running the test suite with `make check`

For development, we recommend using these configure options:
- `--enable-debug`: Enables debug symbols and debug output
- `--disable-shared`: Builds static libraries for easier debugging
- `--enable-warnings`: Enables additional compiler warnings

Sources: [tests/lib.h:23-24]()

## Testing Architecture

The libsigrokdecode testing framework uses the Check unit testing framework for C. Tests are organized into suites that correspond to the major components of the library.

### Test Suite Organization

```mermaid
flowchart LR
    subgraph "Test Suite Structure"
        MainTest["main test runner"] --> CoreSuite["suite_core()"]
        MainTest --> DecoderSuite["suite_decoder()"]
        MainTest --> InstanceSuite["suite_inst()"]
        MainTest --> SessionSuite["suite_session()"]
        
        CoreSuite --> CoreTests["Core library tests"]
        DecoderSuite --> DecoderTests["Decoder management tests"]
        InstanceSuite --> InstanceTests["Instance handling tests"]
        SessionSuite --> SessionTests["Session handling tests"]
    end
    
    subgraph "Test Fixture"
        Setup["srdtest_setup()"] --- Test["Individual Test"]
        Test --- Teardown["srdtest_teardown()"]
    end
```

The testing architecture consists of four main test suites:

1. **Core Suite**: Tests the fundamental functionality of the library, including initialization, error handling, and versioning.
2. **Decoder Suite**: Tests the decoder management functionality, including loading, listing, and unloading protocol decoders.
3. **Instance Suite**: Tests the creation and configuration of decoder instances.
4. **Session Suite**: Tests the session management functionality, including data handling and processing.

Each test uses the `srdtest_setup()` and `srdtest_teardown()` functions to ensure a clean test environment.

Sources: [tests/lib.h:26-29]()

### Testing Methodology

The testing system follows a standard unit testing approach, with these key components:

1. **Test Fixtures**: Setup and teardown functions that prepare the environment for each test
2. **Test Cases**: Individual test functions that verify specific aspects of functionality
3. **Test Suites**: Collections of related test cases
4. **Test Runner**: The main program that executes all test suites

Tests are designed to verify:
- Correct behavior under normal conditions
- Proper error handling for invalid inputs
- Memory management and resource cleanup
- API consistency

Sources: [tests/lib.h:23-29]()

## Development Workflow

The development workflow for libsigrokdecode follows standard open-source practices with an emphasis on test-driven development.

```mermaid
flowchart TD
    Issue["Identify Issue/Feature"] --> Fork["Fork Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Tests["Write Tests"]
    Tests --> Implement["Implement Feature/Fix"]
    Implement --> RunTests["Run Tests"]
    RunTests -->|Fail| Revise["Revise Implementation"]
    Revise --> RunTests
    RunTests -->|Pass| PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review -->|Changes Requested| Revise
    Review -->|Approved| Merge["Merge to Main"]
```

### Code-to-Test Relationship

The following diagram illustrates how the test files correspond to the core library components:

```mermaid
flowchart LR
    subgraph "Library Code"
        Core["libsigrokdecode core (srd.c)"]
        DecoderMgmt["Decoder management (decoder.c)"]
        InstanceMgmt["Instance handling (instance.c)"]
        SessionMgmt["Session handling (session.c)"]
    end
    
    subgraph "Test Code"
        CoreTest["test_core.c"]
        DecoderTest["test_decoder.c"]
        InstTest["test_inst.c"]
        SessionTest["test_session.c"]
    end
    
    Core --- CoreTest
    DecoderMgmt --- DecoderTest
    InstanceMgmt --- InstTest
    SessionMgmt --- SessionTest
```

This parallel structure ensures comprehensive test coverage for all major components of the library.

Sources: [tests/lib.h:26-29]()

## Debugging Techniques

Effective debugging is essential for development. Here are the recommended approaches for debugging libsigrokdecode:

### Using Debug Output

The library includes a comprehensive logging system that can be enabled with the `--enable-debug` configure option. This generates detailed debug output that can help pinpoint issues.

### Using GDB for Debugging

For deep debugging, GDB can be used effectively:

1. Build with debug symbols: `./configure --enable-debug CFLAGS="-g -O0"`
2. Run the test suite under GDB: `gdb --args make check`
3. Or run a specific test: `gdb --args tests/check_decoder`

### Debugging Python Integration Issues

When debugging Python integration issues, these techniques are helpful:

1. Setting `PYTHONVERBOSE=1` environment variable
2. Using Python's traceback module to get more detailed error information
3. Adding debug print statements in Python decoders

## Performance Optimization

When optimizing libsigrokdecode performance, focus on these areas:

| Component | Optimization Focus | Tools |
|-----------|-------------------|-------|
| C Core | Memory allocation and pointer handling | Valgrind, callgrind |
| Python Interface | Minimizing data conversion overhead | cProfile, Python performance timers |
| Protocol Decoders | Efficient algorithms in decoder implementation | Python profilers |
| Data Processing | Buffer handling and memory footprint | Memory profilers |

### Memory Management Guidelines

Memory management is critical in libsigrokdecode due to its need to process large amounts of signal data:

1. Avoid unnecessary memory allocations and copies
2. Use appropriate data structures for the task at hand
3. Release resources promptly after use
4. Verify memory handling with Valgrind

## Continuous Integration

The project uses continuous integration to ensure code quality:

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI System"]
    CI --> Build["Build on Multiple Platforms"]
    Build --> UnitTests["Run Unit Tests"]
    UnitTests --> CoverageScan["Code Coverage Scan"]
    UnitTests --> StaticAnalysis["Static Analysis"]
    CoverageScan --> Results["Report Results"]
    StaticAnalysis --> Results
    Results -->|Pass| Approval["Ready for Review"]
    Results -->|Fail| FixIssues["Fix Issues"]
    FixIssues --> PR
```

The CI system helps catch issues early by:
- Building on multiple platforms (Linux, macOS, Windows)
- Running the full test suite
- Performing static analysis
- Tracking test coverage

## Documentation Standards

Documentation is an integral part of the development process:

1. **Code Documentation**: All public API functions should have comprehensive comments
2. **Internal Documentation**: Complex functions and algorithms should be explained
3. **Wiki Documentation**: System-level documentation should be maintained in the wiki
4. **Development Notes**: Changes that affect the development process should be documented

## Conclusion

Developing and testing libsigrokdecode requires understanding both the C core library and the Python integration. By following the guidelines in this document, developers can effectively contribute to the project while maintaining its reliability and performance.

For specific information about writing protocol decoders, refer to [Writing and Testing Protocol Decoders](#4.1). For guidance on contributing to the project, see [Contributing Guidelines](#4.2).

Sources: [tests/lib.h:20-31]()

---

# Page: Writing and Testing Protocol Decoders

# Writing and Testing Protocol Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decoders/am230x/__init__.py](decoders/am230x/__init__.py)
- [decoders/am230x/pd.py](decoders/am230x/pd.py)
- [decoders/can/pd.py](decoders/can/pd.py)
- [decoders/edid/pd.py](decoders/edid/pd.py)
- [decoders/i2c/pd.py](decoders/i2c/pd.py)
- [decoders/i2cfilter/pd.py](decoders/i2cfilter/pd.py)
- [decoders/i2s/pd.py](decoders/i2s/pd.py)
- [decoders/jtag/pd.py](decoders/jtag/pd.py)
- [decoders/onewire_link/pd.py](decoders/onewire_link/pd.py)
- [decoders/parallel/pd.py](decoders/parallel/pd.py)
- [decoders/spdif/__init__.py](decoders/spdif/__init__.py)
- [decoders/spdif/pd.py](decoders/spdif/pd.py)
- [decoders/spi/pd.py](decoders/spi/pd.py)
- [decoders/timing/__init__.py](decoders/timing/__init__.py)
- [decoders/timing/pd.py](decoders/timing/pd.py)
- [decoders/tlc5620/pd.py](decoders/tlc5620/pd.py)
- [decoders/uart/pd.py](decoders/uart/pd.py)
- [decoders/usb_packet/pd.py](decoders/usb_packet/pd.py)
- [decoders/usb_signalling/pd.py](decoders/usb_signalling/pd.py)
- [decoders/xfp/pd.py](decoders/xfp/pd.py)
- [tests/lib.h](tests/lib.h)

</details>



This page provides a comprehensive guide for developing and testing protocol decoders within the libsigrokdecode framework. Protocol decoders are Python classes that analyze signal data from logic analyzers to decode communication protocols such as UART, SPI, I2C, and many others.

## Protocol Decoder Architecture Overview

```mermaid
graph TD
    subgraph "Protocol Decoder Structure"
        BaseClass["srd.Decoder Base Class"] --> |"Inherits From"| ProtocolDecoder["Custom Protocol Decoder"]
        
        ProtocolDecoder --> Attributes["Required Attributes:
                                        - api_version
                                        - id
                                        - name
                                        - longname
                                        - desc
                                        - license
                                        - inputs
                                        - outputs
                                        - tags
                                        - channels
                                        - annotations"]
        
        ProtocolDecoder --> Methods["Required Methods:
                                    - __init__()
                                    - reset()
                                    - start()
                                    - decode()
                                    Optional:
                                    - metadata()"]
                                    
        ProtocolDecoder --> DataProcessing["Signal Processing Logic:
                                          - State Machine
                                          - wait() for signals
                                          - put() annotations"]
    end
```

Sources: [decoders/uart/pd.py:94-135]()), [decoders/spi/pd.py:76-127]()), [decoders/i2c/pd.py:69-110](), [decoders/can/pd.py:30-72]()

## Creating a New Protocol Decoder

### Directory Structure

To create a new protocol decoder, you need to create a directory under `decoders/` with at least two files:

```
decoders/
└── myprotocol/
    ├── __init__.py    # Module description and metadata
    └── pd.py          # Protocol decoder implementation
```

The `__init__.py` file should include a docstring describing the protocol and import the Decoder class from pd.py:

```python
"""
This decoder handles the MyProtocol communication protocol.

Sample rate:
A sample rate of at least X MHz is recommended.

Options:
Description of any configurable options.
"""

from .pd import Decoder
```

Sources: [decoders/am230x/__init__.py:20-36]()), [decoders/spdif/__init__.py:20-25]()), [decoders/timing/__init__.py:20-24]()

### Implementing the Decoder Class

Every protocol decoder inherits from the `srd.Decoder` class and must implement certain attributes and methods:

```mermaid
classDiagram
    class srd.Decoder {
        <<Base Class>>
        +api_version
        +id
        +name
        +longname
        +desc
        +license
        +inputs
        +outputs
        +tags
        +channels
        +annotations
        +__init__()
        +reset()
        +start()
        +decode()
        +metadata()
    }
    
    class MyProtocolDecoder {
        <<Implementation>>
        +api_version = 3
        +id = "myprotocol"
        +name = "MyProtocol"
        +...
        +__init__()
        +reset()
        +start()
        +decode()
        +metadata()
        -process_bit()
        -handle_data()
        -...other helpers
    }
    
    srd.Decoder <|-- MyProtocolDecoder
```

Sources: [decoders/uart/pd.py:94-203]()), [decoders/spi/pd.py:76-151]()), [decoders/i2c/pd.py:69-134](), [decoders/can/pd.py:30-104]()

### Core Attributes and Methods

#### Required Attributes

```python
class Decoder(srd.Decoder):
    api_version = 3    # Current API version
    id = 'myprotocol'  # Unique identifier (lowercase, no spaces)
    name = 'MyProtocol' # Short display name
    longname = 'My Protocol Name' # Full protocol name
    desc = 'Description of the protocol.' # Longer description
    license = 'gplv2+' # License information
    inputs = ['logic'] # Input types (usually 'logic')
    outputs = ['myprotocol'] # Output protocol name for stacking
    tags = ['Embedded', 'Networking'] # Categories for organization
    
    channels = (
        {'id': 'data', 'name': 'DATA', 'desc': 'Data line'},
        {'id': 'clock', 'name': 'CLK', 'desc': 'Clock line'},
    )
    
    optional_channels = (
        {'id': 'enable', 'name': 'EN', 'desc': 'Enable line'},
    )
    
    options = (
        {'id': 'baudrate', 'desc': 'Baud rate', 'default': 115200},
        {'id': 'polarity', 'desc': 'Polarity', 'default': 'active-low',
         'values': ('active-low', 'active-high')},
    )
    
    annotations = (
        ('data', 'Data'),
        ('warning', 'Warning'),
        ('bit', 'Bit'),
    )
    
    annotation_rows = (
        ('bits', 'Bits', (2,)),
        ('data', 'Data', (0,)),
        ('warnings', 'Warnings', (1,)),
    )
```

Sources: [decoders/uart/pd.py:94-170]()), [decoders/spi/pd.py:76-127]()), [decoders/i2c/pd.py:69-110]()

#### Required Methods

Every decoder must implement the following methods:

```python
def __init__(self):
    # Constructor - call reset() typically
    self.reset()

def reset(self):
    # Reset decoder state variables
    self.state = 'IDLE'
    self.data = 0
    self.bits = []
    # ...other state variables

def start(self):
    # Register outputs
    self.out_ann = self.register(srd.OUTPUT_ANN)
    self.out_python = self.register(srd.OUTPUT_PYTHON)
    self.out_binary = self.register(srd.OUTPUT_BINARY)

def decode(self):
    # Main decode function - implement protocol logic here
    # Uses state machine pattern typically
    while True:
        # Wait for specific signal conditions
        pins = self.wait([{0: 'r'}, {1: 'f'}])
        
        # Process the signals based on current state
        if self.state == 'IDLE':
            # Handle IDLE state
            pass
        elif self.state == 'READING_DATA':
            # Handle READING_DATA state
            pass
        # ...
```

Sources: [decoders/uart/pd.py:203-635]()), [decoders/spi/pd.py:128-348]()), [decoders/i2c/pd.py:112-365]()

#### Optional but Common Methods

```python
def metadata(self, key, value):
    # Handle metadata like sample rate
    if key == srd.SRD_CONF_SAMPLERATE:
        self.samplerate = value
        # Calculate timing parameters
        self.bit_width = float(self.samplerate) / float(self.options['baudrate'])
```

Sources: [decoders/uart/pd.py:230-234]()), [decoders/spi/pd.py:152-154]()), [decoders/i2c/pd.py:127-129]()

### The Decode Method and State Machine

The `decode()` method is the heart of any protocol decoder. Most protocol decoders implement a state machine that moves between different states based on the signal conditions:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> START: "Start Condition"
    START --> RECEIVE_DATA: "Start Valid"
    START --> IDLE: "Invalid Start"
    RECEIVE_DATA --> PROCESS_BYTE: "Byte Complete"
    PROCESS_BYTE --> RECEIVE_DATA: "More Data"
    PROCESS_BYTE --> END: "End Condition"
    END --> IDLE: "Reset"
    
    note right of IDLE: "Wait for protocol start"
    note right of START: "Validate protocol start"
    note right of RECEIVE_DATA: "Accumulate bits"
    note right of PROCESS_BYTE: "Analyze complete bytes"
    note right of END: "Handle protocol end"
```

Sources: [decoders/uart/pd.py:574-635]()), [decoders/spi/pd.py:316-347]()), [decoders/i2c/pd.py:320-364]()

Example decode method pattern:

```python
def decode(self):
    if not self.samplerate:
        raise SamplerateError('Cannot decode without samplerate.')
    
    # Initialize state machine
    self.state = 'IDLE'
    
    while True:
        # Define wait conditions based on current state
        if self.state == 'IDLE':
            # Wait for start condition
            pins = self.wait({0: 'f'})  # e.g., wait for falling edge
            # Process and change state
            self.ss_block = self.samplenum  # Save start sample
            self.state = 'START'
            
        elif self.state == 'START':
            # Further processing
            # ...
            
        elif self.state == 'RECEIVE_DATA':
            # Collect data bits
            # ...
            
        # More states as needed
```

Sources: [decoders/uart/pd.py:574-635]()), [decoders/spi/pd.py:316-347]()), [decoders/can/pd.py:500-636]()

### Signal Processing Techniques

Protocol decoders use these common techniques to process input signals:

#### Waiting for Signal Conditions

The `wait()` method pauses the decoder until specific signal conditions occur:

```python
# Wait for a rising edge on channel 0
pins = self.wait({0: 'r'})

# Wait for falling edge on channel 1
pins = self.wait({1: 'f'})

# Wait for any edge on channel 0
pins = self.wait({0: 'e'})

# Wait for multiple possible conditions (first one to occur)
pins = self.wait([{0: 'r'}, {1: 'f'}, {'skip': 1000}])

# Check which condition matched
if self.matched[0]:
    # Rising edge on channel 0 occurred
elif self.matched[1]:
    # Falling edge on channel 1 occurred
```

Sources: [decoders/uart/pd.py:599-635]()), [decoders/spi/pd.py:346-347]()), [decoders/i2c/pd.py:346-364]()

#### Outputting Annotations

Use the `put()` method to output decoded data as annotations:

```python
# Output an annotation
self.put(start_sample, end_sample, self.out_ann, [annotation_class, ["Human text", "Short text"]])

# Example helper methods for common cases
def putx(self, data):
    self.put(self.ss_item, self.es_item, self.out_ann, data)

def putb(self, data):
    self.put(self.ss_block, self.samplenum, self.out_ann, data)
```

Sources: [decoders/uart/pd.py:173-197]()), [decoders/spi/pd.py:156-196]()), [decoders/i2c/pd.py:138-146]()

## Advanced Features

### Stacked Decoders

Decoders can be stacked to build more complex protocol analysis:

```mermaid
graph TD
    subgraph "Decoder Stacking Example"
        LogicInput["Logic Analyzer Input"] --> UART["UART Decoder"]
        UART --> MIDI["MIDI Decoder"]
        
        LogicInput --> SPI["SPI Decoder"]
        SPI --> SDCard["SD Card Protocol"]
        
        LogicInput --> I2C["I2C Decoder"]
        I2C --> EEPROM["EEPROM Protocol"]
    end
```

To create a stackable decoder:

1. Define the expected input in the `inputs` attribute (e.g., `inputs = ['uart']`)
2. Process incoming packets from the lower-level decoder
3. Output your own protocol packets

Sources: [decoders/usb_packet/pd.py:20-401]()), [decoders/i2cfilter/pd.py:21-106]()

### Binary Output

For more complex data or interoperability with other tools, decoders can output binary data:

```python
binary = (
    ('raw', 'Raw binary data'),
    ('wav', 'WAV file data'),
)

def start(self):
    # Register binary output
    self.out_binary = self.register(srd.OUTPUT_BINARY)
    
# In decode or other methods:
self.put(start_sample, end_sample, self.out_binary, [0, bytes_object])
```

Sources: [decoders/i2s/pd.py:56-58]()), [decoders/i2s/pd.py:82-83]()), [decoders/i2s/pd.py:159-159]()

### Python Output

To communicate with stacked decoders, use Python output:

```python
def start(self):
    self.out_python = self.register(srd.OUTPUT_PYTHON)
    
# In decode or other methods:
self.put(start_sample, end_sample, self.out_python, ['DATA', data_value])
```

Sources: [decoders/usb_signalling/pd.py:20-47]()), [decoders/usb_packet/pd.py:20-85]()

## Testing Protocol Decoders

### Manual Testing

```mermaid
flowchart TD
    subgraph "Protocol Decoder Testing Process"
        Create["Create Test File Structure"] --> Implement["Implement Basic Decoder"]
        Implement --> TestSimple["Test with Simple Signals"]
        TestSimple --> Debug["Debug & Fix Issues"]
        Debug --> TestComplex["Test with Complex Signals"]
        TestComplex --> Edge["Test Edge Cases"]
        Edge --> Document["Document Limitations"]
    end
```

Steps for manual testing:

1. Create a basic implementation of your decoder
2. Test with simple, known signals first
   - Use sigrok-cli or PulseView to verify basic functionality
   - Start with ideal conditions before testing edge cases
3. Examine the annotations to ensure they appear correctly
4. Test edge cases and boundary conditions
   - Different baudrates/speeds
   - Various signal timings
   - Error conditions
5. Test with real-world captures if possible

### Common Testing Issues

1. **Timing Issues**: Ensure your decoder works with various sample rates
2. **State Machine Problems**: Verify all state transitions are handled properly
3. **Error Handling**: Test how your decoder handles protocol violations
4. **Performance**: Test with longer captures to ensure efficiency

### Making Your Decoder Robust

1. **Sample Rate Awareness**: Always check and use the sample rate information
   ```python
   def metadata(self, key, value):
       if key == srd.SRD_CONF_SAMPLERATE:
           self.samplerate = value
           # Calculate timing parameters
           
   def decode(self):
       if not self.samplerate:
           raise SamplerateError('Cannot decode without samplerate.')
   ```

2. **Error Detection**: Include warnings for protocol violations
   ```python
   if not valid_condition:
       self.put(ss, es, self.out_ann, [warn_idx, ['Protocol violation', 'Violation']])
   ```

3. **Options for Flexibility**: Provide configuration options for different variants
   ```python
   options = (
       {'id': 'variant', 'desc': 'Protocol variant', 'default': 'standard',
        'values': ('standard', 'extended')},
   )
   ```

Sources: [decoders/uart/pd.py:575-578]()), [decoders/spi/pd.py:316-321]()), [decoders/can/pd.py:500-502]()

## Protocol Decoder Examples

To better understand the protocol decoder implementation, examine these examples:

1. **Simple Decoders**: 
   - Timing ([decoders/timing/pd.py:98-195]())
   - Parallel ([decoders/parallel/pd.py:73-284]())

2. **Intermediate Decoders**:
   - I2C ([decoders/i2c/pd.py:69-365]())
   - SPI ([decoders/spi/pd.py:76-348]())

3. **Complex Decoders**:
   - UART ([decoders/uart/pd.py:94-635]())
   - CAN ([decoders/can/pd.py:30-636]())
   - USB Signalling ([decoders/usb_signalling/pd.py:105-348]())

4. **Stacked Decoders**:
   - I2C Filter ([decoders/i2cfilter/pd.py:29-106]())
   - USB Packet ([decoders/usb_packet/pd.py:175-401]())

## Summary

Creating a protocol decoder involves:
1. Setting up the proper directory structure
2. Implementing the decoder class with required attributes
3. Creating a state machine in the decode method
4. Processing signals with wait() and generating annotations with put()
5. Testing thoroughly with different signal conditions

By following these guidelines and studying existing decoders, you can create robust protocol decoders that integrate well with the libsigrokdecode framework.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [Makefile.am](Makefile.am)
- [README](README)
- [configure.ac](configure.ac)
- [libsigrokdecode.pc.in](libsigrokdecode.pc.in)
- [srd.c](srd.c)
- [tests/lib.h](tests/lib.h)
- [version.c](version.c)
- [version.h.in](version.h.in)

</details>



This page outlines how to effectively contribute to libsigrokdecode, the shared library that provides protocol decoding functionality for the sigrok project. It covers coding style requirements, contribution methods, documentation standards, and protocol decoder development guidelines. For information about writing and testing protocol decoders specifically, see [Writing and Testing Protocol Decoders](#4.1).

## Contribution Process

The libsigrokdecode project welcomes contributions from the community. There are two primary methods for submitting contributions:

```mermaid
flowchart TD
    Start["Start Contributing"] --> Fork["Fork/Clone Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Code Changes"]
    Develop --> Test["Test Changes"]
    Test --> Docs["Update Documentation"]
    Docs --> Submit["Submit Contribution"]
    Submit --> |"Via Git"| PR["Pull Request via GitHub\nor Other Public Git Host"]
    Submit --> |"Via Email"| Patch["Send Patch to\nMailing List"]
    PR --> Review["Code Review"]
    Patch --> Review
    Review --> |"Changes Needed"| Develop
    Review --> |"Approved"| Merge["Merged to Main"]
```

### Repository and Communication

- **Git Repository**: Clone the repository from `git://sigrok.org/libsigrokdecode`
- **Mailing List**: [sigrok-devel@lists.sourceforge.net](https://lists.sourceforge.net/lists/listinfo/sigrok-devel)
- **IRC Channel**: #sigrok on Libera.Chat

Sources: [HACKING:27-39](), [README:85-94]()

## Coding Style Standards

### C Code Style

libsigrokdecode uses the Linux kernel coding style for all C code:

```mermaid
flowchart TD
    subgraph "C Coding Guidelines"
        KernelStyle["Linux Kernel Coding Style"] --> Tabs["Use Tabs for Indentation"]
        KernelStyle --> Braces["Opening Braces on Same Line"]
        KernelStyle --> Naming["snake_case for Functions\nand Variables"]
        
        MemMgmt["Memory Management"] --> GMalloc["Use glib Memory Functions\n(g_malloc/g_free)"]
        MemMgmt --> CheckLarge["Check Return Values\nfor Large Allocations"]
        
        ErrorHandling["Error Handling"] --> NoStdio["No printf/fprintf\nUse srd_* Logging Functions"]
        ErrorHandling --> ErrorCodes["Return SRD_* Error Codes"]
        
        APINaming["API Naming"] --> Prefix["Use srd_* Prefix"]
        APINaming --> VerbNoun["Use verb_noun Pattern"]
        APINaming --> GetterSetter["*_get() and *_set() for\nAccessors"]
    end
```

Key C code guidelines:

- Use Linux kernel coding style (8-space tabs, specific brace placement)
- Declare variables only at the beginning of functions
- Use `g_*malloc()` / `g_*malloc0()` instead of standard `malloc()`/`calloc()`
- Match allocations with proper free functions (`g_free()` for glib allocations)
- Use `gboolean` / `TRUE` / `FALSE` for boolean types
- Follow the API naming convention: `srd_<groupname>_<action>()`
- Use `srd_err()`/`srd_warn()`/`srd_info()`/`srd_dbg()`/`srd_spew()` for logging

Sources: [HACKING:5-72](), [HACKING:78-94]()

### Python Coding Style

Protocol decoders are written in Python and should follow these conventions:

- Follow PEP-8 with 4 spaces for indentation
- Use single quotes for strings ('foo' instead of "foo")
- No double-newlines between methods or anywhere else
- Use ALL-CAPS names for states and protocol packet commands/IDs
- Prefer strings over integers for state machine states
- Use spaces instead of underscores for multi-word states (e.g., 'FIND ADDRESS')

Sources: [HACKING:14-25](), [HACKING:166-196]()

## Documentation Standards

### Doxygen Documentation

All public API functions should be thoroughly documented using Doxygen:

- Add `@since X.Y.Z` tags to all public API functions indicating which version introduced them
- Put an empty line between `@param` blocks and `@return` 
- Mark private functions with `/** @private */`
- Mark private variables/defines with `/** @cond PRIVATE */` and `/** @endcond */`

```mermaid
flowchart LR
    subgraph "Documentation Requirements"
        PublicAPI["Public API\n(SRD_API)"] --> DoxygenDoc["Full Doxygen Documentation"]
        DoxygenDoc --> Since["@since Version Tag"]
        DoxygenDoc --> Params["@param Documentation"]
        DoxygenDoc --> Return["@return Documentation"]
        
        PrivateAPI["Private API\n(SRD_PRIV)"] --> PrivateTag["@private Tag"]
        
        PD["Protocol Decoders"] --> ShortDesc["Short Description (<=55 chars)"]
        PD --> LongDesc["Docstring in __init__.py"]
        PD --> Tags["Standardized Tags"]
    end
```

Sources: [HACKING:108-137]()

### Protocol Decoder Documentation

Each protocol decoder should include:

- A short, one-line description (max 55 characters) ending with a period in the 'desc' field
- A longer, multi-line description as a docstring in the `__init__.py` file
- Properly defined tags from the standardized tag list (see [HACKING:198-237]())

Sources: [HACKING:142-147]()

## Protocol Decoder Development Guidelines

When developing protocol decoders, follow these guidelines:

```mermaid
classDiagram
    class Decoder {
        +api_version: int
        +id: str
        +name: str
        +longname: str
        +desc: str
        +license: str
        +inputs: list
        +outputs: list
        +tags: list
        +options: dict
        +channels: dict
        +annotations: list
        +annotation_rows: list
        +binary: list
        +__init__()
        +start()
        +decode(ss, es, data)
        +reset()
    }
    
    class SpecificDecoder {
        -state: str
        +__init__()
        +start()
        +decode(ss, es, data)
        +reset()
        -handle_states()
    }
    
    Decoder <|-- SpecificDecoder
    
    note for SpecificDecoder "Examples: UART, I2C, SPI, etc."
```

### Naming Conventions and Organization

- Input IDs, output IDs, tags, channel IDs, option IDs, annotation class IDs, annotation row IDs, and binary class IDs must all be unique
- Annotation class IDs must not overlap with annotation row IDs
- Use singular names for annotation classes, plural for annotation rows
- Use string identifiers for protocol packet commands/IDs instead of numeric constants

### Tags

Every decoder must have a "tags" list (one or more items, alphabetically sorted):

- Tag names start with a capital letter (e.g., "Retro computing", "Debug/trace")
- Use singular form for tag names
- Choose from the standardized tag list (see [HACKING:198-237]() for the full list)

Sources: [HACKING:139-196](), [HACKING:198-237]()

## Testing

Testing is a critical part of the contribution process:

```mermaid
flowchart TD
    subgraph "Testing Requirements"
        UnitTests["Unit Tests"] --> RunTests["Run with 'make check'"]
        
        PDTests["Protocol Decoder Tests"] --> Reference["Compare Against\nReference Data"]
        PDTests --> sigrokTest["Use sigrok-test Repository"]
    end
```

### Unit Tests

Unit tests can be run using the following command:

```
make check
```

These tests verify the core functionality of libsigrokdecode.

### Protocol Decoder Tests

Protocol decoders should be tested using the sigrok-test repository, which compares decoded data against known-good reference data.

Sources: [HACKING:240-252]()

## Licensing and Copyright

Code contributions must be compatible with libsigrokdecode's licensing:

- libsigrokdecode is licensed under GNU General Public License (GPL), version 3 or later
- Protocol decoders are also covered by the GPLv3+ license 
- Include appropriate copyright headers in contributed files

Sources: [README:64-82](), [configure.ac:1-17]()

## Release Process

For those involved in release engineering, the process is documented at:
http://sigrok.org/wiki/Developers/Release_process

Sources: [HACKING:255-262]()

## Version Numbering

libsigrokdecode uses two separate versioning schemes:

- **Package version**: The release version in "major.minor.micro" format (e.g., "0.6.0")
- **Library version**: The libtool version in "current:revision:age" format (e.g., "4:0:0")

API changes must be properly reflected in version numbers according to libtool versioning rules.

Sources: [configure.ac:23-73](), [version.c:30-47]()