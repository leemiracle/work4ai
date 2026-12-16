<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/libsigrokdecode · page 2 Core Library Architecture · fetched 2026-11-16 -->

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

