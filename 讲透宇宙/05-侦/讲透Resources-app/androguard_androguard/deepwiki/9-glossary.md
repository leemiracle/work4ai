<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [androguard/core/analysis/analysis.py](androguard/core/analysis/analysis.py)
- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/core/apk/__init__.py](androguard/core/apk/__init__.py)
- [androguard/core/axml/__init__.py](androguard/core/axml/__init__.py)
- [androguard/core/bytecode.py](androguard/core/bytecode.py)
- [androguard/core/dex/__init__.py](androguard/core/dex/__init__.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [androguard/misc.py](androguard/misc.py)
- [androguard/pentest/__init__.py](androguard/pentest/__init__.py)
- [androguard/pentest/modules/code_loading/native.js](androguard/pentest/modules/code_loading/native.js)
- [androguard/pentest/modules/helpers/pinning/ssl.js](androguard/pentest/modules/helpers/pinning/ssl.js)
- [androguard/session.py](androguard/session.py)
- [androguard/util.py](androguard/util.py)
- [tests/test_apk.py](tests/test_apk.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the Androguard toolkit. It serves as a technical reference for onboarding engineers to map natural language concepts to their respective implementations in the code.

## Core Analysis Objects

### Analysis (VMX)
The central container for multi-DEX analysis. It orchestrates cross-references (XREFs) between different DEX files and provides a unified view of the application's logic.
*   **Implementation**: `Analysis` class in [androguard/core/analysis/analysis.py:465-470]().
*   **Key Function**: `create_xref()` triggers the resolution of all internal and external references by iterating through classes and methods to identify calls, field accesses, and string usages [androguard/core/analysis/analysis.py:1088-1110]().

### APK
Represents a complete Android Application Package. It handles the parsing of the ZIP structure, `AndroidManifest.xml`, and resource tables.
*   **Implementation**: `APK` class in [androguard/core/apk/__init__.py:456-460]().
*   **Resource Resolution**: Uses `ARSCParser` to resolve resource IDs (e.g., `@0x7f010001`) to their actual values or file paths [androguard/core/apk/__init__.py:42-52]().
*   **Signature Verification**: Supports V1 (JAR), V2, V3, and V3.1 signature schemes [androguard/core/apk/__init__.py:150-250]().

### DEX (VM)
Represents a single Dalvik Executable file. It parses the DEX header, string/type/method/field IDs, and class definitions.
*   **Implementation**: `DEX` class in [androguard/core/dex/__init__.py:2618-2622]().
*   **Data Structure**: Maps to standard DEX format sections like `StringIdItem`, `TypeIdItem`, `ProtoIdItem`, `FieldIdItem`, and `MethodIdItem` [androguard/core/dex/__init__.py:29-35]().

### Session
A persistence layer that allows saving and loading analysis states. It tracks analyzed APKs and DEX files to avoid redundant parsing in interactive environments or large-scale batch processing.
*   **Implementation**: `Session` class in [androguard/session.py:13-23]().
*   **Persistence**: Utilizes the `dataset` library to manage SQLite connections for storing session metadata and events [androguard/session.py:39-43]().

---

## Static Analysis Terminology

### Basic Block (DEXBasicBlock)
A sequence of instructions with exactly one entry point and one exit point. It contains no jump or branch instructions except at the very end.
*   **Implementation**: `DEXBasicBlock` in [androguard/core/analysis/analysis.py:179-185]().
*   **Container**: Managed by the `BasicBlocks` collection which represents all blocks within a specific method [androguard/core/analysis/analysis.py:113-118]().

### XREF (Cross-Reference)
A link between code entities (Methods, Classes, Strings, Fields) indicating usage.
*   **Types**: Defined in `REF_TYPE` (e.g., `INVOKE_VIRTUAL`, `REF_NEW_INSTANCE`, `REF_CLASS_USAGE`) [androguard/core/analysis/analysis.py:30-49]().
*   **Directions**: 
    *   `XREF_FROM`: The source of the reference (e.g., which method calls this one?).
    *   `XREF_TO`: The target of the reference (e.g., which methods does this one call?).

### DAD (DAD is A Decompiler)
The internal Androguard engine for converting Dalvik bytecode back into Java source code or an Abstract Syntax Tree (AST).
*   **Wrapper**: `DecompilerDAD` in [androguard/decompiler/decompiler.py:38-42]().
*   **Entities**: Operates on `DvClass` and `DvMethod` objects to perform control flow analysis and code generation [androguard/decompiler/decompiler.py:74-82]().

---

## Data Flow: File Ingestion to Analysis
The following diagram illustrates how raw files are transformed into high-level analysis objects.

### Object Mapping Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Android App File (.apk)"] --> [A_FILE]
        ["Dalvik Executable (.dex)"] --> [B_FILE]
        ["Cross-References"] --> [C_XREF]
        ["Java Source"] --> [D_JAVA]
    end

    subgraph "Code Entity Space"
        [A_FILE] -- "parsed by" --> APK_Class["APK (androguard/core/apk/__init__.py)"]
        [B_FILE] -- "parsed by" --> DEX_Class["DEX (androguard/core/dex/__init__.py)"]
        APK_Class -- "get_all_dex()" --> DEX_Class
        DEX_Class -- "dx.add()" --> Analysis_Class["Analysis (androguard/core/analysis/analysis.py)"]
        Analysis_Class -- "triggers" --> XREF["create_xref()"]
        Analysis_Class -- "decompiled by" --> DAD["DecompilerDAD (androguard/decompiler/decompiler.py)"]
    end

    XREF -.-> [C_XREF]
    DAD -.-> [D_JAVA]
```
**Sources**: [androguard/core/apk/__init__.py:456](), [androguard/core/dex/__init__.py:2618](), [androguard/core/analysis/analysis.py:465](), [androguard/decompiler/decompiler.py:38](), [androguard/misc.py:66-80]()

---

## Dynamic Instrumentation (Pentest)

### Pentest
The main controller for Frida-based dynamic analysis. It manages device connections, script injection, and message handling between Python and JavaScript.
*   **Implementation**: `Pentest` class in [androguard/pentest/__init__.py:24-37]().
*   **Spawn Gating**: A Frida technique used by Androguard to intercept process creation. This ensures instrumentation is active from the very first instruction of the app [androguard/pentest/__init__.py:112-115]().

### Androguard Message Handler
A callback function that processes JSON messages sent from Frida JavaScript hooks back to the Python environment.
*   **Implementation**: `androguard_message_handler` in [androguard/pentest/__init__.py:144-150]().
*   **Event Types**: 
    *   `AG-EVENT`: Represents intercepted method calls and their parameters [androguard/pentest/__init__.py:154-187]().
    *   `AG-SYSTEM`: Represents environmental changes or system-level notifications [androguard/pentest/__init__.py:190-218]().

---

## System Architecture Diagram
This diagram bridges the communication between the Python Analysis layer and the Dynamic Instrumentation layer.

### Analysis & Instrumentation Bridge
```mermaid
graph LR
    subgraph "Python Environment"
        S["Session (androguard/session.py)"]
        P["Pentest (androguard/pentest/__init__.py)"]
        M["MessageQueue (androguard/pentest/queue.Queue)"]
    end

    subgraph "Android Device (Frida)"
        JS["internal/utils.js"]
        Hook["Java.use().implementation"]
    end

    P -- "load_scripts()" --> JS
    JS -- "send({id: 'AG-EVENT'})" --> P
    P -- "androguard_message_handler()" --> M
    M -- "insert_event()" --> S
```
**Sources**: [androguard/session.py:105-115](), [androguard/pentest/__init__.py:129-144](), [androguard/pentest/__init__.py:172-186]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **AXML** | Android Binary XML | The compiled XML format used in APKs, parsed by `AXMLParser` [androguard/core/axml/__init__.py:49]() |
| **ARSC** | Android Resource Table | The `resources.arsc` file containing resource mappings, handled by `ARSCParser` [androguard/core/axml/__init__.py:47]() |
| **CFG** | Control Flow Graph | A graph representation of code execution paths generated via `BasicBlocks` [androguard/core/analysis/analysis.py:113]() |
| **LEB128** | Little-Endian Base 128 | A variable-length integer encoding used throughout the DEX format [androguard/core/dex/__init__.py:71-72]() |
| **MUTF-8** | Modified UTF-8 | A variation of UTF-8 used by the Dalvik Virtual Machine for string storage [androguard/core/mutf8.py]() |
| **XREF** | Cross-Reference | Static analysis logic for finding usage of code entities in `Analysis.create_xref` [androguard/core/analysis/analysis.py:1088]() |

**Sources**: [androguard/core/axml/__init__.py:47-49](), [androguard/core/analysis/analysis.py:113](), [androguard/core/dex/__init__.py:71]()