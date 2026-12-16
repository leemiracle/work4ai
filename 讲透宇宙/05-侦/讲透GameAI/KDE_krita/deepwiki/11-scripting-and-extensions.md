<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 11 Scripting and Extensions · fetched 2026-11-12 -->

# Scripting and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



Krita provides a robust extensibility framework that allows developers and users to automate workflows, create new tools, and integrate advanced image processing algorithms. This system is primarily divided into a high-level Python scripting interface and a lower-level C++ extension architecture.

The scripting system leverages `libkis` to provide a stable API for Python developers, while the extension system allows for deep integration of external libraries like G'MIC and complex UI-driven plugins.

### Architecture Overview

Krita's extensibility is built on several layers. The core application logic is exposed to Python through SIP-generated bindings, while the `PyKrita` module manages the lifecycle of Python plugins. Extension plugins, on the other hand, are typically C++ components that implement the `KisActionPlugin` or `KisExtension` interfaces to add functionality directly to the Krita menu system or background processing.

#### System Interaction Diagram
This diagram illustrates the relationship between the Krita Core, the Python bridge, and external extension modules.

```mermaid
graph TD
    subgraph "Krita Core Space"
        K_APP["KisApplication"]
        K_PART["KisPart"]
        K_VIEW["KisView"]
        K_IMG["KisImage"]
    end

    subgraph "Python Scripting (libkis)"
        PY_MOD["PykritaModule"]
        KIS_API["Krita API (libkis)"]
        PY_PLUG_MGR["PythonPluginManager"]
    end

    subgraph "Extensions & External"
        GMIC["G'MIC Integration"]
        EXT_PLUG["C++ Extensions"]
    end

    K_APP --> PY_PLUG_MGR
    PY_PLUG_MGR --> PY_MOD
    PY_MOD --> KIS_API
    KIS_API --> K_PART
    KIS_API --> K_VIEW
    
    K_APP --> EXT_PLUG
    EXT_PLUG --> GMIC
    EXT_PLUG --> K_IMG
```
Sources: `CMakeLists.txt` [1-213](), `KoConfig.h.cmake` [1-63]()

---

### Python Scripting API

The Python scripting environment in Krita is powered by `libkis`, a dedicated wrapper library designed to provide a clean, object-oriented interface to Krita's internal C++ classes. This API abstracts complex operations like layer manipulation, document creation, and filter application into accessible Python objects such as `Document`, `Node`, and `Canvas`.

Key components of the scripting system include:
*   **PyKrita**: The plugin responsible for initializing the Python interpreter and loading scripts.
*   **SIP Bindings**: Automatically generated code that bridges the C++ `libkis` library to Python.
*   **kritarunner**: A utility for executing scripts in a headless environment, useful for batch processing.
*   **Bundled Plugins**: Krita includes several production-ready Python plugins, such as the **Batch Exporter**, **Comics Project Management tools**, and an integrated **Scripter IDE**.

For technical details on the API classes and how to develop Python plugins, see **[Python Scripting API (#11.1)]**.

---

### G'MIC and Extension Plugins

Beyond Python, Krita supports sophisticated C++ extensions and external engine integrations. The most prominent is the **G'MIC (GREYC's Magic for Image Computing)** integration, which provides hundreds of advanced filters through an out-of-process communication mechanism.

The extension framework also hosts various utility plugins that are core to the Krita experience but implemented as modular components:
*   **Resource Management**: Tools for inspecting the SQLite resource database (`DBExplorer`).
*   **Image Manipulation**: Plugins for wavelet decomposition, image splitting/merging, and advanced layer operations like the Group Layer Switcher.
*   **Metadata**: Specialized editors for handling EXIF, IPTC, and XMP data.

#### Extension Entity Map
This diagram maps the high-level extension concepts to the code entities responsible for their execution.

```mermaid
graph LR
    subgraph "Code Entity Space"
        direction TB
        QMIC_INT["KisQmicInterface"]
        QMIC_PLUG["KisQmicPluginInterface"]
        DB_EXP["DBExplorer"]
        RES_MGR["KisResourceLocator"]
    end

    subgraph "Extension Concepts"
        direction TB
        GMIC_PROC["G'MIC Processing"]
        RES_INSP["Resource Inspection"]
        METADATA["Metadata Management"]
    end

    GMIC_PROC --- QMIC_INT
    GMIC_PROC --- QMIC_PLUG
    RES_INSP --- DB_EXP
    RES_INSP --- RES_MGR
```
Sources: `CMakeLists.txt` [128-213](), `KoConfig.h.cmake` [43-60]()

For details on the G'MIC interface and the suite of C++ extension plugins, see **[G'MIC and Extension Plugins (#11.2)]**.

---

