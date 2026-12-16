<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [androguard/misc.py](androguard/misc.py)
- [androguard/session.py](androguard/session.py)

</details>



This document describes the overall architecture of Androguard, detailing how its core components interact to enable Android application analysis. It covers the relationship between file parsers, the analysis engine, and the session management layer.

## Introduction

Androguard is a modular Python framework. Its architecture is centered around three primary layers: **Parsers** (which handle raw file formats), **Analysis** (which builds higher-level abstractions and cross-references), and **Session Management** (which provides persistence and coordinates multi-file analysis).

Sources: [androguard/core/androconf.py:119-163](), [androguard/session.py:13-23]()

## High-Level Architecture Overview

The following diagram illustrates how raw Android files are ingested into the system and transformed into interconnected analysis objects.

### System Entity Mapping
```mermaid
graph TD
    subgraph "Input Space (Files)"
        F_APK["APK File"]
        F_DEX["DEX File"]
    end

    subgraph "Code Entity Space (Parsers)"
        C_APK["class APK (androguard.core.apk)"]
        C_DEX["class DEX (androguard.core.dex)"]
        C_ARSC["class ARSCParser (androguard.core.axml)"]
    end

    subgraph "Logic Space (Analysis Engine)"
        C_ANA["class Analysis (androguard.core.analysis.analysis.Analysis)"]
        C_XREF["create_xref()"]
    end

    subgraph "Persistence Space"
        C_SES["class Session (androguard.session.Session)"]
        DB[("dataset.connect('sqlite:///...')")]
    end

    F_APK --> C_APK
    F_DEX --> C_DEX
    
    C_APK --> C_ARSC
    C_APK --> C_DEX
    
    C_DEX --> C_ANA
    C_ANA --> C_XREF
    
    C_ANA --> C_SES
    C_SES --> DB
```
Sources: [androguard/session.py:127-164](), [androguard/misc.py:31-80](), [androguard/core/androconf.py:119-163]()

## Core Components

### 1. File Parsers
Androguard uses specialized classes to map binary Android formats into Python objects. The `is_android_raw` function acts as a dispatcher to identify these formats based on magic bytes.

*   **APK Parser**: Handled by the `APK` class. It manages the ZIP container, extracts `AndroidManifest.xml`, and iterates through all `classes.dex` files.
*   **DEX Parser**: Handled by the `DEX` class. It parses the Dalvik Executable format, including string IDs, type IDs, and method definitions.
*   **AXML/ARSC Parsers**: Handle binary XML and resource tables respectively, allowing resolution of resource IDs to actual values.

Sources: [androguard/core/androconf.py:134-163](), [androguard/session.py:147-158](), [androguard/misc.py:72-76]()

### 2. Analysis Engine
While parsers provide raw data, the `Analysis` object (often referred to as `vmx` or `dx` in the codebase) provides the semantic layer.

*   **`Analysis`**: The central coordinator for cross-references (XREFs). For details, see [Core Components](#3.1).
*   **Cross-References**: Resolved via `Analysis.create_xref()`. This links method calls (`XREF_TO`/`XREF_FROM`) and field accesses across multiple DEX files.
*   **Decompiler Integration**: The `Analysis` object is typically associated with a decompiler (e.g., `DecompilerDAD`) to provide source-level views of the bytecode.

Sources: [androguard/core/analysis/analysis.py:369-445](), [androguard/session.py:211-214](), [androguard/decompiler/decompiler.py:38-52]()

### 3. Session Management
The `Session` class is the top-level container for an analysis project. It manages the lifecycle of multiple APK and DEX files, ensuring that references between them (like a library DEX and an app DEX) are correctly resolved.

*   **Persistence**: Uses the `dataset` library to store analysis metadata in a SQLite database.
*   **Coordination**: The `addAPK` and `addDEX` methods ensure that new files are added to the correct `Analysis` context and that XREFs are updated.

For details, see [Session Management](#3.2).

Sources: [androguard/session.py:13-50](), [androguard/session.py:127-164]()

## Analysis Lifecycle

The typical flow of data from a file to a fully resolved analysis object follows a strict sequence, often triggered by convenience functions in `androguard.misc`.

### Code Execution Flow
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant M as androguard.misc.AnalyzeAPK
    participant S as androguard.session.Session
    participant A as androguard.core.analysis.analysis.Analysis
    participant D as androguard.decompiler.decompiler.DecompilerDAD

    U->>M: Call AnalyzeAPK(file)
    M->>S: get_default_session()
    S->>S: addAPK(filename, data)
    S->>A: Create Analysis instance
    loop For each DEX in APK
        S->>A: dx.add(DEX_Object)
        S->>D: Set DecompilerDAD(DEX, dx)
    end
    S->>A: dx.create_xref()
    A->>A: Resolve Method/Field/String XREFs
    S->>U: Return (APK, [DEX], Analysis)
```
Sources: [androguard/misc.py:31-80](), [androguard/session.py:127-164](), [androguard/session.py:211-214]()

## Global Configuration System

Androguard maintains a global configuration singleton `CONF` defined in `androconf.py`. This system manages environment-wide settings that affect all components.

| Key | Description | Default / Source |
| :--- | :--- | :--- |
| `TMP_DIRECTORY` | Path for temporary file storage | `tempfile.gettempdir()` [androguard/core/androconf.py:55]() |
| `DEFAULT_API` | Fallback API level for resource resolution | `16` [androguard/core/androconf.py:59]() |
| `SESSION` | The active global `Session` object | `None` [androguard/core/androconf.py:61]() |
| `COLORS` | Colorama-based terminal output themes | `Fore.YELLOW`, etc. [androguard/core/androconf.py:63-85]() |

Sources: [androguard/core/androconf.py:49-86](), [androguard/core/androconf.py:89-116](), [androguard/misc.py:19-28]()

## Summary of Major Classes

| Class | Location | Role |
| :--- | :--- | :--- |
| `Session` | [androguard/session.py:13]() | Top-level container; manages persistence and multiple files. |
| `Analysis` | [androguard/core/analysis/analysis.py:369]() | High-level analysis engine; calculates XREFs and call graphs. |
| `APK` | `androguard/core/apk/__init__.py` | Parser for the APK container and manifest. |
| `DEX` | `androguard/core/dex/__init__.py` | Parser for Dalvik Executable bytecode. |
| `DecompilerDAD` | [androguard/decompiler/decompiler.py:38]() | Interface between the analysis engine and the DAD decompiler. |

Sources: [androguard/session.py:13](), [androguard/decompiler/decompiler.py:38](), [androguard/misc.py:31-80]()

---

