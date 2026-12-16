<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [capi/Cargo.toml](capi/Cargo.toml)
- [cli/Cargo.toml](cli/Cargo.toml)
- [lib/Cargo.toml](lib/Cargo.toml)
- [lib/build.rs](lib/build.rs)
- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/compiler/tests/testdata/errors/46.out](lib/src/compiler/tests/testdata/errors/46.out)
- [lib/src/compiler/tests/testdata/warnings/42.in](lib/src/compiler/tests/testdata/warnings/42.in)
- [lib/src/compiler/tests/testdata/warnings/42.out](lib/src/compiler/tests/testdata/warnings/42.out)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/models.rs](lib/src/models.rs)
- [lib/src/modules/mod.rs](lib/src/modules/mod.rs)
- [lib/src/modules/tests.rs](lib/src/modules/tests.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/scanner/blocks.rs](lib/src/scanner/blocks.rs)
- [lib/src/scanner/context.rs](lib/src/scanner/context.rs)
- [lib/src/scanner/matches.rs](lib/src/scanner/matches.rs)
- [lib/src/scanner/mod.rs](lib/src/scanner/mod.rs)
- [lib/src/scanner/tests.rs](lib/src/scanner/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [lib/src/types/func.rs](lib/src/types/func.rs)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)
- [lib/src/wasm/mod.rs](lib/src/wasm/mod.rs)
- [ls/src/features/completion.rs](ls/src/features/completion.rs)
- [ls/src/tests/testdata/completion8.response.json](ls/src/tests/testdata/completion8.response.json)
- [ls/src/tests/testdata/signature_help2.response.json](ls/src/tests/testdata/signature_help2.response.json)
- [macros/Cargo.toml](macros/Cargo.toml)
- [macros/src/wasm_export.rs](macros/src/wasm_export.rs)
- [py/Cargo.toml](py/Cargo.toml)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural components within YARA-X. It serves as a technical reference for engineers to understand the underlying implementation and data flow.

## Core Concepts

### Rule Condition Compilation (WASM)
In YARA-X, rule conditions are not interpreted. Instead, they are compiled into **WebAssembly (WASM)** bytecode. This allows for near-native execution speeds while maintaining a sandboxed environment.
*   **Implementation**: The `Compiler` uses `WasmModuleBuilder` to construct a WASM module.
*   **Execution**: During a scan, the WASM `main` function is invoked. It calls back into Rust functions (exported via `wasm_export` macros) to handle complex logic like string matching or module lookups.
*   **Data Flow**: `Source Code` → `AST` → `IR` → `WASM`.

### Intermediate Representation (IR)
The **IR** is a high-level representation of a YARA rule's logic, sitting between the Abstract Syntax Tree (AST) and the final WASM bytecode. It is used for optimizations like constant folding and hoisting.
*   **Key Structs**: `Expr`, `Pattern`, `Iterable` defined in [lib/src/compiler/ir/mod.rs:24-31]().
*   **Conversion**: Performed by `patterns_from_ast` and related functions in [lib/src/compiler/ir/ast2ir.rs:55-86]().

### Atomization
**Atoms** are short, literal substrings extracted from complex patterns (hex strings, regexps). The scanner searches for these atoms first using an Aho-Corasick automaton. If an atom is found, the engine then performs a full verification of the pattern at that offset.
*   **Quality**: Atoms are assigned a "quality" score; the compiler attempts to pick the most unique atoms to minimize false positives during the initial AC pass [lib/src/compiler/atoms/quality.rs:1-10]().
*   **Exact Atoms**: Atoms that, if found, guarantee a pattern match without further verification [lib/Cargo.toml:37-45]().

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Aho-Corasick (AC)** | The multi-pattern search automaton used to find pattern atoms in bulk. | [lib/src/compiler/rules.rs:43-46]() |
| **CST / AST** | Concrete Syntax Tree (raw parse tree) vs. Abstract Syntax Tree (cleaned logic tree). | [lib/src/compiler/mod.rs:27-30]() |
| **FastVM** | A specialized, high-performance regex engine for simple patterns. | [lib/src/re/fast/fastvm.rs:1-10]() |
| **PikeVM** | A Thompson NFA-based regex engine that supports submatch tracking and non-deterministic matching. | [lib/src/re/thompson/pikevm.rs:34-40]() |
| **Namespace** | A logical grouping of rules, often corresponding to a single file or a user-defined identifier. | [lib/src/compiler/mod.rs:199-208]() |
| **ScanContext** | A structure holding the state of an active scan, including WASM memory and match trackers. | [lib/src/scanner/context.rs:94-110]() |
| **Teddy** | A SIMD-accelerated multiple-keyword search algorithm used when the number of patterns is small. | [lib/src/compiler/rules.rs:45-46]() |
| **Variable Stack** | A region in WASM memory used to store local variables during condition evaluation. | [lib/src/wasm/mod.rs:113-119]() |

---

## System Data Flows

### Compilation Pipeline: Natural Language to Executable Code
The following diagram bridges the gap between YARA source code and the generated WASM entities.

**Source to WASM Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        SRC["YARA Source Code"]
    end

    subgraph "Code Entity Space (Compiler)"
        PARSER["Parser::parse()"]
        AST["ast::AST"]
        IR_GEN["ast2ir::patterns_from_ast"]
        EMIT["emit::emit_rule_condition"]
        WASM_BUILD["WasmModuleBuilder"]
    end

    subgraph "Output Space"
        RULES["Rules Struct"]
        WASM_MOD["WASM Bytecode"]
    end

    SRC --> PARSER
    PARSER --> AST
    AST --> IR_GEN
    IR_GEN --> EMIT
    EMIT --> WASM_BUILD
    WASM_BUILD --> WASM_MOD
    WASM_MOD --> RULES
```
*Sources: [lib/src/compiler/mod.rs:175-197](), [lib/src/compiler/ir/ast2ir.rs:55-86](), [lib/src/compiler/emit.rs:1-7]()*

---

### Scanning Pipeline: Data to Match Results
This diagram shows how the `Scanner` coordinates between the WASM runtime and the pattern matching engines.

**Scanner Execution Flow**
```mermaid
graph LR
    subgraph "Input"
        DATA["ScannedData"]
        RULES_IN["Rules"]
    end

    subgraph "Execution Context (ScanContext)"
        WASM_STORE["wasm::runtime::Store"]
        TRACKER["MatchTracker"]
    end

    subgraph "Engines"
        AC["AhoCorasick"]
        VM["PikeVM / FastVM"]
    end

    DATA --> AC
    AC -- "Atom Match" --> TRACKER
    TRACKER -- "Verify Pattern" --> VM
    VM -- "Confirmed Match" --> WASM_STORE
    WASM_STORE -- "rule_match callback" --> RESULTS["Scan Results"]
```
*Sources: [lib/src/scanner/mod.rs:191-203](), [lib/src/scanner/context.rs:65-71](), [lib/src/wasm/mod.rs:8-16]()*

---

## WASM Memory Layout
The WASM module's memory is strictly partitioned to allow efficient communication between the Rust host and the WASM guest.

| Offset Range | Name | Description |
| :--- | :--- | :--- |
| `0` to `VARS_STACK_START` | **Undefined Flags** | Bitmap indicating if a variable is `undefined`. |
| `VARS_STACK_START` to `VARS_STACK_END` | **Variable Stack** | Storage for up to 2048 variables (8 bytes each). |
| `LOOKUP_INDEXES_START` to `LOOKUP_INDEXES_END` | **Lookup Indexes** | Space for field indexes used in bulk module lookups. |
| `MATCHING_RULES_BITMAP_BASE` | **Rules Bitmap** | A bitset where the N-th bit indicates Rule N matched. |

*Sources: [lib/src/wasm/mod.rs:25-50](), [lib/src/wasm/mod.rs:111-130]()*

---

## Abbreviations
*   **AC**: Aho-Corasick.
*   **LTO**: Link-Time Optimization (used in release profiles for smaller/faster binaries) [Cargo.toml:124-133]().
*   **MSRV**: Minimum Supported Rust Version (currently 1.91.0) [Cargo.toml:14]().
*   **RE**: Regular Expression.
*   **WSH**: Warning Suppression Hook [lib/src/compiler/mod.rs:55-55]().