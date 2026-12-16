<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 9 Examples and Patterns · fetched 2026-11-16 -->

# Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/bins/fake_jumps.dll](samples/bins/fake_jumps.dll)
- [samples/bins/fake_jumps.pdb](samples/bins/fake_jumps.pdb)
- [samples/bins/libobfuscated.dll](samples/bins/libobfuscated.dll)
- [samples/bins/libobfuscated.pdb](samples/bins/libobfuscated.pdb)
- [samples/scripts/build_windows.bat](samples/scripts/build_windows.bat)
- [samples/scripts/build_windows.ps1](samples/scripts/build_windows.ps1)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)

</details>



This page provides a collection of practical examples demonstrating common obfuscation patterns encountered in reverse engineering and the corresponding D810-ng deobfuscation approaches. Each example includes the obfuscated pattern, the expected simplified result, and references to the specific optimization rules that handle the transformation.

For information about creating custom optimization rules, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3). For details on the underlying analysis techniques, see [Advanced Analysis Techniques](#5).

## Overview

D810-ng's effectiveness is demonstrated through concrete test cases derived from both real-world obfuscation and the project's internal sample generation system. The codebase includes comprehensive system tests that validate these patterns against golden outputs.

**Sources:** [tests/system/cases/libobfuscated_comprehensive.py:1-15]()

---

## Sample Generation System

D810-ng includes infrastructure for building test binaries containing various obfuscation patterns. This system ensures that deobfuscation rules are tested against authentic, compiled code.

```mermaid
graph TB
    subgraph "Sample Source Code"
        C_SRC["C Source Files<br/>samples/src/c/*.c"]
        HEADERS["Header Files<br/>samples/include/*.h"]
    end
    
    subgraph "Build System"
        MAKEFILE["Makefile<br/>samples/Makefile"]
        PS_BUILD["build_windows.ps1"]
        BAT_BUILD["build_windows.bat"]
    end
    
    subgraph "Output Binaries"
        WINDOWS["libobfuscated.dll<br/>fake_jumps.dll"]
        LINUX["Linux SO<br/>(Docker-based)"]
    end
    
    subgraph "IDA Analysis Space"
        IDA_ENTITY["ida_hexrays.decompile_func"]
        D810_ENTITY["D810Manager.optimize_func"]
        TEST_CASE["DeobfuscationCase"]
    end
    
    C_SRC --> MAKEFILE
    HEADERS --> MAKEFILE
    PS_BUILD --> MAKEFILE
    BAT_BUILD --> MAKEFILE
    
    MAKEFILE --> WINDOWS
    MAKEFILE --> LINUX
    
    WINDOWS --> IDA_ENTITY
    LINUX --> IDA_ENTITY
    
    IDA_ENTITY --> D810_ENTITY
    D810_ENTITY --> TEST_CASE
```

**Key Build System Features:**
- **Authoritative Windows Workflow**: Uses `build_windows.ps1` or `build_windows.bat` to initialize the Visual Studio environment and invoke `make`. [samples/scripts/build_windows.ps1:46-61](), [samples/scripts/build_windows.bat:10-19]()
- **Docker-based Cross-Compilation**: Setting `TARGET_OS=linux` on non-Linux hosts uses Docker to produce authentic ELF binaries for `x86_64` and `arm64`. [samples/README.md:33-42]()
- **Unoptimized & Specialized Flags**: The build system targets specific patterns like `fake_jumps.dll` to test control flow recovery. [samples/bins/fake_jumps.dll:1-3]()

**Sources:** [samples/README.md:44-55](), [samples/scripts/build_windows.ps1:97-130](), [samples/scripts/build_windows.bat:45-80]()

---

## Pattern Categories

D810-ng handles obfuscation patterns across multiple levels of abstraction. Detailed examples for each are found in the child pages.

| Category | Description | Detail Link |
|----------|-------------|-------------|
| **Constant Simplification** | Arithmetic expressions and MBA reduction | [Constant Simplification Examples](#9.1) |
| **Boolean Logic** | XOR pattern recognition and identity elimination | [XOR and Boolean Simplification](#9.2) |
| **Control Flow Recovery** | Flattened flow unflattening and O-LLVM patterns | [Control Flow Recovery](#9.3) |

---

## Constant Simplification Examples

Constant obfuscation hides literal values by replacing them with complex arithmetic expressions. D810-ng uses the `ArithmeticChain` and `ChainOptimizer` to reduce these.

### Pattern: Chained Addition
**Obfuscated Form:**
```c
// Example from test_chained_add
return (unsigned int)(a1[1] + 0x12 + a1[1] + 0x21);
```
**Simplified Form:**
```c
return (unsigned int)(2 * a1[1] + 0x33);
```

**Required Rules:** `ArithmeticChain`. [tests/system/cases/libobfuscated_comprehensive.py:111-111]()

For more examples, see [Constant Simplification Examples](#9.1).

---

## XOR and Boolean Simplification

Boolean obfuscation uses identities to hide simple logic. D810-ng identifies these through pattern matching and Z3 symbolic analysis.

### Pattern: Opaque Predicates
**Obfuscated Form:**
Complex comparisons that always resolve to a constant value, often used to guard junk code or state transitions.

**Simplified Form:**
Direct constant assignments (e.g., `a1[1] = 1; a1[2] = 0;`). [tests/system/cases/libobfuscated_comprehensive.py:133-134]()

For more examples, see [XOR and Boolean Simplification](#9.2).

---

## Control Flow Recovery

Control flow obfuscation flattens program structure into a dispatcher-based state machine. D810-ng detects these dispatchers and reconstructs the natural CFG.

### Pattern: Dispatcher-Based Flattening (O-LLVM)
Flattened code often uses a state variable (e.g., `i` or `v2`) and a loop to control execution flow between blocks that were originally sequential.

```mermaid
graph TB
    subgraph "Code Entity Space: Dispatcher Pattern"
        FLAT_FUNC["unwrap_loops()"]
        STATE_VAR["state_variable: i"]
        DISPATCHER["Dispatcher Loop"]
        CASE_BLOCKS["LABEL_x2B0, LABEL_x379"]
    end

    subgraph "Natural Language Space: Recovery"
        DETECT["Detect State Variable"]
        EMULATE["Emulate Transitions"]
        REWIRE["Rewire CFG Successors"]
    end

    FLAT_FUNC --> DISPATCHER
    STATE_VAR --> DETECT
    DISPATCHER --> CASE_BLOCKS
    CASE_BLOCKS --> EMULATE
    EMULATE --> REWIRE
```

**Key Implementation Details:**
- **State Tracking**: Uses `MopHistory` to track the state variable across blocks.
- **Emulation**: Uses `MicroCodeInterpreter` to resolve the next state.
- **Rewiring**: Uses `cfg_utils` to bypass the dispatcher and link blocks directly.

For more examples, see [Control Flow Recovery](#9.3).

**Sources:** [tests/system/cases/libobfuscated_comprehensive.py:67-87](), [samples/bins/fake_jumps.dll:10-12]()

---

## Summary of Optimization Pass Stages

D810-ng applies these patterns at specific maturity levels within the Hex-Rays pipeline:

1.  **Instruction-Level (Early)**: Constant folding and simple pattern matching (e.g., `x ^ 0`).
2.  **Instruction-Level (Late)**: MBA simplification and Z3-verified identities.
3.  **Block-Level (Global)**: Control flow unflattening and constant propagation across the entire function.

**Sources:** [tests/system/cases/libobfuscated_comprehensive.py:94-122](), [samples/README.md:64-84]()

---

