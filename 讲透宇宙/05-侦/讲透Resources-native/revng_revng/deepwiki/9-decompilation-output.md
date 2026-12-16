<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 9 Decompilation Output · fetched 2026-11-16 -->

# Decompilation Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/CliftEmitC/CEmitter.h](include/revng/CliftEmitC/CEmitter.h)
- [include/revng/PTML/CDoxygenEmitter.h](include/revng/PTML/CDoxygenEmitter.h)
- [include/revng/PTML/CTokenEmitter.h](include/revng/PTML/CTokenEmitter.h)
- [include/revng/PTML/Constants.h](include/revng/PTML/Constants.h)
- [include/revng/PTML/DoxygenEmitter.h](include/revng/PTML/DoxygenEmitter.h)
- [include/revng/PTML/PTMLEmitter.h](include/revng/PTML/PTMLEmitter.h)
- [include/revng/PTMLCFormat/Format.h](include/revng/PTMLCFormat/Format.h)
- [lib/CliftEmitC/CEmitter.cpp](lib/CliftEmitC/CEmitter.cpp)
- [lib/PTML/CTokenEmitter.cpp](lib/PTML/CTokenEmitter.cpp)
- [lib/PTML/PTMLEmitter.cpp](lib/PTML/PTMLEmitter.cpp)
- [tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir](tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir)
- [tests/unit/DoxygenEmitter.cpp](tests/unit/DoxygenEmitter.cpp)

</details>



The Decompilation Output subsystem is responsible for translating the internal program representations (such as the Clift MLIR dialect and the `model::Binary`) into concrete artifacts, including C source code, header files, PTML-annotated markup, disassembly, and graphical program representations. It bridges the gap between abstract intermediate representations and human-readable or compiler-ready outputs.

This is a parent page providing a high-level architectural overview. Detailed explanations of individual sub-topics are maintained in the respective child pages:
- [C Code Generation](#9.1) — CEmitter, CliftToCEmitter/CBackend, C semantics verification and emission passes
- [Header and Type Definition Emission](#9.2) — Headers.cpp, TypeDefinitionEmitter, TypeDependencyGraph and the EmitC pipes
- [PTML Output System](#9.3) — PTML tags, emitters, Doxygen comments and C token emission
- [Yield: Disassembly, CFG and Graph Artifacts](#9.4) — Yield library: disassembly helpers, assembly/CFG/call-graph pipes, SVG output and Sugiyama graph layout
- [Recompilation and Translation](#9.5) — LinkForTranslation, CompileModule and producing runnable recompiled binaries

---

## Big-Picture Architecture and Code Mapping

The following diagram bridges conceptual decompilation concepts to the concrete C++ classes and components responsible for generating output artifacts.

**Decompilation Output Architecture to Code Entities**
```mermaid
flowchart TB
    subgraph NaturalLanguage["Output Domain Concepts"]
        CSource["C Code Emission"]
        Headers["Type & Header Emission"]
        Markup["PTML Semantic Annotation"]
        Graphs["CFG & Disassembly Artifacts"]
        Binaries["Recompiled Binaries"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CEmitter["CEmitter<br/>(lib/CliftEmitC/CEmitter.h:19)"]
        TokenEmitter["ptml::CTokenEmitter<br/>(include/revng/PTML/CTokenEmitter.h:44)"]
        DoxyEmitter["ptml::CDoxygenEmitter<br/>(include/revng/PTML/CDoxygenEmitter.h:12)"]
        StreamEmitter["ptml::PTMLStreamEmitter<br/>(include/revng/PTML/PTMLEmitter.h:112)"]
    end

    CSource --> CEmitter
    Headers --> CEmitter
    Markup --> TokenEmitter
    Markup --> DoxyEmitter
    Markup --> StreamEmitter
```
Sources:
- [include/revng/CliftEmitC/CEmitter.h:19-29]()
- [include/revng/PTML/CTokenEmitter.h:44-55]()
- [include/revng/PTML/CDoxygenEmitter.h:10-15]()
- [include/revng/PTML/PTMLEmitter.h:112-115]()

---

## Sub-System Overviews

### 9.1 C Code Generation
The C code generation subsystem translates Clift operations into valid, formatted C source code. The base emission logic is driven by `CEmitter`, which manages primitive types, attributes, declarations, and comments [include/revng/CliftEmitC/CEmitter.h:19-120](). It handles mapping defined types (such as functions, structs, unions, and enums) to their respective C entity kinds [lib/CliftEmitC/CEmitter.cpp:18-31](). For deep technical details, see [C Code Generation](#9.1).

Sources:
- [lib/CliftEmitC/CEmitter.cpp:18-31]()
- [include/revng/CliftEmitC/CEmitter.h:19-120]()

### 9.2 Header and Type Definition Emission
Header generation produces type definition headers, global declarations, and helper prototypes required to compile the decompiled C output. It builds upon dependency graphs to ensure types are declared in topological order and encapsulates them within structured header pipes. For details, see [Header and Type Definition Emission](#9.2).

Sources:
- [tests/filecheck/clift/comments/2-emit-headers/RawFunctionType.mlir:5-6]()

### 9.3 PTML Output System
Program Transformation Markup Language (PTML) embeds semantic metadata directly into generated text streams. The core of this system is `ptml::CTokenEmitter`, which ensures that only lexically valid C code and preprocessor directives are emitted, wrapping tokens in appropriate `span` tags with location tracking and allowed actions [include/revng/PTML/CTokenEmitter.h:20-44](). Additionally, `ptml::CDoxygenEmitter` handles formatting line and block Doxygen comments [include/revng/PTML/CDoxygenEmitter.h:12-40](), verified via unit tests [tests/unit/DoxygenEmitter.cpp:15-71](). For details, see [PTML Output System](#9.3).

**PTML Emitter and Markup Hierarchy**
```mermaid
flowchart TB
    subgraph Emitters["Emitter Classes"]
        CTE["ptml::CTokenEmitter<br/>(CTokenEmitter.h:44)"]
        Doxy["ptml::CDoxygenEmitter<br/>(CDoxygenEmitter.h:12)"]
        Stream["ptml::PTMLStreamEmitter<br/>(PTMLEmitter.h:112)"]
    end

    subgraph Metadata["Format & Metadata"]
        Reformattable["PTMLCReformattableDocument<br/>(Format.h:41)"]
        TagRange["PTMLTagRange<br/>(Format.h:17)"]
    end

    CTE --> Stream
    Doxy --> CTE
    Stream --> Reformattable
    Reformattable --> TagRange
```
Sources:
- [include/revng/PTML/CTokenEmitter.h:44-55]()
- [include/revng/PTML/CDoxygenEmitter.h:10-15]()
- [include/revng/PTML/PTMLEmitter.h:112-138]()
- [include/revng/PTMLCFormat/Format.h:17-51]()

### 9.4 Yield: Disassembly, CFG and Graph Artifacts
The Yield library provides routines for generating low-level architectural artifacts, including disassembly listings, control flow graphs (CFGs), call graphs, and visual SVG outputs using Sugiyama graph layout algorithms. For details, see [Yield: Disassembly, CFG and Graph Artifacts](#9.4).

### 9.5 Recompilation and Translation
Revng supports producing runnable recompiled binaries by linking translated translation units and compiling modules back into native executable code via specialized orchestration pipes like `LinkForTranslation` and `CompileModule`. For details, see [Recompilation and Translation](#9.5).

---

