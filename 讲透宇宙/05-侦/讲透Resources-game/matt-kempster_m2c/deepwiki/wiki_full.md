# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [README.md](README.md)
- [m2c/if_statements.py](m2c/if_statements.py)
- [m2c/main.py](m2c/main.py)
- [m2c/options.py](m2c/options.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [website.py](website.py)

</details>



This page provides installation instructions and basic usage examples to get you started with m2c. For an overview of m2c's purpose and architecture, see [Overview](#1). For detailed command-line options and advanced features, see [User Guide](#6).

## Purpose and Scope

This document covers:
- Installing m2c and its dependencies
- Running m2c from the command line or web interface
- Understanding target triples (architecture-compiler-language combinations)
- Basic workflow for decompiling assembly files
- Using context files to improve output quality

## Installation

### Dependencies

m2c requires Python 3.8 or later. The core dependencies are minimal:

| Package | Purpose | Required |
|---------|---------|----------|
| `python` | Python interpreter | Yes (≥3.8) |
| `graphviz` | Control flow visualization | Optional |
| `pycparser` | Parsing C context files | Bundled as `m2c_pycparser` |

**Sources:** [pyproject.toml:18-20](), [README.md:288-295]()

### Installation Methods

#### Method 1: Direct Usage (Recommended for Quick Start)

Clone the repository and run directly:

```bash
git clone https://github.com/matt-kempster/m2c.git
cd m2c
python3 m2c.py --help
```

**Sources:** [README.md:1-23]()

#### Method 2: Install as Python Package

Using Poetry:

```bash
pip install poetry
poetry install
poetry run m2c --help
```

Or add to your project's `pyproject.toml`:

```toml
[tool.poetry.dependencies]
m2c = {git="https://github.com/matt-kempster/m2c.git"}
```

This provides the `m2c` command entrypoint directly.

**Sources:** [README.md:397-422](), [pyproject.toml:15-16]()

#### Method 3: Development Setup

For contributors, install with development dependencies:

```bash
pip install pre-commit black mypy coverage
poetry install --with=dev
pre-commit install
```

This enables code formatting, type checking, and testing.

**Sources:** [README.md:287-295](), [.github/workflows/python-app.yml:1-34]()

### Optional: Graphviz for Visualization

To generate control flow graph visualizations, install graphviz:

```bash
# Install Python package
pip install graphviz

# Install system graphviz (platform-specific)
# Ubuntu/Debian:
sudo apt install graphviz

# macOS:
brew install graphviz

# Windows: Download from https://graphviz.org/download/
```

**Sources:** [README.md:301]()

## Basic Usage

### Command Syntax

```mermaid
graph LR
    Input["Assembly Files<br/>(*.s, *.asm)"]
    Context["Context Files<br/>(*.c, *.h)"]
    M2C["m2c.py / m2c command"]
    Output["C Code<br/>(stdout)"]
    
    Input --> M2C
    Context -.optional.-> M2C
    M2C --> Output
    
    Target["--target FLAG<br/>(architecture-compiler-language)"]
    Function["--function FLAG<br/>(specific function)"]
    Globals["--globals FLAG<br/>(global declarations)"]
    
    Target -.-> M2C
    Function -.-> M2C
    Globals -.-> M2C
```

**Basic command syntax:**

```bash
python3 m2c.py [options] [-t <target>] [--context <context>] [-f <function>] <asmfile>...
```

Or if installed as a package:

```bash
m2c [options] [-t <target>] [--context <context>] [-f <function>] <asmfile>...
```

**Sources:** [README.md:16-22](), [m2c/main.py:257-259]()

### Simple Example

Given an assembly file `function.s`:

```bash
# Decompile with default settings (MIPS IDO)
python3 m2c.py function.s

# Decompile with specific target
python3 m2c.py --target mips-gcc-c function.s

# Decompile specific function only
python3 m2c.py -f my_function function.s

# Decompile with context file for type information
python3 m2c.py --context types.c function.s

# Multiple files with context
python3 m2c.py --context ctx.c text.s data.s
```

**Sources:** [README.md:16-22]()

## Target Specification

### Target Triple Format

m2c uses a "target triple" to specify the platform, compiler, and language:

```
<platform>-<compiler>-<language>
```

```mermaid
graph TD
    Triple["Target Triple<br/>e.g., mips-ido-c"]
    
    Platform["Platform<br/>(mips, mipsel, mipsee, ppc, arm)"]
    Compiler["Compiler<br/>(ido, gcc, mwcc)"]
    Language["Language<br/>(c, c++)"]
    
    Triple --> Platform
    Triple --> Compiler
    Triple --> Language
    
    Platform --> Arch["Architecture<br/>(MIPS, PPC, ARM)"]
    Platform --> Endian["Endianness<br/>(Big/Little)"]
```

**Sources:** [README.md:26-48](), [m2c/options.py:36-132]()

### Supported Targets

| Platform | Description | Default Compiler | Endianness |
|----------|-------------|------------------|------------|
| `mips` | MIPS O32 ABI | `ido` | Big |
| `mipsel` | MIPS O32 ABI | `ido` | Little |
| `mipsee` | MIPS EABI64 | `gcc` | Little |
| `ppc` | PowerPC | `mwcc` | Big |
| `arm` | ARM | `gcc` | Little |

| Compiler | Description | Default Language |
|----------|-------------|------------------|
| `ido` | SGI Integrated Development Option | `c` |
| `gcc` | GNU C Compiler | `c` |
| `mwcc` | MetroWerks CodeWarrior | `c++` |

**Shorthand targets:**
- `mips` → `mips-ido-c`
- `ppc` → `ppc-mwcc-c++`
- `arm` → `arm-gcc-c`

**Sources:** [README.md:35-48](), [m2c/options.py:88-131]()

### Examples

```bash
# MIPS with IDO compiler (default)
python3 m2c.py --target mips-ido-c file.s

# ARM with GCC
python3 m2c.py --target arm-gcc-c file.s

# PowerPC with CodeWarrior C++
python3 m2c.py --target ppc-mwcc-c++ file.s

# MIPS little-endian with GCC
python3 m2c.py --target mipsel-gcc-c file.s
```

**Sources:** [m2c/main.py:74-86](), [README.md:32-34]()

## Context Files

Context files are preprocessed C/header files that provide type information to improve decompilation quality.

```mermaid
graph LR
    Headers["C Headers<br/>(structs, typedefs, prototypes)"]
    Preprocess["C Preprocessor<br/>(gcc -E)"]
    Context["Context File<br/>(*.c)"]
    Parser["pycparser<br/>build_typemap()"]
    TypeMap["TypeMap<br/>(struct definitions,<br/>function signatures)"]
    M2C["m2c Decompiler"]
    Cache["Cache File<br/>(*.c.m2c)"]
    
    Headers --> Preprocess
    Preprocess --> Context
    Context --> Parser
    Parser --> TypeMap
    Parser --> Cache
    Cache -.reuse.-> TypeMap
    TypeMap --> M2C
    
    ASM["Assembly<br/>(*.s)"]
    ASM --> M2C
    M2C --> Output["Improved C Code<br/>(with correct types)"]
```

### Creating Context Files

Context files must be preprocessed (macros expanded, `#include` directives resolved):

```bash
# Preprocess a single header
gcc -E -dD header.h -o context.c

# Combine multiple headers
cat > ctx_includes.c << EOF
#include "types.h"
#include "functions.h"
#include "structs.h"
EOF
gcc -E -dD ctx_includes.c -o context.c

# Use with m2c
python3 m2c.py --context context.c function.s
```

**Sources:** [README.md:23-24](), [README.md:270-278]()

### Context File Caching

Context files are automatically cached to speed up subsequent runs:

```bash
# First run: parses context.c, creates context.c.m2c cache
python3 m2c.py --context context.c function.s

# Second run: reuses context.c.m2c cache (faster)
python3 m2c.py --context context.c function.s

# Disable caching (e.g., for untrusted environments)
python3 m2c.py --no-cache --context context.c function.s
```

The cache file `foo/bar.c.m2c` is automatically regenerated when `foo/bar.c` changes. These `.m2c` files can be added to `.gitignore`.

**Sources:** [README.md:24](), [m2c/main.py:280-287]()

## Web Interface

m2c provides a CGI-based web interface for quick experimentation:

```mermaid
graph TD
    Browser["Web Browser"]
    CGI["website.py<br/>(CGI Script)"]
    M2C["m2c.py"]
    
    Browser -->|"POST assembly"| CGI
    CGI -->|"subprocess.run()"| M2C
    M2C -->|"stdout"| CGI
    CGI -->|"HTML response"| Browser
    
    Form["HTML Form<br/>(assembly textarea,<br/>context textarea,<br/>options checkboxes)"]
    Browser --> Form
```

The web interface is available at: [https://simonsoftware.se/other/m2c.html](https://simonsoftware.se/other/m2c.html)

Or run locally:

```bash
# The website.py script uses CGI
# Requires a web server configured to run Python CGI scripts
```

**Key features:**
- Paste assembly directly into textarea
- Optional context textarea
- Interactive option checkboxes (target, flags, formatting)
- Visualize control flow graphs
- Function selector dropdown

**Sources:** [README.md:14](), [website.py:1-412]()

## Basic Workflow

### Typical Decompilation Flow

```mermaid
flowchart TD
    Start["Start: Have Assembly File"]
    
    HasContext{"Have struct/type<br/>definitions?"}
    CreateCtx["Create Context File<br/>(preprocess headers)"]
    NoCtx["Skip context"]
    
    Run1["Run m2c:<br/>python3 m2c.py --context ctx.c file.s"]
    Run2["Run m2c:<br/>python3 m2c.py file.s"]
    
    Review["Review Output"]
    
    NeedsWork{"Output quality<br/>acceptable?"}
    
    ImproveCtx["Improve Context:<br/>- Add missing structs<br/>- Fix types<br/>- Add function prototypes"]
    
    UseStackStruct["Use --stack-structs<br/>to get stack layout"]
    
    RefineStack["Refine Stack:<br/>Create _m2c_stack_FUNCNAME<br/>struct in context"]
    
    Done["Done: Matching C code"]
    
    Start --> HasContext
    HasContext -->|Yes| CreateCtx
    HasContext -->|No| NoCtx
    CreateCtx --> Run1
    NoCtx --> Run2
    Run1 --> Review
    Run2 --> Review
    
    Review --> NeedsWork
    NeedsWork -->|No| Done
    NeedsWork -->|Yes| ImproveCtx
    ImproveCtx --> UseStackStruct
    UseStackStruct --> RefineStack
    RefineStack --> Run1
```

**Sources:** [README.md:16-93](), [m2c/main.py:74-253]()

### Step-by-Step Example

**Step 1: Initial decompilation**

```bash
# Decompile without context
python3 m2c.py tests/end_to_end/simple/irix-o2.s
```

Output will have generic types (`s32`, `void *`, etc.).

**Step 2: Add context for better types**

Create `context.c`:
```c
typedef struct {
    int x;
    int y;
    int z;
} Vec3;

int process_vector(Vec3 *vec);
```

Decompile with context:
```bash
python3 m2c.py --context context.c tests/end_to_end/simple/irix-o2.s
```

Output now uses `Vec3` type.

**Step 3: Refine stack variables**

```bash
# Get stack struct template
python3 m2c.py --stack-structs -f my_func file.s > stack.txt

# Edit the struct _m2c_stack_my_func in stack.txt
# Add to context.c, then re-run
python3 m2c.py --context context.c file.s
```

**Sources:** [README.md:88-212]()

## Common Options

### Function Selection

```bash
# Decompile all functions (default)
python3 m2c.py file.s

# Decompile specific function by name
python3 m2c.py -f my_function file.s

# Decompile by index
python3 m2c.py -f 0 file.s

# Multiple functions
python3 m2c.py -f func1 -f func2 file.s
```

**Sources:** [README.md:49-54](), [m2c/main.py:314-322]()

### Global Declarations

```bash
# Emit globals used by decompiled functions (default)
python3 m2c.py --globals=used file.s

# Emit all globals with data/rodata/bss entries
python3 m2c.py --globals=all file.s

# Emit no globals
python3 m2c.py --globals=none file.s
```

**Sources:** [README.md:56-71](), [m2c/main.py:324-333]()

### Debugging Options

```bash
# Show debug info inline
python3 m2c.py --debug file.s

# Visualize control flow graph
python3 m2c.py --visualize -f my_func file.s > graph.svg

# Use gotos for everything (no if/while/switch detection)
python3 m2c.py --gotos-only file.s

# Disable complex conditionals (&&/||)
python3 m2c.py --no-andor file.s
```

**Sources:** [README.md:236-259](), [m2c/main.py:344-383]()

## Entry Points

### Command-Line Entry Point

The main entry point is [m2c/main.py:712-724]():

```
main() → parse_flags() → run()
```

- `main()`: Sets recursion limit, parses arguments, optionally disables GC
- `parse_flags()`: Uses `argparse` to parse command-line arguments into `Options`
- `run()`: Orchestrates the decompilation pipeline

**Sources:** [m2c/main.py:712-724]()

### Web Interface Entry Point

The web interface entry point is [website.py:29-164]():

```
CGI request → parse form fields → build m2c command → subprocess.run() → return HTML
```

The script:
1. Parses CGI form data using `cgi.FieldStorage()`
2. Builds command-line arguments for `m2c.py`
3. Runs `m2c.py` as subprocess with assembly as stdin
4. Returns output as HTML or SVG

**Sources:** [website.py:29-164]()

## Next Steps

After getting m2c running:

- **For detailed command-line options:** See [Command-Line Interface](#6.1)
- **For configuration options:** See [Configuration Options](#6.3)
- **For project integration:** See [Project Integration](#6.4)
- **For understanding the decompilation process:** See [Decompilation Pipeline](#3.1)
- **For contributing:** See [Developer Guide](#7)

---

**Key Files Referenced:**
- [README.md:1-423]() - Main documentation
- [m2c/main.py:1-725]() - Main entry point and orchestration
- [m2c/options.py:1-303]() - Target and options parsing
- [website.py:1-412]() - Web interface
- [pyproject.toml:1-34]() - Python package configuration
- [.github/workflows/python-app.yml:1-34]() - CI/CD configuration

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [run_tests.py](run_tests.py)

</details>



## Purpose and Scope

This page describes m2c's internal architecture, covering the major components and how they interact to transform assembly code into C. It focuses on the high-level organization of the codebase, the layered architecture design, and the plugin system for supporting multiple target architectures.

For detailed information about specific subsystems:
- Decompilation pipeline stages: see [Decompilation Pipeline](#3.1)
- Assembly parsing details: see [Assembly Parsing](#3.2)
- Type system internals: see [Type System](#3.3)
- Control flow analysis: see [Control Flow Analysis](#3.4)
- Pattern matching systems: see [Pattern Matching](#3.5)
- C code generation: see [Code Generation](#3.6)
- Architecture-specific details: see [Architecture Support](#4)

## Major Components

m2c is organized into several major subsystems that work together to decompile assembly code:

| Component | Primary Files | Purpose |
|-----------|--------------|---------|
| **Assembly Parser** | `m2c/asm_file.py`, `m2c/asm_instruction.py` | Parse assembly files into structured representations |
| **Instruction Layer** | `m2c/instruction.py`, `arch_*.py` (parse methods) | Convert assembly instructions into arch-agnostic Instruction objects |
| **Flow Graph Builder** | `m2c/flow_graph.py` | Build control flow graphs with basic blocks and edges |
| **Pattern Matchers** | `m2c/asm_pattern.py`, `m2c/ir_pattern.py` | Recognize and simplify assembly/IR patterns |
| **Type System** | `m2c/types.py`, `m2c/c_types.py` | Manage type information, inference, and unification |
| **Translator** | `m2c/translate.py`, `m2c/evaluate.py` | Convert instructions to IR expressions and statements |
| **Code Generator** | `m2c/if_statements.py` (via translate.py) | Structure control flow and format C output |

Sources: [m2c/translate.py:1-100](), [m2c/flow_graph.py:1-50](), [m2c/asm_file.py:1-50]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Input Layer"
        AsmFile["AsmFile<br/>(asm_file.py)"]
        Context["Context<br/>(c_types.py)"]
    end
    
    subgraph "Parsing & Normalization"
        ArchAsm["ArchAsm<br/>(arch_*.py)"]
        AsmInstr["AsmInstruction<br/>(asm_instruction.py)"]
        Instr["Instruction<br/>(instruction.py)"]
    end
    
    subgraph "Analysis Layer"
        FlowGraph["FlowGraph<br/>(flow_graph.py)"]
        AsmPattern["AsmPattern<br/>(asm_pattern.py)"]
        IrPattern["IrPattern<br/>(ir_pattern.py)"]
    end
    
    subgraph "Translation Layer"
        Arch["Arch<br/>(arch_*.py)"]
        StackInfo["StackInfo<br/>(translate.py)"]
        RegInfo["RegInfo<br/>(translate.py)"]
        TypeSystem["Type/TypePool<br/>(types.py)"]
    end
    
    subgraph "IR Layer"
        Expression["Expression<br/>(translate.py)"]
        Statement["Statement<br/>(translate.py)"]
        Condition["Condition<br/>(translate.py)"]
    end
    
    subgraph "Output Layer"
        Formatter["Formatter<br/>(options.py)"]
        CCode["C Source Code"]
    end
    
    AsmFile --> ArchAsm
    Context --> TypeSystem
    ArchAsm --> AsmInstr
    AsmInstr --> Instr
    Instr --> FlowGraph
    FlowGraph --> AsmPattern
    AsmPattern --> IrPattern
    FlowGraph --> Arch
    Arch --> StackInfo
    Arch --> RegInfo
    TypeSystem --> Arch
    Arch --> Expression
    Arch --> Statement
    Expression --> Statement
    Expression --> Condition
    Statement --> Formatter
    Formatter --> CCode
```

**Description:** This diagram shows the major components of m2c and their dependencies. Data flows from top to bottom through distinct layers: input parsing, analysis, translation to IR, and output generation. Each component is labeled with its primary class name and source file.

Sources: [m2c/translate.py:79-124](), [m2c/flow_graph.py:39-43](), [m2c/instruction.py:160-184]()

## Layered Architecture

m2c uses a three-layer architecture abstraction system to support multiple target architectures while maintaining a unified decompilation pipeline:

### Architecture Abstraction Hierarchy

```mermaid
graph LR
    subgraph "Layer 1: Assembly Parsing"
        ArchAsmParsing["ArchAsmParsing<br/>(asm_instruction.py)"]
    end
    
    subgraph "Layer 2: Instruction Parsing"
        ArchAsm["ArchAsm<br/>(instruction.py)"]
    end
    
    subgraph "Layer 3: Flow Graph"
        ArchFlowGraph["ArchFlowGraph<br/>(flow_graph.py)"]
    end
    
    subgraph "Layer 4: Translation"
        Arch["Arch<br/>(translate.py)"]
    end
    
    subgraph "Implementations"
        MipsArch["MipsArch"]
        ArmArch["ArmArch"]
        PpcArch["PpcArch"]
    end
    
    ArchAsmParsing -->|extends| ArchAsm
    ArchAsm -->|extends| ArchFlowGraph
    ArchFlowGraph -->|extends| Arch
    
    Arch -.->|implements| MipsArch
    Arch -.->|implements| ArmArch
    Arch -.->|implements| PpcArch
```

**Description:** Each architecture layer extends the previous one, adding more functionality. Concrete architecture implementations (MIPS, ARM, PowerPC) inherit from all layers through the `Arch` class.

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-43](), [m2c/translate.py:79-124]()

### Layer Responsibilities

| Layer | Base Class | Key Methods | Purpose |
|-------|------------|-------------|---------|
| **Assembly Parsing** | `ArchAsmParsing` | `normalize_instruction()` | Parse and normalize assembly syntax variations |
| **Instruction Parsing** | `ArchAsm` | `parse()`, `missing_return()` | Convert assembly to `Instruction` objects with metadata |
| **Flow Graph** | `ArchFlowGraph` | `asm_patterns`, `simplify_ir()` | Build control flow graphs, apply patterns |
| **Translation** | `Arch` | `function_abi()`, `function_return()`, `arg_name()` | Translate instructions to expressions, handle calling conventions |

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-43](), [m2c/translate.py:79-124]()

## Data Flow Through the System

The decompilation process transforms data through several representations:

```mermaid
graph TD
    Raw["Raw Assembly Text<br/>.s file"]
    AsmInstr["AsmInstruction<br/>mnemonic + args"]
    Instr["Instruction<br/>+ inputs/outputs/metadata"]
    FG["FlowGraph<br/>Block[] + Node[]"]
    Simplified["Simplified FlowGraph<br/>(patterns applied)"]
    NodeState["NodeState<br/>+ RegInfo + StackInfo"]
    IR["IR: Expression/Statement<br/>(per instruction)"]
    Structured["Structured Statements<br/>(if/while/switch)"]
    CCode["Formatted C Code<br/>(string output)"]
    
    Raw -->|"parse_file()<br/>(asm_file.py)"| AsmInstr
    AsmInstr -->|"normalize_instruction()<br/>parse()<br/>(arch_*.py)"| Instr
    Instr -->|"build_flowgraph()<br/>(flow_graph.py)"| FG
    FG -->|"simplify_patterns()<br/>simplify_ir()<br/>(asm_pattern/ir_pattern)"| Simplified
    Simplified -->|"translate_node()<br/>(translate.py)"| NodeState
    NodeState -->|"evaluate_instruction()<br/>(evaluate.py)"| IR
    IR -->|"structure_control_flow()<br/>(if_statements.py)"| Structured
    Structured -->|"format()<br/>(options.py)"| CCode
```

**Description:** This shows the complete transformation pipeline from raw assembly text to formatted C code. Each arrow is labeled with the key function/method that performs the transformation.

Sources: [m2c/asm_file.py:449-527](), [m2c/arch_mips.py:1-100](), [m2c/flow_graph.py:1-50](), [m2c/translate.py:1-100]()

## Core Data Structures

### Instruction Representation

The `Instruction` class is the central representation of a single assembly instruction after parsing:

```mermaid
classDiagram
    class Instruction {
        +str mnemonic
        +List~Argument~ args
        +InstructionMeta meta
        +List~Location~ inputs
        +List~Location~ clobbers
        +List~Location~ outputs
        +Optional eval_fn
        +Optional jump_target
        +Optional function_target
        +bool is_conditional
        +bool is_return
        +bool has_delay_slot
        +is_jump() bool
    }
    
    class Location {
        <<union>>
    }
    
    class Register {
        +str register_name
        +is_float() bool
    }
    
    class StackLocation {
        +int offset
        +Optional~str~ symbolic_offset
    }
    
    class InstructionMeta {
        +bool emit_goto
        +str filename
        +int lineno
        +bool synthetic
    }
    
    Instruction --> InstructionMeta
    Instruction --> Location
    Location <|-- Register
    Location <|-- StackLocation
```

**Description:** The `Instruction` class tracks not just the mnemonic and arguments, but also register/memory dependencies (inputs/outputs/clobbers) and metadata for error reporting.

Sources: [m2c/instruction.py:106-158](), [m2c/instruction.py:22-77](), [m2c/instruction.py:82-104]()

### Expression and Statement IR

After translation, instructions become expressions and statements:

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +Type type
    }
    
    class Literal {
        +int value
    }
    
    class BinaryOp {
        +Expression left
        +str op
        +Expression right
    }
    
    class FuncCall {
        +Expression function
        +List~Expression~ args
    }
    
    class StructAccess {
        +Expression struct_var
        +int offset
        +Optional~AccessPath~ field_path
    }
    
    class Statement {
        <<abstract>>
    }
    
    class ExprStmt {
        +Expression expr
    }
    
    class StoreStmt {
        +Expression dest
        +Expression source
    }
    
    class IfStmt {
        +Condition condition
        +Body if_body
        +Optional~Body~ else_body
    }
    
    Expression <|-- Literal
    Expression <|-- BinaryOp
    Expression <|-- FuncCall
    Expression <|-- StructAccess
    Statement <|-- ExprStmt
    Statement <|-- StoreStmt
    Statement <|-- IfStmt
    ExprStmt --> Expression
    StoreStmt --> Expression
```

**Description:** The IR uses `Expression` for values and `Statement` for side-effecting operations. These are defined in translate.py and form the core intermediate representation.

Sources: [m2c/translate.py:227-1000]() (Expression subclasses defined throughout)

## Multi-Architecture Support

Each architecture (MIPS, ARM, PowerPC) provides a concrete implementation of the `Arch` class:

| Architecture | Class | File | Key Features |
|--------------|-------|------|--------------|
| **MIPS** | `MipsArch` | `m2c/arch_mips.py` | Delay slots, branch-likely, IDO/GCC variants |
| **ARM** | `ArmArch` | `m2c/arch_arm.py` | Conditional execution, barrel shifter, Thumb mode |
| **PowerPC** | `PpcArch` | `m2c/arch_ppc.py` | Link register, MWCC support, paired singles |

Sources: [m2c/arch_mips.py:1-50](), [m2c/arch_arm.py:974-1006](), [m2c/arch_ppc.py:421-493]()

### Architecture-Specific Components

```mermaid
graph TB
    subgraph "Common Interface (Arch)"
        ParseMethod["parse(mnemonic, args)<br/>→ Instruction"]
        ABIMethod["function_abi(fn_sig)<br/>→ Abi"]
        ReturnMethod["function_return(expr)<br/>→ Dict"]
        Patterns["asm_patterns: List"]
        IRPatterns["ir_patterns: List"]
    end
    
    subgraph "MIPS (arch_mips.py)"
        MipsPatterns["DivPattern<br/>ModP2Pattern<br/>UtfPattern"]
        MipsInstr["Handle delay slots<br/>Normalize branch-likely"]
    end
    
    subgraph "ARM (arch_arm.py)"
        ArmPatterns["ConditionalInstrPattern<br/>ShiftedRegPattern<br/>AddPcPcPattern"]
        ArmInstr["Handle conditional execution<br/>Parse barrel shifter"]
    end
    
    subgraph "PPC (arch_ppc.py)"
        PpcPatterns["FcmpoCrorPattern<br/>StructCopyPattern<br/>TailCallPattern"]
        PpcIR["SintToDoubleIrPattern<br/>UintToFloatIrPattern"]
    end
    
    ParseMethod -.-> MipsInstr
    ParseMethod -.-> ArmInstr
    Patterns -.-> MipsPatterns
    Patterns -.-> ArmPatterns
    Patterns -.-> PpcPatterns
    IRPatterns -.-> PpcIR
```

**Description:** Each architecture provides concrete implementations of abstract methods and architecture-specific pattern lists to recognize optimized code sequences.

Sources: [m2c/arch_mips.py:175-398](), [m2c/arch_arm.py:448-866](), [m2c/arch_ppc.py:98-418]()

## Translation Context

The translation phase maintains several context objects that track state:

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `StackInfo` | Function-level context | `allocated_stack_size`, `local_vars`, `arguments`, `callee_save_regs`, `unique_type_map` |
| `RegInfo` | Per-node register state | Maps `Register` → `Expression`, tracks phi nodes |
| `NodeState` | Per-instruction state | Current `RegInfo`, pending `Statement` list |
| `GlobalInfo` | Cross-function data | `TypeMap`, `TypePool`, `AsmData`, target configuration |

Sources: [m2c/translate.py:278-574](), [m2c/translate.py:1753-1892]()

### StackInfo Structure

```mermaid
graph TB
    StackInfo["StackInfo"]
    
    StackInfo --> AllocSize["allocated_stack_size: int"]
    StackInfo --> LocalVars["local_vars: List[LocalVar]"]
    StackInfo --> Args["arguments: List[PassedInArg]"]
    StackInfo --> CalleeSave["callee_save_regs: Set[Register]"]
    StackInfo --> TypeMap["unique_type_map: Dict"]
    StackInfo --> PlannedVars["planned_vars: Dict"]
    StackInfo --> ParamNames["param_names: Dict[ArgLoc, str]"]
    
    TypeMap --> StructTypes["('struct', (var, offset)) → Type"]
    TypeMap --> ArgTypes["('arg', loc) → Type"]
    
    PlannedVars --> VarMapping["(Register, Reference) → Var"]
```

**Description:** `StackInfo` maintains all function-level context needed during translation, including stack layout, local variables, and type information indexed by various keys.

Sources: [m2c/translate.py:278-574]()

## Pattern Matching System

m2c uses two pattern matching systems to recognize and simplify assembly patterns:

### ASM Pattern Matching

Operates on sequences of `Instruction` objects before translation:

- Defined in `m2c/asm_pattern.py`
- Patterns use string templates with symbolic registers (`$x`, `$y`) and literals (`N`, `M`)
- Applied during flow graph construction via `simplify_patterns()`
- Examples: division sequences, conditional execution, switch jumps

Sources: [m2c/asm_pattern.py:1-50]()

### IR Pattern Matching

Operates on the flow graph using dependency analysis:

- Defined in `m2c/ir_pattern.py`
- Can match patterns even when instructions are reordered/interleaved
- Uses flow graph's register dependency tracking
- Applied after flow graph construction via `simplify_ir_patterns()`
- Examples: int-to-float conversions, struct copies

Sources: [m2c/ir_pattern.py:1-100](), [m2c/ir_pattern.py:290-400]()

## Control Flow Representation

The flow graph represents program control flow:

```mermaid
graph TB
    FlowGraph["FlowGraph"]
    FlowGraph --> EntryNode["entry_node: BaseNode"]
    FlowGraph --> Nodes["nodes: List[Node]"]
    FlowGraph --> InstrInputs["instr_inputs:<br/>Dict[InstrRef, LocationRefSetDict]"]
    
    Nodes --> BaseNode["BaseNode"]
    Nodes --> BasicNode["BasicNode"]
    Nodes --> ConditionalNode["ConditionalNode"]
    Nodes --> SwitchNode["SwitchNode"]
    Nodes --> ReturnNode["ReturnNode"]
    Nodes --> TerminalNode["TerminalNode"]
    
    BaseNode --> Block1["block: Block"]
    BasicNode --> Block2["block: Block"]
    BasicNode --> Successor["successor: Node"]
    ConditionalNode --> Block3["block: Block"]
    ConditionalNode --> Cond["conditional_edge: Node"]
    ConditionalNode --> Fallthrough["fallthrough_edge: Node"]
    
    Block1 --> InstrRefs["instruction_refs:<br/>List[InstrRef]"]
```

**Description:** The `FlowGraph` contains a list of `Node` objects, each wrapping a `Block` of instructions. Different node types represent different control flow patterns (conditionals, switches, returns).

Sources: [m2c/flow_graph.py:100-180](), [m2c/flow_graph.py:400-600]()

## Type System Integration

The type system is integrated throughout translation:

- **Input:** Context files parsed via `pycparser` → `TypeMap` ([m2c/c_types.py:1-100]())
- **Storage:** `TypePool` manages struct definitions ([m2c/types.py:1-100]())
- **Inference:** `Type` objects use union-find for unification ([m2c/types.py:200-400]())
- **Application:** Types guide struct field access, pointer arithmetic, and casting ([m2c/translate.py:137-223]())

Types are tracked at multiple levels:
1. **Per-expression:** Each `Expression` has a `.type` field
2. **Per-location:** `StackInfo.unique_type_map` tracks types by stack offset, struct field, etc.
3. **Per-variable:** Local variables and arguments have associated types

Sources: [m2c/types.py:1-100](), [m2c/c_types.py:1-100](), [m2c/translate.py:278-574]()

## Summary

m2c's architecture is organized into layers that progressively transform assembly code into structured C:

1. **Parsing Layer:** Converts text to `AsmInstruction` to `Instruction`
2. **Analysis Layer:** Builds `FlowGraph`, applies patterns, tracks dependencies
3. **Translation Layer:** Converts to IR (`Expression`/`Statement`), infers types
4. **Output Layer:** Structures control flow, formats as C code

The architecture is designed to be extensible: adding a new target architecture requires implementing the `Arch` interface and providing architecture-specific patterns and translation logic. The layered design ensures that most of the decompilation logic (control flow analysis, type inference, code structuring) is shared across all architectures.

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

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

This document describes the end-to-end decompilation process in m2c, from assembly input to formatted C output. It covers the four major transformation stages, the flow of data through the system, and how multiple passes improve type resolution.

For details on how assembly is parsed for specific architectures, see [Assembly Parsing](#3.2). For information about the type system and type inference, see [Type System](#3.3). For control flow analysis details, see [Control Flow Analysis](#3.4). For the final C code structuring and formatting, see [Code Generation](#3.6).

## Pipeline Overview

The decompilation pipeline transforms assembly code through four distinct stages, orchestrated by the `run()` function in `m2c/main.py`. Each stage produces intermediate representations that are consumed by the next stage, culminating in formatted C code.

### High-Level Pipeline Flow

```mermaid
graph TB
    Input["Assembly Files<br/>+ Context Files"]
    Stage1["Stage 1: Parsing<br/>parse_file(), build_typemap()"]
    Stage2["Stage 2: Analysis<br/>build_flowgraph(), pattern matching"]
    Stage3["Stage 3: Translation<br/>translate_to_ast(), type inference"]
    Stage4["Stage 4: Code Generation<br/>get_function_text(), formatting"]
    Output["Formatted C Code"]
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Output
    
    Stage3 -.->|"Multiple Passes"| Stage3
```

**Sources:** [m2c/main.py:74-253](), [README.md:1-23]()

## Stage 1: Input Parsing

The parsing stage reads assembly files and optional C context files, producing two key data structures: `Function` objects containing assembly instructions, and a `TypeMap` containing type information from context.

### Stage 1 Data Flow

```mermaid
graph LR
    AsmFiles["Assembly Files<br/>(*.s)"]
    CtxFiles["Context Files<br/>(*.c)"]
    
    ParseAsm["parse_file()<br/>asm_file.py"]
    ParseCtx["build_typemap()<br/>c_types.py"]
    
    Functions["Dict[str, Function]<br/>all_functions"]
    AsmData["AsmData<br/>asm_data"]
    TypeMap["TypeMap<br/>typemap"]
    
    AsmFiles --> ParseAsm
    CtxFiles --> ParseCtx
    
    ParseAsm --> Functions
    ParseAsm --> AsmData
    ParseCtx --> TypeMap
```

**Sources:** [m2c/main.py:88-105]()

### Key Components

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `parse_file()` | Function | Parses assembly syntax into `Function` objects | [m2c/asm_file.py]() |
| `build_typemap()` | Function | Extracts types from C headers using pycparser | [m2c/c_types.py]() |
| `Function` | Class | Represents a parsed function with instructions | [m2c/asm_file.py]() |
| `AsmData` | Class | Contains data sections (.data, .rodata, .bss) | [m2c/asm_file.py]() |
| `TypeMap` | Class | Maps symbol names to types from context | [m2c/c_types.py]() |

The parsing stage handles multiple input files and merges their data sections:

```python
# From m2c/main.py:91-98
for filename in options.filenames:
    if filename == "-":
        asm_file = parse_file(sys.stdin, arch, options)
    else:
        with open(filename, "r", encoding="utf-8-sig") as f:
            asm_file = parse_file(f, arch, options)
    all_functions.update((fn.name, fn) for fn in asm_file.functions)
    asm_file.asm_data.merge_into(asm_data)
```

**Sources:** [m2c/main.py:91-105](), [README.md:16-27]()

## Stage 2: Analysis Phase

The analysis phase builds control flow graphs and applies pattern matching to recognize common compiler idioms. This stage produces `FlowGraph` objects that represent the control flow structure of each function.

### Stage 2 Processing

```mermaid
graph TB
    Functions["Function objects"]
    GlobalInfo["GlobalInfo<br/>(typemap, typepool, arch)"]
    
    Narrow["narrow_func_call_outputs()<br/>translate.py"]
    BuildFlow["build_flowgraph()<br/>flow_graph.py"]
    Patterns["Pattern Matching<br/>asm_pattern.py"]
    
    FlowGraph["FlowGraph<br/>(nodes, edges, dominators)"]
    
    Functions --> Narrow
    GlobalInfo --> Narrow
    Narrow --> BuildFlow
    BuildFlow --> Patterns
    Patterns --> FlowGraph
```

**Sources:** [m2c/main.py:149-164]()

### Control Flow Graph Construction

The `build_flowgraph()` function constructs a directed graph where nodes represent basic blocks and edges represent control flow. The graph includes:

- **BasicNode**: Straight-line code with a single successor
- **ConditionalNode**: Branches based on a condition (if/else)
- **SwitchNode**: Multi-way branches (switch/case)
- **ReturnNode**: Function return points
- **TerminalNode**: Synthetic exit node

```python
# Key data structures from flow_graph.py
graph = build_flowgraph(
    function,
    global_info.asm_data,
    arch,
    fragment=False,
    print_warnings=options.debug,
    debug_patterns=options.debug_patterns,
)
```

The flow graph is enhanced with dominator information:

| Graph Property | Purpose |
|----------------|---------|
| `dominators` | Nodes that must be executed before reaching a target |
| `postdominators` | Nodes that are always executed after a target |
| `immediate_postdominator` | First node that postdominates a target (used for structuring) |
| `loop` | Loop metadata for detecting do-while/for loops |

**Sources:** [m2c/main.py:152-161](), [m2c/flow_graph.py]()

## Stage 3: Translation to AST

The translation stage converts assembly instructions into an abstract syntax tree (AST) of symbolic expressions. This stage performs register allocation, type inference, and builds the intermediate representation.

### Stage 3 Pipeline

```mermaid
graph TB
    FlowGraph["FlowGraph"]
    Options["Options"]
    GlobalInfo["GlobalInfo"]
    
    Reset["flow_graph.reset_block_info()"]
    Translate["translate_to_ast()<br/>translate.py"]
    
    BlockInfo["BlockInfo<br/>(per basic block)"]
    FunctionInfo["FunctionInfo"]
    
    RegAlloc["Register Allocation<br/>(RegInfo, StackInfo)"]
    TypeInfer["Type Inference<br/>(Type unification)"]
    ExprBuild["Expression Building<br/>(BinaryOp, FuncCall, etc.)"]
    
    FlowGraph --> Reset
    Reset --> Translate
    Options --> Translate
    GlobalInfo --> Translate
    
    Translate --> RegAlloc
    Translate --> TypeInfer
    Translate --> ExprBuild
    
    RegAlloc --> BlockInfo
    TypeInfer --> BlockInfo
    ExprBuild --> BlockInfo
    BlockInfo --> FunctionInfo
```

**Sources:** [m2c/main.py:192-202]()

### Key Translation Components

The translation process is implemented in `translate.py` and produces several key data structures:

| Data Structure | Purpose | Key Fields |
|----------------|---------|------------|
| `BlockInfo` | Per-block translation state | `statements`, `branch_condition`, `switch_control` |
| `FunctionInfo` | Complete function translation | `flow_graph`, `stack_info`, `return_type` |
| `Expression` | Symbolic AST nodes | Various subclasses: `BinaryOp`, `Literal`, `FuncCall` |
| `RegInfo` | Register state tracking | Maps registers to `Expression` values |
| `StackInfo` | Stack frame layout | `local_vars`, `arguments`, `temp_vars` |

### Translation Flow in Code

```python
# From m2c/main.py:194-199
flow_graph.reset_block_info()
info = translate_to_ast(function, flow_graph, options, global_info)
function_infos.append(info)
```

The `translate_to_ast()` function performs:
1. **Instruction normalization** - Convert arch-specific instructions to canonical forms
2. **Expression building** - Build symbolic expressions from instructions
3. **Type inference** - Unify types across expressions using union-find
4. **Statement generation** - Convert expressions to high-level statements

**Sources:** [m2c/main.py:194-199](), [m2c/translate.py]()

## Stage 4: Code Generation

The final stage structures the control flow into if/else/switch/loop statements and formats the output as C code. This stage is primarily implemented in `if_statements.py`.

### Stage 4 Processing Flow

```mermaid
graph TB
    FunctionInfo["FunctionInfo"]
    
    BuildBody["build_body()<br/>if_statements.py"]
    
    StructFlow["Structure Control Flow"]
    DetectLoops["detect_loop()"]
    BuildIf["build_conditional_subgraph()"]
    BuildSwitch["build_switch_between()"]
    
    Body["Body<br/>(list of Statements)"]
    
    FormatFn["get_function_text()<br/>if_statements.py"]
    Formatter["Formatter<br/>options.py"]
    
    Output["Formatted C Code"]
    
    FunctionInfo --> BuildBody
    BuildBody --> StructFlow
    
    StructFlow --> DetectLoops
    StructFlow --> BuildIf
    StructFlow --> BuildSwitch
    
    DetectLoops --> Body
    BuildIf --> Body
    BuildSwitch --> Body
    
    Body --> FormatFn
    Formatter --> FormatFn
    FormatFn --> Output
```

**Sources:** [m2c/if_statements.py:1366-1408](), [m2c/main.py:241-242]()

### Control Flow Structuring Algorithm

The `build_flowgraph_between()` function ([m2c/if_statements.py:1171-1292]()) walks the flow graph using immediate postdominators to identify structural control flow patterns:

1. **Loop Detection** - Identifies back edges and builds `DoWhileLoop` statements
2. **Conditional Detection** - Chains `ConditionalNode`s into complex `&&`/`||` conditions
3. **Switch Detection** - Identifies both regular and irregular switch patterns
4. **Sequencing** - Orders statements based on dominator relationships

### Statement Types

| Statement Type | Purpose | Example |
|----------------|---------|---------|
| `SimpleStatement` | Basic statements | `x = y + 1;`, `return;` |
| `IfElseStatement` | Conditional branches | `if (cond) { ... } else { ... }` |
| `SwitchStatement` | Multi-way branches | `switch (x) { case 1: ... }` |
| `DoWhileLoop` | Loop constructs | `do { ... } while (cond);` |
| `LabelStatement` | Goto targets | `block_5:`, `case 3:` |

### Formatting Pipeline

```python
# From m2c/if_statements.py:1410-1503
function_text = get_function_text(function_info, options)
```

The `get_function_text()` function:
1. Formats function signature with arguments
2. Declares local variables and temporaries
3. Formats the function body using `Body.format()`
4. Applies coding style (brace placement, indentation, comments)

**Sources:** [m2c/if_statements.py:1410-1503](), [m2c/options.py:209-303]()

## Multi-Pass Processing

The pipeline supports multiple decompilation passes to improve type resolution. Each pass refines type information, which can lead to better output quality.

### Multi-Pass Architecture

```mermaid
graph LR
    Pass1["Pass 1<br/>Initial Translation"]
    Prune1["typepool.prune_structs()"]
    Pass2["Pass 2<br/>Refined Translation"]
    PruneN["typepool.prune_structs()"]
    Final["Final Pass<br/>Output Generation"]
    
    Pass1 --> Prune1
    Prune1 --> Pass2
    Pass2 -.->|"--passes N"| PruneN
    PruneN --> Final
```

**Sources:** [m2c/main.py:167-190]()

### Multi-Pass Implementation

The multi-pass logic is controlled by the `--passes` flag and implemented in `m2c/main.py`:

```python
# From m2c/main.py:167-190
for i in range(options.passes - 1):
    preliminary_infos = []
    for function, flow_graph in zip(functions, flow_graphs):
        try:
            if isinstance(flow_graph, Exception):
                raise flow_graph
            flow_graph.reset_block_info()
            info = translate_to_ast(function, flow_graph, options, global_info)
            preliminary_infos.append(info)
        except Exception:
            pass
    # ... format and discard results ...
    
    # Prune structs after discarding all translated Expressions
    typepool.prune_structs()
```

Each preliminary pass:
1. Translates all functions to AST
2. Generates global declarations (to propagate types)
3. Formats function text (to trigger type resolution)
4. **Discards all results** (expressions cannot be reused after struct pruning)
5. Prunes struct definitions to remove unused fields

The final pass produces the actual output that is printed.

**Sources:** [m2c/main.py:167-190](), [README.md:512-520]()

## Error Handling and Debugging

The pipeline includes comprehensive error handling to isolate failures and provide useful diagnostics.

### Error Isolation Points

```mermaid
graph TB
    Start["run() entry"]
    
    ParseStage["Parsing Stage<br/>try-catch"]
    AnalysisStage["Analysis Stage<br/>per-function try-catch"]
    TranslateStage["Translation Stage<br/>per-function try-catch"]
    OutputStage["Output Stage<br/>per-function try-catch"]
    
    StoreExc["Store Exception<br/>in function_infos list"]
    PrintComment["print_exception_as_comment()"]
    
    Start --> ParseStage
    ParseStage --> AnalysisStage
    AnalysisStage --> TranslateStage
    TranslateStage --> OutputStage
    
    AnalysisStage -.->|"Exception"| StoreExc
    TranslateStage -.->|"Exception"| StoreExc
    OutputStage -.->|"Exception"| PrintComment
    
    StoreExc --> OutputStage
```

**Sources:** [m2c/main.py:149-246]()

### Exception Handling Strategy

The pipeline uses a multi-level exception handling strategy:

1. **Parse-time errors** (lines 103-105) - Stop immediately and print error
2. **Analysis-time errors** (lines 162-164) - Store exception, continue with other functions
3. **Translation-time errors** (lines 200-202) - Store exception, continue with other functions
4. **Output-time errors** (lines 243-246) - Print error as comment, continue with other functions

This allows partial success: if one function fails, others can still be decompiled.

### Debug Output Options

| Option | Purpose | Location |
|--------|---------|----------|
| `--debug` | Inline debug info (block boundaries, node names) | [m2c/main.py:344-348]() |
| `--debug-patterns` | Dump assembly after each pattern match | [m2c/main.py:350-354]() |
| `--stacktrace` | Print full stack traces for errors | [m2c/main.py:356-360]() |
| `--visualize` | Generate SVG flow graph visualization | [m2c/main.py:375-383]() |
| `--print-assembly` | Print original assembly before C output | [m2c/main.py:362-366]() |

**Sources:** [m2c/main.py:29-72](), [m2c/main.py:344-383]()

## Pipeline Entry Points

The decompilation pipeline can be invoked through multiple entry points:

### Command-Line Interface

```python
# m2c.py entry point
python3 m2c.py [options] <asmfile>...
```

Execution flow:
1. `main()` → parses command-line arguments via `parse_flags()`
2. Constructs `Options` object
3. Calls `run(options)`

**Sources:** [m2c/main.py:712-720](), [README.md:16-23]()

### Web Interface

```python
# website.py CGI script
subprocess.run([script_path, "/dev/stdin"], input=source)
```

The web interface invokes `m2c.py` as a subprocess with assembly piped to stdin.

**Sources:** [website.py:36-139]()

### Testing Infrastructure

```python
# run_tests.py
decompile_and_compare(test_case, test_options)
```

The test runner invokes `m2c.main.run()` directly with captured stdout.

**Sources:** [run_tests.py:115-128]()

## Summary Table: Pipeline Functions

| Stage | Key Function | Input | Output | File |
|-------|--------------|-------|--------|------|
| Parsing | `parse_file()` | Text stream | `Function` objects | [m2c/asm_file.py]() |
| Parsing | `build_typemap()` | C files | `TypeMap` | [m2c/c_types.py]() |
| Analysis | `build_flowgraph()` | `Function` | `FlowGraph` | [m2c/flow_graph.py]() |
| Translation | `translate_to_ast()` | `FlowGraph` | `FunctionInfo` | [m2c/translate.py]() |
| Code Gen | `get_function_text()` | `FunctionInfo` | Formatted C string | [m2c/if_statements.py:1410-1503]() |
| Orchestration | `run()` | `Options` | Exit code | [m2c/main.py:74-253]() |

---

# Page: Assembly Parsing

# Assembly Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)

</details>



## Purpose and Scope

Assembly parsing is the first stage of m2c's decompilation pipeline. It converts raw assembly text files into structured internal representations that can be analyzed and transformed by subsequent stages. This document covers how assembly instructions, directives, and data are read from `.s` files and converted into the intermediate data structures used throughout m2c.

For information about how parsed instructions are analyzed for control flow, see [Control Flow Analysis](#3.4). For details on how instructions are evaluated and translated to IR expressions, see [Decompilation Pipeline](#3.1).

## Parsing Architecture Overview

m2c uses a two-stage parsing process that separates architecture-agnostic syntactic parsing from architecture-specific semantic analysis:

```mermaid
flowchart LR
    subgraph "Stage 1: Syntactic Parsing"
        AsmText["Assembly Text<br/>.s file"]
        ParseFile["parse_file()<br/>asm_file.py"]
        AsmInstr["AsmInstruction<br/>mnemonic + args"]
    end
    
    subgraph "Stage 2: Semantic Parsing"
        Normalize["normalize_instruction()<br/>arch-specific"]
        Parse["parse()<br/>arch-specific"]
        Instr["Instruction<br/>with dependencies"]
    end
    
    AsmText --> ParseFile
    ParseFile --> AsmInstr
    AsmInstr --> Normalize
    Normalize --> Parse
    Parse --> Instr
    
    subgraph "Argument Parsing"
        ArgText["Instruction arg text"]
        ParseArg["parse_arg()<br/>asm_instruction.py"]
        ArgObj["Argument<br/>Register, Literal, etc."]
    end
    
    ArgText --> ParseArg
    ParseArg --> ArgObj
    ArgObj --> AsmInstr
```

**Sources:** [m2c/asm_file.py:449-636](), [m2c/asm_instruction.py:302-524](), [m2c/instruction.py:186-202]()

The separation between `AsmInstruction` and `Instruction` allows the parser to handle architecture-neutral syntax first, then apply architecture-specific transformations and dependency analysis.

## Assembly File Data Model

The parsed assembly file is represented by a hierarchy of data structures:

```mermaid
classDiagram
    class AsmFile {
        +str filename
        +List~Function~ functions
        +AsmData asm_data
        +RegFormatter reg_formatter
        +new_function(name)
        +new_instruction(instruction)
        +new_label(label_name)
    }
    
    class Function {
        +str name
        +List~BodyPart~ body
        +RegFormatter reg_formatter
        +new_label(name)
        +new_instruction(instruction)
    }
    
    class Instruction {
        +str mnemonic
        +List~Argument~ args
        +InstructionMeta meta
        +List~Location~ inputs
        +List~Location~ outputs
        +List~Location~ clobbers
        +Optional~JumpTarget~ jump_target
    }
    
    class Label {
        +List~str~ names
    }
    
    class AsmData {
        +Dict~str,AsmDataEntry~ values
        +Set~str~ mentioned_labels
    }
    
    class AsmDataEntry {
        +List~bytes|AsmSymbolicData~ data
        +bool is_readonly
        +bool is_string
        +bool is_bss
    }
    
    AsmFile *-- Function
    AsmFile *-- AsmData
    Function *-- Instruction
    Function *-- Label
    AsmData *-- AsmDataEntry
```

**Sources:** [m2c/asm_file.py:44-84](), [m2c/asm_file.py:165-227](), [m2c/instruction.py:106-158]()

The `Function.body` list contains a mix of `Instruction` and `Label` objects, representing the sequential flow of assembly code. Labels may have multiple names due to consecutive label merging.

## File Parsing Process

The `parse_file()` function in `asm_file.py` reads assembly text line-by-line and processes different types of content:

| Line Type | Detection | Handler | Output |
|-----------|-----------|---------|--------|
| Comments | Matches `re_comment` | Stripped | None |
| Labels | Matches `re_label` | `process_label()` | `Label` or new `Function` |
| Directives | Starts with `.` | Directive-specific logic | Various side effects |
| Instructions | Default case | `parse_instruction()` | `Instruction` |
| Preprocessor | `#ifdef`, `#define`, etc. | `check_ifdef()`, `eval_cpp_if()` | Conditional parsing |

**Sources:** [m2c/asm_file.py:449-708]()

### Preprocessing Support

m2c supports C preprocessor directives within assembly files:

```mermaid
flowchart TD
    Line["Assembly Line"]
    IsPreproc{"C preprocessor<br/>directive?"}
    Convert["Convert to asm syntax<br/># → ."]
    IsIfdef{"#ifdef/#ifndef<br/>#if?"}
    IsDefine{"#define?"}
    CheckDef["check_ifdef()<br/>or eval_cpp_if()"]
    UpdateDef["Update defines map"]
    IfdefLevel["Update ifdef_level"]
    Process["Process line normally"]
    Skip["Skip line"]
    
    Line --> IsPreproc
    IsPreproc -->|Yes| Convert
    IsPreproc -->|No| Process
    Convert --> IsIfdef
    IsIfdef -->|Yes| CheckDef
    CheckDef --> IfdefLevel
    IsIfdef -->|No| IsDefine
    IsDefine -->|Yes| UpdateDef
    IsDefine -->|No| Process
    
    IfdefLevel --> CheckActive{"ifdef_level == 0?"}
    CheckActive -->|Yes| Process
    CheckActive -->|No| Skip
    UpdateDef --> Process
```

**Sources:** [m2c/asm_file.py:375-447](), [m2c/asm_file.py:606-670]()

The `AsmState.defines` dictionary tracks defined macros, supporting `-D` and `-U` command-line flags. The parser uses an `ifdef_level` counter to handle nested conditional compilation blocks.

## Argument Parsing

Instruction arguments are parsed into a tagged union of types:

```mermaid
classDiagram
    class Argument {
        <<union>>
    }
    
    class Register {
        +str register_name
        +is_float() bool
        +arm_index() int
    }
    
    class AsmLiteral {
        +int value
        +as_s16() int
    }
    
    class AsmGlobalSymbol {
        +str symbol_name
    }
    
    class AsmAddressMode {
        +Register base
        +Argument addend
        +Optional~Writeback~ writeback
    }
    
    class BinOp {
        +str op
        +Argument lhs
        +Argument rhs
    }
    
    class Macro {
        +str macro_name
        +Argument argument
    }
    
    class RegisterList {
        +List~Register~ regs
    }
    
    Argument <|-- Register
    Argument <|-- AsmLiteral
    Argument <|-- AsmGlobalSymbol
    Argument <|-- AsmAddressMode
    Argument <|-- BinOp
    Argument <|-- Macro
    Argument <|-- RegisterList
    
    AsmAddressMode o-- Register
    AsmAddressMode o-- Argument
    BinOp o-- Argument
    Macro o-- Argument
    RegisterList o-- Register
```

**Sources:** [m2c/asm_instruction.py:27-148]()

The `parse_arg()` function recursively parses argument strings into these types:

### Argument Syntax Examples

| Syntax | Type | Example | Description |
|--------|------|---------|-------------|
| `$reg` | `Register` | `$a0`, `$sp` | Register reference |
| `#123` | `AsmLiteral` | `#42`, `#-5` | ARM immediate syntax |
| `0x100` | `AsmLiteral` | `123`, `-0x20` | Numeric literal |
| `symbol` | `AsmGlobalSymbol` | `func`, `var` | Symbol reference |
| `offset($base)` | `AsmAddressMode` | `16($sp)`, `0($a0)` | Memory address |
| `[$base, offset]` | `AsmAddressMode` | `[r0, 4]`, `[sp, -8]!` | ARM address mode |
| `%hi(sym)` | `Macro` | `%lo(var)`, `%got(x)` | MIPS reloc macro |
| `{r0-r3}` | `RegisterList` | `{r4, r5, lr}` | ARM register list |
| `expr + expr` | `BinOp` | `sym + 4`, `r0, lsl #2` | Binary operation |

**Sources:** [m2c/asm_instruction.py:302-524]()

### Constant Folding

The parser performs constant folding on `BinOp` expressions where both operands are literals:

```mermaid
flowchart LR
    BinOp["BinOp(+, 10, 20)"]
    ConstFold["constant_fold()"]
    Literal["AsmLiteral(30)"]
    
    BinOp --> ConstFold
    ConstFold --> Literal
    
    style ConstFold fill:#f9f9f9
```

This simplification happens during argument parsing and supports assembly-time arithmetic like `(sym3 * 2)` in test files.

**Sources:** [m2c/asm_instruction.py:256-283](), [tests/end_to_end/asm-arith/test.s:1-15]()

## Instruction Normalization

After parsing, instructions are normalized to canonical forms. This process is architecture-specific:

### MIPS Normalization

```mermaid
flowchart TD
    Input["AsmInstruction"]
    
    Li["li → lui + ori<br/>or addiu if small"]
    Move["move → or/addu"]
    Length2["neg, not → multi-arg"]
    Length3["add, sub, slt → 3-arg"]
    
    Input --> Li
    Input --> Move
    Input --> Length2
    Input --> Length3
    
    Li --> Output["Normalized"]
    Move --> Output
    Length2 --> Output
    Length3 --> Output
```

**Sources:** [m2c/arch_mips.py:822-936]()

Key MIPS normalizations include:
- `li` (load immediate) expansion: small values become `addiu`, large values become `lui` + `ori`
- Pseudo-instructions expanded to real instructions: `move $a, $b` → `or $a, $b, $zero`
- Two-operand instructions expanded to three: `neg $a, $b` → `subu $a, $zero, $b`

### ARM Normalization

```mermaid
flowchart TD
    Input["AsmInstruction"]
    
    ParseSuffix["parse_suffix()<br/>Extract cc, flags, direction"]
    CheckSuffix{"Condition<br/>code?"}
    StripCc["Strip cc suffix<br/>if == 'al'"]
    NormalizeArgs["Normalize arguments"]
    CheckLength{"Length 2/3<br/>instruction?"}
    Expand["Expand to 3-arg form"]
    
    Input --> ParseSuffix
    ParseSuffix --> CheckSuffix
    CheckSuffix -->|Yes| StripCc
    CheckSuffix -->|No| NormalizeArgs
    StripCc --> NormalizeArgs
    NormalizeArgs --> CheckLength
    CheckLength -->|Yes| Expand
    CheckLength -->|No| Output
    Expand --> Output["Normalized"]
```

**Sources:** [m2c/arch_arm.py:347-429](), [m2c/arch_arm.py:1057-1121]()

ARM-specific normalizations handle:
- Condition codes: `addne` → `add` + `ne` flag, `addal` → `add`
- Flag-setting suffix: `adds` vs `add`
- Direction suffix for `ldm`/`stm`: `ldmia`, `ldmdb`, etc.
- Thumb vs ARM syntax differences
- Memory size suffixes: `ldrb`, `ldrh`, `ldrsb`, etc.

### PowerPC Normalization

PowerPC normalization is minimal since PPC assembly syntax is already relatively normalized:

- Expansion of save/restore helper functions into individual loads/stores
- Branch-likely instruction handling
- Condition register bit extraction patterns

**Sources:** [m2c/arch_ppc.py:1110-1135]()

## Dependency Analysis

The final parsing stage converts `AsmInstruction` to `Instruction` with full dependency information:

```mermaid
flowchart LR
    subgraph "Architecture-Specific parse()"
        AsmInstr["AsmInstruction"]
        AnalyzeDeps["Analyze dependencies"]
        CreateInstr["Create Instruction"]
    end
    
    subgraph "Dependency Tracking"
        Inputs["inputs: List[Location]<br/>Registers/stack read"]
        Outputs["outputs: List[Location]<br/>Registers/stack written"]
        Clobbers["clobbers: List[Location]<br/>Invalidated values"]
    end
    
    AsmInstr --> AnalyzeDeps
    AnalyzeDeps --> Inputs
    AnalyzeDeps --> Outputs
    AnalyzeDeps --> Clobbers
    Inputs --> CreateInstr
    Outputs --> CreateInstr
    Clobbers --> CreateInstr
    CreateInstr --> Instr["Instruction"]
```

**Sources:** [m2c/arch_mips.py:708-1093](), [m2c/arch_arm.py:1123-1772](), [m2c/arch_ppc.py:1137-1676]()

For example, `addiu $a0, $sp, 16` has:
- **inputs**: `[$sp]` - reads stack pointer
- **outputs**: `[$a0]` - writes to `$a0`
- **clobbers**: `[]` - nothing invalidated

While `jal func` has:
- **inputs**: varies by ABI
- **outputs**: return value registers
- **clobbers**: all caller-saved registers

This dependency information is critical for control flow analysis and later stages of decompilation.

## Architecture-Specific Features

### MIPS: Delay Slots

MIPS instructions that jump or branch have delay slots - the instruction immediately following always executes:

```mermaid
flowchart LR
    Branch["beq $a0, $zero, .label"]
    Delay["addiu $v0, $zero, 1"]
    Label[".label:"]
    
    Branch -->|"Always executes"| Delay
    Delay --> Label
    
    Note["has_delay_slot = True<br/>on Branch instruction"]
```

**Sources:** [m2c/flow_graph.py:181-188](), [m2c/arch_mips.py:1014-1026]()

The `Instruction.has_delay_slot` flag marks these instructions. The flow graph builder handles delay slots specially during block construction.

### ARM: Conditional Execution

ARM instructions can have condition codes that determine whether they execute:

```mermaid
flowchart TD
    Instr["addne $r0, $r1, $r2"]
    ParseSuffix["parse_suffix()<br/>Returns 'add', Cc.NE"]
    CheckCond{"Condition<br/>satisfied?"}
    Execute["Execute instruction"]
    Skip["Skip (nop)"]
    
    Instr --> ParseSuffix
    ParseSuffix --> CheckCond
    CheckCond -->|Yes| Execute
    CheckCond -->|No| Skip
```

**Sources:** [m2c/arch_arm.py:280-345](), [m2c/arch_arm.py:560-673]()

The `ConditionalInstrPattern` converts conditionally-executed instructions into explicit branches and blocks, making control flow analysis simpler.

### PowerPC: Special Registers

PowerPC has several special-purpose registers that require tracking:

| Register | Purpose | Usage |
|----------|---------|-------|
| `lr` | Link register | Stores return address for `bl` |
| `ctr` | Count register | Loop counter for `bdnz` |
| `cr0_lt`, `cr0_gt`, `cr0_eq` | Condition bits | Comparison results |
| `r2`, `r13` | Small data pointers | Like MIPS `$gp` |

**Sources:** [m2c/arch_ppc.py:421-493]()

These registers appear as `Location` objects in instruction dependency lists and are tracked through the control flow graph.

## Data Section Parsing

Assembly files contain both code and data sections. The parser handles various data directives:

```mermaid
flowchart TD
    Directive[".word/.byte/.ascii/etc."]
    IsData{"In data<br/>section?"}
    CreateEntry["new_data_label()"]
    ParseValue{"Value type?"}
    Literal["Numeric literal"]
    Symbol["Symbol reference"]
    String["String data"]
    
    Directive --> IsData
    IsData -->|No| Skip["Ignore"]
    IsData -->|Yes| CreateEntry
    CreateEntry --> ParseValue
    ParseValue --> Literal
    ParseValue --> Symbol
    ParseValue --> String
    
    Literal --> ByteData["new_data_bytes()"]
    Symbol --> SymData["new_symbolic_data()"]
    String --> StrData["new_data_bytes()<br/>is_string=True"]
```

**Sources:** [m2c/asm_file.py:194-223](), [m2c/asm_file.py:678-781]()

The `AsmData` structure maps symbol names to `AsmDataEntry` objects containing:
- Raw byte data
- Symbolic references (pointers to other symbols)
- Metadata: `is_readonly`, `is_string`, `is_bss`, `is_text`

This data is used during translation to recognize constants loaded from read-only memory.

## Register Formatting

The `RegFormatter` class maintains bidirectional mapping between register names used in source assembly and m2c's internal register representation:

```mermaid
flowchart LR
    subgraph "Input Assembly"
        InputName["a1, v0, AT"]
    end
    
    subgraph "RegFormatter"
        Parse["parse_and_store()"]
        UsedNames["used_names: Dict"]
        Format["format()"]
    end
    
    subgraph "Internal Representation"
        InternalReg["$a1, $v0, $at"]
    end
    
    subgraph "Output C Code"
        OutputName["a1, v0, AT"]
    end
    
    InputName --> Parse
    Parse --> UsedNames
    Parse --> InternalReg
    InternalReg --> Format
    Format --> UsedNames
    Format --> OutputName
```

**Sources:** [m2c/asm_instruction.py:190-214]()

This ensures that generated C code uses the same register naming conventions as the input assembly, improving readability and matching the original style.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/c_types.py](m2c/c_types.py)
- [m2c/types.py](m2c/types.py)
- [m2c_pycparser/c_lexer.py](m2c_pycparser/c_lexer.py)
- [m2c_pycparser/c_parser.py](m2c_pycparser/c_parser.py)
- [m2c_pycparser/plyparser.py](m2c_pycparser/plyparser.py)
- [tests/end_to_end/array-access/irix-g.s](tests/end_to_end/array-access/irix-g.s)
- [tests/end_to_end/array-access/irix-o2.s](tests/end_to_end/array-access/irix-o2.s)
- [tests/end_to_end/array-access/orig.c](tests/end_to_end/array-access/orig.c)
- [tests/end_to_end/complicated_context/irix-o2-typemap-out.c](tests/end_to_end/complicated_context/irix-o2-typemap-out.c)
- [tests/end_to_end/complicated_context/orig.c](tests/end_to_end/complicated_context/orig.c)
- [tests/end_to_end/union_override/ctx.h](tests/end_to_end/union_override/ctx.h)
- [tests/end_to_end/union_override/test-flags.txt](tests/end_to_end/union_override/test-flags.txt)
- [tests/end_to_end/union_override/test-out.c](tests/end_to_end/union_override/test-out.c)
- [tests/end_to_end/union_override/test.s](tests/end_to_end/union_override/test.s)
- [tests/end_to_end/union_override_samesize/ctx.h](tests/end_to_end/union_override_samesize/ctx.h)
- [tests/end_to_end/union_override_samesize/test-flags.txt](tests/end_to_end/union_override_samesize/test-flags.txt)
- [tests/end_to_end/union_override_samesize/test-out.c](tests/end_to_end/union_override_samesize/test-out.c)
- [tests/end_to_end/union_override_samesize/test.s](tests/end_to_end/union_override_samesize/test.s)

</details>



## Purpose and Scope

The Type System is m2c's mechanism for inferring, tracking, and refining type information during the decompilation process. It enables the decompiler to transform low-level assembly operations into well-typed C code by progressively learning about the types of registers, stack variables, and memory locations.

This page provides an overview of the type system architecture and its major components. For detailed information about:
- Parsing C header files to extract type definitions, see [Type Parsing from C Headers](#3.3.1)
- The type inference algorithm and unification process, see [Type Inference and Unification](#3.3.2)
- How types are used during IR translation, see [Decompilation Pipeline](#3.1)

---

## Two-Layer Architecture

The type system consists of two distinct layers that serve complementary purposes:

1. **External Layer (`c_types.py`)**: Parses C header files to extract known type definitions, creating an immutable `TypeMap` containing struct layouts, function signatures, and typedefs.

2. **Internal Layer (`types.py`)**: Provides a mutable `Type` representation that can be progressively refined during decompilation through type unification and inference.

**Diagram: Type System Architecture**

```mermaid
graph TB
    subgraph External["External Layer (c_types.py)"]
        Headers["C Header Files<br/>.c/.h context files"]
        Pycparser["pycparser<br/>C AST Parser"]
        TypeMap["TypeMap<br/>Immutable type database"]
        
        Headers --> Pycparser
        Pycparser --> TypeMap
    end
    
    subgraph Internal["Internal Layer (types.py)"]
        TypePool["TypePool<br/>Struct registry"]
        Type["Type<br/>Mutable type wrapper"]
        TypeData["TypeData<br/>Union-find node"]
        
        Type --> TypeData
        TypePool --> Type
    end
    
    subgraph Operations["Type Operations"]
        Unify["unify()<br/>Union-find merge"]
        GetField["get_field()<br/>Struct field lookup"]
        ToCType["_to_ctype()<br/>Convert to C AST"]
    end
    
    TypeMap -.provides context.-> TypePool
    TypeMap -.initializes.-> Type
    
    Type --> Unify
    Type --> GetField
    Type --> ToCType
    
    style TypeMap fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TypeData fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [m2c/c_types.py:1-866](), [m2c/types.py:1-200]()

---

## External Layer: C Type Parsing

### TypeMap Structure

The `TypeMap` class stores all type information extracted from C context files. It is built by parsing C headers using the `pycparser` library and serves as a read-only reference throughout decompilation.

| TypeMap Field | Purpose | Example |
|---------------|---------|---------|
| `typedefs` | Type aliases | `typedef int Int;` |
| `var_types` | Global variable types | `int global_counter;` |
| `functions` | Function signatures | `void func(int x);` |
| `structs` | Struct/union layouts | `struct Point { int x, y; }` |
| `enums` | Enum definitions and values | `enum Color { RED = 0, ... }` |
| `enum_values` | Enum constant values | `RED` → `0` |

Sources: [m2c/c_types.py:94-111]()

### Building the TypeMap

The `build_typemap()` function processes context files sequentially, maintaining parser state across multiple files:

```mermaid
flowchart LR
    Input["Context Files<br/>(.c, .h)"]
    Preprocess["Preprocessing<br/>strip_comments()<br/>process_ifdef()<br/>strip_macro_defs()"]
    Parse["pycparser<br/>parse_c()"]
    Extract["Extract Types<br/>Visitor pattern"]
    Cache["TypeMap Cache<br/>(.m2c files)"]
    Output["TypeMap"]
    
    Input --> Preprocess
    Preprocess --> Parse
    Parse --> Extract
    Extract --> Output
    
    Cache -.cache hit.-> Output
    Output -.save.-> Cache
```

Sources: [m2c/c_types.py:712-813](), [m2c/c_types.py:684-709]()

Key functions:
- `build_typemap()` [m2c/c_types.py:712-813]() - Main entry point, handles caching
- `parse_c()` [m2c/c_types.py:684-709]() - Wrapper around pycparser with scope tracking
- `parse_struct()` [m2c/c_types.py:439-451]() - Parses struct/union definitions
- `parse_function()` [m2c/c_types.py:266-295]() - Extracts function signatures
- `parse_enum()` [m2c/c_types.py:400-423]() - Computes enum values

### Struct Layout Parsing

The type system computes precise struct layouts, including field offsets, sizes, and alignment:

**Diagram: Struct Parsing Process**

```mermaid
graph TD
    StructDecl["ca.Struct/ca.Union<br/>from pycparser"]
    ParseStruct["parse_struct()"]
    FieldLoop["Iterate through<br/>struct.decls"]
    
    ComputeOffset["Compute field offset<br/>with alignment"]
    HandleBitfield["Handle bitfield<br/>bit packing"]
    HandleAnon["Handle anonymous<br/>struct/union"]
    
    StructObj["Struct object<br/>fields: Dict[offset, List[StructField]]<br/>size, align"]
    
    StructDecl --> ParseStruct
    ParseStruct --> FieldLoop
    FieldLoop --> ComputeOffset
    FieldLoop --> HandleBitfield
    FieldLoop --> HandleAnon
    ComputeOffset --> StructObj
    HandleBitfield --> StructObj
    HandleAnon --> StructObj
```

Sources: [m2c/c_types.py:484-613]()

Important features:
- **Alignment handling**: Fields are aligned according to their type's alignment requirements [m2c/c_types.py:581]()
- **Bitfield support**: Packs bitfields from high to low bits within each byte [m2c/c_types.py:539-571]()
- **Anonymous structs/unions**: Flattens fields into the parent struct [m2c/c_types.py:521-531]()
- **Union handling**: All fields start at offset 0, size is max of all fields [m2c/c_types.py:489-504]()

---

## Internal Layer: Mutable Type Representation

### TypeData: Union-Find Structure

`TypeData` is the core data structure for type information. It uses a union-find (disjoint-set) algorithm to represent type equivalence classes. When two types are unified, their `TypeData` nodes are merged into a single equivalence class.

**Diagram: TypeData Structure**

```mermaid
graph TB
    subgraph TypeData["TypeData Fields"]
        Kind["kind: int<br/>K_INT | K_PTR | K_FLOAT<br/>K_FN | K_VOID | K_ARRAY | K_STRUCT"]
        LikelyKind["likely_kind: int<br/>Subset of kind"]
        SizeBits["size_bits: Optional[int]<br/>8, 16, 32, 64, None"]
        UFParent["uf_parent: Optional[TypeData]<br/>Union-find parent pointer"]
        
        Sign["sign: int<br/>SIGNED | UNSIGNED | ANY_SIGN"]
        PtrTo["ptr_to: Optional[Type]<br/>For K_PTR, K_ARRAY"]
        FnSig["fn_sig: Optional[FunctionSignature]<br/>For K_FN"]
        Struct["struct: Optional[StructDeclaration]<br/>For K_STRUCT"]
        ArrayDim["array_dim: Optional[int]<br/>Array dimension"]
        Enum["enum: Optional[Enum]<br/>For K_INT enums"]
    end
```

Sources: [m2c/types.py:137-185]()

**Type Kind Flags** (bit flags that can be combined):
- `K_INT` (0x01) - Integer types
- `K_PTR` (0x02) - Pointer types
- `K_FLOAT` (0x04) - Floating-point types
- `K_FN` (0x08) - Function types
- `K_VOID` (0x10) - Void type
- `K_ARRAY` (0x20) - Array types
- `K_STRUCT` (0x40) - Struct/union types

Sources: [m2c/types.py:139-148]()

### Type: Wrapper with Operations

The `Type` class wraps a `TypeData` and provides high-level operations:

**Diagram: Type Operations**

```mermaid
graph LR
    subgraph TypeQueries["Type Query Methods"]
        IsFloat["is_float()"]
        IsPointer["is_pointer()"]
        IsInt["is_int()"]
        IsStruct["is_struct()"]
        GetSize["get_size_bits()"]
    end
    
    subgraph TypeModification["Type Modification"]
        Unify["unify(other: Type)<br/>Merge type equivalence classes"]
        Weaken["weaken_void_ptr()<br/>Convert void* to generic ptr"]
        Decay["decay()<br/>Array to pointer decay"]
    end
    
    subgraph TypeTraversal["Type Traversal"]
        GetField["get_field(offset, target_size)<br/>Find struct field at offset"]
        GetDerefField["get_deref_field(offset)<br/>Find field through pointer"]
        GetPointerTarget["get_pointer_target()<br/>Get pointer target type"]
    end
    
    subgraph TypeConversion["Type Conversion"]
        ToDecl["to_decl(name, fmt)<br/>Format as C declaration"]
        ToCType["_to_ctype(seen, fmt)<br/>Convert to pycparser CType"]
    end
```

Sources: [m2c/types.py:190-836]()

---

## Type Unification Algorithm

Type unification is the core operation that enables type inference. When two types are unified, m2c attempts to merge their type information while ensuring consistency.

**Diagram: Unification Process**

```mermaid
flowchart TD
    Start["unify(self, other)"]
    GetReps["Get representative TypeData<br/>x = self.data()<br/>y = other.data()"]
    CheckSame{"x is y?"}
    CheckCycle{"x or y in seen?"}
    
    CheckSize{"Both have size_bits<br/>and they differ?"}
    ComputeIntersection["Compute intersection<br/>kind = x.kind & y.kind<br/>likely_kind = x.likely_kind & y.likely_kind<br/>sign = x.sign & y.sign"]
    
    CheckConsistent{"kind != 0<br/>and sign != 0?"}
    
    RecursiveUnify["Recursively unify<br/>ptr_to, fn_sig, struct"]
    
    MergeData["Merge data into x<br/>Set y.uf_parent = x"]
    
    ReturnTrue["return True"]
    ReturnFalse["return False"]
    
    Start --> GetReps
    GetReps --> CheckSame
    CheckSame -->|Yes| ReturnTrue
    CheckSame -->|No| CheckCycle
    CheckCycle -->|Yes| ReturnFalse
    CheckCycle -->|No| CheckSize
    CheckSize -->|Yes| ReturnFalse
    CheckSize -->|No| ComputeIntersection
    ComputeIntersection --> CheckConsistent
    CheckConsistent -->|No| ReturnFalse
    CheckConsistent -->|Yes| RecursiveUnify
    RecursiveUnify --> MergeData
    MergeData --> ReturnTrue
```

Sources: [m2c/types.py:204-295]()

Key unification rules:
1. **Size compatibility**: Types with different `size_bits` cannot unify [m2c/types.py:228-232]()
2. **Kind intersection**: The unified kind is the intersection of both kinds [m2c/types.py:234]()
3. **Sign intersection**: For integer types, signs must be compatible [m2c/types.py:242]()
4. **Recursive unification**: Pointer targets, function signatures, and struct types are recursively unified [m2c/types.py:260-276]()
5. **Struct recursion prevention**: Types cannot unify if one is a field newly added within the other [m2c/types.py:280-283]()

---

## Struct Field Access

The `get_field()` method locates fields within struct, union, and array types at specific byte offsets. This is critical for inferring struct member accesses from assembly memory operations.

**Diagram: Field Resolution Process**

```mermaid
flowchart TD
    Start["get_field(offset, target_size)"]
    CheckNegative{"offset < 0?"}
    CheckArray{"Is array type?"}
    CheckStruct{"Is struct type?"}
    
    ComputeIndex["Compute array index<br/>index = offset // element_size<br/>remaining = offset % element_size"]
    RecurseElement["Recurse into element<br/>element.get_field(remaining)"]
    PrependIndex["Prepend index to path"]
    
    FindFields["fields_containing_offset(offset)<br/>Get all fields at offset"]
    CheckBitfields{"Has bitfields?"}
    
    TryEachField["Try each field<br/>Recursively check subfield"]
    CheckMatch{"Exact size match?"}
    
    AddNewField["Add new field to struct<br/>field_name = unk_{offset:X}"]
    
    ReturnPath["Return (path, type, remaining)"]
    ReturnNone["Return (None, Type.any(), 0)"]
    
    Start --> CheckNegative
    CheckNegative -->|Yes| ReturnNone
    CheckNegative -->|No| CheckArray
    CheckArray -->|Yes| ComputeIndex
    CheckArray -->|No| CheckStruct
    
    ComputeIndex --> RecurseElement
    RecurseElement --> PrependIndex
    PrependIndex --> ReturnPath
    
    CheckStruct -->|Yes| FindFields
    CheckStruct -->|No| ReturnNone
    FindFields --> CheckBitfields
    CheckBitfields -->|Yes| ReturnNone
    CheckBitfields -->|No| TryEachField
    TryEachField --> CheckMatch
    CheckMatch -->|Yes| ReturnPath
    CheckMatch -->|No| AddNewField
    AddNewField --> ReturnPath
```

Sources: [m2c/types.py:436-560]()

### Field Resolution Examples

| Offset | Target Size | Type | Result |
|--------|-------------|------|--------|
| `0x10` | `4` | `struct A` | `(["field_at_0x10"], Type(int), 0)` |
| `0x10` | `None` | `struct A` | Best matching field at or before offset |
| `0x8` | `4` | `int[10]` | `([2], Type(int), 0)` - element 2 |
| `0x0` | `4` | `union U` | Chooses field based on `preferred_union_field` |

Union field disambiguation is controlled by the `--union-field` flag and stored in `TypePool.union_field_overrides` [m2c/types.py:46]().

Sources: [m2c/types.py:436-560](), [tests/end_to_end/union_override/]()

---

## TypePool: Struct Registry

`TypePool` maintains the set of all known struct types and provides operations for struct management:

| TypePool Field | Purpose |
|----------------|---------|
| `structs` | Set of all `StructDeclaration` objects |
| `structs_by_tag_name` | Map tag names to structs (e.g., `"Point"` → struct) |
| `structs_by_ctype` | Map pycparser ctypes to structs |
| `unknown_decls` | Map of unknown type names to placeholder Types |
| `union_field_overrides` | Map union names to preferred field names |

Sources: [m2c/types.py:31-47]()

Key methods:
- `get_struct_by_tag_name()` [m2c/types.py:76-93]() - Looks up struct by name in TypePool or TypeMap
- `add_struct()` [m2c/types.py:95-115]() - Registers a new struct definition
- `format_type_declarations()` [m2c/types.py:117-128]() - Formats all struct declarations as C code
- `prune_structs()` [m2c/types.py:130-134]() - Removes overlapping fields after inference

---

## Integration with Decompilation Pipeline

The type system is used throughout the decompilation pipeline:

**Diagram: Type Flow Through Pipeline**

```mermaid
flowchart LR
    subgraph Input["Input Stage"]
        Context["Context Files"]
        Assembly["Assembly Code"]
    end
    
    subgraph TypeSetup["Type Setup"]
        BuildTypeMap["build_typemap()<br/>Parse context"]
        CreateTypePool["TypePool()<br/>Initialize registry"]
        InitialTypes["Initial Type assignments<br/>Registers: Type.any()<br/>Known globals: from TypeMap"]
    end
    
    subgraph Translation["Translation Stage"]
        ParseInstr["Parse Instruction"]
        InferTypes["Infer operand types<br/>Memory: get_field()<br/>Operations: unify()"]
        RefineTypes["Refine through unification"]
    end
    
    subgraph Output["Output Stage"]
        FinalizeTypes["Finalize types<br/>prune_structs()"]
        FormatCode["Format as C code<br/>to_decl()"]
    end
    
    Context --> BuildTypeMap
    BuildTypeMap --> CreateTypePool
    CreateTypePool --> InitialTypes
    
    Assembly --> ParseInstr
    InitialTypes --> ParseInstr
    ParseInstr --> InferTypes
    InferTypes --> RefineTypes
    RefineTypes --> FinalizeTypes
    FinalizeTypes --> FormatCode
```

Sources: [m2c/c_types.py:712-813](), [m2c/types.py:31-134]()

### Usage Examples from Tests

**Array Access**: The type system infers array element types and indices from pointer arithmetic:
```c
// Assembly: lw $t0, 4($a0) where $a0 is int **
// Infers: array[1] access (offset 4 = index 1 * sizeof(int*))
```
Sources: [tests/end_to_end/array-access/orig.c:14-22](), [tests/end_to_end/array-access/irix-o2.s:6-8]()

**Union Field Selection**: The `--union-field` flag disambiguates union member access:
```c
// With --union-field TestUnion:int_field
arg0->data.int_field = arg1;  // Uses int_field, not float_field
```
Sources: [tests/end_to_end/union_override/test-flags.txt:1](), [tests/end_to_end/union_override/test-out.c:4]()

**Struct Layout Inference**: Unknown struct fields are added with generated names:
```c
struct_ptr->unk_10 = value;  // Field inferred at offset 0x10
```
Sources: [m2c/types.py:544-550]()

---

## Type Caching

To improve performance, TypeMaps can be cached to `.m2c` files using Python's `pickle` module. The cache is invalidated when:
- The `TypeMap.VERSION` constant changes [m2c/c_types.py:96]()
- The source file content changes (detected via SHA-256 hash) [m2c/c_types.py:728-732]()
- The parent TypeMap's hash changes (for multi-file contexts) [m2c/c_types.py:730]()

Sources: [m2c/c_types.py:734-746](), [m2c/c_types.py:804-811]()

---

## Summary

The type system provides m2c with the ability to:
1. **Parse** type definitions from C headers into an immutable `TypeMap`
2. **Infer** types during decompilation using mutable `Type` objects
3. **Unify** types through a union-find algorithm to propagate type constraints
4. **Resolve** struct field accesses at specific memory offsets
5. **Format** inferred types back into well-typed C declarations

The two-layer architecture separates known type information (from context files) from inferred type information (during decompilation), enabling progressive type refinement across multiple decompilation passes.

Sources: [m2c/c_types.py:1-866](), [m2c/types.py:1-1500]()

---

# Page: Type Parsing from C Headers

# Type Parsing from C Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/c_types.py](m2c/c_types.py)
- [m2c_pycparser/c_lexer.py](m2c_pycparser/c_lexer.py)
- [m2c_pycparser/c_parser.py](m2c_pycparser/c_parser.py)
- [m2c_pycparser/plyparser.py](m2c_pycparser/plyparser.py)
- [tests/end_to_end/array-access/irix-g.s](tests/end_to_end/array-access/irix-g.s)
- [tests/end_to_end/array-access/irix-o2.s](tests/end_to_end/array-access/irix-o2.s)
- [tests/end_to_end/array-access/orig.c](tests/end_to_end/array-access/orig.c)
- [tests/end_to_end/complicated_context/irix-o2-typemap-out.c](tests/end_to_end/complicated_context/irix-o2-typemap-out.c)
- [tests/end_to_end/complicated_context/orig.c](tests/end_to_end/complicated_context/orig.c)

</details>



## Purpose and Scope

This page documents how m2c parses C header files to extract type information using the pycparser library. This type information is stored in a `TypeMap` data structure and used throughout the decompilation process for type inference and code generation.

For information about how types are internally represented and unified during decompilation, see [Type Inference and Unification](#3.3.2). For the overall type system architecture, see [Type System](#3.3).

## Overview

m2c supports optional "context files" (C headers) that provide type information to guide the decompilation process. When context files are provided via `--context`, m2c parses them to extract:

- Type definitions (`typedef`)
- Struct and union layouts with field offsets
- Function signatures
- Enum definitions and values
- Global variable types

This type information is crucial for producing accurate decompiled output, especially for struct field accesses, function calls, and pointer types. Without context, m2c must infer all types from assembly alone, which is more error-prone.

The parsing process uses pycparser, a pure-Python C parser, to build an Abstract Syntax Tree (AST) of the C code. m2c then traverses this AST to populate a `TypeMap` with all relevant type information.

**Sources:** [m2c/c_types.py:1-32]()

## TypeMap Data Structure

The `TypeMap` class is the central data structure that stores all parsed type information. It maintains separate dictionaries for different categories of declarations:

```mermaid
classDiagram
    class TypeMap {
        +Dict~str,CType~ typedefs
        +Dict~str,CType~ var_types
        +Set~str~ vars_with_initializers
        +Dict~str,Function~ functions
        +Dict~Union[str,StructUnion],Struct~ structs
        +Dict~Union[str,StructUnion],TypeDecl~ struct_typedefs
        +Dict~Union[str,ca.Enum],Enum~ enums
        +Dict~str,int~ enum_values
        +CParserScope cparser_scope
        +str source_hash
    }
    
    class Function {
        +CType type
        +Optional~CType~ ret_type
        +Optional~List[Param]~ params
        +bool is_variadic
    }
    
    class Struct {
        +CType type
        +Dict~int,List[StructField]~ fields
        +Dict~int,List[BitField]~ bitfields
        +bool has_bitfields
        +int size
        +int align
    }
    
    class Enum {
        +Optional~str~ tag
        +Dict~int,str~ names
    }
    
    TypeMap --> Function
    TypeMap --> Struct
    TypeMap --> Enum
```

**Key fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `typedefs` | `Dict[str, CType]` | Maps typedef names to their underlying C types |
| `var_types` | `Dict[str, CType]` | Maps global variable names to their types |
| `functions` | `Dict[str, Function]` | Maps function names to their parsed signatures |
| `structs` | `Dict[Union[str, StructUnion], Struct]` | Maps struct/union names (or AST nodes) to their layouts |
| `enums` | `Dict[Union[str, ca.Enum], Enum]` | Maps enum names to their definitions |
| `enum_values` | `Dict[str, int]` | Maps individual enum constant names to their integer values |
| `cparser_scope` | `CParserScope` | Parser state for tracking typedef names across multiple files |

**Sources:** [m2c/c_types.py:94-111](), [m2c/c_types.py:39-92]()

## Build Process Flow

The `build_typemap()` function is the main entry point for parsing context files. It processes one or more header files sequentially, accumulating type information:

```mermaid
flowchart TD
    Start["build_typemap(source_paths)"] --> Loop["For each source_path"]
    Loop --> ReadFile["Read source file (UTF-8)"]
    ReadFile --> Hash["Compute SHA-256 hash"]
    Hash --> CheckCache{"Cache exists\nand valid?"}
    
    CheckCache -->|Yes| UseCache["Load TypeMap from cache"]
    UseCache --> NextFile
    
    CheckCache -->|No| Preprocess["Pre-process source"]
    Preprocess --> AddTypedefs["add_builtin_typedefs()"]
    AddTypedefs --> StripComments["strip_comments()"]
    StripComments --> ProcessIfdef["process_ifdef()"]
    ProcessIfdef --> StripMacros["strip_macro_defs()"]
    
    StripMacros --> ParseC["parse_c(source, scope)"]
    ParseC --> UpdateScope["Update cparser_scope"]
    UpdateScope --> ExtractTop["Extract top-level declarations"]
    ExtractTop --> VisitAST["Visitor.visit(ast)"]
    VisitAST --> SaveCache["Save TypeMap to cache"]
    
    SaveCache --> NextFile["Continue to next file"]
    NextFile --> Loop
    Loop --> Return["Return TypeMap"]
```

The caching mechanism stores pre-parsed `TypeMap` objects as pickled files with a `.m2c` extension. The cache is invalidated if:
- The source file content changes
- The `TypeMap.VERSION` constant changes
- The parent TypeMap (from previous files) changes

**Sources:** [m2c/c_types.py:712-813]()

## Pre-processing Pipeline

Before parsing with pycparser, the source code undergoes several pre-processing steps. This is necessary because m2c does not run a full C preprocessor for security, performance, and portability reasons:

```mermaid
flowchart LR
    Raw["Raw C Source"] --> AddBuiltin["add_builtin_typedefs()"]
    AddBuiltin --> Strip1["strip_comments()"]
    Strip1 --> Strip2["process_ifdef()"]
    Strip2 --> Strip3["strip_macro_defs()"]
    Strip3 --> Ready["Ready for pycparser"]
    
    AddBuiltin -.-> BuiltinNote["Adds u8, s32, f64, etc."]
    Strip1 -.-> CommentsNote["Removes // and /* */ comments"]
    Strip2 -.-> IfdefNote["Keeps #ifdef M2C blocks"]
    Strip3 -.-> MacrosNote["Strips #define directives"]
```

### Built-in Typedefs

m2c automatically adds common typedefs that it uses in output:

```
typedef unsigned char u8;
typedef char s8;
typedef unsigned short u16;
typedef short s16;
typedef unsigned int u32;
typedef int s32;
typedef unsigned long long u64;
typedef long long s64;
typedef float f32;
typedef double f64;
```

**Sources:** [m2c/c_types.py:616-632]()

### Comment Stripping

Comments are stripped using a regex that preserves string literals but removes both `//` and `/* */` style comments, replacing them with equivalent whitespace to preserve line numbers:

**Sources:** [m2c/c_types.py:635-648]()

### Ifdef Processing

The `process_ifdef()` function recognizes special `#ifdef M2C` blocks, keeping their content while discarding the `#else` branch. This allows context files to have dual purposes:

```c
#ifdef M2C
    // Types used by m2c
    typedef struct MyStruct MyStruct;
#else
    // Real definitions for compilation
    #include "mystruct.h"
#endif
```

**Sources:** [m2c/c_types.py:651-660]()

### Macro Definition Stripping

All `#define` directives are stripped since m2c doesn't perform macro expansion. Only the macro definitions themselves are removed; any usage of macros is left intact (and will cause a parse error if the macro is needed):

**Sources:** [m2c/c_types.py:663-681]()

## Parsing with pycparser

The `parse_c()` function wraps pycparser's `CParser` to maintain parser state across multiple files:

```mermaid
flowchart TD
    Start["parse_c(source, initial_scope)"] --> CreateParser["Create CParser instance"]
    CreateParser --> InitScope["Initialize _scope_stack with initial_scope"]
    InitScope --> Parse["cparser.parse(source)"]
    
    Parse -->|Success| ReturnAST["Return (AST, updated_scope)"]
    Parse -->|ParseError| FormatError["Format error message with line/column"]
    FormatError --> Raise["Raise DecompFailure"]
```

The `_scope_stack` is crucial for proper typedef handling. It tracks which identifiers are typedefs versus regular variables in each scope. This state must be preserved when parsing multiple files sequentially because typedefs from one file affect parsing of the next:

```c
// File 1: defines MyType
typedef int MyType;

// File 2: uses MyType
MyType global_var;  // Parser needs to know MyType is a typedef
```

**Sources:** [m2c/c_types.py:684-709](), [m2c_pycparser/c_parser.py:117-150]()

## Type Extraction via Visitor Pattern

After parsing produces an AST, m2c extracts type information using a two-pass approach:

### First Pass: Top-Level Items

The first pass processes top-level declarations to populate `typedefs` and `functions`:

| Item Type | Action |
|-----------|--------|
| `ca.Typedef` | Add to `typedefs` dict; if typedef of struct/union, add to `struct_typedefs` |
| `ca.FuncDef` | Parse function definition and add to `functions` dict |
| `ca.Decl` with `FuncDecl` | Parse function declaration and add to `functions` dict |

**Sources:** [m2c/c_types.py:757-776]()

### Second Pass: AST Visitor

The second pass uses a `Visitor` class (NodeVisitor pattern from pycparser) to recursively traverse the entire AST:

```mermaid
classDiagram
    class Visitor {
        +visit_Struct(struct)
        +visit_Union(union)
        +visit_Decl(decl)
        +visit_Enum(enum)
        +visit_FuncDef(fn)
    }
    
    note for Visitor "Inherits from ca.NodeVisitor\nAutomatic recursive traversal"
```

The visitor methods:

- `visit_Struct()` / `visit_Union()`: Call `parse_struct()` to compute struct layout
- `visit_Decl()`: Add variable types to `var_types` dict, tracking initializers
- `visit_Enum()`: Call `parse_enum()` to compute enum values
- `visit_FuncDef()`: Add function types to `var_types` dict

**Sources:** [m2c/c_types.py:778-802]()

## Struct and Enum Parsing

### Struct Layout Computation

The `parse_struct()` function computes complete struct layouts including field offsets, sizes, alignment, and bitfield handling:

```mermaid
flowchart TD
    Start["parse_struct(struct, typemap)"] --> Check{"struct.decls\nexists?"}
    Check -->|No| Error["Raise UndefinedStructError"]
    Check -->|Yes| DoIt["do_parse_struct()"]
    
    DoIt --> IterFields["For each field declaration"]
    IterFields --> CheckType{"Field type?"}
    
    CheckType -->|Bitfield| HandleBit["Compute bit offset\nCheck alignment boundary"]
    CheckType -->|Anonymous struct/union| Flatten["Flatten fields into parent"]
    CheckType -->|Regular field| AlignField["Align offset to field alignment\nAdd to fields dict"]
    
    HandleBit --> NextField
    Flatten --> NextField
    AlignField --> NextField
    NextField --> IterFields
    
    IterFields --> ComputeSize["Compute total size\nAlign to struct alignment"]
    ComputeSize --> Return["Return Struct object"]
```

**Key features:**

- **Field alignment**: Each field is aligned to its natural alignment (e.g., `int` fields aligned to 4 bytes)
- **Bitfield packing**: Bitfields are packed high-to-low within each byte, respecting alignment boundaries
- **Anonymous members**: Anonymous structs/unions have their fields flattened into the parent
- **Union handling**: All union fields start at offset 0; size is maximum of all members

**Example from test:**

```c
struct SomeStruct {
    Int int_field;           // offset 0x0
    float float_field;       // offset 0x4
    void *pointer_field;     // offset 0x8
    union SomeUnion data_field;  // offset 0x10
    // ... more fields
};
```

Results in:

```
SomeStruct: size 0x330, align 8
  0x0: int_field (Int)
  0x4: float_field (float)
  0x8: pointer_field (void *)
  0x10: data_field (union SomeUnion)
```

**Sources:** [m2c/c_types.py:439-452](), [m2c/c_types.py:484-613](), [tests/end_to_end/complicated_context/irix-o2-typemap-out.c:13-82]()

### Enum Value Computation

The `parse_enum()` function evaluates enum constant values, supporting complex constant expressions:

```mermaid
flowchart TD
    Start["parse_enum(enum, typemap)"] --> CreateEnum["Create Enum object"]
    CreateEnum --> InitValue["next_value = 0"]
    InitValue --> IterEnum["For each enumerator"]
    
    IterEnum --> HasInit{"Has initializer?"}
    HasInit -->|Yes| ParseConst["parse_constant_int(init)"]
    HasInit -->|No| UseNext["value = next_value"]
    
    ParseConst --> SetValue["Set value"]
    UseNext --> SetValue
    SetValue --> Increment["next_value = value + 1"]
    Increment --> Record["enum_values[name] = value\nenum.names[value] = name"]
    Record --> IterEnum
    
    IterEnum --> Done["Store in typemap.enums"]
```

**Sources:** [m2c/c_types.py:400-424]()

## Constant Expression Evaluation

The `parse_constant_int()` function evaluates compile-time constant expressions, which is necessary for:

- Array dimensions: `char arr[BUFFER_SIZE * 2]`
- Enum values: `THIRD_ELEM = SECOND_ELEM * 3`
- Bitfield widths: `int field : FIELD_WIDTH`

**Supported operations:**

| Category | Operators |
|----------|-----------|
| Arithmetic | `+`, `-`, `*`, `/`, `%` |
| Bitwise | `&`, `\|`, `^`, `~`, `<<`, `>>` |
| Logical | `&&`, `\|\|`, `!` |
| Comparison | `<`, `<=`, `>`, `>=`, `==`, `!=` |
| Other | Ternary `?:`, sizeof, _Alignof, casts |

**Special handling:**

- **Short-circuit evaluation**: `0 && (1/0)` evaluates to 0 without error
- **Division/modulo**: Implements C's "toward zero" rounding
- **Casts**: Wraps values to the target type's range
- **Enum references**: Looks up values in `typemap.enum_values`

**Example from test:**

```c
enum SomeEnum {
    FIRST_ELEM,              // 0
    SECOND_ELEM = 2,         // 2
    THIRD_ELEM = SECOND_ELEM * 3,  // 6
    FOURTH_ELEM,             // 7
};

struct SomeStruct {
    char array_arithmetic_6[SECOND_ELEM];      // [2]
    char array_arithmetic_10[16 + 5 / 2];      // [18]
    char array_arithmetic_18[16 + (0 && (1/0))]; // [16]
    char array_arithmetic_36[16 + sizeof(s32)]; // [20]
};
```

**Sources:** [m2c/c_types.py:310-397](), [tests/end_to_end/complicated_context/orig.c:16-96]()

## Caching Mechanism

To avoid re-parsing large header files on every invocation, m2c caches parsed `TypeMap` objects:

```mermaid
flowchart TD
    Start["Process source file"] --> ComputeHash["Compute hash:\n- TypeMap.VERSION\n- Parent hash\n- Source content"]
    ComputeHash --> CachePath["cache_path = source_path + '.m2c'"]
    CachePath --> CheckFile{"Cache file\nexists?"}
    
    CheckFile -->|No| ParseNew["Parse and build TypeMap"]
    CheckFile -->|Yes| LoadCache["Load pickled TypeMap"]
    LoadCache --> CheckHash{"Hash\nmatches?"}
    
    CheckHash -->|No| ParseNew
    CheckHash -->|Yes| UseCache["Use cached TypeMap"]
    
    ParseNew --> SaveNew["Pickle TypeMap to cache file"]
    SaveNew --> Continue
    UseCache --> Continue["Continue processing"]
```

**Cache invalidation:**

The cache is invalidated when:
1. **Source content changes**: Any modification to the header file
2. **Version changes**: `TypeMap.VERSION` is incremented when the TypeMap structure changes
3. **Parent changes**: If parsing multiple files, a change in an earlier file invalidates later caches

**Cache location:**

For a context file `ctx.c`, the cache is stored at `ctx.c.m2c` in the same directory.

**Security note:**

Unpickling is potentially dangerous (can execute arbitrary code). The cache should only be enabled in trusted environments. The web interface disables caching.

**Sources:** [m2c/c_types.py:728-811]()

## Integration with Decompilation

Once built, the `TypeMap` is passed to the decompilation pipeline where it serves multiple purposes:

- **Stack frame analysis**: Variable types inform stack slot interpretation
- **Register allocation**: Function parameter types guide register usage analysis  
- **Struct field access**: Field offsets and types enable accurate pointer arithmetic decompilation
- **Function calls**: Parameter and return types improve call site decompilation
- **Type inference**: Known types serve as constraints for the type unification algorithm (see [Type Inference and Unification](#3.3.2))

**Sources:** [m2c/c_types.py:1-4]()

---

# Page: Type Inference and Unification

# Type Inference and Unification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/types.py](m2c/types.py)
- [run_tests.py](run_tests.py)
- [tests/end_to_end/union_override/ctx.h](tests/end_to_end/union_override/ctx.h)
- [tests/end_to_end/union_override/test-flags.txt](tests/end_to_end/union_override/test-flags.txt)
- [tests/end_to_end/union_override/test-out.c](tests/end_to_end/union_override/test-out.c)
- [tests/end_to_end/union_override/test.s](tests/end_to_end/union_override/test.s)
- [tests/end_to_end/union_override_samesize/ctx.h](tests/end_to_end/union_override_samesize/ctx.h)
- [tests/end_to_end/union_override_samesize/test-flags.txt](tests/end_to_end/union_override_samesize/test-flags.txt)
- [tests/end_to_end/union_override_samesize/test-out.c](tests/end_to_end/union_override_samesize/test-out.c)
- [tests/end_to_end/union_override_samesize/test.s](tests/end_to_end/union_override_samesize/test.s)

</details>



## Purpose and Scope

This page describes m2c's type inference and unification system, which progressively refines type information during decompilation. The system uses a union-find data structure to track type equivalences and a constraint-based unification algorithm to merge compatible types.

For information about how types are initially parsed from C header files, see [Type Parsing from C Headers](#3.3.1). For the broader type system architecture, see [Type System](#3.3).

## Type Inference Overview

Type inference in m2c is a constraint-based system that starts with minimal type information and progressively refines it through multiple passes. Each operation on an expression (arithmetic, memory access, function call) adds constraints that narrow down the possible types.

```mermaid
flowchart TB
    Initial["Initial Type Assignment<br/>Type.any() or Type.any_reg()"]
    
    subgraph Constraints["Type Constraints from Operations"]
        ArithOp["Arithmetic Operations<br/>add/sub → intish<br/>fadd/fsub → floatish"]
        MemOp["Memory Operations<br/>lw → s32<br/>lbu → u8"]
        ShiftOp["Shift Operations<br/>logical shift → unsigned<br/>arithmetic shift → signed"]
        FuncCall["Function Calls<br/>Match parameter types<br/>from signature"]
    end
    
    Unify["Type.unify()<br/>Merge compatible types"]
    
    Representative["TypeData.get_representative()<br/>Follow union-find links"]
    
    Refined["Refined Type<br/>More specific kind/size/sign"]
    
    MultiPass["Multiple Passes<br/>--passes N"]
    
    Initial --> Constraints
    Constraints --> Unify
    Unify --> Representative
    Representative --> Refined
    Refined --> MultiPass
    MultiPass --> Constraints
    
    style Unify fill:#ffcccc,stroke:#333,stroke-width:2px
    style Representative fill:#ccffcc,stroke:#333,stroke-width:2px
```

**Sources:** [m2c/types.py:190-295]()

## Union-Find Data Structure

m2c uses a union-find (disjoint-set) data structure to efficiently track type equivalences. When two types are unified, they become permanently equal, sharing the same underlying `TypeData`.

### TypeData Structure

```mermaid
classDiagram
    class TypeData {
        +int kind
        +int likely_kind
        +int size_bits
        +TypeData uf_parent
        +int sign
        +Type ptr_to
        +FunctionSignature fn_sig
        +int array_dim
        +StructDeclaration struct
        +Enum enum
        +Set new_field_within
        +get_representative() TypeData
    }
    
    class Type {
        -TypeData _data
        +unify(Type other) bool
        +data() TypeData
        +is_float() bool
        +is_pointer() bool
        +is_int() bool
        +get_field(int offset) GetFieldResult
    }
    
    TypeData --> TypeData : uf_parent
    Type --> TypeData : _data
    
    note for TypeData "Union-Find Representative:\nFollows uf_parent links\nuntil reaching root"
```

**Sources:** [m2c/types.py:137-185](), [m2c/types.py:190-301]()

The `uf_parent` field implements path compression: when `get_representative()` is called, it follows parent links and updates all intermediate nodes to point directly to the root:

| Initial State | After get_representative() |
|---------------|---------------------------|
| TypeData A → B → C → D (root) | TypeData A → D (root) |
|  | TypeData B → D (root) |
|  | TypeData C → D (root) |

**Sources:** [m2c/types.py:171-184]()

## Type Unification Algorithm

The `Type.unify()` method attempts to merge two types by finding their common constraints. If successful, it updates one `TypeData` to be the parent of the other in the union-find structure.

### Unification Process Flow

```mermaid
flowchart TD
    Start["unify(self, other)"]
    
    GetReps["x = self.data()<br/>y = other.data()"]
    
    CheckSame{"x is y?"}
    SameReturn["return True"]
    
    CheckSeen{"x or y in seen?"}
    CycleReturn["return False<br/>(cycle detected)"]
    
    AddSeen["seen = seen | {x, y}"]
    
    CheckSize{"Size compatible?<br/>size_bits match or<br/>at least one is None"}
    SizeReturn["return False"]
    
    ComputeKind["kind = x.kind & y.kind<br/>likely_kind = x.likely_kind & y.likely_kind<br/>sign = x.sign & y.sign"]
    
    MergeFields["Merge fields:<br/>size_bits, ptr_to, fn_sig,<br/>array_dim, struct, enum"]
    
    ValidateKind{"kind == 0 or<br/>sign == 0?"}
    InvalidReturn["return False"]
    
    RecursiveUnify["Recursively unify:<br/>ptr_to types<br/>fn_sig signatures<br/>struct declarations"]
    
    RecursiveFail{"Recursive<br/>unify failed?"}
    RecFailReturn["return False"]
    
    UpdateX["Update x with merged values"]
    SetParent["y.uf_parent = x"]
    SuccessReturn["return True"]
    
    Start --> GetReps
    GetReps --> CheckSame
    CheckSame -->|Yes| SameReturn
    CheckSame -->|No| CheckSeen
    CheckSeen -->|Yes| CycleReturn
    CheckSeen -->|No| AddSeen
    AddSeen --> CheckSize
    CheckSize -->|No| SizeReturn
    CheckSize -->|Yes| ComputeKind
    ComputeKind --> MergeFields
    MergeFields --> ValidateKind
    ValidateKind -->|Yes| InvalidReturn
    ValidateKind -->|No| RecursiveUnify
    RecursiveUnify --> RecursiveFail
    RecursiveFail -->|Yes| RecFailReturn
    RecursiveFail -->|No| UpdateX
    UpdateX --> SetParent
    SetParent --> SuccessReturn
```

**Sources:** [m2c/types.py:204-295]()

### Type Kind Constraints

The `kind` field uses bit flags to represent possible type categories. Unification computes the bitwise AND to find compatible kinds:

| TypeData Field | Possible Values | Description |
|----------------|-----------------|-------------|
| `kind` | `K_INT`, `K_PTR`, `K_FLOAT`, `K_FN`, `K_VOID`, `K_ARRAY`, `K_STRUCT` | Allowed type categories |
| `likely_kind` | Subset of `kind` | Preferred type categories based on usage |
| `sign` | `SIGNED`, `UNSIGNED`, `ANY_SIGN` | Signedness for integer types |
| `size_bits` | `8`, `16`, `32`, `64`, `128`, or `None` | Type size in bits |

**Sources:** [m2c/types.py:139-153]()

### Unification Examples

```python
# Example 1: Unifying any_reg() with s32()
Type.any_reg()    # kind=K_ANYREG (int|ptr|float), size=None
Type.s32()        # kind=K_INT, size=32, sign=SIGNED
# Result: kind=K_INT, size=32, sign=SIGNED

# Example 2: Incompatible unification
Type.u32()        # kind=K_INT, size=32, sign=UNSIGNED
Type.s16()        # kind=K_INT, size=16, sign=SIGNED
# Result: False (size mismatch)

# Example 3: Pointer type refinement
Type.ptr()                    # kind=K_PTR, ptr_to=None
Type.ptr(Type.s32())         # kind=K_PTR, ptr_to=s32
# Result: kind=K_PTR, ptr_to=s32
```

**Sources:** [m2c/types.py:204-295](), [m2c/types.py:838-940]()

## Type Refinement During Decompilation

Types are refined iteratively as the decompiler processes instructions and expressions. Each operation provides additional constraints that narrow the type.

### Refinement Through Instructions

```mermaid
flowchart LR
    subgraph "Register v0"
        R1["Type.any_reg()"]
        R2["Type.intish()"]
        R3["Type.s32()"]
    end
    
    Load["lw v0, 0(a0)<br/>(load word)"]
    Add["add v0, v0, 1<br/>(integer add)"]
    
    R1 --> Load
    Load --> R2
    R2 --> Add
    Add --> R3
```

**Sources:** [m2c/types.py:154-169]()

### Multi-Pass Refinement

The `--passes` flag enables multiple decompilation passes. Later passes benefit from type information gathered in earlier passes, leading to better struct field resolution and more accurate type annotations.

| Pass | Type Information | Field Resolution |
|------|------------------|------------------|
| Pass 1 | Minimal (from context headers) | Generic offsets like `struct->unk_4` |
| Pass 2 | Constraints from Pass 1 operations | Some fields resolved based on size/usage |
| Pass 3+ | Accumulated constraints | Most fields correctly identified |

**Sources:** Implied by the testing infrastructure in [run_tests.py:1-507]()

## Struct Field Access and Type Inference

When accessing memory through a pointer, m2c uses type inference to resolve struct fields and infer pointer target types.

### Field Resolution Algorithm

```mermaid
flowchart TD
    Start["get_deref_field(offset, target_size)"]
    
    GetTarget["target = self.get_pointer_target()"]
    CheckTarget{"target != None?"}
    NoTarget["return (None, Type.any(), 0)"]
    
    ComputeIndex["array_index = offset // target.size<br/>field_offset = offset % target.size"]
    
    CallGetField["target.get_field(field_offset,<br/>target_size, exact)"]
    
    CheckPath{"field_path != None?"}
    NoPath["return (None, Type.any(), 0)"]
    
    PrependIndex["field_path.insert(0, array_index)"]
    Return["return (field_path, field_type,<br/>remaining_offset)"]
    
    Start --> GetTarget
    GetTarget --> CheckTarget
    CheckTarget -->|No| NoTarget
    CheckTarget -->|Yes| ComputeIndex
    ComputeIndex --> CallGetField
    CallGetField --> CheckPath
    CheckPath -->|No| NoPath
    CheckPath -->|Yes| PrependIndex
    PrependIndex --> Return
```

**Sources:** [m2c/types.py:562-604]()

### Field Lookup in Structs

The `get_field()` method recursively searches for fields at a given offset within a struct:

1. **Array access:** Divides offset by element size to compute array index
2. **Union handling:** Uses `union_field_overrides` to disambiguate fields
3. **Nested structs:** Recursively searches within struct fields
4. **Unknown fields:** Inserts new fields like `unk_0x4` when exact match not found

**Sources:** [m2c/types.py:436-560]()

### Field Path Representation

Access paths use `AccessPath = List[Union[str, int]]` to represent field chains:

| C Expression | Access Path | Description |
|--------------|-------------|-------------|
| `obj.field` | `["field"]` | Direct field access |
| `obj.arr[3]` | `["arr", 3]` | Array element access |
| `obj.nested.field` | `["nested", "field"]` | Nested struct access |
| `ptr->arr[0].field` | `[0, "arr", 0, "field"]` | Pointer dereference + nested access |

**Sources:** [m2c/types.py:26-28]()

## Union Field Disambiguation

When a union has multiple fields of the same size, m2c cannot automatically determine which field is being accessed. The `--union-field` flag allows manual disambiguation.

### Union Override Mechanism

```mermaid
graph TD
    Load["Memory Load Operation"]
    
    CheckType["Type is struct with union?"]
    
    GetFields["Get fields at offset<br/>fields_containing_offset()"]
    
    CheckOverride{"union_field_override<br/>specified?"}
    
    FilterFields["Filter to only<br/>override field"]
    
    AllFields["Use all fields"]
    
    SelectField["Select field based on:<br/>1. Exact size match<br/>2. First available"]
    
    Load --> CheckType
    CheckType --> GetFields
    GetFields --> CheckOverride
    CheckOverride -->|Yes| FilterFields
    CheckOverride -->|No| AllFields
    FilterFields --> SelectField
    AllFields --> SelectField
```

**Sources:** [m2c/types.py:508-513](), [m2c/types.py:32-47]()

### Union Override Example

Given this context:

```c
union TestUnion {
    float float_field;    // 4 bytes
    void *ptr_field;      // 4 bytes  
    int int_field;        // 4 bytes
};

struct TestStruct {
    union TestUnion data;
};
```

Without `--union-field`, m2c cannot determine which field is accessed:

```assembly
lw $v0, 0($a0)    # Load from struct->data (offset 0)
```

Using `--union-field TestUnion:int_field` tells m2c to prefer `int_field`:

```c
s32 test(struct TestStruct *arg0) {
    return arg0->data.int_field;  // Not float_field or ptr_field
}
```

**Sources:** [tests/end_to_end/union_override/ctx.h:1-16](), [tests/end_to_end/union_override/test-flags.txt:1](), [tests/end_to_end/union_override/test-out.c:1-8]()

### Union Override Format

The `TypePool.union_field_overrides` dictionary maps union names to preferred field names:

```python
union_field_overrides: Dict[str, str] = {
    "TestUnion": "int_field",
    "SameSizeUnion": "ints"
}
```

This is populated from the `--union-field` command-line flags in the format:
```
--union-field UnionName:field_name
```

**Sources:** [m2c/types.py:46](), [tests/end_to_end/union_override_samesize/test-flags.txt:1]()

## Type Inference Limitations

The constraint-based type inference system has several limitations:

1. **Recursive structures:** The unification algorithm prevents recursive type definitions by tracking `new_field_within` and rejecting circular dependencies
2. **Bitfield access:** Fields using bitfields cannot be automatically inferred and are skipped during field resolution
3. **Unknown struct sizes:** Incomplete struct types cannot be used as function parameters or in certain operations
4. **Union ambiguity:** Same-size union fields require manual disambiguation via `--union-field`

**Sources:** [m2c/types.py:280-283](), [m2c/types.py:496-497](), [m2c/types.py:356-362]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [run_tests.py](run_tests.py)

</details>



## Purpose and Scope

Control flow analysis in m2c constructs and analyzes the Control Flow Graph (CFG) of a function, dividing it into basic blocks and computing relationships between them. This phase occurs after [Assembly Parsing](#3.2) and before [Pattern Matching](#3.5), serving as the foundation for instruction dependency tracking and higher-level control flow structuring.

The control flow analysis phase produces a `FlowGraph` object containing:
- Basic blocks with sequences of instructions
- Directed edges representing control flow between blocks
- Node types representing different control flow constructs (conditionals, switches, returns)
- Dominator relationships and reachability information
- Instruction dependency tracking via `Reference` objects

For information about translating control flow into structured C code (if/while/switch statements), see [Code Generation](#3.6).

## Core Data Structures

### Block

The `Block` class represents a basic block - a maximal sequence of instructions with a single entry point (the first instruction) and a single exit point (the last instruction).

```mermaid
classDiagram
    class Block {
        +int index
        +Optional~Label~ label
        +str approx_label_name
        +List~InstrRef~ instruction_refs
        +bool is_safeguard
        +object block_info
        +instructions() Iterator~Instruction~
        +clone() Block
    }
    
    class InstrRef {
        +Instruction instruction
        +Block block
        +add_instruction_before() InstrRef
        +replace_instruction() void
    }
    
    class Instruction {
        +str mnemonic
        +List~Argument~ args
        +List~Location~ inputs
        +List~Location~ outputs
        +List~Location~ clobbers
    }
    
    Block "1" --> "*" InstrRef : contains
    InstrRef "1" --> "1" Instruction : references
    InstrRef "*" --> "1" Block : belongs to
```

Key characteristics:
- Each `Block` has a unique `index` for identification
- Instructions are stored as `InstrRef` objects, which are mutable references that allow pattern matching to replace instructions in-place
- The `label` field stores the original assembly label, if any
- The `is_safeguard` flag marks blocks inserted by m2c for control flow normalization

**Sources:** [m2c/flow_graph.py:100-132]()

### Node Types

The flow graph uses different node types to represent control flow constructs. All nodes inherit from the abstract `Node` base class.

```mermaid
graph TB
    Node["Node (abstract)"]
    BaseNode["BaseNode<br/>Entry point"]
    TerminalNode["TerminalNode<br/>Exit point"]
    BasicNode["BasicNode<br/>Unconditional flow"]
    ConditionalNode["ConditionalNode<br/>if/else branches"]
    SwitchNode["SwitchNode<br/>Switch statements"]
    ReturnNode["ReturnNode<br/>Return from function"]
    
    Node --> BaseNode
    Node --> TerminalNode
    Node --> BasicNode
    Node --> ConditionalNode
    Node --> SwitchNode
    Node --> ReturnNode
    
    BaseNode --> |"successor"| OtherNode["Other Nodes"]
    BasicNode --> |"successor"| OtherNode
    ConditionalNode --> |"conditional_edge"| OtherNode
    ConditionalNode --> |"fallthrough_edge"| OtherNode
    SwitchNode --> |"cases"| OtherNode
    ReturnNode --> |"None"| TerminalNode
```

| Node Type | Purpose | Successors |
|-----------|---------|------------|
| `BaseNode` | Function entry point | Single successor (first block) |
| `TerminalNode` | Function exit point | None (terminator) |
| `BasicNode` | Straight-line code | Single successor |
| `ConditionalNode` | Branch (if/else) | Two: `conditional_edge`, `fallthrough_edge` |
| `SwitchNode` | Switch/jump table | Multiple: list of `cases` |
| `ReturnNode` | Return statement | None (flows to `TerminalNode`) |

**Sources:** [m2c/flow_graph.py:545-710]()

### References

`Reference` objects act as pointers to where a `Location` (register or stack slot) was last written. They enable tracking of data dependencies across instructions.

```mermaid
graph LR
    Reference["Reference (abstract)"]
    PrologueRef["PrologueRef<br/>Function inputs"]
    InstrRef2["InstrRef<br/>Instruction outputs"]
    EpilogueRef["EpilogueRef<br/>Function outputs"]
    
    Reference --> PrologueRef
    Reference --> InstrRef2
    Reference --> EpilogueRef
    
    PrologueRef --> |"location"| Location["Location<br/>(Register or StackLocation)"]
    InstrRef2 --> |"instruction"| Instruction2["Instruction"]
    EpilogueRef --> |"location"| Location
```

- **`PrologueRef`**: Points to a location's value before the function starts (e.g., function arguments, constant values)
- **`InstrRef`**: Points to an instruction that writes to a location (most common case)
- **`EpilogueRef`**: Points to a location's value at function return (for tracking return values)

**Sources:** [m2c/flow_graph.py:45-98]()

## Building the Flow Graph

The control flow graph is constructed by `build_flowgraph()`, which orchestrates the following steps:

```mermaid
flowchart TD
    Start["Function + AsmData + Arch"] --> Normalize["Normalize Control Flow<br/>normalize_ido_likely_branches()<br/>normalize_gcc_likely_branches()"]
    Normalize --> Patterns["Apply Asm Patterns<br/>simplify_patterns()"]
    Patterns --> Split["Split into Basic Blocks<br/>BlockBuilder"]
    Split --> Analyze["Analyze Jump Targets<br/>collect_jump_targets()"]
    Analyze --> CreateNodes["Create Node Objects<br/>assign node types"]
    CreateNodes --> Edges["Build CFG Edges<br/>link nodes together"]
    Edges --> Dominators["Compute Dominators<br/>compute_dominators()"]
    Dominators --> Validate["Validate Graph<br/>verify_no_trailing_delay_slot()"]
    Validate --> Result["FlowGraph"]
```

**Sources:** [m2c/flow_graph.py:1160-1326]()

### Block Splitting

The `BlockBuilder` class splits the function's instruction sequence into basic blocks by creating a new block whenever:
1. A label is encountered (potential jump target)
2. A branch/jump instruction is executed (end of current block)
3. The instruction after a branch is reached (start of fallthrough block)

```mermaid
graph TB
    subgraph "Block Splitting Rules"
        Rule1["New block starts at:<br/>- Function entry<br/>- Labels (jump targets)<br/>- After branches/jumps"]
        Rule2["Current block ends at:<br/>- Branch/jump instructions<br/>- Instruction before label<br/>- Function exit"]
    end
    
    subgraph "Example"
        I1["move $a0, $zero<br/>addiu $v0, $zero, 1"] --> Branch["beq $a0, $zero, .label"]
        Branch --> I2["addiu $v0, $zero, 2"]
        I2 --> Label[".label:"]
        Label --> I3["jr $ra"]
    end
    
    Block1["Block 0<br/>move + addiu + beq"] -.-> |"conditional"| Block3
    Block1 -.-> |"fallthrough"| Block2["Block 1<br/>addiu"]
    Block2 -.-> Block3["Block 2<br/>.label: jr"]
    
    style Block1 fill:#f9f9f9
    style Block2 fill:#f9f9f9
    style Block3 fill:#f9f9f9
```

The `BlockBuilder` maintains state while processing instructions:
- `_curr_instructions`: Instructions accumulated for current block
- `_curr_label`: Label associated with current block (if any)
- `new_block()`: Finalizes current block and starts a new one

**Sources:** [m2c/flow_graph.py:134-179]()

### Jump Target Analysis

The `collect_jump_targets()` function analyzes all branch/jump instructions to determine:
- Which blocks are jump targets
- Whether blocks contain switches (jump tables)
- Whether blocks end with conditional branches

Key data structures populated:
- `label_to_block`: Maps label names to `Block` objects
- `block_is_jump_target`: Set of blocks that can be jumped to
- `blocks_with_switches`: Set of blocks containing switch jump tables

**Sources:** [m2c/flow_graph.py:713-759]()

### Node Creation and Edge Linking

After blocks are created, the graph builder:

1. **Creates nodes** by analyzing the last instruction in each block:
   - Return instructions → `ReturnNode`
   - Switch jumps → `SwitchNode` with multiple case edges
   - Conditional branches → `ConditionalNode` with two edges
   - Unconditional jumps or fallthrough → `BasicNode` with one edge

2. **Links edges** between nodes based on jump targets and fallthrough behavior

3. **Special handling** for architecture-specific constructs:
   - **MIPS delay slots**: Instructions in delay slots may be moved or duplicated
   - **ARM conditional execution**: Conditional instructions converted to branches
   - **Branch-likely**: MIPS branch-likely instructions normalized to regular branches

```mermaid
graph TD
    subgraph "Edge Types"
        Fallthrough["Fallthrough Edge<br/>Executes next sequential block"]
        Conditional["Conditional Edge<br/>Taken if condition true"]
        Unconditional["Unconditional Edge<br/>Always taken (jumps)"]
        SwitchCase["Switch Case Edge<br/>One of multiple targets"]
    end
```

**Sources:** [m2c/flow_graph.py:1160-1326]()

## Architecture-Specific Normalization

Different architectures require specialized control flow handling before building the CFG:

### MIPS: Delay Slots and Branch-Likely

MIPS branch instructions have delay slots - the instruction immediately following a branch is always executed before the branch takes effect. Branch-likely variants only execute the delay slot when the branch is taken.

```mermaid
graph TB
    subgraph "MIPS Delay Slot Handling"
        Original["beq $a0, $zero, .label<br/>addiu $v0, $zero, 1  # delay slot<br/>.label:"]
        Arrow1[" "]
        Normalized["Block 0: beq $a0, $zero, .label<br/>Block 1: addiu $v0, $zero, 1<br/>Block 2: .label"]
    end
    
    Original --> Arrow1
    Arrow1 --> |"split_block_with_delay_slot()"| Normalized
    
    style Original fill:#f9f9f9
    style Normalized fill:#f9f9f9
    style Arrow1 fill:none,stroke:none
```

The `normalize_ido_likely_branches()` and `normalize_gcc_likely_branches()` functions handle branch-likely instructions by transforming them into regular branches when they appear in specific patterns.

**Sources:** [m2c/flow_graph.py:211-250](), [m2c/flow_graph.py:253-298]()

### ARM: Conditional Execution

ARM instructions can have condition codes that control whether they execute. The `ConditionalInstrPattern` converts conditionally-executed instructions into explicit branches:

```mermaid
graph LR
    subgraph "ARM Conditional Execution"
        Before["moveq r0, #1<br/>movne r0, #2"]
        After["beq .else<br/>  mov r0, #2<br/>  b .end<br/>.else:<br/>  mov r0, #1<br/>.end:"]
    end
    
    Before --> |"ConditionalInstrPattern"| After
    
    style Before fill:#f9f9f9
    style After fill:#f9f9f9
```

**Sources:** [m2c/arch_arm.py:560-673]()

### PowerPC: Simplified Branches

PowerPC uses simpler control flow without delay slots, but has special handling for:
- Counter-based branches (`bdz`, `bdnz`) - split into decrement + branch
- Tail call optimization - `b` to external function converted to `bl` + `blr`

**Sources:** [m2c/arch_ppc.py:147-170](), [m2c/arch_ppc.py:246-260]()

## Dominator Analysis

The flow graph computes dominator relationships to understand block dependencies. A block A **dominates** block B if every path from the entry to B must pass through A.

```mermaid
graph TB
    Entry["Entry"] --> B1["Block 1"]
    B1 --> B2["Block 2"]
    B1 --> B3["Block 3"]
    B2 --> B4["Block 4"]
    B3 --> B4
    B4 --> Exit["Exit"]
    
    Note1["Block 1 dominates all blocks<br/>Block 4 is dominated by Block 1"]
    
    style Entry fill:#f9f9f9
    style B1 fill:#f9f9f9
    style B2 fill:#f9f9f9
    style B3 fill:#f9f9f9
    style B4 fill:#f9f9f9
    style Exit fill:#f9f9f9
```

The `compute_dominators()` function uses an iterative algorithm to compute:
- `Node.dominators`: Set of blocks that dominate this node
- `Node.immediate_dominator`: The closest dominator (used to build dominator tree)

Dominator information is used for:
- **Phi placement**: Determining where phi nodes are needed for SSA-like analysis
- **Loop detection**: Identifying back edges (edges to dominators)
- **Dead code elimination**: Finding unreachable blocks
- **Variable lifetime analysis**: Understanding when values from dominated blocks can be used

**Sources:** [m2c/flow_graph.py:858-912]()

## Reachability and Validation

After the flow graph is constructed, several validation passes ensure correctness:

### Reachability Analysis

The `compute_available_at()` function computes which nodes can reach each node:
- Used to determine if phi nodes should inherit from specific predecessors
- Helps identify dead code paths

**Sources:** [m2c/flow_graph.py:914-957]()

### Dead Code Detection

The `remove_unreachable_nodes()` function identifies and removes blocks that cannot be reached from the entry point, which can occur after:
- Pattern simplification removing jump instructions
- Optimization passes that change control flow

**Sources:** [m2c/flow_graph.py:959-973]()

### Validation Checks

Several validation functions ensure the flow graph is well-formed:
- `verify_no_trailing_delay_slot()`: Ensures the function doesn't end with a delay slot instruction
- Checks that all jump targets correspond to valid blocks
- Verifies that switch statements have valid case targets

**Sources:** [m2c/flow_graph.py:181-187]()

## Instruction Dependencies and Liveness

The flow graph tracks which instructions depend on each other through the `instr_inputs` and `instr_outputs` dictionaries:

```mermaid
graph LR
    subgraph "Dependency Tracking"
        Instr1["addiu $v0, $zero, 1"] --> |"$v0"| Instr2["addiu $v1, $v0, 2"]
        Instr2 --> |"$v1"| Instr3["jr $ra"]
    end
    
    subgraph "Reference Data Structures"
        InstrInputs["instr_inputs:<br/>Instr2 → {$v0: [Instr1]}<br/>Instr3 → {$v1: [Instr2]}"]
        InstrOutputs["instr_outputs:<br/>Instr1 → {$v0}<br/>Instr2 → {$v1}"]
    end
```

For each instruction, the flow graph maintains:
- **`instr_inputs`**: Maps instruction to dict of `Location` → `RefSet` (where each input comes from)
- **`instr_outputs`**: Maps instruction to set of `Location` (what it writes)
- **`uses`**: Maps `Reference` to set of instructions that read from it
- **`return_nodes_with_outputs`**: Set of return nodes that use specific outputs

These structures enable:
- **Data flow analysis**: Understanding how values flow through the program
- **Dead code elimination**: Identifying writes that are never read
- **Register allocation**: Determining when registers can be reused
- **Type inference**: Propagating type information along data flow paths

**Sources:** [m2c/flow_graph.py:498-543]()

## FlowGraph Class Overview

The `FlowGraph` class is the main container for all control flow information:

```mermaid
classDiagram
    class FlowGraph {
        +List~Node~ nodes
        +BaseNode entry_node
        +TerminalNode terminal_node
        +Dict~Register, Reference~ reg_from_prologue
        +Dict~Reference, RefSet~ uses
        +LocationRefSetDict instr_inputs
        +LocationRefSetDict instr_outputs
        +Dict~Node, Set~Node~~ available_at
        +bool is_reducible
        
        +entry_node() BaseNode
        +terminal_node() TerminalNode
        +compute_relations() void
        +remove_unreachable_nodes() void
    }
    
    class Node {
        +Block block
        +Set~Node~ dominators
        +Optional~Node~ immediate_dominator
        +parents() List~Node~
    }
    
    class BaseNode {
        +successor: Node
    }
    
    class ConditionalNode {
        +conditional_edge: Node
        +fallthrough_edge: Node
    }
    
    FlowGraph "1" --> "*" Node : contains
    Node <|-- BaseNode
    Node <|-- ConditionalNode
```

Key responsibilities:
- Stores all nodes and edges
- Maintains entry/exit nodes (`entry_node`, `terminal_node`)
- Tracks register values at function start (`reg_from_prologue`)
- Provides methods for computing dominators and reachability
- Supports graph transformations (node removal, edge modification)

**Sources:** [m2c/flow_graph.py:498-857]()

## Integration with Translation

The flow graph serves as input to the translation phase, which converts instructions into an intermediate representation and performs type inference. The translation process:

1. Walks the flow graph in dominator order
2. Uses `instr_inputs` to retrieve values for instruction operands
3. Evaluates instructions using architecture-specific handlers
4. Updates `instr_outputs` with computed expressions
5. Propagates types through data dependencies

The structured control flow (if/else/while/switch) is reconstructed from the flow graph during [Code Generation](#3.6).

**Sources:** [m2c/translate.py:1-71]()

---

# Page: Pattern Matching

# Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)

</details>



## Purpose and Scope

This document describes m2c's pattern matching systems for recognizing and simplifying compiler-generated assembly code sequences. There are two complementary pattern matching systems:

1. **ASM Pattern Matching** - Text-based matching on raw assembly instruction sequences
2. **IR Pattern Matching** - Control-flow-aware matching using register dependency analysis

For information about how pattern matching fits into the overall decompilation process, see [Decompilation Pipeline](#3.1). For examples of architecture-specific patterns, see the architecture backend pages: [MIPS Backend](#4.1), [ARM Backend](#4.2), and [PowerPC Backend](#4.3).

## Overview

Pattern matching identifies compiler-generated optimizations, idioms, and synthetic constructs in assembly code, replacing them with simpler equivalents. This improves decompilation quality by:

- Recognizing division/modulo optimizations
- Identifying type conversions sequences
- Simplifying switch jump tables
- Detecting struct copy operations
- Normalizing conditional execution patterns

Patterns are defined per-architecture and applied in two phases: early (ASM patterns, before control flow analysis) and late (IR patterns, after flow graph construction).

## ASM Pattern Matching

### Core Architecture

```mermaid
classDiagram
    class AsmPattern {
        <<abstract>>
        +match(matcher) Optional~Replacement~
    }
    
    class SimpleAsmPattern {
        <<abstract>>
        +pattern Pattern
        +replace(m) Optional~Replacement~
    }
    
    class AsmMatch {
        +body List~BodyPart~
        +regs Dict~str,Register~
        +literals Dict~str,int~
        +labels Dict~str,Label~
        +wildcard_items List~BodyPart~
    }
    
    class Replacement {
        +new_body Sequence~ReplacementPart~
        +num_consumed int
        +clobbers Optional~List~Register~~
    }
    
    class AsmMatcher {
        +input List~BodyPart~
        +index int
        +arch ArchFlowGraph
        +asm_data AsmData
        +try_match(pattern) Optional~AsmMatch~
        +is_local_label(name) bool
    }
    
    AsmPattern <|-- SimpleAsmPattern
    SimpleAsmPattern ..> AsmMatch : produces
    SimpleAsmPattern ..> Replacement : returns
    AsmMatcher ..> AsmMatch : creates
```

**Key Classes:**
- `AsmPattern`: Abstract base for all ASM patterns, requires implementing `match()`
- `SimpleAsmPattern`: Convenience base class with declarative pattern definition
- `AsmMatch`: Represents matched pattern with captured symbolic values
- `Replacement`: Specifies new instructions to insert and how many to consume
- `AsmMatcher`: Orchestrates pattern matching over instruction sequences

Sources: [m2c/asm_pattern.py:68-86](), [m2c/asm_pattern.py:52-66](), [m2c/asm_pattern.py:220-305]()

### Pattern Definition

Patterns are defined as sequences of instruction strings using symbolic syntax:

```python
pattern = make_pattern(
    "bgez $i, .A",
    "andi $o, $i, N",
    "beqz $o, .A",
    "nop",
    "addiu $o, $o, (-1 - N)",
    ".A:",
)
```

**Symbolic Syntax Rules:**

| Element | Pattern Syntax | Matches |
|---------|---------------|---------|
| **Registers** | `$x`, `$i`, `$o` (single letter) | Any register; same letter = same register |
| | `$r1`, `$sp` (multi-letter) | Exact register name |
| **Literals** | `N`, `HI`, `LO` (uppercase) | Any literal value; same name = same value |
| | `0x20`, `-1` (numeric) | Exact literal value |
| **Labels** | `.A`, `.label` (starts with `.`) | Any label; same name = same label |
| **Math** | `(N+4)`, `(I*2)` | Evaluated expression using captured values |
| **Wildcards** | `*` | Any single instruction |
| **Optional** | `?` suffix | Part may be absent |

Sources: [m2c/asm_pattern.py:37-49](), [m2c/asm_pattern.py:145-213]()

### Pattern Matching Process

```mermaid
flowchart TD
    Start["simplify_patterns() called"]
    CreateMatcher["Create AsmMatcher with input"]
    LoopInstr["For each instruction index"]
    LoopPattern["For each pattern in asm_patterns"]
    TryMatch["pattern.match(matcher)"]
    MatchSuccess{"Replacement<br/>returned?"}
    ApplyRepl["Insert new_body instructions<br/>Mark consumed instructions as synthetic<br/>Handle clobbers"]
    NextPattern["Try next pattern"]
    AdvanceIndex["Advance to next instruction"]
    Done["Return simplified instructions"]
    
    Start --> CreateMatcher
    CreateMatcher --> LoopInstr
    LoopInstr --> LoopPattern
    LoopPattern --> TryMatch
    TryMatch --> MatchSuccess
    MatchSuccess -->|Yes| ApplyRepl
    MatchSuccess -->|No| NextPattern
    ApplyRepl --> LoopInstr
    NextPattern --> LoopPattern
    LoopPattern -->|No more patterns| AdvanceIndex
    AdvanceIndex --> LoopInstr
    LoopInstr -->|Done| Done
```

Sources: [m2c/asm_pattern.py:307-404](), [m2c/flow_graph.py:407-420]()

### Match State Tracking

`TryMatchState` tracks symbolic bindings during pattern matching:

**State Components:**
- `symbolic_registers`: Maps pattern register names (`"x"`, `"i"`) to actual `Register` objects
- `symbolic_literals`: Maps pattern literal names (`"N"`, `"HI"`) to integer values
- `symbolic_labels_def`: Maps pattern labels (`.A`) to actual `Label` objects
- `symbolic_labels_uses`: Tracks label uses to ensure consistent references
- `wildcard_items`: Collects instructions matched by `*` wildcards

**Matching Logic:**
- Register/literal/label names must bind consistently across the pattern
- Math expressions in patterns are evaluated using captured symbolic values
- Address modes are matched recursively (base register + addend)
- Failure at any point causes the entire pattern match to fail

Sources: [m2c/asm_pattern.py:88-144]()

### Example: MIPS Modulo Power-of-Two

```python
class ModP2Pattern1(SimpleAsmPattern):
    pattern = make_pattern(
        "bgez $i, .A",
        "andi $o, $i, N",
        "beqz $o, .A",
        "nop",
        "addiu $o, $o, (-1 - N)",
        ".A:",
    )
    
    def replace(self, m: AsmMatch) -> Optional[Replacement]:
        val = (m.literals["N"] & 0xFFFF) + 1
        if val & (val - 1):
            return None  # not a power of two
        mod = AsmInstruction("mod.fictive", [m.regs["o"], m.regs["i"], AsmLiteral(val)])
        return Replacement([mod], len(m.body) - 1)
```

**Recognized Sequence:**
```
bgez $t0, .label
andi $t1, $t0, 0x1F      # N = 0x1F
beqz $t1, .label
nop
addiu $t1, $t1, -33      # (-1 - N) = -33
.label:
```

**Replaced With:**
```
mod.fictive $t1, $t0, 32  # val = 32 = 0x1F + 1
```

This pattern recognizes the compiler's optimization for `x % (power of 2)` when x might be negative.

Sources: [m2c/arch_mips.py:206-224]()

### Example: ARM Conditional Execution

```python
class ConditionalInstrPattern(AsmPattern):
    def match(self, matcher: AsmMatcher) -> Optional[Replacement]:
        # Collect consecutive conditionally-executed instructions
        # Convert to explicit branch structure
        if_instrs: List[AsmInstruction] = []
        else_instrs: List[AsmInstruction] = []
        # ... matching logic ...
        
        return Replacement([
            *before_instrs,
            AsmInstruction("bne", [AsmGlobalSymbol(label1)]),  # inverted condition
            *if_instrs,
            AsmInstruction("b", [AsmGlobalSymbol(label2)]),
            Label([label1]),
            *else_instrs,
            Label([label2]),
            *after_instrs,
        ], num_consumed)
```

**Input (ARM conditional execution):**
```
addne r0, r1, r2    # only if NE
subne r3, r4, r5    # only if NE
```

**Output (explicit branches):**
```
beq .label1
add r0, r1, r2
sub r3, r4, r5
.label1:
```

This normalizes ARM's conditional execution into standard control flow, simplifying later analysis.

Sources: [m2c/arch_arm.py:560-674]()

## IR Pattern Matching

### Core Architecture

```mermaid
classDiagram
    class IrPattern {
        <<abstract>>
        +parts List~str~
        +replacement str
        +check(m) bool
        +compile(arch) CompiledIrPattern
    }
    
    class CompiledIrPattern {
        +source IrPattern
        +flow_graph FlowGraph
        +replacement_instr Instruction
    }
    
    class IrMatch {
        +symbolic_registers Dict~str,Register~
        +symbolic_args Dict~str,Argument~
        +ref_map Dict~Reference,RefSet~
        +map_reg(key) Register
        +map_arg(key) Argument
        +map_loc(key) Location
    }
    
    IrPattern --> CompiledIrPattern : compiles to
    CompiledIrPattern ..> IrMatch : produces
```

**Key Differences from ASM Patterns:**
- Matching uses control flow graph and register dependencies
- Can match reordered/interleaved instructions
- Replacement must be a single instruction
- Pattern compilation creates a `FlowGraph` for dependency analysis

Sources: [m2c/ir_pattern.py:42-108]()

### Pattern Compilation

IR patterns are compiled before matching to create a dependency graph:

```mermaid
flowchart LR
    Define["IrPattern definition<br/>parts + replacement"]
    Parse["Parse each part as Instruction<br/>using parse_instruction()"]
    CreateInputs["Create fictive in.fictive<br/>for each replacement input"]
    BuildGraph["Build FlowGraph with<br/>register dependencies"]
    Compiled["CompiledIrPattern<br/>with pattern flow_graph"]
    
    Define --> Parse
    Parse --> CreateInputs
    CreateInputs --> BuildGraph
    BuildGraph --> Compiled
```

**Compilation Steps:**
1. Parse replacement string into `Instruction` with inputs/outputs
2. Create fictive `in.fictive` instruction for each input (as placeholder `Reference`)
3. Parse each pattern part into `Instruction`
4. Build `FlowGraph` fragment with dependency tracking
5. Store as `CompiledIrPattern`

Sources: [m2c/ir_pattern.py:63-99]()

### IR Matching Algorithm

```mermaid
flowchart TD
    Start["For each node in flow_graph"]
    CompileAll["Compile all IR patterns<br/>(if not already cached)"]
    FindSeeds["Find seed instructions<br/>(outputs match replacement)"]
    LoopSeeds["For each seed candidate"]
    CheckSeedMatch{"Seed instruction<br/>matches exactly?"}
    CreateMatch["Create IrMatch with seed"]
    MatchBackward["Match dependencies backward<br/>using LocationRefSetDict"]
    CheckAllMatched{"All parts<br/>matched?"}
    CustomCheck["Call pattern.check()"]
    CheckPassed{"Check<br/>returned True?"}
    Replace["Replace seed instruction<br/>Mark others as in_pattern"]
    NextSeed["Try next seed"]
    NextNode["Next node"]
    Done["Done"]
    
    Start --> CompileAll
    CompileAll --> FindSeeds
    FindSeeds --> LoopSeeds
    LoopSeeds --> CheckSeedMatch
    CheckSeedMatch -->|No| NextSeed
    CheckSeedMatch -->|Yes| CreateMatch
    CreateMatch --> MatchBackward
    MatchBackward --> CheckAllMatched
    CheckAllMatched -->|No| NextSeed
    CheckAllMatched -->|Yes| CustomCheck
    CustomCheck --> CheckPassed
    CheckPassed -->|No| NextSeed
    CheckPassed -->|Yes| Replace
    Replace --> NextNode
    NextSeed --> LoopSeeds
    LoopSeeds -->|No more seeds| NextNode
    NextNode -->|More nodes| FindSeeds
    NextNode -->|Done| Done
```

**Dependency-Based Matching:**

The algorithm walks backward through register dependencies to match pattern parts:

1. **Find seed**: Locate instruction whose outputs match replacement outputs
2. **Match backward**: For each pattern part, find instruction that wrote its inputs
3. **Verify**: Ensure all parts found and form valid dependency chain
4. **Check**: Call pattern's `check()` method for custom validation
5. **Replace**: Swap seed with replacement, mark others as `in_pattern`

Sources: [m2c/ir_pattern.py:406-598]()

### Dependency Tracking Example

```mermaid
graph TB
    subgraph "Pattern Template"
        P1["lis $a, 0x4330"]
        P2["stw $a, N($r1)"]
        P3["stw $i, (N+4)($r1)"]
        P4["lfd $d, N($r1)"]
        P5["lfd $c, K($k)"]
        P6["fsub $f, $d, $c"]
        P2 -->|depends on $a| P1
        P4 -->|depends on mem| P2
        P4 -->|depends on mem| P3
        P6 -->|depends on $d| P4
        P6 -->|depends on $c| P5
    end
    
    subgraph "Actual Code (reordered)"
        A1["other instruction"]
        A2["lfd f1, 0x100(r2)"]
        A3["lis r3, 0x4330"]
        A4["other instruction"]
        A5["stw r4, 24(r1)"]
        A6["stw r3, 20(r1)"]
        A7["lfd f0, 20(r1)"]
        A8["fsub f2, f0, f1"]
    end
    
    A8 -.matched as P6.-> P6
    A7 -.matched as P4.-> P4
    A6 -.matched as P2.-> P2
    A5 -.matched as P3.-> P3
    A3 -.matched as P1.-> P1
    A2 -.matched as P5.-> P5
```

Even though the actual instructions are reordered, the dependency chain allows matching because each instruction provides the inputs needed by the next.

Sources: [m2c/ir_pattern.py:468-544]()

### Example: PowerPC Signed Int to Double

```python
class SintToDoubleIrPattern(IrPattern, CheckConstantMixin):
    replacement = "cvt.d.i.fictive $f, $i, K($k)"
    parts = [
        "lis $a, 0x4330",
        "stw $a, N($r1)",
        "xoris $b, $i, 0x8000",
        "stw $b, (N+4)($r1)",
        "lfd $d, N($r1)",
        "lfd $c, K($k)",
        "fsub $f, $d, $c",
    ]
    
    def check(self, m: IrMatch) -> bool:
        # Verify $k is r2 or r13 (small data registers)
        return m.symbolic_registers["k"] in (Register("r2"), Register("r13"))
```

**Recognized PowerPC int-to-double conversion:**
```
lis r5, 0x4330          # Magic constant upper half
stw r5, 20(r1)          # Store to stack
xoris r6, r4, 0x8000    # Flip sign bit of input
stw r6, 24(r1)          # Store to stack
lfd f0, 20(r1)          # Load as double
lfd f1, offset(r2)      # Load constant from data section
fsub f2, f0, f1         # Subtract to get final result
```

**Replaced with:**
```
cvt.d.i.fictive f2, r4, offset(r2)
```

The pattern matches even if other instructions are interleaved, as long as the dependency chain is intact.

Sources: [m2c/arch_ppc.py:368-382]()

### Example: PowerPC Float to Signed Int

```python
class FloatishToSintIrPattern(IrPattern):
    replacement = "fctiwz.fictive $i, $f"
    parts = [
        "fctiwz $t, $f",     # Convert float to int (in FP register)
        "stfd $t, (N-4)($r1)",  # Store to stack
        "lwz $i, N($r1)",    # Load as int
    ]
```

**Recognized Sequence:**
```
fctiwz f0, f1    # Convert f1 to int, result in f0
stfd f0, 16(r1)  # Store f0 to stack
lwz r3, 20(r1)   # Load as integer into r3
```

**Replaced with:**
```
fctiwz.fictive r3, f1
```

PowerPC requires this roundabout sequence because float-to-int conversion produces a result in an FP register that must be transferred through memory.

Sources: [m2c/arch_ppc.py:350-360]()

## Architecture-Specific Patterns

Each architecture defines patterns for its compiler-generated idioms:

### MIPS Patterns

| Pattern | Purpose | Type |
|---------|---------|------|
| `DivPattern` | Remove division safety checks | ASM |
| `DivuPattern` | Remove unsigned division checks | ASM |
| `ModP2Pattern1/2` | Recognize modulo by power of 2 | ASM |
| `DivP2Pattern1/2` | Recognize division by power of 2 | ASM |
| `Div2S16Pattern` | Optimize division by 2 for s16 | ASM |
| `UtfPattern` | Unsigned-to-float conversion | ASM |
| `FtuPattern` | Float-to-unsigned conversion | ASM |
| `Mips1DoubleLoadStorePattern` | Combine paired float loads/stores | ASM |
| `MemcpyPattern` | Recognize memcpy loops | ASM |

Sources: [m2c/arch_mips.py:175-473]()

### ARM Patterns

| Pattern | Purpose | Type |
|---------|---------|------|
| `AddPcPcPattern` | Detect switch jump tables | ASM |
| `ShortJumpTablePattern` | MWCC Thumb switch jumps | ASM |
| `ConditionalInstrPattern` | Convert conditional execution to branches | ASM |
| `ShiftedRegPattern` | Extract barrel shifter operations | ASM |
| `NegatedRegAddrModePattern` | Replace negated registers in addressing | ASM |
| `AddrModeWritebackPattern` | Extract writeback from address modes | ASM |
| `TailCallPattern` | Recognize tail calls | ASM |
| `MagicFuncPattern` | Recognize compiler intrinsics | ASM |

Sources: [m2c/arch_arm.py:448-972]()

### PowerPC Patterns

| Pattern | Purpose | Type |
|---------|---------|------|
| `FcmpoCrorPattern` | Float comparison with OR | ASM |
| `MfcrPattern` | Extract comparison bits | ASM |
| `BoolCastPattern` | Cast to bool | ASM |
| `StructCopyPattern` | Recognize struct copy | ASM |
| `FloatishToSintIrPattern` | Float to signed int | IR |
| `SintToDoubleIrPattern` | Signed int to double | IR |
| `UintToDoubleIrPattern` | Unsigned int to double | IR |
| `SintToFloatIrPattern` | Signed int to float | IR |
| `UintToFloatIrPattern` | Unsigned int to float | IR |

Sources: [m2c/arch_ppc.py:98-418]()

## Pattern Application Pipeline

```mermaid
flowchart TD
    Parse["Parse Assembly<br/>(asm_file.py)"]
    Normalize["Normalize Instructions<br/>(arch.normalize_instruction)"]
    ASMPatterns["Apply ASM Patterns<br/>(simplify_patterns)"]
    BuildFlow["Build Flow Graph<br/>(build_flowgraph)"]
    IRPatterns["Apply IR Patterns<br/>(simplify_ir_patterns)"]
    Translate["Translate to IR<br/>(translate.py)"]
    Output["Generate C Code"]
    
    Parse --> Normalize
    Normalize --> ASMPatterns
    ASMPatterns --> BuildFlow
    BuildFlow --> IRPatterns
    IRPatterns --> Translate
    Translate --> Output
    
    style ASMPatterns fill:#f5f5f5
    style IRPatterns fill:#f5f5f5
```

**Pipeline Phases:**

1. **Parse**: Convert assembly text to `AsmInstruction` objects
2. **Normalize**: Architecture-specific instruction normalization
3. **ASM Patterns**: Text-based simplification before control flow analysis
4. **Build Flow Graph**: Construct CFG with register dependencies
5. **IR Patterns**: Dependency-aware simplification after flow analysis
6. **Translate**: Convert to high-level IR expressions

Sources: [m2c/flow_graph.py:407-420](), [m2c/ir_pattern.py:600-699](), [m2c/translate.py:119-123]()

## Pattern Utilities

### Helper Functions

**`make_pattern(*parts: str) -> Pattern`**

Creates a pattern from instruction strings:
```python
pattern = make_pattern(
    "lwz $a, I($s)",
    "lwz $b, (I+4)($s)",  # Math expression in offset
    "stw $a, I($d)",
    "stw $b, (I+4)($d)",
)
```

**`simplify_patterns(body, asm_data, arch)`**

Applies ASM patterns to instruction list:
```python
simplified = simplify_patterns(
    body=function.body,
    asm_data=asm_data,
    arch=arch
)
```

**`simplify_ir_patterns(arch, flow_graph, patterns)`**

Applies IR patterns to flow graph:
```python
simplify_ir_patterns(
    arch=arch,
    flow_graph=flow_graph,
    patterns=arch.ir_patterns
)
```

Sources: [m2c/asm_pattern.py:37-49](), [m2c/asm_pattern.py:307-404](), [m2c/ir_pattern.py:600-699]()

### Pattern Debugging

Patterns can be debugged by:
- Examining `AsmMatch` contents after `try_match()`
- Checking `Replacement.num_consumed` vs actual pattern length
- Verifying symbolic bindings in `TryMatchState`
- For IR patterns, inspecting `IrMatch.ref_map` to see dependency chain

The `in_pattern` flag on `Instruction` marks instructions matched by IR patterns but not elided.

Sources: [m2c/asm_pattern.py:59-66](), [m2c/instruction.py:141]()

## Performance Characteristics

**ASM Pattern Matching:**
- Complexity: O(n × p × m) where n = instructions, p = patterns, m = pattern length
- Fast due to simple text matching
- Applied once before flow graph construction
- Patterns tried in order (common patterns should be first)

**IR Pattern Matching:**
- Complexity: O(n × p × d) where d = average dependency chain depth
- More expensive due to flow graph traversal
- Only tried at potential seed locations (outputs match)
- Compiled patterns cached to avoid recompilation
- Applied once after flow graph construction

Both systems are single-pass and designed for acceptable performance on large functions.

Sources: [m2c/asm_pattern.py:307-404](), [m2c/ir_pattern.py:406-598]()

---

# Page: Code Generation

# Code Generation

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

Code Generation is the final stage of m2c's decompilation pipeline, responsible for converting the intermediate representation (IR) into structured, human-readable C source code. This module takes the translated AST and control flow graph from earlier stages and produces formatted C code with proper control flow constructs (if/else/switch/loops), variable declarations, and function signatures.

For information about the IR translation stage that precedes code generation, see [Translation](#3.5). For details on the type system that informs code generation, see [Type System](#3.3). For control flow graph construction, see [Control Flow Analysis](#3.4).

Sources: [m2c/if_statements.py:1-1504](), [m2c/main.py:12-13](), [README.md:9]()

## Architecture Overview

The code generation system is primarily implemented in `m2c/if_statements.py` and is invoked via the `get_function_text()` function. The architecture consists of three main layers:

```mermaid
graph TB
    subgraph "Input"
        FunctionInfo["FunctionInfo<br/>(translated AST + FlowGraph)"]
        Options["Options<br/>(formatting preferences)"]
    end
    
    subgraph "Statement Building Layer"
        Context["Context<br/>(tracks emission state)"]
        Body["Body<br/>(statement container)"]
        BuildBody["build_body()<br/>(orchestrator)"]
    end
    
    subgraph "Statement Types"
        IfElse["IfElseStatement"]
        Switch["SwitchStatement"]
        DoWhile["DoWhileLoop"]
        Simple["SimpleStatement"]
        Label["LabelStatement"]
    end
    
    subgraph "Control Flow Analysis"
        BuildFlowgraph["build_flowgraph_between()<br/>(main recursion)"]
        BuildCond["build_conditional_subgraph()<br/>(if/else logic)"]
        BuildSwitch["build_switch_between()<br/>(switch logic)"]
        DetectLoop["detect_loop()<br/>(do-while logic)"]
        TryIrregular["try_build_irregular_switch()<br/>(multi-node switches)"]
    end
    
    subgraph "Output"
        Format["Statement.format()<br/>(recursive formatting)"]
        FunctionText["Final C Code<br/>(string)"]
    end
    
    FunctionInfo --> BuildBody
    Options --> BuildBody
    BuildBody --> Context
    BuildBody --> Body
    
    Context --> BuildFlowgraph
    Body --> BuildFlowgraph
    
    BuildFlowgraph --> BuildCond
    BuildFlowgraph --> BuildSwitch
    BuildFlowgraph --> DetectLoop
    BuildFlowgraph --> TryIrregular
    
    BuildCond --> IfElse
    BuildSwitch --> Switch
    DetectLoop --> DoWhile
    BuildFlowgraph --> Simple
    BuildFlowgraph --> Label
    
    IfElse --> Body
    Switch --> Body
    DoWhile --> Body
    Simple --> Body
    Label --> Body
    
    Body --> Format
    Format --> FunctionText
```

Sources: [m2c/if_statements.py:1-50](), [m2c/if_statements.py:1410-1503]()

## Core Data Structures

### Context Class

The `Context` class tracks the state of code generation across the entire function, including which nodes have been emitted and where gotos/labels are needed.

```mermaid
classDiagram
    class Context {
        +FlowGraph flow_graph
        +Formatter fmt
        +Options options
        +bool is_void
        +Dict switch_nodes
        +DefaultDict case_nodes
        +Set goto_nodes
        +Set emitted_nodes
        +bool has_warned
    }
    
    class Body {
        +bool print_node_comment
        +List~Statement~ statements
        +extend(Body)
        +add_node(Node, bool)
        +add_statement(Statement)
        +add_if_else(IfElseStatement)
        +add_do_while_loop(DoWhileLoop)
        +add_switch(SwitchStatement)
        +is_empty() bool
        +ends_in_jump() bool
        +format(Formatter) str
    }
    
    class Statement {
        <<interface>>
        +should_write() bool
        +format(Formatter) str
    }
    
    Context --> Body : creates
    Body --> Statement : contains
```

**Key responsibilities:**
- `flow_graph`: The control flow graph being processed
- `switch_nodes`: Maps switch nodes to their index (for labeling comments)
- `case_nodes`: Maps target nodes to their case labels (e.g., `case 5:`)
- `goto_nodes`: Nodes that require labels because they are targets of gotos
- `emitted_nodes`: Tracks which nodes have already been written to avoid duplication

Sources: [m2c/if_statements.py:36-49]()

### Statement Type Hierarchy

The code generator uses a union type of statement classes, each representing a different C construct:

| Statement Type | Purpose | Example Output |
|----------------|---------|----------------|
| `SimpleStatement` | Single C statements, including gotos/returns | `x = 5;`, `goto block_10;`, `return 0;` |
| `IfElseStatement` | If-else control flow | `if (x > 0) { ... } else { ... }` |
| `SwitchStatement` | Switch statements (regular & irregular) | `switch (x) { case 0: ... }` |
| `DoWhileLoop` | Do-while loops | `do { ... } while (x < 10);` |
| `LabelStatement` | Case labels and goto targets | `case 5:`, `block_10:` |

All statement types implement two methods:
- `should_write() -> bool`: Returns whether the statement should be output
- `format(fmt: Formatter) -> str`: Generates the C source code string

Sources: [m2c/if_statements.py:51-210]()

### Body Class

The `Body` class is a container for statements that provides high-level operations for building control flow:

```mermaid
graph LR
    subgraph "Body Operations"
        AddNode["add_node()<br/>(from FlowGraph Node)"]
        AddIfElse["add_if_else()<br/>(if-else optimization)"]
        AddSwitch["add_switch()"]
        AddLoop["add_do_while_loop()"]
        Extend["extend()<br/>(merge another Body)"]
    end
    
    subgraph "Body State"
        Statements["statements: List[Statement]"]
        PrintComment["print_node_comment: bool"]
    end
    
    subgraph "Body Queries"
        IsEmpty["is_empty()<br/>(check if writable)"]
        EndsInJump["ends_in_jump()<br/>(check for goto/return)"]
        GetLoneIf["get_lone_if_statement()<br/>(optimization helper)"]
    end
    
    AddNode --> Statements
    AddIfElse --> Statements
    AddSwitch --> Statements
    AddLoop --> Statements
    Extend --> Statements
    
    IsEmpty --> Statements
    EndsInJump --> Statements
    GetLoneIf --> Statements
```

The `Body` class includes optimization logic in `add_if_else()` that rewrites if-else statements to reduce indentation when the if-body ends in a jump.

Sources: [m2c/if_statements.py:212-315]()

## Main Code Generation Flow

### Entry Point: get_function_text()

The `get_function_text()` function is the primary entry point, orchestrating the entire code generation process:

```mermaid
graph TD
    Start["get_function_text(function_info, options)"]
    
    CreateContext["Create Context<br/>(flow_graph, options, formatter)"]
    BuildBodyCall["build_body(context, options)"]
    
    subgraph "Build Function Header"
        Warnings["Format stack warnings"]
        Demangled["Format demangled name comment"]
        Signature["Build function signature<br/>(return type + args)"]
    end
    
    subgraph "Build Function Body"
        FormatBody["body.format(fmt)<br/>(recursive formatting)"]
        LocalVars["Format local variables<br/>(stack variables)"]
        TempVars["Format temp variables<br/>(compiler temps)"]
        PhiVars["Format phi variables<br/>(SSA joins)"]
        ReplaceArg["Format replaced first arg<br/>(type casting)"]
    end
    
    Combine["Combine all pieces<br/>(header + decls + body)"]
    Return["Return complete C function text"]
    
    Start --> CreateContext
    CreateContext --> BuildBodyCall
    BuildBodyCall --> Warnings
    Warnings --> Demangled
    Demangled --> Signature
    Signature --> FormatBody
    FormatBody --> LocalVars
    LocalVars --> TempVars
    TempVars --> PhiVars
    PhiVars --> ReplaceArg
    ReplaceArg --> Combine
    Combine --> Return
```

Sources: [m2c/if_statements.py:1410-1503](), [m2c/main.py:230-242]()

### Core Algorithm: build_flowgraph_between()

The `build_flowgraph_between()` function is the heart of the control flow structuring algorithm. It recursively processes the flow graph between two nodes, emitting structured C code:

```mermaid
graph TD
    Start["build_flowgraph_between(context, start, end)"]
    InitBody["Create empty Body"]
    SetCurrent["curr_start = start"]
    
    LoopCheck{{"curr_start != end?"}}
    
    CheckLoop{{"curr_start.loop &&<br/>not emitted?"}}
    DetectLoop["detect_loop()<br/>(build DoWhileLoop)"]
    EmitLoop["Add DoWhileLoop to body"]
    
    CheckEmitted{{"curr_start in<br/>emitted_nodes &&<br/>is_empty_goto(end)?"}}
    BreakEarly["Break (avoid empty jumps)"]
    
    EmitNode["emit_node(curr_start, body)<br/>(write node or goto)"]
    CheckGoto{{"curr_start.emit_goto?"}}
    EmitGotoStmt["emit_goto() + fallthrough"]
    
    GetPostdom["curr_end = curr_start.immediate_postdominator"]
    
    CheckIrregular{{"switch_detection &&<br/>try_build_irregular_switch?"}}
    EmitIrregular["Add irregular SwitchStatement"]
    
    CheckGuard{{"switch_guard_expr(curr_start)?"}}
    CombineSwitch["Combine guard + SwitchNode<br/>build_switch_between()"]
    
    CheckSwitch{{"isinstance(curr_start,<br/>SwitchNode)?"}}
    EmitSwitch["build_switch_between()"]
    
    CheckCond{{"isinstance(curr_start,<br/>ConditionalNode)?"}}
    BuildCond["build_conditional_subgraph()<br/>(build IfElseStatement)"]
    
    AdvanceCurrent["curr_start = curr_end"]
    ReturnBody["Return body"]
    
    Start --> InitBody
    InitBody --> SetCurrent
    SetCurrent --> LoopCheck
    
    LoopCheck -->|Yes| CheckLoop
    LoopCheck -->|No| ReturnBody
    
    CheckLoop -->|Yes| DetectLoop
    CheckLoop -->|No| CheckEmitted
    DetectLoop --> EmitLoop
    EmitLoop --> AdvanceCurrent
    
    CheckEmitted -->|Yes| BreakEarly
    CheckEmitted -->|No| EmitNode
    BreakEarly --> ReturnBody
    
    EmitNode --> CheckGoto
    CheckGoto -->|Yes| EmitGotoStmt
    CheckGoto -->|No| GetPostdom
    EmitGotoStmt --> AdvanceCurrent
    
    GetPostdom --> CheckIrregular
    CheckIrregular -->|Yes| EmitIrregular
    CheckIrregular -->|No| CheckGuard
    EmitIrregular --> AdvanceCurrent
    
    CheckGuard -->|Yes| CombineSwitch
    CheckGuard -->|No| CheckSwitch
    CombineSwitch --> AdvanceCurrent
    
    CheckSwitch -->|Yes| EmitSwitch
    CheckSwitch -->|No| CheckCond
    EmitSwitch --> AdvanceCurrent
    
    CheckCond -->|Yes| BuildCond
    CheckCond -->|No| AdvanceCurrent
    BuildCond --> AdvanceCurrent
    
    AdvanceCurrent --> LoopCheck
```

**Key Algorithm Features:**
1. Uses immediate postdominators to split the graph into subgraphs at the same indentation level
2. Detects loops, switches, and conditionals at the current node
3. Recursively processes subgraphs for nested control flow
4. Maintains `emitted_nodes` set to avoid duplication and handle gotos

Sources: [m2c/if_statements.py:1171-1292]()

## Control Flow Structure Detection

### If-Else Statement Construction

The `build_conditional_subgraph()` function constructs if-else statements from chains of conditional nodes:

```mermaid
graph TD
    Start["build_conditional_subgraph(context, start, end)"]
    
    FindChain["Find fallthrough chain<br/>of ConditionalNodes"]
    
    subgraph "Chain Finding Logic"
        CurrNode["curr_node = start"]
        CheckNext{{"curr_node.fallthrough_edge<br/>is ConditionalNode &&<br/>postdominated by end &&<br/>all parents in chain?"}}
        AddChain["Add to chained_cond_nodes"]
        NextNode["curr_node = fallthrough_edge"]
    end
    
    TryMakeIf["try_make_if_condition()<br/>(reduce chain to single Condition)"]
    
    subgraph "Condition Reduction"
        CheckReducible{{"Can collapse<br/>pair of nodes?"}}
        CombineOp["Join conditions with && or ||"]
        RemoveNode["Remove child node from graph"]
    end
    
    BuildBodies["Build if_body and else_body<br/>via build_flowgraph_between()"]
    
    ReturnIfElse["Return IfElseStatement"]
    
    Start --> FindChain
    FindChain --> CurrNode
    CurrNode --> CheckNext
    CheckNext -->|Yes| AddChain
    CheckNext -->|No| TryMakeIf
    AddChain --> NextNode
    NextNode --> CheckNext
    
    TryMakeIf --> CheckReducible
    CheckReducible -->|Yes| CombineOp
    CheckReducible -->|No| BuildBodies
    CombineOp --> RemoveNode
    RemoveNode --> CheckReducible
    
    BuildBodies --> ReturnIfElse
```

**Condition Reduction Algorithm:**

The `try_make_if_condition()` function uses an interval analysis approach to collapse chains of conditional nodes into a single boolean expression:

1. Start with a chain of ConditionalNodes where each falls through to the next
2. Iteratively find pairs that form one of four reducible patterns:
   - **OR-left**: `if (A) goto X; if (B) goto Y; else goto X;` → `if (A || B) goto Y; else goto X;`
   - **OR-right**: `if (A) goto X; if (B) goto X; else goto Y;` → `if (A || !B) goto Y; else goto X;`
   - **AND-left**: `if (A) { if (B) goto X; else goto Y; } else goto Y;` → `if (A && !B) goto X; else goto Y;`
   - **AND-right**: `if (A) { if (B) goto X; else goto Y; } else goto X;` → `if (A && B) goto X; else goto Y;`
3. Replace the parent's condition with the combined condition
4. Repeat until only one node remains or no more reductions are possible

Sources: [m2c/if_statements.py:961-1034](), [m2c/if_statements.py:594-732]()

### Switch Statement Detection

m2c supports two types of switch statement detection:

#### Regular Switch Statements

Regular switch statements are detected when a `ConditionalNode` (guard check) falls through to a `SwitchNode`:

```mermaid
graph TD
    Guard["ConditionalNode<br/>(if x >= jtbl_len)"]
    Switch["SwitchNode<br/>(jump table)"]
    Default["Default Case Node"]
    
    Guard -->|"conditional_edge"| Default
    Guard -->|"fallthrough_edge"| Switch
    
    subgraph "Detection Logic"
        CheckGuard["switch_guard_expr(node)<br/>(verify guard matches jump table)"]
        CombineNodes["Mark SwitchNode as emitted<br/>(combine with guard)"]
        BuildSwitch["build_switch_between()<br/>(generate switch body)"]
    end
    
    Switch --> CheckGuard
    CheckGuard --> CombineNodes
    CombineNodes --> BuildSwitch
```

Sources: [m2c/if_statements.py:479-506](), [m2c/if_statements.py:1254-1273]()

#### Irregular Switch Statements

Irregular switch statements are detected from complex trees of `ConditionalNode` and `SwitchNode` objects that all compare the same control expression:

```mermaid
graph TD
    Start["try_build_irregular_switch(context, start, end)"]
    
    Init["Initialize:<br/>- var_expr (control expression)<br/>- node_queue (BFS queue)<br/>- cases (label → node map)<br/>- default_node"]
    
    BFS{{"Pop node from queue"}}
    
    CheckVisited{{"node in visited_nodes<br/>or node == end?"}}
    Skip["Continue to next node"]
    
    CheckEmpty{{"is_empty_goto(node, end)?"}}
    MarkEmpty["Mark as emitted<br/>(will be folded)"]
    
    CheckInterval{{"start dominates node &&<br/>end postdominates node?"}}
    
    CheckBasic{{"isinstance(BasicNode)<br/>and no statements?"}}
    AddSuccessor["Queue successor with same bounds"]
    
    CheckCond{{"isinstance(ConditionalNode)?"}}
    ParseCond["Parse branch_condition<br/>(x == N, x < N, etc.)"]
    UpdateBounds["Update bounds for both branches<br/>Add to cases if x == N"]
    QueueBranches["Queue both branches"]
    
    CheckSwitch{{"isinstance(SwitchNode)?"}}
    AddCases["Add all jump table cases<br/>to cases dict"]
    
    CheckDefault{{"Can be default node?"}}
    SetDefault["default_node = node"]
    
    Validate{{"irregular_comparison_count >= 2<br/>and enough nodes/cases?"}}
    BuildIrregular["Build SwitchStatement<br/>with irregular flag"]
    
    ReturnNone["Return None<br/>(not irregular switch)"]
    
    Start --> Init
    Init --> BFS
    BFS -->|Node available| CheckVisited
    BFS -->|Queue empty| Validate
    
    CheckVisited -->|Yes| Skip
    CheckVisited -->|No| CheckEmpty
    Skip --> BFS
    
    CheckEmpty -->|Yes| MarkEmpty
    CheckEmpty -->|No| CheckInterval
    MarkEmpty --> BFS
    
    CheckInterval -->|No| CheckDefault
    CheckInterval -->|Yes| CheckBasic
    
    CheckBasic -->|Yes| AddSuccessor
    CheckBasic -->|No| CheckCond
    AddSuccessor --> BFS
    
    CheckCond -->|Yes| ParseCond
    CheckCond -->|No| CheckSwitch
    ParseCond --> UpdateBounds
    UpdateBounds --> QueueBranches
    QueueBranches --> BFS
    
    CheckSwitch -->|Yes| AddCases
    CheckSwitch -->|No| CheckDefault
    AddCases --> BFS
    
    CheckDefault -->|Yes| SetDefault
    CheckDefault -->|No| ReturnNone
    SetDefault --> BFS
    
    Validate -->|Yes| BuildIrregular
    Validate -->|No| ReturnNone
```

**Detection Heuristics:**
- Must combine at least 2 "irregular" comparison nodes (excluding guard nodes)
- Must emit at least 3 nodes and have at least 2 distinct case targets
- Tracks bounds through comparisons (`x < N`, `x >= M`) to validate case consistency
- Handles both IDO's `x == N` patterns and GCC's more flexible patterns

Sources: [m2c/if_statements.py:734-959]()

### Loop Detection

Do-while loops are detected by finding backedges in the flow graph:

```mermaid
graph TD
    Start["detect_loop(context, start, end)"]
    
    CheckLoop{{"start.loop exists?"}}
    FindBackedge["Search loop.backedges"]
    
    subgraph "Backedge Validation"
        CheckPostdom{{"node in start.postdominators?"}}
        CheckCond{{"isinstance(ConditionalNode)?"}}
        CheckFallthrough{{"node.fallthrough_edge == end?"}}
    end
    
    ExtractCond["Extract branch_condition<br/>(loop continuation condition)"]
    NewEnd["new_end = backedge node"]
    
    BuildLoopBody["build_flowgraph_between(start, new_end)<br/>(recursive call, skip_loop_detection=True)"]
    EmitBackedge["emit_node(new_end, loop_body)<br/>(emit the condition check)"]
    
    CreateDoWhile["Return DoWhileLoop(loop_body, condition)"]
    ReturnNone["Return None<br/>(not a do-while)"]
    
    Start --> CheckLoop
    CheckLoop -->|No| ReturnNone
    CheckLoop -->|Yes| FindBackedge
    
    FindBackedge --> CheckPostdom
    CheckPostdom -->|No| ReturnNone
    CheckPostdom -->|Yes| CheckCond
    CheckCond -->|No| ReturnNone
    CheckCond -->|Yes| CheckFallthrough
    CheckFallthrough -->|No| ReturnNone
    CheckFallthrough -->|Yes| ExtractCond
    
    ExtractCond --> NewEnd
    NewEnd --> BuildLoopBody
    BuildLoopBody --> EmitBackedge
    EmitBackedge --> CreateDoWhile
```

**Note:** m2c currently only detects do-while loops. For-loops and while-loops are not explicitly detected and will appear as do-while or goto-based constructs.

Sources: [m2c/if_statements.py:1141-1168]()

## Switch Statement Case Labeling

The `add_labels_for_switch()` function manages case label generation and placement:

```mermaid
graph TD
    Start["add_labels_for_switch(context, node, case_type, cases, default_node)"]
    
    CheckHex{{"Use hex for labels?<br/>(max index > 50 and no negatives)?"}}
    
    subgraph "Label Generation"
        IterCases["For each (index, target) in cases"]
        CheckEnum{{"case_type.get_enum_name(index)?"}}
        UseEnum["case_label = 'case ENUM_NAME'"]
        UseHex["case_label = 'case 0xNN'"]
        UseDec["case_label = 'case N'"]
    end
    
    subgraph "Optimization"
        CheckEmpty{{"is_empty_goto(target, default)<br/>or is_empty_goto(target, end)?"}}
        SkipLabel["Add to skipped_labels<br/>(may emit if needed)"]
        EmitLabel["context.case_nodes[target]<br/>.append((switch_index, case_label))"]
    end
    
    CheckDefault{{"default_node != None?"}}
    EmitDefault["context.case_nodes[default_node]<br/>.append((switch_index, 'default'))"]
    
    CheckCount{{"emitted_label_count < 5?"}}
    EmitSkipped["Emit skipped_labels<br/>(force jump table)"]
    
    Return["Return switch_index"]
    
    Start --> CheckHex
    CheckHex --> IterCases
    
    IterCases --> CheckEnum
    CheckEnum -->|Enum found| UseEnum
    CheckEnum -->|No enum| CheckHex
    CheckHex -->|Use hex| UseHex
    CheckHex -->|Use dec| UseDec
    
    UseEnum --> CheckEmpty
    UseHex --> CheckEmpty
    UseDec --> CheckEmpty
    
    CheckEmpty -->|Yes| SkipLabel
    CheckEmpty -->|No| EmitLabel
    
    SkipLabel --> IterCases
    EmitLabel --> IterCases
    
    IterCases -->|Done| CheckDefault
    CheckDefault -->|Yes| EmitDefault
    CheckDefault -->|No| CheckCount
    EmitDefault --> CheckCount
    
    CheckCount -->|Yes| EmitSkipped
    CheckCount -->|No| Return
    EmitSkipped --> Return
```

**Label Optimization:**
- Skips redundant case labels that just jump to the default block or end of switch
- Re-emits skipped labels if the switch has fewer than 5 cases (to encourage compiler to use jump table)
- Supports enum constant names when available from the type system

Sources: [m2c/if_statements.py:419-477]()

## Statement Formatting

Each statement type implements a `format()` method that recursively generates C source code:

### IfElseStatement Formatting

```mermaid
graph TD
    Start["IfElseStatement.format(fmt)"]
    
    SimplifyCond["simplify_condition(self.condition)"]
    FormatCond["format_expr(condition, fmt)"]
    
    subgraph "If Body"
        FormatIfBody["self.if_body.format(fmt)<br/>(recursive)"]
        BuildIfBlock["Build 'if (cond) { ... }'<br/>(with brace style)"]
    end
    
    CheckElse{{"self.else_body != None<br/>and not empty?"}}
    
    CheckLoneIf{{"self.else_body.get_lone_if_statement()?"}}
    FormatElseIf["Format as 'else if (cond2) ...'<br/>(flatten nested ifs)"]
    
    FormatElseBlock["Format as 'else { ... }'<br/>(with brace style)"]
    
    Return["Return formatted string"]
    
    Start --> SimplifyCond
    SimplifyCond --> FormatCond
    FormatCond --> FormatIfBody
    FormatIfBody --> BuildIfBlock
    BuildIfBlock --> CheckElse
    
    CheckElse -->|Yes| CheckLoneIf
    CheckElse -->|No| Return
    
    CheckLoneIf -->|Yes| FormatElseIf
    CheckLoneIf -->|No| FormatElseBlock
    
    FormatElseIf --> Return
    FormatElseBlock --> Return
```

**Brace Style Handling:**
The formatter respects multiple brace styles based on `CodingStyle` options:
- Default: `if (cond) {`
- Allman: `if (cond)\n{`
- K&R (functions only): Similar to default for if-statements

Sources: [m2c/if_statements.py:51-90]()

### SwitchStatement Formatting

```mermaid
graph TD
    Start["SwitchStatement.format(fmt)"]
    
    FormatControl["format_expr(self.jump.control_expr, fmt)"]
    BuildHead["head = 'switch (expr)'"]
    
    subgraph "Comments"
        AddIndex{{"self.index > 0?"}}
        AddIndexComment["comments.append('switch N')"]
        
        CheckIrregular{{"self.jump.is_irregular?"}}
        AddIrregular["comments.append('irregular')"]
        
        CheckJumpTable{{"self.jump.jump_table != None<br/>and body is empty?"}}
        AddJumpTable["comments.append('jump table: ...')"]
    end
    
    CheckEmpty{{"self.body.is_empty()?"}}
    FormatEmpty["Format as 'switch (expr);'<br/>with comments"]
    
    FormatBody["self.body.format(fmt)<br/>(recursive)"]
    Indent["Apply switch_indent_level"]
    BuildBlock["Build 'switch (expr) { ... }'"]
    
    Return["Return formatted string"]
    
    Start --> FormatControl
    FormatControl --> BuildHead
    BuildHead --> AddIndex
    
    AddIndex -->|Yes| AddIndexComment
    AddIndex -->|No| CheckIrregular
    AddIndexComment --> CheckIrregular
    
    CheckIrregular -->|Yes| AddIrregular
    CheckIrregular -->|No| CheckJumpTable
    AddIrregular --> CheckJumpTable
    
    CheckJumpTable -->|Yes| AddJumpTable
    CheckJumpTable -->|No| CheckEmpty
    AddJumpTable --> CheckEmpty
    
    CheckEmpty -->|Yes| FormatEmpty
    CheckEmpty -->|No| FormatBody
    FormatEmpty --> Return
    
    FormatBody --> Indent
    Indent --> BuildBlock
    BuildBlock --> Return
```

**Switch Body Construction:**
The `build_switch_statement()` helper generates the switch body by:
1. Moving any case labels targeting `end` into the body as `case X: break;`
2. Ordering case blocks by assembly position, not jump table order
3. Detecting fallthrough between consecutive cases
4. Adding `break;` statements when needed

Sources: [m2c/if_statements.py:98-133](), [m2c/if_statements.py:1053-1108]()

### Formatting Options

The `Formatter` class (from `m2c/options.py`) provides extensive control over output formatting:

| Option | Effect | Example |
|--------|--------|---------|
| `newline_after_function` | Brace placement for functions | `void fn()\n{` vs `void fn() {` |
| `newline_after_if` | Brace placement for if/while/switch | `if (x)\n{` vs `if (x) {` |
| `newline_before_else` | Else placement | `}\nelse` vs `} else` |
| `switch_indent_level` | Switch case indentation | 1 or 2 levels |
| `pointer_style_left` | Pointer asterisk position | `int* x` vs `int *x` |
| `hex_case` | Force hex for case labels | `case 0xA:` vs `case 10:` |
| `comment_style` | Comment syntax | `/* */` vs `//` vs none |
| `comment_column` | Comment alignment column | 52 (default) |

Sources: [m2c/options.py:18-34](), [m2c/if_statements.py:59-89]()

## Goto-Only Mode

When control flow detection is disabled (`--gotos-only`) or when the flow graph is non-reducible, m2c falls back to `build_naive()`:

```mermaid
graph TD
    Start["build_naive(context, nodes)"]
    
    IterNodes["For each node in nodes"]
    
    CheckReturn{{"isinstance(ReturnNode)?"}}
    CheckReal{{"node.is_real()?"}}
    EmitReturn["emit_node(node, body)"]
    SkipReturn["Skip (will emit on demand)"]
    
    CheckBasic{{"isinstance(BasicNode)?"}}
    EmitBasic["emit_node(node, body)"]
    CheckFallthrough{{"next node == successor?"}}
    EmitGotoBasic["emit_goto(successor, body)"]
    
    CheckSwitch{{"isinstance(SwitchNode)?"}}
    EmitSwitchNode["emit_node(node, body)"]
    AddLabels["add_labels_for_switch()"]
    EmitEmptySwitch["Add empty SwitchStatement<br/>(switch (x);)"]
    
    CheckCond{{"isinstance(ConditionalNode)?"}}
    EmitCond["emit_node(node, body)"]
    BuildIfGoto["Build IfElseStatement<br/>(if (cond) goto ...)"]
    CheckFallthroughCond{{"next node == fallthrough_edge?"}}
    EmitGotoCond["emit_goto(fallthrough_edge, body)"]
    
    Return["Return body"]
    
    Start --> IterNodes
    
    IterNodes --> CheckReturn
    CheckReturn -->|Yes| CheckReal
    CheckReturn -->|No| CheckBasic
    CheckReal -->|Yes| EmitReturn
    CheckReal -->|No| SkipReturn
    
    EmitReturn --> IterNodes
    SkipReturn --> IterNodes
    
    CheckBasic -->|Yes| EmitBasic
    CheckBasic -->|No| CheckSwitch
    EmitBasic --> CheckFallthrough
    CheckFallthrough -->|Yes| IterNodes
    CheckFallthrough -->|No| EmitGotoBasic
    EmitGotoBasic --> IterNodes
    
    CheckSwitch -->|Yes| EmitSwitchNode
    CheckSwitch -->|No| CheckCond
    EmitSwitchNode --> AddLabels
    AddLabels --> EmitEmptySwitch
    EmitEmptySwitch --> IterNodes
    
    CheckCond -->|Yes| EmitCond
    CheckCond -->|No| IterNodes
    EmitCond --> BuildIfGoto
    BuildIfGoto --> CheckFallthroughCond
    CheckFallthroughCond -->|Yes| IterNodes
    CheckFallthroughCond -->|No| EmitGotoCond
    EmitGotoCond --> IterNodes
    
    IterNodes -->|Done| Return
```

This mode is also triggered automatically if `flow_graph.is_reducible()` returns `False`, with a comment indicating the fallback:

```c
/* Flowgraph is not reducible, falling back to gotos-only mode. */
```

Sources: [m2c/if_statements.py:1295-1364](), [m2c/if_statements.py:1366-1407]()

## Integration with Main Pipeline

Code generation is invoked as the final step in the decompilation pipeline:

```mermaid
sequenceDiagram
    participant Main as m2c/main.py::run()
    participant Translate as translate_to_ast()
    participant GetText as get_function_text()
    participant BuildBody as build_body()
    participant Format as Body.format()
    participant Print as stdout
    
    Main->>Translate: Translate flow_graph to AST
    Translate-->>Main: Return FunctionInfo
    
    Main->>GetText: get_function_text(function_info, options)
    GetText->>BuildBody: build_body(context, options)
    BuildBody-->>GetText: Return Body with statements
    
    GetText->>GetText: Format variable declarations
    GetText->>Format: body.format(formatter)
    Format-->>GetText: Return formatted C code
    
    GetText->>GetText: Combine header + decls + body
    GetText-->>Main: Return complete function text
    
    Main->>Print: print(function_text)
```

**Key Files:**
- Entry point: [m2c/main.py:230-246]()
- Main orchestration: [m2c/if_statements.py:1410-1503]()
- Body building: [m2c/if_statements.py:1366-1407]()

Sources: [m2c/main.py:192-242](), [m2c/if_statements.py:1410-1503]()

## Advanced Features

### Comma Condition Expressions

When control flow requires emitting statements before a condition, m2c uses `CommaConditionExpr` to combine them:

```c
// Instead of:
temp = x + 1;
if (temp > 5) { ... }

// CommaConditionExpr can represent:
if ((temp = x + 1, temp > 5)) { ... }
```

The `rewrite_if_ands()` function attempts to avoid these by splitting complex conditions into nested if-statements when possible.

Sources: [m2c/if_statements.py:317-369](), [m2c/if_statements.py:536-545]()

### Early Return Elimination

The `elide_empty_returns()` method removes redundant `return;` statements from the end of void functions:

```c
// Before:
void foo() {
    if (x) {
        bar();
        return;
    } else {
        baz();
        return;
    }
    return;  // redundant
}

// After:
void foo() {
    if (x) {
        bar();
    } else {
        baz();
    }
}
```

Sources: [m2c/if_statements.py:290-307]()

### If-Else Optimization

The `add_if_else()` method in `Body` automatically rewrites if-else statements to reduce indentation when the if-body ends in a jump:

```c
// Compiler output:
if (A) {
    B;
    goto C;
} else {
    D;
}

// Rewritten by m2c:
if (A) {
    B;
    goto C;
}
D;
```

This improves readability by reducing nesting depth.

Sources: [m2c/if_statements.py:239-254]()

### Multiple Passes

The main pipeline supports multiple decompilation passes (`--passes N`) to improve type resolution. Each pass:
1. Builds the control flow graph
2. Translates to AST
3. Generates code (discarded except for last pass)
4. Prunes type information based on inferences

Only the final pass produces actual output.

Sources: [m2c/main.py:167-190]()

## Error Handling and Debugging

### Debug Mode

When `--debug` is enabled, the code generator includes additional information:

- Node boundary comments: `/* Node block_10 */`
- Duplicate return warnings
- Unemitted node detection and reporting

Sources: [m2c/if_statements.py:227-228](), [m2c/if_statements.py:1397-1406]()

### Goto Emission

Labels and gotos are automatically generated when:
- A node is jumped to from multiple locations
- Loop backedges require labels
- Control flow cannot be structured (non-reducible graphs)
- The `# GOTO` comment appears in assembly (manual override)

The `label_for_node()` function generates label names:
- Loop nodes: `loop_N` (where N is the block index)
- Other nodes: `block_N`

Sources: [m2c/if_statements.py:371-376](), [m2c/if_statements.py:412-417]()

### Non-Reducible Graphs

When `flow_graph.is_reducible()` returns False, the code generator automatically falls back to goto-only mode with a warning comment. This ensures that all functions can be decompiled, even if the output is less readable.

Sources: [m2c/if_statements.py:1366-1393]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)

</details>



This page provides an overview of m2c's multi-architecture support system and the abstractions that enable decompilation of MIPS, ARM, and PowerPC assembly code. It describes the plugin-style architecture system, common interfaces that each backend implements, and architecture-specific considerations.

For detailed information about individual architecture backends, see [MIPS Backend](#4.1), [ARM Backend](#4.2), and [PowerPC Backend](#4.3). For information about the overall decompilation pipeline that uses these backends, see [Decompilation Pipeline](#3.1).

## Architecture Abstraction Hierarchy

m2c uses a layered inheritance hierarchy to organize architecture-specific functionality. Each layer adds progressively more complex capabilities, from basic assembly parsing through control flow analysis to final IR translation.

**Architecture Abstraction Layers**

```mermaid
graph TB
    ArchAsmParsing["ArchAsmParsing<br/>asm_instruction.py<br/>- all_regs<br/>- aliased_regs<br/>- normalize_instruction()"]
    ArchAsm["ArchAsm<br/>instruction.py<br/>+ arch enum<br/>+ re_comment<br/>+ register sets<br/>+ missing_return()<br/>+ parse()"]
    ArchFlowGraph["ArchFlowGraph<br/>flow_graph.py<br/>+ asm_patterns<br/>+ simplify_ir()"]
    Arch["Arch<br/>translate.py<br/>+ home_space_size<br/>+ base_return_regs<br/>+ function_abi()<br/>+ function_return()<br/>+ ir_patterns"]
    
    MipsArch["MipsArch<br/>arch_mips.py"]
    ArmArch["ArmArch<br/>arch_arm.py"]
    PpcArch["PpcArch<br/>arch_ppc.py"]
    
    ArchAsmParsing --> ArchAsm
    ArchAsm --> ArchFlowGraph
    ArchFlowGraph --> Arch
    
    Arch --> MipsArch
    Arch --> ArmArch
    Arch --> PpcArch
    
    style ArchAsmParsing fill:#f9f9f9
    style ArchAsm fill:#f9f9f9
    style ArchFlowGraph fill:#f9f9f9
    style Arch fill:#f9f9f9
```

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-42](), [m2c/translate.py:79-123]()

### Layer Responsibilities

| Layer | Primary Responsibility | Key Methods/Attributes |
|-------|----------------------|----------------------|
| `ArchAsmParsing` | Basic instruction parsing and register aliasing | `normalize_instruction()`, `all_regs`, `aliased_regs`, `supports_dollar_regs` |
| `ArchAsm` | Architecture identification and instruction creation | `parse()`, `missing_return()`, `arch`, `re_comment`, register sets |
| `ArchFlowGraph` | Control flow and pattern simplification | `asm_patterns`, `simplify_ir()` |
| `Arch` | ABI, calling conventions, and IR translation | `function_abi()`, `function_return()`, `home_space_size`, `ir_patterns` |

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-42](), [m2c/translate.py:79-123]()

## Core Components Each Backend Implements

Each architecture backend (MIPS, ARM, PowerPC) must provide implementations for several critical components that enable the decompiler to understand and translate architecture-specific assembly code.

**Architecture Backend Components**

```mermaid
graph LR
    subgraph "Assembly Level"
        A1["Register Definitions<br/>all_regs, saved_regs, temp_regs"]
        A2["Instruction Normalization<br/>normalize_instruction()"]
        A3["Instruction Parsing<br/>parse()"]
    end
    
    subgraph "Control Flow Level"
        B1["ASM Pattern Matching<br/>asm_patterns list"]
        B2["IR Simplification<br/>simplify_ir()"]
    end
    
    subgraph "Translation Level"
        C1["Calling Convention<br/>function_abi()"]
        C2["Return Values<br/>function_return()"]
        C3["Instruction Translation<br/>eval_fn implementations"]
    end
    
    A1 --> A3
    A2 --> A3
    A3 --> B1
    B1 --> B2
    B2 --> C1
    C1 --> C3
    C2 --> C3
```

Sources: [m2c/arch_mips.py:1-100](), [m2c/arch_arm.py:974-1006](), [m2c/arch_ppc.py:421-500]()

### Register Definitions

Each backend defines its register sets to guide type inference and register allocation during decompilation:

```mermaid
graph TD
    AllRegs["all_regs<br/>Complete register set"]
    ArgRegs["argument_regs<br/>Function parameters"]
    SavedRegs["saved_regs<br/>Callee-saved"]
    TempRegs["temp_regs<br/>Caller-saved"]
    ReturnRegs["all_return_regs<br/>Return values"]
    SimpleTemp["simple_temp_regs<br/>Scratch registers"]
    
    AllRegs --> ArgRegs
    AllRegs --> SavedRegs
    AllRegs --> TempRegs
    AllRegs --> ReturnRegs
    TempRegs --> SimpleTemp
```

**Example: ARM Register Definitions**

| Register Set | Registers | Purpose |
|-------------|-----------|---------|
| `argument_regs` | r0-r3 | Function arguments |
| `saved_regs` | r4-r11, lr | Callee-saved registers |
| `simple_temp_regs` | r12 | Scratch register |
| `all_return_regs` | r0, r1 | Return values |
| `stack_pointer_reg` | sp | Stack pointer |
| `return_address_reg` | lr | Link register |

Sources: [m2c/arch_arm.py:982-1006](), [m2c/arch_mips.py:564-605](), [m2c/arch_ppc.py:429-510]()

### Instruction Normalization

The `normalize_instruction()` method standardizes instruction formats before parsing. This handles:
- Architecture-specific syntax variations (e.g., UAL vs pre-UAL on ARM)
- Pseudo-instructions expansion
- Instruction simplification

**Example: ARM Normalization Steps**

1. Strip `.n` and `.w` width specifiers: `adds.w` → `adds`
2. Handle pre-UAL to UAL conversion for Thumb instructions
3. Expand pseudo-instructions: `cpy` → `mov`, `neg` → `rsb`
4. Normalize multi-operand instructions to three-operand form
5. Expand load/store with writeback into separate instructions

Sources: [m2c/arch_arm.py:1039-1120](), [m2c/arch_mips.py:638-671](), [m2c/arch_ppc.py:685-755]()

### Pattern Matching Systems

Each backend defines two types of patterns to recognize and simplify code sequences:

**Pattern Types**

```mermaid
graph LR
    ASM["ASM Patterns<br/>asm_patterns<br/>Match at parse time"]
    IR["IR Patterns<br/>ir_patterns<br/>Match using dataflow"]
    
    ASM --> NormAsm["Normalized Assembly"]
    IR --> FlowGraph["Flow Graph with<br/>dependency analysis"]
    
    NormAsm --> Simplified["Simplified Assembly"]
    FlowGraph --> Simplified
```

**ASM Patterns** (defined in `asm_patterns` list):
- Match consecutive assembly instructions
- Applied during initial parsing
- Used for compiler-specific idioms and optimizations
- Example: ARM's `ConditionalInstrPattern` converts conditional execution to branches

**IR Patterns** (defined in `ir_patterns` list):
- Match based on register dependencies across instructions
- Applied after control flow analysis
- Can match reordered/interleaved instructions
- Example: PowerPC's `FloatishToSintIrPattern` recognizes float-to-int conversions

Sources: [m2c/arch_arm.py:448-867](), [m2c/arch_ppc.py:98-418](), [m2c/arch_mips.py:175-531](), [m2c/asm_pattern.py:1-50](), [m2c/ir_pattern.py:42-100]()

## Target Selection and Configuration

Architecture backends are selected using the `--target` command-line flag with a target triple format: `architecture-compiler-language`.

**Target Triple Components**

```mermaid
graph LR
    Triple["Target Triple<br/>--target=arch-compiler-lang"]
    
    Arch["Architecture<br/>mips, arm, ppc"]
    Compiler["Compiler<br/>ido, gcc, mwcc, armcc"]
    Lang["Language<br/>c, c++"]
    
    Triple --> Arch
    Triple --> Compiler
    Triple --> Lang
    
    Arch --> Select["Selected Backend<br/>MipsArch / ArmArch / PpcArch"]
    Compiler --> Patterns["Compiler-specific<br/>patterns & behavior"]
    Lang --> Demangling["Name demangling<br/>for C++"]
```

**Supported Target Triples**

| Architecture | Compilers | Example Targets |
|-------------|-----------|----------------|
| MIPS | ido, gcc | `mips-ido-c`, `mips-gcc-c++` |
| ARM | gcc, armcc | `arm-gcc-c`, `arm-armcc-c++` |
| PowerPC | mwcc, gcc | `ppc-mwcc-c++`, `ppc-gcc-c` |

Sources: [m2c/options.py:80-150](), [m2c/arch_mips.py:532-563](), [m2c/arch_arm.py:974-981](), [m2c/arch_ppc.py:421-428]()

## Architecture-Specific Features

Different architectures have unique characteristics that require specialized handling in the decompiler.

**Architecture Distinguishing Features**

```mermaid
graph TB
    subgraph "MIPS Features"
        M1["Delay Slots<br/>has_delay_slot=True"]
        M2["Branch Likely<br/>is_branch_likely=True"]
        M3["Hi/Lo Registers<br/>MULT_HI, MULTU_HI"]
    end
    
    subgraph "ARM Features"
        A1["Conditional Execution<br/>Instruction suffixes"]
        A2["Barrel Shifter<br/>Inline shift operations"]
        A3["Unified Assembly<br/>UAL vs pre-UAL syntax"]
    end
    
    subgraph "PowerPC Features"
        P1["Link Register<br/>Function calls via lr"]
        P2["Condition Register<br/>cr0_lt, cr0_gt, cr0_eq"]
        P3["Paired Singles<br/>psq_st, psq_l"]
    end
```

Sources: [m2c/arch_mips.py:1-100](), [m2c/arch_arm.py:1-200](), [m2c/arch_ppc.py:1-100]()

### MIPS-Specific Handling

**Delay Slots**: MIPS branch and jump instructions execute their following instruction (delay slot) before the branch takes effect. m2c handles this by:
- Marking instructions with `has_delay_slot=True`
- Ensuring delay slot instructions are parsed with the branch
- Normalizing branch-likely patterns where delay slot is conditional

**Division Patterns**: MIPS lacks native integer division instructions. Compilers emit complex patterns with checks for division by zero and overflow. m2c recognizes patterns like `DivPattern`, `DivuPattern`, `ModP2Pattern` to simplify these back to division operations.

Sources: [m2c/arch_mips.py:175-304](), [m2c/flow_graph.py:211-277]()

### ARM-Specific Handling

**Conditional Execution**: Most ARM instructions can be conditionally executed based on condition flags (eq, ne, cs, etc.). The `ConditionalInstrPattern` converts sequences of conditional instructions into structured if/else blocks:

```mermaid
graph LR
    Cond["movne r0, #1<br/>moveq r0, #0"]
    Branch["bne .label<br/>mov r0, #0<br/>.label:<br/>mov r0, #1"]
    
    Cond -->|ConditionalInstrPattern| Branch
```

**Barrel Shifter**: ARM allows the second operand of data processing instructions to be shifted inline. The `ShiftedRegPattern` extracts these into separate shift instructions for clearer decompilation.

Sources: [m2c/arch_arm.py:560-673](), [m2c/arch_arm.py:795-866](), [m2c/asm_instruction.py:13]()

### PowerPC-Specific Handling

**Condition Register**: PowerPC uses a dedicated condition register (CR) with fields like `cr0_lt`, `cr0_gt`, `cr0_eq`. The `FcmpoCrorPattern` recognizes compound floating-point comparisons that use `cror` to combine condition bits.

**Integer-Float Conversions**: PowerPC lacks direct integer-to-float conversion instructions. Compilers use complex patterns involving the stack and magic constants. m2c defines IR patterns like `SintToDoubleIrPattern` and `UintToFloatIrPattern` to recognize and simplify these.

Sources: [m2c/arch_ppc.py:98-121](), [m2c/arch_ppc.py:350-418]()

## Calling Conventions (ABI)

Each architecture backend implements `function_abi()` to define how function parameters and return values are passed. This varies by architecture and compiler.

**ABI Component Flow**

```mermaid
graph TB
    FnSig["Function Signature<br/>from context"]
    LikelyRegs["Likely Register Usage<br/>from flow analysis"]
    
    FnSig --> FnAbi["function_abi()"]
    LikelyRegs --> FnAbi
    
    FnAbi --> ArgSlots["AbiArgSlot List<br/>Parameters"]
    FnAbi --> PossibleRegs["Possible Args<br/>For varargs"]
    
    ArgSlots --> Stack["Stack Locations"]
    ArgSlots --> Regs["Register Locations"]
    
    style FnAbi fill:#f0f0f0
```

**Parameter Passing Example: ARM**

| Parameter | Type | Location |
|-----------|------|----------|
| param1 | int/ptr | r0 |
| param2 | int/ptr | r1 |
| param3 | int/ptr | r2 |
| param4 | int/ptr | r3 |
| param5+ | any | Stack (offset 0, 4, 8...) |
| float/double | varies | Depends on hard/soft float ABI |

**Return Value Handling**

The `function_return()` method maps function call results to registers:

```mermaid
graph LR
    FnCall["Function Call<br/>Expression"]
    
    FnReturn["function_return()"]
    
    FnCall --> FnReturn
    
    FnReturn --> R0["Register r0/r3<br/>Primary return"]
    FnReturn --> R1["Register r1/r4<br/>Secondary (64-bit)"]
    FnReturn --> F1["Float Register<br/>f1/fr1"]
```

Sources: [m2c/arch_arm.py:1508-1587](), [m2c/arch_mips.py:1286-1380](), [m2c/arch_ppc.py:1142-1244](), [m2c/translate.py:86-113]()

## Architecture Registration and Initialization

The architecture backends are instantiated based on the target specification. Each backend is a singleton class that provides all architecture-specific logic.

**Architecture Instantiation**

```mermaid
graph TB
    Options["Options<br/>--target=arch-compiler-lang"]
    Target["Target Object<br/>options.py"]
    
    Options --> Target
    
    Target --> ArchSelect{"Architecture?"}
    
    ArchSelect -->|"MIPS"| MipsArch["MipsArch()<br/>arch_mips.py"]
    ArchSelect -->|"ARM"| ArmArch["ArmArch()<br/>arch_arm.py"]
    ArchSelect -->|"PPC"| PpcArch["PpcArch()<br/>arch_ppc.py"]
    
    MipsArch --> GlobalInfo["GlobalInfo<br/>stores arch instance"]
    ArmArch --> GlobalInfo
    PpcArch --> GlobalInfo
```

The selected architecture instance is stored in `GlobalInfo.arch` and is accessible throughout the decompilation pipeline.

Sources: [m2c/options.py:80-150](), [m2c/translate.py:1955-2008](), [m2c/main.py:1-100]()

---

# Page: MIPS Backend

# MIPS Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)
- [tests/end_to_end/gcc-division/gcc-o2-flags.txt](tests/end_to_end/gcc-division/gcc-o2-flags.txt)
- [tests/end_to_end/gcc-division/gcc-o2-out.c](tests/end_to_end/gcc-division/gcc-o2-out.c)
- [tests/end_to_end/gcc-division/gcc-o2.s](tests/end_to_end/gcc-division/gcc-o2.s)
- [tests/end_to_end/gcc-division/irix-g-flags.txt](tests/end_to_end/gcc-division/irix-g-flags.txt)
- [tests/end_to_end/gcc-division/irix-g-out.c](tests/end_to_end/gcc-division/irix-g-out.c)
- [tests/end_to_end/gcc-division/irix-g.s](tests/end_to_end/gcc-division/irix-g.s)
- [tests/end_to_end/gcc-division/irix-o2-flags.txt](tests/end_to_end/gcc-division/irix-o2-flags.txt)
- [tests/end_to_end/gcc-division/irix-o2-out.c](tests/end_to_end/gcc-division/irix-o2-out.c)
- [tests/end_to_end/gcc-division/irix-o2.s](tests/end_to_end/gcc-division/irix-o2.s)
- [tests/end_to_end/gcc-division/mwcc-o4p.s](tests/end_to_end/gcc-division/mwcc-o4p.s)
- [tests/end_to_end/gcc-division/orig.c](tests/end_to_end/gcc-division/orig.c)

</details>



## Purpose and Scope

The MIPS Backend is the architecture-specific component of m2c that handles MIPS assembly code. It provides instruction parsing, normalization, pattern matching, and translation into m2c's intermediate representation for MIPS-based binaries.

This page covers MIPS-specific functionality including delay slots, branch-likely instructions, compiler-specific patterns, and ABI conventions. For information about the general architecture support system, see [Architecture Support](#4). For PowerPC-specific features, see [PowerPC Backend](#4.3). For ARM-specific features, see [ARM Backend](#4.2).

## Architecture Integration

The MIPS backend integrates into m2c's multi-architecture system through class inheritance and interface implementation:

```mermaid
graph TB
    ArchAsmParsing["ArchAsmParsing<br/>(asm_instruction.py)"]
    ArchAsm["ArchAsm<br/>(instruction.py)"]
    ArchFlowGraph["ArchFlowGraph<br/>(flow_graph.py)"]
    Arch["Arch<br/>(translate.py)"]
    
    MipsArch["MipsArch<br/>(arch_mips.py)"]
    MipseeArch["MipseeArch<br/>(arch_mips.py)"]
    
    ArchAsmParsing --> ArchAsm
    ArchAsm --> ArchFlowGraph
    ArchFlowGraph --> Arch
    Arch --> MipsArch
    MipsArch --> MipseeArch
    
    MipsArch --> Patterns["Assembly Patterns"]
    Patterns --> DivPattern["DivPattern"]
    Patterns --> ModP2Pattern["ModP2Pattern1/2"]
    Patterns --> MemcpyPattern["MemcpyPattern"]
    Patterns --> Mips1Double["Mips1DoubleLoadStorePattern"]
```

**Key Classes:**
- `MipsArch`: Base MIPS implementation supporting standard MIPS ISA
- `MipseeArch`: Extended implementation for MIPS with Emotion Engine (PS2) instructions

Sources: [m2c/arch_mips.py:829-855](), [m2c/translate.py:79-124]()

## Instruction Parsing and Normalization

### Instruction Normalization

The MIPS backend normalizes assembly instructions into canonical forms to simplify later processing:

```mermaid
graph LR
    Raw["Raw Assembly<br/>Instruction"]
    Normalize["normalize_instruction()"]
    Canonical["Canonicalized<br/>Instruction"]
    
    Raw --> Normalize
    Normalize --> Canonical
    
    Normalize --> PseudoExpand["Pseudo-op<br/>Expansion"]
    Normalize --> ThreeReg["3-operand<br/>Normalization"]
    Normalize --> ZeroReg["$zero Register<br/>Handling"]
```

**Common Normalizations:**

| Original Form | Normalized Form | Purpose |
|--------------|-----------------|---------|
| `move $a, $b` | `addu $a, $b, $zero` | Unify move operations |
| `li $a, N` | `addiu $a, $zero, N` | Eliminate pseudo-instructions |
| `negu $a, $b` | `subu $a, $zero, $b` | Canonicalize negation |
| `not $a, $b` | `nor $a, $b, $zero` | Canonicalize bitwise NOT |
| `beqz $a, .L` | `beq $a, $zero, .L` | Unify branch formats |

Sources: [m2c/arch_mips.py:857-947]()

### Multi-Operand Expansion

Instructions with fewer than three operands are expanded to three-operand form when they belong to `LENGTH_THREE` instructions:

```mermaid
graph TB
    TwoOp["2-operand form<br/>slt $a, $b"]
    Check{{"Is mnemonic<br/>in LENGTH_THREE?"}}
    Expand["Expand to 3-operand<br/>slt $a, $a, $b"]
    NoChange["Keep as-is"]
    
    TwoOp --> Check
    Check -->|Yes| Expand
    Check -->|No| NoChange
```

Sources: [m2c/arch_mips.py:106-166](), [m2c/arch_mips.py:919-922]()

## Delay Slots and Branch-Likely Instructions

### Delay Slot Handling

MIPS branch and jump instructions have delay slots - the instruction immediately following a branch is always executed before the branch takes effect:

```mermaid
graph TB
    subgraph "Delay Slot Execution"
        Branch["Branch Instruction<br/>beq $a, $b, .label"]
        DelaySlot["Delay Slot<br/>addiu $v0, $v0, 1"]
        Target["Branch Target<br/>.label:"]
        
        Branch --> DelaySlot
        DelaySlot --> Target
    end
    
    subgraph "Flow Graph Processing"
        Parse["parse() marks<br/>has_delay_slot=True"]
        FlowGraph["build_flowgraph()<br/>processes delay slot"]
        BlockSplit["Delay slot becomes<br/>part of branch block"]
    end
```

The flow graph builder handles delay slots by ensuring the delay slot instruction is included in the same basic block as the branch instruction.

Sources: [m2c/arch_mips.py:949-960](), [m2c/flow_graph.py:181-188]()

### Branch-Likely Instructions

Branch-likely instructions (`beqzl`, `bnezl`, `beql`, etc.) only execute their delay slot if the branch is **taken**. These complicate control flow analysis:

```mermaid
graph LR
    BranchLikely["beqzl $a, .label<br/>instruction in delay slot"]
    Taken{{"Branch<br/>Taken?"}}
    ExecDelay["Execute delay slot<br/>then jump"]
    SkipDelay["Skip delay slot<br/>fall through"]
    
    BranchLikely --> Taken
    Taken -->|Yes| ExecDelay
    Taken -->|No| SkipDelay
```

**Normalization Patterns:**

IDO and GCC compilers emit branch-likely instructions in specific patterns that m2c normalizes back to regular branches:

Sources: [m2c/flow_graph.py:211-251](), [m2c/flow_graph.py:253-335]()

## Assembly Patterns

The MIPS backend includes numerous assembly patterns to recognize compiler-generated optimizations and idioms:

### Division and Modulo Patterns

Compilers optimize division by constants using multiplication by reciprocal. The MIPS backend recognizes these patterns:

```mermaid
graph TB
    subgraph "Division by Constant Patterns"
        DivP2_1["DivP2Pattern1<br/>x / 2^n (different regs)"]
        DivP2_2["DivP2Pattern2<br/>x / 2^n (same reg)"]
        Div2S16["Div2S16Pattern<br/>s16 / 2"]
        Div2S32_1["Div2S32Pattern1<br/>s32 / 2 (temp reg)"]
        Div2S32_2["Div2S32Pattern2<br/>s32 / 2 (in-place)"]
    end
    
    subgraph "Modulo by Power-of-2"
        ModP2_1["ModP2Pattern1<br/>x % 2^n (small mask)"]
        ModP2_2["ModP2Pattern2<br/>x % 2^n (large mask)"]
    end
    
    subgraph "General Division"
        DivPattern["DivPattern<br/>Signed division guards"]
        DivuPattern["DivuPattern<br/>Unsigned division guards"]
    end
```

**Example Pattern - Division by Power of 2:**

The compiler emits a sequence to handle negative numbers correctly:
```
bgez $i, .A      # if (i >= 0) skip adjustment
sra $o, $i, N    # result = i >> N
addiu $at, $i, (2^N - 1)  # add 2^N-1 for negative numbers
sra $o, $at, N   # result = adjusted >> N
.A:
```

This gets recognized and replaced with: `div.fictive $o, $i, 2^N`

Sources: [m2c/arch_mips.py:175-350]()

### Float Conversion Patterns

MIPS has limited floating-point conversion instructions, so compilers emit complex sequences:

```mermaid
graph TB
    UtfPattern["UtfPattern<br/>Unsigned to Float"]
    FtuPattern["FtuPattern<br/>Float to Unsigned"]
    
    UtfPattern --> UtfSeq["bgez + cvt.s.w + add.s<br/>sequence recognition"]
    FtuPattern --> FtuSeq["fcmp + sub + cvt<br/>sequence recognition"]
    
    UtfSeq --> UtfReplace["cvt.s.u.fictive"]
    FtuSeq --> FtuReplace["cvt.u.s.fictive"]
```

Sources: [m2c/arch_mips.py:336-401]()

### MIPS I Double-Precision Pattern

MIPS I lacks `ldc1`/`sdc1` instructions. Compilers use two `lwc1` instructions to load/store double-precision floats:

```mermaid
graph LR
    Pattern["lwc1 $f0, offset($base)<br/>lwc1 $f1, (offset+4)($base)"]
    Check{{"Consecutive<br/>f-registers?"}}
    Replace["ldc1 $f0, offset($base)"]
    
    Pattern --> Check
    Check -->|Yes| Replace
```

Sources: [m2c/arch_mips.py:403-446]()

### Other Patterns

| Pattern Class | Purpose | Replacement |
|--------------|---------|-------------|
| `GccSqrtPatternJal` | GCC sqrt via function call | `sqrt.s.fictive` |
| `GccSqrtPatternJalr` | GCC sqrt via register | `sqrt.s.fictive` |
| `MemcpyPattern` | Loop-unrolled memcpy | `memcpy.fictive` |

Sources: [m2c/arch_mips.py:448-647]()

## Register Conventions and ABI

### Register Classification

```mermaid
graph TB
    subgraph "Argument Registers"
        A0["$a0-$a3<br/>Integer args 0-3"]
        F12["$f12, $f14<br/>Float args 0-1"]
    end
    
    subgraph "Return Value Registers"
        V0["$v0-$v1<br/>Integer returns"]
        F0["$f0<br/>Float return"]
    end
    
    subgraph "Temporary Registers"
        T0["$t0-$t9<br/>Caller-saved"]
        AT["$at<br/>Assembler temp"]
    end
    
    subgraph "Saved Registers"
        S0["$s0-$s7<br/>Callee-saved"]
        FP["$fp ($s8)<br/>Frame pointer"]
    end
    
    subgraph "Special Registers"
        SP["$sp<br/>Stack pointer"]
        RA["$ra<br/>Return address"]
        GP["$gp<br/>Global pointer"]
    end
```

**Register Lists in Code:**

```python
argument_regs = [Register(r) for r in ["a0", "a1", "a2", "a3", 
                                        "f12", "f14"]]
base_return_regs = [(Register("v0"), False), (Register("f0"), True)]
saved_regs = [Register(r) for r in ["s0", "s1", "s2", "s3", 
                                     "s4", "s5", "s6", "s7", "fp", "ra"]]
temp_regs = argument_regs + simple_temp_regs + [Register("at")]
```

Sources: [m2c/arch_mips.py:649-685]()

### ABI Implementation

The `function_abi()` method computes register and stack locations for function parameters:

```mermaid
graph TB
    FnSig["Function Signature<br/>from types"]
    ABICalc["function_abi()"]
    
    ABICalc --> IntRegs["Map int params<br/>to $a0-$a3"]
    ABICalc --> FloatRegs["Map float params<br/>to $f12, $f14"]
    ABICalc --> Stack["Overflow params<br/>to stack"]
    
    IntRegs --> Slots["AbiArgSlot objects"]
    FloatRegs --> Slots
    Stack --> Slots
    
    FnSig --> ABICalc
    Slots --> Result["Abi object"]
```

**Stack Layout:**

For non-variadic functions:
- First 4 words (16 bytes): Argument space for registers (may be unused)
- Following words: Additional arguments beyond the first 4

Sources: [m2c/arch_mips.py:695-786]()

## Compiler-Specific Support

### IDO Compiler

The MIPS backend has specialized support for the IDO compiler (SGI's MIPS compiler):

**Features:**
- Branch-likely normalization patterns specific to IDO idioms
- Division optimization patterns matching IDO's code generation
- Stack frame layout conventions

**Target Specification:** `--target=mips-ido-c`

### GCC Compiler

Support for GCC's MIPS code generation:

**Features:**
- Different branch-likely patterns from IDO
- GCC-specific sqrt implementation recognition
- Alternative division optimization patterns

**Target Specification:** `--target=mips-gcc-c`

### MIPSEE (PlayStation 2)

The `MipseeArch` subclass extends `MipsArch` for the Emotion Engine:

**Additional Instructions:**
- `sq` / `lq`: Store/load quadword (128-bit)
- `pextlw`, `pextuw`: Parallel extend instructions
- `qmfc2`, `qmtc2`: Quad move from/to coprocessor 2

Sources: [m2c/arch_mips.py:1637-1714]()

## Instruction Translation

### Instruction Map

The MIPS backend provides translation functions for each instruction mnemonic:

```mermaid
graph TB
    Instruction["MIPS Instruction"]
    Lookup["Look up in<br/>INSTR_MAP"]
    
    Lookup --> Simple["Simple Instructions<br/>(add, sub, or, etc.)"]
    Lookup --> Load["Load Instructions<br/>(lw, lb, lh, etc.)"]
    Lookup --> Store["Store Instructions<br/>(sw, sb, sh, etc.)"]
    Lookup --> Branch["Branch Instructions<br/>(beq, bne, etc.)"]
    Lookup --> Complex["Complex Patterns<br/>(div, mult, etc.)"]
    
    Simple --> IRExpr["Expression IR node"]
    Load --> IRExpr
    Store --> IRStmt["Statement IR node"]
    Branch --> IRCond["Condition IR node"]
    Complex --> IRMulti["Multiple IR nodes"]
    
    Instruction --> Lookup
```

**Example Translation Mappings:**

| Instruction | Handler Function | Result IR |
|------------|------------------|-----------|
| `addiu` | `handle_addi` | `BinaryOp("+")` or `AddressOf` |
| `lw` | `handle_lw` | `StructAccess` or load |
| `sw` | `make_store` | `StoreStmt` |
| `div` | `handle_div_delay` | `BinaryOp("/")` |
| `slt` | `handle_slt` | `BinaryOp("<")` |

Sources: [m2c/arch_mips.py:1089-1291]()

### Delay Slot Evaluation

Instructions with delay slots require special handling during translation:

```mermaid
graph LR
    DelayInstr["Instruction with<br/>delay slot"]
    SaveState["Save NodeState"]
    EvalDelay["Evaluate delay<br/>slot instruction"]
    EvalMain["Evaluate main<br/>instruction"]
    Restore["Restore NodeState"]
    
    DelayInstr --> SaveState
    SaveState --> EvalDelay
    EvalDelay --> Restore
    Restore --> EvalMain
```

The delay slot instruction is evaluated first, but its effects are applied before the branch takes effect.

Sources: [m2c/arch_mips.py:949-987]()

## Key Implementation Details

### Home Space

MIPS has no "home space" (unlike PowerPC), so this is set to 0:

```python
home_space_size = 0
```

### Global Pointer Register

The `$gp` register points to a global data area. Instructions like `lw $a, %got(symbol)($gp)` are recognized as address loads rather than memory loads:

```python
ref = args.maybe_got_imm(1)
if ref is not None:
    sym = args.stack_info.global_info.address_of_gsym(ref.sym.symbol_name)
    return add_imm(args.reg_ref(0), sym, Literal(ref.offset), args)
```

Sources: [m2c/evaluate.py:219-225]()

### Fictive Instructions

The MIPS backend introduces "fictive" (synthetic) instructions to represent compiler optimizations:

| Fictive Instruction | Purpose |
|-------------------|---------|
| `div.fictive` | Recognized division pattern |
| `mod.fictive` | Recognized modulo pattern |
| `cvt.s.u.fictive` | Unsigned-to-float conversion |
| `cvt.u.s.fictive` | Float-to-unsigned conversion |
| `sqrt.s.fictive` | Square root operation |
| `memcpy.fictive` | Memory copy operation |

These simplify the IR and make the output more readable.

Sources: [m2c/arch_mips.py:175-647]()

## Pattern Matching System

### Pattern Definition

Patterns are defined using the `SimpleAsmPattern` base class and `make_pattern()` helper:

```python
class DivP2Pattern1(SimpleAsmPattern):
    pattern = make_pattern(
        "bgez $i, .A",
        "sra $o, $i, N",
        "addiu $at, $i, ((1 << N) - 1)",
        "sra $o, $at, N",
        ".A:",
    )
    
    def replace(self, m: AsmMatch) -> Replacement:
        shift = m.literals["N"] & 0x1F
        div = AsmInstruction("div.fictive", [m.regs["o"], m.regs["i"], 
                                            AsmLiteral(2**shift)])
        return Replacement([div], len(m.body) - 1)
```

**Pattern Syntax:**
- `$x`: Symbolic register (any single-letter variable)
- `N`: Symbolic literal (any uppercase variable)
- `.A:`: Symbolic label
- `*`: Wildcard (matches any single instruction)
- `?`: Optional (instruction may or may not be present)

Sources: [m2c/asm_pattern.py:37-49](), [m2c/arch_mips.py:253-270]()

### Pattern Application

Patterns are applied during flow graph construction:

```mermaid
graph TB
    Input["Assembly<br/>Instructions"]
    Matcher["AsmMatcher"]
    
    Matcher --> TryPattern["Try each pattern<br/>in asm_patterns list"]
    TryPattern --> Match{{"Pattern<br/>matches?"}}
    Match -->|Yes| Replace["Apply replacement"]
    Match -->|No| Next["Try next pattern"]
    
    Replace --> Output["Modified<br/>Instructions"]
    Next --> TryPattern
    
    Input --> Matcher
```

Sources: [m2c/flow_graph.py:387-429](), [m2c/asm_pattern.py:218-263]()

---

**Primary Sources:**
- [m2c/arch_mips.py:1-1714]()
- [m2c/translate.py:79-124]()
- [m2c/flow_graph.py:39-43]()
- [m2c/asm_pattern.py:1-263]()
- [m2c/evaluate.py:1-1300]()
- [m2c/instruction.py:160-184]()

---

# Page: ARM Backend

# ARM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)

</details>



## Purpose and Scope

The ARM Backend provides architecture-specific support for decompiling ARM assembly code, including both ARM and Thumb instruction sets. This document covers ARM instruction parsing, normalization, conditional execution handling, barrel shifter operations, and ARM-specific patterns and optimizations.

For general architecture concepts and the overall decompilation pipeline, see [Core Architecture](#3). For instruction-level abstractions shared across architectures, see [Assembly Parsing](#3.2). For comparison with other architectures, see [MIPS Backend](#4.1) and [PowerPC Backend](#4.3).

---

## Architecture Overview

The ARM backend is implemented primarily in `m2c/arch_arm.py` and extends the `Arch` base class to provide ARM-specific functionality throughout the decompilation pipeline.

### ARM Backend Class Hierarchy

```mermaid
classDiagram
    class ArchAsmParsing {
        <<abstract>>
        +all_regs: List[Register]
        +aliased_regs: Dict
        +normalize_instruction()
    }
    
    class ArchAsm {
        <<abstract>>
        +arch: ArchEnum
        +stack_pointer_reg: Register
        +argument_regs: List
        +parse()
        +missing_return()
    }
    
    class ArchFlowGraph {
        <<abstract>>
        +asm_patterns: List[AsmPattern]
        +simplify_ir()
    }
    
    class Arch {
        <<abstract>>
        +home_space_size: int
        +base_return_regs: List
        +arg_name()
        +function_abi()
        +function_return()
    }
    
    class ArmArch {
        +arch = ARM
        +stack_pointer_reg = sp
        +frame_pointer_regs = [r7, r11]
        +return_address_reg = lr
        +argument_regs = [r0-r3]
        +normalize_instruction()
        +parse()
        +function_abi()
    }
    
    ArchAsmParsing <|-- ArchAsm
    ArchAsm <|-- ArchFlowGraph
    ArchFlowGraph <|-- Arch
    Arch <|-- ArmArch
```

**Key Registers:**
- `sp` (r13): Stack pointer
- `lr` (r14): Link register (return address)
- `pc` (r15): Program counter
- `r7`/`r11`: Frame pointers (Thumb/ARM respectively)
- `r0-r3`: Argument registers
- `r12`: Temporary register

Sources: [m2c/arch_arm.py:974-1006](), [m2c/translate.py:79-123](), [m2c/flow_graph.py:39-43]()

---

## Instruction Parsing and Normalization

ARM instructions can have multiple suffixes that modify their behavior. The parsing system must correctly identify and separate these components.

### Suffix Parsing System

```mermaid
graph TD
    Input["Raw Mnemonic<br/>(e.g. 'addseq')"]
    ParseSuffix["parse_suffix()"]
    
    Base["Base Mnemonic<br/>('add')"]
    CC["Condition Code<br/>(Cc.EQ)"]
    SetFlags["Flag Setting<br/>('s')"]
    Direction["LDM/STM Direction<br/>('ia', 'ib', etc.)"]
    
    Input --> ParseSuffix
    ParseSuffix --> Base
    ParseSuffix --> CC
    ParseSuffix --> SetFlags
    ParseSuffix --> Direction
    
    NormalizeInstr["normalize_instruction()"]
    NormalizeReal["normalize_instruction_real()"]
    
    Base --> NormalizeInstr
    CC --> NormalizeInstr
    SetFlags --> NormalizeInstr
    Direction --> NormalizeInstr
    
    NormalizeInstr --> NormalizeReal
    
    ThumbCheck{"Is Thumb &<br/>needs 's'?"}
    NormalizeInstr --> ThumbCheck
    ThumbCheck -->|Yes| AddS["Append 's' suffix"]
    ThumbCheck -->|No| NormalizeReal
    AddS --> NormalizeReal
```

**Condition Codes (`Cc` enum):**
| Code | Meaning | Register |
|------|---------|----------|
| `eq` | Equal | `z` |
| `ne` | Not equal | `!z` |
| `cs`/`hs` | Carry set | `c` |
| `cc`/`lo` | Carry clear | `!c` |
| `mi` | Negative | `n` |
| `pl` | Positive | `!n` |
| `vs` | Overflow | `v` |
| `vc` | No overflow | `!v` |
| `hi` | Unsigned higher | `hi` |
| `ls` | Unsigned lower/same | `!hi` |
| `ge` | Signed greater/equal | `ge` |
| `lt` | Signed less than | `!ge` |
| `gt` | Signed greater than | `gt` |
| `le` | Signed less/equal | `!gt` |

Sources: [m2c/arch_arm.py:280-325](), [m2c/arch_arm.py:347-428]()

### Instruction Normalization

The normalization process converts various instruction forms into canonical representations:

```mermaid
graph LR
    subgraph "Input Forms"
        LSL["lsl rd, rs, #n"]
        ADD0["add rd, rs, #0"]
        CPY["cpy rd, rs"]
        NEG["neg rd, rs"]
        STM["stm sp!, {regs}"]
        LDM["ldm sp!, {regs}"]
    end
    
    subgraph "Normalized Forms"
        MOV1["mov rd, rs lsl #n"]
        MOV2["mov rd, rs"]
        MOV3["mov rd, rs"]
        RSB["rsb rd, rs, #0"]
        PUSH["push {regs}"]
        POP["pop {regs}"]
    end
    
    LSL --> MOV1
    ADD0 --> MOV2
    CPY --> MOV3
    NEG --> RSB
    STM --> PUSH
    LDM --> POP
```

**Normalization Examples:**
- `lsl rd, rs, #0` → `mov rd, rs` (no-op shift)
- `add rd, rs, #0` → `mov rd, rs` (zero addition)
- `cpy rd, rs` → `mov rd, rs` (legacy syntax)
- `neg rd, rs` → `rsb rd, rs, #0` (negate via reverse subtract)
- `stmdb sp!, {regs}` → `push {regs}` (stack push)
- `ldmia sp!, {regs}` → `pop {regs}` (stack pop)

Sources: [m2c/arch_arm.py:1057-1120]()

---

## Conditional Execution

ARM's conditional execution allows most instructions to be executed only when certain condition flags are set. The decompiler converts conditionally-executed instruction sequences into structured control flow.

### Conditional Instruction Pattern

```mermaid
sequenceDiagram
    participant Input as ARM Assembly
    participant Pattern as ConditionalInstrPattern
    participant Output as Structured Output
    
    Input->>Pattern: addeq r0, r1, r2
    Input->>Pattern: subeq r0, r0, #1
    Input->>Pattern: moveq r3, #5
    
    Note over Pattern: Collect consecutive<br/>conditional instructions
    
    Pattern->>Pattern: Check dependencies<br/>(can move before/after)
    
    Pattern->>Output: bne .label1
    Pattern->>Output: add r0, r1, r2
    Pattern->>Output: sub r0, r0, #1
    Pattern->>Output: mov r3, #5
    Pattern->>Output: .label1:
    
    Note over Output: Inverted branch +<br/>unconditional instructions
```

**Pattern Matching Logic:**

The `ConditionalInstrPattern` collects sequences of instructions with the same condition code and converts them into branches with unconditional instructions:

| Input Pattern | Output Pattern |
|---------------|----------------|
| `addeq r0, r1, r2`<br/>`moveq r3, #5` | `bne .skip`<br/>`add r0, r1, r2`<br/>`mov r3, #5`<br/>`.skip:` |
| `addeq r0, r1, r2`<br/>`subne r0, r0, #1` | `bne .else`<br/>`add r0, r1, r2`<br/>`b .end`<br/>`.else:`<br/>`sub r0, r0, #1`<br/>`.end:` |

The pattern also handles instruction reordering when dependencies allow, moving non-conditional instructions before or after the conditional block.

Sources: [m2c/arch_arm.py:560-673]()

---

## Barrel Shifter Operations

ARM's barrel shifter allows the second operand of many instructions to be shifted or rotated as part of the instruction execution. The decompiler normalizes these into separate shift instructions.

### Barrel Shifter Operations

```mermaid
graph TD
    Input["Instruction with<br/>Barrel Shifter<br/>(e.g., 'add r0, r1, r2, lsl #3')"]
    
    Pattern["ShiftedRegPattern"]
    
    CheckLiteral{"Literal operand<br/>with carry?"}
    CheckBinOp{"Shifted register<br/>operand?"}
    
    SetFlags{"Sets flags<br/>via shifter?"}
    
    Input --> Pattern
    Pattern --> CheckLiteral
    Pattern --> CheckBinOp
    
    CheckLiteral -->|Yes| LitCarry["Extract carry bit<br/>from rotation"]
    CheckBinOp -->|Yes| ExtractShift["Extract shift<br/>operation"]
    
    LitCarry --> SetFlags
    ExtractShift --> SetFlags
    
    SetFlags -->|Yes| EmitSetCarry["Emit setcarry.fictive"]
    SetFlags -->|No| EmitNormal["Normal replacement"]
    
    EmitSetCarry --> Output["Temp register + shift<br/>Original instruction<br/>setcarry.fictive"]
    EmitNormal --> Output
```

**Supported Operations:**
- `lsl` - Logical shift left
- `lsr` - Logical shift right
- `asr` - Arithmetic shift right
- `ror` - Rotate right
- `rrx` - Rotate right with extend (through carry)

**Example Transformations:**

```
Input:  add r0, r1, r2, lsl #3
Output: mov temp, r2, lsl #3
        add r0, r1, temp

Input:  ands r0, r1, r2, lsr #8
Output: lsr temp, r2, #8
        ands r0, r1, temp
        setcarry.fictive temp
```

**Literal Carry Computation:**

For immediate operands, the barrel shifter can set the carry flag based on how the constant was generated. The pattern detects when a literal value requires a specific carry bit:

```python
# value >= 0x100 and can be produced by shifting an 8-bit value
if value >= 0x100 and value < (value & -value) * 0x100:
    carry = value >> 31
```

Sources: [m2c/arch_arm.py:795-866](), [m2c/asm_instruction.py:13]()

---

## ARM-Specific Patterns

The ARM backend includes several patterns to recognize and simplify common code sequences.

### Pattern Overview

```mermaid
graph TB
    subgraph "Jump Table Patterns"
        AddPcPc["AddPcPcPattern<br/>add pc, pc, reg, lsl #2"]
        ShortJump["ShortJumpTablePattern<br/>Thumb switch tables"]
    end
    
    subgraph "Control Flow Patterns"
        Conditional["ConditionalInstrPattern<br/>Conditional execution"]
        PopRet["PopAndReturnPattern<br/>pop + add sp + bx"]
        TailCall["TailCallPattern<br/>bx reg → bl + return"]
        BlBranch["BlBranchPattern<br/>bl to local label"]
    end
    
    subgraph "Address Mode Patterns"
        NegReg["NegatedRegAddrModePattern<br/>-reg in address"]
        ShiftedReg["ShiftedRegPattern<br/>Barrel shifter"]
        AddrWrite["AddrModeWritebackPattern<br/>Writeback addressing"]
        RegReg["RegRegAddrModePattern<br/>reg+reg addressing"]
    end
    
    subgraph "Function Call Patterns"
        Magic["MagicFuncPattern<br/>Soft float emulation"]
    end
    
    Simplify["simplify_patterns()"]
    
    AddPcPc --> Simplify
    ShortJump --> Simplify
    Conditional --> Simplify
    PopRet --> Simplify
    TailCall --> Simplify
    BlBranch --> Simplify
    NegReg --> Simplify
    ShiftedReg --> Simplify
    AddrWrite --> Simplify
    RegReg --> Simplify
    Magic --> Simplify
    
    Simplify --> Output["Simplified ASM"]
```

### Switch Jump Table Pattern (`AddPcPcPattern`)

Detects ARM switch statements that use PC-relative addressing:

```
Input:
  add pc, pc, r1, lsl #2
  b .case_0          ; fallthrough if condition false
  b .case_1
  b .case_2
  ...

Output:
  tablejmp.fictive r1, .case_1, .case_2, ...
```

The pattern collects all consecutive branch targets following the `add pc, pc` instruction and converts them into a single fictive table jump instruction.

Sources: [m2c/arch_arm.py:448-493]()

### Thumb Switch Jump Table Pattern (`ShortJumpTablePattern`)

MWCC for Thumb generates switch tables using sign-extended halfword offsets:

```
Input:
  adds r1, r1, r1       ; r1 *= 2
  add r1, r1, pc        ; Add PC base
  ldrh r1, [r1, #6]     ; Load offset from table
  movs r1, r1, lsl #16  ; Sign extend
  movs r1, r1, asr #16
  add pc, pc, r1        ; Jump

Output:
  tablejmp.fictive r1, .target1, .target2, ...
```

Sources: [m2c/arch_arm.py:496-529]()

### Magic Function Pattern

ARM can use software floating-point emulation through library functions. The pattern recognizes these and converts them to fictive instructions:

```
Input:  bl __aeabi_fadd
Output: add.s.fictive r0, r0, r1

Input:  bl _call_via_r3
Output: blx r3
```

**Magic Function Table:**

| Function | Replacement | Args |
|----------|-------------|------|
| `__divsi3`, `_idiv` | `sdiv` | r0, r0, r1 |
| `__udivsi3`, `_uidiv` | `udiv` | r0, r0, r1 |
| `__modsi3` | `smod.fictive` | r0, r0, r1 |
| `__umodsi3` | `umod.fictive` | r0, r0, r1 |
| `_fadd` | `add.s.fictive` | r0, r0, r1 |
| `_fsub` | `sub.s.fictive` | r0, r0, r1 |
| `_fmul` | `mul.s.fictive` | r0, r0, r1 |
| `_fdiv` | `div.s.fictive` | r0, r0, r1 |
| `_dadd` | `add.d.fictive` | r0, r0, r2 |
| `_dsub` | `sub.d.fictive` | r0, r0, r2 |

Sources: [m2c/arch_arm.py:213-265](), [m2c/arch_arm.py:948-971]()

---

## Address Modes and Memory Access

ARM supports various address modes with optional writeback and register-based offsets. The decompiler normalizes these into simpler forms.

### Address Mode Normalization Pipeline

```mermaid
graph TD
    Input["Complex Address Mode"]
    
    NegReg["NegatedRegAddrModePattern<br/>-reg → neg + simple address"]
    ShiftReg["ShiftedRegAddrModePattern<br/>shifted reg → shift + simple address"]
    Writeback["AddrModeWritebackPattern<br/>writeback → separate add"]
    RegReg["RegRegAddrModePattern<br/>reg+reg → add + [reg]"]
    
    Input --> NegReg
    NegReg --> ShiftReg
    ShiftReg --> Writeback
    Writeback --> RegReg
    
    RegReg --> Simple["Simple Address Mode<br/>[base + literal]"]
```

**Pattern Examples:**

| Input | Output |
|-------|--------|
| `ldr r0, [r1, -r2]` | `rsb temp, r2, #0`<br/>`ldr r0, [r1, temp]` |
| `ldr r0, [r1, r2, lsl #2]` | `mov temp, r2, lsl #2`<br/>`ldr r0, [r1, temp]` |
| `ldr r0, [r1, #4]!` | `add r1, r1, #4`<br/>`ldr r0, [r1]` |
| `ldr r0, [r1], #4` | `ldr r0, [r1]`<br/>`add r1, r1, #4` |
| `ldr r0, [r1, r2]` | `add temp, r1, r2`<br/>`ldr r0, [temp]` |

Sources: [m2c/arch_arm.py:676-792]()

---

## ABI and Calling Conventions

The ARM backend implements the standard ARM ABI (AAPCS) for function calls and returns.

### ARM Calling Convention

```mermaid
graph LR
    subgraph "Function Arguments"
        Arg1["r0: arg1"]
        Arg2["r1: arg2"]
        Arg3["r2: arg3"]
        Arg4["r3: arg4"]
        ArgStack["Stack: arg5+"]
    end
    
    subgraph "Return Values"
        Ret1["r0: int/ptr return"]
        Ret2["r0+r1: 64-bit return"]
        RetF["r0: float return*"]
    end
    
    subgraph "Preserved Registers"
        R4["r4-r11: callee-saved"]
        SP["sp: stack pointer"]
        LR["lr: return address"]
    end
    
    subgraph "Scratch Registers"
        R0_3["r0-r3: arguments"]
        R12["r12: intra-call scratch"]
        Flags["n, z, c, v: flags"]
    end
```

**Register Allocation:**

```python
# ArmArch class definition
argument_regs = [Register(r) for r in ["r0", "r1", "r2", "r3"]]
all_return_regs = [Register("r0"), Register("r1")]
base_return_regs = [(Register("r0"), False)]  # Non-float return

saved_regs = [
    Register(r) for r in ["r4", "r5", "r6", "r7", 
                          "r8", "r9", "r10", "r11", "lr"]
]

temp_regs = argument_regs + [Register("r12")] + flag_regs
```

**ABI Implementation:**

The `function_abi()` method computes argument and return value locations based on the function signature:

1. First 4 arguments go in r0-r3
2. Remaining arguments on stack (aligned to 4 bytes)
3. Return values in r0 (or r0+r1 for 64-bit)
4. Callee must preserve r4-r11, sp, lr

Sources: [m2c/arch_arm.py:974-1006](), [m2c/arch_arm.py:1536-1629]()

---

## Instruction Translation

ARM instructions are translated into the IR (Intermediate Representation) through architecture-specific evaluation functions.

### Translation Pipeline

```mermaid
graph TD
    AsmInstr["ARM Assembly<br/>Instruction"]
    
    Parse["parse()<br/>Create Instruction object"]
    
    Normalize["normalize_instruction()<br/>Handle suffixes & aliases"]
    
    Evaluate["eval_fn()<br/>Architecture-specific"]
    
    subgraph "Evaluation Handlers"
        HandleAdd["handle_add_arm()<br/>Addition with flags"]
        HandleSub["handle_sub_arm()<br/>Subtraction"]
        HandleMov["handle_arm_mov()<br/>Move/shift"]
        HandleLoad["handle_load()<br/>Memory load"]
        HandleStore["make_store()<br/>Memory store"]
        HandleCmp["eval_arm_cmp()<br/>Comparison"]
    end
    
    IR["IR Expression Tree"]
    
    AsmInstr --> Parse
    Parse --> Normalize
    Normalize --> Evaluate
    
    Evaluate --> HandleAdd
    Evaluate --> HandleSub
    Evaluate --> HandleMov
    Evaluate --> HandleLoad
    Evaluate --> HandleStore
    Evaluate --> HandleCmp
    
    HandleAdd --> IR
    HandleSub --> IR
    HandleMov --> IR
    HandleLoad --> IR
    HandleStore --> IR
    HandleCmp --> IR
```

**Key Translation Functions:**

| Instruction Family | Handler | Description |
|-------------------|---------|-------------|
| `add`, `adc` | `handle_add_arm()` | Addition with carry handling |
| `sub`, `sbc`, `rsb` | `handle_sub_arm()` | Subtraction variants |
| `mov`, `mvn` | `handle_arm_mov()` | Move/bitwise NOT |
| `ldr*`, `ldm` | `handle_load()` | Load operations |
| `str*`, `stm` | `make_store()` | Store operations |
| `cmp`, `cmn`, `tst`, `teq` | `eval_arm_cmp()` | Comparisons/tests |
| `mul`, `mla`, `mls` | `fold_mul_chains()` | Multiplication |
| `and`, `orr`, `eor`, `bic` | `handle_bitwise()` | Bitwise operations |

**Conditional Flag Handling:**

ARM's flag-setting instructions require special handling to maintain the relationship between the operation and subsequent conditional branches:

```python
def set_arm_flags_from_add(
    result: Expression,
    left: Expression, 
    right: Expression,
    state: NodeState
) -> None:
    # Set flags based on add result
    state.regs[Register("n")] = result  # Negative flag
    state.regs[Register("z")] = result  # Zero flag
    state.regs[Register("c")] = CarryBit.from_add(left, right)
    # ... overflow flag computation
```

Sources: [m2c/arch_arm.py:1123-1555](), [m2c/evaluate.py:333-385]()

---

## Thumb Mode Support

The ARM backend supports both ARM and Thumb instruction sets, with automatic detection and handling of differences.

### Thumb-Specific Handling

**Key Differences:**
- Limited register access (r0-r7 for most Thumb-1 instructions)
- Implicit flag setting for many operations
- Different encoding for branches and loads
- `.syntax unified` directive for UAL syntax

**Normalization Logic:**

```python
def normalize_instruction(cls, instr: AsmInstruction, asm_state: AsmState) -> AsmInstruction:
    # Remove Thumb width specifiers (.n/.w)
    if instr.mnemonic.endswith(".n") or instr.mnemonic.endswith(".w"):
        instr = replace(instr, mnemonic=instr.mnemonic[:-2])
    
    if asm_state.is_thumb and not asm_state.is_unified:
        # Pre-UAL Thumb: implicit 's' suffix for flag-setting
        if instr.mnemonic in THUMB1_FLAG_SETTING and \
           all(arg not in HI_REGS for arg in instr.args):
            instr = replace(instr, mnemonic=instr.mnemonic + "s")
    
    return cls.normalize_instruction_real(instr)
```

**Thumb-1 Flag-Setting Instructions:**

Thumb-1 implicitly sets flags for these operations when using low registers:
- `adc`, `add`, `and`, `asr`, `bic`, `eor`
- `lsl`, `lsr`, `mov`, `mul`, `mvn`, `neg`
- `orr`, `ror`, `sbc`, `sub`

Sources: [m2c/arch_arm.py:1038-1055](), [m2c/arch_arm.py:193-210]()

---

## Integration with Core Systems

The ARM backend integrates with m2c's core decompilation systems through well-defined interfaces.

### System Integration Points

```mermaid
graph TB
    subgraph "ARM Backend"
        ArmArch["ArmArch"]
        ArmPatterns["ARM Patterns"]
        ArmEval["ARM Evaluators"]
    end
    
    subgraph "Core Systems"
        FlowGraph["FlowGraph<br/>(flow_graph.py)"]
        TypeSystem["Type System<br/>(types.py)"]
        Translate["Translation<br/>(translate.py)"]
        CodeGen["Code Generation<br/>(if_statements.py)"]
    end
    
    subgraph "Input"
        AsmFile["Assembly File<br/>(asm_file.py)"]
    end
    
    subgraph "Output"
        CCode["C Source Code"]
    end
    
    AsmFile --> ArmArch
    ArmArch --> ArmPatterns
    ArmPatterns --> FlowGraph
    FlowGraph --> ArmEval
    ArmEval --> Translate
    Translate --> TypeSystem
    TypeSystem --> CodeGen
    CodeGen --> CCode
```

**Integration Methods:**

| System | ARM Implementation | Purpose |
|--------|-------------------|---------|
| Flow Graph | `asm_patterns` list | Pattern matching before CFG build |
| Type System | `function_abi()` | ABI-based type inference |
| Translation | `parse()` + eval functions | Instruction evaluation |
| Code Generation | Standard IR | Uses shared code gen |

**Key Integration Points:**

1. **Assembly Parsing** - `parse()` creates `Instruction` objects with ARM-specific inputs/outputs
2. **Pattern Matching** - `asm_patterns` list processed by `simplify_patterns()`
3. **Control Flow** - Conditional execution converted to branches before CFG construction
4. **Type Inference** - ABI determines argument/return types via `function_abi()`
5. **Expression Building** - Evaluation functions create IR `Expression` trees

Sources: [m2c/arch_arm.py:1-105](), [m2c/flow_graph.py:39-43](), [m2c/translate.py:79-123]()

---

# Page: PowerPC Backend

# PowerPC Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/add_test.py](tests/add_test.py)
- [tests/elf_file.py](tests/elf_file.py)
- [tests/end_to_end/andor_mixed/mwcc-o4p-out.c](tests/end_to_end/andor_mixed/mwcc-o4p-out.c)
- [tests/end_to_end/rlwimi/mwcc-o4p-flags.txt](tests/end_to_end/rlwimi/mwcc-o4p-flags.txt)
- [tests/end_to_end/rlwimi/mwcc-o4p.s](tests/end_to_end/rlwimi/mwcc-o4p.s)
- [tests/end_to_end/rlwimi/orig.c](tests/end_to_end/rlwimi/orig.c)

</details>



This page documents the PowerPC architecture backend for m2c, covering PowerPC instruction parsing, pattern matching, type conversion handling, and MWCC compiler support. For general information about multi-architecture support, see [Architecture Support](#4). For details on instruction translation to IR, see [Decompilation Pipeline](#3.1).

## Purpose and Scope

The PowerPC backend enables m2c to decompile PowerPC assembly code, particularly targeting the GameCube/Wii platform using the MWCC (Metrowerks CodeWarrior) compiler. It handles PowerPC-specific instruction semantics, calling conventions, register management, and compiler-specific code patterns.

## Architecture Overview

The PowerPC backend is implemented in the `PpcArch` class, which extends the `Arch` base class to provide PowerPC-specific functionality.

```mermaid
graph TD
    Arch["Arch<br/>(translate.py)"]
    ArchFlowGraph["ArchFlowGraph<br/>(flow_graph.py)"]
    ArchAsm["ArchAsm<br/>(instruction.py)"]
    PpcArch["PpcArch<br/>(arch_ppc.py)"]
    
    ArchAsm --> ArchFlowGraph
    ArchFlowGraph --> Arch
    Arch --> PpcArch
    
    PpcArch --> AsmPatterns["Assembly Patterns<br/>FcmpoCrorPattern<br/>TailCallPattern<br/>SaveRestoreRegsFnPattern<br/>etc."]
    PpcArch --> IrPatterns["IR Patterns<br/>FloatishToSintIrPattern<br/>SintToDoubleIrPattern<br/>etc."]
    PpcArch --> InstrHandlers["Instruction Handlers<br/>handle_load, handle_store<br/>handle_addi, handle_or<br/>etc."]
```

Sources: [m2c/arch_ppc.py:421-1087]()

### Register Model

The PowerPC backend defines three categories of registers:

| Category | Registers | Purpose |
|----------|-----------|---------|
| **Argument Registers** | `r3`-`r10`, `f1`-`f13` | Function parameters |
| **Temporary Registers** | `r0`, `r11`, `r12`, `f0`, `cr0_*`, `ctr` | Scratch registers |
| **Saved Registers** | `r14`-`r31`, `f14`-`f31`, `lr`, `r2`, `r13` | Callee-saved |

Special-purpose registers:
- **`r1`**: Stack pointer (`stack_pointer_reg`)
- **`r2`, `r13`**: Small data area pointers (similar to MIPS `$gp`)
- **`lr`**: Link register for return addresses (`return_address_reg`)
- **`r30`**: Frame pointer (`frame_pointer_regs`)
- **`cr0_lt`, `cr0_gt`, `cr0_eq`, `cr0_so`**: Condition register bits

Sources: [m2c/arch_ppc.py:429-520]()

### Calling Convention

The PowerPC backend implements the EABI (Embedded Application Binary Interface) calling convention:

```mermaid
graph LR
    subgraph "Function Call"
        Args["Arguments<br/>r3-r10 (int)<br/>f1-f13 (float)"]
        Stack["Stack Args<br/>offset >= 8"]
        Return["Return Values<br/>r3, r4 (int)<br/>f1 (float)"]
    end
    
    subgraph "Stack Frame"
        Header["Header (8 bytes)<br/>Back chain + LR save"]
        LocalVars["Local Variables"]
        CalleeRegs["Callee-Saved Regs"]
        OutgoingArgs["Outgoing Args"]
    end
    
    Args --> Return
    Stack --> Header
    Header --> LocalVars
    LocalVars --> CalleeRegs
    CalleeRegs --> OutgoingArgs
```

The stack frame header is 8 bytes and stores:
- **Offset 0**: Back chain pointer to previous frame
- **Offset 4**: Link register (LR) save location

Sources: [m2c/arch_ppc.py:427-428](), [m2c/arch_ppc.py:524-685]()

## Instruction Parsing and Normalization

The PowerPC backend parses and normalizes instructions through the `parse` and `normalize_instruction` methods.

### Instruction Format

PowerPC instructions follow the pattern: `mnemonic[.suffix] dest, src1, src2`

Common suffixes:
- **`.` (dot)**: Update condition register (e.g., `add.`)
- **`o`**: Set overflow bit (e.g., `addo`)
- **Record condition**: Both (e.g., `addo.`)

### Normalization Process

The normalization process handles special cases and converts pseudo-instructions:

```mermaid
graph TD
    Input["Raw AsmInstruction"]
    
    Input --> CheckLengthTwo{"Length-2?<br/>e.g., li, mr"}
    CheckLengthTwo -->|Yes| ExpandLengthTwo["Expand to 3-operand<br/>e.g., li r3, 5 → addi r3, r0, 5"]
    CheckLengthTwo -->|No| CheckLoadStore
    
    ExpandLengthTwo --> CheckLoadStore{"Load/Store with<br/>offset(base)?"}
    CheckLoadStore -->|Yes| NormalizeAddrMode["Normalize to<br/>AsmAddressMode"]
    CheckLoadStore -->|No| CheckRotate
    
    NormalizeAddrMode --> CheckRotate{"Rotate/Shift<br/>instruction?"}
    CheckRotate -->|Yes| NormalizeRotate["Normalize rlwinm, rlwnm"]
    CheckRotate -->|No| Output
    
    NormalizeRotate --> Output["Normalized Instruction"]
```

Examples of normalization:

| Original | Normalized |
|----------|------------|
| `li r3, 5` | `addi r3, r0, 5` |
| `mr r4, r5` | `or r4, r5, r5` |
| `lwz r3, 0x10(r1)` | `lwz r3, AsmAddressMode(r1, 0x10)` |

Sources: [m2c/arch_ppc.py:1040-1087]()

## Assembly Pattern Matching

The PowerPC backend uses pattern matching to recognize and simplify complex instruction sequences. Patterns are defined as subclasses of `AsmPattern` or `SimpleAsmPattern`.

### Floating-Point Comparison Pattern

The `FcmpoCrorPattern` recognizes floating-point comparisons with conditional OR:

```mermaid
graph LR
    Pattern["fcmpo cr0, x, y<br/>cror 2, N, 2"]
    
    Pattern -->|N=0| LTE["fcmpo.lte.fictive<br/>(x <= y)"]
    Pattern -->|N=1| GTE["fcmpo.gte.fictive<br/>(x >= y)"]
```

This pattern handles `<=` and `>=` comparisons which use `cror` to OR the equality bit with either less-than or greater-than.

Sources: [m2c/arch_ppc.py:98-122]()

### Condition Register Extraction Pattern

The `MfcrPattern` extracts comparison results as integers:

```
mfcr rx
rlwinm rx, rx, N, 31, 31
→
move.fictive rx, cr0_[lt|gt|eq|so]
```

This pattern converts bit extraction from the condition register into a simple register move.

Sources: [m2c/arch_ppc.py:124-145]()

### Tail Call Optimization Pattern

The `TailCallPattern` recognizes tail-call optimization where a function ends with a branch instead of a call-and-return:

```mermaid
graph TD
    Original["Last instruction:<br/>b function_name"]
    Replacement["bl function_name<br/>blr"]
    
    Original -->|"At end of function"| Replacement
```

Sources: [m2c/arch_ppc.py:147-171]()

### MWCC Register Save/Restore Pattern

The `SaveRestoreRegsFnPattern` expands calls to MWCC's built-in save/restore functions into explicit register operations:

```
bl _savegpr_28    →    stw r28, -16(r1)
                       stw r29, -12(r1)
                       stw r30,  -8(r1)
                       stw r31,  -4(r1)
```

These functions save registers `r28`-`r31` (or `f28`-`f31` for `_savefpr_*`) to the stack. The pattern matches these function calls and expands them into the equivalent store/load instructions.

Sources: [m2c/arch_ppc.py:173-225]()

### Boolean Cast Pattern

The `BoolCastPattern` recognizes the pattern for casting to boolean (1-bit type in MWCC):

```
neg ra, rx        →    boolcast.fictive r0, rx
addic r0, ra, -1
subfe r0, r0, ra
```

This implements the `!!x` or boolean cast operation.

Sources: [m2c/arch_ppc.py:227-244]()

### Struct Copy Pattern

The `StructCopyPattern` recognizes efficient struct copying using pairs of load/store instructions:

```
lwz ra, offset(src)       →    structcopy.fictive dest, src, size
lwz rb, offset+4(src)
stw ra, offset(dest)
stw rb, offset+4(dest)
[repeated for full struct]
```

The pattern dynamically matches variable-length struct copies by continuing to match additional load/store pairs until the pattern ends.

Sources: [m2c/arch_ppc.py:273-348]()

## IR Pattern Matching

IR patterns match sequences of instructions based on data dependencies rather than instruction order. These patterns can match even when instructions are interleaved by the compiler.

### Type Conversion Patterns

PowerPC uses complex instruction sequences for type conversions between integers and floating-point values. The IR patterns recognize and simplify these:

```mermaid
graph TD
    subgraph "Float to Signed Int"
        A1["fctiwz temp, float_val"]
        A2["stfd temp, N-4(r1)"]
        A3["lwz int_result, N(r1)"]
        A1 --> A2 --> A3
        A3 -.->|"Simplified to"| A4["fctiwz.fictive int_result, float_val"]
    end
    
    subgraph "Signed Int to Double"
        B1["lis ra, 0x4330"]
        B2["stw ra, N(r1)"]
        B3["xoris rb, int_val, 0x8000"]
        B4["stw rb, N+4(r1)"]
        B5["lfd temp1, N(r1)"]
        B6["lfd temp2, K(const_reg)"]
        B7["fsub double_result, temp1, temp2"]
        B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
        B7 -.->|"Simplified to"| B8["cvt.d.i.fictive double_result, int_val, K(const_reg)"]
    end
```

The conversion patterns recognize:

| Pattern | Purpose | Replacement |
|---------|---------|-------------|
| `FloatishToSintIrPattern` | Float/double → signed int | `fctiwz.fictive` |
| `SintToDoubleIrPattern` | Signed int → double | `cvt.d.i.fictive` |
| `UintToDoubleIrPattern` | Unsigned int → double | `cvt.d.u.fictive` |
| `SintToFloatIrPattern` | Signed int → float | `cvt.s.i.fictive` |
| `UintToFloatIrPattern` | Unsigned int → float | `cvt.s.u.fictive` |

Sources: [m2c/arch_ppc.py:350-419]()

### Magic Constants

Integer-to-float conversions use magic constants stored in the small data area (referenced by `r2` or `r13`). The patterns include a `CheckConstantMixin` that validates these constants:

```python
def check(self, m: IrMatch) -> bool:
    return m.symbolic_registers["k"] in (Register("r2"), Register("r13"))
```

Sources: [m2c/arch_ppc.py:362-366]()

## MWCC Compiler Support

The PowerPC backend provides special support for the Metrowerks CodeWarrior (MWCC) compiler, which is commonly used for GameCube and Wii development.

### C++ Name Demangling

MWCC uses a proprietary C++ name mangling scheme. The backend integrates with a demangler:

```mermaid
graph LR
    MangledName["Mangled Name<br/>__ct__3FooFv"]
    Demangler["demangle_codewarrior_parse"]
    CxxSymbol["CxxSymbol<br/>class: Foo<br/>method: constructor"]
    DemangledName["Foo::Foo()"]
    
    MangledName --> Demangler --> CxxSymbol --> DemangledName
```

The demangling is performed during symbol resolution to provide readable function names in the decompiled output.

Sources: [m2c/translate.py:27](), [m2c/arch_ppc.py:986-1015]()

### MWCC-Specific Patterns

MWCC generates specific instruction patterns that the backend recognizes:

1. **Built-in Save/Restore Functions**: `_savegpr_N`, `_restgpr_N`, `_savefpr_N`, `_restfpr_N`
2. **Struct Copy Optimization**: Consecutive load/store pairs for struct copying
3. **Boolean Cast**: Three-instruction sequence for `!!x`
4. **Bitfield Operations**: `rlwimi` instruction for bitfield manipulation

### Bitfield Operations

MWCC uses the `rlwimi` (Rotate Left Word Immediate then Mask Insert) instruction for bitfield assignments:

```c
struct foo {
    int a: 1;
    unsigned int b: 1;
    int c: 5;
};
x.a = value;  // Compiled to: rlwimi dest, src, shift, mask_begin, mask_end
```

The backend translates `rlwimi` into equivalent C bitfield operations by tracking bit positions and masks.

Sources: [tests/end_to_end/rlwimi/orig.c:1-22](), [tests/end_to_end/rlwimi/mwcc-o4p.s:1-44]()

## Instruction Translation

The PowerPC backend provides handlers for translating instructions into IR expressions.

### Key Instruction Handlers

The instruction map (`INSTR_MAP`) defines how each instruction is translated:

```mermaid
graph TD
    Input["PowerPC Instruction"]
    
    Input --> LoadStore{"Load/Store?"}
    Input --> Arithmetic{"Arithmetic?"}
    Input --> Logical{"Logical?"}
    Input --> FloatingPoint{"Floating Point?"}
    Input --> Branch{"Branch/Control?"}
    
    LoadStore --> HandleLoad["handle_load<br/>handle_store<br/>handle_loadx<br/>handle_storex"]
    
    Arithmetic --> HandleArith["handle_addi<br/>handle_addis<br/>handle_add<br/>handle_sub"]
    
    Logical --> HandleLogical["handle_or<br/>handle_rlwimi<br/>handle_rlwinm<br/>handle_rlwnm"]
    
    FloatingPoint --> HandleFP["handle_add_float<br/>handle_add_double<br/>handle_convert"]
    
    Branch --> HandleBranch["branch_condition<br/>handle_bgez"]
```

Sources: [m2c/arch_ppc.py:687-932]()

### Special Instruction Categories

#### Rotate and Mask Instructions

PowerPC rotate instructions (`rlwimi`, `rlwinm`, `rlwnm`) are powerful bit-manipulation instructions used for:
- Bitfield extraction and insertion
- Bit shifting and masking
- Efficient integer multiplication/division by powers of 2

```
rlwinm ra, rs, shift, mask_begin, mask_end
→ ra = (rs << shift) & mask(mask_begin, mask_end)
```

Sources: [m2c/arch_ppc.py:745-749]()

#### Load/Store with Update

PowerPC supports load/store instructions with base register update:
- `lwzu` - Load word with zero-extend and update
- `stwu` - Store word and update

These are commonly used for stack pointer manipulation and array iteration.

Sources: [m2c/arch_ppc.py:621-625]()

#### Condition Register Operations

PowerPC's condition register (`cr0`) is split into four bits: `lt`, `gt`, `eq`, `so` (summary overflow). Instructions like `fcmpo` set these bits based on comparison results. The backend tracks these as separate registers.

Sources: [m2c/arch_ppc.py:470-475]()

## Link Register Handling

PowerPC uses a link register (`lr`) for function calls instead of storing the return address on the stack. The backend handles this specially:

1. **Function Prologue**: `mflr r0` moves LR to a register, typically followed by `stw r0, 4(r1)` to save it
2. **Function Epilogue**: `lwz r0, 4(r1)` restores LR, followed by `mtlr r0` and `blr` to return
3. **LR Save Area**: Located at offset +4 from the previous stack frame (not the current one)

```mermaid
graph TD
    subgraph "Stack Frame Layout"
        PrevFrame["Previous Frame"]
        BackChain["Back Chain (0x00)"]
        LRSave["LR Save (0x04)"]
        LocalVars["Local Variables"]
        CurrFrame["Current Frame"]
    end
    
    PrevFrame --> BackChain
    BackChain --> LRSave
    LRSave --> LocalVars
    LocalVars --> CurrFrame
    
    Note["LR saved at<br/>frame_size + 4<br/>relative to r1"]
```

Sources: [m2c/translate.py:324-330](), [m2c/arch_ppc.py:621-625]()

## Example Decompilation

Here's how a PowerPC function with MWCC patterns is decompiled:

**Input Assembly** (from test case):
```
lbz r6, 0(r3)
li r5, 1
lbz r0, x@sda21(r2)
rlwimi r0, r6, 7, 0x18, 0x18
stb r0, x@sda21(r2)
```

**Pattern Recognition**:
1. Load from small data area (`x@sda21`)
2. Bitfield insertion using `rlwimi`
3. Store back to small data area

**Decompiled C**:
```c
struct foo {
    int a: 1;
    // ... other fields
};
x.a = ptr[0];  // Bitfield assignment
```

Sources: [tests/end_to_end/rlwimi/orig.c:1-22](), [tests/end_to_end/rlwimi/mwcc-o4p.s:1-44](), [tests/end_to_end/rlwimi/mwcc-o4p-flags.txt:1-2]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [run_tests.py](run_tests.py)

</details>



## Purpose and Scope

This document describes m2c's comprehensive testing infrastructure, which validates the correctness of the decompiler through automated test execution. The testing system includes end-to-end tests comparing decompiled output against expected C code, integration tests with real decompilation projects, and Python unit tests for individual components.

For information about adding new test cases, see [Test Generation](#5.3). For details on CI/CD automation, see [CI/CD Pipeline](#5.4). For test case organization by category, see [End-to-End Tests](#5.2).

---

## Test Orchestration System

The testing infrastructure is orchestrated by [run_tests.py:1-508](), which coordinates test discovery, execution, validation, and reporting across multiple test types.

### Core Data Structures

The system uses two primary data structures to represent test configuration and individual test cases:

**TestOptions Configuration**

[run_tests.py:24-32]() defines `TestOptions`, which controls test execution behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `should_overwrite` | `bool` | Whether to update expected output files |
| `diff_context` | `int` | Lines of context in diff output (default: 3) |
| `filter_re` | `Pattern[str]` | Regex to filter test names |
| `fraction` | `Optional[int]` | Run only every Nth test |
| `parallel` | `Optional[int]` | Number of parallel processes |
| `extra_flags` | `List[str]` | Additional m2c flags to pass |
| `coverage` | `Any` | Coverage tracking object |

**TestCase Structure**

[run_tests.py:35-41]() defines `TestCase`, representing a single test:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Human-readable test identifier |
| `asm_file` | `Path` | Input assembly file path |
| `output_file` | `Path` | Expected output C file path |
| `flags_path` | `Optional[Path]` | Optional per-test flags file |
| `flags` | `List[str]` | Additional command-line flags |

### Test Orchestration Flow

```mermaid
flowchart TD
    Start["run_tests.py main()"]
    
    ParseArgs["Parse Command-Line Arguments<br/>[run_tests.py:368-466]"]
    
    SetupCov["Setup Coverage Tracking<br/>[run_tests.py:469-477]"]
    
    DiscoverE2E["Discover E2E Tests<br/>create_e2e_tests()<br/>[run_tests.py:131-151]"]
    
    DiscoverProject["Discover Project Tests<br/>create_project_tests()<br/>[run_tests.py:207-259]"]
    
    FilterTests["Apply Filters<br/>filter_re, fraction<br/>[run_tests.py:312-316]"]
    
    ExecModel{"Parallel<br/>Execution?"}
    
    ParallelExec["Parallel Execution<br/>multiprocessing.Pool<br/>[run_tests.py:319-325]"]
    
    SerialExec["Serial Execution<br/>Generator<br/>[run_tests.py:327]"]
    
    RunTest["run_test()<br/>[run_tests.py:262-269]"]
    
    Decompile["decompile_and_compare()<br/>[run_tests.py:67-112]"]
    
    Compare["Compare Output<br/>difflib.unified_diff<br/>[run_tests.py:102-111]"]
    
    UnitTests["Run Python Unit Tests<br/>unittest.defaultTestLoader<br/>[run_tests.py:345-357]"]
    
    Report["Report Results<br/>[run_tests.py:329-361]"]
    
    CovReport["Generate Coverage Report<br/>[run_tests.py:496-501]"]
    
    Start --> ParseArgs
    ParseArgs --> SetupCov
    SetupCov --> DiscoverE2E
    DiscoverE2E --> DiscoverProject
    DiscoverProject --> FilterTests
    FilterTests --> ExecModel
    
    ExecModel -->|"parallel > 0"| ParallelExec
    ExecModel -->|"None"| SerialExec
    
    ParallelExec --> RunTest
    SerialExec --> RunTest
    
    RunTest --> Decompile
    Decompile --> Compare
    
    Compare --> Report
    
    Report --> UnitTests
    UnitTests --> CovReport
```

**Test Orchestration Flow Diagram**

Sources: [run_tests.py:1-508]()

### Test Execution Modes

The system supports two execution modes controlled by the `-j/--parallel` flag:

**Serial Execution**: [run_tests.py:327]() uses a generator to execute tests sequentially in the main process. This mode is useful for debugging and produces deterministic output order.

**Parallel Execution**: [run_tests.py:319-325]() uses `multiprocessing.Pool` to execute tests concurrently across multiple processes. The `chunksize=4` parameter optimizes batch processing, and `imap_unordered` allows results to be processed as they complete rather than in submission order.

Sources: [run_tests.py:319-327]()

---

## Test Discovery and Creation

The test orchestration system discovers tests through specialized functions that understand different project structures and assembly file organizations.

### End-to-End Test Discovery

```mermaid
graph TD
    E2EDir["tests/end_to_end/<br/>Directory Structure"]
    
    Glob["Glob Pattern: *.s<br/>[run_tests.py:136]"]
    
    AsmFile["Assembly File<br/>example.s"]
    
    OutputFile["Expected Output<br/>example-out.c<br/>[run_tests.py:137]"]
    
    FlagsFile["Optional Flags<br/>example-flags.txt<br/>[run_tests.py:138]"]
    
    TestCase["TestCase Object<br/>name='e2e:category/example.s'<br/>flags=['--function', 'test']<br/>[run_tests.py:141-148]"]
    
    E2EDir --> Glob
    Glob --> AsmFile
    
    AsmFile --> OutputFile
    AsmFile --> FlagsFile
    
    OutputFile --> TestCase
    FlagsFile --> TestCase
    AsmFile --> TestCase
```

**End-to-End Test Structure Diagram**

The function [run_tests.py:131-151]() `create_e2e_tests()` discovers E2E tests by:

1. Iterating through subdirectories under `tests/end_to_end/`
2. Finding all `.s` assembly files via `glob("*.s")`
3. Deriving the expected output filename as `{stem}-out.c`
4. Checking for optional per-test flags in `{stem}-flags.txt`
5. Creating test names in the format `e2e:{relative_path}`
6. Adding the base flag `--function test` to all E2E tests

The [run_tests.py:51-64]() `get_test_flags()` function handles the flags file format, using `shlex.split()` to parse shell-style arguments and automatically making path-based flags (like `--context` and `--incbin-dir`) relative to the flags file's directory.

Sources: [run_tests.py:131-151](), [run_tests.py:51-64]()

### Project Test Discovery

Project tests integrate m2c with real decompilation projects. The system supports multiple project layouts through specialized discovery functions:

```mermaid
graph TB
    subgraph "Project Type Detection"
        BaseDir["Project Base Directory"]
        
        OoTCheck{"'oot' in path?<br/>[run_tests.py:215]"}
        MMCheck{"'mm' in path?<br/>[run_tests.py:218]"}
        PMCheck{"'papermario' in path?<br/>[run_tests.py:221]"}
        
        BaseDir --> OoTCheck
        OoTCheck -->|No| MMCheck
        MMCheck -->|No| PMCheck
    end
    
    subgraph "Project-Specific Handlers"
        OoTHandler["find_tests_oot()<br/>[run_tests.py:160-175]<br/>Handles .rodata suffixes"]
        
        MMHandler["find_tests_mm()<br/>[run_tests.py:178-189]<br/>Handles .text.s pattern"]
        
        PMHandler["find_tests_splat()<br/>[run_tests.py:192-204]<br/>Handles nonmatchings/ dir"]
        
        BasicHandler["find_tests_basic()<br/>[run_tests.py:154-157]<br/>All .s files"]
        
        OoTCheck -->|Yes| OoTHandler
        MMCheck -->|Yes| MMHandler
        PMCheck -->|Yes| PMHandler
        PMCheck -->|No| BasicHandler
    end
    
    subgraph "Flag Configuration"
        OoTFlags["--target=mips-ido-c<br/>--stack-structs<br/>--unk-underscore<br/>[run_tests.py:217]"]
        
        MMFlags["--target=mips-ido-c<br/>--stack-structs<br/>--unk-underscore<br/>[run_tests.py:220]"]
        
        PMFlags["--target=mips-gcc-c<br/>--stack-structs<br/>--unk-underscore<br/>--pointer-style=left<br/>[run_tests.py:223-228]"]
        
        BasicFlags["--incbin-dir<br/>--stack-structs<br/>--unk-underscore<br/>[run_tests.py:231-236]"]
        
        OoTHandler --> OoTFlags
        MMHandler --> MMFlags
        PMHandler --> PMFlags
        BasicHandler --> BasicFlags
    end
```

**Project Test Discovery System Diagram**

#### Zelda: Ocarina of Time (OoT) Pattern

[run_tests.py:160-175]() `find_tests_oot()` handles the OoT project structure where rodata sections are stored in separate files:

- Searches for all `.s` files recursively in `asm/` directory
- Skips files ending in `.rodata.s` or `.rodata2.s` 
- For each code file, checks for corresponding rodata files in the same directory
- Groups code and rodata files into a single test case list

#### Majora's Mask (MM) Pattern

[run_tests.py:178-189]() `find_tests_mm()` handles the MM project where text and data sections are separated:

- Searches for `.text.s` files in the `asm/` directory tree
- Translates paths from `asm/overlays/` to `data/` or `asm/` to `data/`
- Collects all `.s` files in the corresponding data directory
- Groups text and data files together

#### Paper Mario (Splat) Pattern

[run_tests.py:192-204]() `find_tests_splat()` handles splat-based projects:

- Searches for `.s` files under `asm/nonmatchings/` directory
- Translates paths from `nonmatchings/` to `data/`
- Navigates up one directory level (`parent.parent`) to find data sections
- Collects all data section files

#### Generic (Basic) Pattern

[run_tests.py:154-157]() `find_tests_basic()` provides fallback handling for other project structures, simply finding all `.s` files recursively.

Sources: [run_tests.py:154-204](), [run_tests.py:207-259]()

---

## Test Validation System

The core validation logic compares decompiler output against expected results and reports differences.

### Decompilation and Comparison Process

```mermaid
sequenceDiagram
    participant Orch as "Test Orchestrator"
    participant Validate as "decompile_and_compare()<br/>[run_tests.py:67-112]"
    participant Parse as "m2c.main.parse_flags()"
    participant Decompile as "decompile_and_capture_output()<br/>[run_tests.py:115-128]"
    participant M2C as "m2c.main.run()"
    participant Diff as "difflib.unified_diff"
    
    Orch->>Validate: run_test(TestCase, TestOptions)
    
    Validate->>Validate: Read expected output file<br/>[run_tests.py:77-84]
    
    Note over Validate: Build test flags:<br/>--sanitize-tracebacks --stop-on-error
    
    Validate->>Parse: parse_flags(test_flags)
    Parse-->>Validate: Options object
    
    Validate->>Decompile: decompile_and_capture_output(options)
    
    Decompile->>M2C: contextlib.redirect_stdout()<br/>decompile(options)
    
    alt Decompilation Success
        M2C-->>Decompile: returncode = 0
        Decompile-->>Validate: output text
    else Decompilation Crash
        M2C-->>Decompile: returncode != 0
        Decompile-->>Validate: "CRASHED\n" + traceback
    end
    
    alt Overwrite Mode
        Validate->>Validate: Write output to file<br/>[run_tests.py:96-98]
    end
    
    Validate->>Validate: Compare output<br/>[run_tests.py:100]
    
    alt Output Changed
        Validate->>Diff: unified_diff(original, final)
        Diff-->>Validate: Difference lines
        Validate-->>Orch: (False, diff_output)
    else Output Matches
        Validate-->>Orch: (True, "")
    end
```

**Test Validation Sequence Diagram**

### Output Capture and Path Normalization

[run_tests.py:115-128]() `decompile_and_capture_output()` isolates the decompilation process:

1. Creates an `io.StringIO()` buffer to capture stdout
2. Uses `contextlib.redirect_stdout()` to redirect m2c's output
3. Calls `decompile(options)` from m2c.main
4. Normalizes paths in output by replacing the absolute repository path with `.` [run_tests.py:124]()
5. Returns the captured output or `CRASH_STRING` plus traceback on failure

The path normalization ensures test output is reproducible across different development environments and CI runners.

### Overwrite Mode

When `--overwrite` is specified [run_tests.py:394-398](), the system updates expected output files rather than comparing against them [run_tests.py:96-98](). This mode is essential for:

- Creating initial expected outputs for new tests
- Updating tests after intentional decompiler improvements
- Bulk-updating tests after API changes

The workflow requires manual review of changes before committing updated test files.

Sources: [run_tests.py:67-128]()

---

## Test Result Reporting

The test runner collects and aggregates results across all test types, providing a comprehensive summary.

### Result Aggregation

```mermaid
flowchart LR
    subgraph "Test Execution Results"
        E2EPass["E2E Tests<br/>Passed"]
        E2EFail["E2E Tests<br/>Failed"]
        E2ESkip["E2E Tests<br/>Skipped"]
        
        ProjPass["Project Tests<br/>Passed"]
        ProjFail["Project Tests<br/>Failed"]
        ProjSkip["Project Tests<br/>Skipped"]
        
        UnitPass["Unit Tests<br/>Passed"]
        UnitFail["Unit Tests<br/>Failed/Errors"]
        UnitSkip["Unit Tests<br/>Skipped"]
    end
    
    subgraph "Aggregation Logic"
        PassCount["Total Passed<br/>[run_tests.py:310,335,351]"]
        FailCount["Total Failed<br/>[run_tests.py:310,337,353-354]"]
        SkipCount["Total Skipped<br/>[run_tests.py:316,332,352]"]
    end
    
    subgraph "Output"
        Summary["Test summary:<br/>X passed, Y skipped, Z failed, N total<br/>[run_tests.py:359-361]"]
        
        ExitCode["Exit Code<br/>0 if no failures, 1 otherwise<br/>[run_tests.py:363-365]"]
    end
    
    E2EPass --> PassCount
    ProjPass --> PassCount
    UnitPass --> PassCount
    
    E2EFail --> FailCount
    ProjFail --> FailCount
    UnitFail --> FailCount
    
    E2ESkip --> SkipCount
    ProjSkip --> SkipCount
    UnitSkip --> SkipCount
    
    PassCount --> Summary
    FailCount --> Summary
    SkipCount --> Summary
    
    Summary --> ExitCode
```

**Test Result Aggregation Diagram**

### Test Status Logging

[run_tests.py:329-340]() processes results from each test:

- **PASS** [run_tests.py:333-335](): Test succeeded, increment passed counter
- **FAIL** [run_tests.py:336-338](): Output differs from expected, increment failed counter, log diff
- **SKIP** [run_tests.py:330-332](): Test could not run (e.g., missing output file), increment skipped counter

### Unit Test Integration

[run_tests.py:345-357]() integrates Python's unittest framework:

1. Uses `unittest.defaultTestLoader.discover("tests/unit")` to find unit tests
2. Runs tests with `unittest.TextTestRunner`
3. Captures output to a `StringIO` buffer
4. Aggregates results: `testsRun - failures - errors` counts as passed
5. Logs unit test output only on failure

### Final Summary

[run_tests.py:359-361]() prints a comprehensive summary showing total counts across all test types. The exit code [run_tests.py:363-365]() returns non-zero if any test failed, unless `--overwrite` mode is active (in which case failures are expected).

Sources: [run_tests.py:310-365]()

---

## Command-Line Interface

The test runner provides extensive command-line options for controlling test execution.

### Core Test Control Options

| Option | Type | Purpose | Reference |
|--------|------|---------|-----------|
| `--debug` | flag | Enable debug logging | [run_tests.py:372-373]() |
| `-j, --parallel N` | int | Run N parallel test processes | [run_tests.py:376-382]() |
| `--overwrite` | flag | Update expected output files | [run_tests.py:392-398]() |
| `--filter REGEX` | regex | Run only matching tests | [run_tests.py:401-405]() |
| `-K, --fraction N` | int | Run every Nth test | [run_tests.py:408-413]() |

### Project Integration Options

| Option | Purpose | Reference |
|--------|---------|-----------|
| `--project DIR` | Add decompilation project tests | [run_tests.py:416-426]() |
| `--project-with-context DIR` | Add project tests with ctx.c context file | [run_tests.py:434-444]() |

Projects specified with `--project-with-context` must have a `ctx.c` file in their base directory [run_tests.py:291-297](), which provides type information to the decompiler.

### Coverage Options

| Option | Purpose | Reference |
|--------|---------|-----------|
| `--coverage` | Enable code coverage tracking | [run_tests.py:448-451]() |
| `--coverage-html DIR` | Output HTML coverage report directory | [run_tests.py:454-458]() |
| `--coverage-emit-data` | Write .coverage data file | [run_tests.py:461-464]() |

When coverage is enabled [run_tests.py:469-477](), the system uses the `coverage` library with `include="src/*"` and `branch=True` for comprehensive coverage analysis.

### Extra m2c Flags

Any arguments after `--` are passed directly to m2c [run_tests.py:429-432](), [run_tests.py:482-483](), [run_tests.py:91]():

```bash
./run_tests.py -- --stack-structs --visualize
```

This allows testing specific m2c configurations across all tests.

Sources: [run_tests.py:368-466]()

---

## Code Coverage System

The testing infrastructure integrates with Python's `coverage` library to track which code paths are exercised during testing.

### Coverage Configuration and Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ParseArgs: run_tests.py main()
    
    ParseArgs --> CoverageCheck: Check --coverage flag
    
    CoverageCheck --> InitCoverage: If coverage enabled<br/>[run_tests.py:469-477]
    CoverageCheck --> TestExecution: If coverage disabled
    
    InitCoverage --> CreateCoverage: Coverage(include="src/*"<br/>branch=True)
    CreateCoverage --> StartCoverage: cov.start()
    
    StartCoverage --> TestExecution
    
    TestExecution --> ContextSwitch: For each test<br/>[run_tests.py:266-267]
    
    ContextSwitch --> TestExecution: Continue tests
    
    TestExecution --> StopCoverage: All tests complete<br/>[run_tests.py:497]
    
    StopCoverage --> GenerateReport: cov.html_report()<br/>[run_tests.py:498-500]
    
    GenerateReport --> [*]: Exit
```

**Coverage Tracking Lifecycle Diagram**

### Coverage Instrumentation

The coverage system is initialized before test discovery [run_tests.py:469-477]():

```python
cov = Coverage(include="src/*", data_file=coverage_data_file, branch=True)
cov.start()
```

Key configuration:
- **include="src/*"**: Only track coverage for source files, not tests or dependencies
- **branch=True**: Track branch coverage, not just line coverage
- **data_file**: Optional `.coverage` file for persistent coverage data

### Per-Test Context Tracking

[run_tests.py:266-267]() switches coverage context for each test:

```python
if test_options.coverage:
    test_options.coverage.switch_context(test_case.name)
```

This enables the HTML report to show which specific tests exercise each code path [run_tests.py:498-500]():

```python
cov.html_report(
    directory=args.coverage_html, show_contexts=True, skip_empty=True
)
```

The `show_contexts=True` parameter generates detailed HTML showing test-level coverage granularity.

### Deferred Imports for Coverage

[run_tests.py:70-71]() and [run_tests.py:116-117]() defer imports of m2c modules:

```python
# This import is deferred so it can be profiled by the coverage tool
from m2c.main import parse_flags
```

This ensures coverage tracking begins before m2c modules are loaded, capturing module-level code execution.

Sources: [run_tests.py:266-267](), [run_tests.py:469-501](), [run_tests.py:70-71](), [run_tests.py:116-117]()

---

## CI/CD Pipeline

The continuous integration system ensures code quality through automated testing on every push and pull request.

### GitHub Actions Workflow

```mermaid
flowchart TD
    Trigger["GitHub Push/PR<br/>Branch: master"]
    
    Checkout["Checkout Code<br/>actions/checkout@v2<br/>[python-app.yml:14]"]
    
    InstallPoetry["Install Poetry<br/>pipx install poetry<br/>[python-app.yml:15-16]"]
    
    SetupPython["Setup Python 3.8<br/>actions/setup-python@v4<br/>with poetry cache<br/>[python-app.yml:17-21]"]
    
    InstallDeps["Install Dependencies<br/>poetry install --with=dev<br/>[python-app.yml:22-24]"]
    
    RunTests["Run Tests<br/>poetry run ./run_tests.py<br/>[python-app.yml:25-27]"]
    
    TypeCheck["Type Check<br/>poetry run mypy<br/>[python-app.yml:28-30]"]
    
    FormatCheck["Format Check<br/>poetry run black --check .<br/>[python-app.yml:31-33]"]
    
    Success["Build Success"]
    Failure["Build Failure"]
    
    Trigger --> Checkout
    Checkout --> InstallPoetry
    InstallPoetry --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunTests
    
    RunTests -->|Pass| TypeCheck
    RunTests -->|Fail| Failure
    
    TypeCheck -->|Pass| FormatCheck
    TypeCheck -->|Fail| Failure
    
    FormatCheck -->|Pass| Success
    FormatCheck -->|Fail| Failure
```

**CI/CD Pipeline Workflow Diagram**

### Pipeline Stages

The [.github/workflows/python-app.yml:1-34]() workflow defines four validation stages:

**1. Environment Setup** [.github/workflows/python-app.yml:14-24]()
- Checks out repository code
- Installs Poetry package manager via pipx
- Sets up Python 3.8 with Poetry dependency caching
- Installs all dependencies including dev dependencies

**2. Test Execution** [.github/workflows/python-app.yml:25-27]()
- Runs `poetry run ./run_tests.py` without arguments
- Executes all E2E tests, project tests, and unit tests
- Fails the build if any test fails

**3. Type Checking** [.github/workflows/python-app.yml:28-30]()
- Runs `poetry run mypy` to validate type annotations
- Uses mypy configuration from `pyproject.toml` or default settings
- Ensures type safety across the codebase

**4. Code Formatting** [.github/workflows/python-app.yml:31-33]()
- Runs `poetry run black --check .` to verify code formatting
- Uses Black configuration from [pyproject.toml:28-29]()
- Excludes `m2c_pycparser/` directory from formatting checks

### Development Dependencies

[pyproject.toml:22-26]() specifies development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| pre-commit | ^2.20.0 | Git hook framework for automated checks |
| mypy | ^1.8.0 | Static type checker for Python |
| coverage | ^7.2.7 | Code coverage measurement |
| black | 24.4.2 | Python code formatter |

These tools ensure code quality, type safety, and consistent formatting across the codebase.

Sources: [.github/workflows/python-app.yml:1-34](), [pyproject.toml:22-29]()

---

## Performance Optimization

The test infrastructure includes several optimizations to minimize execution time while maintaining comprehensive validation.

### Parallel Execution Architecture

```mermaid
graph TB
    subgraph "Main Process"
        MainProc["Main Process<br/>run_tests.py"]
        Pool["multiprocessing.Pool<br/>processes=N<br/>[run_tests.py:320]"]
        Results["Result Collection<br/>imap_unordered<br/>[run_tests.py:321-324]"]
    end
    
    subgraph "Worker Processes"
        Worker1["Worker 1<br/>run_test()"]
        Worker2["Worker 2<br/>run_test()"]
        Worker3["Worker N<br/>run_test()"]
    end
    
    subgraph "Test Queue"
        Chunk1["Test Chunk 1<br/>chunksize=4"]
        Chunk2["Test Chunk 2<br/>chunksize=4"]
        ChunkN["Test Chunk N<br/>chunksize=4"]
    end
    
    MainProc --> Pool
    Pool --> Worker1
    Pool --> Worker2
    Pool --> Worker3
    
    Chunk1 --> Worker1
    Chunk2 --> Worker2
    ChunkN --> Worker3
    
    Worker1 --> Results
    Worker2 --> Results
    Worker3 --> Results
    
    Results --> MainProc
```

**Parallel Test Execution Architecture Diagram**

### Chunked Work Distribution

[run_tests.py:321-324]() configures parallel execution with optimized batching:

```python
test_iterator = pool.imap_unordered(
    run_test,
    ((t, test_options) for t in test_cases),
    chunksize=4,
)
```

- **chunksize=4**: Sends 4 tests to each worker at once, reducing inter-process communication overhead
- **imap_unordered**: Returns results as they complete rather than in submission order, maximizing throughput
- **Generator input**: Memory-efficient lazy evaluation of test cases

### Test Filtering Strategies

The system provides multiple filtering mechanisms to reduce test execution time during development:

**Regex Filtering** [run_tests.py:312-313]()
```bash
./run_tests.py --filter "e2e:mips"  # Only MIPS E2E tests
./run_tests.py --filter "papermario"  # Only Paper Mario project tests
```

**Fractional Sampling** [run_tests.py:314-315]()
```bash
./run_tests.py -K 10  # Run every 10th test (10% sample)
```

This is useful for quick smoke testing during active development.

### Process Pool Cleanup

[run_tests.py:342-343]() ensures proper cleanup of worker processes:

```python
if test_options.parallel:
    pool.terminate()
```

The `terminate()` call forcefully kills all worker processes, preventing resource leaks or zombie processes that could impact subsequent test runs.

Sources: [run_tests.py:312-325](), [run_tests.py:342-343]()

---

## Integration with Development Workflow

The testing infrastructure integrates seamlessly with typical development workflows through pre-commit hooks and local validation.

### Pre-commit Hook Configuration

The [pyproject.toml:23]() dependency on `pre-commit` enables automated validation before commits. While the repository doesn't include a visible `.pre-commit-config.yaml` in the provided files, the typical workflow would execute:

1. Format code with Black
2. Type-check with mypy
3. Run a subset of fast tests

This catches issues early, before they reach CI.

### Local Development Testing Workflow

Developers typically follow this progression:

**1. Single Test Development**
```bash
./run_tests.py --filter "specific_test_name"  # Test one case
```

**2. Category Validation**
```bash
./run_tests.py --filter "e2e:mips/.*"  # Test MIPS architecture changes
```

**3. Full Validation**
```bash
./run_tests.py -j 8  # Parallel execution before pushing
```

**4. Coverage Analysis**
```bash
./run_tests.py --coverage --coverage-html htmlcov/
# Opens htmlcov/index.html to review coverage
```

### Expected Output Management

When intentionally changing decompiler output:

1. Run tests normally to see failures
2. Review diffs carefully to ensure changes are intentional
3. Run with `--overwrite` to update expected outputs
4. Review git diff of updated test files
5. Commit both code and test changes together

This workflow ensures test updates are explicit and reviewable.

Sources: [pyproject.toml:22-26](), [run_tests.py:368-466]()

---

# Page: Test Orchestration

# Test Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_tests.py](run_tests.py)

</details>



This document describes the test orchestration system in m2c, which is responsible for discovering, executing, and validating decompiler tests. The orchestration is implemented in [run_tests.py]() and serves as the main entry point for running the entire test suite.

For information about individual test case types and their structure, see [End-to-End Tests](#5.2). For details on creating new tests, see [Test Generation](#5.3). For information about continuous integration, see [CI/CD Pipeline](#5.4).

## Overview

The test orchestration system coordinates the execution of three test types:
1. **End-to-end tests**: Simple assembly files with expected C output stored in `tests/end_to_end/`
2. **Project tests**: Integration tests against real decompilation projects (OoT, MM, Paper Mario)
3. **Python unit tests**: Standard Python unittest suite in `tests/unit/`

The orchestrator handles test discovery, optional parallel execution, output comparison, and result reporting.

Sources: [run_tests.py:1-507]()

## Test Orchestration Architecture

```mermaid
graph TB
    CLI["run_tests.py main()"]
    ArgParse["argparse.ArgumentParser<br/>Parse command-line arguments"]
    TestOpts["TestOptions<br/>Configuration dataclass"]
    
    CLI --> ArgParse
    ArgParse --> TestOpts
    
    TestOpts --> Runner["run() function<br/>Main orchestrator"]
    
    Runner --> Discovery["Test Discovery"]
    Runner --> Execution["Test Execution"]
    Runner --> Validation["Result Validation"]
    
    Discovery --> E2EDisc["create_e2e_tests()<br/>tests/end_to_end/"]
    Discovery --> ProjDisc["create_project_tests()<br/>Project directories"]
    
    Execution --> SeqExec["Sequential<br/>run_test() generator"]
    Execution --> ParExec["Parallel<br/>multiprocessing.Pool"]
    
    Validation --> Compare["decompile_and_compare()<br/>difflib.unified_diff"]
    Validation --> UnitTests["unittest.TextTestRunner<br/>Python unit tests"]
    
    Compare --> Results["Test Results<br/>Pass/Fail/Skip counts"]
    UnitTests --> Results
    
    style Runner fill:#f9f9f9
    style TestOpts fill:#f9f9f9
    style Discovery fill:#f9f9f9
```

**Test Orchestration Flow**

The `main()` function parses arguments, creates a `TestOptions` object, and calls `run()` which orchestrates the entire test process. Test discovery creates `TestCase` objects, execution runs them sequentially or in parallel, and validation compares outputs to expected results.

Sources: [run_tests.py:368-507](), [run_tests.py:272-366]()

## Core Data Structures

### TestOptions

The `TestOptions` dataclass holds configuration for test execution:

| Field | Type | Description |
|-------|------|-------------|
| `should_overwrite` | `bool` | Whether to overwrite test output files instead of comparing |
| `diff_context` | `int` | Number of context lines to show in diff output |
| `filter_re` | `Pattern[str]` | Regular expression to filter tests by name |
| `fraction` | `Optional[int]` | Run only 1 in every N tests |
| `parallel` | `Optional[int]` | Number of parallel processes to use |
| `extra_flags` | `List[str]` | Additional flags to pass to m2c |
| `coverage` | `Any` | Coverage object for code coverage tracking |

Sources: [run_tests.py:24-33]()

### TestCase

The `TestCase` dataclass represents a single test case:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Test identifier (e.g., "e2e:control_flow/loop-out.c") |
| `asm_file` | `Path` | Path to the assembly file to decompile |
| `output_file` | `Path` | Path to the expected output C file |
| `flags_path` | `Optional[Path]` | Path to optional flags file |
| `flags` | `List[str]` | Command-line flags for this test |

The `TestCase` class is ordered and frozen, enabling sorting and use in multiprocessing contexts.

Sources: [run_tests.py:35-42]()

## Test Discovery

```mermaid
graph TB
    Runner["run() function"]
    
    subgraph "End-to-End Discovery"
        E2ETop["tests/end_to_end/"]
        E2EIter["Iterate subdirectories"]
        E2EGlob["Glob for *.s files"]
        E2ECreate["create_e2e_tests()"]
    end
    
    subgraph "Project Discovery"
        ProjDir["Project directory"]
        ProjDetect["Detect project type<br/>oot/mm/papermario/basic"]
        ProjFind["find_tests_*() functions"]
        ProjCreate["create_project_tests()"]
    end
    
    Runner --> E2ETop
    E2ETop --> E2EIter
    E2EIter --> E2EGlob
    E2EGlob --> E2ECreate
    
    Runner --> ProjDir
    ProjDir --> ProjDetect
    ProjDetect --> FindOOT["find_tests_oot()"]
    ProjDetect --> FindMM["find_tests_mm()"]
    ProjDetect --> FindSplat["find_tests_splat()"]
    ProjDetect --> FindBasic["find_tests_basic()"]
    
    FindOOT --> ProjFind
    FindMM --> ProjFind
    FindSplat --> ProjFind
    FindBasic --> ProjFind
    
    ProjFind --> ProjCreate
    
    E2ECreate --> TestList["List[TestCase]"]
    ProjCreate --> TestList
    
    style ProjDetect fill:#f9f9f9
    style TestList fill:#f9f9f9
```

**Test Discovery Process**

Test discovery is performed in the `run()` function and consists of two main paths:

### End-to-End Test Discovery

The `create_e2e_tests()` function discovers end-to-end tests by:
1. Iterating through subdirectories in `tests/end_to_end/`
2. Finding all `.s` assembly files
3. Creating a `TestCase` with corresponding `-out.c` output file
4. Optionally reading test-specific flags from `-flags.txt` file
5. Adding `--function test` flag for all e2e tests

Sources: [run_tests.py:131-151](), [run_tests.py:279-281]()

### Project Test Discovery

The `create_project_tests()` function discovers project tests by:
1. Detecting the project type based on directory structure
2. Using project-specific file discovery functions
3. Applying project-specific base flags and context files

#### Project Type Detection

| Project Pattern | Discovery Function | Base Flags |
|-----------------|-------------------|------------|
| `"oot"` in path | `find_tests_oot()` | `--target=mips-ido-c --stack-structs --unk-underscore` |
| `"mm"` in path | `find_tests_mm()` | `--target=mips-ido-c --stack-structs --unk-underscore` |
| `"papermario"` in path | `find_tests_splat()` | `--target=mips-gcc-c --stack-structs --unk-underscore --pointer-style=left` |
| Other | `find_tests_basic()` | `--incbin-dir <base> --stack-structs --unk-underscore` |

Sources: [run_tests.py:207-259](), [run_tests.py:215-236]()

#### Project-Specific File Discovery

**OoT Discovery (`find_tests_oot`)**: Finds `.s` files and automatically includes matching `.rodata.s` and `.rodata2.s` files from the same directory.

**MM Discovery (`find_tests_mm`)**: Finds `.text.s` files and includes corresponding `.data`, `.rodata`, and `.bss` files from the data directory (path mapping from `/asm/` to `/data/`).

**Splat Discovery (`find_tests_splat`)**: Finds `.s` files in `nonmatchings/` subdirectory and includes data files from corresponding data directory.

**Basic Discovery (`find_tests_basic`)**: Simple recursive glob for all `.s` files.

Sources: [run_tests.py:154-205]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Runner as run()
    participant Filter as Test Filtering
    participant Executor as Test Executor
    participant Worker as run_test()
    participant Decompiler as m2c.main
    participant Compare as decompile_and_compare()
    
    Runner->>Filter: Apply filter_re pattern
    Filter->>Filter: Apply fraction sampling
    Filter->>Runner: Filtered test list
    
    alt Parallel Execution
        Runner->>Executor: Create multiprocessing.Pool
        Executor->>Worker: imap_unordered(run_test)
        Worker->>Compare: Execute test
    else Sequential Execution
        Runner->>Worker: Generator expression
        Worker->>Compare: Execute test
    end
    
    Compare->>Compare: Read expected output
    Compare->>Decompiler: parse_flags() + run()
    Decompiler-->>Compare: Decompiled C code
    Compare->>Compare: Compare with expected
    Compare-->>Worker: (did_pass, output)
    Worker-->>Runner: (TestCase, did_pass, output)
    
    Runner->>Runner: Count pass/fail/skip
    Runner->>Runner: Log results
```

**Test Execution Sequence**

Sources: [run_tests.py:312-344]()

### Sequential vs Parallel Execution

The orchestrator supports two execution modes:

**Sequential Execution**: When `--parallel` is not specified, tests are executed using a generator expression:
```python
test_iterator = (run_test((t, test_options)) for t in test_cases)
```

**Parallel Execution**: When `--parallel N` is specified, tests are executed using `multiprocessing.Pool`:
```python
pool = multiprocessing.Pool(processes=test_options.parallel)
test_iterator = pool.imap_unordered(
    run_test,
    ((t, test_options) for t in test_cases),
    chunksize=4,
)
```

The `chunksize=4` parameter optimizes performance by batching test distribution to worker processes. The `imap_unordered` method allows results to be processed as soon as they complete, rather than waiting for all tests in order.

Sources: [run_tests.py:318-327]()

### Test Filtering and Sampling

Before execution, tests can be filtered and sampled:

1. **Regex Filtering**: If `--filter REGEX` is provided, only tests matching the pattern are executed:
   ```python
   test_cases = [t for t in test_cases if test_options.filter_re.search(t.name)]
   ```

2. **Fraction Sampling**: If `--fraction N` is provided, only every Nth test is executed:
   ```python
   test_cases = test_cases[:: test_options.fraction]
   ```

This enables rapid testing during development by running a subset of tests.

Sources: [run_tests.py:312-316]()

## Test Execution and Validation

```mermaid
graph TB
    RunTest["run_test()<br/>Worker function"]
    
    RunTest --> Coverage["Switch coverage context"]
    RunTest --> Decompile["decompile_and_compare()"]
    
    Decompile --> ReadExpected["Read expected output file"]
    Decompile --> BuildFlags["Build test flags:<br/>--sanitize-tracebacks<br/>--stop-on-error<br/>+ test-specific flags"]
    Decompile --> ParseFlags["m2c.main.parse_flags()"]
    Decompile --> RunM2C["decompile_and_capture_output()"]
    
    RunM2C --> RedirectStdout["contextlib.redirect_stdout"]
    RunM2C --> DecompileFunc["m2c.main.run()"]
    RunM2C --> HandleCrash["Check return code<br/>Add CRASH_STRING if non-zero"]
    
    Decompile --> OverwriteCheck{should_overwrite?}
    OverwriteCheck -->|Yes| Write["Write output to file"]
    OverwriteCheck -->|No| Diff["difflib.unified_diff<br/>Compare outputs"]
    
    Write --> ReturnPass["Return (True, '')"]
    Diff --> Changed{Output changed?}
    Changed -->|Yes| ReturnFail["Return (False, diff)"]
    Changed -->|No| ReturnPass
    
    style RunM2C fill:#f9f9f9
    style Decompile fill:#f9f9f9
```

**Test Validation Process**

Sources: [run_tests.py:262-128]()

### Decompilation and Capture

The `decompile_and_capture_output()` function executes m2c and captures its stdout output:

1. Creates a `StringIO` object to capture output
2. Redirects stdout using `contextlib.redirect_stdout`
3. Calls `m2c.main.run()` with the parsed options
4. Rewrites absolute paths in output to relative paths for reproducibility
5. Returns captured text or adds `CRASH_STRING` prefix if decompilation failed

Sources: [run_tests.py:115-128]()

### Flag Construction

Test flags are constructed in layers:

| Layer | Source | Example |
|-------|--------|---------|
| Base flags | Always added | `--sanitize-tracebacks`, `--stop-on-error` |
| Test case flags | `TestCase.flags` | `--function test` (for e2e) |
| Flags file | `<test>-flags.txt` | `--context ctx.c` |
| Assembly file | Required | `path/to/test.s` |
| Extra flags | Command-line | User-provided flags after `--` |

Path flags (`--context`, `--incbin-dir`) in flags files are automatically made relative to the flags file location.

Sources: [run_tests.py:51-92]()

### Output Comparison

When not in overwrite mode, the orchestrator compares decompiled output with expected output:

1. Read expected output from `<test>-out.c` file
2. Compare using string equality
3. If different, generate unified diff with configurable context lines
4. Return pass/fail status and diff output

The `--diff-context N` flag controls how many context lines are shown in the diff (default: 3).

Sources: [run_tests.py:100-112]()

### Crash Handling

If m2c returns a non-zero exit code, the test is marked as producing crash output. The constant `CRASH_STRING = "CRASHED\n"` is prepended to the output, making it easy to create tests that verify crash behavior or error handling.

Sources: [run_tests.py:19](), [run_tests.py:125-128]()

## Coverage Integration

The orchestrator integrates with Python's `coverage.py` library to measure code coverage:

```mermaid
graph LR
    Main["main()"]
    
    Main --> EnableCov{--coverage flag?}
    EnableCov -->|Yes| CreateCov["Create Coverage object<br/>include='src/*'<br/>branch=True"]
    EnableCov -->|No| NoCov["coverage = None"]
    
    CreateCov --> StartCov["coverage.start()"]
    StartCov --> TestOpts["Add to TestOptions"]
    
    TestOpts --> RunTests["run() function"]
    RunTests --> WorkerSwitch["Worker calls<br/>coverage.switch_context()"]
    
    RunTests --> StopCov["coverage.stop()"]
    StopCov --> HTMLReport["coverage.html_report()<br/>show_contexts=True"]
    
    style CreateCov fill:#f9f9f9
    style HTMLReport fill:#f9f9f9
```

**Coverage Integration Flow**

### Coverage Configuration

When `--coverage` is specified:

1. A `Coverage` object is created with:
   - `include="src/*"`: Only measure coverage of source code
   - `branch=True`: Enable branch coverage (not just line coverage)
   - `data_file`: Optional `.coverage` file if `--coverage-emit-data` is specified

2. Coverage is started before test execution

3. Each test worker switches coverage context to the test name:
   ```python
   if test_options.coverage:
       test_options.coverage.switch_context(test_case.name)
   ```
   This enables per-test coverage tracking.

4. After all tests complete, coverage is stopped and an HTML report is generated

Sources: [run_tests.py:469-501](), [run_tests.py:266-267]()

### Coverage Output

The HTML report is written to the directory specified by `--coverage-html` (default: `htmlcov/`). The report includes:
- Per-file coverage statistics
- Context information showing which tests executed each line
- Branch coverage details

Sources: [run_tests.py:496-501]()

## Unit Test Integration

After all end-to-end and project tests complete, the orchestrator automatically discovers and runs Python unit tests:

```python
suite = unittest.defaultTestLoader.discover("tests/unit")
unit_num = suite.countTestCases()
unit_out = io.StringIO()
unit_res = unittest.TextTestRunner(stream=unit_out).run(suite)
```

Results from unit tests are aggregated with other test results:
- Passed tests: `testsRun - failures - errors`
- Skipped tests: Count of skipped tests
- Failed tests: Count of failures + errors

If any unit test failures occur, their output is logged to stderr.

Sources: [run_tests.py:345-358]()

## Command-Line Interface

The test orchestrator provides a comprehensive CLI with the following argument groups:

### Basic Options

| Argument | Description |
|----------|-------------|
| `--debug` | Enable debug logging output |
| `-j N`, `--parallel N` | Run tests in parallel with N processes |
| `--diff-context N` | Number of context lines in diff output (default: 3) |
| `--overwrite` | Overwrite test output files instead of comparing |
| `--filter REGEX` | Only run tests matching regular expression |
| `-K N`, `--fraction N` | Run only 1 in every N tests |

### Project Options

| Argument | Description |
|----------|-------------|
| `--project DIR` | Run tests on asm files from a decompilation project |
| `--project-with-context DIR` | Same as `--project` but use `ctx.c` context file |

Multiple `--project` arguments can be specified to test against multiple projects simultaneously.

### Coverage Options

| Argument | Description |
|----------|-------------|
| `--coverage` | Compute code coverage for tests |
| `--coverage-html DIR` | Output coverage HTML report to directory (default: `htmlcov/`) |
| `--coverage-emit-data` | Emit a `.coverage` data file |

### Extra Flags

Any arguments after `--` are passed directly to m2c for all tests:
```bash
./run_tests.py --filter "control_flow" -- --debug --passes 3
```

Sources: [run_tests.py:368-466]()

## Result Reporting

After all tests complete, the orchestrator reports a summary:

```
Test summary: X passed, Y skipped, Z failed, Total total
```

The exit code is:
- `0`: All tests passed (or only skipped tests)
- `1`: At least one test failed, or overwrite mode was requested but unit tests failed

Individual test results are logged as they complete:
- `[PASS] test_name`: Test passed
- `[FAIL] test_name`: Test failed (with diff output)
- `[SKIP] test_name`: Test was skipped (missing expected output file)

In parallel mode, results are logged as soon as each test completes, so they may appear out of order.

Sources: [run_tests.py:329-365]()

---

# Page: End-to-End Tests

# End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_tests.py](run_tests.py)
- [tests/end_to_end/andor_assignment/irix-g-out.c](tests/end_to_end/andor_assignment/irix-g-out.c)
- [tests/end_to_end/andor_assignment/irix-g.s](tests/end_to_end/andor_assignment/irix-g.s)
- [tests/end_to_end/andor_assignment/irix-o2-noandor-out.c](tests/end_to_end/andor_assignment/irix-o2-noandor-out.c)
- [tests/end_to_end/andor_assignment/irix-o2-out.c](tests/end_to_end/andor_assignment/irix-o2-out.c)
- [tests/end_to_end/andor_assignment/irix-o2.s](tests/end_to_end/andor_assignment/irix-o2.s)
- [tests/end_to_end/andor_assignment/orig.c](tests/end_to_end/andor_assignment/orig.c)
- [tests/end_to_end/loop/irix-o2-out.c](tests/end_to_end/loop/irix-o2-out.c)
- [tests/end_to_end/loop_nested/irix-o2-out.c](tests/end_to_end/loop_nested/irix-o2-out.c)
- [tests/end_to_end/multi-switch/irix-o2-out.c](tests/end_to_end/multi-switch/irix-o2-out.c)
- [tests/end_to_end/switch-with-if/irix-o2-out.c](tests/end_to_end/switch-with-if/irix-o2-out.c)
- [tests/end_to_end/switch/irix-g-out.c](tests/end_to_end/switch/irix-g-out.c)
- [tests/end_to_end/switch/irix-o2-andor-out.c](tests/end_to_end/switch/irix-o2-andor-out.c)
- [tests/end_to_end/switch/irix-o2-out.c](tests/end_to_end/switch/irix-o2-out.c)

</details>



## Purpose and Scope

End-to-end (e2e) tests validate the correctness of m2c's core decompilation functionality by comparing the actual decompiled C output against known-good expected output. Each test case consists of an assembly input file and a corresponding expected C output file, ensuring that assembly instructions are correctly translated to functionally equivalent C code.

For information about test orchestration and execution, see [Test Orchestration](#5.1). For adding new tests, see [Test Generation](#5.3). For the CI/CD pipeline, see [CI/CD Pipeline](#5.4).

## Test Case Structure

Each end-to-end test case consists of up to three files in the `tests/end_to_end/` directory, organized into subdirectories by test category:

| File Type | Naming Pattern | Purpose |
|-----------|---------------|---------|
| Assembly Input | `<name>.s` | MIPS/ARM/PPC assembly to decompile |
| Expected Output | `<name>-out.c` | Known-good decompiled C code |
| Flags (optional) | `<name>-flags.txt` | Test-specific m2c command-line flags |

### Example Test Structure

```
tests/end_to_end/
├── andor_assignment/
│   ├── orig.c              # Original source (documentation only)
│   ├── irix-o2.s          # Assembly input
│   ├── irix-o2-out.c      # Expected output
│   ├── irix-g.s           # Different optimization level
│   └── irix-g-out.c       # Corresponding expected output
├── switch/
│   ├── irix-o2.s
│   ├── irix-o2-out.c
│   └── irix-o2-andor-out.c
└── loop/
    ├── irix-o2.s
    └── irix-o2-out.c
```

**Sources:** [tests/end_to_end/andor_assignment/irix-o2.s](), [tests/end_to_end/andor_assignment/irix-o2-out.c](), [tests/end_to_end/andor_assignment/orig.c]()

## Test Discovery and Execution Flow

```mermaid
flowchart TD
    Start["run_tests.py::run()"]
    Discover["Iterate tests/end_to_end/ subdirectories"]
    Create["create_e2e_tests()<br/>for each subdirectory"]
    FindAsm["Find all .s files<br/>in subdirectory"]
    BuildCase["Build TestCase objects<br/>with paths"]
    
    Filter["Apply filter_re<br/>and fraction filters"]
    Execute["Execute tests<br/>(parallel or sequential)"]
    RunTest["run_test()<br/>for each TestCase"]
    Decompile["decompile_and_compare()"]
    
    ParseFlags["get_test_flags()<br/>Read -flags.txt if exists"]
    RunM2C["m2c.main.run()<br/>with test flags"]
    Capture["Capture stdout<br/>decompile_and_capture_output()"]
    Compare["Compare with<br/>difflib.unified_diff()"]
    Result["Return pass/fail/skip"]
    
    Start --> Discover
    Discover --> Create
    Create --> FindAsm
    FindAsm --> BuildCase
    BuildCase --> Filter
    Filter --> Execute
    Execute --> RunTest
    RunTest --> Decompile
    Decompile --> ParseFlags
    ParseFlags --> RunM2C
    RunM2C --> Capture
    Capture --> Compare
    Compare --> Result
```

**Test Discovery Process**

The `create_e2e_tests()` function discovers all test cases by scanning for assembly files:

```mermaid
graph TB
    TopDir["tests/end_to_end/"]
    Subdir["Subdirectory<br/>(e.g., andor_assignment/)"]
    
    FindS["Find all *.s files"]
    
    TC1["TestCase<br/>name='e2e:andor_assignment/irix-o2.s'<br/>asm_file=irix-o2.s<br/>output_file=irix-o2-out.c<br/>flags_path=irix-o2-flags.txt"]
    
    TC2["TestCase<br/>name='e2e:andor_assignment/irix-g.s'<br/>asm_file=irix-g.s<br/>output_file=irix-g-out.c"]
    
    TopDir --> Subdir
    Subdir --> FindS
    FindS --> TC1
    FindS --> TC2
    
    style TC1 fill:#f9f9f9
    style TC2 fill:#f9f9f9
```

**Sources:** [run_tests.py:131-151](), [run_tests.py:279-281]()

## TestCase Data Structure

The `TestCase` dataclass encapsulates all information needed to execute a single test:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Test identifier (e.g., `"e2e:loop/irix-o2.s"`) |
| `asm_file` | `Path` | Path to assembly input file |
| `output_file` | `Path` | Path to expected C output file |
| `flags_path` | `Optional[Path]` | Path to flags file (if exists) |
| `flags` | `List[str]` | Default flags (always includes `["--function", "test"]`) |

All e2e tests decompile a function named `test` from the assembly file, ensuring consistency across test cases.

**Sources:** [run_tests.py:35-42](), [run_tests.py:141-148]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant RT as run_test()
    participant DC as decompile_and_compare()
    participant GF as get_test_flags()
    participant M2C as m2c.main.run()
    participant Diff as difflib.unified_diff()
    
    RT->>DC: Execute test case
    DC->>DC: Read output_file<br/>(expected output)
    DC->>GF: Load flags from flags_path
    GF-->>DC: Return parsed flags
    DC->>DC: Build test_flags:<br/>--sanitize-tracebacks<br/>--stop-on-error<br/>+ flags from file<br/>+ asm_file path<br/>+ extra_flags
    DC->>M2C: Decompile with options
    M2C-->>DC: Return stdout capture
    DC->>DC: Replace absolute paths<br/>with relative paths
    DC->>Diff: Compare outputs
    Diff-->>DC: Return diff lines
    DC-->>RT: (pass/fail, output)
```

### Flag Processing

The `get_test_flags()` function handles path resolution for flags that reference files:

```mermaid
graph LR
    FlagsFile["irix-o2-flags.txt<br/>'--context ctx.c'"]
    Parse["shlex.split()"]
    Check{"Is flag in<br/>PATH_FLAGS?"}
    Resolve["Resolve relative path<br/>from flags file directory"]
    Result["Final flags list"]
    
    FlagsFile --> Parse
    Parse --> Check
    Check -->|Yes: --context,<br/>--incbin-dir| Resolve
    Check -->|No| Result
    Resolve --> Result
```

The `PATH_FLAGS` set contains flags whose arguments are file paths that need resolution: `{"--context", "--incbin-dir"}`.

**Sources:** [run_tests.py:21](), [run_tests.py:51-64](), [run_tests.py:86-92]()

## Test Validation

### Output Capture and Comparison

The decompiler output is captured and compared character-by-character with the expected output:

```mermaid
flowchart TD
    Capture["decompile_and_capture_output()"]
    Redirect["contextlib.redirect_stdout()"]
    Run["m2c.main.run(options)"]
    Check{"returncode == 0?"}
    Success["Return captured output"]
    Crash["Return CRASH_STRING<br/>+ captured output"]
    
    Compare["Compare with<br/>expected output"]
    Same{"Outputs match?"}
    Pass["Return (True, '')"]
    Fail["Return (False, diff)"]
    
    Capture --> Redirect
    Redirect --> Run
    Run --> Check
    Check -->|Yes| Success
    Check -->|No| Crash
    Success --> Compare
    Crash --> Compare
    Compare --> Same
    Same -->|Yes| Pass
    Same -->|No| Fail
```

### Crash Handling

If the decompiler crashes (returns non-zero exit code), the test output is prefixed with `"CRASHED\n"` followed by any error output. This ensures crashes are clearly distinguished from incorrect decompilation.

**Sources:** [run_tests.py:19](), [run_tests.py:115-128]()

### Diff Output Format

When a test fails, `difflib.unified_diff()` generates a unified diff with configurable context lines (default 3, controlled by `--diff-context`):

```
Output of tests/end_to_end/loop/irix-o2.s changed! Diff:
--- 
+++ 
@@ -5,7 +5,7 @@
     s32 temp_a3;
     s32 var_v0;
     s8 *var_v1;
-    void *var_v1_2;
+    s8 *var_v1_2;
 
     var_v0 = 0;
     if (arg1 > 0) {
```

**Sources:** [run_tests.py:100-111]()

## Test Categories and Organization

End-to-end tests are organized into subdirectories by feature category, each containing tests for specific decompilation aspects:

| Category | Subdirectory | Tests | Purpose |
|----------|--------------|-------|---------|
| Control Flow | See [5.2.1](#5.2.1) | loops, switches, if-statements | Control flow structure recovery |
| Type & Memory | See [5.2.2](#5.2.2) | casts, structs, arrays | Type inference and memory operations |
| Floating Point | See [5.2.3](#5.2.3) | float/double operations | FP arithmetic and conversions |
| Arithmetic | See [5.2.4](#5.2.4) | division, modulo, bitwise ops | Integer arithmetic patterns |
| Edge Cases | See [5.2.5](#5.2.5) | unusual patterns, symbols | Corner case handling |
| Global Declarations | See [5.2.6](#5.2.6) | global variables, statics | Global symbol handling |

### Example Test Categories

Looking at the provided test files, categories include:

- **`andor_assignment/`**: Tests for boolean short-circuit evaluation with side effects
- **`switch/`**: Tests for switch statement reconstruction from jump tables
- **`multi-switch/`**: Tests for multiple switches and irregular control flow
- **`loop/`**: Tests for loop unrolling and optimization patterns
- **`loop_nested/`**: Tests for nested loop structures
- **`switch-with-if/`**: Tests for mixed switch/if control flow

**Sources:** [tests/end_to_end/andor_assignment/](), [tests/end_to_end/switch/](), [tests/end_to_end/loop/]()

## Test Execution Modes

Tests can be executed in several modes controlled by `TestOptions`:

| Mode | Flag | Description |
|------|------|-------------|
| Sequential | (default) | Execute tests one at a time |
| Parallel | `-j N` | Execute with N parallel processes using `multiprocessing.Pool` |
| Filtered | `--filter REGEX` | Run only tests matching regex pattern |
| Fractional | `-K N` | Run every Nth test (for quick validation) |
| Overwrite | `--overwrite` | Update expected output files instead of comparing |

### Parallel Execution Architecture

```mermaid
graph TB
    Main["Main Process"]
    Pool["multiprocessing.Pool<br/>(N processes)"]
    
    W1["Worker 1<br/>run_test()"]
    W2["Worker 2<br/>run_test()"]
    W3["Worker N<br/>run_test()"]
    
    Q["Task Queue<br/>(test_cases)"]
    R["Result Iterator<br/>imap_unordered()"]
    
    Main --> Pool
    Pool --> W1
    Pool --> W2
    Pool --> W3
    
    Q --> W1
    Q --> W2
    Q --> W3
    
    W1 --> R
    W2 --> R
    W3 --> R
    R --> Main
```

**Sources:** [run_tests.py:319-327]()

## Expected Output Format

Expected output files contain well-formatted C code with specific conventions:

### Variable and Type Declarations

```c
s32 test(s32 arg0, s32 arg1, s32 arg2, s32 arg3) {
    s32 sp24;          // Stack variables
    s32 sp20;
    s32 temp_t3;       // Temporary registers
    s32 var_s0;        // Saved registers
    s32 var_v1;        // Return value registers
```

### Special Comments

The expected output may include special comments indicating decompilation challenges:

- `/* fallthrough */` - Explicit switch case fallthrough
- `/* Duplicate return node #N. Try simplifying control flow for better match */` - Control flow duplication
- `/* static */` - Forward declaration comments

**Sources:** [tests/end_to_end/andor_assignment/irix-o2-out.c:1-57](), [tests/end_to_end/switch/irix-o2-out.c:1-32]()

## Overwrite Mode

When tests are run with `--overwrite`, the system updates expected output files instead of comparing them. This is used when:

1. Intentional improvements are made to the decompiler
2. New tests are added
3. Output format changes are introduced

The workflow is:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant RT as run_tests.py
    participant M2C as m2c
    participant FS as Filesystem
    
    Dev->>RT: run_tests.py --overwrite
    RT->>M2C: Decompile test case
    M2C-->>RT: Return output
    RT->>FS: Write to output_file<br/>(overwrites existing)
    RT->>Dev: Report test updated
    Dev->>Dev: Review changes with git diff
    Dev->>Dev: Commit if correct
```

**Warning:** Always review changes with `git diff` before committing to ensure the new output is actually correct.

**Sources:** [run_tests.py:96-98](), [run_tests.py:479-480]()

## Integration with Test Infrastructure

End-to-end tests are the primary component of m2c's test suite, executed alongside other test types:

```mermaid
graph TB
    TestSuite["Test Suite Execution"]
    
    E2E["End-to-End Tests<br/>tests/end_to_end/"]
    Project["Project Tests<br/>tests/project/"]
    Unit["Unit Tests<br/>tests/unit/"]
    
    E2EResults["E2E Results<br/>(passed/failed/skipped)"]
    ProjectResults["Project Results"]
    UnitResults["Unit Results<br/>unittest.TextTestRunner"]
    
    Summary["Test Summary<br/>(aggregate counts)"]
    Exit["Exit Code<br/>(0 or 1)"]
    
    TestSuite --> E2E
    TestSuite --> Project
    TestSuite --> Unit
    
    E2E --> E2EResults
    Project --> ProjectResults
    Unit --> UnitResults
    
    E2EResults --> Summary
    ProjectResults --> Summary
    UnitResults --> Summary
    Summary --> Exit
```

**Sources:** [run_tests.py:272-365](), [run_tests.py:345-358]()

---

# Page: Control Flow Tests

# Control Flow Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/andor_assignment/irix-o2-noandor-out.c](tests/end_to_end/andor_assignment/irix-o2-noandor-out.c)
- [tests/end_to_end/known_called_function/irix-g-out.c](tests/end_to_end/known_called_function/irix-g-out.c)
- [tests/end_to_end/known_called_function/irix-o2-out.c](tests/end_to_end/known_called_function/irix-o2-out.c)
- [tests/end_to_end/loop-selfassign-phi/irix-g-out.c](tests/end_to_end/loop-selfassign-phi/irix-g-out.c)
- [tests/end_to_end/loop-selfassign-phi/irix-o2-out.c](tests/end_to_end/loop-selfassign-phi/irix-o2-out.c)
- [tests/end_to_end/loop/irix-o2-out.c](tests/end_to_end/loop/irix-o2-out.c)
- [tests/end_to_end/loop_nested/irix-o2-out.c](tests/end_to_end/loop_nested/irix-o2-out.c)
- [tests/end_to_end/multi-switch/irix-o2-out.c](tests/end_to_end/multi-switch/irix-o2-out.c)
- [tests/end_to_end/return-detection/floats-out.c](tests/end_to_end/return-detection/floats-out.c)
- [tests/end_to_end/return-detection/read-fncall-out.c](tests/end_to_end/return-detection/read-fncall-out.c)
- [tests/end_to_end/switch-with-if/irix-o2-out.c](tests/end_to_end/switch-with-if/irix-o2-out.c)
- [tests/end_to_end/switch/irix-g-out.c](tests/end_to_end/switch/irix-g-out.c)
- [tests/end_to_end/switch/irix-o2-andor-out.c](tests/end_to_end/switch/irix-o2-andor-out.c)
- [tests/end_to_end/switch/irix-o2-out.c](tests/end_to_end/switch/irix-o2-out.c)
- [tests/end_to_end/unreachable-return/irix-g-out.c](tests/end_to_end/unreachable-return/irix-g-out.c)
- [tests/end_to_end/unreachable-return/irix-o2-out.c](tests/end_to_end/unreachable-return/irix-o2-out.c)

</details>



## Purpose and Scope

Control Flow Tests validate m2c's ability to reconstruct high-level control flow constructs (if/else, switch, loops) from assembly code. These tests ensure that the decompiler correctly identifies basic blocks, control flow edges, and structural patterns to generate readable C code with appropriate control flow statements.

This page covers tests specifically focused on control flow constructs. For tests covering type inference and memory operations, see [Type and Memory Tests](#5.2.2). For arithmetic and bitwise operations, see [Arithmetic and Operations Tests](#5.2.4).

## Test Structure

Control flow tests are organized under `tests/end_to_end/` with each subdirectory containing a specific control flow scenario. Each test consists of:

| Component | Description | Example |
|-----------|-------------|---------|
| Input assembly | `.s` file with target assembly code | `switch.s` |
| Expected output | `-out.c` files for different configurations | `irix-o2-out.c`, `irix-g-out.c` |
| Original source | Optional `.c` file showing source that generated the assembly | `switch.c` |
| Context files | Optional `.h` files providing type information | `switch.h` |

Test variants are created for different compiler optimizations and decompiler flags. The naming convention `<target>-<compiler>-<flags>-out.c` identifies each variant.

**Sources:** [tests/end_to_end/switch/](), [tests/end_to_end/loop/](), [tests/end_to_end/multi-switch/]()

## Test Categories

```mermaid
graph TD
    subgraph "Control Flow Test Categories"
        CF["Control Flow Tests<br/>(tests/end_to_end/)"]
        
        Switch["Switch Tests<br/>switch/, multi-switch/, switch-with-if/"]
        Loops["Loop Tests<br/>loop/, loop_nested/, loop-selfassign-phi/"]
        Gotos["Goto Tests<br/>known_called_function/, unreachable-return/"]
        Complex["Complex Flow<br/>andor_assignment/, return-detection/"]
    end
    
    CF --> Switch
    CF --> Loops
    CF --> Gotos
    CF --> Complex
    
    Switch --> SwitchBasic["Basic switch statements"]
    Switch --> SwitchFallthrough["Fallthrough cases"]
    Switch --> SwitchIrregular["Irregular switches"]
    Switch --> SwitchNested["Switch with if statements"]
    
    Loops --> LoopSimple["Simple do-while loops"]
    Loops --> LoopNested["Nested loops"]
    Loops --> LoopInfinite["Infinite loops"]
    Loops --> LoopPhi["Self-assign phi nodes"]
    
    Gotos --> GotoLabel["Labeled gotos"]
    Gotos --> GotoUnreachable["Unreachable code"]
    Gotos --> GotoNonReducible["Non-reducible CFGs"]
    
    Complex --> ComplexAndOr["And/or short-circuit"]
    Complex --> ComplexReturn["Return detection"]
    Complex --> ComplexDuplicate["Duplicate return nodes"]
```

**Sources:** [tests/end_to_end/switch/](), [tests/end_to_end/loop/](), [tests/end_to_end/known_called_function/](), [tests/end_to_end/andor_assignment/]()

## Switch Statement Tests

Switch statement tests validate m2c's ability to recognize and reconstruct switch statements from compiler-generated jump tables and comparison sequences.

### Basic Switch Statements

The `switch/` directory contains tests for standard switch statement reconstruction. The test validates:
- Case label identification
- Fallthrough detection
- Default case handling
- Jump table reconstruction

[tests/end_to_end/switch/irix-o2-out.c:8-32]() demonstrates a typical reconstructed switch statement:

```c
switch (var_a0) {
case 0x1:
    return var_a0 * var_a0;
case 0x2:
    var_a0 -= 1;
    /* fallthrough */
case 0x3:
    return var_a0 * 2;
```

The decompiler correctly identifies:
- Individual case labels (0x1, 0x2, 0x3, etc.)
- Fallthrough behavior with explicit comments [tests/end_to_end/switch/irix-o2-out.c:13]()
- Multiple cases leading to the same code block [tests/end_to_end/switch/irix-o2-out.c:20-21]()
- Default case handling [tests/end_to_end/switch/irix-o2-out.c:26]()

**Sources:** [tests/end_to_end/switch/irix-o2-out.c](), [tests/end_to_end/switch/irix-g-out.c]()

### Multi-Switch and Irregular Patterns

The `multi-switch/` test validates complex switch patterns including:
- Irregular control flow within switch cases
- Switch statements with embedded if statements
- Cases that jump into the middle of other cases

[tests/end_to_end/multi-switch/irix-o2-out.c:7-49]() shows an irregular switch where:
- Cases have fallthrough to non-sequential cases
- If statements appear within switch cases [tests/end_to_end/multi-switch/irix-o2-out.c:36-44]()
- Multiple return paths create duplicate return nodes [tests/end_to_end/multi-switch/irix-o2-out.c:23,28,45]()

The comment `// irregular` [tests/end_to_end/multi-switch/irix-o2-out.c:7]() indicates m2c detected non-standard control flow.

**Sources:** [tests/end_to_end/multi-switch/irix-o2-out.c]()

### Switch with If Statements

The `switch-with-if/` test validates switch statements that contain if statements within their cases:

[tests/end_to_end/switch-with-if/irix-o2-out.c:4-22]() shows a switch where:
- Multiple cases share code [tests/end_to_end/switch-with-if/irix-o2-out.c:5-8]()
- If statements appear within case blocks [tests/end_to_end/switch-with-if/irix-o2-out.c:10-12]()
- Different cases have different if-else patterns [tests/end_to_end/switch-with-if/irix-o2-out.c:16-20]()

The file contains two distinct switch statements [tests/end_to_end/switch-with-if/irix-o2-out.c:4,23]() with comments distinguishing them (`/* switch 1 */`, `/* switch 2 */`).

**Sources:** [tests/end_to_end/switch-with-if/irix-o2-out.c]()

### Switch Test Variants

```mermaid
graph LR
    subgraph "Switch Test Variants"
        TestDir["switch/ directory"]
        
        O2["irix-o2-out.c<br/>-O2 optimization"]
        G["irix-g-out.c<br/>-g debug build"]
        AndOr["irix-o2-andor-out.c<br/>--andor-detection flag"]
    end
    
    TestDir --> O2
    TestDir --> G
    TestDir --> AndOr
    
    O2 --> Features1["Jump table optimization<br/>Branch merging<br/>Dead code elimination"]
    G --> Features2["Simpler control flow<br/>More straightforward branches"]
    AndOr --> Features3["Same as O2<br/>with and/or enabled"]
```

**Sources:** [tests/end_to_end/switch/]()

## Loop Tests

Loop tests validate m2c's ability to reconstruct various loop constructs from assembly code.

### Simple Loops

The `loop/` test validates basic loop reconstruction:

[tests/end_to_end/loop/irix-o2-out.c:8-32]() demonstrates:
- Outer conditional check [tests/end_to_end/loop/irix-o2-out.c:8]()
- Do-while loop with unrolling [tests/end_to_end/loop/irix-o2-out.c:12-16]()
- Nested conditional within loop [tests/end_to_end/loop/irix-o2-out.c:17-19]()
- Inner loop with different unrolling [tests/end_to_end/loop/irix-o2-out.c:23-30]()

The test includes loop unrolling optimizations where the compiler generated separate code paths for handling loop remainder (modulo operations) and main loop body.

**Sources:** [tests/end_to_end/loop/irix-o2-out.c]()

### Nested Loops

The `loop_nested/` test validates nested loop reconstruction with complex induction variables:

[tests/end_to_end/loop_nested/irix-o2-out.c:15-49]() shows:
- Outer loop [tests/end_to_end/loop_nested/irix-o2-out.c:16-49]()
- Inner loop with unrolling [tests/end_to_end/loop_nested/irix-o2-out.c:18-46]()
- Multiple induction variables [tests/end_to_end/loop_nested/irix-o2-out.c:34-44]()
- Loop unrolling by factor of 4

The decompiler tracks multiple parallel induction variables (`var_a2_2`, `var_a3_2`, `var_t0`, `var_t1`) and reconstructs their relationships.

**Sources:** [tests/end_to_end/loop_nested/irix-o2-out.c]()

### Infinite Loops and Gotos

```mermaid
graph TD
    subgraph "Loop Control Flow Patterns"
        InfiniteLoop["Infinite Loop Pattern"]
        SelfAssign["Self-Assign Phi Pattern"]
        UnreachableReturn["Unreachable Return"]
    end
    
    InfiniteLoop --> Code1["loop_1:<br/>statements<br/>goto loop_1;"]
    SelfAssign --> Code2["loop_1:<br/>if (condition)<br/>  goto loop_1;<br/>var = func(var);<br/>goto loop_1;"]
    UnreachableReturn --> Code3["statement;<br/>loop_1:<br/>goto loop_1;<br/>/* no return */"]
    
    Code1 --> Test1["known_called_function/"]
    Code1 --> Test2["unreachable-return/"]
    Code2 --> Test3["loop-selfassign-phi/"]
```

#### Infinite Loops

[tests/end_to_end/known_called_function/irix-o2-out.c:4-8]() demonstrates infinite loop reconstruction:
- Label declaration [tests/end_to_end/known_called_function/irix-o2-out.c:5]()
- Function call within loop
- Unconditional jump back to start [tests/end_to_end/known_called_function/irix-o2-out.c:7]()

The decompiler recognizes that the function never returns and generates a goto-based infinite loop.

**Sources:** [tests/end_to_end/known_called_function/irix-o2-out.c](), [tests/end_to_end/known_called_function/irix-g-out.c]()

#### Self-Assign Phi Loops

[tests/end_to_end/loop-selfassign-phi/irix-o2-out.c:3-13]() shows a loop with self-assigning phi nodes:
- Variable persists across loop iterations [tests/end_to_end/loop-selfassign-phi/irix-o2-out.c:4,6]()
- Conditional within loop [tests/end_to_end/loop-selfassign-phi/irix-o2-out.c:8-10]()
- Variable reassignment before next iteration [tests/end_to_end/loop-selfassign-phi/irix-o2-out.c:11]()

The simpler `-g` variant [tests/end_to_end/loop-selfassign-phi/irix-g-out.c:3-9]() shows the same pattern with the argument variable directly modified.

**Sources:** [tests/end_to_end/loop-selfassign-phi/irix-o2-out.c](), [tests/end_to_end/loop-selfassign-phi/irix-g-out.c]()

#### Unreachable Return

[tests/end_to_end/unreachable-return/irix-o2-out.c:3-7]() demonstrates handling of functions with unreachable returns:
- Statement before loop [tests/end_to_end/unreachable-return/irix-o2-out.c:4]()
- Infinite loop preventing return
- No explicit return statement

The decompiler correctly identifies that the function never returns due to the infinite loop.

**Sources:** [tests/end_to_end/unreachable-return/irix-o2-out.c](), [tests/end_to_end/unreachable-return/irix-g-out.c]()

## Complex Control Flow Patterns

### And/Or Short-Circuit Evaluation

The `andor_assignment/` test validates reconstruction of complex boolean expressions with short-circuit evaluation:

[tests/end_to_end/andor_assignment/irix-o2-noandor-out.c:3-98]() shows:
- Nested if statements representing short-circuit logic [tests/end_to_end/andor_assignment/irix-o2-noandor-out.c:26-48]()
- Multiple conditional paths with gotos [tests/end_to_end/andor_assignment/irix-o2-noandor-out.c:33,40,43]()
- Do-while loops within conditional blocks [tests/end_to_end/andor_assignment/irix-o2-noandor-out.c:60-63,78-81]()

The `-noandor` suffix indicates the `--no-andor-detection` flag was used, forcing the decompiler to output explicit control flow instead of reconstructing boolean operators.

**Sources:** [tests/end_to_end/andor_assignment/irix-o2-noandor-out.c]()

### Non-Reducible Control Flow Graphs

```mermaid
graph TD
    subgraph "Non-Reducible CFG Handling"
        Detect["Detection Phase"]
        Fallback["Fallback to Gotos"]
        Output["Output Generation"]
    end
    
    Detect --> Check["if_statements.py checks<br/>for reducibility"]
    Check --> Result1["Reducible: Structured output"]
    Check --> Result2["Non-reducible: Goto mode"]
    
    Result2 --> Fallback
    Fallback --> Comment["/* Flowgraph is not reducible,<br/>falling back to gotos-only mode. */"]
    
    Comment --> Output
    Output --> GotoStyle["Label-based control flow<br/>with goto statements"]
```

[tests/end_to_end/return-detection/floats-out.c:3-22]() demonstrates non-reducible CFG handling:
- Warning comment [tests/end_to_end/return-detection/floats-out.c:6]()
- Labeled blocks [tests/end_to_end/return-detection/floats-out.c:5,12,18]()
- Goto statements for control flow [tests/end_to_end/return-detection/floats-out.c:9,13,19]()

Similar pattern in [tests/end_to_end/return-detection/read-fncall-out.c:3-19]() for void functions.

**Sources:** [tests/end_to_end/return-detection/floats-out.c](), [tests/end_to_end/return-detection/read-fncall-out.c]()

## Test Validation Approach

Control flow tests validate correctness by comparing decompiled output against expected output files. The testing framework:

1. Runs m2c on the assembly input
2. Compares output against the expected `-out.c` file
3. Checks for exact match (including whitespace and comments)

```mermaid
graph LR
    subgraph "Test Execution Flow"
        Input["Input Assembly<br/>.s file"]
        Run["m2c.main.run()"]
        Expected["Expected Output<br/>*-out.c file"]
        Compare["difflib.unified_diff"]
        Result["Pass/Fail/Skip"]
    end
    
    Input --> Run
    Run --> Output["Actual Output"]
    Output --> Compare
    Expected --> Compare
    Compare --> Result
    
    Result --> Pass["Pass: Exact match"]
    Result --> Fail["Fail: Differences found"]
    Result --> Skip["Skip: Missing expected"]
```

Comments in expected output files provide important context:

| Comment Pattern | Meaning | Example |
|----------------|---------|---------|
| `/* fallthrough */` | Case falls through to next | [tests/end_to_end/switch/irix-o2-out.c:13]() |
| `/* Duplicate return node #N */` | Multiple return paths merged | [tests/end_to_end/switch/irix-o2-out.c:23]() |
| `/* switch N */` | Multiple switches distinguished | [tests/end_to_end/switch-with-if/irix-o2-out.c:4]() |
| `// irregular` | Non-standard switch structure | [tests/end_to_end/multi-switch/irix-o2-out.c:7]() |
| `/* Flowgraph is not reducible */` | Goto-only mode activated | [tests/end_to_end/return-detection/floats-out.c:6]() |

**Sources:** [tests/end_to_end/switch/irix-o2-out.c](), [tests/end_to_end/multi-switch/irix-o2-out.c](), [tests/end_to_end/return-detection/floats-out.c]()

## Key Test Files and Their Purpose

| Test Directory | Primary Focus | Key Validation |
|----------------|---------------|----------------|
| `switch/` | Basic switch reconstruction | Jump tables, case labels, fallthrough |
| `multi-switch/` | Complex switch patterns | Irregular control flow, embedded if statements |
| `switch-with-if/` | Switch-if interaction | Mixed control structures |
| `loop/` | Simple loops | Do-while, loop unrolling |
| `loop_nested/` | Nested loops | Multiple induction variables, unrolling |
| `loop-selfassign-phi/` | Phi node loops | Self-modifying loop variables |
| `known_called_function/` | Infinite loops | Loop without exit condition |
| `unreachable-return/` | Unreachable code | Dead code after infinite loop |
| `andor_assignment/` | Boolean short-circuit | Complex conditional logic |
| `return-detection/` | Non-reducible CFGs | Goto-based control flow |

**Sources:** [tests/end_to_end/]()

---

# Page: Type and Memory Tests

# Type and Memory Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/array-access/irix-g.s](tests/end_to_end/array-access/irix-g.s)
- [tests/end_to_end/array-access/irix-o2.s](tests/end_to_end/array-access/irix-o2.s)
- [tests/end_to_end/array-access/orig.c](tests/end_to_end/array-access/orig.c)
- [tests/end_to_end/arrays/irix-g-out.c](tests/end_to_end/arrays/irix-g-out.c)
- [tests/end_to_end/arrays/irix-o2-out.c](tests/end_to_end/arrays/irix-o2-out.c)
- [tests/end_to_end/complicated_context/irix-o2-typemap-out.c](tests/end_to_end/complicated_context/irix-o2-typemap-out.c)
- [tests/end_to_end/complicated_context/orig.c](tests/end_to_end/complicated_context/orig.c)
- [tests/end_to_end/function-pointer/irix-g-out.c](tests/end_to_end/function-pointer/irix-g-out.c)
- [tests/end_to_end/large-struct-offset/irix-g-out.c](tests/end_to_end/large-struct-offset/irix-g-out.c)
- [tests/end_to_end/large-struct-offset/irix-o2-out.c](tests/end_to_end/large-struct-offset/irix-o2-out.c)
- [tests/end_to_end/load-types/irix-g-out.c](tests/end_to_end/load-types/irix-g-out.c)
- [tests/end_to_end/load-types/irix-o2-out.c](tests/end_to_end/load-types/irix-o2-out.c)
- [tests/end_to_end/lwl/irix-g-out.c](tests/end_to_end/lwl/irix-g-out.c)
- [tests/end_to_end/lwl/irix-o2-out.c](tests/end_to_end/lwl/irix-o2-out.c)
- [tests/end_to_end/premature_returns_none/irix-g-out.c](tests/end_to_end/premature_returns_none/irix-g-out.c)

</details>



## Purpose and Scope

This page documents the end-to-end tests that validate m2c's handling of type casting, struct field access, array operations, and memory alignment. These tests ensure that the decompiler correctly infers types from assembly, respects memory layouts, and generates properly typed C code.

For information about control flow tests (loops, switches, conditionals), see [5.2.1](#5.2.1). For floating-point specific tests, see [5.2.3](#5.2.3). For arithmetic and bitwise operation tests, see [5.2.4](#5.2.4).

## Overview of Type and Memory Testing

Type and memory tests validate m2c's ability to:
- Parse complex C type definitions from context files
- Infer struct field accesses from assembly offsets
- Handle aligned and unaligned memory operations
- Correctly represent array indexing patterns
- Preserve type information through pointer arithmetic
- Generate proper cast expressions

```mermaid
graph TB
    subgraph "Test Categories"
        TypeParsing["Complex Type Parsing<br/>complicated_context/"]
        MemAccess["Memory Access<br/>lwl/, load-types/"]
        ArrayOps["Array Operations<br/>arrays/, array-access/"]
        LargeOffsets["Large Offsets<br/>large-struct-offset/"]
        FuncPtrs["Function Pointers<br/>function-pointer/"]
    end
    
    subgraph "Validation Targets"
        TypeInference["Type Inference<br/>c_types.py + types.py"]
        StructAccess["Struct Field Resolution<br/>Type.get_field()"]
        MemoryOps["Memory Operation Types<br/>translate.py"]
        ArrayIndex["Array Indexing<br/>Expression evaluation"]
    end
    
    TypeParsing --> TypeInference
    TypeParsing --> StructAccess
    MemAccess --> MemoryOps
    MemAccess --> TypeInference
    ArrayOps --> ArrayIndex
    ArrayOps --> StructAccess
    LargeOffsets --> StructAccess
    FuncPtrs --> TypeInference
    
    style TypeParsing fill:#f9f9f9
    style MemAccess fill:#f9f9f9
    style ArrayOps fill:#f9f9f9
```

**Sources:** [tests/end_to_end/complicated_context/](), [tests/end_to_end/lwl/](), [tests/end_to_end/arrays/](), [tests/end_to_end/load-types/]()

## Complex Type Parsing Tests

The `complicated_context` test validates m2c's ability to parse and represent complex C type definitions from context files. This test exercises the `build_typemap()` function in `c_types.py` and validates the internal type representation in `types.py`.

### Type Categories Tested

| Category | Examples | Test File Location |
|----------|----------|-------------------|
| Basic types | `int`, `float`, `long long` | [tests/end_to_end/complicated_context/orig.c:1-2]() |
| Typedefs | `typedef int Int;` | [tests/end_to_end/complicated_context/orig.c:13-14]() |
| Structs | Nested, anonymous, forward declarations | [tests/end_to_end/complicated_context/orig.c:33-107]() |
| Unions | Named and anonymous | [tests/end_to_end/complicated_context/orig.c:8-11,49-52]() |
| Enums | Named and anonymous | [tests/end_to_end/complicated_context/orig.c:16-23,40-42]() |
| Bitfields | Various bit widths | [tests/end_to_end/complicated_context/orig.c:25-31]() |
| Arrays | Multi-dimensional, with arithmetic | [tests/end_to_end/complicated_context/orig.c:56-106]() |
| Function pointers | Parameter and return types | [tests/end_to_end/complicated_context/orig.c:6,119]() |

### Array Size Arithmetic Validation

The `complicated_context` test includes extensive validation of constant expression evaluation in array sizes, testing operators like:
- Arithmetic: `+`, `-`, `*`, `/`, `%`
- Bitwise: `<<`, `>>`, `&`, `|`, `^`, `~`
- Logical: `&&`, `||`, `!`
- Comparison: `<`, `>`, `<=`, `>=`, `==`, `!=`
- Ternary: `condition ? true_val : false_val`
- Special: `sizeof`, `_Alignof`, casts

```mermaid
graph LR
    subgraph "Array Size Expressions"
        ArithExpr["char array_arithmetic_10[16 + 5 / 2]"]
        BitwiseExpr["char array_arithmetic_30[16 + (5 ^ 3)]"]
        LogicalExpr["char array_arithmetic_20[16 + (1 && 1)]"]
        SizeofExpr["char array_arithmetic_36[16 + sizeof(s32)]"]
    end
    
    subgraph "pycparser Processing"
        ParseAST["Parse C AST"]
        EvalExpr["Evaluate constant expr"]
        ComputeSize["Compute array size"]
    end
    
    ArithExpr --> ParseAST
    BitwiseExpr --> ParseAST
    LogicalExpr --> ParseAST
    SizeofExpr --> ParseAST
    ParseAST --> EvalExpr
    EvalExpr --> ComputeSize
    
    subgraph "Expected Output"
        Out1["0x77: size 18"]
        Out2["0x1d3: size 22"]
        Out3["0x128: size 17"]
        Out4["0x247: size 20"]
    end
    
    ComputeSize --> Out1
    ComputeSize --> Out2
    ComputeSize --> Out3
    ComputeSize --> Out4
```

**Sources:** [tests/end_to_end/complicated_context/orig.c:56-96](), [tests/end_to_end/complicated_context/irix-o2-typemap-out.c:30-69]()

### Struct Layout Validation

The test validates that m2c correctly computes struct layouts including:
- Field alignment requirements
- Anonymous struct/union members
- Nested struct arrays
- Bitfield packing

Example from the expected output showing field offsets:

```
SomeStruct: size 0x330, align 8
  0x0: int_field (Int)
  0x4: float_field (float)
  0x8: pointer_field (void *)
  0x10: data_field (union SomeUnion)
  0x18: enum_field (enum SomeEnum)
  ...
  0x2e5: char_array (char [2])
  0x2e8: int_array (int [2])
  0x2f0: sub_array (struct {...} [2])
  0x310: multidim_array (int [2][3])
```

**Sources:** [tests/end_to_end/complicated_context/irix-o2-typemap-out.c:18-83]()

## Unaligned Memory Access Tests

The `lwl` test validates m2c's handling of unaligned memory operations, which occur when MIPS `lwl`/`lwr` instructions (load word left/right) or similar unaligned access patterns are used.

### Unaligned Access Patterns

```mermaid
graph TB
    subgraph "Assembly Patterns"
        LWL["lwl instruction<br/>Load partial word"]
        LWR["lwr instruction<br/>Load remaining bytes"]
        Combined["Combined lwl+lwr<br/>Full unaligned load"]
    end
    
    subgraph "Decompiled Output"
        UnalignedCast["(unaligned s32) expr"]
        PartialCast["(first N bytes) expr"]
        RegularCast["(s32) expr"]
    end
    
    subgraph "Type System"
        UnalignedType["Type with<br/>unaligned flag"]
        PartialType["Type with<br/>partial_bytes count"]
    end
    
    LWL --> PartialCast
    LWR --> RegularCast
    Combined --> UnalignedCast
    
    UnalignedCast --> UnalignedType
    PartialCast --> PartialType
```

**Sources:** [tests/end_to_end/lwl/irix-g-out.c:13-19](), [tests/end_to_end/lwl/irix-o2-out.c:13-19]()

### Test Case Examples

The test demonstrates three types of unaligned operations:

1. **Partial byte copy**: `sp18.unk4 = (first 3 bytes) D_400150.unk4;`
   - Only 3 bytes are copied instead of full word
   - Generated from `lwl` without corresponding `lwr`

2. **Unaligned load/store**: `D_410161 = (unaligned s32) D_410169;`
   - Full 4-byte value but from unaligned address
   - Generated from `lwl`+`lwr` combination

3. **Unaligned struct field access**: `D_410170.unk0 = (unaligned s32) D_410160.unk0;`
   - Struct field accessed without proper alignment
   - Indicates struct itself may be misaligned or packed

**Sources:** [tests/end_to_end/lwl/irix-g-out.c:10-20]()

## Load Type Tests

The `load-types` test validates that m2c correctly preserves type information when loading values of different sizes and signedness from memory.

### Type-Preserving Loads

| Load Size | Signed Type | Unsigned Type | Expected Cast |
|-----------|-------------|---------------|---------------|
| 1 byte | `s8` | `u8` | `(s32)` or `(u32)` |
| 2 bytes | `s16` | `u16` | `(s32)` or `(u32)` |
| 4 bytes | `s32` | `u32` | No cast needed |

```mermaid
graph LR
    subgraph "Source Variables"
        D_410110["D_410110 (s8)"]
        D_410111["D_410111 (u8)"]
        D_410112["D_410112 (s16)"]
        D_410114["D_410114 (u16)"]
        D_410118["D_410118 (s32)"]
    end
    
    subgraph "Load Instructions"
        LB["lb (load byte)"]
        LBU["lbu (load byte unsigned)"]
        LH["lh (load halfword)"]
        LHU["lhu (load halfword unsigned)"]
        LW["lw (load word)"]
    end
    
    subgraph "Target Fields"
        Target["D_410120.unk0-14<br/>(s32 fields)"]
    end
    
    D_410110 --> LB
    D_410111 --> LBU
    D_410112 --> LH
    D_410114 --> LHU
    D_410118 --> LW
    
    LB --> Target
    LBU --> Target
    LH --> Target
    LHU --> Target
    LW --> Target
```

The test ensures that signed loads use sign extension (generated as `(s32) source`) while unsigned loads use zero extension.

**Sources:** [tests/end_to_end/load-types/irix-o2-out.c:9-16](), [tests/end_to_end/load-types/irix-g-out.c:9-16]()

## Array Access Tests

The `arrays` and `array-access` tests validate m2c's ability to recognize and decompile various array access patterns, including pointer arithmetic, multidimensional arrays, and array-of-structs access.

### Array Access Pattern Recognition

```mermaid
graph TB
    subgraph "Assembly Patterns"
        ScaleIndex["Scaled index<br/>sll + addu"]
        DirectOffset["Direct offset<br/>constant + base"]
        ComplexCalc["Complex calculation<br/>multiple operations"]
    end
    
    subgraph "Decompiled Forms"
        ArraySub["array[index]"]
        StructArray["array[index].field"]
        MultiDim["array[i][j]"]
        PtrArith["*(ptr + offset)"]
        Ampersand["&array[index]"]
    end
    
    subgraph "Type Information"
        ElemType["Element type"]
        ElemSize["Element size"]
        FieldOffset["Field offset"]
    end
    
    ScaleIndex --> ArraySub
    ScaleIndex --> StructArray
    DirectOffset --> ArraySub
    ComplexCalc --> MultiDim
    
    ArraySub --> ElemType
    StructArray --> FieldOffset
    MultiDim --> ElemSize
    
    style ArraySub fill:#f9f9f9
    style StructArray fill:#f9f9f9
    style MultiDim fill:#f9f9f9
```

**Sources:** [tests/end_to_end/array-access/orig.c:14-22](), [tests/end_to_end/array-access/irix-g.s:6-38]()

### Test Cases

The `array-access` test validates:

1. **Simple array access**: `a->array[b]`
   - Assembly: `sll $t6, $a1, 2` (scale by 4 for int*)
   - Assembly: `addu $t7, $a0, $t6` (add to base)
   - Assembly: `lw $t8, 4($t7)` (load with offset)

2. **Array element address**: `&a->array[b]`
   - Similar scaling but final value is address, not contents
   - Decompiled as `addiu` result without dereference

3. **Struct array field access**: `a->array2[b].x`
   - Assembly: `sll $t5, $a1, 3` (scale by 8 for struct size)
   - Assembly: `lw $t4, 0x30($t3)` (add field offset)

4. **Multi-level array indexing**: `a[b].y`
   - Assembly: `sll $t8, $a1, 7` (scale by 128 for full struct)
   - Assembly: `lw $t0, 0x7c($t9)` (access field y)

5. **Constant array access**: `a->array2[3].x`
   - Compiler optimizes to direct offset: `lw $t1, 0x48($a0)`
   - m2c preserves the optimization

**Sources:** [tests/end_to_end/array-access/orig.c:14-22](), [tests/end_to_end/array-access/irix-o2.s:6-28]()

## Large Struct Offset Tests

The `large-struct-offset` test validates that m2c correctly handles struct field accesses with very large offsets (greater than 16-bit immediate range).

### Large Offset Handling

When struct offsets exceed 16-bit signed immediate values (~32KB), MIPS compilers use `lui`/`ori` or `addiu` chains to build the offset:

```mermaid
graph LR
    subgraph "Assembly Pattern"
        LUI["lui $at, hi(offset)"]
        ADDU["addu $at, $at, base"]
        LW["lw reg, lo(offset)($at)"]
    end
    
    subgraph "Type System"
        FieldLookup["Type.get_field(0x12348)"]
        FieldPath["Return field path"]
    end
    
    subgraph "Decompiled Output"
        FieldAccess["arg0->unk12348"]
        PtrArith["arg0 + 0x12348"]
    end
    
    LUI --> ADDU
    ADDU --> LW
    LW --> FieldLookup
    FieldLookup --> FieldPath
    FieldPath --> FieldAccess
    FieldPath --> PtrArith
```

The test ensures that:
- Offsets like `0x12348` (74568 bytes) are correctly computed
- Field access is generated as `arg0->unk12348` when no context is available
- Pointer arithmetic `arg0 + 0x12348` is correctly represented

**Sources:** [tests/end_to_end/large-struct-offset/irix-g-out.c:3-6](), [tests/end_to_end/large-struct-offset/irix-o2-out.c:3-6]()

## Function Pointer Tests

The `function-pointer` test validates m2c's ability to infer and preserve function pointer types.

```mermaid
graph TB
    subgraph "Assembly Pattern"
        LoadFunc["Load function address"]
        CallIndirect["jalr (indirect call)"]
        SaveRA["Save/restore $ra"]
    end
    
    subgraph "Type Inference"
        InferSig["Infer function signature<br/>from arguments/return"]
        CreateType["Create function pointer type"]
    end
    
    subgraph "Decompiled Form"
        FuncPtr["s32 (*arg0)(s32)"]
        Call["arg0(arg1)"]
    end
    
    CallIndirect --> InferSig
    LoadFunc --> InferSig
    InferSig --> CreateType
    CreateType --> FuncPtr
    FuncPtr --> Call
```

The test validates that:
- Function pointer parameters are correctly typed: `s32 (*arg0)(s32)`
- Indirect calls through function pointers are decompiled: `arg0(arg1)`
- Return types are preserved: `return arg0(arg1) + 1;`

**Sources:** [tests/end_to_end/function-pointer/irix-g-out.c:1-3]()

## Test Structure and Validation

### Test File Organization

Each type/memory test typically consists of:

| File Type | Purpose | Example |
|-----------|---------|---------|
| `orig.c` | Original C source with type definitions | [tests/end_to_end/complicated_context/orig.c]() |
| `*.s` | Assembly generated by target compiler | [tests/end_to_end/array-access/irix-g.s]() |
| `*-out.c` | Expected decompiled output | [tests/end_to_end/lwl/irix-o2-out.c]() |
| `*-typemap-out.c` | Expected type map dump (if applicable) | [tests/end_to_end/complicated_context/irix-o2-typemap-out.c]() |

### Validation Points

Type and memory tests validate:

1. **Type parsing accuracy**: All type definitions from context files are correctly parsed and stored in the `TypeMap`

2. **Struct field resolution**: Given an offset, `Type.get_field()` returns the correct field path

3. **Type casting preservation**: Necessary casts (sign extension, alignment, partial access) are included in output

4. **Array indexing patterns**: Various array access patterns are recognized and decompiled to idiomatic C

5. **Memory alignment**: Unaligned access is explicitly marked with casts like `(unaligned s32)`

6. **Pointer arithmetic**: Offset calculations are converted to proper array subscripts or pointer arithmetic

7. **Function pointer types**: Indirect calls preserve parameter and return types

**Sources:** [tests/end_to_end/complicated_context/](), [tests/end_to_end/lwl/](), [tests/end_to_end/array-access/]()

## Key Implementation Details

### Type System Components

The type and memory tests exercise these key components:

| Component | File | Responsibility |
|-----------|------|----------------|
| `build_typemap()` | [m2c/c_types.py]() | Parse C headers, build `TypeMap` |
| `TypePool` | [m2c/types.py]() | Manage struct definitions |
| `Type.get_field()` | [m2c/types.py]() | Resolve offset to field path |
| `Type.unify()` | [m2c/types.py]() | Type unification algorithm |
| `handle_load()` | [m2c/translate.py]() | Generate typed load expressions |
| `handle_store()` | [m2c/translate.py]() | Generate typed store expressions |

### Type Inference Flow

```mermaid
graph TD
    ParseContext["Parse context.c<br/>build_typemap()"]
    ParseAsm["Parse assembly<br/>Instructions"]
    CreateGraph["Build flow graph<br/>Basic blocks"]
    
    InitTypes["Initialize types<br/>Registers, stack"]
    TranslateInstr["Translate instructions<br/>to IR"]
    InferTypes["Infer types<br/>Type.unify()"]
    
    ResolveFields["Resolve field accesses<br/>Type.get_field()"]
    GenCode["Generate C code<br/>with casts"]
    
    ParseContext --> InitTypes
    ParseAsm --> CreateGraph
    CreateGraph --> InitTypes
    InitTypes --> TranslateInstr
    TranslateInstr --> InferTypes
    InferTypes --> ResolveFields
    ResolveFields --> GenCode
    
    style ParseContext fill:#f9f9f9
    style InferTypes fill:#f9f9f9
    style ResolveFields fill:#f9f9f9
```

**Sources:** [m2c/c_types.py](), [m2c/types.py](), [m2c/translate.py]()

---

# Page: Floating Point Tests

# Floating Point Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/doubles/irix-g-mips1-out.c](tests/end_to_end/doubles/irix-g-mips1-out.c)
- [tests/end_to_end/doubles/irix-g-out.c](tests/end_to_end/doubles/irix-g-out.c)
- [tests/end_to_end/doubles/irix-o2-mips1-out.c](tests/end_to_end/doubles/irix-o2-mips1-out.c)
- [tests/end_to_end/doubles/irix-o2-out.c](tests/end_to_end/doubles/irix-o2-out.c)
- [tests/end_to_end/int-float-doublelit/irix-g-out.c](tests/end_to_end/int-float-doublelit/irix-g-out.c)
- [tests/end_to_end/int-float/irix-g-out.c](tests/end_to_end/int-float/irix-g-out.c)
- [tests/end_to_end/sqrt/irix-g-out.c](tests/end_to_end/sqrt/irix-g-out.c)
- [tests/end_to_end/sqrt/irix-o2-out.c](tests/end_to_end/sqrt/irix-o2-out.c)

</details>



## Purpose and Scope

This page documents the end-to-end tests that validate m2c's handling of floating-point operations, type conversions, and compiler-specific floating-point representations. These tests ensure correct decompilation of single-precision (`f32`) and double-precision (`f64`) arithmetic, type punning operations, and architecture-specific floating-point handling.

For tests covering other arithmetic operations like integer division and bitwise operations, see [Arithmetic and Operations Tests](#5.2.4). For type system tests involving structs and pointers, see [Type and Memory Tests](#5.2.2).

## Overview

The floating-point tests are located in `tests/end_to_end/` and validate several critical aspects:

- **Double-precision arithmetic**: Operations on 64-bit floating-point values
- **Type conversions**: Casting between integer and floating-point types
- **Type punning**: Bitwise reinterpretation of floating-point values as integers
- **MIPS1 double handling**: The `GLUE_F64()` macro for architectures without 64-bit FP registers
- **Compiler-specific representations**: Differences between IRIX compiler optimization levels

```mermaid
graph TB
    subgraph "Test Categories"
        Doubles["doubles/<br/>Double-precision tests"]
        IntFloat["int-float/<br/>Type conversion tests"]
        IntFloatDouble["int-float-doublelit/<br/>Double literal tests"]
        Sqrt["sqrt/<br/>Fast inverse sqrt"]
    end
    
    subgraph "Key Concepts Tested"
        TypePunning["Type Punning<br/>(bitwise f32/s32)"]
        Glue["GLUE_F64<br/>MIPS1 double handling"]
        Conversions["Type Conversions<br/>(f32)(f64)(s32)"]
        Literals["Floating Literals<br/>1.5f, 7.0, 5.0"]
    end
    
    subgraph "Compiler Variants"
        O2["irix-o2<br/>Optimized"]
        G["irix-g<br/>Debug"]
        O2Mips1["irix-o2-mips1<br/>MIPS1 target"]
        GMips1["irix-g-mips1<br/>MIPS1 debug"]
    end
    
    Doubles --> Glue
    Doubles --> Conversions
    Doubles --> Literals
    
    Sqrt --> TypePunning
    
    IntFloat --> Conversions
    IntFloatDouble --> Conversions
    IntFloatDouble --> Literals
    
    Doubles --> O2
    Doubles --> G
    Doubles --> O2Mips1
    Doubles --> GMips1
    
    Sqrt --> O2
    Sqrt --> G
    
    IntFloat --> G
    IntFloatDouble --> G
```

**Sources:** [tests/end_to_end/doubles/](), [tests/end_to_end/sqrt/](), [tests/end_to_end/int-float/](), [tests/end_to_end/int-float-doublelit/]()

## Test Categories

### Double-Precision Tests

The `doubles/` directory contains tests for 64-bit floating-point operations. These tests validate complex arithmetic expressions, comparisons, and compiler-specific double handling.

| Test File Pattern | Purpose |
|-------------------|---------|
| `irix-o2-out.c` | Standard MIPS with 64-bit FP registers |
| `irix-o2-mips1-out.c` | MIPS1 without 64-bit FP registers |
| `irix-g-out.c` | Debug mode with minimal optimization |
| `irix-g-mips1-out.c` | MIPS1 debug mode |

**Key Features Tested:**
- Double-precision arithmetic: `arg0 * arg0`, `arg0 / arg4`, `temp_f0 - 7.0`
- Integer-to-double conversion: `(f64) arg2 * arg0`
- Double comparisons: `temp_f0 < arg4`, `temp_f0 == arg4`, `temp_f0 > 9.0`
- Global double variables: `extern f64 D_410150`

**Sources:** [tests/end_to_end/doubles/irix-o2-out.c](), [tests/end_to_end/doubles/irix-o2-mips1-out.c](), [tests/end_to_end/doubles/irix-g-out.c](), [tests/end_to_end/doubles/irix-g-mips1-out.c]()

### Type Conversion Tests

The `int-float/` and `int-float-doublelit/` directories test conversions between integer and floating-point types.

```mermaid
graph LR
    subgraph "Type Conversion Patterns"
        IntToFloat["(f32) arg1<br/>Integer to float"]
        FloatToInt["(s32) arg0<br/>Float to integer"]
        FloatToDouble["(f64) arg2<br/>Float to double promotion"]
        DoubleToFloat["(f32) ((f64) arg2 + 5.0)<br/>Double literal arithmetic"]
        IntArithToFloat["(f32) (arg3 + 3)<br/>Integer arithmetic to float"]
    end
    
    IntToFloat --> FloatArith["Floating-point arithmetic"]
    FloatToInt --> IntStorage["Integer storage"]
    FloatToDouble --> DoubleArith["Double-precision ops"]
    DoubleToFloat --> FloatStorage["Float storage"]
    IntArithToFloat --> FloatArith
```

**Sources:** [tests/end_to_end/int-float/irix-g-out.c:1-9](), [tests/end_to_end/int-float-doublelit/irix-g-out.c:1-13]()

### Special Operations Tests

The `sqrt/` directory contains the famous fast inverse square root algorithm, which heavily uses type punning.

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c](), [tests/end_to_end/sqrt/irix-o2-out.c]()

## Key Decompilation Concepts

### GLUE_F64 Macro

On MIPS1 architectures, which lack 64-bit floating-point registers, doubles are stored in pairs of 32-bit registers. m2c uses the `GLUE_F64()` macro to represent this:

```c
// MIPS1 representation
GLUE_F64(phi_f3, 0U)
```

This construct appears when:
1. A double value is being constructed from two 32-bit parts
2. Only the high word is computed (low word is often zero)
3. The compiler is optimizing double operations on MIPS1

**Example from doubles test:**
```c
// Standard MIPS (64-bit FP registers)
D_410150 = 5.0;  // [tests/end_to_end/doubles/irix-o2-out.c:13]()

// MIPS1 (32-bit FP registers)
D_410150 = GLUE_F64(phi_f3, 0U);  // [tests/end_to_end/doubles/irix-o2-mips1-out.c:13]()
```

The `phi_f3` variable holds the high 32 bits of the double's IEEE 754 representation:
- `0x40140000U` = 5.0 (high word)
- `0x40180000U` = 6.0 (high word)

**Sources:** [tests/end_to_end/doubles/irix-o2-mips1-out.c:13-14](), [tests/end_to_end/doubles/irix-g-mips1-out.c:10-16]()

### Type Punning with Bitwise Casts

Type punning is the reinterpretation of a value's bit pattern as a different type. m2c represents this with `(bitwise TYPE)` casts:

```mermaid
graph TB
    subgraph "Type Punning in Fast Inverse Sqrt"
        FloatBits["Float value: sp4"]
        IntReinterpret["(bitwise s32) sp4<br/>Reinterpret as integer"]
        BitShift[">> 1<br/>Right shift bits"]
        MagicConst["0x5F3759DF -<br/>Magic constant"]
        BackToFloat["(bitwise f32) spC<br/>Reinterpret as float"]
    end
    
    FloatBits --> IntReinterpret
    IntReinterpret --> BitShift
    BitShift --> MagicConst
    MagicConst --> BackToFloat
```

**Example from sqrt test:**
```c
spC = 0x5F3759DF - ((bitwise s32) spC >> 1);  // [tests/end_to_end/sqrt/irix-g-out.c:11]()
sp4 = (1.5f - (sp8 * (bitwise f32) sp4 * (bitwise f32) sp4)) * (bitwise f32) sp4;  // [tests/end_to_end/sqrt/irix-g-out.c:13]()
```

The `(bitwise s32)` cast allows bit-level operations on the float's IEEE 754 representation, while `(bitwise f32)` converts back for arithmetic operations.

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c:11-13](), [tests/end_to_end/sqrt/irix-o2-out.c:7-9]()

### Floating-Point Literal Handling

m2c distinguishes between float and double literals based on the suffix:

| Literal | Type | Example Usage |
|---------|------|---------------|
| `1.5f` | `f32` (single-precision) | `sp0 = 1.5f;` |
| `5.0` | `f64` (double-precision) | `((f64) arg2 + 5.0)` |
| `0.0f` | `f32` zero | `arg2 += 0.0f;` |
| `0.0` | `f64` zero | `((f64) arg2 + 0.0)` |

The distinction matters for type conversions and compiler behavior:

```c
// Explicit double arithmetic, then cast to float
arg2 = (f32) ((f64) arg2 + 5.0);   // [tests/end_to_end/int-float-doublelit/irix-g-out.c:8]()

// Direct float arithmetic
arg2 += 0.0f;                       // [tests/end_to_end/int-float-doublelit/irix-g-out.c:10]()
```

**Sources:** [tests/end_to_end/int-float-doublelit/irix-g-out.c:8-11](), [tests/end_to_end/doubles/irix-o2-out.c:7]()

## Compiler-Specific Behaviors

### Debug vs. Optimized Code

Debug builds (`irix-g`) and optimized builds (`irix-o2`) produce different decompiled output:

**Debug Mode Characteristics:**
- More stack variables: `sp8`, `sp0` (compiler-managed)
- Explicit intermediate storage
- Comments indicating compiler management: `/* compiler-managed */`
- Less aggressive constant folding

**Optimized Mode Characteristics:**
- Fewer temporaries
- Direct constant usage
- More compact expressions

**Example comparison:**

```c
// irix-g (debug): Uses stack variable
sp0 = 1.5f;
sp4 = (sp0 - (sp8 * (bitwise f32) sp4 * (bitwise f32) sp4)) * (bitwise f32) sp4;
// [tests/end_to_end/sqrt/irix-g-out.c:7-13]()

// irix-o2 (optimized): Inline constant
sp4 = (1.5f - (arg0 * 0.5f * (bitwise f32) spC * (bitwise f32) spC)) * (bitwise f32) spC;
// [tests/end_to_end/sqrt/irix-o2-out.c:9]()
```

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c:1-15](), [tests/end_to_end/sqrt/irix-o2-out.c:1-10]()

### MIPS1 vs. Standard MIPS

The key difference is how doubles are represented:

```mermaid
graph LR
    subgraph "Standard MIPS (mips2+)"
        Direct["Direct assignment<br/>D_410150 = 5.0"]
        Return["Direct return<br/>return 5.0"]
    end
    
    subgraph "MIPS1"
        Split["Split registers<br/>phi_f3 = high word"]
        Glue["GLUE_F64(phi_f3, 0U)"]
        Assignment["D_410150 = GLUE_F64(...)"]
        ReturnGlue["return GLUE_F64(...)"]
    end
    
    Direct -.equivalent.-> Assignment
    Return -.equivalent.-> ReturnGlue
```

**Standard MIPS:**
```c
D_410180 = sp0;
return sp0;  // [tests/end_to_end/doubles/irix-g-out.c:14-15]()
```

**MIPS1:**
```c
D_4101B0 = (f64) sp0;
return (bitwise f64) sp0;  // [tests/end_to_end/doubles/irix-g-mips1-out.c:15-16]()
```

The MIPS1 version may also show:
- Explicit casts: `(f64) sp0`
- Bitwise interpretation: `(bitwise f64) sp0`
- Undefined symbols: `unksp4 = 0.0f` (low word of double)

**Sources:** [tests/end_to_end/doubles/irix-g-out.c:14-15](), [tests/end_to_end/doubles/irix-g-mips1-out.c:10-16](), [tests/end_to_end/doubles/irix-o2-mips1-out.c:13-18]()

## Notable Test Cases

### Fast Inverse Square Root

The `sqrt/` test case implements the famous Quake III inverse square root algorithm, which demonstrates:

1. **Type punning**: Converting float to int for bit manipulation
2. **Magic constant**: `0x5F3759DF` for initial approximation
3. **Newton-Raphson iteration**: Single iteration for refinement
4. **Mixed arithmetic**: Bitwise operations and floating-point math

**Complete algorithm structure:**
```c
sp0 = 1.5f;                                           // Constant for iteration
sp8 = arg0 * 0.5f;                                    // x * 0.5
spC = 0x5F3759DF - ((bitwise s32) sp4 >> 1);         // Magic bit hack
sp4 = (sp0 - (sp8 * (bitwise f32) sp4 * (bitwise f32) sp4)) * (bitwise f32) sp4;  // Newton iteration
// [tests/end_to_end/sqrt/irix-g-out.c:7-13]()
```

**Sources:** [tests/end_to_end/sqrt/irix-g-out.c:1-15](), [tests/end_to_end/sqrt/irix-o2-out.c:1-10]()

### Complex Double Expression

The `doubles/` test demonstrates a complex expression with multiple operations:

```c
temp_f0 = (((f64) arg2 * arg0) + (arg0 / arg4)) - 7.0;
// [tests/end_to_end/doubles/irix-o2-out.c:7]()
```

This single line tests:
- Integer to double conversion: `(f64) arg2`
- Double multiplication: `arg2 * arg0`
- Double division: `arg0 / arg4`
- Double addition and subtraction
- Operator precedence

**Sources:** [tests/end_to_end/doubles/irix-o2-out.c:7](), [tests/end_to_end/doubles/irix-g-out.c:7-8]()

### Multiple Conversion Paths

The `int-float-doublelit/` test shows different paths for adding constants:

```c
arg2 = (f32) ((f64) arg2 + 5.0);    // Via double
arg2 = (f32) ((f64) arg2 + 0.0);    // Via double (zero)
arg2 += 0.0f;                        // Direct float
arg2 = (f32) ((f64) arg2 + D_400180);  // Via double (global)
// [tests/end_to_end/int-float-doublelit/irix-g-out.c:8-11]()
```

This tests m2c's ability to:
- Recognize when double precision is used for float arithmetic
- Distinguish between float and double literals
- Handle global floating-point variables
- Represent explicit type conversions

**Sources:** [tests/end_to_end/int-float-doublelit/irix-g-out.c:8-12]()

## Test Structure

Each floating-point test follows the standard end-to-end test format:

1. **Source assembly**: Original `.s` file (not shown in provided files)
2. **Expected output**: Multiple `.c` files for different compiler configurations
3. **Validation**: m2c's output is compared against expected output using `run_tests.py`

The test names encode the compiler configuration:
- `irix-o2`: IRIX compiler with `-O2` optimization
- `irix-g`: IRIX compiler with `-g` (debug symbols)
- `mips1`: Target MIPS1 architecture (no 64-bit FP registers)

For more information on how these tests are executed and validated, see [Test Orchestration](#5.1).

**Sources:** [tests/end_to_end/doubles/](), [tests/end_to_end/sqrt/](), [tests/end_to_end/int-float/](), [tests/end_to_end/int-float-doublelit/]()

---

# Page: Arithmetic and Operations Tests

# Arithmetic and Operations Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/andor_assignment/irix-g-out.c](tests/end_to_end/andor_assignment/irix-g-out.c)
- [tests/end_to_end/andor_assignment/irix-g.s](tests/end_to_end/andor_assignment/irix-g.s)
- [tests/end_to_end/andor_assignment/irix-o2-out.c](tests/end_to_end/andor_assignment/irix-o2-out.c)
- [tests/end_to_end/andor_assignment/irix-o2.s](tests/end_to_end/andor_assignment/irix-o2.s)
- [tests/end_to_end/andor_assignment/orig.c](tests/end_to_end/andor_assignment/orig.c)
- [tests/end_to_end/gcc-division/gcc-o2-flags.txt](tests/end_to_end/gcc-division/gcc-o2-flags.txt)
- [tests/end_to_end/gcc-division/gcc-o2-out.c](tests/end_to_end/gcc-division/gcc-o2-out.c)
- [tests/end_to_end/gcc-division/gcc-o2.s](tests/end_to_end/gcc-division/gcc-o2.s)
- [tests/end_to_end/gcc-division/irix-g-flags.txt](tests/end_to_end/gcc-division/irix-g-flags.txt)
- [tests/end_to_end/gcc-division/irix-g-out.c](tests/end_to_end/gcc-division/irix-g-out.c)
- [tests/end_to_end/gcc-division/irix-g.s](tests/end_to_end/gcc-division/irix-g.s)
- [tests/end_to_end/gcc-division/irix-o2-flags.txt](tests/end_to_end/gcc-division/irix-o2-flags.txt)
- [tests/end_to_end/gcc-division/irix-o2-out.c](tests/end_to_end/gcc-division/irix-o2-out.c)
- [tests/end_to_end/gcc-division/irix-o2.s](tests/end_to_end/gcc-division/irix-o2.s)
- [tests/end_to_end/gcc-division/mwcc-o4p.s](tests/end_to_end/gcc-division/mwcc-o4p.s)
- [tests/end_to_end/gcc-division/orig.c](tests/end_to_end/gcc-division/orig.c)

</details>



This document describes the end-to-end tests that validate m2c's ability to decompile arithmetic operations and bitwise/logical operations. These tests focus on compiler optimizations for division, modulo, and complex boolean expressions with side effects.

For tests covering control flow constructs, see [Control Flow Tests](#5.2.1). For type-related tests, see [Type and Memory Tests](#5.2.2).

## Purpose and Scope

Arithmetic and operations tests verify that m2c correctly recognizes and decompiles:
- **Compiler-optimized division and modulo operations**: Compilers replace division by constants with multiplication by reciprocals, shifts, and adjustments. m2c must recognize these patterns and emit readable division/modulo expressions.
- **Short-circuit boolean evaluation**: Tests verify correct decompilation of `&&` and `||` operators with side effects.
- **Bitwise operations**: Tests cover bit manipulation patterns used in arithmetic optimization.

These tests are critical because arithmetic operations are rarely implemented as direct hardware instructions when optimization is enabled. The decompiler must reverse-engineer the optimization patterns to produce readable C code.

## Division and Modulo Optimization Patterns

### Test Structure

The `gcc-division` test suite validates division and modulo decompilation across multiple data types and compilers. The test is organized into separate functions for each combination of operation and data type.

```mermaid
graph TB
    test["test()"]
    test --> test_s8["test_s8()<br/>Signed 8-bit division/modulo"]
    test --> test_s16["test_s16()<br/>Signed 16-bit division/modulo"]
    test --> test_s32_div["test_s32_div()<br/>Signed 32-bit division"]
    test --> test_s32_mod["test_s32_mod()<br/>Signed 32-bit modulo"]
    test --> test_u32_div["test_u32_div()<br/>Unsigned 32-bit division"]
    test --> test_u32_mod["test_u32_mod()<br/>Unsigned 32-bit modulo"]
    
    test_s8 --> patterns_s["Signed division patterns:<br/>reciprocal multiplication<br/>sign adjustment<br/>shift operations"]
    test_u32_div --> patterns_u["Unsigned division patterns:<br/>reciprocal multiplication<br/>right shift for powers of 2<br/>MULTU_HI intrinsic"]
    test_s32_mod --> patterns_mod["Modulo patterns:<br/>division result multiplication<br/>subtraction from dividend<br/>bitwise AND for powers of 2"]
```

Sources: [tests/end_to_end/gcc-division/orig.c:1-287]()

### Signed Division Patterns

Compilers optimize signed division by constants using a combination of multiplication by a magic constant, shifts, and sign adjustments. The test validates m2c's recognition of these patterns for various divisors.

| Divisor Type | Optimization Pattern | Test Coverage |
|-------------|---------------------|---------------|
| Power of 2 (2, 4, 8, 16, 32) | Add bias for negative, right shift | [tests/end_to_end/gcc-division/irix-g-out.c:52-100]() |
| Small constants (3, 5, 7, 10) | Multiply by reciprocal, adjust sign | [tests/end_to_end/gcc-division/irix-g-out.c:53-60]() |
| Large constants (100, 1000, etc.) | Complex reciprocal multiplication | [tests/end_to_end/gcc-division/irix-g-out.c:84-92]() |
| Negative divisors (-2, -3, -5, etc.) | Negate result of positive division | [tests/end_to_end/gcc-division/irix-g-out.c:107-113]() |

**Key code patterns recognized:**

For division by 2 (signed):
```c
// Assembly pattern: bgez, addu, addiu, sra
// Decompiled output:
var_a0 = arg0;
if ((s32) var_a0 < 0) {
    var_a0 += 1;
}
foo((u32) ((s32) var_a0 >> 1));
```

For division by 3 (signed):
```c
// Assembly uses multiplication by 0x55555556 (magic constant)
// Decompiled output:
foo((u32) (arg0 / 3));
```

Sources: [tests/end_to_end/gcc-division/irix-g-out.c:48-114](), [tests/end_to_end/gcc-division/gcc-o2-out.c:55-146]()

### Unsigned Division Patterns

Unsigned division is simpler than signed division because no sign adjustment is needed. For powers of 2, compilers use right shifts directly. For other constants, they use unsigned multiplication with the high word of the result.

```mermaid
graph LR
    input["unsigned int u"]
    
    subgraph "Power of 2 Divisor"
        pow2["u / 2^n"]
        shift["u >> n"]
        pow2 --> shift
    end
    
    subgraph "General Divisor"
        gen["u / d"]
        mulhi["MULTU_HI(u, magic)"]
        adjust["Adjust and shift"]
        gen --> mulhi --> adjust
    end
    
    input --> pow2
    input --> gen
```

The test includes special cases for large divisors near `INT_MAX`:
- Division by `0x7FFFFFFF` (2147483647)
- Division by `0x80000000` (2147483648) - reduces to `u >> 31`
- Division by `0xFFFFFFFF` (4294967295) - handled specially

Sources: [tests/end_to_end/gcc-division/irix-g-out.c:178-229](), [tests/end_to_end/gcc-division/gcc-o2-out.c:241-305]()

### Modulo Operation Patterns

Modulo operations are typically implemented as `dividend - (quotient * divisor)`. For powers of 2, compilers optimize unsigned modulo to bitwise AND.

**Unsigned modulo optimization:**
```c
// u % 2 becomes:
foo(u & 1);

// u % 16 becomes:
foo(u & 0xF);

// u % 0x40000000 becomes:
foo(u & 0x3FFFFFFF);
```

**Signed modulo pattern:**
```c
// For non-power-of-2:
var_a0 = arg0;
if (arg0 < 0) {
    var_a0 = arg0 + 3;
}
foo(arg0 - ((var_a0 >> 2) * 4));  // arg0 % 4
```

Sources: [tests/end_to_end/gcc-division/irix-g-out.c:231-282](), [tests/end_to_end/gcc-division/gcc-o2-out.c:148-239]()

## Boolean Operations with Side Effects

The `andor_assignment` test validates m2c's handling of short-circuit evaluation and assignments within boolean expressions. This is particularly challenging because the assembly involves conditional branches that must be reconstructed into logical operators.

### Test Function Structure

```mermaid
graph TB
    test["test(a, b, c, d)"]
    
    subgraph "Variable Initialization"
        init["var1 = a + b<br/>var2 = b + c<br/>ret = 0"]
    end
    
    subgraph "Complex OR with Side Effects"
        or1["if (var1 ∣∣ var2 ∣∣<br/>(var2 = foo(var2)) ∣∣<br/>(var1 = 2, d))"]
        then1["ret = 1"]
        elif["else if (a)"]
        then2["ret = -1"]
        else1["else"]
        then3["ret = -2"]
    end
    
    subgraph "Complex AND with Side Effects"
        and1["if (var1 && var2 &&<br/>((var1 += var2), (var2 = foo(var1))) &&<br/>d)"]
        loop1["while (ret < 5)<br/>ret = (ret + 1) * 2<br/>ret += 5"]
    end
    
    subgraph "Final Complex Condition"
        and2["Similar AND pattern<br/>with different branches"]
    end
    
    test --> init --> or1
    or1 --> then1
    or1 --> elif --> then2
    or1 --> else1 --> then3
    init --> and1 --> loop1
    init --> and2
```

Sources: [tests/end_to_end/andor_assignment/orig.c:1-43]()

### Short-Circuit Evaluation Patterns

The test demonstrates several critical patterns:

**OR with function call side effect:**
```c
if (var1 || var2 || (var2 = foo(var2)) || (var1 = 2, d))
```

This assembly pattern uses multiple conditional branches:
1. `bnez $t2` - if var1 is non-zero, skip to then-block
2. `bnez $t3` - if var2 is non-zero, skip to then-block  
3. `jal func_00400090` - call foo(var2)
4. `bnez $t4` - if function result is non-zero, skip to then-block
5. Only if all fail, check remaining condition

**AND with comma operator side effects:**
```c
if (var1 && var2 && ((var1 += var2), (var2 = foo(var1))) && d)
```

The comma operator allows multiple expressions with side effects. The decompiler must recognize:
- The compound assignment `var1 += var2`
- The function call with assignment `var2 = foo(var1)`
- The proper ordering of these operations

Sources: [tests/end_to_end/andor_assignment/irix-o2-out.c:1-58](), [tests/end_to_end/andor_assignment/irix-g-out.c:1-48]()

### Conditional Branch Reconstruction

The assembly uses a series of conditional branches that must be reconstructed into C boolean expressions:

```mermaid
graph TD
    start["var1 && var2"]
    
    check1["beqz $t2"]
    check2["beqz $t3"]
    
    compound["var1 += var2<br/>var2 = foo(var1)"]
    
    check3["beqz $v0"]
    check4["beqz $t4"]
    
    success["Execute then-block"]
    fail["Skip to else-block"]
    
    start --> check1
    check1 -->|zero| fail
    check1 -->|non-zero| check2
    check2 -->|zero| fail
    check2 -->|non-zero| compound
    compound --> check3
    check3 -->|zero| fail
    check3 -->|non-zero| check4
    check4 -->|zero| fail
    check4 -->|non-zero| success
```

Sources: [tests/end_to_end/andor_assignment/irix-g.s:67-103]()

## Compiler-Specific Test Variants

Each test includes multiple compiler variants to ensure m2c handles different optimization strategies:

| Compiler | Test Files | Key Differences |
|----------|-----------|-----------------|
| IRIX GCC (-g) | `irix-g.s`, `irix-g-out.c` | Minimal optimization, direct division instructions for small divisors |
| IRIX GCC (-O2) | `irix-o2.s`, `irix-o2-out.c` | Full optimization, reciprocal multiplication patterns |
| GCC (-O2) | `gcc-o2.s`, `gcc-o2-out.c` | Similar to IRIX O2 but different magic constants |
| MWCC (-O4p) | `mwcc-o4p.s` | PowerPC-specific patterns, different instruction set |

The test flags specify which functions to decompile and context information:
```
--context orig.c --function test_s8 --function test_s16 --function test_s32_div --function test_s32_mod --function test_u32_div --function test_u32_mod
```

Sources: [tests/end_to_end/gcc-division/irix-g-flags.txt:1-2](), [tests/end_to_end/gcc-division/irix-o2-flags.txt:1-2](), [tests/end_to_end/gcc-division/gcc-o2-flags.txt:1-2]()

## Pattern Recognition Implementation

m2c recognizes these arithmetic patterns through architecture-specific pattern matchers. The key components are:

```mermaid
graph TB
    subgraph "Pattern Matching Pipeline"
        asm["Assembly Instructions"]
        norm["Normalize to IR<br/>(translate.py)"]
        pattern["Pattern Recognition<br/>(asm_pattern.py)"]
        simplify["Simplify and Fold<br/>(evaluate.py)"]
        output["C Expression"]
        
        asm --> norm --> pattern --> simplify --> output
    end
    
    subgraph "Division Patterns"
        div_pow2["DivByPowerOf2Pattern:<br/>sra with bias adjustment"]
        div_const["DivByConstPattern:<br/>mult + mfhi + adjustments"]
        mod_pow2["ModByPowerOf2Pattern:<br/>bitwise AND"]
    end
    
    subgraph "Boolean Patterns"
        shortcircuit["ShortCircuitPattern:<br/>branch chains → &&/∣∣"]
        sideeffect["SideEffectPattern:<br/>assignments in conditions"]
    end
    
    pattern --> div_pow2
    pattern --> div_const
    pattern --> mod_pow2
    pattern --> shortcircuit
    pattern --> sideeffect
```

The division patterns must handle:
- MIPS `div` instruction for simple cases
- `mult`/`multu` + `mfhi` for reciprocal multiplication
- `sra`/`srl` shifts with conditional bias addition
- Special intrinsics like `MULTU_HI` in the output

Sources: [tests/end_to_end/gcc-division/gcc-o2-out.c:242-305]() (showing MULTU_HI usage)

## Test Validation Strategy

Each test follows this validation pattern:

1. **Original C code** (`orig.c`) contains the reference implementation
2. **Assembly files** (`.s`) are produced by compiling with specific compilers and flags
3. **Expected output** (`*-out.c`) is the manually verified correct decompilation
4. **Test runner** compares m2c's output against expected output using `difflib.unified_diff`

The tests cover edge cases such as:
- Division/modulo by 1 (should be optimized away)
- Division by powers of 2 (should use shifts)
- Division by negative constants (should negate result)
- Unsigned division by values near `UINT_MAX`
- Nested boolean expressions with multiple side effects
- Variable reassignment within conditional expressions

Sources: [tests/end_to_end/gcc-division/orig.c:1-287](), [tests/end_to_end/andor_assignment/orig.c:1-43]()

---

# Page: Edge Case Tests

# Edge Case Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)
- [tests/end_to_end/weird-asm/test-out.c](tests/end_to_end/weird-asm/test-out.c)
- [tests/end_to_end/weird-asm/test.s](tests/end_to_end/weird-asm/test.s)

</details>



## Purpose and Scope

This document describes the edge case tests in m2c's end-to-end test suite. These tests validate the decompiler's ability to handle unusual assembly patterns, symbol resolution complexities, malformed input, and corner cases that fall outside typical code generation patterns.

Edge case tests ensure m2c's robustness when encountering:
- Non-standard assembly syntax and constructs
- Symbol arithmetic and preprocessor directives
- Missing or unusual control flow patterns
- Fictive or malformed register names
- Multiple labels on the same line
- Unusual instruction sequences

For information about standard control flow, type handling, and arithmetic tests, see sections [5.2.1](#5.2.1), [5.2.2](#5.2.2), and [5.2.4](#5.2.4) respectively. For test generation and orchestration, see [5.3](#5.3) and [5.1](#5.1).

---

## Test Categories Overview

Edge case tests are located in `tests/end_to_end/` and include various subdirectories for different types of unusual patterns. The main categories are:

| Category | Test Directory | Validates |
|----------|---------------|-----------|
| Unusual Assembly Syntax | `weird-asm/` | Multiple labels, fictive registers, malformed syntax |
| Symbol Arithmetic | `asm-arith/` | Symbol expressions, `.set` directives, preprocessor flags |
| Control Flow Anomalies | Various tests | Missing return instructions, unreachable code |

**Diagram: Edge Case Test Structure**

```mermaid
graph TB
    subgraph TestRunner["run_tests.py"]
        Orchestrator["Test Orchestrator"]
    end
    
    subgraph EdgeCaseTests["Edge Case Test Suite"]
        WeirdAsm["weird-asm/<br/>test.s, test-out.c"]
        AsmArith["asm-arith/<br/>test.s, test-out.c, test-flags.txt"]
        OtherEdge["Other Edge Cases"]
    end
    
    subgraph ValidationLogic["Validation"]
        ParseAsm["Parse Assembly<br/>asm_file.py"]
        Decompile["Run Decompilation<br/>m2c/main.py"]
        CompareOutput["Compare with Expected<br/>difflib"]
        CheckWarnings["Validate Warnings"]
    end
    
    Orchestrator --> WeirdAsm
    Orchestrator --> AsmArith
    Orchestrator --> OtherEdge
    
    WeirdAsm --> ParseAsm
    AsmArith --> ParseAsm
    
    ParseAsm --> Decompile
    Decompile --> CompareOutput
    Decompile --> CheckWarnings
    
    CompareOutput --> TestResult["Pass/Fail"]
    CheckWarnings --> TestResult
```

Sources: [tests/end_to_end/weird-asm/test.s](), [tests/end_to_end/asm-arith/test.s]()

---

## Unusual Assembly Patterns Test

The `weird-asm` test validates m2c's resilience when parsing non-standard assembly syntax that may appear in hand-written or legacy assembly files.

### Test Structure

The test file [tests/end_to_end/weird-asm/test.s:1-34]() contains multiple unusual patterns:

**Table: Unusual Patterns in weird-asm Test**

| Line(s) | Pattern | Description |
|---------|---------|-------------|
| 9-11 | Empty label with `glabel` | Label defined with macro then immediately redefined |
| 15 | Hex offset with mixed case | `0X20+16` uses uppercase X |
| 18 | Complex symbol expression | `(0x12345678 >> (8 + 0x4 * 2))` in `lui` immediate |
| 19 | Multiple labels per line | `.label1: .label2: .label2: .label3:` with duplicate `.label2` |
| 21 | Fictive register name | `$two` is not a standard MIPS register |
| 22 | `jlabel` macro/directive | Non-standard jump label directive |
| 23 | PS2-style instruction | `multu $v0, $v0, $two` with 3 operands |
| 24 | Parenthesized symbol | `(some_symbol)` in `la` instruction |

### Assembly Pattern Analysis

**Diagram: weird-asm Test Flow**

```mermaid
flowchart TD
    Input["test.s<br/>Unusual Assembly"]
    
    subgraph ParsePhase["Parse Phase"]
        MacroExpand["Expand glabel/jlabel<br/>Macros"]
        LabelResolve["Resolve Multiple Labels<br/>Handle duplicates"]
        SymbolEval["Evaluate Symbol Expressions<br/>0x12345678 >> 16"]
        RegNormalize["Normalize Register Names<br/>$two -> register"]
    end
    
    subgraph DecompPhase["Decompile Phase"]
        BuildCFG["Build Control Flow<br/>Detect missing jr $ra"]
        EmitWarning["Emit Warning<br/>Missing return"]
        SimplifyExpr["Simplify Expressions<br/>0x1233FFFF * 2"]
    end
    
    Output["test-out.c<br/>With Warning"]
    
    Input --> MacroExpand
    MacroExpand --> LabelResolve
    LabelResolve --> SymbolEval
    SymbolEval --> RegNormalize
    
    RegNormalize --> BuildCFG
    BuildCFG --> EmitWarning
    EmitWarning --> SimplifyExpr
    SimplifyExpr --> Output
```

Sources: [tests/end_to_end/weird-asm/test.s:1-34]()

### Expected Output and Warnings

The expected output [tests/end_to_end/weird-asm/test-out.c:1-8]() demonstrates that m2c:

1. **Generates a warning** for missing `jr $ra` in `jumptarget_label` block [tests/end_to_end/weird-asm/test-out.c:1]()
2. **Declares external symbol** `some_symbol` referenced in assembly [tests/end_to_end/weird-asm/test-out.c:3]()
3. **Simplifies complex expressions** from `0x12345678 >> 16 = 0x1234` combined with `addiu 0xFFFF` to produce `0x1233FFFF * 2` [tests/end_to_end/weird-asm/test-out.c:6]()

The test validates that m2c handles malformed input gracefully, producing correct output with appropriate warnings rather than crashing or silently generating incorrect code.

Sources: [tests/end_to_end/weird-asm/test-out.c:1-8]()

---

## Symbol Arithmetic and Resolution

The `asm-arith` test validates m2c's handling of symbol expressions, arithmetic operations in assembly, and preprocessor-style symbol definitions.

### Symbol Definition Methods

**Table: Symbol Definition Syntax**

| Syntax | Line | Description | Scope |
|--------|------|-------------|-------|
| `li $a0, sym1` | [tests/end_to_end/asm-arith/test.s:2]() | Symbol reference | External symbol (undefined) |
| `sw $zero, sym2($zero)` | [tests/end_to_end/asm-arith/test.s:4]() | Symbol as offset | External or command-line defined |
| `.set sym3, 0x20` | [tests/end_to_end/asm-arith/test.s:5]() | Assembler directive | Local to assembly file |
| `sym4 = 0x20` | [tests/end_to_end/asm-arith/test.s:6]() | Assembler assignment | Local to assembly file |
| `-D sym2=0x10` | [tests/end_to_end/asm-arith/test-flags.txt:1]() | Command-line definition | Overrides file definitions |

### Command-Line Symbol Processing

The test uses flags from [tests/end_to_end/asm-arith/test-flags.txt:1]():
- `-D sym1` - Define `sym1` without value (evaluates to 1)
- `-D sym2=0x10` - Define `sym2` with value `0x10`
- `-U sym3` - Undefine `sym3` (previously defined as `0x20` in file)

**Diagram: Symbol Resolution Flow**

```mermaid
graph TD
    subgraph Input["Input Sources"]
        AsmFile["test.s<br/>.set sym3, 0x20<br/>sym4 = 0x20"]
        Flags["test-flags.txt<br/>-D sym1<br/>-D sym2=0x10<br/>-U sym3"]
    end
    
    subgraph SymbolTable["Symbol Resolution"]
        CmdLine["Command-Line Symbols<br/>sym1=1, sym2=0x10, undefine sym3"]
        FileSyms["File Symbols<br/>sym3=0x20, sym4=0x20"]
        Merge["Merge & Prioritize<br/>Command-line overrides"]
    end
    
    subgraph Evaluation["Expression Evaluation"]
        ArithEval["Arithmetic Expressions<br/>sym3 * 2 = undefined<br/>sym4 * 2 + 0x10 = 0x50"]
        HighLow["%hi/%lo Macros<br/>sym + 8 = &sym + 8"]
    end
    
    Output["test-out.c<br/>Resolved Addresses"]
    
    AsmFile --> FileSyms
    Flags --> CmdLine
    
    FileSyms --> Merge
    CmdLine --> Merge
    
    Merge --> ArithEval
    Merge --> HighLow
    
    ArithEval --> Output
    HighLow --> Output
```

Sources: [tests/end_to_end/asm-arith/test.s:1-15](), [tests/end_to_end/asm-arith/test-flags.txt:1]()

### Expression Evaluation Results

The expected output [tests/end_to_end/asm-arith/test-out.c:1-11]() demonstrates correct evaluation:

| Assembly Expression | Evaluation | Output |
|---------------------|------------|--------|
| `li $a0, sym1` | `sym1` = 1 (from `-D sym1`) | `*NULL = 1;` |
| `sw $zero, sym2($zero)` | `sym2` = 0x10 (from `-D sym2=0x10`) | `*(s32 *)0x10 = 0;` |
| `sw $zero, sym3($zero)` | `sym3` undefined (from `-U sym3`) | `*(s32 *)0x20 = 0;` (uses file value) |
| `sw $zero, (sym3 * 2)($zero)` | `sym3` = 0x20, 0x20 * 2 = 0x40 | `*(s32 *)0x40 = 0;` |
| `li $a0, ((sym4 * 2) + 0x10)` | 0x20 * 2 + 0x10 = 0x50 | `*NULL = 0x50;` |
| `%hi(sym + (2 + 6))` / `%lo(...)` | `sym` + 8 | `*(&sym + 8) = 0;` |

**Note**: The `-U sym3` flag in the test flags appears to be ignored or not fully applied, as the assembly still uses the `.set sym3, 0x20` value. This may indicate that `-U` only affects symbol definitions, not `.set` directives.

Sources: [tests/end_to_end/asm-arith/test-out.c:1-11]()

---

## Handling Missing Control Flow

Edge case tests include validation of incomplete or unusual control flow patterns.

### Missing Return Instructions

The `weird-asm` test includes a function `jumptarget_label` (referenced at [tests/end_to_end/weird-asm/test.s:20]()) that lacks a `jr $ra` return instruction. M2c detects this and generates a warning:

```
Warning: missing "jr $ra" in last block of test (jumptarget_label).
```

This warning appears at [tests/end_to_end/weird-asm/test-out.c:1]() and indicates that the control flow analysis in `flow_graph.py` detected an incomplete function termination.

**Diagram: Control Flow Validation**

```mermaid
flowchart TD
    ParseFunc["Parse Function<br/>test, func_other, yet_another_func"]
    
    subgraph AnalyzeFunc["For Each Function"]
        BuildBlocks["Build Basic Blocks<br/>flow_graph.py"]
        FindTerminal["Find Terminal Block"]
        CheckReturn["Check for Return<br/>jr $ra expected"]
    end
    
    subgraph Validation["Validation Result"]
        HasReturn{"Has jr $ra?"}
        GenerateCode["Generate C Code"]
        EmitWarning["Emit Warning<br/>missing jr $ra"]
    end
    
    ParseFunc --> BuildBlocks
    BuildBlocks --> FindTerminal
    FindTerminal --> CheckReturn
    
    CheckReturn --> HasReturn
    HasReturn -->|"Yes"| GenerateCode
    HasReturn -->|"No"| EmitWarning
    EmitWarning --> GenerateCode
```

Sources: [tests/end_to_end/weird-asm/test-out.c:1](), [tests/end_to_end/weird-asm/test.s:13-34]()

### Multiple Functions in Single File

The test includes multiple functions:
- `test` [tests/end_to_end/weird-asm/test.s:13-26]() - Main function being decompiled
- `func_other` [tests/end_to_end/weird-asm/test.s:27-29]() - Not decompiled (separate function)
- `yet_another_func` [tests/end_to_end/weird-asm/test.s:31-33]() - Not decompiled (separate function)

The presence of multiple functions tests m2c's ability to isolate and decompile the target function without being confused by adjacent function definitions.

Sources: [tests/end_to_end/weird-asm/test.s:27-33]()

---

## Test Execution and Validation

### Test File Organization

Edge case tests follow the standard end-to-end test structure:

```
tests/end_to_end/<test-name>/
├── test.s              # Assembly input
├── test-out.c          # Expected C output (may include warnings)
└── test-flags.txt      # Optional: command-line flags
```

The test orchestrator in `run_tests.py` processes these files:
1. Reads assembly from `test.s`
2. Parses optional flags from `test-flags.txt`
3. Runs m2c decompilation with the specified flags
4. Compares output against `test-out.c` using `difflib.unified_diff`
5. Validates that warnings match expected warnings in output file

### Warning Validation

When the expected output file begins with "Warning:" lines, the test validates that:
- The warning messages are generated during decompilation
- The warning text matches exactly
- The warnings appear before the actual C code output

This ensures that m2c not only handles edge cases but also communicates issues appropriately to users.

Sources: [tests/end_to_end/weird-asm/test-out.c:1](), [tests/end_to_end/asm-arith/test-flags.txt:1]()

---

## Summary

Edge case tests provide critical validation that m2c handles unusual and potentially problematic assembly patterns gracefully. Key validation areas include:

| Validation Area | Purpose | Example Test |
|-----------------|---------|--------------|
| Malformed Syntax | Ensure parser resilience | Multiple labels, fictive registers |
| Symbol Resolution | Validate preprocessor behavior | `-D`, `-U`, `.set` directives |
| Expression Evaluation | Arithmetic in assembly operands | Complex shift/add expressions |
| Control Flow Anomalies | Detect incomplete functions | Missing `jr $ra` warning |
| External References | Handle undefined symbols | `some_symbol` declaration |

These tests complement the standard test categories (control flow, types, arithmetic) by ensuring m2c maintains robustness across the full spectrum of potential input variations encountered in real decompilation projects.

Sources: [tests/end_to_end/weird-asm/test.s:1-34](), [tests/end_to_end/weird-asm/test-out.c:1-8](), [tests/end_to_end/asm-arith/test.s:1-15](), [tests/end_to_end/asm-arith/test-out.c:1-11](), [tests/end_to_end/asm-arith/test-flags.txt:1]()

---

# Page: Global Declarations Tests

# Global Declarations Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/end_to_end/global_decls/irix-o2-allglobals-out.c](tests/end_to_end/global_decls/irix-o2-allglobals-out.c)
- [tests/end_to_end/global_decls/irix-o2-allglobals.s](tests/end_to_end/global_decls/irix-o2-allglobals.s)
- [tests/end_to_end/global_decls/irix-o2-noemitglobals.s](tests/end_to_end/global_decls/irix-o2-noemitglobals.s)
- [tests/end_to_end/global_decls/irix-o2-out.c](tests/end_to_end/global_decls/irix-o2-out.c)
- [tests/end_to_end/global_decls/irix-o2.s](tests/end_to_end/global_decls/irix-o2.s)
- [tests/end_to_end/global_decls/orig.c](tests/end_to_end/global_decls/orig.c)

</details>



This document describes the end-to-end tests that validate m2c's handling of global and static variable declarations during decompilation. These tests ensure that m2c correctly identifies, types, and emits declarations for global variables, static variables, extern symbols, and read-only data from assembly input.

For information about other end-to-end test categories, see [End-to-End Tests](#5.2). For details on how these tests are executed, see [Test Orchestration](#5.1).

## Purpose and Scope

Global declaration tests verify m2c's ability to:
- Parse global symbols from assembly `.data`, `.rodata`, and `.bss` sections
- Infer correct types for global variables from their usage patterns
- Distinguish between `static`, `extern`, and const-qualified globals
- Handle complex initializers including nested arrays and struct literals
- Control global emission behavior via the `--globals` command-line flag
- Properly emit only referenced globals (default) or all globals (with `--globals=all`)

These tests are located in [tests/end_to_end/global_decls/]() and consist of assembly input files with corresponding expected C output files.

Sources: [tests/end_to_end/global_decls/orig.c:1-45](), [tests/end_to_end/global_decls/irix-o2-out.c:1-20]()

## Test Structure

The global declarations test suite follows the standard end-to-end test structure with multiple variations to test different emission modes:

```mermaid
graph TB
    OrigC["orig.c<br/>Original C source"]
    AsmInput["irix-o2.s<br/>MIPS assembly input"]
    
    subgraph "Test Variations"
        Default["irix-o2-out.c<br/>Default: used globals only"]
        AllGlobals["irix-o2-allglobals-out.c<br/>--globals=all flag"]
        AllGlobalsAsm["irix-o2-allglobals.s<br/>Assembly with all data"]
        NoEmit["irix-o2-noemitglobals.s<br/>No global emission test"]
    end
    
    AsmInput --> Default
    AllGlobalsAsm --> AllGlobals
    
    OrigC -."compiled to".-> AsmInput
    OrigC -."compiled to".-> AllGlobalsAsm
```

**Test File Mapping**

| File | Purpose |
|------|---------|
| `orig.c` | Reference C source showing intended global declarations |
| `irix-o2.s` | Assembly input with various global symbols in `.data`, `.rodata`, `.bss` |
| `irix-o2-out.c` | Expected output in default mode (only used globals emitted) |
| `irix-o2-allglobals.s` | Assembly with complete data section (includes unused symbols) |
| `irix-o2-allglobals-out.c` | Expected output with `--globals=all` flag |
| `irix-o2-noemitglobals.s` | Assembly for testing without global emission |

Sources: [tests/end_to_end/global_decls/]()

## Global Variable Categories

The test exercises m2c's handling of several global variable categories found in assembly sections:

```mermaid
graph LR
    subgraph "Assembly Sections"
        Data[".data<br/>Initialized data"]
        Rodata[".rodata<br/>Read-only data"]
        Bss[".bss<br/>Uninitialized data"]
    end
    
    subgraph "Variable Types"
        Static["static variables<br/>Internal linkage"]
        Extern["extern variables<br/>External linkage"]
        Const["const variables<br/>Read-only"]
    end
    
    subgraph "Initialization"
        Init["Initialized<br/>With values"]
        Uninit["Uninitialized<br/>Zero-filled"]
        Complex["Complex initializers<br/>Structs, arrays"]
    end
    
    Data --> Static
    Data --> Init
    Data --> Complex
    Rodata --> Const
    Bss --> Uninit
    Bss --> Static
```

### Static Variables in .data Section

The test includes initialized static variables with various types:

- **Scalar**: `static_int` (s32)
- **Pointer**: `static_A_ptr` (struct A *)
- **Array**: `static_array` (s32[3] with initializer)
- **Struct**: `static_A` (complex struct with nested arrays)

Sources: [tests/end_to_end/global_decls/irix-o2.s:54-75](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:8-29]()

### Const Variables in .rodata Section

Read-only data is placed in the `.rodata` section and marked with `/* const */` comment:

- `static_ro_array`: Array of const s32 values
- `unused_static_ro_array`: Unused const array (only emitted with `--globals=all`)

Sources: [tests/end_to_end/global_decls/irix-o2.s:47-52](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:33-34]()

### Uninitialized Variables in .bss Section

BSS section variables are zero-initialized and declared without explicit initializers:

- `static_int`: Actually lives in BSS despite being used
- `static_bss_array`: Uninitialized s32[3]
- `static_bss_A`: Uninitialized struct A

Sources: [tests/end_to_end/global_decls/irix-o2.s:77-86](), [tests/end_to_end/global_decls/irix-o2-out.c:8-10]()

### Extern Declarations

External symbols referenced but not defined in the current translation unit:

- `extern_fn`: External function taking struct A pointer
- `extern_float`: External f32 variable

These are marked with `/* extern */` comment in the output.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:5-7]()

## Complex Initializer Handling

One key aspect tested is m2c's ability to reconstruct complex struct initializers:

```mermaid
graph TD
    Assembly["Assembly data:<br/>.byte, .word, .float directives"]
    TypeInfo["Type information:<br/>struct A definition"]
    
    Assembly --> Parser["Parse data section<br/>Extract byte sequences"]
    TypeInfo --> Parser
    
    Parser --> Reconstruct["Reconstruct initializers<br/>Match to struct layout"]
    
    Reconstruct --> Simple["Simple fields:<br/>scalar values"]
    Reconstruct --> Arrays["Array initializers:<br/>{ 1, 2, 3, 4, 5 }"]
    Reconstruct --> Nested["Nested 3D arrays:<br/>{ { {}, {} }, { {}, {} } }"]
    Reconstruct --> Pointers["Pointer initializers:<br/>NULL, &static_int"]
```

The `static_A` variable demonstrates complex initialization:

| Field | Type | Assembly Representation |
|-------|------|------------------------|
| `value` | char | `.byte 1` + `.space 3` (padding) |
| `array` | int[5] | `.word 0x01, 0x02, 0x03, 0x04, 0x05` |
| `array_3d` | float[2][3][4] | 24 consecutive `.float` directives |
| `pointer_array` | int*[2] | `.word 0, static_int` (addresses) |
| `self_pointer` | struct A* | `.word static_bss_A` (address) |

Sources: [tests/end_to_end/global_decls/irix-o2.s:55-66](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:8-25]()

## Global Emission Modes

The test validates different global emission behaviors controlled by the `--globals` flag:

```mermaid
graph TB
    subgraph "Assembly Input"
        UsedGlobals["Used globals:<br/>static_int, static_A, static_array"]
        UnusedGlobals["Unused globals:<br/>unused_static_array, unused_static_string"]
    end
    
    subgraph "Default Mode"
        EmitUsed["Emit only used:<br/>Variables referenced in function"]
        SkipUnused["Skip unused:<br/>Variables not referenced"]
    end
    
    subgraph "--globals=all Mode"
        EmitAll["Emit all globals:<br/>All symbols from .data/.rodata/.bss"]
        IncludeUnused["Include unused:<br/>Complete data section reconstruction"]
    end
    
    UsedGlobals --> EmitUsed
    UnusedGlobals --> SkipUnused
    
    UsedGlobals --> EmitAll
    UnusedGlobals --> IncludeUnused
    
    EmitUsed --> DefaultOut["irix-o2-out.c:<br/>Minimal declarations"]
    EmitAll --> AllOut["irix-o2-allglobals-out.c:<br/>Complete declarations"]
```

### Default Mode (Used Globals Only)

In default mode, m2c emits declarations only for global variables that are referenced within the decompiled function:

**Emitted in default mode:**
- `extern_fn`, `static_fn` (called in function)
- `extern_float` (modified in function)
- `static_int` (read and written)
- `static_A`, `static_A_ptr` (passed to functions)
- `static_array`, `static_ro_array`, `static_bss_array` (array operations)
- `static_bss_A` (referenced through pointer)

**Omitted in default mode:**
- `unused_static_array` (never referenced)
- `unused_static_string` (never referenced)
- `unused_static_ro_array` (never referenced)

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:5-19]()

### All Globals Mode (--globals=all)

With the `--globals=all` flag, m2c emits declarations for all symbols found in the assembly data sections, including those not referenced in the current function. This is useful for reconstructing complete data sections in decompilation projects.

**Additionally emitted with --globals=all:**
- `unused_static_array`: s16[3] array
- `unused_static_string`: s8[4] string literal
- `unused_static_ro_array`: const u32[3] array

The output includes complete initializers for all variables, preserving the exact data layout from the assembly.

Sources: [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:28-34]()

## Type Inference for Globals

The test validates m2c's ability to infer correct types for global variables based on their usage:

```mermaid
graph LR
    Usage["Variable usage<br/>in assembly"]
    DataLayout["Data section layout<br/>.word, .byte sizes"]
    Context["Context types<br/>struct A definition"]
    
    Usage --> Inference["Type inference"]
    DataLayout --> Inference
    Context --> Inference
    
    Inference --> ScalarType["Scalar types:<br/>s32, f32, s16, s8"]
    Inference --> ArrayType["Array types:<br/>s32[3], f32[2][3][4]"]
    Inference --> StructType["Struct types:<br/>struct A"]
    Inference --> PtrType["Pointer types:<br/>struct A *, s32 *"]
    Inference --> Qualifier["Type qualifiers:<br/>const, extern"]
```

### Type Inference Examples

| Symbol | Assembly Evidence | Inferred Type | Rationale |
|--------|------------------|---------------|-----------|
| `static_int` | `.space 4` in .bss, used in arithmetic | `s32` | 4-byte signed integer in BSS |
| `extern_float` | Used with `lwc1`/`mul.s` | `f32` | Single-precision float operations |
| `static_array` | `.word 2, 4, 6` | `s32[3]` | Three 4-byte words |
| `static_ro_array` | In .rodata section | `s32[3] /* const */` | Read-only data |
| `unused_static_array` | `.half -8, 10, 12` | `s16[3]` | Three 2-byte halfwords |
| `unused_static_string` | `.asciz "abc"` | `s8[4]` | Null-terminated string |
| `static_A_ptr` | `.word static_A` | `struct A *` | Pointer to struct A |

Sources: [tests/end_to_end/global_decls/irix-o2.s:47-86](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:7-34]()

## Declaration Comment Annotations

m2c adds comment annotations to global declarations to indicate their linkage and storage properties:

```mermaid
graph TD
    GlobalDecl["Global Declaration"]
    
    GlobalDecl --> CheckLinkage{"Linkage type?"}
    
    CheckLinkage -->|"External reference"| Extern["Add /* extern */ comment"]
    CheckLinkage -->|"Static function"| Static["Add /* static */ comment"]
    CheckLinkage -->|"Internal definition"| NoComment1["No linkage comment"]
    
    GlobalDecl --> CheckQualifier{"Type qualifier?"}
    
    CheckQualifier -->|"In .rodata section"| Const["Add /* const */ comment"]
    CheckQualifier -->|"No special qualifier"| NoComment2["No qualifier comment"]
```

**Comment Examples:**

```c
M2C_UNK extern_fn(struct A *);                      /* extern */
M2C_UNK static_fn(struct A *);                      /* static */
extern f32 extern_float;
s32 static_ro_array[3] = { 7, 8, -9 };              /* const */
```

These comments help users understand the original linkage and storage semantics of the variables.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:5-10](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:5-34]()

## Test Function Behavior

The `test` function in the assembly demonstrates typical global variable usage patterns that m2c must handle:

```mermaid
graph TD
    test["test() function"]
    
    test --> StaticMod["Modify static_int:<br/>multiply by 0x1C8"]
    test --> ExternMod["Modify extern_float:<br/>multiply by 456.0f"]
    test --> StaticCall["Call static_fn:<br/>with &static_A"]
    test --> ExternCall["Call extern_fn:<br/>with static_A_ptr"]
    test --> ArrayOp["Array operation:<br/>static_bss_array[0] = static_array[0] + static_ro_array[0]"]
    test --> Return["Return static_int"]
    
    StaticMod -.references.-> static_int
    ExternMod -.references.-> extern_float
    StaticCall -.references.-> static_A
    StaticCall -.references.-> static_fn
    ExternCall -.references.-> static_A_ptr
    ExternCall -.references.-> extern_fn
    ArrayOp -.references.-> static_array
    ArrayOp -.references.-> static_ro_array
    ArrayOp -.references.-> static_bss_array
```

This function exercises:
- Static variable modification
- Extern variable modification
- Calls to static and extern functions
- Passing addresses of static structs
- Array element access and operations
- Multiple global references in a single function

Sources: [tests/end_to_end/global_decls/irix-o2.s:9-46](), [tests/end_to_end/global_decls/orig.c:37-44]()

## Assembly Section Layout

The test assembly file demonstrates proper handling of different assembly sections:

| Section | Address Range | Contents |
|---------|---------------|----------|
| `.text` | 0x004000B8-0x0040014C | Function code (`static_fn`, `test`) |
| `.rodata` | 0x00400150+ | Const arrays (`static_ro_array`, `unused_static_ro_array`) |
| `.data` | 0x00400160+ | Initialized globals (`static_A`, `static_A_ptr`, arrays) |
| `.bss` | 0x00400194+ | Uninitialized globals (`static_int`, `static_bss_array`, `static_bss_A`) |

m2c must correctly identify which section each symbol belongs to and infer appropriate qualifiers (`const` for .rodata) and initialization status (explicit initializers for .data, no initializers for .bss).

Sources: [tests/end_to_end/global_decls/irix-o2.s:1-86]()

## Expected Output Structure

The decompiled output follows a consistent structure:

1. **Stack struct definition** (if function uses stack)
2. **Forward declarations** (functions with unknown return types)
3. **Extern declarations** (external variables and functions)
4. **Static/global declarations** (internal variables, with or without initializers)
5. **Function definition** (the decompiled function body)

```c
struct _m2c_stack_test {
    /* 0x00 */ char pad0[0x18];
};

M2C_UNK extern_fn(struct A *);                      /* extern */
M2C_UNK static_fn(struct A *);                      /* static */
extern f32 extern_float;
s32 static_int;
// ... more declarations ...

s32 test(void) {
    // function body
}
```

This structure ensures that all symbols are properly declared before use, matching C language requirements.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:1-20]()

## Test Validation

The test validates that:

1. **Symbol detection**: All referenced globals are identified from assembly
2. **Type accuracy**: Inferred types match original C declarations
3. **Linkage correctness**: `static` vs `extern` distinction is preserved
4. **Qualifier preservation**: `const` qualifier appears for .rodata symbols
5. **Initialization accuracy**: Complex initializers are reconstructed correctly
6. **Emission control**: `--globals` flag correctly filters output
7. **Declaration order**: Variables declared in valid C order (no use-before-declaration)

The test framework compares the actual m2c output against expected output files using line-by-line diff comparison.

Sources: [tests/end_to_end/global_decls/irix-o2-out.c:1-20](), [tests/end_to_end/global_decls/irix-o2-allglobals-out.c:1-44]()

---

# Page: Test Generation

# Test Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/add_test.py](tests/add_test.py)
- [tests/elf_file.py](tests/elf_file.py)
- [tests/end_to_end/andor_mixed/mwcc-o4p-out.c](tests/end_to_end/andor_mixed/mwcc-o4p-out.c)
- [tests/end_to_end/rlwimi/mwcc-o4p-flags.txt](tests/end_to_end/rlwimi/mwcc-o4p-flags.txt)
- [tests/end_to_end/rlwimi/mwcc-o4p.s](tests/end_to_end/rlwimi/mwcc-o4p.s)
- [tests/end_to_end/rlwimi/orig.c](tests/end_to_end/rlwimi/orig.c)

</details>



## Purpose and Scope

This page describes how to create new end-to-end tests for m2c using the `add_test.py` script. Test generation involves compiling C source code with various compilers (IDO, MWCC, GCC) and extracting assembly output that can be used to validate m2c's decompilation capabilities. For information about running these tests, see [Test Orchestration](#5.1). For details about the structure and validation of end-to-end tests, see [End-to-End Tests](#5.2).

## Overview

The test generation system automates the creation of end-to-end test cases by:
1. Compiling C/C++ source code with target-specific compilers
2. Disassembling the resulting object files to assembly
3. Placing the assembly files in the appropriate test directory structure
4. Generating configuration files for architecture-specific decompilation settings

This approach ensures that test cases use realistic assembly code produced by actual compilers, rather than hand-written assembly, providing more accurate validation of m2c's decompilation capabilities.

**Sources:** [tests/add_test.py:1-246]()

## Test Generation Workflow

```mermaid
flowchart TD
    UserInput["User provides C/C++ source<br/>tests/end_to_end/TEST_NAME/orig.c"]
    EnvSetup["Load environment variables<br/>IDO_CC, MWCC_CC, WINE"]
    CompilerSelect["Select available compilers<br/>get_compilers()"]
    
    subgraph CompilationLoop["For each compiler"]
        Compile["Compile C to object file<br/>do_compilation_step()"]
        Disasm["Disassemble object file"]
        
        subgraph MIPSPath["MIPS (IDO)"]
            MIPSDisasm["disassemble_mips_elf()<br/>via spimdisasm"]
        end
        
        subgraph PPCPath["PowerPC (MWCC)"]
            PPCDisasm["disassemble_ppc_elf()<br/>via ppc_disasm module"]
            PPCFlags["Create flags file<br/>--target ppc-mwcc-c"]
        end
    end
    
    Output["Output assembly files<br/>irix-o2.s, mwcc-o4p.s, etc."]
    
    UserInput --> EnvSetup
    EnvSetup --> CompilerSelect
    CompilerSelect --> CompilationLoop
    
    Compile --> Disasm
    Disasm --> MIPSPath
    Disasm --> PPCPath
    
    MIPSDisasm --> Output
    PPCDisasm --> PPCFlags
    PPCFlags --> Output
```

**Sources:** [tests/add_test.py:184-199](), [tests/add_test.py:166-182]()

## Command-Line Interface

The `add_test.py` script is invoked from the command line:

```bash
./tests/add_test.py [--debug] <file1> [file2 ...]
```

Each file argument must have a path of the form `tests/end_to_end/TEST_NAME/orig.c` or `tests/end_to_end/TEST_NAME/orig.cpp`.

**Arguments:**
- `files`: One or more C/C++ source files to compile
- `--debug`: Enable debug logging output

**Sources:** [tests/add_test.py:201-219]()

## Environment Configuration

```mermaid
graph TB
    subgraph EnvVars["Environment Variables"]
        IDO_CC["IDO_CC<br/>Path to IDO cc binary"]
        MWCC_CC["MWCC_CC<br/>Path to mwcceppc.exe"]
        WINE["WINE<br/>Path to wine/wibo (Linux only)"]
    end
    
    subgraph PathValidation["get_environment_variables()"]
        LoadEnv["Load environment variable"]
        CheckExists["Check if path exists"]
        ReturnPath["Return Optional[Path]"]
    end
    
    subgraph CompilerSetup["Compiler Configuration"]
        IDOCompilers["get_ido_compilers()<br/>irix-g, irix-o2"]
        MWCCCompilers["get_mwcc_compilers()<br/>mwcc-o4p"]
    end
    
    IDO_CC --> LoadEnv
    MWCC_CC --> LoadEnv
    WINE --> LoadEnv
    
    LoadEnv --> CheckExists
    CheckExists --> ReturnPath
    
    ReturnPath --> IDOCompilers
    ReturnPath --> MWCCCompilers
```

The script requires environment variables to locate compiler binaries:

| Environment Variable | Purpose | Required For |
|---------------------|---------|--------------|
| `IDO_CC` | Path to recompiled IDO cc binary | MIPS test generation |
| `MWCC_CC` | Path to PowerPC cc binary (mwcceppc.exe) | PowerPC test generation |
| `WINE` | Path to wine or wibo binary | MWCC on Linux |

If a compiler is not available, the script logs a warning and skips tests for that architecture.

**Sources:** [tests/add_test.py:32-54](), [tests/add_test.py:25-30]()

## Compiler Configuration

### MIPS Compilers (IDO)

The `Compiler` dataclass encapsulates a compiler configuration with its command-line flags:

```mermaid
classDiagram
    class Compiler {
        +str name
        +List[str] cc_command
        +with_cc_flags(flags) Compiler
    }
    
    class IDOCompiler["IDO Compiler Variants"] {
        irix-g: -g -mips2
        irix-o2: -O2 -mips2
    }
    
    class MWCCCompiler["MWCC Compiler Variants"] {
        mwcc-o4p: -O4,p
    }
    
    Compiler <|-- IDOCompiler
    Compiler <|-- MWCCCompiler
```

IDO compiler configurations generated by `get_ido_compilers()`:

**irix-g** (debug build):
- Base flags: `-c -Wab,-r4300_mul -non_shared -G 0 -Xcpluscomm -fullwarn -wlint -woff 819,820,852,821,827,826 -signed`
- Additional: `-g -mips2`

**irix-o2** (optimized build):
- Base flags: Same as irix-g
- Additional: `-O2 -mips2`

**Sources:** [tests/add_test.py:57-92](), [tests/add_test.py:66-84]()

### PowerPC Compilers (MWCC)

MWCC compiler configuration generated by `get_mwcc_compilers()`:

**mwcc-o4p** (optimized build):
- Base flags: `-c -Cpp_exceptions off -proc gekko -fp hard -enum int -nodefaults`
- Additional: `-O4,p`

On Linux systems, if `MWCC_CC` points to a `.exe` file, the `WINE` binary is prepended to the command.

**Sources:** [tests/add_test.py:95-126]()

## Compilation Process

```mermaid
sequenceDiagram
    participant User
    participant AddTest["add_test.py"]
    participant Compiler
    participant TempFile["Temporary .o file"]
    participant Disassembler
    participant OutputFile["Assembly .s file"]
    
    User->>AddTest: Provide orig.c
    AddTest->>Compiler: run_compile()
    Compiler->>TempFile: Create temporary object file
    Compiler->>Compiler: do_compilation_step()
    Compiler-->>TempFile: Write object code
    
    alt MIPS (IDO)
        AddTest->>Disassembler: disassemble_mips_elf()
        Disassembler->>Disassembler: spimdisasm.elfObjDisasm
        Disassembler-->>OutputFile: Write assembly
    else PowerPC (MWCC)
        AddTest->>Disassembler: disassemble_ppc_elf()
        Disassembler->>Disassembler: ppc_disasm module
        Disassembler-->>OutputFile: Write assembly
        AddTest->>OutputFile: Create flags file
    end
    
    AddTest-->>User: Success message
```

**Sources:** [tests/add_test.py:166-182](), [tests/add_test.py:153-163]()

### Compilation Step

The `do_compilation_step()` function invokes the compiler:

```
compiler.cc_command + ["-o", temp_o_file, in_file]
```

This produces a temporary object file that is then disassembled.

**Sources:** [tests/add_test.py:153-163]()

### MIPS Disassembly

For MIPS/IDO compilers, `disassemble_mips_elf()` invokes spimdisasm:

```
python -m spimdisasm.elfObjDisasm --Mreg-names o32 --quiet <temp_file> -
```

The output is written directly to the target `.s` file.

**Sources:** [tests/add_test.py:136-150]()

### PowerPC Disassembly

For PowerPC/MWCC compilers:
1. The ELF object file is parsed using the `ppc_disasm.disassemble_ppc_elf()` function
2. The disassembled output is written to the `.s` file
3. A flags file is created (if it doesn't exist) with the content `--target ppc-mwcc-c`

**Sources:** [tests/add_test.py:176-178](), [tests/add_test.py:192-196]()

## ELF File Parsing

The `elf_file.py` module provides ELF parsing capabilities used by the disassemblers:

```mermaid
classDiagram
    class ElfFile {
        +Dict[str, ElfSection] sections
        +Dict[str, ElfSymbol] symbols
        +parse(data: bytes) ElfFile
    }
    
    class ElfSection {
        +int address
        +str name
        +bytes data
        +Dict[int, ElfRelocation] relocations
        +Dict[int, ElfSymbol] symbols
    }
    
    class ElfSymbol {
        +int offset
        +str name
        +Optional[ElfSection] section
    }
    
    class ElfRelocation {
        +int section_offset
        +ElfSymbol symbol
        +int symbol_offset
        +int relocation_type
    }
    
    ElfFile "1" --> "*" ElfSection
    ElfFile "1" --> "*" ElfSymbol
    ElfSection "1" --> "*" ElfRelocation
    ElfSection "1" --> "*" ElfSymbol
    ElfRelocation --> ElfSymbol
```

The parser extracts:
- **Sections**: Program data (`.text`, `.data`, `.bss`, etc.) from `SHT_PROGBITS` and `SHT_NOBITS` section types
- **Symbols**: Function and variable symbols from the `SHT_SYMTAB` section
- **Relocations**: References between sections from `SHT_REL` and `SHT_RELA` sections

This information is used by architecture-specific disassemblers to produce accurate assembly output with proper symbol names and relocation annotations.

**Sources:** [tests/elf_file.py:1-224](), [tests/elf_file.py:11-33](), [tests/elf_file.py:41-223]()

## Test Directory Structure

Each test case follows a consistent directory structure:

```
tests/end_to_end/
└── TEST_NAME/
    ├── orig.c              # Original C source (or orig.cpp)
    ├── irix-g.s            # MIPS debug assembly
    ├── irix-o2.s           # MIPS optimized assembly
    ├── irix-o2-out.c       # Expected decompilation output
    ├── mwcc-o4p.s          # PowerPC assembly
    ├── mwcc-o4p-flags.txt  # PowerPC decompilation flags
    └── mwcc-o4p-out.c      # Expected PowerPC output
```

**Files generated by `add_test.py`:**
- `<compiler>.s`: Assembly output for each compiler configuration
- `<compiler>-flags.txt`: Decompilation flags (PowerPC only, created if missing)

**Files created manually:**
- `orig.c` or `orig.cpp`: Original source code
- `<compiler>-out.c`: Expected decompilation output (added after verifying correctness)

**Sources:** [tests/add_test.py:187-196]()

## Example Usage

### Creating a New Test

1. Create a test directory and source file:
```bash
mkdir -p tests/end_to_end/my_test
cat > tests/end_to_end/my_test/orig.c << 'EOF'
int test(int x, int y) {
    return x + y;
}
EOF
```

2. Generate assembly for all available compilers:
```bash
export IDO_CC=/path/to/ido/cc
export MWCC_CC=/path/to/mwcceppc.exe
export WINE=/usr/bin/wine

./tests/add_test.py tests/end_to_end/my_test/orig.c
```

3. The script generates:
   - `tests/end_to_end/my_test/irix-g.s`
   - `tests/end_to_end/my_test/irix-o2.s`
   - `tests/end_to_end/my_test/mwcc-o4p.s`
   - `tests/end_to_end/my_test/mwcc-o4p-flags.txt`

4. Run m2c on the generated assembly and verify output:
```bash
./m2c.py tests/end_to_end/my_test/irix-o2.s
```

5. Create expected output files after verifying correctness:
```bash
./m2c.py tests/end_to_end/my_test/irix-o2.s > tests/end_to_end/my_test/irix-o2-out.c
```

**Sources:** [tests/add_test.py:226-241]()

### Updating Existing Tests

To regenerate assembly for an existing test (e.g., after modifying `orig.c`):

```bash
./tests/add_test.py tests/end_to_end/my_test/orig.c
```

This overwrites existing `.s` files with freshly compiled assembly. Expected output files (`-out.c`) should be manually reviewed and updated if necessary.

**Sources:** [tests/add_test.py:184-199]()

## Example Test Cases

### Bitfield Operations Test

The `rlwimi` test demonstrates PowerPC bitfield operations:

**Source:** [tests/end_to_end/rlwimi/orig.c:1-22]()
```c
struct foo {
    int a: 1;
    unsigned int b: 1;
    int c: 5;
    unsigned int d: 5;
};

struct foo x;
struct foo y;

int test(char * ptr) {
    x.a = ptr[0];
    x.b = ptr[1];
    x.c = ptr[2];
    x.d = ptr[3];
    
    y.a = 1;
    y.b = 0;
}
```

**Generated assembly:** [tests/end_to_end/rlwimi/mwcc-o4p.s:1-44]()

The assembly uses PowerPC `rlwimi` (Rotate Left Word Immediate then Mask Insert) instructions for bitfield manipulation.

**Configuration:** [tests/end_to_end/rlwimi/mwcc-o4p-flags.txt:1-2]()
```
--target ppc-mwcc-c
```

### Complex Control Flow Test

The `andor_mixed` test validates boolean expression decompilation:

**Expected output:** [tests/end_to_end/andor_mixed/mwcc-o4p-out.c:1-51]()

This test includes nested conditions with mixed AND/OR operations, demonstrating m2c's ability to reconstruct complex boolean logic from optimized assembly.

**Sources:** [tests/end_to_end/rlwimi/orig.c:1-22](), [tests/end_to_end/andor_mixed/mwcc-o4p-out.c:1-51]()

## Error Handling

The script handles several error conditions:

| Error Condition | Behavior |
|----------------|----------|
| Missing environment variable | Log error, skip architecture |
| Invalid file path | Log error, skip file |
| Compilation failure | Log exception, continue to next compiler |
| Missing compiler binary | Log warning, skip architecture |

If no compilers are available, the script exits with code 2.

**Sources:** [tests/add_test.py:32-54](), [tests/add_test.py:221-224](), [tests/add_test.py:197-198]()

## Logging

The script uses Python's `logging` module with two levels:

- **INFO** (default): Compilation progress and success messages
- **DEBUG** (`--debug` flag): Detailed compilation commands and internal operations

Example output:
```
[INFO] Compiling tests/end_to_end/my_test/orig.c to tests/end_to_end/my_test/irix-o2.s using: /path/to/cc -c -O2 -mips2 ...
[INFO] Successfully wrote disassembly to tests/end_to_end/my_test/irix-o2.s.
```

**Sources:** [tests/add_test.py:18-22](), [tests/add_test.py:166-181]()

## Integration with Test Runner

Generated tests are automatically discovered and executed by `run_tests.py`. The test runner:

1. Finds all `.s` files in `tests/end_to_end/` directories
2. Decompiles each assembly file using m2c
3. Compares output to the corresponding `-out.c` file
4. Reports pass/fail status

See [Test Orchestration](#5.1) for details on test execution.

**Sources:** [tests/add_test.py:1-246]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for the m2c decompiler project. The CI/CD system automates testing, type checking, and code formatting validation for every code change pushed to the repository.

For information about the test orchestration system itself, see [Test Orchestration](#5.1). For details on how tests are structured and what they validate, see [End-to-End Tests](#5.2).

---

## System Overview

The m2c CI/CD pipeline runs automatically on every push to the `master` branch and on all pull requests. The pipeline ensures code quality through three primary validation stages:

1. **Test Execution** - Runs the full test suite via `run_tests.py`
2. **Type Checking** - Validates type annotations using `mypy`
3. **Format Checking** - Ensures code follows `black` formatting standards

The entire pipeline is defined in a single GitHub Actions workflow file and uses Poetry for dependency management.

**Sources:** [.github/workflows/python-app.yml:1-34](), [pyproject.toml:1-34]()

---

## GitHub Actions Workflow

### Workflow Configuration

The primary CI/CD workflow is defined in `.github/workflows/python-app.yml`. The workflow is triggered on two events:

| Event Type | Trigger Condition |
|-----------|------------------|
| Push | Any push to the `master` branch |
| Pull Request | Any pull request regardless of target branch |

The workflow runs on a single job named `build` that executes on `ubuntu-latest` runners.

**Sources:** [.github/workflows/python-app.yml:1-11]()

### Workflow Execution Diagram

```mermaid
flowchart TD
    Trigger["Push to master or Pull Request"]
    Checkout["actions/checkout@v2<br/>Clone repository"]
    InstallPoetry["pipx install poetry<br/>Install Poetry package manager"]
    SetupPython["actions/setup-python@v4<br/>Setup Python 3.8 with cache"]
    InstallDeps["poetry install --with=dev<br/>Install dependencies"]
    RunTests["poetry run ./run_tests.py<br/>Execute test suite"]
    TypeCheck["poetry run mypy<br/>Type checking"]
    FormatCheck["poetry run black --check .<br/>Format validation"]
    Complete["Workflow Complete"]
    
    Trigger --> Checkout
    Checkout --> InstallPoetry
    InstallPoetry --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunTests
    RunTests --> TypeCheck
    TypeCheck --> FormatCheck
    FormatCheck --> Complete
```

**Sources:** [.github/workflows/python-app.yml:13-34]()

### Pipeline Stages

#### Stage 1: Environment Setup

The workflow begins by setting up the build environment:

1. **Repository Checkout** - Uses `actions/checkout@v2` to clone the repository at the specific commit being tested
2. **Poetry Installation** - Installs Poetry via `pipx` to manage Python dependencies
3. **Python Setup** - Uses `actions/setup-python@v4` to install Python 3.8 with Poetry cache enabled

The Poetry cache significantly speeds up subsequent builds by caching installed dependencies between workflow runs.

**Sources:** [.github/workflows/python-app.yml:14-21]()

#### Stage 2: Dependency Installation

```bash
poetry install --with=dev
```

This command installs all dependencies defined in `pyproject.toml`, including the development dependency group. The `--with=dev` flag ensures that testing tools (`mypy`, `black`, `coverage`, `pre-commit`) are installed alongside the main dependencies.

**Sources:** [.github/workflows/python-app.yml:22-24]()

#### Stage 3: Test Execution

```bash
poetry run ./run_tests.py
```

Executes the complete test suite using the test orchestration script. This includes:
- End-to-end decompilation tests
- Project integration tests
- Python unit tests

If any test fails, the entire workflow fails and the commit is marked as failing checks.

**Sources:** [.github/workflows/python-app.yml:25-27]()

#### Stage 4: Type Checking

```bash
poetry run mypy
```

Runs static type analysis on the entire codebase. The `mypy` configuration is defined in the project root and checks all Python files for type correctness. Type checking failures prevent code from being merged.

**Sources:** [.github/workflows/python-app.yml:28-30]()

#### Stage 5: Format Validation

```bash
poetry run black --check .
```

Validates that all Python code conforms to the `black` code formatter standards. The `--check` flag causes the command to fail if any files would be reformatted, without actually modifying them. The `m2c_pycparser/` directory is excluded via configuration in `pyproject.toml`.

**Sources:** [.github/workflows/python-app.yml:31-33](), [pyproject.toml:28-29]()

---

## Quality Assurance Tools

### Tool Configuration Map

```mermaid
graph TB
    subgraph "pyproject.toml Configuration"
        PyProject["[tool.poetry]<br/>Package metadata"]
        DevDeps["[tool.poetry.group.dev.dependencies]<br/>Development tools"]
        BlackConfig["[tool.black]<br/>Formatter exclusions"]
    end
    
    subgraph "Quality Tools"
        MyPy["mypy ^1.10.0<br/>Static type checker"]
        Black["black 24.4.2<br/>Code formatter"]
        Coverage["coverage ^7.2.7<br/>Test coverage analysis"]
        PreCommit["pre-commit ^2.20.0<br/>Git hook manager"]
    end
    
    subgraph "Runtime Dependencies"
        GraphViz["graphviz ^0.20.1<br/>Visualization library"]
    end
    
    DevDeps --> MyPy
    DevDeps --> Black
    DevDeps --> Coverage
    DevDeps --> PreCommit
    BlackConfig --> Black
    PyProject --> GraphViz
```

**Sources:** [pyproject.toml:18-29]()

### Development Dependency Table

| Tool | Version | Purpose |
|------|---------|---------|
| `mypy` | ^1.10.0 | Static type checking for Python code |
| `black` | 24.4.2 | Opinionated code formatter with exact version pin |
| `coverage` | ^7.2.7 | Code coverage measurement during test execution |
| `pre-commit` | ^2.20.0 | Git hook framework for running checks before commits |

**Sources:** [pyproject.toml:22-26]()

### Type Checking with mypy

The `mypy` tool performs static type analysis on all Python files in the m2c codebase. It validates:
- Type annotations on function parameters and return values
- Type consistency across function calls
- Proper use of generic types
- Compatibility with type stubs for external libraries

The workflow runs `mypy` without additional arguments, using configuration from the project root. Type errors are reported as workflow failures.

**Sources:** [.github/workflows/python-app.yml:28-30](), [pyproject.toml:24]()

### Code Formatting with black

The `black` formatter enforces consistent code style across the project. Key configuration:

- **Exact Version Pin**: Version `24.4.2` is pinned exactly (not using `^`) to ensure consistent formatting across all environments
- **Exclusion Pattern**: The `m2c_pycparser/` directory is excluded from formatting via `force-exclude`

The CI pipeline runs `black` in check mode, which validates formatting without modifying files.

**Sources:** [pyproject.toml:26](), [pyproject.toml:28-29](), [.github/workflows/python-app.yml:31-33]()

### Coverage Analysis

The `coverage` package (version ^7.2.7) is installed as a development dependency, enabling code coverage measurement during test execution. While not explicitly invoked in the current GitHub Actions workflow, it is available for local development and can be integrated into the test suite.

**Sources:** [pyproject.toml:25]()

---

## Pre-Commit Hooks

### Local Development Integration

The `pre-commit` framework (version ^2.20.0) allows developers to run the same quality checks locally before pushing code. Pre-commit hooks execute automatically when creating git commits, catching issues early in the development process.

Developers can install pre-commit hooks by running:

```bash
poetry install --with=dev
poetry run pre-commit install
```

Once installed, pre-commit automatically runs configured checks on staged files before each commit completes.

**Sources:** [pyproject.toml:23]()

### Pre-Commit and CI/CD Integration

```mermaid
flowchart LR
    subgraph "Local Development"
        CodeChange["Developer modifies code"]
        GitCommit["git commit"]
        PreCommitHooks["pre-commit hooks<br/>black, mypy, etc."]
        CommitSuccess["Commit succeeds"]
        GitPush["git push"]
    end
    
    subgraph "GitHub Actions CI/CD"
        Trigger["Workflow triggered"]
        RunTests["Run test suite"]
        TypeCheck["Type checking"]
        FormatCheck["Format validation"]
        StatusCheck["Status check passes/fails"]
    end
    
    CodeChange --> GitCommit
    GitCommit --> PreCommitHooks
    PreCommitHooks --> CommitSuccess
    CommitSuccess --> GitPush
    GitPush --> Trigger
    Trigger --> RunTests
    RunTests --> TypeCheck
    TypeCheck --> FormatCheck
    FormatCheck --> StatusCheck
```

**Sources:** [pyproject.toml:23](), [.github/workflows/python-app.yml:1-34]()

---

## Dependency Management

### Poetry Configuration

The project uses Poetry for dependency management, configured in `pyproject.toml`. Key sections:

**Package Metadata:**
```toml
[tool.poetry]
name = "m2c"
version = "0.1.0"
description = "MIPS, ARM and PowerPC decompiler"
```

**Runtime Dependencies:**
```toml
[tool.poetry.dependencies]
python = "^3.8"
graphviz = "^0.20.1"
```

**Development Dependencies:**
```toml
[tool.poetry.group.dev.dependencies]
pre-commit = "^2.20.0"
mypy = "^1.8.0"
coverage = "^7.2.7"
black = "24.4.2"
```

**Sources:** [pyproject.toml:1-27]()

### Dependency Version Constraints

| Constraint Type | Example | Meaning |
|----------------|---------|---------|
| Caret (`^`) | `^3.8` | Compatible with specified version, allows patch and minor updates |
| Exact | `24.4.2` | Must use exactly this version |
| Greater than or equal | `>=3.8` | Any version 3.8 or higher |

The `black` formatter uses an exact version pin to ensure consistent formatting across all development environments and CI runs.

**Sources:** [pyproject.toml:19-26]()

### Poetry Lock File

The `poetry.lock` file contains exact resolved versions of all dependencies and their transitive dependencies. This file is committed to version control to ensure that:

1. All developers use identical dependency versions
2. CI/CD builds are reproducible
3. Dependency updates are intentional and tracked

The lock file includes cryptographic hashes for each package to verify integrity during installation.

**Sources:** [poetry.lock:1-478]()

---

## Workflow Execution Details

### Python Version Strategy

The CI/CD pipeline uses Python 3.8 as the primary testing version:

```yaml
python-version: 3.8
cache: poetry
```

This version is chosen as the minimum supported Python version specified in `pyproject.toml` (`python = "^3.8"`). By testing against the minimum version, the pipeline ensures compatibility across all supported Python versions.

The `cache: poetry` directive enables caching of Poetry's virtual environment and downloaded packages, significantly reducing workflow execution time.

**Sources:** [.github/workflows/python-app.yml:18-21](), [pyproject.toml:19]()

### Workflow Failure Conditions

The workflow fails and marks the commit as failing checks if any of these conditions occur:

1. **Test Failure** - Any test in `run_tests.py` fails or errors
2. **Type Error** - `mypy` reports type inconsistencies
3. **Format Violation** - `black --check` finds improperly formatted code
4. **Dependency Installation Failure** - `poetry install` cannot resolve dependencies

All three validation stages must pass for the workflow to succeed.

**Sources:** [.github/workflows/python-app.yml:25-33]()

### Build Artifacts and Outputs

The current workflow does not generate or upload any build artifacts. All validation is performed through exit codes:

- Exit code `0` - Stage passed
- Non-zero exit code - Stage failed, workflow fails

Test results, type checking output, and formatting violations are only visible in the GitHub Actions logs.

**Sources:** [.github/workflows/python-app.yml:13-34]()

---

## CI/CD and Test Infrastructure Integration

### Complete CI/CD and Testing Architecture

```mermaid
graph TB
    subgraph "Version Control"
        GitPush["git push to master<br/>or Pull Request"]
    end
    
    subgraph "GitHub Actions Runner"
        Workflow["python-app.yml workflow"]
        PoetryEnv["Poetry virtual environment<br/>Python 3.8 + all dependencies"]
    end
    
    subgraph "Test Orchestration Layer"
        RunTestsPy["run_tests.py<br/>Test orchestrator"]
        TestOpts["TestOptions<br/>Configuration parser"]
    end
    
    subgraph "Test Execution"
        E2ETests["End-to-End Tests<br/>tests/end_to_end/"]
        ProjectTests["Project Tests<br/>OoT, MM, Paper Mario"]
        UnitTests["Python Unit Tests<br/>unittest framework"]
    end
    
    subgraph "Quality Validation"
        MyPyCheck["mypy type checker<br/>Validates type annotations"]
        BlackCheck["black formatter<br/>Validates code style"]
    end
    
    subgraph "Results"
        PassStatus["✓ All checks passed"]
        FailStatus["✗ Check failed"]
    end
    
    GitPush --> Workflow
    Workflow --> PoetryEnv
    PoetryEnv --> RunTestsPy
    RunTestsPy --> TestOpts
    TestOpts --> E2ETests
    TestOpts --> ProjectTests
    TestOpts --> UnitTests
    
    E2ETests --> PassStatus
    ProjectTests --> PassStatus
    UnitTests --> PassStatus
    E2ETests --> FailStatus
    ProjectTests --> FailStatus
    UnitTests --> FailStatus
    
    PoetryEnv --> MyPyCheck
    PoetryEnv --> BlackCheck
    MyPyCheck --> PassStatus
    BlackCheck --> PassStatus
    MyPyCheck --> FailStatus
    BlackCheck --> FailStatus
```

**Sources:** [.github/workflows/python-app.yml:1-34](), [pyproject.toml:1-34]()

---

## Entry Points and Command-Line Interface

### Poetry Script Configuration

The `pyproject.toml` defines a script entry point for the m2c command:

```toml
[tool.poetry.scripts]
m2c = "m2c.main:main"
```

This configuration allows invoking the decompiler as `poetry run m2c` after installation. The entry point maps to the `main()` function in [m2c/main.py]().

**Sources:** [pyproject.toml:15-16]()

### Package Distribution Configuration

The project is configured to distribute two packages:

```toml
packages = [{include = "m2c"}, {include = "m2c_pycparser"}]
```

- **m2c** - Main decompiler package
- **m2c_pycparser** - Modified pycparser library for C parsing

The build system uses Poetry Core as the backend:

```toml
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

**Sources:** [pyproject.toml:13](), [pyproject.toml:31-33]()

---

## Summary

The m2c CI/CD pipeline provides automated validation of code quality through:

1. **Comprehensive Test Coverage** - All decompilation tests run automatically on every change
2. **Static Type Safety** - `mypy` ensures type correctness across the codebase
3. **Consistent Code Style** - `black` enforces uniform formatting
4. **Reproducible Builds** - Poetry lock file guarantees identical dependency versions
5. **Fast Feedback** - Poetry caching reduces workflow execution time

The pipeline executes on both `master` branch pushes and all pull requests, preventing broken or improperly formatted code from entering the repository.

**Sources:** [.github/workflows/python-app.yml:1-34](), [pyproject.toml:1-34]()

---

# Page: User Guide

# User Guide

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



This guide provides practical information for using m2c to decompile assembly code. It covers the basic workflows, input/output formats, and common usage patterns. For detailed information on specific topics, see the child pages: [Command-Line Interface](#6.1), [Web Interface](#6.2), [Configuration Options](#6.3), [Project Integration](#6.4), and [Union Field Overrides](#6.5).

For information about m2c's internal architecture and how the decompilation process works, see [Core Architecture](#3). For information about adding tests or contributing code, see [Developer Guide](#7).

## Basic Workflow

m2c translates assembly code into C code through a command-line interface or web interface. The basic workflow involves providing assembly files and optional context files, then receiving decompiled C code as output.

### High-Level Decompilation Flow

```mermaid
graph LR
    subgraph "Input Files"
        ASM["Assembly Files<br/>.s files<br/>(Required)"]
        CTX["Context Files<br/>.c/.h files<br/>(Optional)"]
    end
    
    subgraph "m2c Invocation"
        CLI["m2c.py<br/>Command Line"]
        WEB["website.py<br/>Web Interface"]
    end
    
    subgraph "Configuration"
        TARGET["--target<br/>mips-ido-c, arm-gcc-c, etc."]
        FUNC["--function<br/>Specific function name"]
        FLAGS["Other Options<br/>--context, --globals, etc."]
    end
    
    subgraph "Output"
        CCODE["C Source Code<br/>stdout"]
        SVG["Flow Graph SVG<br/>--visualize"]
        GLOBALS["Global Declarations<br/>--globals=all"]
    end
    
    ASM --> CLI
    ASM --> WEB
    CTX --> CLI
    CTX --> WEB
    
    TARGET --> CLI
    FUNC --> CLI
    FLAGS --> CLI
    
    CLI --> CCODE
    CLI --> SVG
    CLI --> GLOBALS
    
    WEB --> CCODE
```

**Sources:** [README.md:1-93](), [m2c/main.py:74-253]()

### Input File Relationships

```mermaid
graph TD
    subgraph "Assembly Files"
        TEXT[".text section<br/>Function code"]
        DATA[".data section<br/>Initialized globals"]
        RODATA[".rodata section<br/>Read-only data"]
        BSS[".bss section<br/>Uninitialized globals"]
    end
    
    subgraph "Context Files"
        TYPES["Type Definitions<br/>struct, union, typedef"]
        PROTOS["Function Prototypes<br/>Return types & arguments"]
        GLOBALS_CTX["Global Variables<br/>Type & name info"]
        STACK["Stack Structures<br/>_m2c_stack_FUNCNAME"]
    end
    
    subgraph "m2c Processing"
        PARSER["parse_file()<br/>asm_file.py"]
        TYPEMAP["build_typemap()<br/>c_types.py"]
    end
    
    TEXT --> PARSER
    DATA --> PARSER
    RODATA --> PARSER
    BSS --> PARSER
    
    TYPES --> TYPEMAP
    PROTOS --> TYPEMAP
    GLOBALS_CTX --> TYPEMAP
    STACK --> TYPEMAP
    
    PARSER --> OUTPUT["Decompiled C Code"]
    TYPEMAP --> OUTPUT
```

**Sources:** [README.md:16-93](), [m2c/main.py:88-106]()

## Input Requirements

### Assembly Format

m2c expects assembly in GNU `as` format, typically produced by disassemblers like `spimdisasm`. Assembly files must contain function labels marked with directives like `glabel`, `.global`, or architecture-specific markers.

| Directive | Usage | Example |
|-----------|-------|---------|
| `glabel` | MIPS function label | `glabel my_function` |
| `.global` | Generic global symbol | `.global my_function` |
| `thumb_func` / `ARM_FUNC` | ARM function markers | `thumb_func my_function` |

Multiple assembly files can be provided in a single invocation. By default, m2c decompiles all functions found in the `.text` sections of the input files.

**Sources:** [README.md:11-12](), [website.py:20-27]()

### Context Files

Context files are preprocessed C source or header files that provide type information to m2c. They are specified with the `--context` flag and can dramatically improve decompilation quality by providing:

- Struct and union definitions
- Function prototypes with argument types
- Global variable types
- Stack variable layouts (via `struct _m2c_stack_<function_name>`)

Context files are parsed and cached. The cache file for `foo/bar.c` is stored at `foo/bar.m2c` and automatically regenerates when the source changes.

```mermaid
graph LR
    CTX["context.c"]
    CACHE["context.c.m2c"]
    PYCPARSER["pycparser"]
    TYPEMAP["TypeMap"]
    
    CTX -->|"First run"| PYCPARSER
    PYCPARSER --> TYPEMAP
    PYCPARSER --> CACHE
    
    CTX -->|"Subsequent runs"| CACHE
    CACHE -->|"If unchanged"| TYPEMAP
    
    CTX -->|"If modified"| PYCPARSER
```

**Sources:** [README.md:24-25](), [m2c/main.py:102]()

## Output Modes

m2c provides several output modes controlled by command-line flags:

### Normal Decompilation

The default mode outputs decompiled C code to stdout. Use `-f` / `--function` to limit output to specific functions by name or index.

```bash
python3 m2c.py assembly.s --context types.c -f my_function
```

### Visualization

The `--visualize` flag generates SVG flow graphs instead of C code. Two visualization types are available:

| Flag | Output |
|------|--------|
| `--visualize=c` | Flow graph with C-like pseudo-code |
| `--visualize=asm` | Flow graph with assembly instructions |

**Sources:** [README.md:248-259](), [m2c/main.py:206-211]()

### Global Declarations

The `--globals` option controls which global variable declarations and initializers are emitted:

| Value | Behavior |
|-------|----------|
| `used` (default) | Emit declarations for symbols referenced by decompiled functions |
| `all` | Emit declarations for all symbols in `.data`, `.rodata`, `.bss` |
| `none` | Do not emit any global declarations |

When `.data` or `.rodata` sections are provided, m2c generates initializers for variables with known types. This is particularly useful for converting data files without decompiling functions.

**Sources:** [README.md:56-70](), [m2c/main.py:324-333]()

## Common Workflows

### Single Function Decompilation

The most basic workflow decompiles a single function from an assembly file:

```bash
# Decompile the 'test' function
python3 m2c.py input.s -f test

# Decompile with context for better type information
python3 m2c.py input.s --context types.c -f test
```

**Sources:** [README.md:16-22]()

### Multiple Functions with Cross-Function Inference

Decompiling multiple functions together enables limited cross-function type inference:

```bash
# Decompile all functions in the file
python3 m2c.py input.s --context types.c

# Decompile specific functions with inference between them
python3 m2c.py input.s -f func_a -f func_b
```

**Sources:** [README.md:49-54]()

### Data Section Conversion

Convert data/rodata sections to C initializers without decompiling functions:

```bash
# Extract just the data initializers
python3 m2c.py data.s --globals=all

# With context to provide types
python3 m2c.py data.s rodata.s --context types.c --globals=all
```

**Sources:** [README.md:56-70]()

### Multi-Pass Type Refinement

The `--passes` flag controls how many decompilation passes are performed. Each pass may improve type resolution:

```bash
# Run 3 passes for better type inference
python3 m2c.py input.s --context types.c --passes 3
```

Multiple passes are particularly useful when decompiling many interdependent functions.

**Sources:** [m2c/main.py:512-520](), [m2c/main.py:167-190]()

## Target Architecture and Compiler

The `--target` flag specifies the platform, compiler, and language as a triple in the format `platform-compiler-language`:

```mermaid
graph TD
    TARGET["--target FLAG"]
    
    PLATFORM["Platform"]
    COMPILER["Compiler"]
    LANG["Language"]
    
    TARGET --> PLATFORM
    TARGET --> COMPILER
    TARGET --> LANG
    
    PLATFORM --> MIPS["mips, mipsel, mipsee"]
    PLATFORM --> PPC["ppc"]
    PLATFORM --> ARM["arm"]
    
    COMPILER --> IDO["ido"]
    COMPILER --> GCC["gcc"]
    COMPILER --> MWCC["mwcc"]
    
    LANG --> C["c"]
    LANG --> CPP["c++"]
    
    EXAMPLES["Examples:<br/>mips-ido-c<br/>arm-gcc-c<br/>ppc-mwcc-c++"]
```

**Common target strings:**

| Target String | Description |
|--------------|-------------|
| `mips-ido-c` | MIPS with IDO compiler (default) |
| `mips-gcc-c` | MIPS with GCC |
| `mipsel-gcc-c` | MIPS little-endian with GCC |
| `arm-gcc-c` | ARM with GCC (e.g., agbcc) |
| `ppc-mwcc-c++` | PowerPC with CodeWarrior (C++) |

The target affects compiler-specific heuristics, ABI conventions, and language features like C++ name demangling.

**Sources:** [README.md:26-47](), [m2c/options.py:88-131](), [m2c/main.py:500-510]()

## Stack Variable Customization

By default, m2c infers stack variable types and names them based on their stack offset (e.g., `sp10`, `sp14`). You can override this by providing a custom stack struct in the context.

### Workflow

1. Run m2c with `--stack-structs` to generate the inferred stack layout
2. Edit the generated `struct _m2c_stack_<function_name>` to add custom types and names
3. Add the modified struct to your context file
4. Re-run m2c with the context file

```mermaid
graph LR
    INITIAL["Run m2c<br/>--stack-structs"]
    TEMPLATE["struct _m2c_stack_test {<br/>  char pad0[0x20];<br/>  s32 sp20;<br/>  s32 sp24;<br/>};"]
    CUSTOM["struct _m2c_stack_test {<br/>  char pad0[0x20];<br/>  Vec3 position;<br/>  s32 health;<br/>};"]
    FINAL["Run m2c<br/>--context custom.c"]
    
    INITIAL --> TEMPLATE
    TEMPLATE -->|"Manual Edit"| CUSTOM
    CUSTOM --> FINAL
```

The stack struct size must exactly match the detected frame size, or m2c will return an error.

**Sources:** [README.md:86-213]()

## Struct Field Inference

m2c can infer unknown struct fields from the decompiled code. This feature is enabled by default and controlled by `--no-unk-inference`.

### Unknown Field Markers

In context structs, the following fields are treated as "unknown" and can be inferred:

- `char` arrays with names starting with `unk_`: `char unk_10[4];`
- Fields with types starting with `UNK_` or `M2C_UNK`: `UNK_TYPE4 foo;`

When m2c decompiles code that accesses these fields, it will attempt to infer the actual field type and emit an updated struct definition in the output.

**Limitations:** Field inference only works on structs without bitfields or unnamed union fields.

**Sources:** [README.md:72-84]()

## Debugging and Troubleshooting

Several flags help diagnose poor decompilation results:

| Flag | Purpose |
|------|---------|
| `--debug` | Print debug info inline with code |
| `--visualize` | Generate SVG flow graph |
| `--gotos-only` | Disable loop/if detection, use only gotos |
| `--no-andor` | Disable `&&`/`||` detection |
| `--no-switches` | Disable irregular switch detection |
| `--print-assembly` | Include original assembly in output |

For complex control flow issues, use `--visualize` to see the flow graph structure. For difficult-to-read output, try `--gotos-only` for a simpler 1-to-1 translation.

**Sources:** [README.md:236-247](), [m2c/main.py:344-389]()

## Formatting Options

m2c provides extensive formatting options to match project coding styles. These are detailed in [Configuration Options](#6.3). Common options include:

- `--allman` / `--knr`: Brace style
- `--pointer-style`: Pointer asterisk placement (left vs right)
- `--comment-style`: Comment format (multiline, oneline, none)
- `--zfill-constants`: Zero-pad hex constants

**Sources:** [README.md:214-233](), [m2c/main.py:391-497]()

## Integration Patterns

### Standalone Decompilation

Use m2c directly on individual assembly files during reverse engineering:

```bash
python3 m2c.py function.s --context project_types.c -f target_function
```

### Project Integration

For decompilation projects, m2c can process entire directory structures. See [Project Integration](#6.4) for details on integrating with projects like Zelda OoT/MM or Paper Mario.

### Python Package Usage

When installed as a Python package, m2c provides a standalone `m2c` command:

```bash
# Install from git
pip install git+https://github.com/matt-kempster/m2c.git

# Use the command
m2c [options] input.s
```

**Sources:** [README.md:397-422]()

## Web Interface

m2c provides a CGI-based web interface accessible at https://simonsoftware.se/other/m2c.html. The web interface offers:

- Text areas for assembly and context input
- Dropdown menus for target selection and function filtering
- Checkboxes for common options
- Visual flow graph generation
- Dark mode support

The web interface uses the same core decompilation engine as the CLI but with a simplified option set. See [Web Interface](#6.2) for details.

**Sources:** [README.md:14](), [website.py:1-413]()

## Cache Management

Context file parsing is cached to improve performance on subsequent runs. Cache behavior:

- Cache files use the `.m2c` extension (e.g., `context.c.m2c`)
- Caches automatically regenerate when source files change
- Use `--no-cache` to disable caching (e.g., in untrusted environments)
- Cache files can be safely added to `.gitignore`

**Sources:** [README.md:24-25](), [m2c/main.py:280-287]()

## Return Type Handling

m2c infers function return types from the decompiled code. Use `--void` to force a function to return `void`, or provide a function prototype in the context file for accurate return type specification.

**Sources:** [m2c/main.py:528-532](), [m2c/if_statements.py:1441-1444]()

---

# Page: Command-Line Interface

# Command-Line Interface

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



This document describes the command-line interface for m2c, including all available flags and options, how they are parsed, and how they control decompilation behavior. For information about integrating m2c with decompilation projects, see [Project Integration](#6.4). For details on specific configuration behaviors, see [Configuration Options](#6.3).

## Purpose and Scope

The m2c decompiler is primarily invoked via the command line. This page documents the complete command-line interface, including:
- Basic invocation syntax and input file specification
- All command-line flags organized by category
- How options are parsed and validated
- The data structures that hold parsed options
- Common usage patterns and flag combinations

## Basic Invocation

The basic syntax for invoking m2c is:

```bash
python3 m2c.py [options] [-t <target>] [--context <context file>] [-f <function name>] <asmfile>...
```

Or when installed as a Python package:

```bash
m2c [options] [-t <target>] [--context <context file>] [-f <function name>] <asmfile>...
```

At minimum, m2c requires one or more assembly files as input. By default, it decompiles all functions found in the input files to stdout.

**Sources:** [README.md:16-24]()

## Option Categories

Command-line options are organized into five main categories, each controlled by separate argument groups in the parser:

```mermaid
graph TB
    CLI["Command-Line Arguments"]
    
    Input["Input Options Group"]
    Output["Output Options Group"]
    Format["Formatting Options Group"]
    Analysis["Analysis Options Group"]
    Coverage["Coverage Options Group"]
    
    CLI --> Input
    CLI --> Output
    CLI --> Format
    CLI --> Analysis
    CLI --> Coverage
    
    Input --> Files["filenames<br/>--context<br/>--incbin-dir<br/>-D/-U"]
    Output --> Functions["--function<br/>--globals<br/>--stack-structs<br/>--debug<br/>--visualize"]
    Format --> Style["--allman/--knr<br/>--pointer-style<br/>--comment-style<br/>--zfill-constants"]
    Analysis --> Behavior["--target<br/>--passes<br/>--void<br/>--gotos-only<br/>--no-switches"]
    Coverage --> Testing["--coverage<br/>--coverage-html"]
```

**Sources:** [m2c/main.py:262-623]()

### Input Options

Input options control which files are read and how context information is loaded:

| Flag | Type | Description |
|------|------|-------------|
| `filenames` | Positional | One or more assembly files to decompile (required) |
| `--context C_FILE` | Path | Load type information from a preprocessed C file (can be repeated) |
| `--no-cache` | Boolean | Disable caching of parsed context files (`.m2c` cache files) |
| `-D SYM[=VALUE]` | String | Define a preprocessor symbol (can be repeated) |
| `-U SYM` | String | Undefine a preprocessor symbol (can be repeated) |
| `--incbin-dir DIR` | Path | Add search path for `.incbin` directives (can be repeated) |

The `--context` option is particularly important as it enables type inference. Context files are parsed using pycparser and cached in `.m2c` files for performance. Multiple context files can be specified and will be merged.

**Sources:** [m2c/main.py:262-311](), [README.md:24]()

### Output Options

Output options control what is generated and what information is included:

| Flag | Type | Description |
|------|------|-------------|
| `-f FN`, `--function FN` | String | Decompile only the specified function (can be repeated) |
| `--globals {all,used,none}` | Enum | Control emission of global declarations and initializers |
| `--stack-structs` | Boolean | Include template structs for function stack frames |
| `--debug` | Boolean | Print debug info inline with code |
| `--debug-patterns` | Boolean | Dump assembly after each pattern match |
| `--stacktrace` | Boolean | Print internal stack traces for errors |
| `--print-assembly` | Boolean | Print the assembly of each function before its C code |
| `--dump-typemap` | Boolean | Dump type information from context files and exit |
| `--visualize [asm\|c]` | Enum | Generate SVG control flow graph visualization |

The `--globals` option has three modes:
- `used` (default): Emit declarations for symbols referenced by decompiled functions
- `all`: Emit declarations for all symbols in data/rodata/bss sections
- `none`: Emit no global declarations

**Sources:** [m2c/main.py:313-389](), [README.md:56-71]()

### Formatting Options

Formatting options control the style of generated C code:

| Flag | Type | Description |
|------|------|-------------|
| `--valid-syntax` | Boolean | Emit valid C syntax using macros for unknown types |
| `--allman` | Boolean | Put all braces on separate lines |
| `--knr` | Boolean | Put function opening braces on separate lines |
| `--indent-switch-contents` | Boolean | Add extra indentation level for switch contents |
| `--pointer-style {left,right}` | Enum | Control asterisk placement in pointer declarations |
| `--unk-underscore` | Boolean | Use `unk_X` instead of `unkX` for unknown fields |
| `--hex-case` | Boolean | Display case labels in hexadecimal |
| `--comment-style {multiline,oneline,none}` | Enum | Control comment formatting style |
| `--comment-column N` | Integer | Column number to justify comments to (0=disable) |
| `--no-casts` | Boolean | Don't emit any type casts |
| `--zfill-constants` | Boolean | Pad hex constants with 0's to fill their type width |
| `--force-decimal` | Boolean | Force decimal values instead of hex |
| `--deterministic-vars` | Boolean | Name vars by source location instead of incrementing |
| `--descending-regs` | Boolean | Sort variables by descending register number |
| `--backwards-bss` | Boolean | Sort bss variables backwards |

These options are collected into a `CodingStyle` dataclass and used by the `Formatter` class.

**Sources:** [m2c/main.py:391-496](), [m2c/options.py:18-34]()

### Analysis Options

Analysis options control the decompilation algorithm and target platform:

| Flag | Type | Description |
|------|------|-------------|
| `-t`, `--target` | String | Target platform-compiler-language triple (default: `mips-ido-c`) |
| `--passes N` | Integer | Number of translation passes (default: 2) |
| `--stop-on-error` | Boolean | Stop when encountering any error |
| `--void` | Boolean | Assume function returns void |
| `--gotos-only` | Boolean | Disable control flow generation, use gotos |
| `--no-switches` | Boolean | Disable irregular switch detection |
| `--no-andor` | Boolean | Disable detection of `&&` and `\|\|` |
| `--no-unk-inference` | Boolean | Disable type inference on unknown fields |
| `--no-stack-spill` | Boolean | Disable stack spilling detection |
| `--heuristic-strings` | Boolean | Heuristically detect strings in rodata |
| `--reg-vars REGISTERS` | String | Use single variables for specified registers |
| `--goto PATTERN` | String | Emit gotos for branches matching pattern (default: "GOTO") |
| `--disable-gc` | Boolean | Disable Python garbage collection |
| `--union-field STRUCT:FIELD` | String | Specify union field preference (can be repeated) |

The `--target` flag accepts target triples like `mips-ido-c`, `ppc-mwcc-c++`, or `arm-gcc-c`. See [Target Triples](#8.2) for a complete list.

**Sources:** [m2c/main.py:498-623]()

## Argument Parsing Flow

The following diagram shows how command-line arguments flow through the parsing system:

```mermaid
graph TB
    Args["sys.argv[1:]<br/>(List[str])"]
    ParseFlags["parse_flags()<br/>[main.py:256]"]
    Parser["argparse.ArgumentParser"]
    
    Args --> ParseFlags
    ParseFlags --> Parser
    
    Parser --> Groups["Argument Groups"]
    Groups --> Input["Input Options"]
    Groups --> Output["Output Options"]
    Groups --> Format["Formatting Options"]
    Groups --> Analysis["Analysis Options"]
    
    Input --> Files["args.filenames<br/>args.c_contexts<br/>args.incbin_dirs"]
    Output --> Func["args.functions<br/>args.global_decls<br/>args.print_stack_structs"]
    Format --> Style["args.allman<br/>args.pointer_style<br/>args.comment_style"]
    Analysis --> Target["args.target<br/>args.passes<br/>args.ifs"]
    
    Files --> Options["Options dataclass<br/>[options.py:134]"]
    Func --> Options
    Style --> CodingStyle["CodingStyle dataclass<br/>[options.py:18]"]
    Target --> Options
    
    CodingStyle --> Options
    Options --> Run["run(options)<br/>[main.py:74]"]
```

**Sources:** [m2c/main.py:256-709]()

### The `parse_flags()` Function

The `parse_flags()` function is the entry point for command-line parsing. It constructs an `argparse.ArgumentParser` and defines all option groups:

```mermaid
graph LR
    ParseFlags["parse_flags()"]
    
    ParseFlags --> CreateParser["Create ArgumentParser<br/>[main.py:257-260]"]
    CreateParser --> AddGroups["Add Argument Groups<br/>[main.py:262-623]"]
    
    AddGroups --> ParseArgs["parser.parse_args()<br/>[main.py:625]"]
    
    ParseArgs --> Process["Process Special Args<br/>[main.py:626-663]"]
    Process --> RegVars["Parse reg_vars"]
    Process --> Preproc["Parse preproc_defines"]
    Process --> Union["Parse union_field_overrides"]
    
    Process --> BuildCodingStyle["Build CodingStyle<br/>[main.py:632-642]"]
    BuildCodingStyle --> BuildOptions["Build Options<br/>[main.py:670-709]"]
    
    BuildOptions --> Return["Return Options"]
```

After parsing, several special transformations occur:
1. The `--function` arguments are converted to `Union[int, str]` (supporting both function names and indices)
2. The `-D` and `-U` flags are merged into a `preproc_defines` dict
3. The `--union-field` flags are parsed into a `struct_name -> field_name` mapping
4. Mutually exclusive formatting options are validated (e.g., `--allman` vs `--knr`)

**Sources:** [m2c/main.py:256-709]()

## The Options Data Structure

The parsed options are stored in the `Options` dataclass, which is then passed throughout the decompilation pipeline:

```mermaid
classDiagram
    class Options {
        +List~str~ filenames
        +List~Union[int,str]~ function_indexes_or_names
        +bool debug
        +bool void
        +bool ifs
        +bool switch_detection
        +bool andor_detection
        +List~Path~ c_contexts
        +bool use_cache
        +CodingStyle coding_style
        +Target target
        +int passes
        +Dict~str,str~ union_field_overrides
        +formatter() Formatter
    }
    
    class CodingStyle {
        +bool newline_after_function
        +bool newline_after_if
        +bool newline_before_else
        +int switch_indent_level
        +bool pointer_style_left
        +bool unknown_underscore
        +bool hex_case
        +CommentStyle comment_style
        +int comment_column
    }
    
    class Target {
        +PlatformEnum platform
        +ArchEnum arch
        +EndianEnum endian
        +CompilerEnum compiler
        +LanguageEnum language
        +is_big_endian() bool
        +parse(name) Target
    }
    
    class Formatter {
        +CodingStyle coding_style
        +str indent_step
        +bool skip_casts
        +bool zfill_constants
        +indent(line, indent) str
        +with_comments(line, comments) str
        +format_int(val, size_bits) str
    }
    
    Options --> CodingStyle
    Options --> Target
    Options ..> Formatter : creates
    Formatter --> CodingStyle
```

The `Options.formatter()` method creates a `Formatter` instance that is used throughout code generation to format expressions, statements, and types consistently.

**Sources:** [m2c/options.py:134-194](), [m2c/options.py:18-34](), [m2c/options.py:36-131](), [m2c/options.py:209-303]()

## Target Triple Parsing

The `--target` flag accepts a "target triple" of the form `platform-compiler-language`. The `Target.parse()` method handles this parsing with intelligent defaults:

```mermaid
graph TB
    Input["Target String<br/>e.g., 'mips-ido-c'"]
    Split["Split on '-'"]
    
    Input --> Split
    Split --> Platform["Parse Platform<br/>(mips, ppc, arm, etc.)"]
    
    Platform --> DetermineEndian["Determine Endianness<br/>from Platform"]
    DetermineEndian --> DetermineArch["Determine Arch<br/>from Platform"]
    
    DetermineArch --> HasCompiler{Has Compiler<br/>Term?}
    HasCompiler -->|Yes| ParseCompiler["Parse Compiler"]
    HasCompiler -->|No| DefaultCompiler["Use Default:<br/>PPC→mwcc<br/>ARM→gcc<br/>else→ido"]
    
    ParseCompiler --> HasLanguage{Has Language<br/>Term?}
    DefaultCompiler --> HasLanguage
    
    HasLanguage -->|Yes| ParseLanguage["Parse Language"]
    HasLanguage -->|No| DefaultLanguage["Use Default:<br/>MWCC→c++<br/>else→c"]
    
    ParseLanguage --> CreateTarget["Create Target Instance"]
    DefaultLanguage --> CreateTarget
```

Examples of valid target triples:
- `mips-ido-c` (explicit, full specification)
- `mips` (defaults to `mips-ido-c`)
- `ppc` (defaults to `ppc-mwcc-c++`)
- `arm` (defaults to `arm-gcc-c`)
- `mipsel-gcc-c` (little-endian MIPS with GCC)

**Sources:** [m2c/options.py:88-131](), [README.md:26-47]()

## Options Flow Through the System

Once parsed, the `Options` object flows through the entire decompilation pipeline:

```mermaid
graph TB
    ParseFlags["parse_flags()"]
    Options["Options Instance"]
    
    ParseFlags --> Options
    
    Options --> Run["run(options)<br/>[main.py:74]"]
    
    Run --> ParseFiles["Parse Assembly Files<br/>[main.py:91-98]"]
    Run --> BuildTypemap["build_typemap()<br/>(uses options.c_contexts,<br/>options.use_cache)<br/>[main.py:102]"]
    
    Run --> CreateGlobalInfo["Create GlobalInfo<br/>(uses options.target,<br/>options.deterministic_vars)<br/>[main.py:138-147]"]
    
    Run --> BuildFlowgraph["build_flowgraph()<br/>(uses options.debug,<br/>options.debug_patterns)<br/>[main.py:153-161]"]
    
    Run --> TranslateToAst["translate_to_ast()<br/>(passes options)<br/>[main.py:174,198]"]
    
    Run --> GetFunctionText["get_function_text()<br/>(passes options)<br/>[main.py:184,241]"]
    
    GetFunctionText --> BuildBody["build_body()<br/>(uses options.ifs,<br/>options.switch_detection)<br/>[if_statements.py:1366]"]
    
    BuildBody --> Format["Body.format()<br/>(uses options.formatter())"]
```

Key option usages throughout the pipeline:
- **File parsing**: Uses `options.filenames`, `options.incbin_dirs`
- **Type building**: Uses `options.c_contexts`, `options.use_cache`, `options.preproc_defines`
- **Global info**: Uses `options.target`, `options.deterministic_vars`, `options.stack_spill_detection`
- **Flow graph**: Uses `options.debug`, `options.debug_patterns`, `options.goto_patterns`
- **Translation**: Uses `options.void`, `options.unk_inference`, `options.reg_vars`
- **Code generation**: Uses `options.ifs`, `options.switch_detection`, `options.andor_detection`
- **Formatting**: Uses `options.formatter()` which encapsulates all formatting preferences

**Sources:** [m2c/main.py:74-253](), [m2c/if_statements.py:1366-1407]()

## Common Usage Patterns

### Basic Decompilation

```bash
# Decompile all functions in a single file
python3 m2c.py function.s

# Decompile specific function
python3 m2c.py -f my_function function.s
```

### With Context

```bash
# Provide type context from header files
python3 m2c.py --context ctx.c function.s

# Multiple context files
python3 m2c.py --context types.c --context structs.c function.s
```

### Platform-Specific

```bash
# MIPS with IDO compiler (default)
python3 m2c.py --target mips-ido-c function.s

# PowerPC with MWCC (C++)
python3 m2c.py --target ppc-mwcc-c++ function.s

# ARM with GCC
python3 m2c.py --target arm-gcc-c function.s
```

### Debugging Poor Output

```bash
# Disable complex control flow
python3 m2c.py --gotos-only function.s

# Disable switch detection
python3 m2c.py --no-switches function.s

# See debug information
python3 m2c.py --debug function.s

# Visualize control flow
python3 m2c.py --visualize=c function.s > flowgraph.svg
```

### Formatting Preferences

```bash
# K&R style braces
python3 m2c.py --knr function.s

# Pointer asterisk on left
python3 m2c.py --pointer-style left function.s

# No comments
python3 m2c.py --comment-style none function.s

# Zero-fill hex constants
python3 m2c.py --zfill-constants function.s
```

**Sources:** [README.md:16-260]()

## Special Flags

### The `--sanitize-tracebacks` Flag

This internal flag (hidden from `--help`) is used by the test infrastructure to make tracebacks reproducible by removing file paths and line numbers. It should not be used during normal operation.

**Sources:** [m2c/main.py:385-389](), [run_tests.py:86]()

### The `--pdb-translate` Flag

This hidden flag enables dropping into a Python debugger (pdb) during translation, intended for development and debugging of m2c itself.

**Sources:** [m2c/main.py:602-606]()

### The `--valid-syntax` Flag

When enabled, this flag makes m2c emit valid C syntax even for constructs it cannot fully decompile. It uses macros defined in `m2c_macros.h` to represent unknown types or unusual statements. This is particularly useful for feeding output directly to the decomp-permuter without manual editing.

**Sources:** [m2c/main.py:393-398](), [README.md:234]()

## Exit Codes

The `run()` function returns an integer exit code:
- `0`: Success, all functions decompiled without errors
- `1`: One or more errors occurred during decompilation

When `--stop-on-error` is specified, m2c will exit immediately upon encountering the first error. Otherwise, it attempts to decompile all requested functions, reporting errors as C comments in the output.

**Sources:** [m2c/main.py:74-253]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [m2c/if_statements.py](m2c/if_statements.py)
- [m2c/main.py](m2c/main.py)
- [m2c/options.py](m2c/options.py)
- [website.py](website.py)

</details>



This page documents the web interface for m2c, which provides a browser-based way to decompile assembly code without installing m2c locally. The web interface is implemented as a CGI script that wraps the command-line decompiler.

For information about the command-line interface, see [Command-Line Interface](#6.1). For details on configuration options accepted by both interfaces, see [Configuration Options](#6.3).

## Purpose and Architecture

The web interface serves two main purposes:
1. **Online Demo**: Provides a publicly accessible instance at https://simonsoftware.se/other/m2c.html for quick experimentation
2. **Self-Hosting**: Can be deployed on any web server with Python CGI support

The interface is implemented as a single-file CGI script `website.py` that accepts assembly code and context via HTTP POST, invokes the m2c decompiler as a subprocess, and returns formatted results or visualizations.

Sources: [website.py:1-413](), [README.md:14]()

## Request Flow Architecture

```mermaid
sequenceDiagram
    participant Browser
    participant CGI["website.py (CGI)"]
    participant m2c["m2c.py subprocess"]
    participant Context["Temp Context File"]
    
    Browser->>CGI: POST with form data
    Note over CGI: Parse form fields
    
    alt Has context
        CGI->>Context: Write context to temp file
        CGI->>m2c: Execute with --context tempfile
        Context-->>m2c: Read context
    else No context
        CGI->>m2c: Execute without context
    end
    
    CGI->>m2c: Pipe assembly to stdin
    m2c-->>CGI: Return output to stdout/stderr
    
    alt visualize mode
        CGI->>Browser: Content-Type: image/svg+xml
    else normal mode
        CGI->>Browser: Content-Type: text/html
    end
    
    Note over Browser: Store preferences in localStorage
```

**Key Components:**
- **Form Handler**: Processes `cgi.FieldStorage()` to extract assembly source, context, and options
- **Command Builder**: Translates form fields to CLI flags for `m2c.py`
- **Subprocess Execution**: Runs Python subprocess with 15-second timeout
- **Output Formatter**: Wraps decompiler output in HTML or returns raw SVG

Sources: [website.py:29-164]()

## Form Field to CLI Flag Mapping

The CGI script maps web form fields to command-line arguments:

| Form Field | CLI Flag(s) | Purpose |
|------------|------------|---------|
| `source` | `/dev/stdin` | Assembly code piped to stdin |
| `context` | `--no-cache --context {tempfile}` | Context file (temporary) |
| `functionselect` | `--function {name}` | Function to decompile |
| `target` | `--target {value}` | Target triple (arch-compiler-lang) |
| `globals` | `--globals {all\|used\|none}` | Global declaration mode |
| `debug` | `--debug` | Enable debug output |
| `void` | `--void` | Force void return type |
| `noifs` | `--gotos-only` | Disable control flow detection |
| `noswitches` | `--no-switches` | Disable switch detection |
| `noandor` | `--no-andor` | Disable &&/\|\| detection |
| `nocasts` | `--no-casts` | Hide type casts |
| `allman` | `--allman` | Allman brace style |
| `knr` | `--knr` | K&R brace style |
| `extraswitchindent` | `--indent-switch-contents` | Extra switch indentation |
| `leftptr` | `--pointer-style left` | Pointer asterisk position |
| `zfillconstants` | `--zfill-constants` | Zero-fill hex constants |
| `nounkinference` | `--no-unk-inference` | Disable type inference |
| `stackstructs` | `--stack-structs` | Output stack templates |
| `nostackspill` | `--no-stack-spill` | Disable spill detection |
| `descendingregs` | `--descending-regs` | Sort vars descending |
| `backwardsbss` | `--backwards-bss` | Sort bss backwards |
| `visualize` | `--visualize` | Output SVG flowgraph |
| `regvarsselect` + `regvars` | `--reg-vars {registers}` | Register variable mode |
| `comment_style` | `--comment-style {style} --comment-column {N}` | Comment formatting |

Sources: [website.py:36-117]()

## Input Processing

### Assembly Source Handling

The web interface automatically prepends a function label if none is detected:

```python
# website.py lines 33-34
if all(x not in source for x in FUNCTION_START_DIRECTIVES):
    source = "glabel foo\n" + source
```

**Recognized function directives:**
- `glabel`
- `.global`
- `thumb_func`, `arm_func`
- `THUMB_FUNC`, `ARM_FUNC`

This allows users to paste raw instruction sequences without manual labeling.

Sources: [website.py:20-34]()

### Context File Management

When context is provided, the CGI creates a temporary file to pass to m2c:

```mermaid
graph TD
    FormContext["Form field: context"] --> TempFile["tempfile.NamedTemporaryFile"]
    TempFile --> WriteBytes["Write context bytes"]
    WriteBytes --> CloseFile["Close file handle"]
    CloseFile --> BuildCmd["Add --no-cache --context {name}"]
    BuildCmd --> Execute["subprocess.run()"]
    Execute --> AutoDelete["Temp file auto-deleted"]
```

The `--no-cache` flag is used because temporary context files don't persist across requests, making cache files pointless and potentially insecure.

Sources: [website.py:119-131]()

## Output Modes

The interface supports two output modes based on the `visualize` form field:

### Normal Text Output

```mermaid
graph LR
    Subprocess["subprocess.run()"] --> Output["stdout + stderr"]
    Output --> HTMLWrap["Wrap in <pre><plaintext>"]
    HTMLWrap --> DarkMode{"dark mode?"}
    DarkMode -->|yes| DarkCSS["Add dark theme CSS"]
    DarkMode -->|no| Return["Return HTML"]
    DarkCSS --> Return
```

Text output is wrapped in HTML with optional dark mode styling:

```html
<html>
<head>
<style>
body {
    background-color: #454545;
    color: #c0c0c0;
}
</style>
</head>
<body><pre><plaintext>{output}
```

Sources: [website.py:148-164]()

### Visualization SVG Output

When `visualize` is in the form data and the subprocess succeeds (`returncode == 0`), the output is returned as `image/svg+xml`:

```python
# website.py lines 144-146
if "visualize" in form and res.returncode == 0:
    print_headers(content_type="image/svg+xml")
    print(res.stdout.decode("utf-8", "replace"))
```

This allows the browser to directly render the SVG flowgraph generated by `--visualize`.

Sources: [website.py:144-146]()

## Client-Side JavaScript Features

The web page includes extensive JavaScript for improved user experience:

```mermaid
graph TB
    Storage["localStorage"] --> SavedData["mips_to_c_saved_*"]
    SavedData --> Restore["Restore on page load"]
    
    SourceText["source textarea"] --> UpdateFunctions["Parse glabel directives"]
    UpdateFunctions --> FunctionSelect["Update function dropdown"]
    
    Options["Form options"] --> SaveOptions["Save to localStorage"]
    
    RegVarsSelect["regvarsselect dropdown"] --> UpdateUI["Show/hide custom input"]
    
    SidebarCheckbox["usesidebar checkbox"] --> ToggleLayout["Toggle sidebar layout"]
    ToggleLayout --> SetTarget["Set form target=outputframe"]
    
    DarkCheckbox["dark checkbox"] --> ApplyTheme["Toggle dark-theme class"]
```

### Persistent State Management

The interface stores user preferences across sessions:

**Stored Keys:**
- `mips_to_c_saved_source`: Assembly source code
- `mips_to_c_saved_context`: Context file content
- `mips_to_c_saved_options`: JSON object with all option states

Sources: [website.py:317-389]()

### Function Selection

JavaScript automatically parses the assembly source to populate the function dropdown:

```javascript
// Extract function names from glabel directives
for (let match of sourceEl.value.matchAll(/^\s*glabel\s+([A-Za-z0-9_]+)/mg)) {
    var name = match[1];
    // Add to <select> dropdown
}
```

This provides a convenient way to select which function to decompile when multiple functions are present.

Sources: [website.py:346-362]()

### Register Variable Configuration

The register variable selector has a dynamic UI:

```mermaid
stateDiagram-v2
    [*] --> None: Default
    None --> Saved: Select "saved regs"
    None --> All: Select "all regs"
    None --> Custom: Select "custom"
    Custom --> ShowInput: Display text input
    ShowInput --> SetExample: Pre-fill "s0,s1,s2"
    Saved --> HideInput
    All --> HideInput
```

The `[data-regvars]` attribute controls visibility via CSS:

```css
[data-regvars]:not([data-regvars=custom]) [name=regvars] {
    display: none;
}
```

Sources: [website.py:190-192](), [website.py:364-372]()

### Sidebar Mode

The sidebar feature allows inline output viewing:

**Layout Modes:**
```mermaid
graph LR
    Default["Full-width form"] -->|Check usesidebar| Split["Split layout"]
    Split --> Left["Left: Form (flex: 1)"]
    Split --> Right["Right: Output iframe (flex: 1)"]
    Split --> Target["Set target='outputframe'"]
```

When enabled, form submission loads results into an iframe rather than navigating away from the page.

Sources: [website.py:204-213](), [website.py:392-406]()

## Supported Target Platforms

The web interface restricts target selection to a validated list:

```python
if value in (
    "ppc-mwcc-c++",
    "arm-gcc-c",
    "arm-mwcc-c++",
    "mips-ido-c",
    "mips-gcc-c",
    "mipsel-gcc-c",
    "mipsee-gcc-c",
):
    cmd.extend(["--target", value])
```

This prevents arbitrary target strings and ensures only supported combinations are used. For details on target triples, see [Target Triples](#8.2).

Sources: [website.py:66-77]()

## Security Considerations

The web interface includes several security measures:

### Input Sanitization

**Function Name Filtering:**
```python
FUNCTION_ALPHABET = string.ascii_letters + string.digits + "_"
function = "".join(c for c in function if c in FUNCTION_ALPHABET)
```

Only alphanumeric characters and underscores are allowed in function names.

**Register List Filtering:**
```python
REG_ALPHABET = string.ascii_lowercase + string.digits + ","
regvars = "".join(c for c in regvars if c in REG_ALPHABET)
```

Register variable lists are restricted to lowercase letters, digits, and commas.

Sources: [website.py:100-113]()

### Resource Limits

**Execution Timeout:**
```python
res = subprocess.run(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    input=source,
    timeout=15,  # 15 second limit
)
```

The subprocess is killed after 15 seconds to prevent abuse.

### Cache Disabled

Context file caching is explicitly disabled with `--no-cache` to prevent:
1. Filling server disk space with cache files
2. Information leakage between users
3. Stale cache issues with temporary files

Sources: [website.py:124-139]()

## Error Handling

The CGI script uses Python's `cgitb` module for detailed error reporting:

```python
import cgitb
cgitb.enable()
```

When exceptions occur, cgitb generates HTML with:
- Full traceback
- Local variable values
- Source code context
- Environment details

This aids debugging while the `Content-Type` headers ensure errors are properly rendered.

Sources: [website.py:3-4](), [website.py:140-143]()

## HTML Form Structure

The main form uses a flexible layout system:

```mermaid
graph TB
    Form["<form action='?go'>"] --> Main["div.main"]
    Form --> Sidebar["div.sidebar (hidden by default)"]
    
    Main --> AsmArea["Assembly textarea (flex: 20)"]
    Main --> ContextArea["Context textarea (flex: 11)"]
    Main --> Options["Options div"]
    
    Options --> Submit["Submit buttons"]
    Options --> Selects["Dropdowns (function, globals, target, etc)"]
    Options --> Checkboxes["Boolean options"]
    
    Sidebar --> OutputIframe["Output iframe"]
    
    CSS["has-sidebar class"] -->|Toggle| ShowSidebar["Display sidebar, flex layout"]
```

The layout adapts based on the `has-sidebar` class:
- **Normal mode**: Single column, full width
- **Sidebar mode**: Two-column flex layout with equal-width panels

Sources: [website.py:177-213](), [website.py:229-311]()

## Deployment Requirements

To deploy the web interface:

1. **Web Server**: Must support CGI execution (Apache, nginx with CGI module, etc.)
2. **Python**: Python 3 with m2c dependencies installed
3. **Permissions**: CGI script must be executable (`chmod +x website.py`)
4. **CGI Configuration**: Server must map `.py` files or specific paths to CGI handler

**Example Apache configuration:**
```apache
ScriptAlias /m2c /path/to/website.py
<Directory /path/to/>
    Options +ExecCGI
    SetHandler cgi-script
</Directory>
```

The script expects `m2c.py` to be in the same directory as `website.py`:

```python
script_path = os.path.join(os.path.dirname(__file__), "m2c.py")
cmd = ["python3", script_path, "/dev/stdin"]
```

Sources: [website.py:36-37]()

## Dark Mode Implementation

Dark mode is implemented with CSS and syncs with system preferences:

```javascript
// Auto-detect system preference on first visit
if (!savedOptions || !("dark" in savedOptions)) {
    darkModeCheckbox.checked = window.matchMedia("prefers-color-scheme: dark").matches;
}

// Apply theme dynamically
function updateDarkMode() {
    document.documentElement.className = darkModeCheckbox.checked ? "dark-theme" : "";
}
```

**Dark Theme Styles:**
- Background: `#2d2d2d`
- Text: `#c0c0c0`
- Elements: Semi-transparent white overlays (`rgba(255, 255, 255, 0.0225)`)
- Shadows: Black drop shadows for depth

Sources: [website.py:214-226](), [website.py:335-344]()

---

# Page: Configuration Options

# Configuration Options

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



This page provides a comprehensive reference for all configuration options available in m2c, including target specification, formatting preferences, analysis settings, and output control. For practical usage examples and command-line interface details, see [Command-Line Interface](#6.1). For information about integrating m2c with decompilation projects, see [Project Integration](#6.4).

## Overview

m2c's behavior is controlled through a rich set of configuration options stored in the `Options` dataclass [m2c/options.py:134-183](). These options control every aspect of the decompilation process, from target architecture selection to output formatting preferences. Options can be specified via command-line flags [m2c/main.py:256-710]() or through the web interface [website.py:29-412]().

The configuration system is organized into several logical groups:
- **Target specification**: Architecture, compiler, and language selection
- **Formatting options**: Code style and output appearance
- **Analysis options**: Control flow detection, type inference, optimization levels
- **Input/Output options**: File handling, context files, function selection
- **Debugging options**: Internal diagnostics and visualization

## Configuration System Architecture

The following diagram shows how configuration flows through m2c's decompilation pipeline:

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>sys.argv[1:]"]
    WebForm["Web Form Data<br/>cgi.FieldStorage"]
    
    Parse["parse_flags()<br/>m2c/main.py:256"]
    
    Options["Options dataclass<br/>m2c/options.py:134"]
    CodingStyle["CodingStyle<br/>m2c/options.py:18"]
    Target["Target<br/>m2c/options.py:37"]
    
    Formatter["Formatter<br/>m2c/options.py:209"]
    
    Run["run(options)<br/>m2c/main.py:74"]
    
    ArchSelection["Architecture Selection<br/>MipsArch/ArmArch/PpcArch"]
    TypePool["TypePool<br/>with unk_inference flag"]
    GlobalInfo["GlobalInfo<br/>with deterministic_vars,<br/>stack_spill_detection"]
    
    FlowGraph["build_flowgraph()<br/>with print_warnings,<br/>debug_patterns"]
    Translate["translate_to_ast()<br/>with passes count"]
    CodeGen["get_function_text()<br/>with formatting options"]
    
    CLI --> Parse
    WebForm --> Parse
    Parse --> Options
    
    Options --> CodingStyle
    Options --> Target
    Options --> Formatter
    
    Options --> Run
    
    Run --> ArchSelection
    Run --> TypePool
    Run --> GlobalInfo
    Run --> FlowGraph
    Run --> Translate
    Run --> CodeGen
    
    CodingStyle --> Formatter
    Target --> ArchSelection
    Formatter --> CodeGen
```

**Sources**: [m2c/main.py:256-710](), [m2c/options.py:134-183](), [website.py:29-144]()

## Core Configuration Data Structures

The `Options` dataclass contains all configuration parameters. Here's how the major components relate:

```mermaid
classDiagram
    class Options {
        +List~str~ filenames
        +List~Union[int,str]~ function_indexes_or_names
        +Target target
        +CodingStyle coding_style
        +bool debug
        +bool ifs
        +bool switch_detection
        +bool andor_detection
        +bool unk_inference
        +bool stack_spill_detection
        +int passes
        +GlobalDeclsEnum global_decls
        +Dict~str,str~ union_field_overrides
        +formatter() Formatter
    }
    
    class CodingStyle {
        +bool newline_after_function
        +bool newline_after_if
        +bool newline_before_else
        +int switch_indent_level
        +bool pointer_style_left
        +bool unknown_underscore
        +bool hex_case
        +CommentStyle comment_style
        +int comment_column
    }
    
    class Target {
        +PlatformEnum platform
        +ArchEnum arch
        +EndianEnum endian
        +CompilerEnum compiler
        +LanguageEnum language
        +parse(str) Target
        +is_big_endian() bool
    }
    
    class Formatter {
        +CodingStyle coding_style
        +str indent_step
        +bool skip_casts
        +bool zfill_constants
        +bool force_decimal
        +bool descending_regs
        +bool backwards_bss
        +indent(str, int) str
        +format_int(int, int?) str
        +with_comments(str, List~str~) str
    }
    
    Options --> CodingStyle
    Options --> Target
    Options ..> Formatter : creates
    Formatter --> CodingStyle
```

**Sources**: [m2c/options.py:18-34](), [m2c/options.py:37-131](), [m2c/options.py:134-193](), [m2c/options.py:209-303]()

## Target Specification

The `Target` dataclass [m2c/options.py:37-131]() specifies the platform, compiler, and language triple. Targets are parsed from strings like `mips-ido-c` or `ppc-mwcc-c++`.

### Target Triple Format

The target string follows the pattern: `platform-compiler-language`

| Component | Options | Default Behavior |
|-----------|---------|------------------|
| **Platform** | `mips`, `mipsel`, `mipsee`, `ppc`, `arm` | Required |
| **Compiler** | `ido`, `gcc`, `mwcc` | Platform default: `ppc`→`mwcc`, `arm`→`gcc`, others→`ido` |
| **Language** | `c`, `c++` | Compiler default: `mwcc`→`c++`, others→`c` |

### Platform Details

| Platform | Architecture | Endianness | ABI | Notes |
|----------|-------------|------------|-----|-------|
| `mips` | MIPS | Big | O32 | Most N64/PS1/PS2 games |
| `mipsel` | MIPS | Little | O32 | Little-endian MIPS |
| `mipsee` | MIPS | Little | eabi64 | Emotion Engine (PS2) |
| `ppc` | PowerPC | Big | - | GameCube/Wii games |
| `arm` | ARM | Little | - | GBA/DS games |

### Target Parsing Logic

```mermaid
flowchart TD
    Start["Parse target string<br/>'platform-compiler-language'"]
    
    Platform["Parse platform<br/>Target.PlatformEnum"]
    SetEndian["Set endianness<br/>from platform"]
    DeriveArch["Derive arch<br/>from platform"]
    
    HasCompiler{"Has compiler<br/>component?"}
    ParseCompiler["Parse compiler"]
    DefaultCompiler["Use default:<br/>PPC→mwcc, ARM→gcc,<br/>else→ido"]
    
    HasLanguage{"Has language<br/>component?"}
    ParseLanguage["Parse language"]
    DefaultLanguage["Use default:<br/>mwcc→c++,<br/>else→c"]
    
    CreateTarget["Create Target<br/>dataclass"]
    
    Start --> Platform
    Platform --> SetEndian
    SetEndian --> DeriveArch
    DeriveArch --> HasCompiler
    
    HasCompiler -->|Yes| ParseCompiler
    HasCompiler -->|No| DefaultCompiler
    
    ParseCompiler --> HasLanguage
    DefaultCompiler --> HasLanguage
    
    HasLanguage -->|Yes| ParseLanguage
    HasLanguage -->|No| DefaultLanguage
    
    ParseLanguage --> CreateTarget
    DefaultLanguage --> CreateTarget
```

**Command-line flag**: `--target`, `-t` [m2c/main.py:500-510]()

**Sources**: [m2c/options.py:88-131](), [m2c/main.py:500-510](), [README.md:26-48]()

## Formatting Options (CodingStyle)

The `CodingStyle` dataclass [m2c/options.py:18-34]() controls the appearance of generated C code. These options affect code layout, naming conventions, and comment formatting.

### Brace and Indentation Style

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `newline_after_function` | `--allman`, `--knr` | Put opening brace on new line | `False` |
| `newline_after_if` | `--allman` | Put opening brace after `if`/`while` on new line | `False` |
| `newline_before_else` | `--allman` | Put `else` on new line | `False` |
| `switch_indent_level` | `--indent-switch-contents` | Switch body indentation (1 or 2 levels) | `1` |

**Examples**:
- Default (K&R-style): `if (cond) {`
- `--allman`: `if (cond)\n{`
- `--knr`: Only function braces on new line

### Pointer and Type Formatting

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `pointer_style_left` | `--pointer-style left` | `int* ptr` vs `int *ptr` | `False` (right) |
| `unknown_underscore` | `--unk-underscore` | `unk_X` vs `unkX` for unknown fields | `False` |

### Numeric Formatting

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `hex_case` | `--hex-case` | Use hex for `case` labels in switches | `False` |
| `zfill_constants` | `--zfill-constants` | Pad hex constants: `0x0000ABCD` | `False` |
| `force_decimal` | `--force-decimal` | Force decimal for all numbers | `False` |

### Comment Formatting

```mermaid
graph LR
    CommentStyle["CodingStyle.CommentStyle<br/>m2c/options.py:20"]
    
    Multiline["MULTILINE<br/>/* ... */"]
    Oneline["ONELINE<br/>// ..."]
    None["NONE<br/>(no comments)"]
    
    CommentColumn["comment_column<br/>Column number for alignment"]
    
    CommentStyle --> Multiline
    CommentStyle --> Oneline
    CommentStyle --> None
    
    Result["Formatter.with_comments()<br/>m2c/options.py:253"]
    
    Multiline --> Result
    Oneline --> Result
    None --> Result
    CommentColumn --> Result
```

| Option | CLI Flag | Values | Default |
|--------|----------|--------|---------|
| `comment_style` | `--comment-style` | `multiline`, `oneline`, `none` | `multiline` |
| `comment_column` | `--comment-column N` | Column for alignment (0=disable) | `52` |

The `Formatter.with_comments()` method [m2c/options.py:253-281]() applies these settings when generating output.

**Sources**: [m2c/options.py:18-34](), [m2c/main.py:391-496](), [README.md:214-233]()

## Analysis Options

Analysis options control how m2c interprets and transforms assembly code. These options significantly affect the quality and readability of the output.

### Control Flow Detection

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `ifs` | `--gotos-only` (disables) | Detect if/else/while structures | `True` |
| `switch_detection` | `--no-switches` | Detect irregular switch statements | `True` |
| `andor_detection` | `--no-andor` | Detect `&&` and `\|\|` operators | `True` |

**Control flow analysis flow**:

```mermaid
graph TD
    Start["Assembly Function"]
    
    BuildFlow["build_flowgraph()<br/>m2c/flow_graph.py"]
    
    IfsEnabled{"options.ifs?"}
    Reducible{"is_reducible()?"}
    
    BuildBetween["build_flowgraph_between()<br/>Structured control flow<br/>m2c/if_statements.py:1171"]
    BuildNaive["build_naive()<br/>Gotos only<br/>m2c/if_statements.py:1295"]
    
    AndorEnabled{"options.andor_detection?"}
    TryMakeIf["try_make_if_condition()<br/>Complex conditions<br/>m2c/if_statements.py:594"]
    SimpleIf["Simple if statements"]
    
    SwitchEnabled{"options.switch_detection?"}
    TryIrregular["try_build_irregular_switch()<br/>m2c/if_statements.py:734"]
    RegularSwitch["Regular switch only"]
    
    Start --> BuildFlow
    BuildFlow --> IfsEnabled
    
    IfsEnabled -->|True| Reducible
    IfsEnabled -->|False| BuildNaive
    
    Reducible -->|True| BuildBetween
    Reducible -->|False| BuildNaive
    
    BuildBetween --> AndorEnabled
    AndorEnabled -->|True| TryMakeIf
    AndorEnabled -->|False| SimpleIf
    
    BuildBetween --> SwitchEnabled
    SwitchEnabled -->|True| TryIrregular
    SwitchEnabled -->|False| RegularSwitch
```

**Sources**: [m2c/main.py:534-559](), [m2c/if_statements.py:1366-1407](), [m2c/if_statements.py:594-732](), [m2c/if_statements.py:734-959]()

### Type Inference Options

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `unk_inference` | `--no-unk-inference` | Infer types for unknown struct fields and global symbols | `True` |
| `stack_spill_detection` | `--no-stack-spill` | Detect unnecessary stack temporaries in unoptimized code | `True` |
| `passes` | `--passes N`, `-P N` | Number of translation passes for type refinement | `2` |

**Type inference with multiple passes**:

```mermaid
flowchart TD
    Start["Start decompilation<br/>options.passes iterations"]
    
    Pass1["Pass 1<br/>Initial translation"]
    Translate1["translate_to_ast()<br/>m2c/translate.py"]
    TypeUnify1["Type unification<br/>via TypePool"]
    
    Discard1["Discard results<br/>(keep type info)"]
    
    PruneStructs["typepool.prune_structs()<br/>Clean up type data<br/>m2c/main.py:190"]
    
    PassN["Pass N (final)<br/>Final translation"]
    TranslateN["translate_to_ast()<br/>with refined types"]
    
    Output["Generate output<br/>get_function_text()"]
    
    Start --> Pass1
    Pass1 --> Translate1
    Translate1 --> TypeUnify1
    TypeUnify1 --> Discard1
    
    Discard1 --> PruneStructs
    PruneStructs --> PassN
    
    PassN --> TranslateN
    TranslateN --> Output
```

The `TypePool` is configured with `unk_inference` [m2c/main.py:133-137]() to control whether unknown struct fields can be inferred.

**Sources**: [m2c/main.py:511-521](), [m2c/main.py:561-577](), [m2c/main.py:166-191](), [README.md:72-84]()

### Variable Naming Options

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `deterministic_vars` | `--deterministic-vars` | Name vars by ASM location instead of incrementing suffix | `False` |
| `descending_regs` | `--descending-regs` | Sort variables by descending register number | `False` |
| `reg_vars` | `--reg-vars REGISTERS` | Use single variables for specified registers (e.g., `s0,s1`) | `[]` |

**Sources**: [m2c/main.py:479-496](), [m2c/main.py:585-600]()

### Advanced Analysis Options

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `void` | `--void` | Assume function returns void | `False` |
| `heuristic_strings` | `--heuristic-strings` | Detect strings in rodata heuristically | `False` |
| `goto_patterns` | `--goto PATTERN` | Emit goto for branches with substring in comment | `["GOTO"]` |

**Sources**: [m2c/main.py:528-533](), [m2c/main.py:579-583](), [m2c/main.py:592-600]()

## Input/Output Options

### Function Selection

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `function_indexes_or_names` | `-f FN`, `--function FN` | Limit decompilation to specific functions | `[]` (all) |
| `filenames` | Positional args | Input assembly files | Required |

Functions can be specified by name (string) or by index (integer) [m2c/main.py:644-649]().

**Sources**: [m2c/main.py:315-322](), [m2c/main.py:111-129]()

### Context Files

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `c_contexts` | `--context C_FILE` | Parse type information from C headers | `[]` |
| `use_cache` | `--no-cache` (disables) | Cache parsed context for faster reruns | `True` |
| `preproc_defines` | `-D SYM[=VALUE]`, `-U SYM` | Preprocessor symbol definitions | `{}` |

Context files are parsed by `build_typemap()` [m2c/c_types.py]() and cached as `.m2c` files for performance.

**Sources**: [m2c/main.py:270-303](), [README.md:24-25]()

### Include Binary Directories

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `incbin_dirs` | `--incbin-dir DIR` | Search paths for `.incbin` directives | `[]` |

**Sources**: [m2c/main.py:305-311]()

### Global Declarations Output

```mermaid
graph TD
    GlobalDecls["options.global_decls<br/>GlobalDeclsEnum"]
    
    All["ALL<br/>Emit all data/rodata/bss<br/>with initializers"]
    Used["USED (default)<br/>Emit symbols referenced<br/>by decompiled functions"]
    None["NONE<br/>Only emit function<br/>definitions"]
    
    GlobalDecls --> All
    GlobalDecls --> Used
    GlobalDecls --> None
    
    GlobalInfo["GlobalInfo.global_decls()<br/>m2c/translate.py"]
    
    All --> GlobalInfo
    Used --> GlobalInfo
    None --> GlobalInfo
```

| Value | CLI Flag | Effect |
|-------|----------|--------|
| `ALL` | `--globals=all` | Include all globals from data/rodata/bss sections |
| `USED` | `--globals=used` (default) | Include only referenced globals not in context |
| `NONE` | `--globals=none` | No global declarations |

**Sources**: [m2c/main.py:324-333](), [m2c/options.py:136-139](), [README.md:56-71]()

### Stack Structure Templates

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `print_stack_structs` | `--stack-structs` | Output inferred stack variable structs as templates | `False` |

When enabled, outputs `struct _m2c_stack_<function>` declarations that can be customized and passed back via `--context` [README.md:87-213]().

**Sources**: [m2c/main.py:335-342](), [README.md:87-213]()

## Union Field Overrides

The `union_field_overrides` option allows disambiguating which union member to use when accessing union types.

| Option | CLI Flag | Format | Example |
|--------|----------|--------|---------|
| `union_field_overrides` | `--union-field STRUCT:FIELD` | `STRUCT_NAME:FIELD_NAME` | `--union-field MyUnion:int_value` |

Multiple overrides can be specified for different unions. The parsing logic [m2c/main.py:651-663]() validates the format and populates a dictionary mapping struct names to field names.

**Sources**: [m2c/main.py:615-623](), [m2c/main.py:651-663]()

## Output Formatting and Validation

### Syntax Validation

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `valid_syntax` | `--valid-syntax` | Emit valid C syntax using macros for unusual constructs | `False` |
| `skip_casts` | `--no-casts` | Hide all type casts | `False` |

When `valid_syntax` is enabled, the output is more likely to compile directly without manual edits, useful for feeding to `decomp-permuter` [README.md:234]().

**Sources**: [m2c/main.py:393-398](), [m2c/main.py:461-465]()

### Output Ordering

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `backwards_bss` | `--backwards-bss` | Sort bss variables in reverse order | `False` |

**Sources**: [m2c/main.py:492-496]()

## Debugging and Visualization Options

### Debug Output

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `debug` | `--debug` | Include debug info inline (node comments, etc.) | `False` |
| `debug_patterns` | `--debug-patterns` | Dump assembly after each matched pattern | `False` |
| `stacktrace` | `--stacktrace` | Print full stack traces for errors | `False` |
| `print_assembly` | `--print-assembly` | Print input assembly before decompiled output | `False` |

Debug mode adds block comments like `/* Node block_5 */` to the output [m2c/if_statements.py:227-228]().

**Sources**: [m2c/main.py:344-366](), [m2c/if_statements.py:227-228]()

### Visualization

| Option | CLI Flag | Values | Effect |
|--------|----------|--------|--------|
| `visualize_flowgraph` | `--visualize` | `c`, `asm` | Generate SVG control flow graph |

When enabled, outputs an SVG visualization using graphviz instead of C code [m2c/main.py:206-211]().

**Sources**: [m2c/main.py:375-383](), [README.md:248-259]()

### Type Map Inspection

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `dump_typemap` | `--dump-typemap` | Output parsed context type information for debugging | `False` |

**Sources**: [m2c/main.py:368-373](), [m2c/main.py:107-109]()

### Performance Options

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `disable_gc` | `--disable-gc` | Disable Python garbage collection (improves performance) | `False` |
| `stop_on_error` | `--stop-on-error` | Stop immediately on first error | `False` |

Disabling GC [m2c/main.py:717-719]() can improve performance at the risk of running out of memory.

**Sources**: [m2c/main.py:608-613](), [m2c/main.py:522-526](), [m2c/main.py:717-719]()

### Internal Testing Options

| Option | CLI Flag | Effect | Default |
|--------|----------|--------|---------|
| `sanitize_tracebacks` | `--sanitize-tracebacks` | Strip file paths and line numbers from tracebacks | `False` |
| `pdb_translate` | `--pdb-translate` | (Internal debugging) | `False` |

The `sanitize_tracebacks` option is used by the test suite to make test output deterministic [run_tests.py:86]().

**Sources**: [m2c/main.py:385-389](), [m2c/main.py:602-607]()

## Configuration in the Web Interface

The web interface [website.py:29-412]() exposes most configuration options through HTML form fields. Here's how web form parameters map to `Options`:

| Form Parameter | Options Field | Notes |
|----------------|---------------|-------|
| `target` | `target` | Dropdown with platform-compiler-language triples |
| `globals` | `global_decls` | Dropdown: `all`, `used`, `none` |
| `comment_style` | `coding_style.comment_style` | Dropdown with alignment variants |
| `regvarsselect` | `reg_vars` | Select preset or custom register list |
| `debug` | `debug` | Checkbox |
| `void` | `void` | Checkbox |
| `noifs` | `ifs` (negated) | Checkbox for `--gotos-only` |
| `noswitches` | `switch_detection` (negated) | Checkbox |
| `noandor` | `andor_detection` (negated) | Checkbox |
| `allman` / `knr` | `coding_style.newline_after_function` | Mutually exclusive checkboxes |
| `leftptr` | `coding_style.pointer_style_left` | Checkbox |
| `zfillconstants` | `zfill_constants` | Checkbox |
| `nounkinference` | `unk_inference` (negated) | Checkbox |
| `stackstructs` | `print_stack_structs` | Checkbox |
| `nostackspill` | `stack_spill_detection` (negated) | Checkbox |
| `descendingregs` | `descending_regs` | Checkbox |
| `backwardsbss` | `backwards_bss` | Checkbox |

**Sources**: [website.py:38-98](), [website.py:255-300]()

## Summary Table: All Configuration Options

| Category | Option Field | CLI Flag | Type | Default |
|----------|-------------|----------|------|---------|
| **Target** | `target` | `-t`, `--target` | `Target` | `mips-ido-c` |
| **Input** | `filenames` | positional | `List[str]` | required |
| | `c_contexts` | `--context` | `List[Path]` | `[]` |
| | `use_cache` | `--no-cache` (neg) | `bool` | `True` |
| | `preproc_defines` | `-D`, `-U` | `Dict` | `{}` |
| | `incbin_dirs` | `--incbin-dir` | `List[Path]` | `[]` |
| **Output** | `function_indexes_or_names` | `-f`, `--function` | `List[Union[int,str]]` | `[]` |
| | `global_decls` | `--globals` | `GlobalDeclsEnum` | `used` |
| | `print_stack_structs` | `--stack-structs` | `bool` | `False` |
| **Formatting** | `coding_style` | multiple | `CodingStyle` | see below |
| | `valid_syntax` | `--valid-syntax` | `bool` | `False` |
| | `skip_casts` | `--no-casts` | `bool` | `False` |
| | `zfill_constants` | `--zfill-constants` | `bool` | `False` |
| | `force_decimal` | `--force-decimal` | `bool` | `False` |
| | `descending_regs` | `--descending-regs` | `bool` | `False` |
| | `backwards_bss` | `--backwards-bss` | `bool` | `False` |
| **Analysis** | `void` | `--void` | `bool` | `False` |
| | `ifs` | `--gotos-only` (neg) | `bool` | `True` |
| | `switch_detection` | `--no-switches` (neg) | `bool` | `True` |
| | `andor_detection` | `--no-andor` (neg) | `bool` | `True` |
| | `unk_inference` | `--no-unk-inference` (neg) | `bool` | `True` |
| | `stack_spill_detection` | `--no-stack-spill` (neg) | `bool` | `True` |
| | `passes` | `--passes`, `-P` | `int` | `2` |
| | `heuristic_strings` | `--heuristic-strings` | `bool` | `False` |
| | `deterministic_vars` | `--deterministic-vars` | `bool` | `False` |
| | `reg_vars` | `--reg-vars` | `List[str]` | `[]` |
| | `goto_patterns` | `--goto` | `List[str]` | `["GOTO"]` |
| | `union_field_overrides` | `--union-field` | `Dict[str,str]` | `{}` |
| **Debug** | `debug` | `--debug` | `bool` | `False` |
| | `debug_patterns` | `--debug-patterns` | `bool` | `False` |
| | `stacktrace` | `--stacktrace` | `bool` | `False` |
| | `print_assembly` | `--print-assembly` | `bool` | `False` |
| | `visualize_flowgraph` | `--visualize` | `VisualizeTypeEnum?` | `None` |
| | `dump_typemap` | `--dump-typemap` | `bool` | `False` |
| | `stop_on_error` | `--stop-on-error` | `bool` | `False` |
| | `disable_gc` | `--disable-gc` | `bool` | `False` |
| | `sanitize_tracebacks` | `--sanitize-tracebacks` | `bool` | `False` |
| | `pdb_translate` | `--pdb-translate` | `bool` | `False` |

**CodingStyle fields**:

| Field | CLI Flag | Type | Default |
|-------|----------|------|---------|
| `newline_after_function` | `--allman`, `--knr` | `bool` | `False` |
| `newline_after_if` | `--allman` | `bool` | `False` |
| `newline_before_else` | `--allman` | `bool` | `False` |
| `switch_indent_level` | `--indent-switch-contents` | `int` | `1` |
| `pointer_style_left` | `--pointer-style left` | `bool` | `False` |
| `unknown_underscore` | `--unk-underscore` | `bool` | `False` |
| `hex_case` | `--hex-case` | `bool` | `False` |
| `comment_style` | `--comment-style` | `CommentStyle` | `multiline` |
| `comment_column` | `--comment-column` | `int` | `52` |

**Sources**: [m2c/options.py:134-183](), [m2c/options.py:18-34](), [m2c/main.py:256-710]()

---

# Page: Project Integration

# Project Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_tests.py](run_tests.py)
- [tests/end_to_end/array-access/irix-g.s](tests/end_to_end/array-access/irix-g.s)
- [tests/end_to_end/array-access/irix-o2.s](tests/end_to_end/array-access/irix-o2.s)
- [tests/end_to_end/array-access/orig.c](tests/end_to_end/array-access/orig.c)
- [tests/end_to_end/complicated_context/irix-o2-typemap-out.c](tests/end_to_end/complicated_context/irix-o2-typemap-out.c)
- [tests/end_to_end/complicated_context/orig.c](tests/end_to_end/complicated_context/orig.c)

</details>



This page describes how to integrate m2c with real decompilation projects such as Zelda: Ocarina of Time, Majora's Mask, and Paper Mario. Project integration enables m2c to understand project-specific directory structures, automatically locate related assembly files, and apply appropriate compiler settings.

For information about command-line flags used in project integration, see [Configuration Options](#6.3). For details about context files and type parsing, see [Type Parsing from C Headers](#3.3.1).

## Overview

m2c supports two modes of project integration:

1. **Direct invocation** - Using the `--project` flag with `m2c.py` to decompile functions from a project directory
2. **Test integration** - Using the `--project` or `--project-with-context` flags with `run_tests.py` to validate decompilation across an entire project

Project integration automatically:
- Detects project type from directory structure
- Locates related assembly files (.rodata, .data, .bss)
- Applies project-appropriate compiler settings
- Resolves context files for type information

**Sources:** [run_tests.py:207-259]()

## Supported Project Types

m2c recognizes four project types based on directory structure patterns:

| Project Type | Detection Pattern | Example Projects | Assembly Location |
|--------------|-------------------|------------------|-------------------|
| **OoT** | Path contains "oot" | zeldaret/oot | `asm/` directory |
| **MM** | Path contains "mm" | zeldaret/mm | `asm/` directory with `.text.s` suffix |
| **Splat** | Path contains "papermario" | ethteck/papermario | `asm/nonmatchings/` directory |
| **Generic** | Other | doldecomp projects | `asm/` directory |

```mermaid
graph TD
    ProjectDir["Project Directory"]
    Detection["detect_project_type()"]
    OoT["OoT Project<br/>find_tests_oot()"]
    MM["MM Project<br/>find_tests_mm()"]
    Splat["Splat Project<br/>find_tests_splat()"]
    Generic["Generic Project<br/>find_tests_basic()"]
    
    ProjectDir --> Detection
    Detection -->|"'oot' in path"| OoT
    Detection -->|"'mm' in path"| MM
    Detection -->|"'papermario' in path"| Splat
    Detection -->|"other"| Generic
    
    OoT --> OoTFiles["*.s files<br/>+ .rodata.s<br/>+ .rodata2.s"]
    MM --> MMFiles["*.text.s files<br/>+ data/*.s files"]
    Splat --> SplatFiles["nonmatchings/*.s<br/>+ data/*.s files"]
    Generic --> GenericFiles["*.s files"]
```

**Sources:** [run_tests.py:215-236]()

## Directory Structure Recognition

### OoT (Ocarina of Time) Projects

OoT projects have the following structure:

```
project_root/
├── asm/
│   ├── non_matchings/
│   │   ├── code/
│   │   │   ├── function.s
│   │   │   ├── function.rodata.s    # Optional rodata
│   │   │   └── function.rodata2.s   # Optional rodata2
│   │   └── overlays/
│   └── ...
└── ctx.c                            # Optional context file
```

The `find_tests_oot()` function:
1. Recursively searches for `.s` files in the `asm/` directory
2. Skips files ending in `.rodata.s` or `.rodata2.s`
3. For each function file, checks for corresponding rodata files in the same directory
4. Returns a list containing the main file plus any rodata files

**Sources:** [run_tests.py:160-176]()

### MM (Majora's Mask) Projects

MM projects separate code and data:

```
project_root/
├── asm/
│   ├── non_matchings/
│   │   └── code/
│   │       └── function.text.s      # Code only
│   └── overlays/
├── data/
│   ├── code/
│   │   ├── function.data.s          # Data section
│   │   ├── function.rodata.s        # Read-only data
│   │   └── function.bss.s           # BSS section
│   └── ...
└── ctx.c
```

The `find_tests_mm()` function:
1. Searches for `.text.s` files in the `asm/` directory
2. Maps to corresponding `data/` directory by replacing `/asm/` with `/data/`
3. Collects all `.s` files from the data directory
4. Returns the `.text.s` file plus all associated data files

**Sources:** [run_tests.py:178-189]()

### Splat-Based Projects (Paper Mario)

Splat projects use a different organization:

```
project_root/
├── asm/
│   ├── nonmatchings/
│   │   └── area/
│   │       └── file/
│   │           └── function.s
│   └── data/
│       └── area/
│           └── file/
│               ├── data.s
│               ├── rodata.s
│               └── bss.s
└── ctx.c
```

The `find_tests_splat()` function:
1. Searches for `.s` files in `asm/nonmatchings/`
2. Maps to `asm/data/` directory structure (two levels up from function)
3. Collects all `.s` files from the data directory
4. Returns the function file plus all associated data files

**Sources:** [run_tests.py:192-204]()

### Generic Projects

For projects not matching the above patterns, `find_tests_basic()` performs a simple recursive search for all `.s` files in the `asm/` directory without attempting to group related files.

**Sources:** [run_tests.py:154-158]()

## Context Files

Context files (`ctx.c`) provide type information to improve decompilation quality. When using `--project-with-context`, m2c automatically locates and uses the context file from the project root directory.

### Context File Location

```mermaid
graph LR
    ProjectDir["Project Directory"]
    CheckCtx{"ctx.c exists?"}
    UseCtx["--context ctx.c"]
    NoCtx["No context"]
    NamePrefix["Test name prefix<br/>project_ctx"]
    
    ProjectDir --> CheckCtx
    CheckCtx -->|Yes| UseCtx
    CheckCtx -->|No| NoCtx
    UseCtx --> NamePrefix
    NoCtx --> ProjectDir
```

The context file must be named `ctx.c` and located in the project root directory. If using `--project-with-context` but the file doesn't exist, an error is raised.

**Sources:** [run_tests.py:290-297]()

### Context File Usage

When a context file is present:
1. The `--context` flag is automatically added with the path to `ctx.c`
2. Test names are suffixed with `_ctx` to distinguish them
3. All type information from the context file is available during decompilation

Example test case with context:

```python
TestCase(
    name="oot_ctx:non_matchings/code/function.s",
    asm_file=Path("oot/asm/non_matchings/code/function.s"),
    output_file=Path("tests/project/oot_ctx/non_matchings/code/function.c"),
    flags=[
        "--target=mips-ido-c",
        "--stack-structs",
        "--unk-underscore",
        "--deterministic-vars",
        "--context",
        "/path/to/oot/ctx.c"
    ]
)
```

**Sources:** [run_tests.py:243-244]()

## Project-Specific Flags

Each project type has default flags automatically applied:

### OoT Default Flags

```python
base_flags = [
    "--target=mips-ido-c",      # MIPS IDO compiler
    "--stack-structs",          # Treat stack as struct
    "--unk-underscore"          # Use unk_ prefix for unknowns
]
```

**Sources:** [run_tests.py:217]()

### MM Default Flags

```python
base_flags = [
    "--target=mips-ido-c",
    "--stack-structs",
    "--unk-underscore"
]
```

**Sources:** [run_tests.py:220]()

### Paper Mario Default Flags

```python
base_flags = [
    "--target=mips-gcc-c",      # MIPS GCC compiler (not IDO)
    "--stack-structs",
    "--unk-underscore",
    "--pointer-style=left"      # Left-aligned pointer style
]
```

**Sources:** [run_tests.py:223-228]()

### Generic Project Flags

```python
base_flags = [
    "--incbin-dir", str(base_dir),  # Binary include directory
    "--stack-structs",
    "--unk-underscore"
]
```

**Sources:** [run_tests.py:231-236]()

## Multiple Assembly File Handling

When multiple assembly files are associated with a single function, m2c processes them in order:

```mermaid
graph TD
    Main["Main assembly file<br/>(function.s or function.text.s)"]
    Files["Additional files<br/>(.rodata, .data, .bss)"]
    Combined["Combined assembly input"]
    
    Main --> Combined
    Files --> Combined
    Combined --> Decompile["decompile()"]
    
    Main -.->|"flags[0]"| Combined
    Files -.->|"additional args"| Combined
```

The first file is specified via the positional argument, and additional files are passed as extra arguments:

```python
flags = base_flags + [
    "--deterministic-vars",
    str(file_list[0]),           # Main file (positional)
    str(file_list[1]),           # Rodata file
    str(file_list[2])            # Data file
]
```

**Sources:** [run_tests.py:255]()

## Using Project Integration

### Command-Line Usage

To decompile from a project without testing:

```bash
# Basic project integration
python m2c.py --project /path/to/oot function.s

# With context file
python m2c.py --project /path/to/oot --context /path/to/oot/ctx.c function.s
```

### Testing Integration

To run tests on an entire project:

```bash
# Without context file
python run_tests.py --project /path/to/oot

# With context file
python run_tests.py --project-with-context /path/to/oot

# Multiple projects
python run_tests.py \
    --project /path/to/oot \
    --project-with-context /path/to/mm
```

**Sources:** [run_tests.py:416-445]()

### Test Output Structure

Test outputs are stored in `tests/project/{project_name}/`:

```
tests/
└── project/
    ├── oot/                    # Without context
    │   └── non_matchings/
    │       └── code/
    │           └── function.c
    ├── oot_ctx/                # With context
    │   └── non_matchings/
    │       └── code/
    │           └── function.c
    └── papermario_us/          # Multiple versions
        └── ...
```

Test names follow the pattern: `{project_name}[_ctx]:{relative_path}`

Examples:
- `oot:non_matchings/code/z_actor.s`
- `oot_ctx:non_matchings/code/z_actor.s`
- `papermario_us:world/area_mac/mac_00/main.s`

**Sources:** [run_tests.py:285-299]()

## Test Case Structure

A complete test case for project integration contains:

```python
@dataclass(frozen=True, order=True)
class TestCase:
    name: str                    # Test identifier
    asm_file: Path              # Primary assembly file
    output_file: Path           # Expected output location
    flags_path: Optional[Path]  # Optional per-file flags
    flags: List[str]            # Command-line flags
```

Example instantiation:

```python
TestCase(
    name="oot:non_matchings/code/z_actor.s",
    asm_file=Path("oot/asm/non_matchings/code/z_actor.s"),
    output_file=Path("tests/project/oot/non_matchings/code/z_actor.c"),
    flags=[
        "--target=mips-ido-c",
        "--stack-structs",
        "--unk-underscore",
        "--deterministic-vars",
        "oot/asm/non_matchings/code/z_actor.rodata.s"
    ]
)
```

**Sources:** [run_tests.py:35-42](), [run_tests.py:250-257]()

## Project Test Execution Flow

```mermaid
graph TD
    Start["run_tests.py --project DIR"]
    Detect["Detect project type<br/>from directory path"]
    Iterator["Select file iterator<br/>(find_tests_*)"]
    Collect["Collect assembly files"]
    Flags["Apply project-specific flags"]
    Context{"Context file?"}
    AddCtx["Add --context flag"]
    CreateTest["Create TestCase objects"]
    Decompile["Run decompilation"]
    Compare["Compare with expected output"]
    Report["Report results"]
    
    Start --> Detect
    Detect --> Iterator
    Iterator --> Collect
    Collect --> Flags
    Flags --> Context
    Context -->|Yes| AddCtx
    Context -->|No| CreateTest
    AddCtx --> CreateTest
    CreateTest --> Decompile
    Decompile --> Compare
    Compare --> Report
```

**Sources:** [run_tests.py:207-309]()

## Path Resolution

Path handling in project integration resolves relative paths correctly:

```python
# Flags that require path resolution
PATH_FLAGS = {"--context", "--incbin-dir"}

def get_test_flags(flags_path: Path) -> List[str]:
    flags_str = flags_path.read_text()
    flags_list = shlex.split(flags_str)
    for i, flag in enumerate(flags_list):
        if flag not in PATH_FLAGS:
            continue
        if i + 1 >= len(flags_list):
            raise Exception(f"{flags_path} contains {flag} without argument")
        # Resolve relative to flags file location
        flags_list[i + 1] = str(flags_path.parent / flags_list[i + 1])
    return flags_list
```

This ensures that paths specified in per-file flag files are resolved relative to the flag file's location, not the current working directory.

**Sources:** [run_tests.py:21](), [run_tests.py:51-64]()

## Per-File Flag Overrides

Individual assembly files can have custom flags specified in `{filename}-flags.txt`:

```
# Example: function-flags.txt
--target=mips-gcc-c
--context ../ctx.c
--pointer-style=left
```

These flags are:
1. Read from the file with the same base name as the assembly file
2. Parsed using `shlex.split()` to handle quoted arguments
3. Path arguments are resolved relative to the flags file location
4. Combined with project-default flags and extra flags

**Sources:** [run_tests.py:51-64](), [run_tests.py:88-90]()

## Example Integration Scenarios

### Scenario 1: OoT Function with Rodata

```
oot/asm/non_matchings/code/z_message_PAL.s
oot/asm/non_matchings/code/z_message_PAL.rodata.s
```

Processed as:
```bash
m2c.py --target=mips-ido-c --stack-structs --unk-underscore \
    z_message_PAL.s z_message_PAL.rodata.s
```

### Scenario 2: MM Function with Data Files

```
mm/asm/code/function.text.s
mm/data/code/function.data.s
mm/data/code/function.rodata.s
mm/data/code/function.bss.s
```

Processed as:
```bash
m2c.py --target=mips-ido-c --stack-structs --unk-underscore \
    function.text.s function.data.s function.rodata.s function.bss.s
```

### Scenario 3: Paper Mario with Context

```
papermario/asm/nonmatchings/world/area_mac/mac_00/func_80240000_7E7B80.s
papermario/asm/data/world/area_mac/mac_00/data.s
papermario/asm/data/world/area_mac/mac_00/rodata.s
papermario/ctx.c
```

Processed as:
```bash
m2c.py --target=mips-gcc-c --stack-structs --unk-underscore \
    --pointer-style=left --context papermario/ctx.c \
    func_80240000_7E7B80.s data.s rodata.s
```

**Sources:** [run_tests.py:215-256]()

---

# Page: Union Field Overrides

# Union Field Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/types.py](m2c/types.py)
- [tests/end_to_end/union_override/ctx.h](tests/end_to_end/union_override/ctx.h)
- [tests/end_to_end/union_override/test-flags.txt](tests/end_to_end/union_override/test-flags.txt)
- [tests/end_to_end/union_override/test-out.c](tests/end_to_end/union_override/test-out.c)
- [tests/end_to_end/union_override/test.s](tests/end_to_end/union_override/test.s)
- [tests/end_to_end/union_override_samesize/ctx.h](tests/end_to_end/union_override_samesize/ctx.h)
- [tests/end_to_end/union_override_samesize/test-flags.txt](tests/end_to_end/union_override_samesize/test-flags.txt)
- [tests/end_to_end/union_override_samesize/test-out.c](tests/end_to_end/union_override_samesize/test-out.c)
- [tests/end_to_end/union_override_samesize/test.s](tests/end_to_end/union_override_samesize/test.s)

</details>



## Purpose and Scope

This page explains how to use the `--union-field` command-line flag to control which field m2c selects when accessing union members during decompilation. This feature allows users to disambiguate union field access when multiple fields at the same offset could be valid interpretations of the assembly code.

For general information about m2c's type system, see [Type System](#3.3). For configuration options overview, see [Configuration Options](#6.3).

## Problem Statement

When decompiling assembly code that accesses memory through a struct containing a union, m2c must decide which union field is being accessed. Consider this union:

```c
union TestUnion {
    float float_field;
    void *ptr_field;
    int int_field;
};
```

All three fields start at offset 0 within the union. When the assembly loads a 32-bit value from this offset, it could legitimately be interpreted as accessing any of these fields. Without additional guidance, m2c must make an arbitrary choice, which may not match the original source code's intent.

**Sources:** [tests/end_to_end/union_override/ctx.h:1-9]()

---

## Command-Line Flag Syntax

The `--union-field` flag specifies which field to prefer for a given union type. The syntax is:

```
--union-field UNION_NAME:FIELD_NAME
```

| Component | Description |
|-----------|-------------|
| `UNION_NAME` | The name of the union type (not including the `union` keyword) |
| `FIELD_NAME` | The name of the field within that union to prefer |

Multiple `--union-field` flags can be specified to control different unions independently.

**Example usage:**
```bash
m2c --context ctx.h --union-field TestUnion:int_field function.s
```

**Sources:** [tests/end_to_end/union_override/test-flags.txt:1](), [tests/end_to_end/union_override_samesize/test-flags.txt:1]()

---

## How Union Field Selection Works

### Overview Diagram

```mermaid
graph TB
    CLI["Command-Line Flag<br/>--union-field TestUnion:int_field"]
    Parse["options.py<br/>Parse flag into dict"]
    TypePool["TypePool.union_field_overrides<br/>Dict[str, str]"]
    GetField["Type.get_field()<br/>Locate field at offset"]
    CheckUnion{"Is struct<br/>a union?"}
    CheckOverride{"Is preferred<br/>field set?"}
    Filter["Filter possible_fields<br/>to preferred field"]
    Select["Return selected field"]
    
    CLI --> Parse
    Parse --> TypePool
    GetField --> CheckUnion
    CheckUnion -->|Yes| CheckOverride
    CheckUnion -->|No| Select
    CheckOverride -->|Yes| Filter
    CheckOverride -->|No| Select
    Filter --> Select
    TypePool -.Provides overrides.-> CheckOverride
```

**Sources:** [m2c/types.py:46](), [m2c/types.py:508-513]()

---

### Internal Implementation

The union field override mechanism operates in three stages:

#### 1. Parsing Stage

When m2c processes command-line arguments, `--union-field` flags are parsed and stored in the `TypePool` instance:

```python
# TypePool class in types.py
union_field_overrides: Dict[str, str] = field(default_factory=dict)
```

The dictionary maps union type names to the preferred field name.

**Sources:** [m2c/types.py:32-46]()

#### 2. Field Resolution Stage

When the decompiler needs to resolve a field access at a specific offset, `Type.get_field()` is called. For struct types containing unions, this method:

1. Identifies all fields that contain the target offset
2. Checks if the struct is a union
3. If a union field override exists, filters the possible fields

**Sources:** [m2c/types.py:436-560]()

#### 3. Field Selection Logic

```mermaid
graph TD
    Start["get_field(offset, target_size)"]
    IsStruct{"self.is_struct()?"}
    GetFields["fields_containing_offset(offset)"]
    IsUnion{"struct.is_union?"}
    HasOverride{"preferred_union_field<br/>is set?"}
    FilterFields["Filter possible_fields<br/>to matching field"]
    Recurse["Recursively check<br/>each possible field"]
    Return["Return best match"]
    
    Start --> IsStruct
    IsStruct -->|Yes| GetFields
    IsStruct -->|No| Return
    GetFields --> IsUnion
    IsUnion -->|Yes| HasOverride
    IsUnion -->|No| Recurse
    HasOverride -->|Yes| FilterFields
    HasOverride -->|No| Recurse
    FilterFields --> Recurse
    Recurse --> Return
```

The relevant code from `types.py`:

```python
# If the user specified a union field override, filter to just that field
if data.struct.is_union and data.struct.preferred_union_field:
    possible_fields = [
        field
        for field in possible_fields
        if field.name == data.struct.preferred_union_field
    ]
```

**Sources:** [m2c/types.py:508-513]()

---

## Example Use Cases

### Example 1: Disambiguating Different-Typed Fields

Given a union with fields of different types at the same offset:

**Context File (`ctx.h`):**
```c
union TestUnion {
    float float_field;
    void *ptr_field;
    int int_field;
};

struct TestStruct {
    union TestUnion data;
};
```

**Assembly Code:**
```asm
lw    $v0, 0($a0)   # Load from offset 0
sw    $a1, 0($a0)   # Store to offset 0
```

**Without `--union-field`:** m2c might choose `float_field` or `ptr_field` arbitrarily.

**With `--union-field TestUnion:int_field`:**
```c
s32 test(struct TestStruct *arg0, s32 arg1) {
    s32 temp_v0;
    
    temp_v0 = arg0->data.int_field;
    arg0->data.int_field = arg1;
    return temp_v0;
}
```

The decompiled code consistently uses `int_field` for all accesses.

**Sources:** [tests/end_to_end/union_override/ctx.h:1-15](), [tests/end_to_end/union_override/test.s:1-8](), [tests/end_to_end/union_override/test-out.c:1-7]()

---

### Example 2: Disambiguating Same-Sized Struct Fields

When union fields are structs of the same size, the situation is more complex:

**Context File (`ctx.h`):**
```c
typedef struct {
    int x;
    int y;
} IntPair;

typedef struct {
    float a;
    float b;
} FloatPair;

union SameSizeUnion {
    FloatPair floats;
    IntPair ints;
};

struct Container {
    union SameSizeUnion data;
};
```

**Assembly Code:**
```asm
lw    $v0, 0($a0)   # Load first field at offset 0
lw    $v1, 4($a0)   # Load second field at offset 4
```

**With `--union-field SameSizeUnion:ints`:**
```c
s32 test(struct Container *arg) {
    return arg->data.ints.x;
}
```

m2c interprets the access pattern as loading `ints.x` (the `x` field of the `IntPair`) instead of `floats.a`.

**Sources:** [tests/end_to_end/union_override_samesize/ctx.h:1-21](), [tests/end_to_end/union_override_samesize/test.s:1-9](), [tests/end_to_end/union_override_samesize/test-out.c:1-3]()

---

## Data Flow Through the System

```mermaid
graph LR
    subgraph "Input"
        Flag["--union-field<br/>TestUnion:int_field"]
        Context["Context File<br/>ctx.h"]
    end
    
    subgraph "Parsing"
        ParseContext["build_typemap()<br/>Parse struct/union defs"]
        ParseFlag["Parse command-line args"]
    end
    
    subgraph "Type Pool"
        StructDecl["StructDeclaration<br/>tag_name='TestUnion'<br/>is_union=True"]
        Override["union_field_overrides<br/>{'TestUnion': 'int_field'}"]
    end
    
    subgraph "Field Resolution"
        SetPreferred["Set preferred_union_field<br/>on StructDeclaration"]
        GetField["Type.get_field()<br/>Filter by preferred field"]
    end
    
    subgraph "Output"
        Code["Generated C Code<br/>arg0->data.int_field"]
    end
    
    Flag --> ParseFlag
    Context --> ParseContext
    ParseFlag --> Override
    ParseContext --> StructDecl
    Override --> SetPreferred
    StructDecl --> SetPreferred
    SetPreferred --> GetField
    GetField --> Code
```

**Sources:** [m2c/types.py:32-133](), [m2c/types.py:436-560]()

---

## StructDeclaration Integration

The `StructDeclaration` class stores the preferred union field:

| Field | Type | Description |
|-------|------|-------------|
| `is_union` | `bool` | Whether this declaration represents a union |
| `preferred_union_field` | `Optional[str]` | Name of the preferred field (set from `--union-field`) |
| `tag_name` | `Optional[str]` | The union's type name used for matching overrides |

When a `StructDeclaration` is created for a union type, m2c checks the `TypePool.union_field_overrides` dictionary. If an override exists for that union's name, the `preferred_union_field` attribute is set accordingly.

**Sources:** [m2c/types.py:1068-1163]()

---

## Limitations and Considerations

### When Union Field Overrides Apply

Union field overrides only affect field resolution during decompilation. They do not:
- Change the actual type definitions in the output
- Affect non-union struct field selection
- Override explicit casts in the assembly code

### Multiple Overrides

When specifying multiple union field overrides, each applies independently:

```bash
m2c --union-field UnionA:field1 --union-field UnionB:field2 input.s
```

This selects `field1` for `UnionA` and `field2` for `UnionB`.

### Name Matching

The union name used in `--union-field` must exactly match the union's tag name in the context file. Typedef names are not used for matching - the actual union name is required.

**Sources:** [m2c/types.py:46](), [m2c/types.py:508-513]()

---

## Testing

The m2c test suite includes dedicated test cases for union field override functionality:

| Test Directory | Purpose |
|----------------|---------|
| `tests/end_to_end/union_override/` | Tests union with different-typed fields (float, pointer, int) |
| `tests/end_to_end/union_override_samesize/` | Tests union with same-sized struct fields |

Each test includes:
- `ctx.h` - Context file with union definitions
- `test.s` - Assembly code accessing union fields
- `test-flags.txt` - The `--union-field` flag to use
- `test-out.c` - Expected decompiled output

**Sources:** [tests/end_to_end/union_override/test-flags.txt:1](), [tests/end_to_end/union_override_samesize/test-flags.txt:1]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [run_tests.py](run_tests.py)

</details>



This guide provides technical documentation for developers who want to contribute to m2c, extend its functionality, or understand its internal implementation. It covers development environment setup, testing workflows, code organization, and contribution practices.

For practical usage of m2c as a tool, see [User Guide](#6). For detailed implementation of specific subsystems, see [Core Architecture](#3) and [Architecture Support](#4).

## Development Environment Setup

m2c uses Poetry for dependency management and requires Python 3.8 or higher. The development environment includes tools for testing, type checking, and code formatting.

### Installation

Install development dependencies using Poetry:

```bash
poetry install --with=dev
```

This installs the following development tools:
- `mypy` (^1.8.0): Static type checker
- `black` (24.4.2): Code formatter
- `coverage` (^7.2.7): Code coverage measurement
- `pre-commit` (^2.20.0): Git hook framework

Sources: [pyproject.toml:18-26](), [poetry.lock:1-478]()

### Project Entry Points

The main m2c executable is defined as a Poetry script:

```toml
[tool.poetry.scripts]
m2c = "m2c.main:main"
```

This maps the `m2c` command to the `main()` function in `m2c/main.py`.

Sources: [pyproject.toml:15-16]()

## Development Workflow

```mermaid
flowchart TD
    Start["Developer makes code changes"]
    Run["Run local tests:<br/>./run_tests.py"]
    TypeCheck["Run type checker:<br/>poetry run mypy"]
    Format["Run formatter:<br/>poetry run black ."]
    PreCommit["Git commit<br/>(pre-commit hooks)"]
    Push["Push to GitHub"]
    CI["GitHub Actions CI"]
    
    CITests["Run test suite<br/>run_tests.py"]
    CIType["Type check<br/>mypy"]
    CIFormat["Format check<br/>black --check"]
    
    Success["CI passes"]
    Merge["Merge to master"]
    
    Start --> Run
    Run --> TypeCheck
    TypeCheck --> Format
    Format --> PreCommit
    PreCommit --> Push
    Push --> CI
    
    CI --> CITests
    CI --> CIType
    CI --> CIFormat
    
    CITests --> Success
    CIType --> Success
    CIFormat --> Success
    
    Success --> Merge
```

**Development Workflow Diagram**: Shows the complete cycle from code changes through CI validation to merge. All checks must pass before code can be merged.

Sources: [.github/workflows/python-app.yml:1-34](), [pyproject.toml:22-29]()

## Testing Infrastructure

### Test Orchestration Architecture

```mermaid
graph TB
    RunTests["run_tests.py<br/>Main test orchestrator"]
    TestOptions["TestOptions dataclass<br/>Configuration"]
    TestCase["TestCase dataclass<br/>Individual test"]
    
    E2ECreate["create_e2e_tests()<br/>Line 131-151"]
    ProjectCreate["create_project_tests()<br/>Line 207-259"]
    
    RunTest["run_test()<br/>Line 262-269"]
    DecompileCompare["decompile_and_compare()<br/>Line 67-112"]
    DecompileCapture["decompile_and_capture_output()<br/>Line 115-128"]
    
    UnitTests["unittest.defaultTestLoader<br/>Line 345"]
    
    RunTests --> TestOptions
    RunTests --> E2ECreate
    RunTests --> ProjectCreate
    RunTests --> UnitTests
    
    E2ECreate --> TestCase
    ProjectCreate --> TestCase
    
    TestCase --> RunTest
    RunTest --> DecompileCompare
    DecompileCompare --> DecompileCapture
    
    DecompileCapture --> M2CMain["m2c.main.run()"]
```

**Test Infrastructure Components**: Maps key functions and classes in the testing system with their line numbers.

Sources: [run_tests.py:1-507]()

### Test Types

m2c uses three categories of tests:

| Test Type | Location | Purpose | Count Method |
|-----------|----------|---------|--------------|
| End-to-End | `tests/end_to_end/` | Assembly → C comparison | `create_e2e_tests()` |
| Project | `tests/project/` | Real decompilation projects | `create_project_tests()` |
| Unit | `tests/unit/` | Python unittest suite | `unittest.defaultTestLoader.discover()` |

### Test Execution

The `run()` function [run_tests.py:272-365]() orchestrates all test execution:

```python
def run(
    project_dirs: List[Tuple[Path, bool]],
    test_options: TestOptions,
) -> int:
```

Key features:
- **Parallel execution**: Uses `multiprocessing.Pool` when `--parallel` is specified [run_tests.py:319-325]()
- **Test filtering**: Supports regex filtering via `--filter` [run_tests.py:312-313]()
- **Coverage tracking**: Integrates with `coverage.py` [run_tests.py:266-267]()

### Test Case Structure

Each test case is defined by the `TestCase` dataclass [run_tests.py:35-41]():

```python
@dataclass(frozen=True, order=True)
class TestCase:
    name: str
    asm_file: Path
    output_file: Path
    flags_path: Optional[Path] = None
    flags: List[str] = field(default_factory=list)
```

End-to-end tests follow a naming convention:
- Assembly input: `{name}.s`
- Expected output: `{name}-out.c`
- Optional flags: `{name}-flags.txt`

Sources: [run_tests.py:35-41](), [run_tests.py:131-151]()

## Continuous Integration

### GitHub Actions Workflow

```mermaid
flowchart LR
    Trigger["Push/PR Trigger"]
    Checkout["actions/checkout@v2"]
    Poetry["Install Poetry<br/>pipx install poetry"]
    Python["Setup Python 3.8<br/>with Poetry cache"]
    Install["poetry install --with=dev"]
    
    Tests["poetry run ./run_tests.py"]
    TypeCheck["poetry run mypy"]
    FormatCheck["poetry run black --check ."]
    
    Trigger --> Checkout
    Checkout --> Poetry
    Poetry --> Python
    Python --> Install
    Install --> Tests
    Install --> TypeCheck
    Install --> FormatCheck
```

**CI Pipeline**: GitHub Actions workflow that runs on every push to master and on all pull requests.

The workflow is defined in `.github/workflows/python-app.yml` and executes three critical checks:

1. **Test execution** [.github/workflows/python-app.yml:25-27](): Runs the complete test suite via `run_tests.py`
2. **Type checking** [.github/workflows/python-app.yml:28-30](): Validates type hints with mypy
3. **Format checking** [.github/workflows/python-app.yml:31-33](): Ensures code follows Black formatting

All three checks must pass for a build to succeed.

Sources: [.github/workflows/python-app.yml:1-34]()

## Code Quality Tools

### Type Checking with mypy

m2c uses mypy for static type analysis. Configuration is minimal, relying on mypy's defaults. Run type checking locally:

```bash
poetry run mypy
```

The codebase includes type hints throughout, particularly in:
- Data structures (e.g., `TestCase`, `TestOptions`)
- Function signatures in core modules
- Architecture interfaces

Sources: [pyproject.toml:24](), [.github/workflows/python-app.yml:28-30]()

### Code Formatting with Black

Black enforces consistent code style. The configuration excludes the vendored pycparser directory:

```toml
[tool.black]
force-exclude = "/m2c_pycparser/"
```

Format code locally:

```bash
poetry run black .
```

Check formatting without modifying files:

```bash
poetry run black --check .
```

Sources: [pyproject.toml:28-29](), [.github/workflows/python-app.yml:31-33]()

### Code Coverage

The test runner integrates coverage measurement via the `coverage` library [run_tests.py:12]():

```bash
./run_tests.py --coverage --coverage-html htmlcov/
```

This generates an HTML coverage report showing:
- Line coverage percentages
- Branch coverage
- Context-aware coverage (which tests exercise which code)

The coverage configuration [run_tests.py:476]():
- Includes only `src/*` files
- Enables branch coverage tracking
- Optionally emits `.coverage` data file for CI integration

Sources: [run_tests.py:446-501](), [pyproject.toml:25]()

## Running Tests Locally

### Basic Test Execution

Run all tests:

```bash
./run_tests.py
```

Run tests in parallel (4 processes):

```bash
./run_tests.py -j 4
```

Run specific tests matching a pattern:

```bash
./run_tests.py --filter "mips.*div"
```

### Test Options

The `TestOptions` dataclass [run_tests.py:24-32]() configures test execution:

| Option | Flag | Purpose |
|--------|------|---------|
| `should_overwrite` | `--overwrite` | Update expected output files |
| `diff_context` | `--diff-context N` | Lines of diff context (default 3) |
| `filter_re` | `--filter REGEX` | Run tests matching regex |
| `fraction` | `-K N` | Run every Nth test |
| `parallel` | `-j N` | Parallel execution with N processes |
| `extra_flags` | After `--` | Additional flags passed to m2c |

### Updating Test Expectations

When intentionally changing decompiler output, update test expectations:

```bash
./run_tests.py --overwrite
```

This runs all tests and writes their current output to the `-out.c` files, allowing you to review changes via git diff.

Sources: [run_tests.py:24-32](), [run_tests.py:368-445]()

## Project Testing

### Integrating Real Decompilation Projects

m2c supports testing against real decompilation projects. The test runner automatically detects project types and applies appropriate settings.

```mermaid
graph TB
    ProjectDir["Project Directory"]
    
    DetectOOT["Detect 'oot' in path"]
    DetectMM["Detect 'mm' in path"]
    DetectPM["Detect 'papermario' in path"]
    Default["Default/doldecomp"]
    
    OOTFind["find_tests_oot()<br/>Line 160-175"]
    MMFind["find_tests_mm()<br/>Line 178-189"]
    SplatFind["find_tests_splat()<br/>Line 192-204"]
    BasicFind["find_tests_basic()<br/>Line 154-157"]
    
    OOTFlags["Target: mips-ido-c<br/>--stack-structs<br/>--unk-underscore"]
    MMFlags["Target: mips-ido-c<br/>--stack-structs<br/>--unk-underscore"]
    PMFlags["Target: mips-gcc-c<br/>--stack-structs<br/>--unk-underscore<br/>--pointer-style=left"]
    DefaultFlags["--incbin-dir<br/>--stack-structs<br/>--unk-underscore"]
    
    ProjectDir --> DetectOOT
    ProjectDir --> DetectMM
    ProjectDir --> DetectPM
    ProjectDir --> Default
    
    DetectOOT --> OOTFind
    DetectMM --> MMFind
    DetectPM --> SplatFind
    Default --> BasicFind
    
    OOTFind --> OOTFlags
    MMFind --> MMFlags
    SplatFind --> PMFlags
    BasicFind --> DefaultFlags
```

**Project Type Detection**: The test runner automatically configures flags based on project structure.

### Project-Specific File Discovery

Different projects organize assembly files differently:

- **OOT** (`find_tests_oot()`): Looks for `.s` files and associated `.rodata.s`/`.rodata2.s` files [run_tests.py:160-175]()
- **MM** (`find_tests_mm()`): Finds `.text.s` files and corresponding data files [run_tests.py:178-189]()
- **Paper Mario** (`find_tests_splat()`): Searches `nonmatchings/` and links data files [run_tests.py:192-204]()
- **Basic** (`find_tests_basic()`): Simple recursive `.s` file search [run_tests.py:154-157]()

Run project tests:

```bash
./run_tests.py --project /path/to/oot
./run_tests.py --project-with-context /path/to/mm  # Uses ctx.c
```

Sources: [run_tests.py:154-259]()

## Key Development Files

### Repository Structure

| Path | Purpose |
|------|---------|
| `m2c/` | Core decompiler source code |
| `m2c_pycparser/` | Vendored pycparser library |
| `tests/end_to_end/` | End-to-end test cases |
| `tests/unit/` | Python unit tests |
| `tests/project/` | Generated project test outputs |
| `run_tests.py` | Test orchestration script |
| `pyproject.toml` | Poetry project configuration |
| `.github/workflows/` | CI/CD configuration |
| `poetry.lock` | Locked dependency versions |

### Package Configuration

The `pyproject.toml` defines two packages [pyproject.toml:13]():

```toml
packages = [{include = "m2c"}, {include = "m2c_pycparser"}]
```

- `m2c`: Main decompiler package
- `m2c_pycparser`: Modified pycparser for C parsing

Sources: [pyproject.toml:1-34]()

## Making Code Changes

### Development Cycle

1. **Make changes**: Edit source files in `m2c/`
2. **Run tests**: `./run_tests.py -j 4`
3. **Type check**: `poetry run mypy`
4. **Format**: `poetry run black .`
5. **Commit**: Git hooks run pre-commit checks
6. **Push**: CI validates changes

### Pre-commit Hooks

The repository can be configured with pre-commit hooks [pyproject.toml:23]():

```bash
poetry run pre-commit install
```

This automatically runs checks before each commit, preventing commits that would fail CI.

Sources: [pyproject.toml:23]()

## Debugging Test Failures

### Viewing Test Differences

When tests fail, `decompile_and_compare()` [run_tests.py:67-112]() generates unified diffs:

```python
difflib.unified_diff(
    original_contents.splitlines(),
    final_contents.splitlines(),
    n=test_options.diff_context,
)
```

Adjust diff context for more/less detail:

```bash
./run_tests.py --diff-context 10
```

### Debugging Individual Tests

Run a single test with verbose output:

```bash
./run_tests.py --filter "^e2e:control_flow/switch.s$" --debug
```

The `--debug` flag enables detailed logging [run_tests.py:44-48]():

```python
logging.basicConfig(
    format="[%(levelname)s] %(message)s",
    level=logging.DEBUG if debug else logging.INFO,
)
```

### Test Crashes

When m2c crashes during a test, the output file contains:

```
CRASHED

[traceback output]
```

The constant `CRASH_STRING` [run_tests.py:19]() marks crashed tests, and `decompile_and_capture_output()` [run_tests.py:115-128]() captures both stdout and error information.

Sources: [run_tests.py:19](), [run_tests.py:115-128]()

## Dependency Management

### Adding Dependencies

Add runtime dependencies:

```bash
poetry add package-name
```

Add development dependencies:

```bash
poetry add --group dev package-name
```

### Current Dependencies

**Runtime** [pyproject.toml:18-20]():
- `python` (^3.8)
- `graphviz` (^0.20.1)

**Development** [pyproject.toml:22-26]():
- `pre-commit` (^2.20.0)
- `mypy` (^1.8.0)
- `coverage` (^7.2.7)
- `black` (24.4.2)

The `poetry.lock` file [poetry.lock:1-478]() pins exact versions for reproducible builds.

Sources: [pyproject.toml:18-26](), [poetry.lock:1-478]()

## Understanding the Module System

For detailed information about the codebase organization and module responsibilities, see [Code Structure](#7.1).

For step-by-step instructions on extending m2c with new architecture support, see [Adding Architecture Support](#7.2).

For contribution guidelines including code style and testing requirements, see [Contributing Guidelines](#7.3).

---

# Page: Code Structure

# Code Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [run_tests.py](run_tests.py)

</details>



This page provides an overview of m2c's codebase organization, including the directory structure, major modules, key classes, and their responsibilities. For information about the high-level decompilation process, see [Decompilation Pipeline](#3.1). For architecture-specific implementation details, see [Architecture Support](#4).

## Directory Structure

The m2c repository is organized as follows:

```
m2c/
├── m2c.py                    # CLI entry point
├── website.py                # CGI web interface entry point
├── run_tests.py              # Test orchestration
├── m2c/                      # Core decompiler package
│   ├── main.py               # Main orchestrator
│   ├── options.py            # Configuration and command-line options
│   ├── error.py              # Error handling
│   │
│   ├── asm_file.py           # Assembly file parsing
│   ├── asm_instruction.py    # Assembly instruction representation
│   ├── asm_pattern.py        # Assembly-level pattern matching
│   │
│   ├── instruction.py        # Parsed instruction with dependencies
│   ├── flow_graph.py         # Control flow graph construction
│   ├── ir_pattern.py         # IR-level pattern matching
│   │
│   ├── translate.py          # IR translation and expression building
│   ├── evaluate.py           # Instruction evaluation functions
│   ├── if_statements.py      # Control flow structuring
│   │
│   ├── types.py              # Internal type representation
│   ├── c_types.py            # C type parsing (via pycparser)
│   │
│   ├── arch_mips.py          # MIPS architecture backend
│   ├── arch_arm.py           # ARM architecture backend
│   ├── arch_ppc.py           # PowerPC architecture backend
│   │
│   └── demangle_codewarrior.py  # C++ name demangling
│
└── tests/
    ├── end_to_end/           # End-to-end test cases
    ├── project/              # Project integration tests
    └── unit/                 # Python unit tests
```

**Sources:** Repository structure

## Entry Points and Main Orchestration

### Command-Line Interface

The primary entry point is [m2c.py](), which:
1. Parses command-line arguments via `parse_flags()` in [m2c/main.py]()
2. Invokes `run()` in [m2c/main.py]() to perform decompilation
3. Outputs the result to stdout or visualizes the flow graph

The web interface entry point [website.py]() provides a CGI interface that wraps `m2c.main.run()`.

**Diagram: Entry Point Flow**

```mermaid
graph LR
    CLI["m2c.py"]
    Web["website.py"]
    ParseFlags["main.parse_flags()"]
    Run["main.run()"]
    Output["stdout / file"]
    
    CLI --> ParseFlags
    Web --> ParseFlags
    ParseFlags --> Run
    Run --> Output
```

**Sources:** [m2c.py](), [website.py](), [m2c/main.py]()

### Test Infrastructure

[run_tests.py]() orchestrates three types of tests:
- **End-to-end tests**: Individual assembly files with expected C output
- **Project tests**: Integration with real decompilation projects (OoT, MM, Paper Mario)
- **Unit tests**: Python unittest suite

The test runner supports parallel execution via `multiprocessing.Pool`, test filtering by regex, and coverage tracking with the `coverage` library.

**Sources:** [run_tests.py:1-360]()

## Core Module Organization

### Assembly Layer

The assembly layer consists of three main components:

**Diagram: Assembly Module Structure**

```mermaid
graph TB
    AsmFile["AsmFile<br/>(asm_file.py)"]
    AsmInstr["AsmInstruction<br/>(asm_instruction.py)"]
    Instruction["Instruction<br/>(instruction.py)"]
    ArchAsm["ArchAsm<br/>(instruction.py)"]
    
    AsmFile -->|"contains"| Function
    Function -->|"contains"| AsmInstr
    AsmInstr -->|"parsed by"| ArchAsm
    ArchAsm -->|"produces"| Instruction
    
    Function["Function<br/>body: List[Instruction | Label]"]
```

**Sources:** [m2c/asm_file.py:165-227](), [m2c/asm_instruction.py:152-161](), [m2c/instruction.py:106-159]()

| Module | Key Classes | Responsibility |
|--------|-------------|----------------|
| `asm_file.py` | `AsmFile`, `Function`, `Label`, `AsmData`, `AsmDataEntry` | Parse assembly files, organize functions and data sections |
| `asm_instruction.py` | `AsmInstruction`, `Register`, `AsmLiteral`, `AsmAddressMode`, `AsmGlobalSymbol` | Represent raw assembly arguments and instructions |
| `instruction.py` | `Instruction`, `StackLocation`, `InstructionMeta`, `ArchAsm` | Represent parsed instructions with input/output/clobber tracking |

The `AsmInstruction` class is a simple data container for the mnemonic and arguments. The `Instruction` class is created by `ArchAsm.parse()` and includes semantic information like register dependencies, jump targets, and an evaluation function.

**Sources:** [m2c/asm_file.py](), [m2c/asm_instruction.py](), [m2c/instruction.py]()

### Control Flow Layer

**Diagram: Flow Graph Construction**

```mermaid
graph TB
    Function["Function<br/>(asm_file.py)"]
    BuildFlowGraph["build_flowgraph()<br/>(flow_graph.py)"]
    FlowGraph["FlowGraph"]
    
    Function --> BuildFlowGraph
    BuildFlowGraph --> FlowGraph
    
    FlowGraph -->|"contains"| Nodes["Node subclasses"]
    Nodes --> BaseNode
    Nodes --> ConditionalNode
    Nodes --> SwitchNode
    Nodes --> ReturnNode
    Nodes --> TerminalNode
    
    BaseNode -->|"has"| Block
    Block -->|"contains"| InstrRef
    InstrRef -->|"wraps"| Instruction
```

**Sources:** [m2c/flow_graph.py:39-43](), [m2c/flow_graph.py:100-132](), [m2c/flow_graph.py:45-65]()

The `FlowGraph` represents the control flow of a function. Key classes:

| Class | Purpose |
|-------|---------|
| `FlowGraph` | Container for all nodes, dominance analysis, register tracking |
| `Node` | Abstract base for control flow nodes |
| `Block` | Sequence of instructions with no internal branches |
| `InstrRef` | Mutable reference to an `Instruction` within a `Block` |
| `Reference` | Union of `InstrRef`, `PrologueRef`, `EpilogueRef` for register tracking |

The flow graph construction happens in `build_flowgraph()` at [m2c/flow_graph.py:554-732](), which:
1. Splits the function into basic blocks
2. Analyzes jump targets and creates edges
3. Applies architecture-specific ASM patterns
4. Builds dominance tree and analyzes register flow

**Sources:** [m2c/flow_graph.py:554-732](), [m2c/flow_graph.py:39-43](), [m2c/flow_graph.py:100-132]()

### Translation Layer

The translation layer converts assembly instructions into an intermediate representation (IR) consisting of expressions and statements.

**Diagram: Expression Hierarchy**

```mermaid
graph TB
    Expression["Expression<br/>(translate.py)"]
    
    Expression --> Literal
    Expression --> GlobalSymbol
    Expression --> LocalVar
    Expression --> PassedInArg
    Expression --> Var
    Expression --> Cast
    Expression --> UnaryOp
    Expression --> BinaryOp
    Expression --> TernaryOp
    Expression --> FuncCall
    Expression --> StructAccess
    Expression --> ArrayAccess
    Expression --> AddressOf
    Expression --> Condition
    
    Condition --> BinaryOp
    Condition --> UnaryOp
    Condition --> ExprCondition
```

**Sources:** [m2c/translate.py:788-1700]()

| Module | Key Classes/Functions | Responsibility |
|--------|----------------------|----------------|
| `translate.py` | `Expression`, `Statement`, `Arch`, `StackInfo`, `NodeState`, `RegInfo` | Define IR classes, architecture interface for translation |
| `evaluate.py` | `handle_*()`, `deref()`, `make_store()`, `condition_from_expr()` | Implement instruction evaluation logic |

The `Arch` class (in `translate.py`) extends `ArchFlowGraph` and defines the translation interface:

```
Arch (translate.py)
├── function_abi()          # Compute ABI for function calls
├── function_return()       # Compute return value locations
└── base_return_regs        # Default return registers
```

**Sources:** [m2c/translate.py:79-123](), [m2c/evaluate.py:1-67]()

The `StackInfo` class at [m2c/translate.py:278-575]() maintains function-level state during translation, including:
- Stack variable tracking (`local_vars`, `get_stack_var()`)
- Argument tracking (`arguments`, `add_argument()`)
- Type information (`unique_type_map`, `unique_type_for()`)
- Planned variables (`planned_vars`, `reg_vars`)

**Sources:** [m2c/translate.py:278-575]()

### Type System

**Diagram: Type System Architecture**

```mermaid
graph LR
    CHeaders["C Header Files"]
    Pycparser["pycparser"]
    TypeMap["TypeMap<br/>(c_types.py)"]
    TypePool["TypePool<br/>(types.py)"]
    Type["Type<br/>(types.py)"]
    TypeData["TypeData<br/>(types.py)"]
    
    CHeaders --> Pycparser
    Pycparser --> TypeMap
    TypeMap --> TypePool
    TypePool --> Type
    Type --> TypeData
    
    TypeData -.->|"union-find"| TypeData
```

**Sources:** [m2c/c_types.py:1-50](), [m2c/types.py:1-100]()

| Module | Key Classes | Responsibility |
|--------|-------------|----------------|
| `c_types.py` | `TypeMap`, `CType`, `build_typemap()` | Parse C headers with pycparser, extract type information |
| `types.py` | `Type`, `TypeData`, `TypePool`, `StructDeclaration`, `FunctionSignature` | Internal mutable type representation, union-find for unification |

The `Type` class wraps `TypeData` and provides operations:
- `unify()` - Union-find-based type unification
- `get_field()` - Access struct fields by offset
- `get_deref_field()` - Access dereferenced pointer fields
- `get_pointer_target()` - Get pointed-to type

**Sources:** [m2c/types.py:290-800](), [m2c/c_types.py:430-550]()

## Architecture Backend Structure

Each architecture implements a three-layer hierarchy:

**Diagram: Architecture Class Hierarchy**

```mermaid
graph TB
    ArchAsmParsing["ArchAsmParsing<br/>(asm_instruction.py)"]
    ArchAsm["ArchAsm<br/>(instruction.py)"]
    ArchFlowGraph["ArchFlowGraph<br/>(flow_graph.py)"]
    Arch["Arch<br/>(translate.py)"]
    
    ArchAsmParsing -->|"extends"| ArchAsm
    ArchAsm -->|"extends"| ArchFlowGraph
    ArchFlowGraph -->|"extends"| Arch
    
    MipsArch["MipsArch<br/>(arch_mips.py)"]
    ArmArch["ArmArch<br/>(arch_arm.py)"]
    PpcArch["PpcArch<br/>(arch_ppc.py)"]
    
    Arch -->|"implemented by"| MipsArch
    Arch -->|"implemented by"| ArmArch
    Arch -->|"implemented by"| PpcArch
```

**Sources:** [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-43](), [m2c/translate.py:79-123]()

| Layer | Base Class | Key Methods | File |
|-------|-----------|-------------|------|
| **ASM Parsing** | `ArchAsmParsing` | `normalize_instruction()`, `all_regs`, `aliased_regs` | `asm_instruction.py` |
| **Instruction** | `ArchAsm` | `parse()`, `missing_return()` | `instruction.py` |
| **Flow Graph** | `ArchFlowGraph` | `simplify_ir()`, `asm_patterns` | `flow_graph.py` |
| **Translation** | `Arch` | `function_abi()`, `function_return()`, `arg_name()` | `translate.py` |

Each architecture's implementation file (e.g., `arch_mips.py`) contains:
1. The concrete `Arch` subclass (e.g., `MipsArch`)
2. Architecture-specific pattern classes (e.g., `DivPattern`, `ModP2Pattern1`)
3. Instruction evaluation mappings (`instrs`, `stmt_instrs`, `cmp_instrs`)
4. Architecture constants (register lists, magic function names)

**Sources:** [m2c/arch_mips.py:920-1100](), [m2c/arch_arm.py:974-1030](), [m2c/arch_ppc.py:421-500]()

### Architecture-Specific Components

**MIPS Backend** ([m2c/arch_mips.py]()):
- Handles delay slots and branch-likely instructions
- Patterns for division/modulo optimization detection
- IDO and GCC compiler variant support

**ARM Backend** ([m2c/arch_arm.py]()):
- Conditional execution support
- Barrel shifter operations
- Thumb/ARM mode handling
- Pattern for converting conditional instructions to branches

**PowerPC Backend** ([m2c/arch_ppc.py]()):
- Link register and CTR handling
- MWCC C++ support with name demangling
- Built-in function expansion (`_savegpr_`, `_restgpr_`, etc.)
- IR patterns for float/int conversions

**Sources:** [m2c/arch_mips.py](), [m2c/arch_arm.py](), [m2c/arch_ppc.py]()

## Pattern Matching System

m2c uses two types of patterns to recognize and simplify code:

**Diagram: Pattern Matching Layers**

```mermaid
graph TB
    AsmPatterns["ASM Patterns<br/>(asm_pattern.py)"]
    IrPatterns["IR Patterns<br/>(ir_pattern.py)"]
    
    Input["Assembly Instructions"]
    FlowGraph["Flow Graph"]
    Output["Simplified Instructions"]
    
    Input --> AsmPatterns
    AsmPatterns --> FlowGraph
    FlowGraph --> IrPatterns
    IrPatterns --> Output
    
    AsmPatterns -.->|"uses"| AsmMatcher["AsmMatcher"]
    AsmMatcher -.->|"tries"| Pattern["Pattern"]
    Pattern -.->|"produces"| Replacement["Replacement"]
```

**Sources:** [m2c/asm_pattern.py:68-86](), [m2c/ir_pattern.py:42-100]()

### Assembly Pattern Matching

**Key Classes:**
| Class | Purpose |
|-------|---------|
| `AsmPattern` | Abstract base for assembly patterns |
| `SimpleAsmPattern` | Pattern defined by sequence of instructions |
| `AsmMatcher` | Iterates through instructions, tries patterns |
| `AsmMatch` | Successful match result with captured registers/literals |
| `Replacement` | Replacement instructions and metadata |

Patterns are defined with symbolic registers (single letters like `$x`, `$y`) and symbolic literals (uppercase like `N`, `HI`). The `make_pattern()` function at [m2c/asm_pattern.py:37-49]() creates pattern definitions from strings.

**Example Pattern** (from `arch_mips.py`):
```python
class DivPattern(SimpleAsmPattern):
    pattern = make_pattern(
        "bnez $q, .A",
        "*",  # nop or div
        "break",
        ".A:",
        # ... overflow checks ...
    )
```

**Sources:** [m2c/asm_pattern.py:68-86](), [m2c/asm_pattern.py:221-285]()

### IR Pattern Matching

IR patterns match across instruction boundaries using flow graph analysis. They recognize compiler-generated sequences even when instructions are reordered.

**Key Classes:**
| Class | Purpose |
|-------|---------|
| `IrPattern` | Base class defining pattern `parts` and `replacement` |
| `CompiledIrPattern` | Compiled pattern with flow graph |
| `IrMatch` | Match result mapping pattern locations to actual code |

IR patterns are defined as subclasses with `parts` (list of instructions) and `replacement` (single instruction). The pattern matching uses register dataflow analysis to find matches even when instructions are interleaved.

**Example:** `SintToDoubleIrPattern` at [m2c/arch_ppc.py:368-381]() matches a 7-instruction sequence for converting signed int to double, replacing it with a single fictive instruction.

**Sources:** [m2c/ir_pattern.py:42-100](), [m2c/ir_pattern.py:290-450]()

## Key Data Structures

### Register and Stack Tracking

**Diagram: Register/Stack State Management**

```mermaid
graph TB
    NodeState["NodeState<br/>(translate.py)"]
    RegInfo["RegInfo"]
    StackInfo["StackInfo"]
    
    NodeState -->|"contains"| RegInfo
    NodeState -->|"shares"| StackInfo
    
    RegInfo -->|"maps"| RegExpr["Register → Expression"]
    RegInfo -->|"tracks"| RegRaw["Register → RegExpression"]
    
    StackInfo -->|"manages"| LocalVars["local_vars: List[LocalVar]"]
    StackInfo -->|"manages"| Arguments["arguments: List[PassedInArg]"]
    StackInfo -->|"manages"| PlannedVars["planned_vars: Dict"]
    StackInfo -->|"manages"| UniqueTypes["unique_type_map: Dict"]
```

**Sources:** [m2c/translate.py:2133-2270](), [m2c/translate.py:278-575]()

| Class | Location | Purpose |
|-------|----------|---------|
| `NodeState` | `translate.py:2133-2270` | Per-node state during translation (register contents, pending operations) |
| `RegInfo` | `translate.py:2087-2131` | Maps registers to current expressions and raw values |
| `StackInfo` | `translate.py:278-575` | Function-wide state (stack layout, arguments, variables, types) |

The `RegInfo` class provides:
- `__getitem__()` - Get current expression for a register
- `get_raw()` - Get underlying `RegExpression` for a register
- `set_with_meta()` - Update register with new expression

The `StackInfo` class provides:
- `get_stack_var()` - Map stack offset to variable/argument
- `add_argument()` - Track function argument
- `unique_type_for()` - Get/create unique type for a category+key

**Sources:** [m2c/translate.py:2087-2131](), [m2c/translate.py:278-575]()

### Flow Graph References

The flow graph uses a `Reference` system to track where values originate:

**Diagram: Reference System**

```mermaid
graph TB
    Reference["Reference (ABC)"]
    
    Reference --> PrologueRef["PrologueRef<br/>value before function"]
    Reference --> EpilogueRef["EpilogueRef<br/>return value"]
    Reference --> InstrRef["InstrRef<br/>specific instruction"]
    
    InstrRef -->|"wraps"| Instruction
    InstrRef -->|"belongs to"| Block
    
    FlowGraph -->|"tracks"| InstrInputs["instr_inputs: Dict[InstrRef, LocationRefSetDict]"]
    FlowGraph -->|"tracks"| BlockInputs["block_inputs: Dict[Block, LocationRefSetDict]"]
```

**Sources:** [m2c/flow_graph.py:45-98]()

This enables:
- Tracking register dataflow across basic blocks
- Phi node management at block boundaries
- Pattern matching across instruction reordering

The `LocationRefSetDict` (at [m2c/flow_graph.py:774-805]()) maps each `Location` to a set of `Reference` objects, representing all possible sources for that location's value.

**Sources:** [m2c/flow_graph.py:45-98](), [m2c/flow_graph.py:774-805]()

## Module Dependencies

**Diagram: Core Module Dependencies**

```mermaid
graph TB
    Main["main.py"]
    Options["options.py"]
    AsmFile["asm_file.py"]
    Instruction["instruction.py"]
    FlowGraph["flow_graph.py"]
    Translate["translate.py"]
    Evaluate["evaluate.py"]
    IfStmts["if_statements.py"]
    Types["types.py"]
    CTypes["c_types.py"]
    
    Main --> Options
    Main --> AsmFile
    Main --> FlowGraph
    Main --> Translate
    Main --> IfStmts
    
    AsmFile --> Instruction
    FlowGraph --> Instruction
    FlowGraph --> AsmPattern["asm_pattern.py"]
    FlowGraph --> IrPattern["ir_pattern.py"]
    
    Translate --> FlowGraph
    Translate --> Types
    Translate --> CTypes
    Translate --> Evaluate
    
    IfStmts --> Translate
    
    Arch["arch_*.py"] --> Instruction
    Arch --> FlowGraph
    Arch --> Translate
    Arch --> Evaluate
```

**Sources:** [m2c/main.py](), [m2c/flow_graph.py](), [m2c/translate.py](), [m2c/evaluate.py]()

The general dependency flow is:
1. **Options → Architecture Selection** - Target determines which `Arch` subclass to use
2. **Assembly Parsing** - `AsmFile` and `Instruction` represent parsed assembly
3. **Flow Graph Construction** - `FlowGraph` builds control flow, applies ASM patterns
4. **IR Translation** - `Translate` converts instructions to expressions using `Evaluate`
5. **Control Flow Structuring** - `if_statements.py` converts flow graph to structured C

The architecture-specific files (`arch_*.py`) depend on most other modules but are not depended upon except through the base `Arch` class.

**Sources:** All modules listed in diagram

---

# Page: Adding Architecture Support

# Adding Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)

</details>



This guide explains how to add support for a new CPU architecture to m2c. It covers the class hierarchy, required implementations, and step-by-step process for extending the decompiler to handle additional instruction sets.

For information about using existing architecture backends (MIPS, ARM, PowerPC), see the architecture-specific pages: [MIPS Backend](#4.1), [ARM Backend](#4.2), [PowerPC Backend](#4.3).

---

## Architecture System Overview

m2c uses a layered architecture design where each CPU architecture implements a series of progressively more complex base classes. Each layer adds additional responsibilities, from basic assembly parsing up to high-level C code generation.

```mermaid
graph TB
    subgraph "Base Classes (Abstract)"
        ArchAsmParsing["ArchAsmParsing<br/>(asm_instruction.py)"]
        ArchAsm["ArchAsm<br/>(instruction.py)"]
        ArchFlowGraph["ArchFlowGraph<br/>(flow_graph.py)"]
        Arch["Arch<br/>(translate.py)"]
    end
    
    subgraph "MIPS Implementation"
        MipsArch["MipsArch<br/>(arch_mips.py)"]
    end
    
    subgraph "ARM Implementation"
        ArmArch["ArmArch<br/>(arch_arm.py)"]
    end
    
    subgraph "PowerPC Implementation"
        PpcArch["PpcArch<br/>(arch_ppc.py)"]
    end
    
    ArchAsmParsing -->|"extends"| ArchAsm
    ArchAsm -->|"extends"| ArchFlowGraph
    ArchFlowGraph -->|"extends"| Arch
    
    Arch -.->|"implements"| MipsArch
    Arch -.->|"implements"| ArmArch
    Arch -.->|"implements"| PpcArch
    
    style Arch fill:#ffcccc
    style MipsArch fill:#e1f5ff
    style ArmArch fill:#ffe1f5
    style PpcArch fill:#f5ffe1
```

**Sources:** [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-42](), [m2c/translate.py:79-123]()

---

## Class Hierarchy and Responsibilities

Each layer in the architecture hierarchy adds specific capabilities:

| Class | File | Key Responsibilities |
|-------|------|---------------------|
| `ArchAsmParsing` | `asm_instruction.py` | Register definitions, instruction normalization |
| `ArchAsm` | `instruction.py` | Instruction parsing, input/output tracking, missing return handling |
| `ArchFlowGraph` | `flow_graph.py` | Assembly patterns for optimization detection, IR simplification |
| `Arch` | `translate.py` | ABI/calling conventions, function return handling, translation to IR |

### ArchAsmParsing Layer

Provides basic assembly parsing capabilities:

```mermaid
classDiagram
    class ArchAsmParsing {
        +List~Register~ all_regs
        +Dict~str,Register~ aliased_regs
        +bool supports_dollar_regs
        +normalize_instruction(instr, asm_state) AsmInstruction
    }
    
    class ArmArch {
        +all_regs = [r0, r1, ..., r15, sp, lr, pc]
        +aliased_regs = {a1: r0, fp: r11, ...}
        +supports_dollar_regs = False
    }
    
    class MipsArch {
        +all_regs = [zero, at, v0, v1, a0, ...]
        +aliased_regs = {}
        +supports_dollar_regs = True
    }
    
    ArchAsmParsing <|-- ArmArch
    ArchAsmParsing <|-- MipsArch
```

**Sources:** [m2c/asm_instruction.py:163-174](), [m2c/arch_arm.py:974-1030](), [m2c/arch_mips.py:530-619]()

### ArchAsm Layer

Adds instruction-level parsing with dependency tracking:

- **Inputs**: Registers/locations read by the instruction
- **Outputs**: Registers/locations written by the instruction  
- **Clobbers**: Registers invalidated but not set to meaningful values
- **Jump targets**: For control flow instructions
- **Function targets**: For call instructions

**Sources:** [m2c/instruction.py:160-184](), [m2c/instruction.py:106-158]()

### ArchFlowGraph Layer

Adds pattern matching for compiler-specific code sequences:

```mermaid
graph LR
    subgraph "Pattern Types"
        AsmPattern["AsmPattern<br/>Assembly-level patterns"]
        IrPattern["IrPattern<br/>IR-level patterns"]
    end
    
    subgraph "MIPS Patterns"
        DivPattern["DivPattern<br/>Division safety checks"]
        ModP2Pattern["ModP2Pattern<br/>Modulo by power of 2"]
        FtuPattern["FtuPattern<br/>Float to unsigned conversion"]
    end
    
    subgraph "ARM Patterns"
        AddPcPcPattern["AddPcPcPattern<br/>Switch jump tables"]
        ConditionalInstrPattern["ConditionalInstrPattern<br/>Conditional execution"]
        ShiftedRegPattern["ShiftedRegPattern<br/>Barrel shifter operations"]
    end
    
    subgraph "PPC Patterns"
        FcmpoCrorPattern["FcmpoCrorPattern<br/>Float comparison"]
        StructCopyPattern["StructCopyPattern<br/>Structure assignment"]
        FloatishToSintIrPattern["FloatishToSintIrPattern<br/>Float to int conversion"]
    end
    
    AsmPattern --> DivPattern
    AsmPattern --> AddPcPcPattern
    AsmPattern --> FcmpoCrorPattern
    
    IrPattern --> FloatishToSintIrPattern
```

**Sources:** [m2c/flow_graph.py:39-42](), [m2c/arch_mips.py:175-460](), [m2c/arch_arm.py:448-972](), [m2c/arch_ppc.py:98-419]()

### Arch Layer

The top-level class providing full translation capabilities:

- **ABI implementation**: Argument passing conventions, stack layout
- **Return value handling**: How functions return values in registers
- **Instruction translation**: Map each instruction to IR expressions
- **Floating point**: Float/double register handling
- **Partial offset detection**: Recognize multi-instruction address computation

**Sources:** [m2c/translate.py:79-123]()

---

## Step-by-Step Implementation Guide

### Step 1: Define Architecture Constants

Create a new file `arch_<name>.py` and define basic architecture properties:

```python
class NewArch(Arch):
    arch = Target.ArchEnum.NEW_ARCH  # Add to Target.ArchEnum first
    
    re_comment = r"#.*"  # Comment syntax for asm parsing
    supports_dollar_regs = True  # Whether registers use $ prefix
    
    home_space_size = 0  # Reserved stack space for register saves
    
    stack_pointer_reg = Register("sp")
    frame_pointer_regs = [Register("fp")]
    return_address_reg = Register("lr")
```

Define all registers for your architecture:

```python
    # Registers that hold return values
    base_return_regs = [(Register("r0"), False), (Register("f0"), True)]
    all_return_regs = [Register("r0"), Register("r1"), Register("f0")]
    
    # Registers for function arguments
    argument_regs = [Register(r) for r in ["r0", "r1", "r2", "r3"]]
    
    # Temporary registers (caller-saved)
    simple_temp_regs = [Register("r12")]
    temp_regs = argument_regs + simple_temp_regs + [...]
    
    # Callee-saved registers
    saved_regs = [Register(r) for r in ["r4", "r5", ..., "lr"]]
    
    # All valid registers
    all_regs = saved_regs + temp_regs + [stack_pointer_reg, ...]
    
    # Register aliases (e.g., "a0" -> "r0")
    aliased_regs = {"a0": Register("r0"), ...}
```

**Sources:** [m2c/arch_arm.py:974-1030](), [m2c/arch_ppc.py:421-506](), [m2c/arch_mips.py:530-619]()

### Step 2: Implement Instruction Normalization

The `normalize_instruction` method converts instructions into a canonical form:

```mermaid
graph LR
    Raw["Raw Instruction<br/>mul.w r0, r1, r2"] --> Normalize["normalize_instruction()"]
    Normalize --> Canonical["Canonical Form<br/>mul r0, r1, r2"]
    
    Raw2["mov r0, r0"] --> Normalize2["normalize_instruction()"]
    Normalize2 --> Canonical2["nop"]
    
    Raw3["ldr r0, =value"] --> Normalize3["normalize_instruction()"]
    Normalize3 --> Canonical3["li r0, value"]
```

Example normalization tasks:
- Remove instruction width suffixes (`.w`, `.n`)
- Convert pseudo-instructions to real instructions
- Expand two-operand forms to three-operand forms
- Standardize addressing modes

**Sources:** [m2c/arch_arm.py:1038-1120](), [m2c/arch_mips.py:621-809](), [m2c/arch_ppc.py:508-689]()

### Step 3: Implement Instruction Parsing

The `parse` method converts `AsmInstruction` to `Instruction` with full dependency tracking:

```mermaid
graph TD
    AsmInstr["AsmInstruction<br/>add r0, r1, r2"] --> Parse["parse() method"]
    
    Parse --> TrackInputs["Track Inputs<br/>inputs=[r1, r2]"]
    Parse --> TrackOutputs["Track Outputs<br/>outputs=[r0]"]
    Parse --> TrackClobbers["Track Clobbers<br/>clobbers=[]"]
    Parse --> SetJump["Set Jump Target<br/>jump_target=None"]
    Parse --> SetFunc["Set Function Target<br/>function_target=None"]
    Parse --> SetEval["Set Evaluation Fn<br/>eval_fn=lambda: ..."]
    
    TrackInputs --> Instr["Instruction"]
    TrackOutputs --> Instr
    TrackClobbers --> Instr
    SetJump --> Instr
    SetFunc --> Instr
    SetEval --> Instr
```

Key aspects of parsing:

1. **Input tracking**: Which registers/memory locations are read
2. **Output tracking**: Which registers/memory locations are written
3. **Clobber tracking**: Which registers are invalidated
4. **Control flow**: Jump targets, function calls, returns
5. **Evaluation function**: Lambda that translates instruction to IR during decompilation

**Sources:** [m2c/arch_arm.py:1122-2367](), [m2c/arch_mips.py:811-1735](), [m2c/arch_ppc.py:691-1628]()

### Step 4: Implement ABI (Calling Convention)

The `function_abi` method determines how arguments and return values are passed:

```mermaid
graph TD
    FuncSig["Function Signature<br/>int foo(int a, float b, char* c)"] --> ABI["function_abi()"]
    
    ABI --> IntArg["Integer Args<br/>a: r0<br/>"]
    ABI --> FloatArg["Float Args<br/>b: f0"]
    ABI --> PtrArg["Pointer Args<br/>c: r1"]
    ABI --> Stack["Stack Args<br/>(if too many)"]
    ABI --> Return["Return Location<br/>r0"]
    
    IntArg --> Abi["Abi object"]
    FloatArg --> Abi
    PtrArg --> Abi
    Stack --> Abi
    Return --> Abi
```

Implementation must handle:
- Integer arguments in registers
- Floating-point arguments (separate or same registers)
- Stack overflow (too many arguments)
- Structure passing (by value vs by pointer)
- Variadic functions
- Different ABI variants (e.g., soft-float vs hard-float)

**Sources:** [m2c/arch_arm.py:2369-2601](), [m2c/arch_mips.py:1737-1988](), [m2c/arch_ppc.py:1630-1923]()

### Step 5: Implement Return Value Handling

The `function_return` method determines where return values are placed:

```python
def function_return(self, expr: Expression) -> Dict[Register, Expression]:
    """Map return expression to register(s)."""
    ret: Dict[Register, Expression] = {}
    
    if expr.type.is_float():
        # Float return in f0
        ret[Register("f0")] = as_f32(expr)
    elif expr.type.is_double():
        # Double return in f0
        ret[Register("f0")] = as_f64(expr)
    else:
        # Integer return in r0
        ret[Register("r0")] = expr
    
    # Set other return regs to ErrorExpr
    for reg in self.all_return_regs:
        if reg not in ret:
            ret[reg] = ErrorExpr()
    
    return ret
```

**Sources:** [m2c/arch_arm.py:2603-2616](), [m2c/arch_mips.py:1990-2021](), [m2c/arch_ppc.py:1925-1954]()

### Step 6: Create Instruction Translation Maps

Define how each instruction translates to IR expressions:

```mermaid
graph LR
    subgraph "Instruction Maps"
        InstrMap["InstrMap<br/>Regular instructions"]
        StmtInstrMap["StmtInstrMap<br/>Statement instructions"]
        CmpInstrMap["CmpInstrMap<br/>Comparison instructions"]
        StoreInstrMap["StoreInstrMap<br/>Store instructions"]
    end
    
    subgraph "Example Mappings"
        Add["add → handle_add()"]
        Load["ldr → handle_load()"]
        Cmp["cmp → eval_cmp()"]
        Store["str → make_store()"]
    end
    
    InstrMap --> Add
    InstrMap --> Load
    CmpInstrMap --> Cmp
    StoreInstrMap --> Store
```

Example instruction map:

```python
INSTR_MAP: InstrMap = {
    "add": lambda args: handle_add(args.reg(1), args.reg(2)),
    "sub": lambda args: handle_sub(args.reg(1), args.reg(2)),
    "mul": lambda args: fold_mul_chains(
        BinaryOp.int(args.reg(1), "*", args.reg(2))
    ),
    "ldr": lambda args: handle_load(args, type=Type.reg32()),
    "str": lambda args: make_store(args, type=Type.reg32()),
    # ... many more
}
```

**Sources:** [m2c/arch_arm.py:2618-2849](), [m2c/arch_mips.py:2023-2325](), [m2c/arch_ppc.py:1956-2264]()

### Step 7: Create Assembly Patterns

Detect and simplify compiler-generated code patterns:

```python
class DivisionSafetyPattern(SimpleAsmPattern):
    """Compilers emit safety checks around division to handle divide-by-zero
    and overflow. This pattern removes the safety checks."""
    
    pattern = make_pattern(
        "cmp $divisor, 0",
        "beq .error",
        "div $result, $dividend, $divisor",
        "b .continue",
        ".error:",
        "break",  # or trap instruction
        ".continue:",
    )
    
    def replace(self, m: AsmMatch) -> Replacement:
        # Replace entire pattern with just the division
        div_instr = m.body[2]
        return Replacement([div_instr], len(m.body))
```

**Sources:** [m2c/arch_mips.py:175-401](), [m2c/arch_arm.py:448-946](), [m2c/arch_ppc.py:98-348]()

### Step 8: Create IR Patterns (Optional)

For complex multi-instruction patterns that require dependency analysis:

```python
class FloatToIntIrPattern(IrPattern):
    """Convert float-to-int sequences that use temporary stack storage."""
    
    parts = [
        "cvt.w.s $temp, $float",    # Convert float to int
        "stfd $temp, N($sp)",        # Store to stack
        "lwz $int, (N+4)($sp)",      # Load int portion
    ]
    
    replacement = "cvt.w.s.fictive $int, $float"
    
    def check(self, m: IrMatch) -> bool:
        # Ensure stack locations match
        return True  # Additional validation
```

**Sources:** [m2c/arch_ppc.py:350-418](), [m2c/ir_pattern.py:41-100]()

---

## Testing Your Implementation

### Unit Tests

Create test files in `tests/end_to_end/<arch>/`:

```
tests/end_to_end/
├── mips/
│   ├── control_flow.c
│   ├── arithmetic.c
│   └── ...
└── new_arch/
    ├── basic.c           # Basic arithmetic, control flow
    ├── functions.c       # Function calls, returns
    ├── floating_point.c  # Float/double operations
    └── memory.c          # Load/store operations
```

### Test Generation

Use `add_test.py` to compile test cases:

```bash
# Compile a C test case to assembly
python3 tests/add_test.py new_arch basic.c --compiler=gcc

# This generates:
# - tests/end_to_end/new_arch/basic.s (assembly)
# - tests/end_to_end/new_arch/basic-out.c (expected output)
```

**Sources:** [tests/add_test.py]()

### Running Tests

```bash
# Run all tests for your architecture
python3 run_tests.py --filter new_arch

# Run specific test
python3 run_tests.py --filter new_arch/basic

# Debug mode (show all output)
python3 run_tests.py --filter new_arch/basic -v
```

**Sources:** [run_tests.py]()

---

## Common Implementation Patterns

### Instruction Variants

Many architectures have instruction variants that differ only in size or signedness:

```python
# Generate load instructions for different sizes
for prefix, size, signed in [
    ("lb", 8, True), ("lbu", 8, False),
    ("lh", 16, True), ("lhu", 16, False),
    ("lw", 32, False),
]:
    type = Type.s8() if signed and size == 8 else \
           Type.u8() if not signed and size == 8 else \
           Type.s16() if signed and size == 16 else \
           Type.u16() if not signed and size == 16 else \
           Type.reg32()
    INSTR_MAP[prefix] = lambda args, t=type: handle_load(args, type=t)
```

**Sources:** [m2c/arch_mips.py:2023-2325]()

### Condition Code Handling

Many architectures use condition codes/flags:

```python
# ARM example: conditional execution
def parse_with_condition(base_mnemonic: str, cc: Optional[Cc]):
    if cc is None:
        # Unconditional
        return normal_parse(base_mnemonic)
    else:
        # Conditional: depends on flag register
        flag_reg = CC_REGS[cc]
        # Add flag_reg to inputs
        return conditional_parse(base_mnemonic, flag_reg)
```

**Sources:** [m2c/arch_arm.py:280-345]()

### Delay Slots (MIPS)

MIPS branch instructions have delay slots that always execute:

```python
class Instruction:
    has_delay_slot: bool = False  # True for branches/jumps
    is_branch_likely: bool = False  # Delay slot only if taken
```

The flow graph builder handles delay slots specially when constructing basic blocks.

**Sources:** [m2c/instruction.py:133-138](), [m2c/flow_graph.py:251-330]()

---

## Architecture-Specific Considerations

### Register Aliasing

Handle different names for the same register:

```python
aliased_regs = {
    "a0": Register("r0"),  # First argument register
    "a1": Register("r1"),
    "fp": Register("r11"), # Frame pointer
    "ip": Register("r12"), # Intra-procedure call scratch
    "sp": Register("r13"), # Stack pointer
    "lr": Register("r14"), # Link register
    "pc": Register("r15"), # Program counter
}
```

**Sources:** [m2c/arch_arm.py:1008-1030]()

### Variable-Length Instructions

For architectures like ARM with variable-length encodings (Thumb vs ARM mode):

```python
class AsmState:
    is_thumb: bool = False
    is_unified: bool = False  # Unified Assembly Language syntax

# Handle in normalize_instruction
if asm_state.is_thumb and instr.mnemonic in THUMB1_FLAG_SETTING:
    # Thumb-1 instructions implicitly set flags
    instr = replace(instr, mnemonic=instr.mnemonic + "s")
```

**Sources:** [m2c/arch_arm.py:1038-1055]()

### Endianness

Handle both big-endian and little-endian variants:

```python
def pack_bytes(value: int, size: int, is_big_endian: bool) -> bytes:
    endian = ">" if is_big_endian else "<"
    fmt = {1: "B", 2: "H", 4: "I", 8: "Q"}[size]
    return struct.pack(endian + fmt, value)
```

Use `options.target.is_big_endian()` to check endianness.

**Sources:** [m2c/asm_file.py:509-512]()

---

## Architecture Feature Matrix

| Feature | MIPS | ARM | PowerPC | Notes |
|---------|------|-----|---------|-------|
| Delay Slots | ✓ | ✗ | ✗ | Branch delay slots |
| Conditional Execution | ✗ | ✓ | ✗ | Per-instruction conditions |
| Barrel Shifter | ✗ | ✓ | ✗ | Shift-in-operand |
| Link Register | ✗ | ✓ | ✓ | Dedicated return address |
| Predication | ✗ | ✓ | Limited | Conditional instructions |
| Variable Length | ✗ | ✓ | ✗ | Thumb mode |
| Separate FP Regs | ✓ | ✓ | ✓ | Float register file |
| Status Flags | ✗ | ✓ | ✓ | Condition codes |

**Sources:** [m2c/arch_mips.py](), [m2c/arch_arm.py](), [m2c/arch_ppc.py]()

---

## Integration Checklist

Before submitting your architecture implementation:

- [ ] All base class abstract methods implemented
- [ ] Register definitions complete (`all_regs`, `aliased_regs`, etc.)
- [ ] Instruction normalization handles common pseudo-instructions
- [ ] Instruction parser tracks inputs/outputs/clobbers correctly
- [ ] ABI implementation handles integer, float, and struct arguments
- [ ] Return value handling works for all types
- [ ] Translation maps cover all common instructions
- [ ] Assembly patterns detect compiler-specific optimizations
- [ ] Test suite covers basic operations, control flow, and edge cases
- [ ] All tests pass: `python3 run_tests.py --filter <arch>`
- [ ] Type checking passes: `mypy m2c/arch_<name>.py`
- [ ] Code formatted: `black m2c/arch_<name>.py`

---

## Reference Implementations

Study existing architecture implementations as templates:

| For architectures with... | Study... | Key features |
|---------------------------|----------|--------------|
| RISC design | `arch_mips.py` | Simple instruction encoding, delay slots |
| Conditional execution | `arch_arm.py` | Per-instruction conditions, barrel shifter |
| Complex ABI | `arch_ppc.py` | Multiple calling conventions, IR patterns |
| Fixed-width instructions | `arch_mips.py`, `arch_ppc.py` | Simpler parsing |
| Variable-width instructions | `arch_arm.py` | Thumb mode handling |

**Sources:** [m2c/arch_mips.py:1-2500](), [m2c/arch_arm.py:1-3000](), [m2c/arch_ppc.py:1-2500]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [run_tests.py](run_tests.py)

</details>



This page describes how to contribute to m2c, including development setup, testing requirements, code quality standards, and the CI/CD pipeline. For information about the overall code structure and module organization, see [Code Structure](#7.1). For guidance on adding support for new architectures, see [Adding Architecture Support](#7.2).

## Development Environment Setup

### Prerequisites

m2c requires Python 3.8 or later and uses Poetry for dependency management. The project dependencies are defined in [pyproject.toml:18-26]() with separate development dependencies including testing and code quality tools.

**Core Dependencies:**
- `graphviz ^0.20.1` - For flow graph visualization

**Development Dependencies:**
- `pre-commit ^2.20.0` - Git hook management
- `mypy ^1.8.0` - Static type checking  
- `coverage ^7.2.7` - Code coverage measurement
- `black 24.4.2` - Code formatting

### Installation Steps

```bash
# Install Poetry if not already installed
pipx install poetry

# Clone the repository
git clone https://github.com/matt-kempster/m2c.git
cd m2c

# Install all dependencies including dev tools
poetry install --with=dev

# Set up pre-commit hooks (recommended)
poetry run pre-commit install
```

The `poetry install --with=dev` command installs all packages defined in [pyproject.toml:13](), including the `m2c` and `m2c_pycparser` packages and their dependencies.

**Development Environment Architecture**

```mermaid
graph TB
    subgraph "Development Machine"
        Poetry[Poetry Package Manager]
        VirtualEnv[Python Virtual Environment]
        PreCommit[Pre-commit Hooks]
        
        subgraph "Installed Tools"
            Black[black - Code Formatter]
            Mypy[mypy - Type Checker]
            Coverage[coverage - Coverage Tool]
            RunTests[run_tests.py - Test Runner]
        end
        
        subgraph "Source Code"
            M2C["m2c/ - Main Package"]
            Pycparser["m2c_pycparser/ - Parser"]
            Tests["tests/ - Test Suite"]
        end
    end
    
    Poetry --> VirtualEnv
    VirtualEnv --> Black
    VirtualEnv --> Mypy
    VirtualEnv --> Coverage
    VirtualEnv --> RunTests
    
    PreCommit --> Black
    PreCommit --> Mypy
    
    RunTests --> M2C
    RunTests --> Tests
    
    style Poetry fill:#f9f9f9
    style PreCommit fill:#f9f9f9
```

Sources: [pyproject.toml:1-34](), [.github/workflows/python-app.yml:15-24]()

## Testing Requirements

### Running Tests

The primary test runner is [run_tests.py]() which orchestrates end-to-end tests, project tests, and Python unit tests. Tests must pass before code can be merged.

**Basic Test Commands:**

```bash
# Run all tests
poetry run ./run_tests.py

# Run tests in parallel with 4 processes
poetry run ./run_tests.py -j 4

# Run only tests matching a pattern
poetry run ./run_tests.py --filter "mips"

# Run 1 in every 10 tests (for quick validation)
poetry run ./run_tests.py -K 10

# Overwrite test expected outputs (use before committing)
poetry run ./run_tests.py --overwrite

# Run with code coverage
poetry run ./run_tests.py --coverage --coverage-html htmlcov/
```

The `--overwrite` flag at [run_tests.py:392-398]() updates expected output files in `tests/end_to_end/*/` directories. This should be run after making intentional changes to decompilation output.

### Test Execution Flow

```mermaid
flowchart TD
    Start[Run Tests] --> CollectE2E["Collect E2E Tests<br/>create_e2e_tests()"]
    Start --> CollectProject["Collect Project Tests<br/>create_project_tests()"]
    
    CollectE2E --> FilterTests["Filter by --filter regex<br/>line 312-313"]
    CollectProject --> FilterTests
    
    FilterTests --> Fraction["Apply --fraction sampling<br/>line 314-315"]
    
    Fraction --> ParallelCheck{"--parallel flag set?"}
    
    ParallelCheck -->|Yes| Parallel["multiprocessing.Pool<br/>imap_unordered()<br/>line 319-325"]
    ParallelCheck -->|No| Sequential["Sequential execution<br/>line 327"]
    
    Parallel --> RunTest["run_test()<br/>line 262-269"]
    Sequential --> RunTest
    
    RunTest --> Decompile["decompile_and_compare()<br/>line 67-112"]
    
    Decompile --> ParseFlags["parse_flags()<br/>line 71"]
    ParseFlags --> Execute["m2c.main.run()<br/>line 121"]
    Execute --> Compare["difflib.unified_diff<br/>line 102-110"]
    
    Compare --> Results["Collect Results<br/>Pass/Fail/Skip"]
    
    Results --> UnitTests["Run Python Unit Tests<br/>unittest.TestLoader<br/>line 345-354"]
    
    UnitTests --> Summary["Print Summary<br/>line 359-361"]
    Summary --> Exit["Return exit code<br/>line 363-365"]
    
    style RunTest fill:#f9f9f9
    style Execute fill:#f9f9f9
    style Compare fill:#f9f9f9
```

Sources: [run_tests.py:272-365]()

### Test Types and Structure

| Test Type | Location | Purpose | Count |
|-----------|----------|---------|-------|
| End-to-End Tests | `tests/end_to_end/` | Simple assembly → C validation | ~100+ per architecture |
| Project Tests | `tests/project/` | Integration with real decompilation projects | Varies by project |
| Unit Tests | `tests/unit/` | Python unit tests for specific modules | Loaded by `unittest.defaultTestLoader` |

**Test Case Structure:**

End-to-end tests consist of:
- `*.s` - Assembly input file
- `*-out.c` - Expected C output
- `*-flags.txt` - Optional decompiler flags (parsed at [run_tests.py:51-64]())

The `TestCase` dataclass at [run_tests.py:35-42]() captures:
- `name` - Unique test identifier
- `asm_file` - Path to assembly input
- `output_file` - Path to expected output
- `flags_path` - Optional path to flags file
- `flags` - List of command-line flags

### Adding New Tests

For guidance on generating new tests by compiling C code with various compilers, see [Test Generation](#5.3). The basic workflow involves:

1. Create `.s` file in `tests/end_to_end/<category>/`
2. Create corresponding `-out.c` expected output file
3. Optionally create `-flags.txt` for custom flags
4. Run `./run_tests.py --overwrite` to generate initial output
5. Verify output is correct
6. Commit all three files

Sources: [run_tests.py:131-151](), [run_tests.py:36-42]()

## Code Quality Standards

### Code Formatting with Black

m2c uses Black version 24.4.2 for consistent code formatting. Black configuration is in [pyproject.toml:28-29]() which excludes the `m2c_pycparser/` directory.

```bash
# Format all code
poetry run black .

# Check formatting without modifying files
poetry run black --check .
```

Black is configured in the CI pipeline at [.github/workflows/python-app.yml:31-33]() and runs automatically on every push and pull request.

### Type Checking with mypy

All code must pass mypy type checking. The project uses mypy version 1.8.0+ as specified in [pyproject.toml:24]().

```bash
# Run type checking
poetry run mypy

# Type check specific file
poetry run mypy m2c/translate.py
```

The mypy check runs in CI at [.github/workflows/python-app.yml:28-30](). Type hints should be added to all new functions and methods.

### Pre-commit Hooks

Pre-commit hooks are configured via [pyproject.toml:23]() and automatically run Black and mypy before each commit when installed:

```bash
# Install hooks
poetry run pre-commit install

# Run manually on all files
poetry run pre-commit run --all-files

# Skip hooks for a specific commit (not recommended)
git commit --no-verify
```

**Pre-commit Workflow**

```mermaid
flowchart LR
    Commit["git commit"] --> PreCommit["pre-commit hook"]
    
    PreCommit --> BlackCheck["Black Formatter Check"]
    PreCommit --> MypyCheck["mypy Type Check"]
    
    BlackCheck --> BlackPass{"Passes?"}
    MypyCheck --> MypyPass{"Passes?"}
    
    BlackPass -->|No| BlackFail["Format code<br/>Commit blocked"]
    MypyPass -->|No| MypyFail["Fix type errors<br/>Commit blocked"]
    
    BlackPass -->|Yes| ChecksPass["Both Pass"]
    MypyPass -->|Yes| ChecksPass
    
    ChecksPass --> CommitSuccess["Commit succeeds"]
    
    style BlackCheck fill:#f9f9f9
    style MypyCheck fill:#f9f9f9
    style CommitSuccess fill:#f9f9f9
```

Sources: [pyproject.toml:22-26]()

## CI/CD Pipeline

### GitHub Actions Workflow

The CI pipeline is defined in [.github/workflows/python-app.yml]() and runs on:
- Every push to `master` branch ([.github/workflows/python-app.yml:4-5]())
- Every pull request ([.github/workflows/python-app.yml:6]())

**Pipeline Steps:**

1. **Setup** ([.github/workflows/python-app.yml:14-24]())
   - Checkout code
   - Install Poetry via pipx
   - Setup Python 3.8 with Poetry cache
   - Install dependencies with `poetry install --with=dev`

2. **Run Tests** ([.github/workflows/python-app.yml:25-27]())
   - Executes `poetry run ./run_tests.py`
   - Includes all end-to-end, project, and unit tests
   - Must return exit code 0 to pass

3. **Type Check** ([.github/workflows/python-app.yml:28-30]())
   - Runs `poetry run mypy`
   - Validates type hints across codebase

4. **Format Check** ([.github/workflows/python-app.yml:31-33]())
   - Runs `poetry run black --check .`
   - Ensures code follows Black formatting

**CI Pipeline Architecture**

```mermaid
graph TB
    subgraph "GitHub Actions Runner"
        Trigger["Trigger: Push to master<br/>or Pull Request"]
        
        subgraph "Build Job - ubuntu-latest"
            Checkout["actions/checkout@v2"]
            InstallPoetry["Install Poetry<br/>pipx install poetry"]
            SetupPython["Setup Python 3.8<br/>actions/setup-python@v4"]
            InstallDeps["Install Dependencies<br/>poetry install --with=dev"]
            
            RunTests["Run Tests<br/>poetry run ./run_tests.py"]
            TypeCheck["Type Check<br/>poetry run mypy"]
            FormatCheck["Format Check<br/>poetry run black --check ."]
        end
        
        Result["Job Result<br/>Pass/Fail"]
    end
    
    Trigger --> Checkout
    Checkout --> InstallPoetry
    InstallPoetry --> SetupPython
    SetupPython --> InstallDeps
    
    InstallDeps --> RunTests
    RunTests --> TypeCheck
    TypeCheck --> FormatCheck
    FormatCheck --> Result
    
    style Trigger fill:#f9f9f9
    style Result fill:#f9f9f9
```

Sources: [.github/workflows/python-app.yml:1-34]()

### Ensuring CI Success

Before submitting a pull request, run these commands locally:

```bash
# Run all tests (most important)
poetry run ./run_tests.py

# Check types
poetry run mypy

# Check formatting
poetry run black --check .

# Or let pre-commit run all checks
poetry run pre-commit run --all-files
```

If any check fails in CI, the pull request cannot be merged until fixed.

### Test Cache and Performance

The test runner supports parallel execution via the `-j` flag ([run_tests.py:376-382]()) which uses `multiprocessing.Pool` to run tests concurrently. The `TestOptions` dataclass at [run_tests.py:25-32]() controls:

- `parallel` - Number of parallel processes
- `filter_re` - Regex pattern for filtering tests
- `fraction` - Sample every Nth test
- `should_overwrite` - Whether to update expected outputs
- `coverage` - Optional coverage tracking object

Sources: [run_tests.py:319-343]()

## Contribution Workflow

### Standard Process

1. **Fork and Clone**
   ```bash
   git clone https://github.com/YOUR_USERNAME/m2c.git
   cd m2c
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Set Up Development Environment**
   ```bash
   poetry install --with=dev
   poetry run pre-commit install
   ```

4. **Make Changes**
   - Write code following existing patterns
   - Add type hints for new functions
   - Update or add tests as needed

5. **Test Locally**
   ```bash
   poetry run ./run_tests.py
   poetry run mypy
   poetry run black .
   ```

6. **Update Test Expected Outputs** (if applicable)
   ```bash
   poetry run ./run_tests.py --overwrite
   ```

7. **Commit Changes**
   ```bash
   git add .
   git commit -m "Descriptive commit message"
   # Pre-commit hooks run automatically
   ```

8. **Push and Create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   # Open PR on GitHub
   ```

### Pull Request Requirements

All pull requests must:
- Pass all tests in [run_tests.py]()
- Pass mypy type checking
- Follow Black code formatting
- Include tests for new functionality
- Have clear commit messages

The CI pipeline at [.github/workflows/python-app.yml]() automatically validates these requirements.

**Pull Request Validation Flow**

```mermaid
graph TD
    PR["Pull Request Created"] --> Trigger["GitHub Actions Triggered"]
    
    Trigger --> Tests["Run Test Suite<br/>run_tests.py"]
    Trigger --> Types["Type Check<br/>mypy"]
    Trigger --> Format["Format Check<br/>black --check"]
    
    Tests --> TestPass{"All tests pass?"}
    Types --> TypePass{"Type check pass?"}
    Format --> FormatPass{"Format check pass?"}
    
    TestPass -->|No| Fail["CI Failed<br/>❌ Cannot merge"]
    TypePass -->|No| Fail
    FormatPass -->|No| Fail
    
    TestPass -->|Yes| AllPass["All Checks Pass"]
    TypePass -->|Yes| AllPass
    FormatPass -->|Yes| AllPass
    
    AllPass --> Review["Ready for Review"]
    Review --> Merge["Can be Merged<br/>✓"]
    
    style Tests fill:#f9f9f9
    style Types fill:#f9f9f9
    style Format fill:#f9f9f9
    style Merge fill:#f9f9f9
```

Sources: [.github/workflows/python-app.yml:1-34]()

### Special Considerations

**Updating Expected Test Outputs:**

When making intentional changes to decompilation output, expected test files must be updated:

```bash
# Update all test expected outputs
poetry run ./run_tests.py --overwrite

# Update specific test category
poetry run ./run_tests.py --filter "control_flow" --overwrite

# Review changes before committing
git diff tests/end_to_end/
```

The `--overwrite` flag ([run_tests.py:392-398]()) writes decompiler output to `*-out.c` files, which are tracked in git.

**Adding Project Tests:**

To add integration tests for a decompilation project, use the `--project` or `--project-with-context` flags defined at [run_tests.py:416-445]():

```bash
# Test without context file
poetry run ./run_tests.py --project /path/to/project

# Test with ctx.c context file  
poetry run ./run_tests.py --project-with-context /path/to/project
```

Supported project types are detected automatically: OoT, MM, Paper Mario, and generic splat projects ([run_tests.py:215-236]()).

Sources: [run_tests.py:392-445](), [run_tests.py:207-259]()

### Code Coverage

To generate code coverage reports locally:

```bash
# Run tests with coverage
poetry run ./run_tests.py --coverage --coverage-html htmlcov/

# Open report
open htmlcov/index.html
```

Coverage is computed using the `Coverage` class from the `coverage` package ([run_tests.py:12](), [run_tests.py:476-501]()). The CI pipeline does not currently enforce minimum coverage thresholds, but coverage reports help identify untested code paths.

Sources: [run_tests.py:469-501](), [pyproject.toml:25]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [run_tests.py](run_tests.py)

</details>



This section provides technical reference material for m2c's internal data structures, configuration options, and pattern catalogs. It is intended for developers working on m2c itself or those needing detailed understanding of m2c's internals for advanced usage.

**Scope of this section:**
- [Options and Flags Reference](#8.1) - Complete listing of all command-line options
- [Target Triples](#8.2) - Valid architecture-compiler-language combinations
- [Data Structures Reference](#8.3) - Core classes like `Expression`, `Type`, `FlowGraph`, `Instruction`
- [Pattern Catalog](#8.4) - All recognized assembly and IR optimization patterns

For usage information and practical examples, see [User Guide](#6). For architectural overviews, see [Core Architecture](#3).

---

## Core Data Structure Overview

The following diagram maps m2c's primary data structures to their source files, organized by subsystem.

**Diagram: Data Structure Organization**

```mermaid
graph TB
    subgraph "Assembly Parsing"
        AsmFile["AsmFile<br/>asm_file.py:165"]
        Function["Function<br/>asm_file.py:57"]
        AsmInstruction["AsmInstruction<br/>asm_instruction.py:152"]
        Instruction["Instruction<br/>instruction.py:107"]
        Register["Register<br/>asm_instruction.py:28"]
        AsmAddressMode["AsmAddressMode<br/>asm_instruction.py:106"]
    end
    
    subgraph "Control Flow"
        FlowGraph["FlowGraph<br/>flow_graph.py"]
        Block["Block<br/>flow_graph.py:101"]
        Node["Node (BaseNode, ConditionalNode,<br/>SwitchNode, ReturnNode)<br/>flow_graph.py"]
        InstrRef["InstrRef<br/>flow_graph.py:67"]
    end
    
    subgraph "Translation IR"
        Expression["Expression<br/>(abstract base)<br/>translate.py"]
        BinaryOp["BinaryOp<br/>translate.py"]
        Literal["Literal<br/>translate.py"]
        Cast["Cast<br/>translate.py"]
        FuncCall["FuncCall<br/>translate.py"]
        StructAccess["StructAccess<br/>translate.py"]
        Statement["Statement<br/>(StoreStmt, ExprStmt)<br/>translate.py"]
    end
    
    subgraph "Type System"
        Type["Type<br/>types.py"]
        TypeData["TypeData<br/>types.py"]
        TypeMap["TypeMap<br/>c_types.py"]
        StructDeclaration["StructDeclaration<br/>types.py"]
    end
    
    subgraph "Architecture Backends"
        Arch["Arch<br/>translate.py:79"]
        MipsArch["MipsArch<br/>arch_mips.py"]
        ArmArch["ArmArch<br/>arch_arm.py:974"]
        PpcArch["PpcArch<br/>arch_ppc.py:421"]
    end
    
    AsmFile --> Function
    Function --> AsmInstruction
    AsmInstruction --> Register
    AsmInstruction --> AsmAddressMode
    
    FlowGraph --> Node
    Node --> Block
    Block --> InstrRef
    InstrRef --> Instruction
    
    Expression --> BinaryOp
    Expression --> Literal
    Expression --> Cast
    Expression --> FuncCall
    Expression --> StructAccess
    
    Type --> TypeData
    
    Arch --> MipsArch
    Arch --> ArmArch
    Arch --> PpcArch
```

**Sources:** [m2c/asm_file.py:57-227](), [m2c/asm_instruction.py:28-152](), [m2c/flow_graph.py:67-133](), [m2c/translate.py:79-123](), [m2c/types.py](), [m2c/arch_mips.py](), [m2c/arch_arm.py:974-1036](), [m2c/arch_ppc.py:421-492]()

---

## Architecture Backend Comparison

The following table compares key attributes of the three supported architecture backends.

| Property | MIPS | ARM | PowerPC |
|----------|------|-----|---------|
| **Class** | `MipsArch` | `ArmArch` | `PpcArch` |
| **File** | `arch_mips.py` | `arch_arm.py` | `arch_ppc.py` |
| **Stack Pointer** | `$sp` | `$sp` | `$r1` |
| **Frame Pointer** | `$fp` | `$r7`, `$r11` | `$r30` |
| **Return Address** | `$ra` | `$lr` | `$lr` |
| **Home Space Size** | 0 | 0 | 8 |
| **Base Return Regs** | `$v0` (int), `$f0` (float) | `$r0` (int), `$f0` (float) | `$r3` (int), `$f1` (float) |
| **Arg Regs (int)** | `$a0`-`$a3` | `$r0`-`$r3` | `$r3`-`$r10` |
| **Arg Regs (float)** | `$f12`, `$f13`, `$f14` | None (use int regs) | `$f1`-`$f13` |
| **Has Delay Slots** | Yes | No | No |
| **Branch Likely** | Yes (IDO) | No | No |
| **Conditional Execution** | No | Yes | No |
| **Barrel Shifter** | No | Yes | No |
| **Comment Regex** | `#.*` | `[@;].*` or `^[ \t]*#.*` | `[#;].*` |
| **Dollar Regs** | Yes | No | Yes |

**Sources:** [m2c/arch_mips.py:805-900](), [m2c/arch_arm.py:974-1036](), [m2c/arch_ppc.py:421-492]()

---

## Expression Type Hierarchy

This diagram shows the inheritance hierarchy of `Expression` subclasses, which form m2c's intermediate representation.

**Diagram: Expression Type Hierarchy**

```mermaid
graph TB
    Expression["Expression<br/>(abstract base)"]
    
    Expression --> Literal["Literal<br/>Immediate values"]
    Expression --> GlobalSymbol["GlobalSymbol<br/>Global variables/functions"]
    Expression --> LocalVar["LocalVar<br/>Stack-local variables"]
    Expression --> PassedInArg["PassedInArg<br/>Function arguments"]
    Expression --> SubroutineArg["SubroutineArg<br/>Outgoing call args"]
    Expression --> Phi["PhiExpr<br/>SSA phi nodes"]
    Expression --> BinaryOp["BinaryOp<br/>+, -, *, /, %, &, |, ^, <<, >>"]
    Expression --> UnaryOp["UnaryOp<br/>-, !, ~, ++, --"]
    Expression --> TernaryOp["TernaryOp<br/>condition ? true : false"]
    Expression --> Cast["Cast<br/>Type conversions"]
    Expression --> FuncCall["FuncCall<br/>Function invocations"]
    Expression --> StructAccess["StructAccess<br/>Member field access"]
    Expression --> ArrayAccess["ArrayAccess<br/>Array indexing"]
    Expression --> AddressOf["AddressOf<br/>& operator"]
    Expression --> SecondF64Half["SecondF64Half<br/>High word of f64"]
    Expression --> ErrorExpr["ErrorExpr<br/>Unresolved expressions"]
    
    BinaryOp --> Condition["Condition<br/>(abstract)"]
    Condition --> ExprCondition["ExprCondition<br/>Boolean expressions"]
```

**Sources:** [m2c/translate.py:600-1500]()

---

## Statement Types

m2c uses a small set of statement types in its intermediate representation.

| Statement Class | Purpose | Common Usage |
|----------------|---------|--------------|
| `StoreStmt` | Memory write or variable assignment | `*ptr = value;` or `var = expr;` |
| `ExprStmt` | Expression with side effects | Function calls: `foo();` |
| `CommentStmt` | Source-level comments | Preserving original asm comments |
| `SetPhiStmt` | SSA phi node assignment | Control flow merge points |

**Sources:** [m2c/translate.py:1500-1600]()

---

## Location Types

The `Location` type represents register or stack memory that can be read/written by instructions.

**Diagram: Location Types**

```mermaid
graph LR
    Location["Location<br/>(union type)"]
    Location --> Register["Register<br/>CPU/FPU registers"]
    Location --> StackLocation["StackLocation<br/>Stack memory offset"]
    
    Register --> RegName["register_name: str<br/>e.g., 'r0', 'f1', 'sp'"]
    StackLocation --> Offset["offset: int<br/>Byte offset from SP"]
    StackLocation --> Symbolic["symbolic_offset: Optional[str]<br/>Pattern matching variable"]
```

**Sources:** [m2c/asm_instruction.py:28-48](), [m2c/instruction.py:23-77]()

---

## Pattern Matching Types

m2c uses two pattern matching systems: ASM patterns (for instruction sequences) and IR patterns (for dataflow).

### ASM Pattern Classes

| Class | Purpose | File |
|-------|---------|------|
| `AsmPattern` | Abstract base for ASM patterns | `asm_pattern.py:68` |
| `SimpleAsmPattern` | Pattern with declarative match/replace | `asm_pattern.py:73` |
| `AsmMatcher` | State machine for pattern matching | `asm_pattern.py:222` |
| `AsmMatch` | Successful match result | `asm_pattern.py:60` |
| `Replacement` | Instructions to substitute | `asm_pattern.py:53` |

### IR Pattern Classes

| Class | Purpose | File |
|-------|---------|------|
| `IrPattern` | Abstract base for IR patterns | `ir_pattern.py:42` |
| `CompiledIrPattern` | Compiled pattern with flowgraph | `ir_pattern.py:102` |
| `IrMatch` | Successful match with mappings | `ir_pattern.py:110` |
| `TryIrMatch` | In-progress match state | `ir_pattern.py:215` |

**Sources:** [m2c/asm_pattern.py:53-86](), [m2c/ir_pattern.py:42-289]()

---

## Key Constants and Enums

### Operator Precedence

From `asm_instruction.py:14-24`:

```python
OP_PRECEDENCE = {
    "*": 0,      # Highest precedence
    "+": 1,
    "-": 1,
    "<<": 2,
    ">>": 2,
    "&": 3,
    "^": 4,
    "|": 5,      # Lowest precedence
}
MAX_PRECEDENCE = 6
```

### Associative Operators

From `translate.py:125-134`:

```python
ASSOCIATIVE_OPS = {"+", "&&", "||", "&", "|", "^", "*"}
COMPOUND_ASSIGNMENT_OPS = {"+", "-", "*", "/", "%", "&", "|", "^", "<<", ">>"}
PSEUDO_FUNCTION_OPS = {
    "MULT_HI", "MULTU_HI", "DMULT_HI", "DMULTU_HI",
    "GLUE_F64", "CLZ"
}
```

**Sources:** [m2c/asm_instruction.py:14-24](), [m2c/translate.py:125-134]()

---

## Instruction Dependencies

Every `Instruction` tracks three sets of locations that describe its behavior:

**Diagram: Instruction Dependency Model**

```mermaid
graph LR
    Instruction["Instruction"]
    
    Instruction --> Inputs["inputs: List[Location]<br/>Locations read by instruction"]
    Instruction --> Clobbers["clobbers: List[Location]<br/>Locations invalidated but not written"]
    Instruction --> Outputs["outputs: List[Location]<br/>Locations written by instruction"]
    
    Inputs --> Order1["Step 1: Read"]
    Clobbers --> Order2["Step 2: Invalidate"]
    Outputs --> Order3["Step 3: Write"]
```

The execution order is: **read inputs → invalidate clobbers → write outputs**. This ordering is critical for dataflow analysis in the flow graph.

**Sources:** [m2c/instruction.py:107-158]()

---

## Reference Pointers

A `Reference` points to where a value was defined, either at the function prologue, at a specific instruction, or at function epilogue.

| Reference Type | Points To | File |
|---------------|-----------|------|
| `PrologueRef` | Value before function entry (args, constants) | `flow_graph.py:53` |
| `InstrRef` | Output of a specific instruction | `flow_graph.py:67` |
| `EpilogueRef` | Return value at function exit | `flow_graph.py:60` |

**Sources:** [m2c/flow_graph.py:45-98]()

---

## Type System Core Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Type` | Immutable wrapper around `TypeData` | `unify()`, `get_pointer_target()`, `get_size_bytes()` |
| `TypeData` | Mutable union-find node with type info | Accessed via `data()` on `Type` |
| `TypeMap` | Maps symbols to C types from headers | `build_typemap()` in `c_types.py` |
| `TypePool` | Registry of all struct definitions | `get_struct_by_tag_name()` |
| `StructDeclaration` | Single struct/union definition | `get_field()`, `size()` |

**Sources:** [m2c/types.py](), [m2c/c_types.py]()

---

## Quick Reference: Common Functions

### Type Casting Functions

From `translate.py:137-222`:

| Function | Purpose |
|----------|---------|
| `as_type(expr, type, silent)` | Cast expression to specific type |
| `as_f32(expr)` | Cast to 32-bit float |
| `as_f64(expr)` | Cast to 64-bit float |
| `as_sintish(expr)` | Cast to signed int |
| `as_uintish(expr)` | Cast to unsigned int |
| `as_s64(expr)` | Cast to signed 64-bit int |
| `as_u64(expr)` | Cast to unsigned 64-bit int |
| `as_intptr(expr)` | Cast to pointer-sized int |
| `as_ptr(expr)` | Cast to generic pointer |

### Instruction Evaluation Functions

From `evaluate.py`:

| Function | Purpose |
|----------|---------|
| `deref(arg, regs, stack_info, size, store)` | Dereference memory address |
| `handle_load(args, type)` | Create load expression with type |
| `make_store(args, type)` | Create store statement |
| `handle_add(left, right)` | Integer addition |
| `handle_sub(left, right)` | Integer subtraction |
| `handle_or(left, right, is_arm)` | Bitwise OR |
| `handle_shift_right(args, signed, arm)` | Right shift (logical or arithmetic) |
| `fold_divmod(expr)` | Recognize and simplify division/modulo patterns |

**Sources:** [m2c/translate.py:137-222](), [m2c/evaluate.py:69-698]()

---

For detailed documentation of specific subsections, see the child pages under this section.

---

# Page: Options and Flags Reference

# Options and Flags Reference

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



This page provides a comprehensive reference for all command-line options and flags supported by m2c. Each flag is documented with its purpose, usage, and any relevant constraints or interactions with other flags.

For practical usage examples and workflows, see [Command-Line Interface](#6.1). For information about configuration file formats, see [Configuration Options](#6.3). For details on target architecture/compiler/language combinations, see [Target Triples](#8.2).

---

## Flag Categories Overview

m2c organizes its command-line flags into four main categories:

```mermaid
graph TD
    CLI["m2c Command Line Interface"]
    
    Input["Input Options<br/>--context, --incbin-dir, -D, -U"]
    Output["Output Options<br/>-f, --globals, --visualize"]
    Format["Formatting Options<br/>--allman, --pointer-style, --comment-style"]
    Analysis["Analysis Options<br/>--target, --passes, --no-andor, --reg-vars"]
    
    CLI --> Input
    CLI --> Output
    CLI --> Format
    CLI --> Analysis
    
    Input --> Parser["parse_flags()"]
    Output --> Parser
    Format --> Parser
    Analysis --> Parser
    
    Parser --> Options["Options dataclass"]
    Options --> CodingStyle["CodingStyle"]
    Options --> Target["Target"]
    Options --> Formatter["Formatter"]
```

**Sources:** [m2c/main.py:256-710](), [m2c/options.py:134-183]()

---

## Input Options

These flags control what assembly files are processed and what contextual information is provided to the decompiler.

### Positional Arguments: `filename`

**Type:** Required, one or more filenames  
**Usage:** `m2c.py file1.s file2.s ...`

Assembly files to decompile. Files must be in GNU `as` format. The special filename `-` reads from stdin.

**Related code:** [m2c/main.py:263-268]()

---

### `--context C_FILE`

**Type:** Path, can be specified multiple times  
**Usage:** `--context ctx.c --context types.h`

Provides C header or source files (already preprocessed) to extract type information, function signatures, and struct definitions. Context files are parsed using `pycparser` and cached for performance.

The cache file for `foo/bar.c` is stored as `foo/bar.m2c` and automatically regenerates if the source changes.

**Related code:** [m2c/main.py:269-278](), [m2c/c_types.py:build_typemap]()

---

### `--no-cache`

**Type:** Boolean flag  
**Usage:** `--no-cache`

Disables caching of parsed context files. Use this in untrusted environments or when debugging context file issues. Without caching, context files are re-parsed on every invocation.

**Related code:** [m2c/main.py:279-287]()

---

### `-D SYM[=VALUE]`

**Type:** String, can be specified multiple times  
**Usage:** `-D DEBUG -D MAX_SIZE=100`

Defines preprocessor symbols for use in context files. If `=VALUE` is omitted, the symbol is defined as `1`. These definitions are available when parsing `#ifdef M2C` blocks in context files.

**Related code:** [m2c/main.py:288-295](), [m2c/main.py:627-630]()

---

### `-U SYM`

**Type:** String, can be specified multiple times  
**Usage:** `-U NDEBUG`

Explicitly undefines preprocessor symbols for use in context files.

**Related code:** [m2c/main.py:296-303](), [m2c/main.py:627-630]()

---

### `--incbin-dir DIR`

**Type:** Path, can be specified multiple times  
**Usage:** `--incbin-dir ./assets --incbin-dir ./data`

Adds search paths for resolving `.incbin` directives in assembly files. These directives include binary data directly in the assembly.

**Related code:** [m2c/main.py:304-311]()

---

## Output Options

These flags control which functions are decompiled and what supplementary information is included in the output.

### `-f FN, --function FN`

**Type:** String or integer, can be specified multiple times  
**Usage:** `-f test --function 0 -f func_0040A100`

Limits decompilation to specific functions by name or index. If not specified, all functions in the input files are decompiled. Function indices are 0-based.

**Related code:** [m2c/main.py:314-322](), [m2c/main.py:644-649]()

---

### `--globals {all,used,none}`

**Type:** Enum choice  
**Default:** `used`  
**Usage:** `--globals all`

Controls emission of global variable declarations and initializers:

| Value | Behavior |
|-------|----------|
| `used` | Emit declarations for globals referenced by decompiled functions (default) |
| `all` | Emit all globals from `.data`, `.rodata`, and `.bss` sections, including unreferenced symbols |
| `none` | Emit no global declarations; only function definitions |

When data sections are provided, `m2c` generates initializers for symbols with known types. Bitfield structs and unknown-type symbols cannot have initializers generated.

**Related code:** [m2c/main.py:323-333](), [m2c/options.py:136-139]()

---

### `--stack-structs`

**Type:** Boolean flag  
**Usage:** `--stack-structs`

Includes template struct definitions for each function's stack frame. These structs can be modified and provided back via `--context` to override inferred stack variable names and types.

The output includes comments indicating which fields were inferred versus specified in context.

**Related code:** [m2c/main.py:334-342]()

---

### `--debug`

**Type:** Boolean flag  
**Usage:** `--debug`

Includes debug information inline with the decompiled code, such as:
- Basic block boundaries and labels
- Node indices from the control flow graph
- Pattern matching information

This flag is incompatible with `--visualize`.

**Related code:** [m2c/main.py:343-348]()

---

### `--debug-patterns`

**Type:** Boolean flag  
**Usage:** `--debug-patterns`

Dumps assembly after each matched assembly pattern during the pattern matching phase. Useful for debugging pattern matching issues or understanding which patterns are being applied.

**Related code:** [m2c/main.py:349-354]()

---

### `--stacktrace`

**Type:** Boolean flag  
**Usage:** `--stacktrace`

Prints full internal stack traces when decompilation errors occur. Useful for debugging m2c itself or reporting issues.

**Related code:** [m2c/main.py:355-360]()

---

### `--print-assembly`

**Type:** Boolean flag  
**Usage:** `--print-assembly`

Prints the assembly of each function before its decompiled C code. Useful for side-by-side comparison.

**Related code:** [m2c/main.py:361-366]()

---

### `--dump-typemap`

**Type:** Boolean flag  
**Usage:** `--dump-typemap`

Dumps information about all functions and structs parsed from context files, then exits without decompiling. Primarily useful for debugging context parsing issues.

**Related code:** [m2c/main.py:367-373]()

---

### `--visualize [{asm,c}]`

**Type:** Optional enum choice  
**Default:** `c` (if flag present without value)  
**Usage:** `--visualize` or `--visualize=asm`

Generates an SVG visualization of the control flow graph instead of decompiling. Two visualization modes:

| Mode | Description |
|------|-------------|
| `c` | Shows C-level control flow with high-level constructs |
| `asm` | Shows assembly-level control flow with instructions |

This flag is incompatible with `--debug` and `--debug-patterns`.

**Related code:** [m2c/main.py:374-383]()

---

### `--sanitize-tracebacks`

**Type:** Boolean flag (hidden)  
**Usage:** `--sanitize-tracebacks`

Sanitizes tracebacks in output by removing full paths and setting line numbers to 0. Used internally by the test suite to make test output deterministic.

**Related code:** [m2c/main.py:385-389]()

---

## Formatting Options

These flags control the stylistic aspects of the generated C code.

```mermaid
graph LR
    Formatting["Formatting Options"]
    
    BraceStyle["Brace Style<br/>--allman, --knr"]
    Pointers["Pointer Style<br/>--pointer-style"]
    Numbers["Number Format<br/>--hex-case, --zfill-constants, --force-decimal"]
    Comments["Comment Style<br/>--comment-style, --comment-column"]
    Variables["Variable Naming<br/>--unk-underscore, --deterministic-vars, --descending-regs"]
    Syntax["Syntax Control<br/>--valid-syntax, --no-casts"]
    
    Formatting --> BraceStyle
    Formatting --> Pointers
    Formatting --> Numbers
    Formatting --> Comments
    Formatting --> Variables
    Formatting --> Syntax
    
    BraceStyle --> CodingStyle["CodingStyle dataclass"]
    Pointers --> CodingStyle
    Numbers --> Formatter["Formatter dataclass"]
    Comments --> CodingStyle
    Variables --> CodingStyle
    Syntax --> Formatter
```

**Sources:** [m2c/main.py:391-497](), [m2c/options.py:18-34](), [m2c/options.py:209-222]()

---

### `--valid-syntax`

**Type:** Boolean flag  
**Usage:** `--valid-syntax`

Emits valid C syntax by using macros to represent unknown types or unusual constructs. Macro definitions are provided in `m2c_macros.h`. Output is less human-readable but can be directly compiled.

This is useful for automated workflows like feeding output directly to `decomp-permuter` without manual editing.

**Related code:** [m2c/main.py:392-398]()

---

### `--allman`

**Type:** Boolean flag (mutually exclusive with `--knr`)  
**Usage:** `--allman`

Uses Allman brace style: opening braces on separate lines for all constructs.

```c
// Allman style
if (condition)
{
    statement;
}
```

**Related code:** [m2c/main.py:399-405](), [m2c/main.py:632-634]()

---

### `--knr`

**Type:** Boolean flag (mutually exclusive with `--allman`)  
**Usage:** `--knr`

Uses K&R brace style: opening braces on separate lines only for functions.

```c
// K&R style
void func()
{
    if (condition) {
        statement;
    }
}
```

**Related code:** [m2c/main.py:406-411](), [m2c/main.py:632-634]()

---

### `--indent-switch-contents`

**Type:** Boolean flag  
**Usage:** `--indent-switch-contents`

Indents switch statement contents an extra level beyond the case labels.

```c
// With --indent-switch-contents
switch (x) {
    case 0:
        statement;
        break;
}

// Without (default)
switch (x) {
case 0:
    statement;
    break;
}
```

**Related code:** [m2c/main.py:412-417](), [m2c/main.py:636]()

---

### `--pointer-style {left,right}`

**Type:** String choice  
**Default:** `right`  
**Usage:** `--pointer-style left`

Controls placement of pointer asterisks:

| Style | Example |
|-------|---------|
| `left` | `int* ptr` |
| `right` | `int *ptr` |

**Related code:** [m2c/main.py:418-425](), [m2c/main.py:637]()

---

### `--unk-underscore`

**Type:** Boolean flag  
**Usage:** `--unk-underscore`

Emits unknown struct field accesses as `unk_X` instead of `unkX`.

```c
// With --unk-underscore
struct->unk_10

// Without (default)
struct->unk10
```

**Related code:** [m2c/main.py:426-431](), [m2c/main.py:638]()

---

### `--hex-case`

**Type:** Boolean flag  
**Usage:** `--hex-case`

Displays switch case labels in hexadecimal instead of decimal. Case labels are automatically displayed in hex if the highest label exceeds 50 and there are no negative labels.

**Related code:** [m2c/main.py:432-437](), [m2c/main.py:639]()

---

### `--comment-style {multiline,oneline,none}`

**Type:** Enum choice  
**Default:** `multiline`  
**Usage:** `--comment-style oneline`

Controls comment formatting:

| Style | Format | Example |
|-------|--------|---------|
| `multiline` | C-style `/* ... */` | `/* comment */` |
| `oneline` | C++-style `// ...` | `// comment` |
| `none` | No comments | (comments omitted) |

**Related code:** [m2c/main.py:438-451](), [m2c/options.py:20-23]()

---

### `--comment-column N`

**Type:** Integer  
**Default:** `52`  
**Usage:** `--comment-column 60`

Column number to justify comments to. Set to `0` to disable justification.

**Related code:** [m2c/main.py:452-459]()

---

### `--no-casts`

**Type:** Boolean flag  
**Usage:** `--no-casts`

Suppresses all type cast expressions in the output. Useful when casts make the code harder to read or when type inference is noisy.

**Related code:** [m2c/main.py:460-465]()

---

### `--zfill-constants`

**Type:** Boolean flag  
**Usage:** `--zfill-constants`

Pads hexadecimal constants with zeros to fill their type's width.

```c
// With --zfill-constants
u32 x = 0x00000001;

// Without (default)
u32 x = 1;
```

**Related code:** [m2c/main.py:466-471]()

---

### `--force-decimal`

**Type:** Boolean flag  
**Usage:** `--force-decimal`

Forces all numeric constants to be displayed in decimal instead of hexadecimal.

**Related code:** [m2c/main.py:472-477]()

---

### `--deterministic-vars`

**Type:** Boolean flag  
**Usage:** `--deterministic-vars`

Names temporary and phi variables after their location in the source assembly rather than using an incrementing suffix. Helps reduce diff sizes in test output.

```c
// With --deterministic-vars
temp_400090 = x;

// Without (default)
temp_v0 = x;
```

**Related code:** [m2c/main.py:478-484]()

---

### `--descending-regs`

**Type:** Boolean flag  
**Usage:** `--descending-regs`

Sorts variable declarations in descending order by register number. Useful for matching specific compiler conventions.

**Related code:** [m2c/main.py:485-490]()

---

### `--backwards-bss`

**Type:** Boolean flag  
**Usage:** `--backwards-bss`

Sorts BSS variables in reverse order compared to their appearance in assembly. Some compilers emit BSS symbols in descending order.

**Related code:** [m2c/main.py:491-496]()

---

## Analysis Options

These flags control the decompilation analysis process and output quality.

```mermaid
graph TD
    Analysis["Analysis Options"]
    
    Target["Target Configuration<br/>--target"]
    Passes["Type Resolution<br/>--passes"]
    ControlFlow["Control Flow<br/>--gotos-only, --no-switches, --no-andor"]
    TypeInf["Type Inference<br/>--no-unk-inference, --union-field"]
    Optimizations["Optimizations<br/>--no-stack-spill, --heuristic-strings"]
    Variables["Variable Management<br/>--reg-vars, --goto"]
    Misc["Miscellaneous<br/>--void, --stop-on-error, --disable-gc"]
    
    Analysis --> Target
    Analysis --> Passes
    Analysis --> ControlFlow
    Analysis --> TypeInf
    Analysis --> Optimizations
    Analysis --> Variables
    Analysis --> Misc
    
    Target --> TargetClass["Target dataclass"]
    ControlFlow --> FlowGraphOpts["FlowGraph options"]
    TypeInf --> TypePoolOpts["TypePool options"]
```

**Sources:** [m2c/main.py:498-624]()

---

### `-t TARGET, --target TARGET`

**Type:** String (target triple)  
**Default:** `mips-ido-c`  
**Usage:** `--target ppc-mwcc-c++`

Specifies the target platform, compiler, and language as a triple in the format `platform-compiler-language`.

**Supported platforms:**
- `mips` - MIPS (O32 ABI, big endian)
- `mipsel` - MIPS (O32 ABI, little endian)
- `mipsee` - MIPS (EABI64, little endian)
- `ppc` - PowerPC (big endian)
- `arm` - ARM (little endian)

**Supported compilers:**
- `ido` - SGI Integrated Development Option
- `gcc` - GNU C Compiler
- `mwcc` - MetroWerks CodeWarrior

**Supported languages:**
- `c` - C language
- `c++` - C++ language (enables name demangling)

**Shorthand aliases:**
- `mips` → `mips-ido-c`
- `ppc` → `ppc-mwcc-c++`
- `arm` → `arm-gcc-c`

See [Target Triples](#8.2) for comprehensive details.

**Related code:** [m2c/main.py:499-510](), [m2c/options.py:37-131]()

---

### `--passes N, -P N`

**Type:** Integer  
**Default:** `2`  
**Usage:** `--passes 3`

Number of translation passes to perform. Multiple passes allow for iterative type refinement and improved output quality, especially when decompiling multiple functions that call each other.

Each pass performs:
1. IR translation with current type information
2. Type unification across function calls
3. Control flow structuring
4. Struct field pruning

**Related code:** [m2c/main.py:511-520](), [m2c/main.py:166-190]()

---

### `--stop-on-error`

**Type:** Boolean flag  
**Usage:** `--stop-on-error`

Stops decompilation immediately when encountering any error instead of continuing with remaining functions. Useful for automated tooling.

**Related code:** [m2c/main.py:521-526]()

---

### `--void`

**Type:** Boolean flag  
**Usage:** `--void`

Assumes the decompiled function returns `void`. Overrides inferred return type. Alternatively, provide the function prototype in context.

**Related code:** [m2c/main.py:527-532]()

---

### `--gotos-only`

**Type:** Boolean flag  
**Usage:** `--gotos-only`

Disables all control flow generation (loops, if-else, switches). Emits gotos for all branches. Produces output close to a 1:1 translation of assembly.

This is automatically enabled if the control flow graph is not reducible.

**Related code:** [m2c/main.py:533-538](), [m2c/if_statements.py:1366-1408]()

---

### `--no-ifs`

**Type:** Boolean flag (deprecated, hidden)  
**Usage:** Not recommended

Deprecated alias for `--gotos-only`. Use `--gotos-only` instead.

**Related code:** [m2c/main.py:539-544]()

---

### `--no-switches`

**Type:** Boolean flag  
**Usage:** `--no-switches`

Disables detection of "irregular" switch statements that are compiled as a tree of branches instead of a jump table. When disabled, these are emitted as a series of if-else statements.

Jump table switches are still detected and emitted.

**Related code:** [m2c/main.py:545-553]()

---

### `--no-andor`

**Type:** Boolean flag  
**Usage:** `--no-andor`

Disables detection of `&&` and `||` operators in conditional expressions. Each part of a compound condition is emitted as a separate `if` statement with gotos.

```c
// With --no-andor
if (a != 0) {
    if (b != 0) {
        goto label;
    }
}

// Without (default)
if (a && b) {
    goto label;
}
```

**Related code:** [m2c/main.py:554-559]()

---

### `--no-unk-inference`

**Type:** Boolean flag  
**Usage:** `--no-unk-inference`

Disables type inference on unknown struct fields and unknown global symbol types. See [Struct Field Inference](#3.3.2) for details on how inference works.

Unknown fields are those matching:
- `char` arrays with names starting with `unk_`
- Fields with types starting with `UNK_` or `M2C_UNK`

**Related code:** [m2c/main.py:560-568]()

---

### `--no-stack-spill`

**Type:** Boolean flag  
**Usage:** `--no-stack-spill`

Disables stack spilling detection, which normally introduces temporary variables in unoptimized code to avoid emitting unnecessary stack accesses.

**Related code:** [m2c/main.py:569-577]()

---

### `--heuristic-strings`

**Type:** Boolean flag  
**Usage:** `--heuristic-strings`

Enables heuristic detection of string constants in `.rodata` sections even when not explicitly defined using `.ascii`/`.asciz` directives.

**Related code:** [m2c/main.py:578-583]()

---

### `--reg-vars REGISTERS`

**Type:** Comma-separated list of register names  
**Usage:** `--reg-vars s0,s1,s2` or `--reg-vars saved` or `--reg-vars all`

Uses single variables instead of separate temp/phi variables for the specified registers. Useful for matching specific compiler code generation patterns.

**Special values:**
- `saved` - All callee-saved registers
- `most` - Most commonly preserved registers
- `all` - All registers
- Custom list: `s0,s1,s2` (architecture-specific register names)

**Related code:** [m2c/main.py:584-590](), [m2c/main.py:626]()

---

### `--goto PATTERN`

**Type:** String, can be specified multiple times  
**Default:** `["GOTO"]`  
**Usage:** `--goto JUMP --goto BRANCH`

Emits gotos for branches on assembly lines containing the specified substring (possibly within a comment). Multiple patterns can be specified.

To emit a goto for a single branch, add `# GOTO` to the assembly input.

**Related code:** [m2c/main.py:591-600]()

---

### `--pdb-translate`

**Type:** Boolean flag (hidden)  
**Usage:** Not for general use

Internal flag for debugging m2c using Python debugger. Not intended for end users.

**Related code:** [m2c/main.py:601-606]()

---

### `--disable-gc`

**Type:** Boolean flag  
**Usage:** `--disable-gc`

Disables Python's garbage collector. Can improve performance at the risk of running out of memory on large functions.

**Related code:** [m2c/main.py:607-613]()

---

### `--union-field STRUCT:FIELD`

**Type:** String in format `STRUCT_NAME:FIELD_NAME`, can be specified multiple times  
**Usage:** `--union-field MyUnion:int_value --union-field Config:flags`

Specifies which field to use when accessing a union type. By default, m2c may select different union fields based on context, but this flag forces a specific field.

```c
union Data {
    int int_value;
    float float_value;
};

// With --union-field Data:int_value
x = data->int_value;

// Without (m2c may choose either based on context)
x = data->float_value;  // or int_value
```

See [Union Field Overrides](#6.5) for detailed usage.

**Related code:** [m2c/main.py:614-623](), [m2c/main.py:651-663]()

---

## Flag Interactions and Constraints

Some flags interact with or constrain other flags:

```mermaid
graph TD
    Visualize["--visualize"]
    Debug["--debug"]
    DebugPatterns["--debug-patterns"]
    
    Allman["--allman"]
    KNR["--knr"]
    
    GotosOnly["--gotos-only"]
    NoAndor["--no-andor"]
    NoSwitches["--no-switches"]
    Ifs["if/loop detection"]
    
    Visualize -->|"disables"| Debug
    Visualize -->|"disables"| DebugPatterns
    
    Allman -->|"mutually exclusive"| KNR
    
    GotosOnly -->|"disables"| Ifs
    Ifs -->|"uses"| NoAndor
    Ifs -->|"uses"| NoSwitches
```

**Key constraints:**
1. `--visualize` disables `--debug` and `--debug-patterns`
2. `--allman` and `--knr` are mutually exclusive
3. `--gotos-only` effectively disables `--no-andor` and `--no-switches` (no structured control flow to apply them to)
4. Non-reducible control flow graphs automatically enable goto-only mode

**Sources:** [m2c/main.py:665-669](), [m2c/if_statements.py:1384-1394]()

---

## Usage Examples

### Basic Decompilation
```bash
m2c.py function.s
```

### With Context and Specific Function
```bash
m2c.py --context types.h --context globals.c -f main program.s
```

### Multiple Passes for Better Types
```bash
m2c.py --passes 4 --context ctx.c -f complex_func code.s
```

### Formatted for Permuter
```bash
m2c.py --valid-syntax --no-casts --deterministic-vars func.s
```

### Debug Control Flow Issues
```bash
m2c.py --debug --visualize=c -f problematic_func code.s > flow.svg
```

### Specific Code Style
```bash
m2c.py --allman --pointer-style left --comment-style oneline --unk-underscore code.s
```

### PowerPC with Custom Settings
```bash
m2c.py --target ppc-mwcc-c++ --reg-vars saved --no-stack-spill game.s
```

**Sources:** [README.md:16-23](), [README.md:254-259]()

---

## Options Dataclass Structure

The `Options` dataclass consolidates all command-line arguments:

```mermaid
classDiagram
    class Options {
        +List~str~ filenames
        +List~Union[int,str]~ function_indexes_or_names
        +bool debug
        +bool void
        +bool ifs
        +bool switch_detection
        +bool andor_detection
        +List~str~ reg_vars
        +List~str~ goto_patterns
        +List~Path~ c_contexts
        +bool use_cache
        +CodingStyle coding_style
        +Target target
        +bool unk_inference
        +int passes
        +Dict~str,str~ union_field_overrides
        +formatter() Formatter
    }
    
    class CodingStyle {
        +bool newline_after_function
        +bool newline_after_if
        +bool newline_before_else
        +int switch_indent_level
        +bool pointer_style_left
        +bool unknown_underscore
        +bool hex_case
        +CommentStyle comment_style
        +int comment_column
    }
    
    class Target {
        +PlatformEnum platform
        +ArchEnum arch
        +EndianEnum endian
        +CompilerEnum compiler
        +LanguageEnum language
        +parse(str) Target
    }
    
    class Formatter {
        +CodingStyle coding_style
        +str indent_step
        +bool skip_casts
        +bool zfill_constants
        +bool force_decimal
        +bool descending_regs
        +bool backwards_bss
        +indent(str, int) str
        +with_comments(str, List~str~) str
    }
    
    Options --> CodingStyle
    Options --> Target
    Options --> Formatter
    Formatter --> CodingStyle
```

**Sources:** [m2c/options.py:134-194](), [m2c/options.py:18-34](), [m2c/options.py:36-131](), [m2c/options.py:209-303]()

---

# Page: Target Triples

# Target Triples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/if_statements.py](m2c/if_statements.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/main.py](m2c/main.py)
- [m2c/options.py](m2c/options.py)
- [m2c/translate.py](m2c/translate.py)
- [website.py](website.py)

</details>



## Purpose and Scope

This page documents m2c's **target triple** system, which specifies the combination of platform architecture, compiler, and source language for decompilation. Target triples control architecture-specific instruction parsing, compiler-specific heuristics, and language-specific features like C++ name demangling.

For general usage information about command-line options, see [Options and Flags Reference](#8.1). For details about architecture-specific implementations, see [Architecture Support](#4).

## Overview

m2c uses a target triple to configure the decompiler for specific platform/compiler/language combinations. The target triple determines:

- Which instruction set architecture (ISA) parser to use
- Which compiler-specific optimization patterns to recognize
- Whether to demangle C++ symbols
- Endianness of the target platform
- Architecture-specific calling conventions and ABI details

Target triples are specified using the `--target` or `-t` command-line flag:

```bash
m2c --target mips-ido-c input.s
```

**Sources:** [README.md:26-48](), [m2c/options.py:18-132]()

## Target Triple Format

### Syntax

Target triples follow the format `platform-compiler-language`, where:

- `platform`: The target architecture/platform (required)
- `compiler`: The compiler toolchain (optional, defaults to platform default)
- `language`: The source language (optional, defaults to compiler default)

```mermaid
graph LR
    Triple["Target Triple"] --> Platform["Platform<br/>(required)"]
    Triple --> Compiler["Compiler<br/>(optional)"]
    Triple --> Language["Language<br/>(optional)"]
    
    Platform --> PlatformDefault["Default Compiler<br/>for Platform"]
    Compiler --> CompilerDefault["Default Language<br/>for Compiler"]
    
    PlatformDefault -.fallback.-> Compiler
    CompilerDefault -.fallback.-> Language
```

### Parsing Logic

When components are omitted, m2c applies the following defaults:

| Platform | Default Compiler | Default Language (IDO/GCC) | Default Language (MWCC) |
|----------|------------------|----------------------------|-------------------------|
| `mips`   | `ido`           | `c`                        | N/A                     |
| `mipsel` | `ido`           | `c`                        | N/A                     |
| `mipsee` | `ido`           | `c`                        | N/A                     |
| `ppc`    | `mwcc`          | N/A                        | `c++`                   |
| `arm`    | `gcc`           | `c`                        | N/A                     |

**Examples:**
- `mips` → `mips-ido-c` (platform default compiler, compiler default language)
- `ppc` → `ppc-mwcc-c++` (platform default compiler, MWCC default language)
- `mips-gcc` → `mips-gcc-c` (explicit compiler, compiler default language)

**Sources:** [m2c/options.py:88-131](), [README.md:32-48]()

## Target Components

### Platform Architecture

```mermaid
graph TB
    subgraph "Platform Enum"
        MIPS["mips"]
        MIPSEL["mipsel"]
        MIPSEE["mipsee"]
        PPC["ppc"]
        ARM["arm"]
    end
    
    subgraph "Architecture Enum"
        ArchMIPS["MIPS"]
        ArchPPC["PPC"]
        ArchARM["ARM"]
    end
    
    subgraph "Endianness"
        Big["BIG"]
        Little["LITTLE"]
    end
    
    MIPS --> ArchMIPS
    MIPSEL --> ArchMIPS
    MIPSEE --> ArchMIPS
    PPC --> ArchPPC
    ARM --> ArchARM
    
    MIPS --> Big
    MIPSEL --> Little
    MIPSEE --> Little
    PPC --> Big
    ARM --> Little
```

The `PlatformEnum` represents the specific platform variant, which determines both the instruction set architecture and endianness:

| Platform | Arch | Endianness | Description |
|----------|------|------------|-------------|
| `mips` | MIPS | Big Endian | MIPS with O32 ABI (N64, PS1, etc.) |
| `mipsel` | MIPS | Little Endian | MIPS with O32 ABI, little endian |
| `mipsee` | MIPS | Little Endian | MIPS with EABI64, little endian (PS2) |
| `ppc` | PPC | Big Endian | PowerPC (GameCube, Wii, etc.) |
| `arm` | ARM | Little Endian | ARM (GBA, DS, 3DS, etc.) |

**Sources:** [m2c/options.py:38-59](), [README.md:35-41]()

### Compiler

The compiler component enables compiler-specific heuristics and pattern matching:

| Compiler | Full Name | Primary Use Cases |
|----------|-----------|-------------------|
| `ido` | SGI Integrated Development Option | MIPS (N64, PS1, PS2) |
| `gcc` | GNU C Compiler | MIPS, ARM (cross-platform) |
| `mwcc` | MetroWerks CodeWarrior | PowerPC (GameCube, Wii), ARM |

Each compiler has distinct optimization patterns and code generation strategies that m2c recognizes. For example:

- **IDO**: Specific division-by-constant patterns, MIPS-specific optimizations
- **GCC**: Different register allocation, standard optimization patterns
- **MWCC**: C++ support with CodeWarrior name mangling, PowerPC-specific patterns

**Sources:** [m2c/options.py:69-73](), [README.md:42-46]()

### Language

The language component affects symbol handling and output formatting:

| Language | Enum Value | Features |
|----------|------------|----------|
| `c` | `LanguageEnum.C` | Standard C decompilation |
| `c++` | `LanguageEnum.CXX` | C++ symbol demangling (CodeWarrior) |

When `c++` is specified with the `mwcc` compiler, m2c will attempt to demangle C++ symbols using CodeWarrior's name mangling scheme via `demangle_codewarrior_parse()`.

**Sources:** [m2c/options.py:74-77](), [m2c/translate.py:27]()

## Complete Target Triple Reference

### All Valid Combinations

The following table lists all valid target triple combinations supported by m2c:

| Target Triple | Platform | Arch | Endian | Compiler | Language | Common Use Cases |
|--------------|----------|------|--------|----------|----------|------------------|
| `mips-ido-c` | mips | MIPS | Big | IDO | C | N64, PS1 |
| `mips-gcc-c` | mips | MIPS | Big | GCC | C | MIPS toolchains |
| `mipsel-ido-c` | mipsel | MIPS | Little | IDO | C | PS1, PSP |
| `mipsel-gcc-c` | mipsel | MIPS | Little | GCC | C | Little-endian MIPS |
| `mipsee-ido-c` | mipsee | MIPS | Little | IDO | C | PS2 (EABI64) |
| `mipsee-gcc-c` | mipsee | MIPS | Little | GCC | C | PS2 (EABI64) |
| `ppc-mwcc-c` | ppc | PPC | Big | MWCC | C | GameCube, Wii |
| `ppc-mwcc-c++` | ppc | PPC | Big | MWCC | C++ | GameCube, Wii (C++) |
| `ppc-gcc-c` | ppc | PPC | Big | GCC | C | PowerPC GCC |
| `arm-gcc-c` | arm | ARM | Little | GCC | C | GBA, DS, 3DS |
| `arm-mwcc-c++` | arm | ARM | Little | MWCC | C++ | ARM with CodeWarrior |

**Sources:** [website.py:68-77](), [m2c/options.py:88-131]()

### Short-Form Aliases

When compiler and/or language are omitted, the following expansions occur:

| Short Form | Expands To | Rationale |
|------------|------------|-----------|
| `mips` | `mips-ido-c` | IDO is the most common MIPS compiler |
| `mipsel` | `mipsel-ido-c` | IDO default for little-endian |
| `mipsee` | `mipsee-ido-c` | IDO default for EABI64 |
| `ppc` | `ppc-mwcc-c++` | MWCC is standard for GameCube/Wii, C++ default |
| `arm` | `arm-gcc-c` | GCC is standard for ARM platforms |
| `mips-gcc` | `mips-gcc-c` | C is default for non-MWCC |
| `ppc-mwcc` | `ppc-mwcc-c++` | C++ is default for MWCC |

**Sources:** [m2c/options.py:107-121]()

## Implementation Details

### Target Parsing

```mermaid
graph TB
    Input["Target String<br/>(e.g., 'mips-ido-c')"]
    
    Split["Split on '-'<br/>→ ['mips', 'ido', 'c']"]
    
    ParsePlatform["Parse Platform<br/>Target.PlatformEnum(terms[0])"]
    
    DeduceArch["Deduce Architecture<br/>platform.arch"]
    
    DeduceEndian["Deduce Endianness<br/>(MIPSEL/MIPSEE/ARM → LITTLE)"]
    
    ParseCompiler{"Compiler<br/>Specified?"}
    DefaultCompiler["Apply Default:<br/>PPC→MWCC<br/>ARM→GCC<br/>MIPS→IDO"]
    ParseCompilerExplicit["Parse Compiler<br/>Target.CompilerEnum(terms[1])"]
    
    ParseLanguage{"Language<br/>Specified?"}
    DefaultLanguage["Apply Default:<br/>MWCC→C++<br/>Others→C"]
    ParseLanguageExplicit["Parse Language<br/>Target.LanguageEnum(terms[2])"]
    
    Result["Target Object<br/>(platform, arch, endian,<br/>compiler, language)"]
    
    Input --> Split
    Split --> ParsePlatform
    ParsePlatform --> DeduceArch
    ParsePlatform --> DeduceEndian
    DeduceArch --> ParseCompiler
    DeduceEndian --> ParseCompiler
    
    ParseCompiler -->|"len(terms) >= 2"| ParseCompilerExplicit
    ParseCompiler -->|"len(terms) < 2"| DefaultCompiler
    ParseCompilerExplicit --> ParseLanguage
    DefaultCompiler --> ParseLanguage
    
    ParseLanguage -->|"len(terms) >= 3"| ParseLanguageExplicit
    ParseLanguage -->|"len(terms) < 3"| DefaultLanguage
    
    ParseLanguageExplicit --> Result
    DefaultLanguage --> Result
```

The `Target.parse()` method implements this logic:

1. **Split the input string** on hyphens (`-`)
2. **Parse the platform** (required, first component)
3. **Deduce architecture** from platform via `platform.arch` property
4. **Deduce endianness** based on platform type
5. **Parse or default compiler** (second component if present)
6. **Parse or default language** (third component if present)
7. **Construct Target object** with all five attributes

**Sources:** [m2c/options.py:88-131]()

### Architecture Selection

```mermaid
graph LR
    Target["Target Object"]
    
    ArchCheck{"target.arch"}
    
    MipsCheck{"target.platform"}
    MipsArch["MipsArch()"]
    MipseeArch["MipseeArch()"]
    
    PpcArch["PpcArch()"]
    ArmArch["ArmArch()"]
    
    DecompProcess["Decompilation<br/>Process"]
    
    Target --> ArchCheck
    ArchCheck -->|"MIPS"| MipsCheck
    ArchCheck -->|"PPC"| PpcArch
    ArchCheck -->|"ARM"| ArmArch
    
    MipsCheck -->|"MIPSEE"| MipseeArch
    MipsCheck -->|"MIPS/MIPSEL"| MipsArch
    
    MipsArch --> DecompProcess
    MipseeArch --> DecompProcess
    PpcArch --> DecompProcess
    ArmArch --> DecompProcess
```

The main entry point uses the target to instantiate the appropriate architecture backend:

```python
# Pseudocode from m2c/main.py:74-86
if target.arch == Target.ArchEnum.MIPS:
    if target.platform == Target.PlatformEnum.MIPSEE:
        arch = MipseeArch()
    else:
        arch = MipsArch()
elif target.arch == Target.ArchEnum.PPC:
    arch = PpcArch()
elif target.arch == Target.ArchEnum.ARM:
    arch = ArmArch()
```

**Sources:** [m2c/main.py:74-86]()

## Behavioral Differences by Target

### Endianness

The target's endianness affects:

- **Data section parsing**: Byte order for multi-byte values
- **Floating-point literals**: Byte order for IEEE 754 representation
- **Unaligned load/store handling**: Different patterns for big vs. little endian

Endianness is queried via `target.is_big_endian()`:

```python
# Example from evaluate.py
endian = ">" if target.is_big_endian() else "<"
val = struct.unpack(endian + fmt, data[:size])[0]
```

**Sources:** [m2c/options.py:84-85](), [m2c/evaluate.py:479]()

### Compiler-Specific Patterns

Different compilers generate distinct assembly patterns for the same source code:

| Compiler | Pattern Examples |
|----------|------------------|
| IDO | Division by power-of-two patterns, MIPS-specific optimizations |
| GCC | Generic optimization patterns, different register allocation |
| MWCC | CodeWarrior-specific patterns, C++ name mangling, struct copy patterns |

**MIPS IDO Example**: Division by constant optimization detection
- Pattern: `bgez`, `sra`, `addiu`, `sra` sequence for signed division by power of 2
- Detected in: `DivP2Pattern1`, `DivP2Pattern2`

**PPC MWCC Example**: Built-in register save/restore functions
- Pattern: Calls to `_savegpr_N`, `_restgpr_N`, `_savefpr_N`, `_restfpr_N`
- Expanded in: `SaveRestoreRegsFnPattern`

**ARM MWCC Example**: Short jump table optimization for switch statements
- Pattern: `adds`, `add`, `ldrh`, `movs`, `movs`, `add` sequence
- Detected in: `ShortJumpTablePattern`

**Sources:** [m2c/arch_mips.py:175-289](), [m2c/arch_ppc.py:173-224](), [m2c/arch_arm.py:496-529]()

### Language-Specific Features

When `language == LanguageEnum.CXX` and `compiler == CompilerEnum.MWCC`:

1. **Symbol demangling** via `demangle_codewarrior_parse()`
2. **C++ function signature reconstruction**
3. **Namespace handling**

Example demangling flow:

```mermaid
graph LR
    Mangled["Mangled Symbol<br/>'__ct__5ThingFv'"]
    
    Parse["demangle_codewarrior_parse()"]
    
    CxxSymbol["CxxSymbol<br/>(class='Thing',<br/>method='__ct')"]
    
    Format["Format as C++<br/>'Thing::Thing(void)'"]
    
    Mangled --> Parse
    Parse --> CxxSymbol
    CxxSymbol --> Format
```

**Sources:** [m2c/translate.py:27](), [m2c/options.py:74-77]()

## Usage Examples

### Basic Usage

```bash
# Decompile N64 assembly (IDO compiler)
m2c --target mips-ido-c input.s

# Decompile GameCube C++ (MWCC compiler)
m2c --target ppc-mwcc-c++ input.s

# Decompile GBA assembly (GCC compiler)
m2c --target arm-gcc-c input.s
```

### Using Short Forms

```bash
# These are equivalent to the above
m2c --target mips input.s
m2c --target ppc input.s
m2c --target arm input.s
```

### With Context Files

```bash
# Decompile with type information
m2c --target mips-gcc-c --context types.c input.s

# Multiple architectures from the same codebase
m2c --target ppc-mwcc-c++ --context ctx.h game.s
m2c --target ppc-gcc-c --context ctx.h game.s  # Compare compilers
```

**Sources:** [README.md:16-23](), [README.md:32-34]()

## Target Storage in Options

The parsed `Target` object is stored in the `Options` dataclass and passed throughout the decompilation pipeline:

```mermaid
graph TB
    CLI["Command Line<br/>--target mips-ido-c"]
    
    Parse["argparse<br/>+ Target.parse()"]
    
    Options["Options<br/>(target: Target)"]
    
    GlobalInfo["GlobalInfo<br/>(target: Target)"]
    
    Arch["Arch Backend<br/>(MipsArch)"]
    
    Parser["Assembly Parser<br/>(arch-specific)"]
    Translator["IR Translator<br/>(arch-specific)"]
    
    CLI --> Parse
    Parse --> Options
    Options --> GlobalInfo
    Options --> Arch
    
    GlobalInfo --> Parser
    GlobalInfo --> Translator
    Arch --> Parser
    Arch --> Translator
```

Key data flows:
1. **CLI parsing** → `Options.target`
2. **Architecture selection** → Instantiate `Arch` subclass
3. **Global info** → `GlobalInfo.target` for endianness checks
4. **Pattern matching** → Architecture-specific patterns in `Arch` implementations

**Sources:** [m2c/options.py:134-219](), [m2c/main.py:74-86](), [m2c/translate.py:262-274]()

---

# Page: Data Structures Reference

# Data Structures Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [m2c/types.py](m2c/types.py)
- [run_tests.py](run_tests.py)
- [tests/end_to_end/union_override/ctx.h](tests/end_to_end/union_override/ctx.h)
- [tests/end_to_end/union_override/test-flags.txt](tests/end_to_end/union_override/test-flags.txt)
- [tests/end_to_end/union_override/test-out.c](tests/end_to_end/union_override/test-out.c)
- [tests/end_to_end/union_override/test.s](tests/end_to_end/union_override/test.s)
- [tests/end_to_end/union_override_samesize/ctx.h](tests/end_to_end/union_override_samesize/ctx.h)
- [tests/end_to_end/union_override_samesize/test-flags.txt](tests/end_to_end/union_override_samesize/test-flags.txt)
- [tests/end_to_end/union_override_samesize/test-out.c](tests/end_to_end/union_override_samesize/test-out.c)
- [tests/end_to_end/union_override_samesize/test.s](tests/end_to_end/union_override_samesize/test.s)

</details>



## Purpose and Scope

This page documents the key data structures used throughout the m2c decompiler. These structures represent assembly instructions, intermediate representations, type information, and control flow at various stages of the decompilation pipeline. For information about how these structures are used in the overall decompilation process, see [Decompilation Pipeline](#3.1). For architecture-specific instruction handling, see [Architecture Support](#4).

The data structures are organized into several categories:
- **Type System**: Type representation, unification, and struct management
- **Expression/Statement IR**: High-level intermediate representation for C code generation
- **Instruction Representation**: Assembly parsing and instruction dependencies
- **Control Flow**: Basic blocks, flow graphs, and CFG nodes
- **Pattern Matching**: Templates for recognizing and transforming code patterns

---

## Type System Data Structures

The type system maintains mutable type information that is progressively refined during decompilation through unification.

### Type and TypeData

**Diagram: Type System Core Structure**

```mermaid
graph TB
    Type["Type<br/>(wrapper class)"]
    TypeData["TypeData<br/>(union-find node)"]
    TypePool["TypePool<br/>(global state)"]
    
    Type -->|"contains"| TypeData
    Type -->|"accesses"| TypePool
    
    TypeData -->|"_parent"| TypeData
    TypeData -->|"struct"| StructDeclaration
    TypeData -->|"fn_sig"| FunctionSignature
    
    TypePool -->|"manages"| StructDeclaration
    TypePool -->|"union_field_overrides"| FieldOverrides["Dict[str, str]"]
    
    StructDeclaration -->|"fields"| StructField["StructField[]"]
    FunctionSignature -->|"params"| FunctionParam["FunctionParam[]"]
```

**Sources:** [m2c/types.py:136-300]()

The `Type` class ([m2c/types.py:302-700]()) is a wrapper around `TypeData` that provides operations for type manipulation:
- **Unification**: `Type.unify()` merges two types using union-find
- **Field Access**: `get_field()` and `get_deref_field()` resolve struct member access by offset
- **Conversions**: Methods to convert between internal `Type` and pycparser `CType` AST nodes

`TypeData` ([m2c/types.py:137-300]()) uses a union-find structure with path compression:
- `_parent`: Points to parent in union-find tree (None for root)
- Kind flags (`K_INT`, `K_PTR`, `K_FLOAT`, etc.) track type categories
- Size information for int/pointer types
- References to `StructDeclaration` or `FunctionSignature` for complex types

**Table: TypeData Kind Flags**

| Flag | Value | Meaning |
|------|-------|---------|
| `K_INT` | 1 << 0 | Integer type |
| `K_PTR` | 1 << 1 | Pointer type |
| `K_FLOAT` | 1 << 2 | Floating-point type |
| `K_FN` | 1 << 3 | Function type |
| `K_VOID` | 1 << 4 | Void type |
| `K_ARRAY` | 1 << 5 | Array type |
| `K_STRUCT` | 1 << 6 | Struct/union type |

**Sources:** [m2c/types.py:137-146]()

### TypePool

`TypePool` ([m2c/types.py:31-135]()) manages global type state:
- `structs: Set[StructDeclaration]` - All known struct declarations
- `structs_by_tag_name: Dict[str, StructDeclaration]` - Lookup by struct tag
- `structs_by_ctype: Dict[CStructUnion, StructDeclaration]` - Lookup by C AST type
- `union_field_overrides: Dict[str, str]` - User-specified union field preferences (from `--union-field`)

**Sources:** [m2c/types.py:31-135]()

### StructDeclaration and Field Access

**Diagram: Struct Field Resolution**

```mermaid
graph LR
    AccessPath["AccessPath<br/>List[Union[str, int]]"]
    
    StructDeclaration -->|"fields"| StructField
    StructField -->|"name: str"| FieldName
    StructField -->|"offset: int"| Offset
    StructField -->|"size: Optional[int]"| Size
    StructField -->|"type: Type"| Type
    
    GetField["get_field(offset, size)"] --> FieldPath["Tuple[AccessPath, Type, bool]"]
    
    Union["UnionDeclaration"] -.->|"subclass"| StructDeclaration
    Union -->|"field_prefs"| Preferences["Dict[int, str]"]
```

**Sources:** [m2c/types.py:702-977]()

`StructDeclaration` ([m2c/types.py:702-977]()) represents struct and union types:
- `fields: List[StructField]` - Ordered list of struct members
- `tag_name: Optional[str]` - C struct tag (e.g., "struct Foo")
- `typedef_name: Optional[str]` - Typedef alias
- `align: int` - Alignment requirement
- `is_stack: bool` - True if this represents a stack frame

`AccessPath` ([m2c/types.py:28]()) represents a path through nested structs/arrays:
```python
AccessPath = List[Union[str, int]]  # e.g., ["foo", 3, "bar"] -> .foo[3].bar
```

**Sources:** [m2c/types.py:28](), [m2c/types.py:702-977]()

---

## Expression and Statement Data Structures

The IR layer represents decompiled code as expression trees and statements that are eventually formatted as C code.

### Expression Hierarchy

**Diagram: Expression Class Hierarchy**

```mermaid
graph TB
    Expression["Expression<br/>(base class)"]
    
    Expression --> Literal["Literal<br/>(constants)"]
    Expression --> GlobalSymbol["GlobalSymbol<br/>(global vars/funcs)"]
    Expression --> LocalVar["LocalVar<br/>(stack variables)"]
    Expression --> Var["Var<br/>(temp variables)"]
    Expression --> PassedInArg["PassedInArg<br/>(function arguments)"]
    
    Expression --> BinaryOp["BinaryOp<br/>(+, -, *, etc.)"]
    Expression --> UnaryOp["UnaryOp<br/>(-, ~, !, etc.)"]
    Expression --> TernaryOp["TernaryOp<br/>(? :)"]
    Expression --> Cast["Cast<br/>(type conversion)"]
    
    Expression --> StructAccess["StructAccess<br/>(struct.field)"]
    Expression --> ArrayAccess["ArrayAccess<br/>(array[index])"]
    Expression --> AddressOf["AddressOf<br/>(&expr)"]
    
    Expression --> FuncCall["FuncCall<br/>(function calls)"]
    Expression --> Condition["Condition<br/>(base for conditionals)"]
    
    Condition --> ExprCondition["ExprCondition<br/>(bool expr)"]
    Condition --> BinaryOp
```

**Sources:** [m2c/translate.py:1100-2500]()

All expressions inherit from `Expression` ([m2c/translate.py:1100-1175]()):
- `type: Type` - The expression's type (refined through unification)
- `use()` - Marks expression as used (for eliminating dead code)
- `format()` - Converts to C code string

Key expression types:

**Literal** ([m2c/translate.py:1177-1300]()): Numeric/string constants
- `value: int` - The constant value
- Special formatting for hex, floats, function pointers

**BinaryOp** ([m2c/translate.py:1400-1600]()): Binary operations
- `left: Expression`, `right: Expression` - Operands
- `op: str` - Operator ("+", "-", "==", etc.)
- `is_comparison()` - Returns true for comparison operators

**StructAccess** ([m2c/translate.py:1900-2100]()): Struct member access
- `struct_var: Expression` - Base expression
- `offset: int` - Byte offset into struct
- `field_path: Optional[AccessPath]` - Path to field if known
- `stack_info: StackInfo` - For resolving types

**FuncCall** ([m2c/translate.py:2200-2300]()): Function calls
- `function: Expression` - Function expression
- `args: List[Expression]` - Argument list

**Sources:** [m2c/translate.py:1100-2500]()

### Statement Types

**Diagram: Statement Structures**

```mermaid
graph TB
    Statement["Statement<br/>(base class)"]
    
    Statement --> ExprStmt["ExprStmt<br/>(expression statement)"]
    Statement --> StoreStmt["StoreStmt<br/>(assignment)"]
    Statement --> SetPhiStmt["SetPhiStmt<br/>(phi assignment)"]
    Statement --> CommentStmt["CommentStmt<br/>(// comment)"]
    
    StoreStmt -->|"source"| Expression
    StoreStmt -->|"dest"| Expression
    
    SetPhiStmt -->|"reg"| Register
    SetPhiStmt -->|"expr"| PhiExpr["PhiExpr/NaivePhiExpr"]
```

**Sources:** [m2c/translate.py:2500-2800]()

Statement types represent different kinds of C statements:

- **ExprStmt** ([m2c/translate.py:2510-2540]()): Expression evaluated for side effects (e.g., function calls)
- **StoreStmt** ([m2c/translate.py:2542-2600]()): Assignment `dest = source`
- **SetPhiStmt** ([m2c/translate.py:2700-2750]()): Phi node assignment (used for SSA-like register merging)
- **CommentStmt** ([m2c/translate.py:2760-2780]()): C comment in output

**Sources:** [m2c/translate.py:2500-2800]()

### NodeState and RegInfo

**Diagram: Translation State Management**

```mermaid
graph TB
    NodeState["NodeState<br/>(per-block state)"]
    RegInfo["RegInfo<br/>(register tracking)"]
    StackInfo["StackInfo<br/>(function state)"]
    
    NodeState -->|"regs"| RegInfo
    NodeState -->|"stack_info"| StackInfo
    NodeState -->|"block"| Block
    
    RegInfo -->|"contents: Dict"| RegContents["Dict[Register, RegExpression]"]
    RegInfo -->|"refers_to: Dict"| RegRefers["Dict[Register, Expression]"]
    
    StackInfo -->|"local_vars"| LocalVar
    StackInfo -->|"arguments"| PassedInArg
    StackInfo -->|"planned_vars"| PlannedVars["Dict[(Register, Reference), Var]"]
    StackInfo -->|"unique_type_map"| TypeMap["Dict[(str, object), Type]"]
```

**Sources:** [m2c/translate.py:2900-3200](), [m2c/translate.py:278-575]()

`RegInfo` ([m2c/translate.py:2900-3200]()) tracks register contents during translation:
- `contents: Dict[Register, RegExpression]` - Current value in each register
- `refers_to: Dict[Register, Expression]` - Expression the register refers to (for tracking variables)
- Methods: `__getitem__()` to read, `set_with_meta()` to write

`StackInfo` ([m2c/translate.py:278-575]()) maintains function-wide state:
- `allocated_stack_size: int` - Total stack frame size
- `local_vars: List[LocalVar]` - Stack variables
- `arguments: List[PassedInArg]` - Function parameters
- `planned_vars: Dict[(Register, Reference), Var]` - Variables planned from previous passes
- `unique_type_map: Dict[(str, object), Type]` - Ensures unique types for each location

**Sources:** [m2c/translate.py:2900-3200](), [m2c/translate.py:278-575]()

---

## Instruction and Assembly Data Structures

These structures represent assembly instructions and their parsed forms with dependency information.

### Instruction Dependencies

**Diagram: Instruction Structure**

```mermaid
graph TB
    Instruction["Instruction"]
    AsmInstruction["AsmInstruction<br/>(raw asm)"]
    InstructionMeta["InstructionMeta<br/>(source location)"]
    
    Instruction -->|"mnemonic: str"| Mnemonic
    Instruction -->|"args: List[Argument]"| Args
    Instruction -->|"meta"| InstructionMeta
    
    Instruction -->|"inputs"| InputLocs["List[Location]"]
    Instruction -->|"clobbers"| ClobberLocs["List[Location]"]
    Instruction -->|"outputs"| OutputLocs["List[Location]"]
    
    Instruction -->|"jump_target"| JumpTarget["Optional[JumpTarget/Register/List]"]
    Instruction -->|"eval_fn"| EvalFn["Optional[Callable]"]
    
    Location["Location"] -->|"Union"| Register
    Location -->|"Union"| StackLocation
    
    StackLocation -->|"offset: int"| StackOffset
    StackLocation -->|"symbolic_offset"| SymOffset["Optional[str]"]
```

**Sources:** [m2c/instruction.py:82-150](), [m2c/asm_instruction.py:27-161]()

`Instruction` ([m2c/instruction.py:106-150]()) is the parsed representation of an assembly instruction:

**Table: Instruction Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `mnemonic` | `str` | Instruction name (e.g., "lw", "addiu") |
| `args` | `List[Argument]` | Instruction arguments |
| `inputs` | `List[Location]` | Registers/stack read |
| `outputs` | `List[Location]` | Registers/stack written |
| `clobbers` | `List[Location]` | Registers/stack invalidated |
| `jump_target` | `Optional[...]` | Branch/jump target if applicable |
| `eval_fn` | `Optional[Callable]` | Function to evaluate instruction to IR |

The dependency tracking (`inputs`, `outputs`, `clobbers`) enables:
- Register liveness analysis
- Dead code elimination
- Instruction reordering in patterns

**Sources:** [m2c/instruction.py:106-150]()

### Assembly Arguments

**Diagram: Argument Type Hierarchy**

```mermaid
graph TB
    Argument["Argument<br/>(Union type)"]
    
    Argument --> Register["Register<br/>(register_name: str)"]
    Argument --> RegisterList["RegisterList<br/>(regs: List[Register])"]
    Argument --> AsmLiteral["AsmLiteral<br/>(value: int)"]
    Argument --> AsmGlobalSymbol["AsmGlobalSymbol<br/>(symbol_name: str)"]
    Argument --> AsmAddressMode["AsmAddressMode<br/>(memory access)"]
    Argument --> BinOp["BinOp<br/>(op, lhs, rhs)"]
    Argument --> Macro["Macro<br/>(%hi, %lo, etc.)"]
    
    AsmAddressMode -->|"base"| Register
    AsmAddressMode -->|"addend"| Argument
    AsmAddressMode -->|"writeback"| Writeback["Optional[Writeback]"]
    
    BinOp -->|"lhs"| Argument
    BinOp -->|"rhs"| Argument
```

**Sources:** [m2c/asm_instruction.py:27-161]()

Assembly arguments represent different kinds of operands:

- **Register** ([m2c/asm_instruction.py:27-48]()): CPU register (e.g., `$v0`, `r3`, `f1`)
- **AsmLiteral** ([m2c/asm_instruction.py:89-98]()): Immediate value
- **AsmGlobalSymbol** ([m2c/asm_instruction.py:58-77]()): Symbol reference
- **AsmAddressMode** ([m2c/asm_instruction.py:105-126]()): Memory operand `addend(base)` or `[base, addend]`
- **BinOp** ([m2c/asm_instruction.py:128-136]()): Binary operation (ARM barrel shifter, address calculation)
- **Macro** ([m2c/asm_instruction.py:80-87]()): Assembler macro like `%hi(symbol)`

**Sources:** [m2c/asm_instruction.py:27-161]()

### Location Type

**Diagram: Location Usage**

```mermaid
graph LR
    Location["Location = Union[Register, StackLocation]"]
    
    Instruction -->|"inputs"| Location
    Instruction -->|"outputs"| Location
    Instruction -->|"clobbers"| Location
    
    InstrRef["InstrRef"] -->|"refers to output"| Location
    PrologueRef["PrologueRef"] -->|"initial value"| Location
    RegInfo["RegInfo.contents"] -->|"maps"| Location
```

**Sources:** [m2c/instruction.py:22-79]()

`Location` ([m2c/instruction.py:79]()) is a union type:
```python
Location = Union[Register, StackLocation]
```

`StackLocation` ([m2c/instruction.py:22-77]()) represents a word on the stack:
- `offset: int` - Offset from stack pointer (aligned to 4)
- `symbolic_offset: Optional[str]` - Pattern variable (e.g., "N" in `N($sp)`)

**Sources:** [m2c/instruction.py:22-79]()

---

## Control Flow Graph Data Structures

The flow graph represents control flow as a directed graph of basic blocks.

### FlowGraph and Block

**Diagram: FlowGraph Structure**

```mermaid
graph TB
    FlowGraph["FlowGraph"]
    
    FlowGraph -->|"nodes: List"| Node
    FlowGraph -->|"entry_node()"| EntryNode["returns first node"]
    FlowGraph -->|"terminal_node"| TerminalNode
    
    Node["Node<br/>(base class)"] -->|"block"| Block
    Node -->|"parents: List"| Node
    
    BaseNode["BaseNode"] -.->|"subclass"| Node
    ConditionalNode["ConditionalNode"] -.->|"subclass"| Node
    SwitchNode["SwitchNode"] -.->|"subclass"| Node
    ReturnNode["ReturnNode"] -.->|"subclass"| Node
    TerminalNode["TerminalNode"] -.->|"subclass"| Node
    
    Block -->|"instruction_refs"| InstrRef
    Block -->|"label"| Label["Optional[Label]"]
    Block -->|"block_info"| BlockInfo["object (from translate.py)"]
    
    InstrRef -->|"instruction"| Instruction
    InstrRef -->|"block"| Block
```

**Sources:** [m2c/flow_graph.py:500-800](), [m2c/flow_graph.py:100-132]()

`FlowGraph` ([m2c/flow_graph.py:500-620]()) represents the control flow graph:
- `nodes: List[Node]` - All nodes in the graph
- `terminal_node: TerminalNode` - Unique exit node
- Methods for traversal: `entry_node()`, topological iteration

`Block` ([m2c/flow_graph.py:100-132]()) represents a basic block:
- `instruction_refs: List[InstrRef]` - Instructions in this block
- `label: Optional[Label]` - Assembly label if present
- `index: int` - Unique block index
- `block_info: object` - Translation state (typed as object to avoid circular dependency)

**Sources:** [m2c/flow_graph.py:500-800](), [m2c/flow_graph.py:100-132]()

### Node Types and Control Flow

**Diagram: Node Type Hierarchy**

```mermaid
graph TB
    Node["Node<br/>(abstract base)"]
    
    BaseNode["BaseNode<br/>(unconditional)"] -.->|"subclass"| Node
    ConditionalNode["ConditionalNode<br/>(if/branch)"] -.->|"subclass"| Node
    SwitchNode["SwitchNode<br/>(switch/jump table)"] -.->|"subclass"| Node
    ReturnNode["ReturnNode<br/>(return statement)"] -.->|"subclass"| Node
    TerminalNode["TerminalNode<br/>(graph exit)"] -.->|"subclass"| Node
    
    BaseNode -->|"successor"| Node
    ConditionalNode -->|"conditional_edge"| Node
    ConditionalNode -->|"fallthrough_edge"| Node
    SwitchNode -->|"cases: List[Node]"| Node
    ReturnNode -->|"(no successors)"| None
```

**Sources:** [m2c/flow_graph.py:620-900]()

Node subclasses define control flow:

**Table: Node Types**

| Node Type | Successors | Purpose |
|-----------|------------|---------|
| `BaseNode` | 1 (successor) | Unconditional flow-through |
| `ConditionalNode` | 2 (conditional, fallthrough) | Branch/if statement |
| `SwitchNode` | N (cases list) | Switch/jump table |
| `ReturnNode` | 0 | Function return |
| `TerminalNode` | 0 | Graph exit point |

**Sources:** [m2c/flow_graph.py:620-900]()

### Reference Types

**Diagram: Reference System**

```mermaid
graph TB
    Reference["Reference<br/>(abstract base)"]
    
    InstrRef["InstrRef"] -.->|"subclass"| Reference
    PrologueRef["PrologueRef"] -.->|"subclass"| Reference
    EpilogueRef["EpilogueRef"] -.->|"subclass"| Reference
    
    InstrRef -->|"instruction"| Instruction
    InstrRef -->|"block"| Block
    
    PrologueRef -->|"location"| Location
    EpilogueRef -->|"location"| Location
    
    PlannedVar["PlannedVar"] -->|"keyed by"| RefTuple["(Register, Reference)"]
    
    Usage[" "] -.->|"Function entry values"| PrologueRef
    Usage -.->|"Instruction outputs"| InstrRef
    Usage -.->|"Return values"| EpilogueRef
```

**Sources:** [m2c/flow_graph.py:45-98]()

`Reference` is an abstract base class representing points in the program where values are defined:

- **InstrRef** ([m2c/flow_graph.py:66-98]()): Points to an instruction's output
  - Allows other data structures to hold stable references as instructions are modified
  - Used as keys in `planned_vars` to track where variables are defined

- **PrologueRef** ([m2c/flow_graph.py:52-57]()): Represents values at function entry
  - Used for constants and function arguments

- **EpilogueRef** ([m2c/flow_graph.py:59-64]()): Represents function return values

**Sources:** [m2c/flow_graph.py:45-98]()

---

## Pattern Matching Data Structures

Pattern matching identifies common assembly/IR idioms and replaces them with simpler or more idiomatic forms.

### Assembly Pattern System

**Diagram: Assembly Pattern Matching Flow**

```mermaid
graph TB
    AsmPattern["AsmPattern<br/>(abstract base)"]
    SimpleAsmPattern["SimpleAsmPattern<br/>(declarative)"]
    CustomPattern["Custom AsmPattern<br/>(imperative)"]
    
    AsmPattern --> SimpleAsmPattern
    AsmPattern --> CustomPattern
    
    Pattern["Pattern<br/>List[Tuple[PatternPart, bool]]"] -->|"defines"| SimpleAsmPattern
    
    AsmMatcher["AsmMatcher"] -->|"input: List[BodyPart]"| Function
    AsmMatcher -->|"try_match()"| AsmMatch
    
    AsmMatch -->|"body: List[BodyPart]"| MatchedInstrs["Matched instructions"]
    AsmMatch -->|"regs: Dict[str, Register]"| SymRegs["Symbolic registers"]
    AsmMatch -->|"literals: Dict[str, int]"| SymLits["Symbolic literals"]
    AsmMatch -->|"labels: Dict[str, Label]"| SymLabels["Symbolic labels"]
    
    Replacement -->|"new_body"| NewInstrs["List[ReplacementPart]"]
    Replacement -->|"num_consumed"| ConsumedCount["int"]
```

**Sources:** [m2c/asm_pattern.py:68-86](), [m2c/asm_pattern.py:230-400]()

`AsmPattern` ([m2c/asm_pattern.py:68-70]()) is the base class for assembly pattern matching:
```python
class AsmPattern(abc.ABC):
    @abc.abstractmethod
    def match(self, matcher: AsmMatcher) -> Optional[Replacement]: ...
```

`SimpleAsmPattern` ([m2c/asm_pattern.py:73-86]()) uses a declarative pattern:
```python
class SimpleAsmPattern(AsmPattern):
    @property
    @abc.abstractmethod
    def pattern(self) -> Pattern: ...  # List of instruction templates
    
    @abc.abstractmethod
    def replace(self, m: AsmMatch) -> Optional[Replacement]: ...
```

Patterns use symbolic names that start with `$` for registers and uppercase for literals. Example pattern from [m2c/arch_mips.py:176-191]():
```python
pattern = make_pattern(
    "bgez $i, .A",
    "andi $o, $i, N",
    "beqz $o, .A",
    "nop",
    "addiu $o, $o, (-1 - N)",
    ".A:",
)
```

**Sources:** [m2c/asm_pattern.py:68-86](), [m2c/asm_pattern.py:230-400]()

### IR Pattern System

**Diagram: IR Pattern Matching**

```mermaid
graph TB
    IrPattern["IrPattern<br/>(abstract base)"]
    CompiledIrPattern["CompiledIrPattern"]
    
    IrPattern -->|"parts: List[str]"| Parts["Instruction strings"]
    IrPattern -->|"replacement: str"| Replacement["Single instruction"]
    IrPattern -->|"compile()"| CompiledIrPattern
    
    CompiledIrPattern -->|"flow_graph"| PatternFlowGraph["FlowGraph (pattern)"]
    CompiledIrPattern -->|"replacement_instr"| ReplacementInstr["Instruction"]
    
    PatternFlowGraph -->|"matched against"| ActualFlowGraph["FlowGraph (actual code)"]
    
    IrMatch -->|"symbolic_registers"| RegMap["Dict[str, Register]"]
    IrMatch -->|"input_sources"| Sources["Dict[Register, InstrRef]"]
```

**Sources:** [m2c/ir_pattern.py:42-100](), [m2c/ir_pattern.py:102-200]()

`IrPattern` ([m2c/ir_pattern.py:42-61]()) matches instruction sequences using control flow and register dependencies:
- `parts: List[str]` - Assembly instructions that make up the pattern
- `replacement: str` - Single instruction to replace matched pattern
- `check(m: IrMatch) -> bool` - Optional validation hook

IR patterns can match instructions that have been reordered by the compiler, as long as dependencies allow it. Example from [m2c/arch_ppc.py:350-360]():
```python
class FloatishToSintIrPattern(IrPattern):
    replacement = "fctiwz.fictive $i, $f"
    parts = [
        "fctiwz $t, $f",
        "stfd $t, (N-4)($r1)",
        "lwz $i, N($r1)",
    ]
```

**Sources:** [m2c/ir_pattern.py:42-100](), [m2c/ir_pattern.py:102-200]()

---

## Supporting Data Structures

### Function and Assembly File

**Diagram: Assembly File Structure**

```mermaid
graph TB
    AsmFile["AsmFile"]
    
    AsmFile -->|"functions"| Function
    AsmFile -->|"asm_data"| AsmData
    AsmFile -->|"reg_formatter"| RegFormatter
    
    Function -->|"name: str"| FnName
    Function -->|"body"| Body["List[Union[Instruction, Label]]"]
    
    AsmData -->|"values"| DataEntries["Dict[str, AsmDataEntry]"]
    AsmData -->|"mentioned_labels"| MentionedLabels["Set[str]"]
    
    AsmDataEntry -->|"data"| DataContent["List[Union[bytes, AsmSymbolicData]]"]
    AsmDataEntry -->|"is_readonly: bool"| ReadOnly
    AsmDataEntry -->|"is_bss: bool"| BSS
    AsmDataEntry -->|"is_text: bool"| Text
    
    RegFormatter -->|"used_names"| RegNames["Dict[Register, str]"]
```

**Sources:** [m2c/asm_file.py:56-84](), [m2c/asm_file.py:164-227]()

`Function` ([m2c/asm_file.py:56-84]()) represents a parsed function:
- `name: str` - Function name
- `body: List[Union[Instruction, Label]]` - Instructions and labels
- `reg_formatter: RegFormatter` - Tracks register name conventions

`AsmFile` ([m2c/asm_file.py:164-227]()) represents a complete assembly file:
- `functions: List[Function]` - All functions in the file
- `asm_data: AsmData` - Data section information

`AsmData` ([m2c/asm_file.py:137-162]()) tracks data sections:
- `values: Dict[str, AsmDataEntry]` - Data entries by symbol name
- Each `AsmDataEntry` ([m2c/asm_file.py:97-135]()) contains bytes or symbolic references

**Sources:** [m2c/asm_file.py:56-84](), [m2c/asm_file.py:164-227](), [m2c/asm_file.py:137-162]()

### Architecture Abstraction

**Diagram: Architecture Classes**

```mermaid
graph TB
    ArchAsmParsing["ArchAsmParsing<br/>(parsing interface)"]
    ArchAsm["ArchAsm<br/>(asm → instruction)"]
    ArchFlowGraph["ArchFlowGraph<br/>(+CFG building)"]
    Arch["Arch<br/>(+translation)"]
    
    ArchAsmParsing -.->|"extended by"| ArchAsm
    ArchAsm -.->|"extended by"| ArchFlowGraph
    ArchFlowGraph -.->|"extended by"| Arch
    
    Arch -->|"parse()"| Instruction
    Arch -->|"function_abi()"| Abi
    Arch -->|"function_return()"| ReturnRegs["Dict[Register, Expression]"]
    
    MipsArch["MipsArch"] -.->|"implements"| Arch
    ArmArch["ArmArch"] -.->|"implements"| Arch
    PpcArch["PpcArch"] -.->|"implements"| Arch
```

**Sources:** [m2c/translate.py:79-123](), [m2c/flow_graph.py:39-42]()

The architecture abstraction layers build on each other:

1. **ArchAsmParsing** ([m2c/asm_instruction.py:163-174]()): Basic parsing
   - `normalize_instruction()` - Canonicalize instruction format

2. **ArchAsm** ([m2c/instruction.py:151-200]()): Instruction creation
   - `parse()` - Convert `AsmInstruction` to `Instruction` with dependencies

3. **ArchFlowGraph** ([m2c/flow_graph.py:39-42]()): CFG construction
   - `asm_patterns: List[AsmPattern]` - Arch-specific assembly patterns
   - `simplify_ir()` - Apply IR simplification

4. **Arch** ([m2c/translate.py:79-123]()): Translation to IR
   - `function_abi()` - Determine calling convention
   - `function_return()` - Map return value to registers
   - `ir_patterns: List[IrPattern]` - Arch-specific IR patterns

Each architecture (MIPS, ARM, PowerPC) implements these interfaces with arch-specific logic.

**Sources:** [m2c/translate.py:79-123](), [m2c/flow_graph.py:39-42](), [m2c/instruction.py:151-200]()

---

## Data Structure Relationships

**Diagram: Inter-Structure Dependencies**

```mermaid
graph TB
    subgraph "Input Layer"
        AsmFile
        Function
        Label
    end
    
    subgraph "Instruction Layer"
        Instruction
        Block
        InstrRef
    end
    
    subgraph "CFG Layer"
        FlowGraph
        Node
        Reference
    end
    
    subgraph "Translation Layer"
        NodeState
        RegInfo
        StackInfo
    end
    
    subgraph "IR Layer"
        Expression
        Statement
    end
    
    subgraph "Type Layer"
        Type
        TypeData
        TypePool
    end
    
    Function --> Instruction
    Function --> Label
    
    Instruction --> Block
    Block --> InstrRef
    InstrRef --> Reference
    
    Block --> Node
    Node --> FlowGraph
    
    FlowGraph --> NodeState
    NodeState --> RegInfo
    NodeState --> StackInfo
    
    RegInfo --> Expression
    StackInfo --> Expression
    StackInfo --> Type
    
    Expression --> Statement
    Expression --> Type
    
    Type --> TypeData
    Type --> TypePool
```

**Sources:** All files referenced throughout this document.

This diagram shows how data structures flow through the decompilation pipeline:
1. Assembly files are parsed into functions and instructions
2. Instructions are organized into basic blocks and a control flow graph
3. Translation state tracks registers and stack during IR generation
4. Expressions are built using type information
5. Types are unified and refined throughout the process

---

# Page: Pattern Catalog

# Pattern Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [tests/end_to_end/asm-arith/test-flags.txt](tests/end_to_end/asm-arith/test-flags.txt)
- [tests/end_to_end/asm-arith/test-out.c](tests/end_to_end/asm-arith/test-out.c)
- [tests/end_to_end/asm-arith/test.s](tests/end_to_end/asm-arith/test.s)

</details>



This page catalogs all assembly patterns and IR patterns recognized by m2c across MIPS, ARM, and PowerPC architectures. These patterns identify optimized code sequences emitted by compilers and transform them into higher-level representations for decompilation.

For information about how pattern matching fits into the decompilation pipeline, see [Decompilation Pipeline](#3.1). For details on the control flow pattern matching system specifically, see [Control Flow Analysis](#3.4).

## Purpose and Overview

Compilers emit optimized instruction sequences that obscure the original source code intent. Pattern matching detects these sequences and replaces them with simplified representations. There are two types of patterns:

- **ASM Patterns**: Match consecutive sequences of assembly instructions, defined in architecture-specific files
- **IR Patterns**: Match instruction sequences using data flow analysis, allowing matches across reordered or interleaved instructions

## Pattern Matching Architecture

```mermaid
graph TB
    subgraph "Pattern Types"
        AsmPat["AsmPattern<br/>(asm_pattern.py)"]
        SimpleAsm["SimpleAsmPattern"]
        IrPat["IrPattern<br/>(ir_pattern.py)"]
    end
    
    subgraph "Architecture Files"
        MipsAsm["arch_mips.py<br/>MIPS Patterns"]
        ArmAsm["arch_arm.py<br/>ARM Patterns"]
        PpcAsm["arch_ppc.py<br/>PPC Patterns"]
    end
    
    subgraph "Matching Process"
        AsmMatcher["AsmMatcher<br/>Sequential matching"]
        FlowGraph["FlowGraph<br/>Data flow analysis"]
    end
    
    subgraph "Pattern Syntax"
        MakePat["make_pattern()<br/>Pattern DSL"]
        SymReg["Symbolic: $x, $y"]
        SymLit["Literals: N, M"]
        SymLbl["Labels: .A:"]
    end
    
    AsmPat --> SimpleAsm
    SimpleAsm --> MipsAsm
    SimpleAsm --> ArmAsm
    SimpleAsm --> PpcAsm
    IrPat --> PpcAsm
    
    MakePat --> SymReg
    MakePat --> SymLit
    MakePat --> SymLbl
    
    SimpleAsm --> AsmMatcher
    IrPat --> FlowGraph
    
    style AsmPat fill:#f9f9f9
    style IrPat fill:#f9f9f9
```

**Sources:** [m2c/asm_pattern.py:1-50](), [m2c/ir_pattern.py:1-100](), [m2c/arch_mips.py:1-50](), [m2c/arch_arm.py:1-50](), [m2c/arch_ppc.py:1-50]()

### Pattern Syntax Rules

Patterns use a domain-specific language with symbolic placeholders:

| Syntax | Meaning | Example |
|--------|---------|---------|
| `$x`, `$y` | Symbolic register (single letter) | Matches any register, same value within pattern |
| `$r0`, `$sp` | Literal register | Matches only that specific register |
| `N`, `M`, `HI`, `LO` | Symbolic literal | Matches any immediate value |
| `123`, `0x4330` | Literal value | Matches only that specific value |
| `.A:`, `.B:` | Symbolic label | Label definition or reference within pattern |
| `*` | Wildcard | Matches any single instruction |
| `?` suffix | Optional | Instruction is optional in the match |

**Sources:** [m2c/asm_pattern.py:37-49](), [m2c/asm_instruction.py:226-251]()

## MIPS Pattern Catalog

### Division and Modulo Patterns

MIPS lacks native division instructions, so compilers emit trap handlers and optimized sequences.

```mermaid
graph LR
    subgraph "Division Patterns"
        DivPattern["DivPattern<br/>div with overflow checks"]
        DivuPattern["DivuPattern<br/>divu with zero checks"]
        DivP2["DivP2Pattern1/2<br/>Division by power of 2"]
        Div2S["Div2S16/32Pattern<br/>Division by 2"]
    end
    
    subgraph "Modulo Patterns"
        ModP2_1["ModP2Pattern1<br/>andi-based modulo"]
        ModP2_2["ModP2Pattern2<br/>li+and-based modulo"]
    end
    
    DivPattern --> |"Removes"| Traps["break/trap instructions"]
    DivP2 --> |"Simplifies to"| DivFictive["div.fictive $o, $i, N"]
    ModP2_1 --> |"Simplifies to"| ModFictive["mod.fictive $o, $i, N"]
```

**Sources:** [m2c/arch_mips.py:175-304]()

#### DivPattern
Matches IDO/GCC division with overflow protection:
```
bnez $q, .A
*                    # nop or div
break
.A:
li $at, -1
bne $q, $at, .B
li $at, 0x80000000
bne $p, $at, .B
nop
break
.B:
```
Removes all trap handling, keeping only the core `div` instruction.

**Sources:** [m2c/arch_mips.py:175-192]()

#### ModP2Pattern1
Detects modulo by power-of-two using `andi`:
```
bgez $i, .A
andi $o, $i, N
beqz $o, .A
nop
addiu $o, $o, (-1 - N)
.A:
```
Replaces with `mod.fictive $o, $i, (N+1)`.

**Sources:** [m2c/arch_mips.py:206-224]()

#### DivP2Pattern1
Division by power-of-two (input ≠ output register):
```
bgez $i, .A
sra $o, $i, N
addiu $at, $i, ((1 << N) - 1)
sra $o, $at, N
.A:
```
Replaces with `div.fictive $o, $i, (2^N)`.

**Sources:** [m2c/arch_mips.py:253-270]()

### Floating Point Conversion Patterns

```mermaid
graph TB
    UtfPattern["UtfPattern<br/>unsigned to float"]
    FtuPattern["FtuPattern<br/>float to unsigned"]
    
    UtfPattern --> |"Detects"| UintCheck["bgez check + add.s"]
    FtuPattern --> |"Detects"| SubCvt["sub.fmt + cvt.w.fmt"]
    
    UtfPattern --> |"Replaces with"| CvtSU["cvt.s.u.fictive"]
    FtuPattern --> |"Replaces with"| CvtUS["cvt.u.s/d.fictive"]
```

**Sources:** [m2c/arch_mips.py:336-401]()

#### UtfPattern
Unsigned-to-float conversion (GCC pattern):
```
bgez $x, .A
cvt.s.w $o, $i
li $at, 0x4f800000
mtc1
nop
add.s
.A:
```
Replaces with `cvt.s.u.fictive $o, $i`.

**Sources:** [m2c/arch_mips.py:336-350]()

#### FtuPattern
Float-to-unsigned conversion (complex 32-instruction pattern):
```
cfc1 $o, $31
nop
andi
# ... (28 more instructions handling rounding and overflow)
```
Replaces with `cvt.u.s.fictive` or `cvt.u.d.fictive`.

**Sources:** [m2c/arch_mips.py:352-401]()

### Memory and Data Patterns

| Pattern | Purpose | Key Instructions |
|---------|---------|------------------|
| `Mips1DoubleLoadStorePattern` | Combine consecutive `lwc1`/`swc1` into `ldc1`/`sdc1` | `lwc1 $f0, N($sp)` + `lwc1 $f1, (N+4)($sp)` |
| `MemcpyPattern` | Struct copy optimization | Multiple `lw`/`sw` pairs |
| `GccSqrtPatternJal` | Square root soft-float | `sqrt.s` + `c.eq.s` + `bc1t` |

**Sources:** [m2c/arch_mips.py:403-446](), [m2c/arch_mips.py:803-905]()

## ARM Pattern Catalog

### Control Flow Patterns

ARM's conditional execution and barrel shifter create unique patterns.

```mermaid
graph TB
    subgraph "Branch Patterns"
        AddPcPc["AddPcPcPattern<br/>Switch jump tables"]
        ShortJump["ShortJumpTablePattern<br/>MWCC Thumb switches"]
        BlBranch["BlBranchPattern<br/>bl -> b conversion"]
        TailCall["TailCallPattern<br/>bx -> blx+bx"]
    end
    
    subgraph "Conditional Patterns"
        CondInstr["ConditionalInstrPattern<br/>Conditional execution"]
        PopRet["PopAndReturnPattern<br/>pop+add+bx -> bx lr"]
    end
    
    AddPcPc --> |"Creates"| TableJmp["tablejmp.fictive"]
    CondInstr --> |"Converts to"| IfElse["if/else branches"]
```

**Sources:** [m2c/arch_arm.py:448-946]()

#### AddPcPcPattern
Detects switch statements using PC-relative addressing:
```
add pc, pc, $reg, lsl 2
<fallback instruction>
b target1
b target2
...
```
Replaces with `tablejmp.fictive $reg, target1, target2, ...`.

**Sources:** [m2c/arch_arm.py:448-494]()

#### ConditionalInstrPattern
Converts conditionally-executed instructions into explicit branches:
```
addne $r0, $r1, $r2
subne $r3, $r4, $r5
```
Becomes:
```
beq .label
add $r0, $r1, $r2
sub $r3, $r4, $r5
.label:
```
Handles moving non-conditional instructions before/after the block to avoid dependency issues.

**Sources:** [m2c/arch_arm.py:560-674]()

### Address Mode Patterns

ARM's flexible addressing modes require normalization.

| Pattern | Transforms | Result |
|---------|------------|--------|
| `NegatedRegAddrModePattern` | `ldr $r, [base, -$reg]` | `rsb $temp, $reg, 0` + `ldr $r, [base, $temp]` |
| `ShiftedRegAddrModePattern` | `ldr $r, [base, $reg, lsl N]` | `mov $temp, $reg, lsl N` + `ldr $r, [base, $temp]` |
| `AddrModeWritebackPattern` | `ldr $r, [base, offset]!` | `add base, base, offset` + `ldr $r, [base]` |
| `RegRegAddrModePattern` | `ldr $r, [base, $reg]` | `add $temp, base, $reg` + `ldr $r, [$temp]` |

**Sources:** [m2c/arch_arm.py:676-793]()

### Barrel Shifter Pattern

```mermaid
graph LR
    Input["Instruction with<br/>barrel shifter"]
    
    ShiftedReg["ShiftedRegPattern"]
    
    Split["Split into 2 instructions"]
    
    Input --> ShiftedReg
    ShiftedReg --> Split
    
    Split --> Shift["mov/shift instruction"]
    Split --> UseShifted["Use shifted result"]
    
    Shift --> SetCarry["setcarry.fictive<br/>(if sets flags)"]
```

Handles instructions like `add $r0, $r1, $r2, lsl 4`:
1. Generates `lsl $temp, $r2, 4`
2. Generates `add $r0, $r1, $temp`
3. If flag-setting, adds `setcarry.fictive $temp`

**Sources:** [m2c/arch_arm.py:795-867]()

### Magic Function Pattern

ARM soft-float and helper functions are recognized and replaced:

```c
// Function calls in MAGIC_FUNCTIONS dict
_fadd, _fsub, _fmul, _fdiv          // f32 operations
_dadd, _dsub, _dmul, _ddiv          // f64 operations
__divsi3, __udivsi3                 // signed/unsigned division
__modsi3, __umodsi3                 // modulo
_call_via_r0, _call_via_r1, ...    // indirect calls
```

Replaced with fictive instructions like `add.s.fictive`, `div.fictive`, etc.

**Sources:** [m2c/arch_arm.py:213-265](), [m2c/arch_arm.py:948-972]()

## PowerPC Pattern Catalog

### Comparison Patterns

```mermaid
graph TB
    FcmpoCror["FcmpoCrorPattern<br/>fcmpo + cror"]
    Mfcr["MfcrPattern<br/>mfcr + rlwinm"]
    
    FcmpoCror --> |"cror 2, 0, 2"| LTE["fcmpo.lte.fictive"]
    FcmpoCror --> |"cror 2, 1, 2"| GTE["fcmpo.gte.fictive"]
    
    Mfcr --> |"rlwinm N=1"| CrLT["cr0_lt"]
    Mfcr --> |"rlwinm N=2"| CrGT["cr0_gt"]
    Mfcr --> |"rlwinm N=3"| CrEQ["cr0_eq"]
    Mfcr --> |"rlwinm N=4"| CrSO["cr0_so"]
```

**Sources:** [m2c/arch_ppc.py:98-145]()

#### FcmpoCrorPattern
Floating-point `<=` and `>=` use `cror` to combine condition bits:
```
fcmpo $cr0, $x, $y
cror 2, N, 2
```
Where `N=0` for `<=` (LT | EQ) and `N=1` for `>=` (GT | EQ).

**Sources:** [m2c/arch_ppc.py:98-122]()

#### MfcrPattern
Extracts comparison results as integers:
```
mfcr $x
rlwinm $x, $x, N, 31, 31
```
The `N` value determines which condition register bit is extracted.

**Sources:** [m2c/arch_ppc.py:124-145]()

### Control Flow Patterns

| Pattern | Matches | Replaces With |
|---------|---------|---------------|
| `TailCallPattern` | `b function` at end of function | `bl function` + `blr` |
| `BranchCtrPattern` | `bdz`/`bdnz` (branch decrement CTR) | `addi $ctr, $ctr, -1` + `bdz.fictive` |
| `BoolCastPattern` | `neg` + `addic` + `subfe` | `boolcast.fictive` |

**Sources:** [m2c/arch_ppc.py:147-244]()

### Register Save/Restore Pattern

```mermaid
graph LR
    BL["bl _savegpr_28"]
    
    Expand["SaveRestoreRegsFnPattern"]
    
    Multi["Multiple stw/lwz"]
    
    BL --> Expand
    Expand --> Multi
    
    Multi --> S1["stw $r28, -16($r1)"]
    Multi --> S2["stw $r29, -12($r1)"]
    Multi --> S3["stw $r30, -8($r1)"]
    Multi --> S4["stw $r31, -4($r1)"]
```

MWCC uses built-in `_savegpr_N` and `_restgpr_N` functions. This pattern expands them into explicit register saves/restores.

**Sources:** [m2c/arch_ppc.py:173-225]()

### Struct Copy Pattern

Detects consecutive load/store pairs for struct copying:
```
lwz $a, I($s)
lwz $b, (I+4)($s)
stw $a, I($d)
stw $b, (I+4)($d)
# ... (continues in 8-byte chunks)
```
Can also handle unaligned structs with final 1, 2, or 4 byte copies. Replaces with `structcopy.fictive $d, $s, size`.

**Sources:** [m2c/arch_ppc.py:273-348]()

## PowerPC IR Patterns

IR patterns use data flow analysis to match across reordered instructions.

### Type Conversion IR Patterns

```mermaid
graph TB
    subgraph "Float to Int"
        FloatInt["FloatishToSintIrPattern"]
        FloatUint["FloatishToUintPattern"]
    end
    
    subgraph "Int to Float"
        SintDbl["SintToDoubleIrPattern"]
        UintDbl["UintToDoubleIrPattern"]
        SintFlt["SintToFloatIrPattern"]
        UintFlt["UintToFloatIrPattern"]
    end
    
    FloatInt --> |"Uses"| Stack["Stack spill/fill"]
    FloatUint --> |"Calls"| CvtFn["__cvt_fp2unsigned"]
    
    SintDbl --> |"Uses"| Magic["0x4330 magic constant"]
    UintDbl --> |"Uses"| Magic
```

**Sources:** [m2c/arch_ppc.py:350-419]()

#### FloatishToSintIrPattern
Converts float/double to signed int with stack operations:
```
fctiwz $t, $f
stfd $t, (N-4)($r1)
lwz $i, N($r1)
```
Replaced by single fictive: `fctiwz.fictive $i, $f`.

**Sources:** [m2c/arch_ppc.py:350-360]()

#### SintToDoubleIrPattern
Signed int to double conversion using magic constant:
```
lis $a, 0x4330
stw $a, N($r1)
xoris $b, $i, 0x8000
stw $b, (N+4)($r1)
lfd $d, N($r1)
lfd $c, K($k)         # K($k) = magic constant in rodata
fsub $f, $d, $c
```
The magic constant `0x4330000080000000` (double: 2^52 + 2^31) enables the conversion. Pattern validates that `$k` is `r2` or `r13` (small data registers).

**Sources:** [m2c/arch_ppc.py:368-382]()

#### UintToDoubleIrPattern
Similar to signed, but without the `xoris` step:
```
lis $a, 0x4330
stw $a, N($r1)
stw $i, (N+4)($r1)     # Direct store, no xoris
lfd $d, N($r1)
lfd $c, K($k)
fsub $f, $d, $c
```
Uses magic constant `0x4330000000000000` (double: 2^52).

**Sources:** [m2c/arch_ppc.py:384-394]()

## Pattern Matching Flow

```mermaid
graph TD
    Input["Assembly Input"]
    
    Normalize["Normalize Instructions<br/>arch.normalize_instruction()"]
    
    Build["Build Flow Graph<br/>flow_graph.py"]
    
    AsmPass["ASM Pattern Pass<br/>simplify_patterns()"]
    
    IrPass["IR Pattern Pass<br/>simplify_ir_patterns()"]
    
    Output["Simplified Assembly"]
    
    Input --> Normalize
    Normalize --> Build
    Build --> AsmPass
    AsmPass --> IrPass
    IrPass --> Output
    
    AsmPass --> |"Sequential matching"| AsmMatcher["AsmMatcher"]
    IrPass --> |"Data flow matching"| IrMatcher["IrPattern.compile()"]
    
    AsmMatcher --> |"Uses"| PatternList["arch.asm_patterns[]"]
    IrMatcher --> |"Uses"| IrList["arch.ir_patterns[]"]
```

**Sources:** [m2c/asm_pattern.py:228-281](), [m2c/ir_pattern.py:183-441](), [m2c/flow_graph.py:542-577]()

### ASM Pattern Matching Process

1. `AsmMatcher` iterates through each instruction sequentially
2. For each pattern in `arch.asm_patterns`:
   - Call `pattern.match(matcher)` 
   - If match succeeds, replace matched instructions with `Replacement.new_body`
   - Handle optional instructions marked with `?`
   - Track symbolic registers, literals, and labels
3. Repeat until no more patterns match (fixed point)

**Sources:** [m2c/asm_pattern.py:228-281]()

### IR Pattern Matching Process

1. Compile pattern into a small flow graph with dependencies
2. For each node in the main flow graph:
   - Find candidate instruction matching pattern's last instruction
   - Walk backwards through dependencies using `RefSet` analysis
   - Verify all pattern parts match with correct dependencies
   - Check symbolic register/literal consistency
3. If match succeeds:
   - Replace matched instructions with single instruction
   - Mark original instructions as part of pattern (for visualization)
   - Rebuild flow graph

**Sources:** [m2c/ir_pattern.py:183-441]()

## Pattern Development Examples

### Defining a Simple ASM Pattern

```python
class MyPattern(SimpleAsmPattern):
    pattern = make_pattern(
        "add $o, $a, $b",     # Symbolic registers
        "sub $o, $o, N",      # Symbolic literal N
    )
    
    def replace(self, m: AsmMatch) -> Optional[Replacement]:
        # Access matched values
        reg_o = m.regs["o"]
        reg_a = m.regs["a"] 
        reg_b = m.regs["b"]
        lit_n = m.literals["N"]
        
        # Return replacement
        return Replacement(
            [AsmInstruction("myop.fictive", [reg_o, reg_a, reg_b, AsmLiteral(lit_n)])],
            len(m.body)  # Number of instructions consumed
        )
```

**Sources:** [m2c/asm_pattern.py:73-86]()

### Defining an IR Pattern

```python
class MyIrPattern(IrPattern):
    replacement = "result.fictive $o, $a, $b"
    parts = [
        "add $t, $a, $b",
        "mul $o, $t, 2",
    ]
    
    def check(self, m: IrMatch) -> bool:
        # Optional validation
        return m.map_reg(Register("t")) != m.map_reg(Register("o"))
```

The IR pattern matcher automatically handles:
- Instructions appearing in any order
- Instructions interleaved with unrelated code
- Finding correct data dependencies through flow graph

**Sources:** [m2c/ir_pattern.py:42-62]()

## Pattern Statistics by Architecture

| Architecture | ASM Patterns | IR Patterns | Total |
|--------------|--------------|-------------|-------|
| MIPS | 20+ | 0 | 20+ |
| ARM | 15+ | 0 | 15+ |
| PowerPC | 8+ | 4 | 12+ |

**Key observations:**
- MIPS has the most patterns due to lack of native division and complex floating-point conversion
- ARM patterns focus on addressing mode normalization and conditional execution
- PowerPC is the only architecture using IR patterns, primarily for floating-point conversions
- All architectures have patterns for tail call optimization and struct copying

**Sources:** [m2c/arch_mips.py](), [m2c/arch_arm.py](), [m2c/arch_ppc.py]()