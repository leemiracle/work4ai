<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Edge Case Tests · fetched 2026-11-16 -->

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

