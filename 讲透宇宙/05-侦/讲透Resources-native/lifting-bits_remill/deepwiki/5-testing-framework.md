<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 5 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S](tests/AArch64/BINARY/FMADD_t_FLOATDP3.S)
- [tests/AArch64/Tests.S](tests/AArch64/Tests.S)
- [tests/X86/Run.cpp](tests/X86/Run.cpp)
- [tests/X86/Tests.S](tests/X86/Tests.S)

</details>



The Testing Framework in Remill provides a mechanism to validate the correctness of instruction lifting by comparing the behavior of natively executed instructions against their lifted counterparts. This page explains how tests are defined, organized, executed, and verified within Remill.

For information about architecture-specific test implementations, see the X86 Testing ([5.1](#5.1)), AArch64 Testing ([5.2](#5.2)), and Thumb Instruction Testing ([5.3](#5.3)) pages.

## Overview

The testing framework operates on a simple principle: execute the same code both natively and in the lifted form (as LLVM IR), then compare the resulting machine states to ensure they match. This approach validates that Remill's translation of machine code to LLVM IR preserves the semantics of the original instructions.

```mermaid
flowchart TD
    subgraph "Test Definition"
        A["Assembly Test Cases<br>(.S files)"]
        B["Test Macros<br>(TEST_BEGIN, TEST_END)"]
        C["Test Inputs"]
    end

    subgraph "Native Execution"
        D["Save Initial State"]
        E["Execute Native Test"]
        F["Save Post-Execution State"]
    end

    subgraph "Lifted Execution"
        G["Reset to Initial State"]
        H["Execute Lifted Code<br>(from LLVM IR)"]
        I["Record Final State"]
    end

    subgraph "Verification"
        J["Compare States<br>(Registers, Flags, Memory)"]
        K["Report Results"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [tests/X86/Run.cpp:112-167](), [tests/X86/Tests.S:41-101]()

## Test Case Definition

Test cases are defined in architecture-specific assembly files using a set of macros. Each test specifies a set of instructions to be tested, along with inputs to be used during testing.

### Test Macros

The core macros for defining tests are:

- `TEST_BEGIN`: Marks the start of a test case, registering it in a test table
- `TEST_END`: Marks the end of a test case
- `TEST_INPUTS`: Specifies the input values to use for testing

```mermaid
classDiagram
    class "TestInfo" {
        +test_begin: Function pointer
        +test_end: Function pointer
        +test_name: String
        +args_begin: Pointer
        +args_end: Pointer
        +num_args: Integer
        +ignored_flags_mask: Integer
    }

    class "Test Assembly" {
        +TEST_BEGIN macro
        +TEST_END macro
        +TEST_INPUTS macro
    }

    "Test Assembly" --> "TestInfo" : Creates
```

Sources: [tests/X86/Tests.S:53-101](), [tests/AArch64/Tests.S:54-104]()

### Example Test Definition

Tests are defined in architecture-specific assembly files:

```
TEST_BEGIN(FMADD_S_FLOATDP3, fmadd_s_pos_floatdp3, 2)
TEST_INPUTS(
    0x00000000, 0x00000000,
    0x00000000, 0x00000001,
    0x3fffffff, 0x3fffffff)
    
    fmov s0, ARG1_32
    fmov s1, ARG2_32
    fmov s2, #0x22
    fmadd s3, s0, s1, s2
TEST_END
```

This defines a test for the AArch64 `fmadd` instruction with floating-point inputs, specifying 2 arguments per test case.

Sources: [tests/AArch64/BINARY/FMADD_t_FLOATDP3.S:18-36]()

## Test Infrastructure

The testing framework uses several key components to execute and verify tests.

### Test Registration and Discovery

Tests are registered into architecture-specific tables (e.g., `__x86_test_table`, `__aarch64_test_table`) at compile time. The test runner discovers and loads these tests at runtime.

```mermaid
flowchart TD
    A["Test Definitions<br>(.S files)"] --> B["Compiler"]
    B --> C["Test Binary"]
    C --> D["Test Table Sections<br>(__x86_test_table,<br>__aarch64_test_table)"]
    D --> E["Test Runner"]
    E --> F["Test Discovery<br>(dlopen/dlsym)"]
    F --> G["Test Execution"]
```

Sources: [tests/X86/Run.cpp:1281-1299](), [tests/X86/Tests.S:320-323](), [tests/AArch64/Tests.S:220-221]()

### State Management

The framework manages three key state structures:

- `gLiftedState`: The initial state before testing and the final state after lifted execution
- `gNativeState`: The state after native execution
- `gStackSwitcher`: Used to switch stacks between native and lifted execution

```mermaid
graph TD
    subgraph "Memory Structures"
        A["gLiftedState<br>(Initial & Lifted Final State)"]
        B["gNativeState<br>(Native Final State)"]
        C["gLiftedStack<br>(Stack for Lifted Execution)"]
        D["gNativeStack<br>(Stack for Native Execution)"]
        E["gRandomStack<br>(Initial Random Stack State)"]
    end
    
    subgraph "Execution Flow"
        F["Save Initial State"]
        G["Execute Native Test"]
        H["Save Native State"]
        I["Reset Stack"]
        J["Execute Lifted Test"]
        K["Compare States"]
    end
    
    F --> A
    G --> D
    H --> B
    I --> E
    J --> A
    J --> C
    A --> K
    B --> K
    C --> K
    D --> K
```

Sources: [tests/X86/Run.cpp:62-71](), [tests/X86/Run.cpp:102-103]()

## Test Execution Process

The test execution process follows a fixed sequence:

1. Initialize test environment
2. For each test case:
   - For each input combination:
     - For each flag state:
       - Execute the test natively and record the state
       - Execute the test in lifted form and record the state
       - Compare the states
3. Report test results

```mermaid
sequenceDiagram
    participant TR as TestRunner
    participant NT as NativeTest
    participant LT as LiftedTest
    participant CM as StateComparison
    
    TR->>TR: Initialize environment
    loop For each test case
        loop For each input combination
            loop For each flag state
                TR->>TR: Set up test environment
                TR->>NT: Execute test natively
                NT-->>TR: Return to test runner
                TR->>TR: Save native state
                TR->>TR: Reset to initial state
                TR->>LT: Execute lifted test
                LT-->>TR: Return to test runner
                TR->>CM: Compare states
                CM-->>TR: Report differences
            end
        end
    end
    TR->>TR: Report test results
```

Sources: [tests/X86/Run.cpp:771-815](), [tests/X86/Run.cpp:1112-1167]()

### Native Test Execution

The native test execution flow:

1. Initialize stack and flags
2. Save the initial machine state in `gLiftedState`
3. Switch to the test stack
4. Execute the native test code
5. Save the post-execution state in `gNativeState`
6. Handle any exceptions via signal handlers

Sources: [tests/X86/Run.cpp:201-316](), [tests/X86/Tests.S:199-307]()

### Lifted Test Execution

The lifted test execution flow:

1. Reset to the initial machine state
2. Load the lifted function corresponding to the test
3. Execute the lifted function
4. Compare the resulting state with the native post-execution state

Sources: [tests/X86/Run.cpp:826-840]()

## State Comparison Logic

The framework performs a detailed comparison of machine states to ensure that lifted code behaves identically to native code.

### Components Compared

The comparison includes:

- General-purpose registers
- Floating-point registers
- SIMD registers (MMX, XMM, etc.)
- Flag registers (RFLAGS, EFLAGS)
- Memory state (stack contents)

```mermaid
flowchart TD
    subgraph "State Comparison"
        A["Compare Register States"]
        B["Compare Flag States"]
        C["Compare Memory States"]
        D["Report Differences"]
    end

    subgraph "Register Comparison"
        E["General Purpose Registers"]
        F["Floating Point Registers"]
        G["SIMD Registers"]
    end

    subgraph "Flag Comparison"
        H["Status Flags (CF, PF, ZF, etc.)"]
        I["Control Flags (DF, etc.)"]
    end

    subgraph "Memory Comparison"
        J["Stack Contents"]
    end

    A --> E
    A --> F
    A --> G
    B --> H
    B --> I
    C --> J
    
    E --> D
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
```

Sources: [tests/X86/Run.cpp:964-975](), [tests/X86/Run.cpp:1095-1109]()

### Comparison Tolerance

The framework allows for some flexibility in comparing floating-point values to account for minor precision differences:

```cpp
if (lifted_st != native_st) {
    if (std::abs(lifted_st - native_st) <= 1e-14) {
        lifted_state->st.elems[i].val = native_st;  // Hide the inconsistency.
    }
}
```

Sources: [tests/X86/Run.cpp:957-962]()

## Error Handling and Signal Management

The testing framework includes robust error handling to manage exceptions and signals that may occur during test execution:

1. Signal handlers for SIGSEGV, SIGBUS, SIGFPE, etc.
2. Recovery mechanisms to capture state after exceptions
3. Support for detecting and handling unsupported instructions

```mermaid
flowchart TD
    A["Test Execution"] --> B{"Exception<br>Occurs?"}
    B -->|Yes| C["Signal Handler"]
    B -->|No| D["Complete Execution"]
    C --> E["Recover State"]
    E --> F["Report Error"]
    F --> G["Continue Testing"]
    D --> G
```

Sources: [tests/X86/Run.cpp:1178-1270]()

## Test Configuration and Integration

The testing framework is integrated with the overall build system:

```mermaid
flowchart LR
    A["CMake Configuration"] --> B["Test Compilation"]
    B --> C["Test Discovery"]
    C --> D["Test Execution"]
    D --> E["Test Reporting"]
    
    subgraph "CMake Configuration"
        F["REMILL_ENABLE_TESTING"]
        G["REMILL_ENABLE_TESTING_X86"]
        H["REMILL_ENABLE_TESTING_AARCH64"]
        I["REMILL_ENABLE_TESTING_SLEIGH_THUMB"]
    end
    
    F --> G
    F --> H
    F --> I
```

Sources: [CMakeLists.txt:28-30](), [CMakeLists.txt:351-367]()

## Architecture-Specific Test Infrastructure

The testing framework supports multiple architectures, each with its own test runner and test cases:

| Architecture | Test Directory | Test Runner | Test Cases |
|--------------|---------------|-------------|------------|
| X86/AMD64 | `tests/X86/` | `tests/X86/Run.cpp` | `tests/X86/Tests.S` and subdirectories |
| AArch64 | `tests/AArch64/` | `tests/AArch64/Run.cpp` | `tests/AArch64/Tests.S` and subdirectories |
| AArch32/Thumb | `tests/Thumb/` | `tests/Thumb/Run.cpp` | `tests/Thumb/Tests.S` |
| SPARC | `tests/SPARC/` | N/A | N/A |

Sources: [CMakeLists.txt:358-366]()

## Conclusion

The Remill testing framework provides a comprehensive system for validating the correctness of instruction lifting across multiple architectures. By executing identical code both natively and in lifted form, then comparing the resulting machine states, the framework ensures that Remill's translation preserves the semantics of machine instructions.

This testing approach is critical for maintaining Remill's reliability as a binary translation tool, ensuring that lifted code behaves identically to the original machine code across the wide range of supported instructions and architectures.

---

