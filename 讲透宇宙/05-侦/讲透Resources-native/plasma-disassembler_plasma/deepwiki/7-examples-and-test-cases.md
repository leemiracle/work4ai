<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 7 Examples and Test Cases · fetched 2026-11-16 -->

# Examples and Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/analyzer/arrays.rev](tests/analyzer/arrays.rev)
- [tests/analyzer/ifexit.rev](tests/analyzer/ifexit.rev)
- [tests/analyzer/switch.rev](tests/analyzer/switch.rev)

</details>



This document covers the test cases and examples that demonstrate PLASMA's analysis capabilities across different code patterns and binary structures. These examples showcase the disassembler's ability to analyze machine code and generate human-readable pseudo-C output with proper control flow reconstruction.

For information about the build and test system infrastructure, see [Build and Test System](#6.1). For details about the core analysis engine that produces these outputs, see [Analysis Engine and API](#4.1).

## Test Case Structure and Purpose

PLASMA's test cases are organized to validate specific analysis capabilities and demonstrate the quality of pseudo-C output generation. The test cases use `.rev` files that contain the expected analysis output, showing how PLASMA processes different binary patterns.

### Analysis Output Format

The test cases demonstrate two primary output formats that PLASMA generates:

```mermaid
graph TD
    INPUT["Binary Code<br/>Machine Instructions"] --> ANALYZER["PLASMA Analyzer"]
    ANALYZER --> FORMAT1["Low-level Format<br/>Address + Pseudo-Assembly"]
    ANALYZER --> FORMAT2["High-level Format<br/>Structured Pseudo-C"]
    
    FORMAT1 --> FEATURES1["• Frame size analysis<br/>• Variable naming<br/>• Address mapping<br/>• Symbol resolution"]
    FORMAT2 --> FEATURES2["• Control flow reconstruction<br/>• Loop detection<br/>• Conditional simplification<br/>• Function boundaries"]
```

Sources: [tests/analyzer/arrays.rev](), [tests/analyzer/switch.rev](), [tests/analyzer/ifexit.rev]()

## Array and Global Data Analysis

The arrays test case demonstrates PLASMA's capability to analyze complex data structures and global variables, showing how the disassembler identifies and names different data types.

### Global Data Structure Detection

```mermaid
graph LR
    subgraph "Global Data Analysis"
        ARRAY["global_array[10]<br/>Integer Array"]
        STRING["global_string<br/>String Literal"]
        PTR["global_ptr[3]<br/>Pointer Array"]
    end
    
    subgraph "Analysis Features"
        TYPE_DETECT["Data Type Detection"]
        SIZE_CALC["Size Calculation"]
        CROSS_REF["Cross References"]
        SYMBOL_NAME["Symbol Naming"]
    end
    
    ARRAY --> TYPE_DETECT
    STRING --> SIZE_CALC
    PTR --> CROSS_REF
    TYPE_DETECT --> SYMBOL_NAME
```

The analysis correctly identifies:
- `global_array` as a 10-element integer array at address `0x6009c0`
- `global_string` as a null-terminated string at address `0x6009f0`
- `global_ptr` as a pointer array containing references to other global data

Sources: [tests/analyzer/arrays.rev:316-342]()

### Stack Frame Analysis

PLASMA demonstrates sophisticated stack frame analysis with automatic variable detection and naming:

| Variable | Offset | Type | Usage |
|----------|---------|------|-------|
| `var_38` | -0x38 | `long int` | Function parameter storage |
| `var_2c` | -0x2c | `int` | Argument count |
| `var_20` | -0x20 | `long int` | Pointer storage |
| `var_15` | -0x15 | `char` | Character extraction |

Sources: [tests/analyzer/arrays.rev:172-179]()

## Switch Statement Analysis

The switch test case showcases PLASMA's ability to reconstruct complex control flow patterns, particularly jump table analysis and case branch detection.

### Jump Table Reconstruction

```mermaid
graph TD
    SWITCH["Switch Statement<br/>var_c cmp 10"] --> BOUNDS_CHECK["Bounds Check<br/>ja loc_400564"]
    BOUNDS_CHECK --> JUMP_TABLE["Jump Table Access<br/>jmptable_400620[11]"]
    
    JUMP_TABLE --> CASE2["Case 2<br/>loc_400528"]
    JUMP_TABLE --> CASE3["Case 3<br/>loc_400534"] 
    JUMP_TABLE --> CASE4["Case 4<br/>loc_400540"]
    JUMP_TABLE --> CASE5["Case 5<br/>loc_40054c"]
    JUMP_TABLE --> CASE10["Case 10<br/>loc_400558"]
    BOUNDS_CHECK --> DEFAULT["Default Case<br/>loc_400564"]
    
    CASE2 --> PUTS1["puts('2')"]
    CASE3 --> PUTS2["puts('3')"]
    CASE4 --> PUTS3["puts('4')"]
    CASE5 --> PUTS4["puts('5')"]
    CASE10 --> PUTS5["puts('10')"]
    DEFAULT --> PUTS6["puts('default')"]
```

The analysis identifies:
- Jump table bounds checking at [tests/analyzer/switch.rev:175-176]()
- Individual case targets with proper labeling
- Default case handling for unmatched values
- Jump table structure at `jmptable_400620[11]`

Sources: [tests/analyzer/switch.rev:175-221]()

## Control Flow Reconstruction

The ifexit test case demonstrates PLASMA's advanced control flow analysis, showing transformation from low-level jumps to high-level pseudo-C constructs.

### Structured Control Flow Output

```mermaid
graph TD
    ENTRY["Function Entry<br/>main"] --> COND1["if (var_c == 0)"]
    COND1 -->|true| NESTED["if (var_10 == 0)"]
    COND1 -->|false| EXIT["Function Exit<br/>ret_0x40057b"]
    
    NESTED -->|true| EARLY_EXIT["puts('exit')<br/>exit(0)"]
    NESTED -->|false| LOOP_INIT["var_c = 0"]
    
    LOOP_INIT --> LOOP["Loop Structure<br/>loop_0x400575"]
    LOOP --> LOOP_COND["if (var_c > 9)"]
    LOOP_COND -->|true| EXIT
    LOOP_COND -->|false| LOOP_BODY["puts('loop')<br/>var_c += 1"]
    LOOP_BODY --> LOOP
```

Key features demonstrated:
- Nested conditional logic reconstruction
- Early exit pattern detection (`exit()` calls)
- Loop structure identification with proper bounds checking
- Goto elimination in favor of structured constructs

Sources: [tests/analyzer/ifexit.rev:12-38]()

## Function Boundary Detection

PLASMA consistently identifies function boundaries and generates appropriate metadata across all test cases:

### Function Analysis Pattern

```mermaid
graph LR
    subgraph "Function Detection"
        ENTRY["Function Entry Point"]
        FRAME["Frame Size Calculation"]
        VARS["Local Variable Analysis"]
        FLOW["Control Flow Analysis"]
        EXIT["Function Exit Points"]
    end
    
    ENTRY --> FRAME
    FRAME --> VARS
    VARS --> FLOW
    FLOW --> EXIT
    
    subgraph "Output Generation"
        SIGNATURE["Function Signature"]
        LOCALS["Local Variable Declarations"]
        BODY["Function Body"]
        METADATA["Analysis Metadata"]
    end
    
    FRAME --> SIGNATURE
    VARS --> LOCALS
    FLOW --> BODY
    EXIT --> METADATA
```

Standard function analysis includes:
- Frame size calculation (e.g., `frame_size = 56`)
- Local variable type inference and naming
- Stack offset tracking for all variables
- Return value analysis
- Function attribute detection (`__noreturn__` for `_start`)

Sources: [tests/analyzer/arrays.rev:170-179](), [tests/analyzer/switch.rev:167-170](), [tests/analyzer/ifexit.rev:3-6]()

## Test Case Validation

The test cases serve as regression tests to ensure PLASMA maintains consistent analysis quality across different binary patterns. Each `.rev` file represents the expected output format that PLASMA should generate when analyzing the corresponding binary.

These examples demonstrate PLASMA's core strengths:
- Accurate data structure analysis
- Complex control flow reconstruction  
- Proper variable naming and type inference
- Symbol resolution and cross-referencing
- Multiple output format generation for different use cases

Sources: [tests/analyzer/arrays.rev](), [tests/analyzer/switch.rev](), [tests/analyzer/ifexit.rev]()

---

