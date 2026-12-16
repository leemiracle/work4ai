<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 5 Static Analysis · fetched 2026-11-16 -->

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)

</details>



Static Analysis in Androguard refers to the process of examining Android applications without executing them. This page provides an overview of Androguard's static analysis capabilities, explaining the architecture, core components, and how they work together to extract information from APK files, DEX bytecode, XML resources, and other Android application components.

For dynamic analysis capabilities, see [Dynamic Analysis](#7).

## Architecture Overview

Androguard's static analysis system consists of several interconnected components that process different aspects of an Android application. The pipeline typically moves from raw file identification to structured object parsing, followed by a comprehensive cross-reference (XREF) resolution phase.

```mermaid
graph TD
    APK_File["Android APK"] --> Identify["androguard.core.androconf.is_android_raw"]
    
    subgraph "Core Parsers"
        Identify --> APK["androguard.core.apk.APK"]
        Identify --> DEX["androguard.core.dex.DEX"]
        Identify --> AXML["androguard.core.axml.AXMLParser"]
        Identify --> ARSC["androguard.core.axml.ARSCParser"]
    end
    
    subgraph "Analysis Engine"
        APK --> DX["androguard.core.analysis.analysis.Analysis"]
        DEX --> DX
        DX --> XREF["create_xref()"]
        XREF --> Graph["get_call_graph()"]
    end
    
    subgraph "Persistence"
        DX --> Session["androguard.session.Session"]
    end
```

Sources: [androguard/core/androconf.py:134-163](), [androguard/core/analysis/analysis.py:370-400](), [androguard/misc.py:31-80]()

## Analysis Workflow

The following diagram illustrates the typical workflow when performing static analysis with Androguard, specifically through the high-level `AnalyzeAPK` and `AnalyzeDex` entry points found in `androguard.misc`.

```mermaid
sequenceDiagram
    participant User
    participant Misc as "androguard.misc.AnalyzeAPK"
    participant APK as "APK Class"
    participant DEX as "DEX Class"
    participant Analysis as "Analysis Engine"
    
    User->>Misc: AnalyzeAPK("app.apk")
    Misc->>APK: APK(filename)
    Note over APK: Extracts Manifest, Resources, DEX
    Misc->>Analysis: Analysis()
    
    loop For each DEX in APK
        Misc->>DEX: DEX(dex_bytes)
        Misc->>Analysis: add(dex_obj)
        Note right of Analysis: Wraps in ClassAnalysis / MethodAnalysis
    end
    
    Misc->>Analysis: create_xref()
    Note over Analysis: Resolves Method/Field/String references
    
    Misc->>User: Return (a, d, dx)
```

Sources: [androguard/misc.py:31-80](), [androguard/core/analysis/analysis.py:445-470](), [androguard/core/androconf.py:119-132]()

## Core Components

### APK Parser
The APK parser is responsible for extracting and analyzing the contents of APK files. It handles the ZIP structure, parses the `AndroidManifest.xml`, and resolves resource references.
*   **For details, see [APK Analysis](#5.1)**.

### DEX Parser
The DEX parser analyzes Dalvik Executable (DEX) files. It validates headers, parses ID sections (Strings, Types, Protos, Fields, Methods), and decodes bytecode instructions.
*   **For details, see [DEX Analysis](#5.2)**.

### AXML and Resource Parser
Androguard includes a state-machine based parser for Android Binary XML (AXML) and the `resources.arsc` table. This allows for the resolution of resource IDs to actual values (e.g., strings, layouts).
*   **For details, see [AXML Analysis](#5.3)**.

### Analysis Engine
The `Analysis` class in `androguard.core.analysis.analysis` acts as a container that links multiple DEX files together. It provides the infrastructure for:
*   **Cross-References**: Tracking where methods are called or fields are accessed via `REF_TYPE` [androguard/core/analysis/analysis.py:30-49]().
*   **Basic Block Construction**: Grouping instructions into `DEXBasicBlock` objects [androguard/core/analysis/analysis.py:179-217]().
*   **Exception Analysis**: Mapping try-catch blocks to bytecode ranges [androguard/core/analysis/analysis.py:51-82]().

Sources: [androguard/core/analysis/analysis.py:113-222](), [androguard/core/analysis/analysis.py:370-400]()

## Cross-References and Call Graphs

Androguard constructs a multi-dimensional map of code relationships. This includes:
*   **XREF_TO / XREF_FROM**: Identifying callers and callees for any given method.
*   **Field Access**: Tracking where specific fields are read or written.
*   **String Usage**: Finding every method that references a specific string literal.

These relationships can be exported as a `networkx` graph object using `get_call_graph()` or visualized as a Control Flow Graph (CFG).
*   **For details, see [Cross-References and Call Graphs](#5.4)**.

Sources: [androguard/core/analysis/analysis.py:552-683](), [androguard/core/analysis/analysis.py:1149-1180]()

## Usage Examples

### Quick Analysis
The `AnalyzeAPK` function is the most common entry point for static analysis.

```python
from androguard.misc import AnalyzeAPK

# a: APK object, d: list of DEX objects, dx: Analysis object
a, d, dx = AnalyzeAPK("my_app.apk") # [androguard/misc.py:31-48]()
```

### Decompiler Integration
Androguard integrates the DAD decompiler to provide Java-like source code from the analyzed DEX structures.

```python
from androguard.decompiler.decompiler import DecompilerDAD

# Attach decompiler to DEX objects
for dex in d:
    dex.set_decompiler(DecompilerDAD(dex, dx)) # [androguard/decompiler/decompiler.py:38-52]()
```

Sources: [androguard/misc.py:31-80](), [androguard/decompiler/decompiler.py:38-52]()

## Further Reading

- [APK Analysis](#5.1) — AndroidManifest, Resources, and Signatures.
- [DEX Analysis](#5.2) — Bytecode, ID sections, and Class definitions.
- [AXML Analysis](#5.3) — Binary XML and Resource Table resolution.
- [Cross-References and Call Graphs](#5.4) — XREFs, CFGs, and Graph exports.

---

