<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [m2c/if_statements.py](m2c/if_statements.py)
- [m2c/main.py](m2c/main.py)
- [m2c/options.py](m2c/options.py)
- [run_tests.py](run_tests.py)
- [website.py](website.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the m2c decompiler, explaining its purpose, architecture, and major components. It covers what m2c does, how it processes assembly code into C, and how its systems fit together.

For detailed information about specific subsystems, see:
- Installation and usage: [Getting Started](#2)
- Internal architecture details: [Core Architecture](#3)
- Multi-architecture implementation: [Architecture Support](#4)
- Testing methodology: [Testing Infrastructure](#5)
- Command-line options: [Command-Line Interface](#6.1)

## What is m2c?

**m2c** (Machine code to C) is a decompiler that translates 32-bit MIPS, ARM, and PowerPC assembly code into readable C source code, with partial support for C++. Unlike general-purpose decompilers like IDA or Ghidra, m2c focuses on **matching decompilation**: producing C code that, when compiled with a specific toolchain, generates byte-identical assembly to the original input.

m2c is designed to support **decompilation projects** where the goal is to reconstruct the exact source code that was used to build a binary. It is commonly used alongside:
- **splat**: Disassembles binaries and splits them into individual assembly files
- **asm-differ**: Compares generated assembly against original assembly
- **decomp-permuter**: Searches for equivalent C code that matches assembly output

m2c accepts assembly in GNU `as` format (as produced by tools like `spimdisasm`) and outputs formatted C code with optional type information from context files.

**Sources:** [README.md:1-14]()

## System Architecture

The m2c codebase consists of four major layers: user interfaces, the decompilation engine, architecture backends, and testing infrastructure.

```mermaid
graph TB
    subgraph "User Layer"
        CLI["CLI Entry Point<br/>m2c.py"]
        WebUI["Web Interface<br/>website.py"]
    end
    
    subgraph "Orchestration Layer"
        Main["Main Orchestrator<br/>main.py::run()"]
        Options["Configuration<br/>options.py::Options"]
    end
    
    subgraph "Decompilation Engine"
        Parser["Assembly Parser<br/>asm_file.py::parse_file()"]
        TypeSystem["Type Analysis<br/>c_types.py::build_typemap()<br/>types.py::TypePool"]
        FlowGraph["Control Flow<br/>flow_graph.py::build_flowgraph()"]
        Translator["IR Translation<br/>translate.py::translate_to_ast()"]
        CodeGen["C Generation<br/>if_statements.py::get_function_text()"]
    end
    
    subgraph "Architecture Backends"
        MIPS["arch_mips.py::MipsArch"]
        ARM["arch_arm.py::ArmArch"]
        PPC["arch_ppc.py::PpcArch"]
    end
    
    subgraph "Testing Layer"
        TestRunner["run_tests.py"]
        E2E["tests/end_to_end/"]
    end
    
    CLI --> Main
    WebUI --> Main
    Main --> Options
    Main --> Parser
    Main --> TypeSystem
    Main --> FlowGraph
    Main --> Translator
    Main --> CodeGen
    
    Parser --> MIPS
    Parser --> ARM
    Parser --> PPC
    
    TestRunner --> Main
    TestRunner --> E2E
```

**Sources:** [m2c/main.py:1-725](), [README.md:1-23](), [website.py:1-413](), [run_tests.py:1-508]()

## Entry Points

m2c provides two primary interfaces for decompilation:

| Interface | Implementation | Purpose |
|-----------|---------------|---------|
| Command-line | `m2c.py` | Batch processing, CI/CD integration, project decompilation |
| Web interface | `website.py` | Interactive experimentation, quick testing, learning |

Both interfaces invoke the same core decompilation engine through [`m2c/main.py::run()`](m2c/main.py:74-253).

### Command-Line Interface

The CLI is the primary production interface, invoked as:

```bash
python3 m2c.py [options] [-t <target>] [--context <context.c>] [-f <function>] <file.s>
```

Key responsibilities:
- Parse command-line arguments via [`m2c/main.py::parse_flags()`](m2c/main.py:256-709)
- Invoke the decompilation engine
- Output results to stdout or files

### Web Interface

The web interface at `website.py` provides a CGI-based online frontend (available at https://simonsoftware.se/other/m2c.html). It:
- Accepts assembly and optional context via HTML form fields
- Invokes `m2c.py` as a subprocess with appropriate flags
- Returns formatted C code or SVG visualizations

**Sources:** [m2c.py](m2c.py), [website.py:1-413](), [m2c/main.py:256-721](), [README.md:14-23]()

## Decompilation Pipeline

The core decompilation process follows a multi-stage pipeline that transforms assembly instructions into structured C code:

```mermaid
graph LR
    ASM["Assembly Files<br/>(.s files)"]
    CTX["Context Files<br/>(.c headers)"]
    
    Parse["Stage 1: Parsing<br/>asm_file.py::parse_file()"]
    TypeMap["Stage 2: Type Analysis<br/>c_types.py::build_typemap()<br/>types.py::TypePool"]
    FlowBuild["Stage 3: Flow Analysis<br/>flow_graph.py::build_flowgraph()"]
    Translate["Stage 4: Translation<br/>translate.py::translate_to_ast()"]
    CodeGen["Stage 5: Code Generation<br/>if_statements.py::get_function_text()"]
    
    Output["C Source Code"]
    
    ASM --> Parse
    CTX --> TypeMap
    Parse --> FlowBuild
    TypeMap --> Translate
    FlowBuild --> Translate
    Translate --> CodeGen
    CodeGen --> Output
```

### Pipeline Stages

1. **Parsing** ([asm_file.py](m2c/asm_file.py)): Converts assembly text into internal `Instruction` and `Function` objects, extracting data sections (`.data`, `.rodata`, `.bss`)

2. **Type Analysis** ([c_types.py](m2c/c_types.py), [types.py](m2c/types.py)): Parses C context files using `pycparser` to extract struct definitions, typedefs, and function signatures into a `TypeMap`

3. **Flow Analysis** ([flow_graph.py](m2c/flow_graph.py)): Constructs a control flow graph (`FlowGraph`) with basic blocks, identifying loops, dominators, and postdominators

4. **Translation** ([translate.py](m2c/translate.py)): Converts assembly instructions to an intermediate representation (IR) using symbolic expressions, performing type inference through unification

5. **Code Generation** ([if_statements.py](m2c/if_statements.py)): Structures the IR into high-level C constructs (if/else, switch, do-while loops) and formats the final output

### Multi-Pass Type Refinement

m2c supports multiple decompilation passes (`--passes N`, default 2) to iteratively improve type resolution. Each pass:
- Decompiles all functions, collecting type information
- Refines struct field types through cross-function analysis
- Prunes and consolidates type information in the `TypePool`
- Re-decompiles with improved types for better output

**Sources:** [m2c/main.py:74-253](), [m2c/main.py:166-190](), [README.md:1-12]()

## Multi-Architecture Support

m2c uses a plugin-style architecture to support multiple target platforms. Each architecture implements three core interfaces:

```mermaid
graph TB
    subgraph "Architecture Abstraction"
        ArchAsm["ArchAsm Interface<br/>Assembly parsing"]
        ArchFlowGraph["ArchFlowGraph Interface<br/>CFG construction"]
        Arch["Arch Interface<br/>IR translation"]
    end
    
    subgraph "MIPS Implementation"
        MipsAsm["arch_mips.py::MipsAsm"]
        MipsFlow["arch_mips.py::MipsFlowGraph"]
        MipsArch["arch_mips.py::MipsArch"]
    end
    
    subgraph "ARM Implementation"
        ArmAsm["arch_arm.py::ArmAsm"]
        ArmFlow["arch_arm.py::ArmFlowGraph"]
        ArmArch["arch_arm.py::ArmArch"]
    end
    
    subgraph "PowerPC Implementation"
        PpcAsm["arch_ppc.py::PpcAsm"]
        PpcFlow["arch_ppc.py::PpcFlowGraph"]
        PpcArch["arch_ppc.py::PpcArch"]
    end
    
    ArchAsm -.-> MipsAsm
    ArchAsm -.-> ArmAsm
    ArchAsm -.-> PpcAsm
    
    ArchFlowGraph -.-> MipsFlow
    ArchFlowGraph -.-> ArmFlow
    ArchFlowGraph -.-> PpcFlow
    
    Arch -.-> MipsArch
    Arch -.-> ArmArch
    Arch -.-> PpcArch
```

### Supported Targets

Targets are specified as **target triples** with format `platform-compiler-language`:

| Platform | Compilers | Languages | Example |
|----------|-----------|-----------|---------|
| `mips`, `mipsel`, `mipsee` | IDO, GCC | C, C++ | `mips-ido-c` |
| `ppc` | MWCC | C, C++ | `ppc-mwcc-c++` |
| `arm` | GCC, MWCC | C, C++ | `arm-gcc-c` |

The architecture backend is selected in [`m2c/main.py::run()`](m2c/main.py:75-86) based on the target's architecture field.

### Architecture-Specific Features

Each backend handles unique architectural characteristics:

- **MIPS**: Delay slots, branch-likely instructions, IDO/GCC ABI differences
- **ARM**: Conditional execution, barrel shifter operations
- **PowerPC**: Link register conventions, MWCC C++ name mangling

**Sources:** [m2c/main.py:75-86](), [m2c/options.py:36-131](), [README.md:26-48]()

## Key Components

### Type System

The type system consists of two layers:

1. **C Type Parsing** ([c_types.py](m2c/c_types.py)): Uses `pycparser` to parse preprocessed C headers, extracting struct definitions, typedefs, and function signatures into a `TypeMap`

2. **Internal Type Representation** ([types.py](m2c/types.py)): Maintains a mutable `TypePool` that uses union-find for type unification, allowing types to be progressively refined during decompilation

The type system supports **unknown struct field inference**: fields named `unk_*` or with types `UNK_*` can be automatically filled in based on how they're used in the decompiled code.

### Control Flow Analysis

The [`FlowGraph`](m2c/flow_graph.py) class represents the control flow graph, consisting of:

- **BasicNode**: Straight-line code with single successor
- **ConditionalNode**: Branch with two successors (conditional/fallthrough)
- **SwitchNode**: Multi-way branch via jump table
- **ReturnNode**: Function return
- **TerminalNode**: Synthetic exit node

The flow graph builder performs pattern matching to recognize compiler-generated idioms (e.g., division, memcpy) and computes dominators/postdominators for structuring.

### Code Generation

The [`if_statements.py`](m2c/if_statements.py) module converts the flow graph into structured C:

- **If/Else Detection**: Analyzes dominator trees to identify conditional blocks
- **Loop Detection**: Finds do-while loops from backedges in the flow graph
- **Switch Structuring**: Detects both regular jump table switches and irregular switch-like if/else trees
- **Goto Minimization**: Emits gotos only when necessary, preferring structured control flow

**Sources:** [m2c/c_types.py:1-10](), [m2c/types.py:1-50](), [m2c/flow_graph.py:1-100](), [m2c/if_statements.py:1-100]()

## Configuration and Options

Configuration is centralized in the [`Options`](m2c/options.py:134-183) dataclass, which controls:

| Category | Examples | Purpose |
|----------|----------|---------|
| **Input** | `filenames`, `c_contexts`, `function_indexes_or_names` | What to decompile |
| **Analysis** | `target`, `passes`, `unk_inference`, `switch_detection` | How to analyze code |
| **Formatting** | `coding_style`, `valid_syntax`, `skip_casts` | Output appearance |
| **Debug** | `debug`, `visualize_flowgraph`, `print_assembly` | Troubleshooting |

The `CodingStyle` dataclass controls formatting details like brace style (K&R, Allman), pointer style (left/right), and comment formatting.

**Sources:** [m2c/options.py:1-303]()

## Output Modes

m2c supports several output modes controlled by command-line flags:

### Normal Decompilation Mode

Default mode: outputs C function definitions with optional global variable declarations (`--globals=used|all|none`).

### Visualization Mode

`--visualize` generates SVG representations of the control flow graph using Graphviz, helpful for understanding complex control flow.

### Stack Struct Templates

`--stack-structs` outputs inferred struct definitions for each function's stack frame, which can be edited and passed back via `--context` to customize local variable names and types.

### Global Declarations

The `--globals` flag controls which global variable declarations are emitted:
- `used` (default): Only symbols referenced by decompiled functions
- `all`: All symbols from data/rodata/bss sections
- `none`: No global declarations

**Sources:** [m2c/main.py:205-252](), [README.md:56-71](), [README.md:87-94]()

## Integration with Decompilation Projects

m2c integrates with real decompilation projects through automatic project detection:

```mermaid
graph LR
    Project["Decompilation Project<br/>(OoT, MM, Paper Mario)"]
    AsmDir["asm/ directory<br/>(assembly files)"]
    CtxFile["ctx.c<br/>(context file)"]
    
    RunTests["run_tests.py<br/>--project DIR"]
    
    M2C["m2c.py"]
    Output["Decompiled C"]
    
    Project --> AsmDir
    Project --> CtxFile
    AsmDir --> RunTests
    CtxFile --> RunTests
    RunTests --> M2C
    M2C --> Output
```

The test runner ([run_tests.py](run_tests.py)) includes specialized support for:

- **Zelda: Ocarina of Time (OoT)**: MIPS/IDO, pairs `.s` files with `.rodata.s`
- **Zelda: Majora's Mask (MM)**: MIPS/IDO, handles transient assembly and data directories
- **Paper Mario**: MIPS/GCC, uses splat directory structure

Projects can provide a universal context file (`ctx.c`) containing all type definitions, created by concatenating all header files.

**Sources:** [run_tests.py:153-260](), [README.md:312-358]()

## Testing Infrastructure

m2c maintains comprehensive test coverage through three test categories:

1. **End-to-End Tests** ([tests/end_to_end/](tests/end_to_end/)): Small assembly snippets with expected C output, covering control flow, types, arithmetic, edge cases

2. **Project Tests**: Full decompilation project integration (OoT, MM, Paper Mario)

3. **Python Unit Tests** ([tests/unit/](tests/unit/)): Unit tests for internal components

Tests are executed via [`run_tests.py`](run_tests.py:1-508), which supports:
- Parallel execution (`-j N`)
- Test filtering (`--filter REGEX`)
- Coverage analysis (`--coverage`)
- Baseline management (`--overwrite`)

The `add_test.py` script helps create new tests by compiling C code with various toolchains (IDO, MWCC, GCC) and extracting the resulting assembly.

**Sources:** [run_tests.py:1-508](), [README.md:304-396]()

## Context File Caching

To improve performance, m2c caches parsed context files. For a context file `foo/bar.c`, the cache is stored in `foo/bar.m2c`. These cache files:
- Are automatically regenerated when source files change
- Can be safely added to `.gitignore`
- Can be disabled with `--no-cache` for untrusted environments

**Sources:** [README.md:24](), [m2c/main.py:102]()

---

