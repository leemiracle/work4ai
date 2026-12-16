<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 8 Development Tools & Utilities · fetched 2026-11-19 -->

# Development Tools & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/compiler-core/slang-spirv-core-grammar.cpp](source/compiler-core/slang-spirv-core-grammar.cpp)
- [source/core/slang-allocator.h](source/core/slang-allocator.h)
- [source/core/slang-free-list.cpp](source/core/slang-free-list.cpp)
- [source/core/slang-list.h](source/core/slang-list.h)
- [source/core/slang-memory-arena.cpp](source/core/slang-memory-arena.cpp)
- [source/core/slang-memory-arena.h](source/core/slang-memory-arena.h)
- [source/core/slang-random-generator.cpp](source/core/slang-random-generator.cpp)
- [source/core/slang-random-generator.h](source/core/slang-random-generator.h)
- [source/core/slang-smart-pointer.h](source/core/slang-smart-pointer.h)
- [tests/language-feature/spirv-asm/imageoperands-warning.slang](tests/language-feature/spirv-asm/imageoperands-warning.slang)
- [tests/spirv/deduplicate-annotation-preserve-distinct.slang](tests/spirv/deduplicate-annotation-preserve-distinct.slang)
- [tests/spirv/deduplicate-annotation-resource-binding.slang](tests/spirv/deduplicate-annotation-resource-binding.slang)
- [tests/spirv/deduplicate-annotation-spirv-asm.slang](tests/spirv/deduplicate-annotation-spirv-asm.slang)
- [tests/spirv/spirv-version-option.slang](tests/spirv/spirv-version-option.slang)
- [tests/spirv/spirv-version-option.slang.glsl](tests/spirv/spirv-version-option.slang.glsl)
- [tools/slang-lookup-generator/lookup-generator-main.cpp](tools/slang-lookup-generator/lookup-generator-main.cpp)

</details>



## Purpose and scope

This page gives a high-level map of Slang’s supporting utilities and development infrastructure. It connects shared core abstractions with command-line tools, language-server support, diagnostics, and documentation and debugging aids. For the compilation pipeline, see [Compiler Architecture](#2); for tests and build systems, see [Testing & Build Infrastructure](#7).

Sources: [source/core/slang-list.h:16-28](), [source/core/slang-memory-arena.h:15-45]()

---

## Core Utilities & Support Libraries {#8.1}

The core library provides reusable data structures and memory-management abstractions. For example, `List<T>` is a contiguous, dynamically growing container, while `MemoryArena` supports small-block allocation and bulk deallocation. `StandardAllocator` selects the configured allocator for Slang-owned allocations, and `RefObject`/`RefPtr` provide reference-counted object ownership. For details, see [Core Utilities & Support Libraries](#8.1).

Sources: [source/core/slang-list.h:16-28](), [source/core/slang-memory-arena.h:15-45](), [source/core/slang-allocator.h:18-55](), [source/core/slang-smart-pointer.h:13-40](), [source/core/slang-smart-pointer.h:113-136]()

**Core utility relationships**

```mermaid
graph LR
    "StandardAllocator"["StandardAllocator"]
    "List"["List<T>"]
    "MemoryArena"["MemoryArena"]
    "RefObject"["RefObject"]
    "RefPtr"["RefPtr<T>"]
    "StandardAllocator" --> "List"
    "StandardAllocator" --> "MemoryArena"
    "RefObject" --> "RefPtr"
```

Sources: [source/core/slang-allocator.h:18-55](), [source/core/slang-list.h:27-29](), [source/core/slang-memory-arena.h:46-47](), [source/core/slang-smart-pointer.h:18-40](), [source/core/slang-smart-pointer.h:113-136]()

---

## Command-Line Tools {#8.2}

This topic covers the compiler command-line interface and related utilities, including option handling, interpretation, daemon operation, and record/replay workflows. The supplied code also includes `slang-lookup-generator`, a utility that reads instruction names from JSON or a line-based text file and writes generated perfect-hash lookup C++ code. For details, see [Command-Line Tools](#8.2).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:91-108](), [tools/slang-lookup-generator/lookup-generator-main.cpp:116-155]()

**Lookup generator flow**

```mermaid
graph LR
    "main"["main"]
    "parseJson"["parseJson"]
    "extractOpNames"["extractOpNames"]
    "writePerfectHashLookupCppFile"["writePerfectHashLookupCppFile"]
    "main" --> "parseJson"
    "main" --> "extractOpNames"
    "main" --> "writePerfectHashLookupCppFile"
```

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:15-29](), [tools/slang-lookup-generator/lookup-generator-main.cpp:34-89](), [tools/slang-lookup-generator/lookup-generator-main.cpp:91-155]()

---

## Language Server (LSP) {#8.3}

The language-server topic covers IDE-facing services and their supporting protocol and workspace infrastructure. Its implementation details—including AST lookup, editor features, and the daemon entry point—are covered in [Language Server (LSP)](#8.3).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:91-101]()

---

## Diagnostic Infrastructure {#8.4}

Diagnostics connect failures and warnings to source information and reporting. In the supplied utility code, `slang-lookup-generator` constructs a `DiagnosticSink`, attaches a writer, and reports JSON parsing or lookup-generation errors through that sink. For the broader diagnostic system, see [Diagnostic Infrastructure](#8.4).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:15-28](), [tools/slang-lookup-generator/lookup-generator-main.cpp:110-135](), [tools/slang-lookup-generator/lookup-generator-main.cpp:148-155]()

---

## Documentation Generation & Debugging Aids {#8.5}

Documentation generation and debugging aids are grouped here as development infrastructure supporting contributors and users. Their specific generators, documentation layouts, and debugging integrations are described in [Documentation Generation & Debugging Aids](#8.5).

Sources: [tools/slang-lookup-generator/lookup-generator-main.cpp:91-108]()

---

## Generated metadata and validation

Some supporting utilities process external metadata and connect it to compiler entities. `SPIRVCoreGrammarInfo::loadFromJSON` parses grammar JSON and converts it into internal instruction and operand-kind structures. The lookup-generator tool separately extracts instruction names and aliases to produce a lookup implementation. SPIR-V assembly tests exercise instruction operands and annotations; see [Command-Line Tools](#8.2) for the generator and [Diagnostic Infrastructure](#8.4) for reporting context.

Sources: [source/compiler-core/slang-spirv-core-grammar.cpp:15-57](), [source/compiler-core/slang-spirv-core-grammar.cpp:166-213](), [tools/slang-lookup-generator/lookup-generator-main.cpp:31-89](), [tests/language-feature/spirv-asm/imageoperands-warning.slang:17-43](), [tests/spirv/deduplicate-annotation-preserve-distinct.slang:3-39]()

**From grammar input to compiler entities and tests**

```mermaid
graph LR
    "spirv.core.grammar.json"["spirv.core.grammar.json"]
    "SPIRVCoreGrammarInfo_loadFromJSON"["SPIRVCoreGrammarInfo::loadFromJSON"]
    "SPIRVSpec"["SPIRVSpec"]
    "instructions"["SPIRVSpec.instructions"]
    "operand_kinds"["SPIRVSpec.operand_kinds"]
    "spirv_asm_tests"["SPIR-V assembly tests"]
    "spirv.core.grammar.json" --> "SPIRVCoreGrammarInfo_loadFromJSON"
    "SPIRVCoreGrammarInfo_loadFromJSON" --> "SPIRVSpec"
    "SPIRVSpec" --> "instructions"
    "SPIRVSpec" --> "operand_kinds"
    "instructions" --> "spirv_asm_tests"
```

Sources: [source/compiler-core/slang-spirv-core-grammar.cpp:15-57](), [source/compiler-core/slang-spirv-core-grammar.cpp:94-114](), [source/compiler-core/slang-spirv-core-grammar.cpp:166-213](), [tests/language-feature/spirv-asm/imageoperands-warning.slang:17-43](), [tests/spirv/deduplicate-annotation-preserve-distinct.slang:3-39]()

---

