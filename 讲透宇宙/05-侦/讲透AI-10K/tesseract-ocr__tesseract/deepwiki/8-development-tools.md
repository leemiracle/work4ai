<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 8 Development Tools · fetched 2026-11-19 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/paramsd.cpp](src/ccmain/paramsd.cpp)
- [src/ccmain/paramsd.h](src/ccmain/paramsd.h)
- [src/ccmain/pgedit.cpp](src/ccmain/pgedit.cpp)
- [src/viewer/scrollview.cpp](src/viewer/scrollview.cpp)
- [src/viewer/scrollview.h](src/viewer/scrollview.h)
- [src/viewer/svutil.cpp](src/viewer/svutil.cpp)
- [src/viewer/svutil.h](src/viewer/svutil.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the development and debugging tools available in Tesseract. Tesseract provides remote visualization capabilities and structured error handling to assist developers in debugging page layout analysis, recognition engines, and parameter configurations. 

As a parent page, this document summarizes the main tools. For deep technical details, refer to the child pages:
- **ScrollView Visualization**: See [ScrollView Visualization](#8.1) for comprehensive documentation on the remote GUI system, `SVMenuNode`, page editor (`pgedit.cpp`), parameter editor (`paramsd.cpp`), and the Java client.
- **Error Handling and Logging**: See [Error Handling and Logging](#8.2) for details on the `ERRCODE` system, `tprintf`, `TessErrStream`, and debugging utilities.

Sources: [src/viewer/scrollview.h:1-426](), [src/ccutil/errcode.h:1-67](), [src/ccutil/tprintf.h:1-45](), [src/ccutil/tesserrstream.h:1-68]()

## ScrollView Remote Visualization

Tesseract includes **ScrollView**, a remote client-server graphical user interface designed to render text, images, and geometric primitives (bounding boxes, baselines, blobs) without tightly coupling the core OCR engine to a local GUI framework. The C++ client communicates over TCP with a Java-based rendering server.

### Architecture Overview

The C++ client uses `ScrollView` instances to represent windows, `SVNetwork` for socket communication (`[src/viewer/svutil.h:74-109]()`), and `SVEventHandler` (`[src/viewer/scrollview.h:92-101]()`) for handling user inputs such as clicks and menu selections. Advanced interactive tools like the page structure editor (`pgedit.cpp`) and the parameter editor (`paramsd.cpp`) build directly on top of this infrastructure.

```mermaid
graph TB
    subgraph "C++ Code Entity Space"
        SV["ScrollView<br/>src/viewer/scrollview.h"]
        NET["SVNetwork<br/>src/viewer/svutil.h"]
        PE["ParamsEditor<br/>src/ccmain/paramsd.h"]
        PG["pgeditor<br/>src/ccmain/pgedit.cpp"]
    end
    
    subgraph "Java Server Space"
        SRV["ScrollView.jar"]
        WIN["SVWindow"]
    end
    
    PG -->|"Draws blocks/words"| SV
    PE -->|"Builds menu tree"| SV
    SV -->|"TCP Port 8461"| NET
    NET -->|"LUA Commands"| SRV
    SRV --> WIN
    
    style SV fill:#fff,stroke:#000,stroke-width:1px
    style NET fill:#fff,stroke:#000,stroke-width:1px
    style PE fill:#fff,stroke:#000,stroke-width:1px
    style PG fill:#fff,stroke:#000,stroke-width:1px
    style SRV fill:#fff,stroke:#000,stroke-width:1px
    style WIN fill:#fff,stroke:#000,stroke-width:1px
```

For comprehensive documentation on the remote graphics system, event loops, and Java client implementation, see [ScrollView Visualization](#8.1).

Sources: [src/viewer/scrollview.h:1-426](), [src/viewer/svutil.h:74-109](), [src/ccmain/paramsd.h:95-127](), [src/ccmain/pgedit.cpp:183-210]()

## Error Handling and Logging

Tesseract provides robust utilities for logging output and managing runtime errors across the codebase. These mechanisms ensure safe error reporting and flexible verbosity control during OCR execution and training.

### Infrastructure Components

The core logging and error utilities include:
- **`ERRCODE`**: Provides type-safe error definitions with configurable actions (such as logging warnings or aborting execution).
- **`tprintf`**: A thread-safe, `printf`-style formatting function used throughout the engine for diagnostic output.
- **`TessErrStream`**: A C++ stream interface (`std::ostream` wrapper) built on top of `tprintf` for modern stream-based diagnostic logging.

```mermaid
graph LR
    subgraph "Code Entity Space"
        ERR["ERRCODE<br/>src/ccutil/errcode.h"]
        TPR["tprintf<br/>src/ccutil/tprintf.h"]
        STR["TessErrStream<br/>src/ccutil/tesserrstream.h"]
    end
    
    subgraph "Runtime Output"
        LOG["Console / Standard Error"]
        ABORT["Execution Control / Exit"]
    end
    
    ERR -->|"Error action"| ABORT
    TPR -->|"Formatted output"| LOG
    STR -->|"Stream operator"| TPR
    
    style ERR fill:#fff,stroke:#000,stroke-width:1px
    style TPR fill:#fff,stroke:#000,stroke-width:1px
    style STR fill:#fff,stroke:#000,stroke-width:1px
    style LOG fill:#fff,stroke:#000,stroke-width:1px
    style ABORT fill:#fff,stroke:#000,stroke-width:1px
```

For detailed information on error codes, severity levels, stream usage, and debugging tips, see [Error Handling and Logging](#8.2).

Sources: [src/ccutil/errcode.h:1-67](), [src/ccutil/tprintf.h:1-45](), [src/ccutil/tesserrstream.h:1-68]()

---

