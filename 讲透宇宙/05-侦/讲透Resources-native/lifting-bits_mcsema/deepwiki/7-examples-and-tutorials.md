<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 7 Examples and Tutorials · fetched 2026-11-16 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Maze/.gitignore](examples/Maze/.gitignore)
- [examples/Maze/README.md](examples/Maze/README.md)
- [examples/Maze/bin/maze.aarch64](examples/Maze/bin/maze.aarch64)
- [examples/Maze/bin/maze.amd64](examples/Maze/bin/maze.amd64)
- [examples/Maze/bin/maze.x86](examples/Maze/bin/maze.x86)
- [examples/Maze/cfg/maze.aarch64.cfg](examples/Maze/cfg/maze.aarch64.cfg)
- [examples/Maze/cfg/maze.amd64.cfg](examples/Maze/cfg/maze.amd64.cfg)
- [examples/Maze/cfg/maze.x86.cfg](examples/Maze/cfg/maze.x86.cfg)
- [examples/Maze/scripts/00-ret-void.patch](examples/Maze/scripts/00-ret-void.patch)
- [examples/Maze/scripts/01-skip-Z3_get_error_msg-check.patch](examples/Maze/scripts/01-skip-Z3_get_error_msg-check.patch)
- [examples/Maze/scripts/disass.sh](examples/Maze/scripts/disass.sh)
- [examples/Maze/scripts/lift.sh](examples/Maze/scripts/lift.sh)
- [scripts/lift_directory.py](scripts/lift_directory.py)
- [scripts/lift_program.py](scripts/lift_program.py)
- [tools/mcsema_disass/__main__.py](tools/mcsema_disass/__main__.py)

</details>



This document provides practical examples and step-by-step tutorials for using McSema to lift binaries and integrate with analysis tools. The primary focus is on the comprehensive Maze example that demonstrates KLEE symbolic execution integration, along with automation scripts for production workflows.

For information about the core lifting process and tool usage, see [Tools and Components](#4). For debugging techniques during example execution, see [Debugging and Troubleshooting](#8).

## Overview

The examples demonstrate three key McSema capabilities:

- **End-to-end binary lifting workflows** using the Maze tutorial
- **Cross-architecture support** with x86, amd64, and AArch64 binaries  
- **Integration with analysis tools** like KLEE symbolic execution engine
- **Automation scripts** for production lifting workflows

## The Maze Tutorial

The Maze example in [examples/Maze/](examples/Maze/) provides a complete tutorial demonstrating McSema's integration with KLEE symbolic execution. The tutorial shows how KLEE can automatically solve a maze puzzle by analyzing lifted bitcode from native binaries compiled for different architectures.

### Tutorial Workflow

```mermaid
flowchart TD
    A["maze.c Source"] --> B["Cross-compilation"]
    B --> C["maze.x86 Binary"]
    B --> D["maze.amd64 Binary"] 
    B --> E["maze.aarch64 Binary"]
    
    C --> F["mcsema-disass"]
    D --> F
    E --> F
    
    F --> G["maze.*.cfg Files"]
    G --> H["mcsema-lift-X.Y"]
    H --> I["maze.*.bc Bitcode"]
    
    I --> J["KLEE Symbolic Execution"]
    J --> K["Solution Discovery"]
    K --> L["ssssddddwwaawwddddssssddwwww"]
```

Sources: [examples/Maze/README.md:1-203](), [examples/Maze/scripts/lift.sh:73-100](), [examples/Maze/scripts/disass.sh:69-96]()

### Maze Program Structure

The maze program presents a navigation challenge where users input directional commands (`w`, `s`, `a`, `d`) to guide a player character (`X`) through a maze to reach the goal (`#`). The winning solution is `ssssddddwwaawwddddssssddwwww`.

| File | Purpose | Architecture |
|------|---------|-------------|
| `bin/maze.x86` | 32-bit x86 binary | x86 |
| `bin/maze.amd64` | 64-bit x86-64 binary | amd64 |
| `bin/maze.aarch64` | 64-bit ARM binary | aarch64 |
| `cfg/maze.*.cfg` | Control flow graphs | All |
| `bc/maze.*.bc` | LLVM bitcode files | All |

Sources: [examples/Maze/README.md:13-66](), [examples/Maze/bin/maze.x86:1](), [examples/Maze/bin/maze.amd64:1](), [examples/Maze/bin/maze.aarch64:1]()

### Step-by-Step Tutorial Execution

#### Step 1: Binary Disassembly

The disassembly script automates CFG extraction from binaries:

```mermaid
flowchart LR
    A["disass.sh"] --> B["mcsema-disass"]
    B --> C["IDA Pro / Binary Ninja"]
    C --> D["CFG Files"]
    
    E["Architecture Detection"] --> B
    F["PIE Mode Detection"] --> B
    G["Entry Point: main"] --> B
```

The `disass.sh` script ([examples/Maze/scripts/disass.sh:69-96]()) handles:
- Architecture detection for x86, amd64, and aarch64
- PIE (Position Independent Executable) mode detection
- Disassembler path configuration for IDA Pro

Sources: [examples/Maze/scripts/disass.sh:69-96](), [examples/Maze/README.md:97-110]()

#### Step 2: Bitcode Lifting

The lifting script converts CFG files to LLVM bitcode:

```mermaid
flowchart LR
    A["lift.sh"] --> B["mcsema-lift-10.0"]
    B --> C["LLVM Bitcode"]
    
    D["CFG Input"] --> B
    E["--explicit_args"] --> B
    F["--arch ARCH"] --> B
    G["--os linux"] --> B
```

The `lift.sh` script ([examples/Maze/scripts/lift.sh:73-92]()) processes each CFG file with `mcsema-lift-10.0`, generating bitcode files in the `bc/` directory.

Sources: [examples/Maze/scripts/lift.sh:73-92](), [examples/Maze/README.md:112-119]()

#### Step 3: KLEE Symbolic Execution

KLEE analyzes the lifted bitcode to find input sequences that solve the maze:

```bash
klee --simplify-sym-indices \
     --solver-backend=z3 \
     --external-calls=all \
     --posix-runtime \
     ./bc/maze.amd64.bc --sym-stdin 28
```

The execution generates test cases including the solution: `ssssddddwwaawwddddssssddwwww`.

Sources: [examples/Maze/README.md:121-203]()

## Automation Scripts

McSema provides automation scripts for production workflows that handle multiple binaries and complex lifting scenarios.

### lift_program.py - Complete Binary Lifting

The `lift_program.py` script ([scripts/lift_program.py:1-314]()) provides end-to-end automation for lifting single binaries:

```mermaid
flowchart TD
    A["Binary Input"] --> B["binary_info()"]
    B --> C["Architecture Detection"]
    B --> D["PIE Detection"] 
    B --> E["Address Size Detection"]
    
    C --> F["Workspace Setup"]
    D --> F
    E --> F
    
    F --> G["Binary Copy to obj/"]
    F --> H["Library Discovery"]
    H --> I["Library Copy & Symlinks"]
    
    G --> J["mcsema-disass"]
    I --> J
    J --> K["mcsema-lift-X.Y"]
    K --> L["remill-clang Compilation"]
    L --> M["Executable Scripts"]
```

#### Key Functions

| Function | Purpose | Lines |
|----------|---------|-------|
| `binary_info()` | Detect architecture, PIE mode, address size | [30-45]() |
| `binary_libraries()` | Extract shared library dependencies | [47-64]() |
| `make_executable()` | Set executable permissions | [66-68]() |
| `hash_file()` | Generate MD5 hash for file naming | [70-75]() |

Sources: [scripts/lift_program.py:30-314]()

### lift_directory.py - Batch Processing

The `lift_directory.py` script ([scripts/lift_directory.py:1-144]()) handles batch lifting of multiple ELF binaries:

```mermaid
flowchart TD
    A["Binary Directory"] --> B["ELF Detection"]
    B --> C["Executable Filter"]
    C --> D["Multiprocessing Pool"]
    
    D --> E["Worker 1: lift_binary()"]
    D --> F["Worker 2: lift_binary()"] 
    D --> G["Worker N: lift_binary()"]
    
    E --> H["Results Collection"]
    F --> H
    G --> H
    
    H --> I["Error Reporting"]
```

The script uses `multiprocessing.Pool` for parallel execution and includes error handling for failed lifts.

Sources: [scripts/lift_directory.py:23-144]()

### mcsema-disass Integration

The `mcsema-disass` tool ([tools/mcsema_disass/__main__.py:1-199]()) provides the frontend for binary disassembly:

```mermaid
flowchart TD
    A["__main__.py"] --> B["Argument Parsing"]
    B --> C["Disassembler Detection"]
    
    C --> D["IDA Pro Backend"]
    C --> E["Binary Ninja Backend"] 
    C --> F["DynInst Backend"]
    
    D --> G["ida7.disass.execute()"]
    E --> H["Binary Ninja API"]
    F --> I["mcsema-dyninst-disass"]
    
    G --> J["CFG Output Validation"]
    H --> J
    I --> J
```

#### Supported Disassemblers

| Backend | Detection | Configuration |
|---------|-----------|---------------|
| IDA Pro | `'ida' in args.disassembler` | Path to `idat64`/`idal` |
| Binary Ninja | `'binja' in path` or import detection | API installation |
| DynInst | `'dyninst' in args.disassembler` | Binary in PATH |

Sources: [tools/mcsema_disass/__main__.py:159-190]()

## Cross-Architecture Examples

The Maze tutorial demonstrates McSema's cross-architecture capabilities with identical functionality across different instruction sets:

### Architecture-Specific Files

```mermaid
flowchart TD
    A["Source: Maze.c"] --> B["Cross Compilation"]
    
    B --> C["x86 (32-bit)"]
    B --> D["amd64 (64-bit)"] 
    B --> E["aarch64 (ARM64)"]
    
    C --> F["maze.x86.cfg"]
    D --> G["maze.amd64.cfg"]
    E --> H["maze.aarch64.cfg"]
    
    F --> I["maze.x86.bc"]
    G --> J["maze.amd64.bc"] 
    H --> K["maze.aarch64.bc"]
    
    I --> L["KLEE Analysis"]
    J --> L
    K --> L
    
    L --> M["Identical Solutions"]
```

Each architecture produces functionally equivalent bitcode that generates the same solution when analyzed by KLEE, demonstrating McSema's consistent lifting behavior across platforms.

Sources: [examples/Maze/cfg/maze.x86.cfg:1](), [examples/Maze/cfg/maze.amd64.cfg:1](), [examples/Maze/cfg/maze.aarch64.cfg:1]()

## Integration Patterns

### KLEE Integration Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant MS as mcsema-disass
    participant ML as mcsema-lift
    participant K as KLEE
    participant KT as ktest-tool
    
    U->>MS: Binary + IDA/Binja path
    MS->>MS: Extract CFG
    MS->>U: CFG file
    
    U->>ML: CFG + architecture
    ML->>ML: Generate bitcode  
    ML->>U: LLVM bitcode
    
    U->>K: Bitcode + symbolic input
    K->>K: Symbolic execution
    K->>U: Test cases (.ktest)
    
    U->>KT: Test case files
    KT->>U: Solution extraction
```

### Workspace Organization

The automation scripts create structured workspaces for organizing lifting artifacts:

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `bin/` | Executable scripts | Running original/lifted binaries |
| `lib/` | Symbolic links to libraries | Runtime dependencies |
| `obj/` | Binary copies with hash names | Source binaries and libraries |
| `lifted_obj/` | Lifted executable binaries | Recompiled lifted code |
| `cfg/` | Control flow graph files | Disassembly output |
| `bc/` | LLVM bitcode files | Lifting output |
| `log/` | Log files | Debugging information |

Sources: [scripts/lift_program.py:134-160]()

---

