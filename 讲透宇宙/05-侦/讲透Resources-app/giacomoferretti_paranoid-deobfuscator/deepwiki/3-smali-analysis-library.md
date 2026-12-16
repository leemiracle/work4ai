<!-- source: DeepWiki mcp.deepwiki.com · repo giacomoferretti/paranoid-deobfuscator · page 3 Smali Analysis Library · fetched 2026-11-16 -->

# Smali Analysis Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/smali/__init__.py](paranoid_deobfuscator/smali/__init__.py)
- [paranoid_deobfuscator/smali/instructions.py](paranoid_deobfuscator/smali/instructions.py)

</details>



The `smali` subpackage provides core parsing, structural modeling, and data flow primitives for handling Smali assembly representations within `paranoid-deobfuscator`. It acts as the foundational layer that translates raw text-based Smali files into structured Python objects, enabling high-level code analysis, field/method signature inspection, and register-level state tracking during the deobfuscation pipeline.

Sources: `paranoid_deobfuscator/smali/__init__.py:1-165` [paranoid_deobfuscator/smali/__init__.py:1-164](), `paranoid_deobfuscator/smali/instructions.py:1-165` [paranoid_deobfuscator/smali/instructions.py:1-165]()

---

## Architecture Overview

The smali analysis library bridges textual Smali assembly code with structured object-oriented models used by the parser and deobfuscation engine. It is divided into three primary functional areas: instruction parsing, structural data modeling (`SmaliField` and `SmaliMethod`), and register state tracking.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Smali Text File"] --> B["Instruction Patterns"]
        A --> C["Class Definitions"]
    end
    
    subgraph "Code Entity Space"
        B --> D["SmaliInstrConst / SmaliInstrInvokeStatic\nparanoid_deobfuscator/smali/instructions.py"]
        C --> E["SmaliField & SmaliMethod\nparanoid_deobfuscator/smali/__init__.py"]
        D --> F["Register State Trackers"]
        E --> F
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: `paranoid_deobfuscator/smali/__init__.py:1-165` [paranoid_deobfuscator/smali/__init__.py:1-164](), `paranoid_deobfuscator/smali/instructions.py:1-165` [paranoid_deobfuscator/smali/instructions.py:1-165]()

---

## 3.1 Instruction Parsing

Instruction parsing handles the translation of individual Smali opcodes—such as constant assignments, method invocations, array allocations, and field references—into strongly-typed instruction objects. The module defines regex patterns and corresponding wrapper classes with unified `.parse()` contracts and equality semantics.

For details, see [Instruction Parsing](#3.1).

Sources: `paranoid_deobfuscator/smali/instructions.py:15-165` [paranoid_deobfuscator/smali/instructions.py:15-165]()

---

## 3.2 Smali Data Models

Structural components like fields and methods are represented by `SmaliField` and `SmaliMethod` classes. These models support parsing from raw string definitions (e.g., `.field` and `.method` declarations), handling type descriptors, managing modifiers, and serializing back to valid Smali syntax via `to_smali()`.

For details, see [Smali Data Models](#3.2).

Sources: `paranoid_deobfuscator/smali/__init__.py:18-165` [paranoid_deobfuscator/smali/__init__.py:18-164]()

---

## 3.3 Register State Tracking

Register state tracking models the flow of values across Dalvik registers (`v0`, `p0`, etc.) within basic blocks. By representing registers as specific subclasses (`SmaliRegisterConst`, `SmaliRegisterString`, `SmaliRegisterArray`), the analyzer can trace data propagation, constant loading, and string chunk reconstruction required to reverse obfuscation schemas.

For details, see [Register State Tracking](#3.3).

Sources: `paranoid_deobfuscator/smali/__init__.py:1-165` [paranoid_deobfuscator/smali/__init__.py:1-164]()

---

## Subpackage Component Mapping

The following diagram illustrates how external processing streams interface with the concrete classes inside `paranoid_deobfuscator.smali`.

```mermaid
graph LR
    Input["Smali Source Line"] --> Matcher{"Opcode Matcher"}
    Matcher -->|Const Op| CI["SmaliInstrConst\nparanoid_deobfuscator/smali/instructions.py"]
    Matcher -->|Invoke Op| II["SmaliInstrInvokeStatic\nparanoid_deobfuscator/smali/instructions.py"]
    Matcher -->|Field Decl| FD["SmaliField\nparanoid_deobfuscator/smali/__init__.py"]
    Matcher -->|Method Decl| MD["SmaliMethod\nparanoid_deobfuscator/smali/__init__.py"]

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: `paranoid_deobfuscator/smali/__init__.py:18-165` [paranoid_deobfuscator/smali/__init__.py:18-164](), `paranoid_deobfuscator/smali/instructions.py:48-126` [paranoid_deobfuscator/smali/instructions.py:48-126]()

---

