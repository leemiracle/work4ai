<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 7 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [rules/no-borrowed-mop-storage.yml](rules/no-borrowed-mop-storage.yml)
- [rules/no-concrete-isinstance.yml](rules/no-concrete-isinstance.yml)
- [sgconfig.yml](sgconfig.yml)
- [tests/README.md](tests/README.md)
- [tests/system/conftest.py](tests/system/conftest.py)
- [tests/system/e2e/test_dump_function_pseudocode.py](tests/system/e2e/test_dump_function_pseudocode.py)

</details>



**Purpose**: This page documents the development infrastructure for contributors working on D810 itself. It covers the sample binary build system, the integrated test framework, hot-reloading capabilities, and code quality standards.

For information about creating custom optimization rules, see [Extensibility](#6). For details on the plugin's architecture, see [Core Architecture](#3).

---

## Overview

D810 provides a comprehensive development environment with five key components:

1. **Sample Build System** - Cross-platform Makefile for generating obfuscated test binaries.
2. **Test Framework** - Multi-tier testing system (Unit, Runtime, E2E) with an IDA-integrated GUI.
3. **Hot-Reload System** - Dependency-aware module reloading without restarting IDA.
4. **Debugging Infrastructure** - Logging framework with maturity tracking and ad-hoc pseudocode dump utilities.
5. **Static Analysis** - Semgrep and import-linter rules to enforce codebase invariants.

These tools enable rapid iteration when developing and testing optimization rules.

---

## Sample Build System

The sample build system uses a cross-compilation Makefile to generate test binaries containing various obfuscation patterns. These binaries serve as input for system tests and rule validation.

### Build Configuration

```mermaid
graph TB
    subgraph "Build Inputs"
        MAKEFILE["samples/Makefile"]
        CSRC["samples/src/c/*.c"]
        HEADERS["samples/include/*.h"]
    end
    
    subgraph "Build Configuration"
        TARGET_OS["TARGET_OS<br/>(windows/darwin/linux/native)"]
        BUILD_ARCH["BUILD_ARCH<br/>(x86_64/x86/arm64)"]
        BINARY_NAME["BINARY_NAME<br/>(default: libobfuscated)"]
    end
    
    subgraph "Compiler Flags"
        CFLAGS["-O0 -g<br/>-fno-inline<br/>-fno-builtin<br/>-fno-vectorize"]
        LDFLAGS["-shared<br/>Platform-specific"]
    end
    
    subgraph "Output"
        OUTPUT["bins/&lt;name&gt;_&lt;hostos&gt;_&lt;arch&gt;.&lt;ext&gt;"]
    end
    
    MAKEFILE -->|reads| TARGET_OS
    MAKEFILE -->|reads| BUILD_ARCH
    MAKEFILE -->|reads| BINARY_NAME
    
    TARGET_OS -->|determines| LDFLAGS
    BUILD_ARCH -->|sets| CFLAGS
    
    CSRC -->|compiled with| CFLAGS
    HEADERS -->|included in| CSRC
    
    CFLAGS -->|produces| OUTPUT
    LDFLAGS -->|links| OUTPUT
```

**Sources**: [samples/Makefile:1-170]()

### Key Makefile Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TARGET_OS` | `windows` | Target platform: `windows`, `darwin`, `linux`, or `native` |
| `BUILD_ARCH` | `x86_64` | Target architecture: `x86_64`, `x86`, `arm64` |
| `BINARY_NAME` | `libobfuscated` | Base name for output binary |
| `CFLAGS` | `-O0 -g -fno-inline ...` | Compiler flags (unoptimized, no inlining) |

The build system normalizes architecture names and selects appropriate compiler flags. For example, `BUILD_ARCH=x86_64` becomes `-m64` on Linux/GCC or `-arch x86_64` on macOS.

For details, see [Sample Build System](#7.1).

**Sources**: [samples/Makefile:1-100]()

---

## Test Framework

The test framework is categorized into three distinct tiers to balance speed and coverage.

### Test Classification

| Tier | Environment | Scope | Goal |
|------|-------------|-------|------|
| **Unit** | Pure Python | Helpers, AST logic, transforms | "Is our internal logic correct?" |
| **Runtime** | IDA Pro | API usage, stability, invariants | "Is our IDA/Hex-Rays interaction stable?" |
| **E2E** | IDA + Decompiler | Full pipeline, real binaries | "Is the deobfuscation result correct?" |

**Sources**: [tests/README.md:1-44]()

### IDA Integration and UI

The framework provides an IDA-integrated GUI (`TestRunnerForm`) for discovering and executing tests. It supports partial execution (e.g., `setUp()` only) to assist in debugging.

```mermaid
graph TB
    subgraph "Test Execution"
        RUNNER["PyUnitRunner"]
        RESULT["PyUnitTestResult"]
        COMPARATOR["CodeComparator"]
        
        RUNNER -->|executes| RESULT
        RESULT -->|uses| COMPARATOR
    end
    
    subgraph "Comparison Logic"
        COMPARATOR -->|libclang| AST_COMP["AST-based Equivalence"]
        AST_COMP -->|ignores| TYPEDEFS["IDA Typedefs (_DWORD, etc)"]
        AST_COMP -->|ignores| FORMAT["Spacing/Comments"]
    end
    
    subgraph "UI Integration"
        TREE_VIEW["UnitTestTreeView"]
        LOG_BROWSER["LogBrowser"]
        
        RESULT -->|updates| TREE_VIEW
        RESULT -->|streams to| LOG_BROWSER
    end
```

**Key Features**:
- **AST Comparison**: Uses `libclang` to compare C snippets, ignoring trivial differences like `int` vs `_DWORD` or spacing [tests/system/conftest.py:153-186]().
- **MopSnapshot Guard**: Ensures memory safety when handling `mop_t` objects across different backends [tests/README.md:172-186]().
- **Operator Complexity**: Asserts that deobfuscation actually simplifies the code structure rather than just maintaining semantic equivalence [tests/README.md:187-198]().

For details, see [Test Framework](#7.2).

**Sources**: [tests/README.md:1-200](), [tests/system/conftest.py:1-200](), [src/d810/ui/testbed.py:1-1366]()

---

## Hot Reloading

D810 implements a sophisticated hot-reload system that reloads plugin code without restarting IDA. The system uses static dependency analysis to determine the correct reload order via a `DependencyGraph`.

### Dependency Graph Workflow

1. **Scan**: The `_Scanner` parses module ASTs to extract imports, ignoring those inside `TYPE_CHECKING` guards [D810.py:60-77]().
2. **Order**: Uses Kosaraju's algorithm to compute a topological sort of modules [D810.py:309-385]().
3. **Execute**: Reloads modules in order, skipping the registry to preserve rule registrations [D810.py:808-824]().

For details, see [Hot Reloading](#7.3).

**Sources**: [src/D810.py:45-493]()

---

## Debugging Tips

### Ad-hoc Pseudocode Dumps
For rapid iteration on a specific function, developers can use the `test_dump_function_pseudocode.py` harness. This utility decompiles a target function before and after D810 optimization and prints the diff along with fired rules [tests/system/e2e/test_dump_function_pseudocode.py:77-134]().

```bash
pytest -s tests/system/e2e/test_dump_function_pseudocode.py --dump-function-pseudocode my_obfuscated_func
```

### Research Mode
The `--unskip-research` flag allows developers to run tests that are normally skipped due to known instabilities or minor golden-output drifts [tests/README.md:86-118]().

For details, see [Debugging Tips](#7.4).

**Sources**: [tests/system/e2e/test_dump_function_pseudocode.py:1-134](), [tests/README.md:86-118]()

---

## Code Quality and Static Analysis

D810 uses static analysis to prevent common architectural pitfalls, especially regarding hot-reloading and memory safety.

### Semgrep Rules
Custom rules are located in `rules/` and enforced via `sgconfig.yml` [sgconfig.yml:1-11]().

| Rule ID | Purpose |
|---------|---------|
| `no-borrowed-mop-storage` | Prevents storing raw `mop_t` references; requires `MopSnapshot` to avoid use-after-free [rules/no-borrowed-mop-storage.yml:1-31](). |
| `no-concrete-isinstance` | Warns against `isinstance()` on concrete classes, which breaks after hot-reloads. Recommends `@runtime_checkable` Protocols [rules/no-concrete-isinstance.yml:1-26](). |

For details, see [Code Quality and Static Analysis](#7.5).

**Sources**: [rules/no-borrowed-mop-storage.yml:1-90](), [rules/no-concrete-isinstance.yml:1-36](), [sgconfig.yml:1-11]()

---

