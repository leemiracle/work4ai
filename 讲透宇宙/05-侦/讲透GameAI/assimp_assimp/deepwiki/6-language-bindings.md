<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 6 Language Bindings · fetched 2026-11-12 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pyassimp.yml
- .gitignore
- include/assimp/camera.h
- include/assimp/postprocess.h
- port/PyAssimp/README.md
- port/PyAssimp/README.rst
- port/PyAssimp/pyassimp/core.py
- port/PyAssimp/pyassimp/helper.py
- port/PyAssimp/pyassimp/material.py
- port/PyAssimp/pyassimp/postprocess.py
- port/PyAssimp/pyassimp/structs.py
- port/PyAssimp/pyproject.toml
- port/PyAssimp/scripts/quicktest.py
- port/PyAssimp/scripts/sample.py
- port/PyAssimp/tests/conftest.py
- port/PyAssimp/tests/test_api.py
- port/dAssimp/README
- port/dAssimp/assimp/animation.d
- port/dAssimp/assimp/api.d
- port/dAssimp/assimp/assimp.d
- port/dAssimp/assimp/camera.d
- port/dAssimp/assimp/config.d
- port/dAssimp/assimp/fileIO.d
- port/dAssimp/assimp/light.d
- port/dAssimp/assimp/loader.d
- port/dAssimp/assimp/material.d
- port/dAssimp/assimp/math.d
- port/dAssimp/assimp/mesh.d
- port/dAssimp/assimp/postprocess.d
- port/dAssimp/assimp/types.d
- port/jassimp/README
- port/jassimp/jassimp-native/Android.mk
- port/jassimp/jassimp-native/src/jassimp.cpp
- port/jassimp/jassimp-native/src/jassimp.h
- port/jassimp/jassimp/src/jassimp/AiClassLoaderIOSystem.java
- port/jassimp/jassimp/src/jassimp/AiIOStream.java
- port/jassimp/jassimp/src/jassimp/AiIOSystem.java
- port/jassimp/jassimp/src/jassimp/AiInputStreamIOStream.java
- port/jassimp/jassimp/src/jassimp/AiMesh.java
- port/jassimp/jassimp/src/jassimp/AiNodeAnim.java
- port/jassimp/jassimp/src/jassimp/AiPostProcessSteps.java
- port/jassimp/jassimp/src/jassimp/AiProgressHandler.java
- port/jassimp/jassimp/src/jassimp/Jassimp.java
- port/jassimp/jassimp/src/jassimp/JassimpLibraryLoader.java

</details>



The language bindings for Assimp (Open Asset Import Library) provide interfaces to access Assimp's powerful 3D model import and export functionality from languages other than the native C++. This page provides a high-level overview of the language bindings available in the Assimp repository, including their general architecture and how they relate to the core Assimp library. Detailed technical and usage information for each binding are deferred to their respective child pages.

## Overview

Assimp includes the following official language bindings located under the `port/` directory:

- **PyAssimp**: Python bindings implemented using `ctypes` to interface directly with the Assimp dynamic library. It provides a Pythonic API for loading and manipulating 3D scenes.
- **Jassimp**: Java bindings built on top of JNI (Java Native Interface). It wraps native Assimp calls and exposes Java classes representing Assimp data structures.
- **Other Ports**: Additional bindings and language ports such as D, Delphi, Pascal, Rust, and .NET vary in maintenance status and completeness.

These bindings expose core functionality of Assimp including model loading from many formats, scene graph traversal, mesh and material manipulation, and applying post-processing steps.

## Architecture of Language Bindings

The language bindings share a common architectural pattern: they provide a bridge layer that translates between native Assimp C/C++ API calls and idiomatic constructs in the target language. The binding layers call into the Assimp library's C API and transform data structures for convenient use.

```mermaid
graph TD
    subgraph "Assimp Core Library"
        Assimp["Assimp (C/C++ Core Library)"]
    end

    subgraph "Language Bindings"
        PyAssimp["PyAssimp (Python ctypes interface)"]
        Jassimp["Jassimp (Java JNI interface)"]
        OtherPorts["Other Ports (D, Delphi, Rust, .NET, etc.)"]
    end

    PyAssimp --> Assimp
    Jassimp --> Assimp
    OtherPorts --> Assimp

    UserApps["User Applications"] --> PyAssimp
    UserApps --> Jassimp
    UserApps --> OtherPorts
```

Each language binding resides under the `port/` directory tree:

- `port/PyAssimp`: Python binding implementation, helpers, structs, postprocessing flags, sample scripts, and packaging files.
- `port/jassimp`: Java JNI layer and Java wrapper classes.
- `port/[others]`: Various other language bindings scattered under port/, some with active development, others community maintained.

Sources: [port/PyAssimp/pyassimp/core.py:1-561](), [port/jassimp/jassimp/src/jassimp/Jassimp.java:1-196]()

---

## Python Binding (PyAssimp)

PyAssimp is a Python package that wraps Assimp using Python’s `ctypes` module. It allows Python programs to load supported 3D model formats and work with the scene data structures using a Pythonic interface.

### Key Highlights

- Uses `ctypes` to dynamically load and call functions from the Assimp shared library at runtime.
- Provides Python versions of Assimp's C structs with added convenience properties.
- Offers Python helpers for matrix transformations, bounding box calculations, and string conversions.
- Supports NumPy for enhanced performance on vector/matrix operations but falls back gracefully.
- Includes examples and test scripts showing typical usage patterns and a simple OpenGL 3D viewer.
- The Python package includes modules such as `core.py` (main API), `structs.py` (data types), `helper.py` (utilities), `postprocess.py` (flags), and `errors.py`.

```mermaid
graph TD
    subgraph "PyAssimp Package"
        Core["core.py (Main API)"]
        Helper["helper.py (Utilities)"]
        Structs["structs.py (Assimp Data Structs)"]
        Postprocess["postprocess.py (Postprocessing Flags)"]
        Errors["errors.py (Error types)"]
        Scripts["scripts/ (Examples)"]
    end

    Core --> Helper
    Core --> Structs
    Core --> Postprocess
    Core --> Errors
    Scripts --> Core
```

Typical usage involves calling `load()` to import a model and working with Python-friendly scene objects. Automatic cleanup is supported via Python context managers (`with` statement).

Sources: [port/PyAssimp/pyassimp/core.py:1-561](), [port/PyAssimp/pyassimp/helper.py:1-141](), [port/PyAssimp/pyassimp/structs.py:1-246](), [port/PyAssimp/README.md:1-97]()

---

## Java Binding (Jassimp)

Jassimp provides Java developers access to Assimp's feature set through a JNI bridge, enabling the import and export of 3D assets inside Java applications.

### Highlights

- JNI layer implemented in `jassimp-native` that calls native Assimp functions (`aiImportFile`, etc.).
- Java wrapper classes (`AiScene`, `AiNode`, `AiMesh`, `AiMaterial`, `AiCamera`, etc.) representing Assimp data structures.
- Supports post-processing flags and IO system integration.
- Includes a native library loader and helpers to create Java objects from native data structures.
- Built with standard Java build tools like Ant, producing a Java Archive (JAR) plus native binaries.
- Android-compatible build available.

```mermaid
graph TD
    subgraph "Jassimp Architecture"
        JNI["JNI Native Layer (jassimp.cpp/h)"]
        JavaAPI["Java Wrappers (AiScene, AiMesh, etc.)"]
        CoreBinding["Binding Loader/Helpers"]
    end

    JNI --> CoreBinding
    JavaAPI --> CoreBinding
    JNI --> AssimpLibrary["Assimp C/C++ Library"]
```

Jassimp efficiently translates native Assimp data into Java objects that are usable in Android or desktop Java apps.

Sources: [port/jassimp/jassimp-native/src/jassimp.cpp:1-219](), [port/jassimp/jassimp/src/jassimp/Jassimp.java:1-196]()

---

## Other Ports

The Assimp codebase contains additional ports and language bindings under the `port/` directory beyond Python and Java:

- **D Language Port (`port/dAssimp/`)**: A D language port wrapper around Assimp.
- **Delphi/Pascal Ports**: Wrappers to use Assimp functions in Delphi or Pascal environments.
- **Rust Port (`port/assimp_rs/`)**: Rust crate wrappers around Assimp.
- **.NET Wrappers**: Managed .NET assemblies interfacing with Assimp.

These ports vary greatly in terms of completeness, maintenance frequency, documentation, and feature support. Users should refer to the respective directories or documentation for current status.

Sources: Repository structure references; summarized from overall port directory contents.

---

## Summary Table of Language Bindings

| Binding       | Language  | Interface Mechanism | Location in Repository | Key Features                        | Packaging / Build                    |
|---------------|-----------|---------------------|-----------------------|-----------------------------------|------------------------------------|
| PyAssimp      | Python    | ctypes              | `port/PyAssimp`       | Pythonic API, numpy support, samples | Python package (`setup.py`)        |
| Jassimp       | Java      | JNI                 | `port/jassimp`        | Java classes, Android support     | Ant build, native binary            |
| Other Ports   | Various   | Language-specific    | `port/`               | Varying completeness and support | Language-specific build systems     |

---

## Navigation to Child Pages

For detailed information, usage examples, API references, installation instructions, test descriptions, and packaging, see the child pages:

- [Python Bindings (PyAssimp)](#6.1) — Detailed coverage of `pyassimp` modules, ctypes bindings, helper functions, sample scripts including a 3D viewer, testing infrastructure, and packaging.
- [Java Bindings (Jassimp)](#6.2) — Explanation of JNI layer implementation, Java wrapper classes, API usage, and Android build system integration.
- [Other Ports (D, Delphi, Pascal, Rust, .NET)](#6.3) — Summary and status of the various other language ports found in `port/`.

---

# Diagrams illustrating Binding Ecosystems and Code Entity Mapping

```mermaid
title "Language Bindings Hierarchy and Key Files"

graph TD
    AssimpCore["Assimp Core (C++)\nAssimp C API (include/assimp/...)"]
    
    subgraph PyAssimp Package
    PyCore["core.py"]
    PyHelper["helper.py"]
    PyStructs["structs.py"]
    PyPostprocess["postprocess.py"]
    PyErrors["errors.py"]
    PyScripts["scripts/"]
    end

    subgraph Jassimp Package
    JNI_Native["jassimp-native/src/jassimp.cpp/h"]
    JavaWrappers["jassimp/src/jassimp/*.java"]
    BuildXML["build.xml"]
    end

    AssimpCore --> PyCore
    PyCore --> PyHelper
    PyCore --> PyStructs
    PyCore --> PyPostprocess
    PyCore --> PyErrors
    PyScripts --> PyCore

    AssimpCore --> JNI_Native
    JNI_Native --> JavaWrappers
    JavaWrappers --> BuildXML
```

```mermaid
title "Data Flow: Python (PyAssimp) and Java (Jassimp) Bindings"

sequenceDiagram
    participant AppP as Python Application
    participant PyCore as pyassimp.core
    participant PyHelper as pyassimp.helper
    participant CTypes as ctypes
    participant AssImpLib as Assimp Dynamic Library

    AppP->>PyCore: load("model.obj")
    PyCore->>PyHelper: search_library()
    PyHelper-->>PyCore: load library pointers
    PyCore->>CTypes: call aiImportFile()
    CTypes->>AssImpLib: Assimp C API call
    AssImpLib-->>CTypes: C pointer data
    CTypes-->>PyCore: wrapped C structs
    PyCore-->>AppP: Python Scene object

    %% Java side
    participant AppJ as Java Application
    participant JNI as JNI Layer (jassimp)
    participant JWrap as Java wrapper classes (AiScene etc)
    participant AssImp as Assimp Native Library

    AppJ->>JWrap: importFile("model.obj")
    JWrap->>JNI: JNI native call
    JNI->>AssImp: aiImportFile()
    AssImp-->>JNI: Native pointers
    JNI->>JNI: wrap native data into Java objects
    JNI-->>JWrap: return Java objects
    JWrap-->>AppJ: AiScene object usable in Java
```

---

# Summary

This page outlined the high-level architecture and available language bindings of the Assimp library. The Python (PyAssimp) and Java (Jassimp) bindings are the primary supported ports, each covering the bulk of Assimp’s core features and enabling application integration in their respective languages. Additional ports to other languages exist but vary in maturity and support.

For complete usage details, installation guides, API documentation, and examples, refer to the linked child pages.

---

Sources:  
- [port/PyAssimp/pyassimp/core.py:1-561]()  
- [port/PyAssimp/pyassimp/helper.py:1-141]()  
- [port/PyAssimp/pyassimp/structs.py:1-246]()  
- [port/PyAssimp/README.md:1-97]()  
- [port/jassimp/jassimp-native/src/jassimp.cpp:1-219]()  
- [port/jassimp/jassimp/src/jassimp/Jassimp.java:1-196]()

---

