<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Control Flow Tests · fetched 2026-11-16 -->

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

