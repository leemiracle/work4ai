<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Obfuscation Analysis Task · fetched 2026-11-16 -->

# Obfuscation Analysis Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/crypto_detection/samples/aes_detect.armv7](tasks/crypto_detection/samples/aes_detect.armv7)
- [tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7](tasks/fibonacci_obfuscation/samples/fib_obfuscated.armv7)
- [tasks/fibonacci_obfuscation/task.md](tasks/fibonacci_obfuscation/task.md)

</details>



## Purpose and Scope

This page documents the **fibonacci_obfuscation** task, which teaches students how to recognize and analyze common code obfuscation techniques used to hinder reverse engineering. The task presents a Fibonacci number calculator implemented in six different ways: one clean reference implementation and five increasingly complex obfuscated variants. Students learn to identify obfuscation patterns, understand their impact on static analysis, and develop strategies for normalizing or bypassing these protections.

For cryptographic analysis techniques, see [Cryptography Detection Task](#4.4.1). For anti-debugging and integrity checks, see [Anti-Patching Techniques Task](#4.4.2).

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-18]()

## Overview

Code obfuscation transforms program syntax to increase analysis difficulty while preserving semantics. Without obfuscation, decompilers can often reconstruct clean pseudocode from binaries, making algorithms easy to understand. Obfuscation techniques rewrite code to obscure control flow, hide computations behind algebraic identities, and add layers of indirection that must be analyzed iteratively. This task demonstrates how these techniques appear in real binaries and teaches practical de-obfuscation strategies.

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-4]()

## Binary Structure

The task binary `fib_obfuscated` (available in both AArch64 and ARMv7 variants) contains six distinct Fibonacci implementations as separate functions. Each function accepts an integer parameter `n` and returns the nth Fibonacci number using the same algorithm but with different obfuscation techniques applied.

```mermaid
graph TB
    Binary["fib_obfuscated<br/>(AArch64/ARMv7)"]
    
    subgraph "Function Implementations"
        RefFunc["fib_ref()<br/>Reference Implementation<br/>Clean, unobfuscated"]
        FlatSwitch["fib_flat_switch()<br/>Switch-Based Flattening"]
        FlatGoto["fib_flat_goto()<br/>Computed Goto Dispatcher"]
        Opaque["fib_opaque()<br/>Opaque Predicates"]
        Arith["fib_arithmetic()<br/>Arithmetic Obfuscation"]
        VM["fib_vm()<br/>Virtual Machine"]
    end
    
    Binary --> RefFunc
    Binary --> FlatSwitch
    Binary --> FlatGoto
    Binary --> Opaque
    Binary --> Arith
    Binary --> VM
    
    RefFunc --> Baseline["Baseline for<br/>Comparison"]
    FlatSwitch --> CFO1["Control Flow<br/>Obfuscation"]
    FlatGoto --> CFO2["Control Flow<br/>Obfuscation"]
    Opaque --> DeadCode["Dead Code<br/>Insertion"]
    Arith --> DataObf["Data Flow<br/>Obfuscation"]
    VM --> Layered["Multi-Layer<br/>Obfuscation"]
```

**Sources:** [tasks/fibonacci_obfuscation/task.md:7-17]()

## Obfuscation Techniques

### Reference Implementation (fib_ref)

The `fib_ref` function provides a clean, straightforward implementation of the Fibonacci algorithm. This serves as the baseline for understanding what the obfuscated versions are computing. Students should analyze this function first to understand the expected algorithm structure, variable usage patterns, and control flow.

**Analysis Focus:**
- Identify loop structure or recursive pattern
- Note variable initialization and update logic
- Understand the mathematical computation being performed
- Use this as ground truth when analyzing obfuscated variants

**Sources:** [tasks/fibonacci_obfuscation/task.md:7]()

### Control Flow Flattening: Switch-Based (fib_flat_switch)

Switch-based control flow flattening replaces natural loop and conditional structures with a dispatcher loop controlled by state variables. The flattened code uses a `switch` statement inside a loop, where each `case` represents one basic block from the original control flow graph. A state variable determines which basic block executes next.

```mermaid
graph TB
    subgraph "Normal Control Flow"
        N1["Init: a=0, b=1"]
        N2["Check: i < n"]
        N3["Compute: temp=a+b"]
        N4["Update: a=b, b=temp"]
        N5["Increment: i++"]
        N6["Return b"]
        
        N1 --> N2
        N2 -->|true| N3
        N2 -->|false| N6
        N3 --> N4
        N4 --> N5
        N5 --> N2
    end
    
    subgraph "Flattened Control Flow"
        F1["state = 0"]
        F2["while (true)"]
        F3["switch (state)"]
        
        C0["case 0:<br/>a=0, b=1<br/>state=1"]
        C1["case 1:<br/>if (i<n) state=2<br/>else state=5"]
        C2["case 2:<br/>temp=a+b<br/>state=3"]
        C3["case 3:<br/>a=b, b=temp<br/>state=4"]
        C4["case 4:<br/>i++<br/>state=1"]
        C5["case 5:<br/>return b"]
        
        F1 --> F2
        F2 --> F3
        F3 --> C0
        F3 --> C1
        F3 --> C2
        F3 --> C3
        F3 --> C4
        F3 --> C5
        
        C0 -.-> F2
        C1 -.-> F2
        C2 -.-> F2
        C3 -.-> F2
        C4 -.-> F2
    end
```

**De-obfuscation Strategy:**
1. Identify the dispatcher loop and state variable
2. Map each `case` to its corresponding basic block
3. Track state variable assignments to reconstruct control flow edges
4. Rebuild the natural control flow graph
5. Rewrite code with normal loop/conditional structures

**Sources:** [tasks/fibonacci_obfuscation/task.md:9]()

### Control Flow Flattening: Computed Goto (fib_flat_goto)

The computed goto variant uses an indirect jump dispatcher instead of a `switch` statement. A dispatch table (array of function pointers or label addresses) maps state indices to basic block addresses. The dispatcher loads the next target from the table and performs an indirect jump.

```mermaid
graph LR
    subgraph "Dispatcher Mechanism"
        State["state variable"]
        Table["dispatch_table[]<br/>{&block0, &block1,<br/>&block2, ...}"]
        Indirect["goto *dispatch_table[state]"]
        
        State --> Indirect
        Table --> Indirect
    end
    
    subgraph "Basic Blocks"
        B0["block0:<br/>init code<br/>state=1"]
        B1["block1:<br/>condition check<br/>state=2 or 5"]
        B2["block2:<br/>computation<br/>state=3"]
        B3["block3:<br/>update<br/>state=4"]
        B4["block4:<br/>increment<br/>state=1"]
        B5["block5:<br/>return"]
        
        Indirect -.-> B0
        Indirect -.-> B1
        Indirect -.-> B2
        Indirect -.-> B3
        Indirect -.-> B4
        Indirect -.-> B5
        
        B0 -.-> Indirect
        B1 -.-> Indirect
        B2 -.-> Indirect
        B3 -.-> Indirect
        B4 -.-> Indirect
    end
```

**De-obfuscation Strategy:**
1. Locate the dispatch table in data section
2. Identify all basic blocks referenced by the table
3. Analyze state variable updates in each block
4. Reconstruct control flow from state transitions
5. Note: Harder to analyze than switch-based due to indirect jumps

**Sources:** [tasks/fibonacci_obfuscation/task.md:11]()

### Opaque Predicates (fib_opaque)

Opaque predicates are conditional branches whose outcome is always known (always true or always false) but appears complex to static analysis. They inject dead code branches that never execute at runtime but complicate the control flow graph visible to reverse engineers.

**Common Opaque Predicate Patterns:**

| Type | Example | Property |
|------|---------|----------|
| Always True | `(x * x) >= 0` | True for all integers |
| Always False | `(x * x) < 0` | False for all integers |
| Always True | `(x \| 1) != 0` when x != -1 | True for most values |
| Always False | `(x & (x+1)) < 0` | False for positive x |
| Complex | `(7*x*x - 7*x) % 7 == 0` | Always true (mathematical identity) |

**De-obfuscation Strategy:**
1. Identify predicates that don't depend on meaningful program state
2. Evaluate predicate expressions mathematically
3. Determine which branches are dead code
4. Remove unreachable blocks and simplify conditions
5. Focus on branches that depend on actual input/state variables

**Sources:** [tasks/fibonacci_obfuscation/task.md:13]()

### Arithmetic and Bitwise Obfuscation (fib_arithmetic)

Arithmetic obfuscation replaces simple operations with mathematically equivalent but complex expressions using bitwise operations, algebraic identities, and multiple intermediate steps.

**Example Transformations:**

```
Original:           s = a + b

Obfuscated:         s = (a ^ b) + ((a & b) << 1)
Explanation:        Addition via XOR and carry propagation

Original:           x = y * 2

Obfuscated:         x = (y << 1) ^ (y & (y ^ (y << 1)))
Explanation:        Shift with redundant XOR operations

Original:           if (x > 0)

Obfuscated:         if (((x >> 31) + 1) & 1)
Explanation:        Sign bit manipulation
```

**De-obfuscation Strategy:**
1. Identify sequences of bitwise operations (AND, OR, XOR, shifts)
2. Recognize common algebraic identities:
   - Addition: `(a ^ b) + 2 * (a & b)`
   - Subtraction: `(a ^ b) - 2 * ((~a) & b)`
   - Multiplication by constant: shift-and-add patterns
3. Simplify expressions symbolically
4. Replace complex expressions with equivalent simple operations

**Sources:** [tasks/fibonacci_obfuscation/task.md:15]()

### Virtual Machine Obfuscation (fib_vm)

VM obfuscation implements a custom virtual machine that interprets bytecode instructions instead of executing native code directly. The original algorithm is compiled to bytecode, and a bytecode interpreter (VM dispatcher) executes these instructions at runtime. This adds multiple layers of indirection.

```mermaid
graph TB
    subgraph "VM Structure"
        Bytecode["Bytecode Program<br/>(instruction array)"]
        PC["Program Counter<br/>(current instruction)"]
        VMStack["VM Stack<br/>(operand stack)"]
        VMRegs["VM Registers<br/>(virtual registers)"]
        
        Dispatcher["VM Dispatcher Loop"]
        
        subgraph "Instruction Handlers"
            LOAD["LOAD r, imm"]
            STORE["STORE r, addr"]
            ADD["ADD r1, r2"]
            CMP["CMP r1, r2"]
            JMP["JMP offset"]
            CALL["CALL addr"]
            RET["RETURN"]
        end
        
        Dispatcher --> |"decode"| Bytecode
        Bytecode --> |"opcode"| Dispatcher
        
        Dispatcher --> LOAD
        Dispatcher --> STORE
        Dispatcher --> ADD
        Dispatcher --> CMP
        Dispatcher --> JMP
        Dispatcher --> CALL
        Dispatcher --> RET
        
        LOAD -.-> VMRegs
        STORE -.-> VMStack
        ADD -.-> VMRegs
        CMP -.-> VMRegs
        JMP -.-> PC
        
        PC -.-> Bytecode
    end
```

**VM Components:**
- **Bytecode**: Custom instruction set encoding the Fibonacci algorithm
- **Dispatcher**: Fetch-decode-execute loop interpreting bytecode
- **VM State**: Virtual registers, stack, program counter
- **Instruction Handlers**: Functions implementing each VM operation

**De-obfuscation Strategy:**
1. Locate the bytecode array (usually in data section)
2. Identify the dispatcher loop structure
3. Reverse engineer the VM instruction set:
   - Map opcodes to operations
   - Understand operand encoding
   - Document instruction semantics
4. Disassemble bytecode to VM assembly
5. Trace bytecode execution to understand algorithm
6. Reconstruct high-level algorithm from VM operations

**Sources:** [tasks/fibonacci_obfuscation/task.md:17]()

## Analysis Workflow

The recommended approach for analyzing the obfuscated variants follows a systematic progression:

```mermaid
graph TD
    Start["Load fib_obfuscated<br/>in Ghidra/Binary Ninja"]
    
    AnalyzeRef["Analyze fib_ref()<br/>Establish Baseline"]
    
    Documentation["Document:<br/>- Expected algorithm<br/>- Variable roles<br/>- Control flow structure"]
    
    SelectObf["Select Obfuscated Function"]
    
    IdentifyTech["Identify Obfuscation<br/>Technique(s)"]
    
    subgraph "Recognition Patterns"
        CheckSwitch["Dispatcher with<br/>switch statement?"]
        CheckGoto["Indirect jumps<br/>via table?"]
        CheckPred["Complex predicates<br/>on constants?"]
        CheckArith["Excessive bitwise<br/>operations?"]
        CheckVM["Bytecode array +<br/>interpreter loop?"]
    end
    
    ApplyStrategy["Apply Appropriate<br/>De-obfuscation Strategy"]
    
    subgraph "Strategies"
        CFG["Reconstruct CFG"]
        MathSimp["Simplify Math"]
        DeadElim["Eliminate Dead Code"]
        VMTrace["Trace VM Execution"]
    end
    
    Compare["Compare with fib_ref<br/>Verify Same Algorithm"]
    
    Document["Document:<br/>- Obfuscation type<br/>- De-obfuscation steps<br/>- Lessons learned"]
    
    MoreFuncs{"More functions<br/>to analyze?"}
    
    Complete["Task Complete"]
    
    Start --> AnalyzeRef
    AnalyzeRef --> Documentation
    Documentation --> SelectObf
    SelectObf --> IdentifyTech
    
    IdentifyTech --> CheckSwitch
    IdentifyTech --> CheckGoto
    IdentifyTech --> CheckPred
    IdentifyTech --> CheckArith
    IdentifyTech --> CheckVM
    
    CheckSwitch --> ApplyStrategy
    CheckGoto --> ApplyStrategy
    CheckPred --> ApplyStrategy
    CheckArith --> ApplyStrategy
    CheckVM --> ApplyStrategy
    
    ApplyStrategy --> CFG
    ApplyStrategy --> MathSimp
    ApplyStrategy --> DeadElim
    ApplyStrategy --> VMTrace
    
    CFG --> Compare
    MathSimp --> Compare
    DeadElim --> Compare
    VMTrace --> Compare
    
    Compare --> Document
    Document --> MoreFuncs
    
    MoreFuncs -->|Yes| SelectObf
    MoreFuncs -->|No| Complete
```

**Sources:** [tasks/fibonacci_obfuscation/task.md:7-17]()

## Task Questions

The task presents six specific analysis questions, each targeting a different obfuscation technique:

### Question 1: Reference Implementation

**Task:** Analyze `fib_ref` and document what it computes.

**Key Points:**
- Use this as the ground truth
- Understand variable names and purposes
- Note the algorithm structure (iterative vs recursive)
- Establish expected behavior for verification

### Question 2: Switch-Based Flattening

**Task:** Analyze `fib_flat_switch` - how does it work, what does it compute, how to bypass the obfuscation?

**Analysis Steps:**
- Locate the main dispatcher loop
- Identify the `switch` statement and state variable
- Map each `case` to its basic block operations
- Track state transitions between blocks
- Reconstruct natural control flow graph
- Verify it computes the same result as `fib_ref`

### Question 3: Computed Goto Dispatcher

**Task:** Analyze `fib_flat_goto` - how does the computed-goto dispatcher work, what does it compute, how to de-flatten?

**Analysis Steps:**
- Find the dispatch table (array of addresses/pointers)
- Locate the indirect jump instruction
- Identify all basic blocks in the dispatch table
- Trace state variable updates through blocks
- Reconstruct control flow from state machine
- Note increased difficulty vs switch-based approach

### Question 4: Opaque Predicates

**Task:** Analyze `fib_opaque` - what makes branches always true/false, how to simplify?

**Analysis Steps:**
- Identify conditional branches in the code
- Evaluate predicate expressions:
  - Do they depend on runtime input?
  - Are they mathematical identities?
  - Can outcome be determined statically?
- Mark dead code branches
- Simplify control flow by removing unreachable blocks

### Question 5: Arithmetic Obfuscation

**Task:** Analyze `fib_arithmetic` - where is arithmetic obfuscation used, how to normalize?

**Analysis Steps:**
- Locate sequences of bitwise operations (`&`, `|`, `^`, `<<`, `>>`)
- Identify which simple operation is being replaced
- Recognize algebraic identity patterns
- Simplify expressions to basic arithmetic
- Example: `(a ^ b) + ((a & b) << 1)` → `a + b`

### Question 6: VM Obfuscation

**Task:** Analyze `fib_vm` - how does it work, what does it compute, how to bypass?

**Analysis Steps:**
- Locate bytecode array (check data sections)
- Find VM dispatcher loop
- Reverse engineer instruction set:
  - Identify opcode field
  - Determine operand encoding
  - Document each instruction type
- Disassemble bytecode manually or with script
- Trace execution to understand algorithm
- Reconstruct original algorithm from bytecode semantics

**Sources:** [tasks/fibonacci_obfuscation/task.md:7-17]()

## Analysis Techniques Summary

| Obfuscation Type | Recognition Pattern | Primary Challenge | De-obfuscation Approach |
|------------------|-------------------|-------------------|------------------------|
| **Switch Flattening** | Dispatcher loop with `switch(state)` | Hidden control flow structure | Rebuild CFG from state transitions |
| **Computed Goto** | Indirect jump via address table | Dynamic control flow targets | Enumerate table entries, trace jumps |
| **Opaque Predicates** | Complex conditions on constants | Dead code inflation | Mathematical evaluation of predicates |
| **Arithmetic** | Bitwise ops replacing arithmetic | Obscured data operations | Recognize algebraic identities |
| **VM** | Bytecode array + interpreter | Multi-layer abstraction | Reverse engineer instruction set |

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-18]()

## Tool Usage Notes

**Binary Variants:**
- **AArch64**: Default variant, use with Ghidra or Binary Ninja (licensed)
- **ARMv7**: Use for Binary Ninja Free (`.armv7` suffix), as free version doesn't support AArch64

**Recommended Tools:**
- **Ghidra**: Full support for both architectures, free decompiler
- **Binary Ninja**: Better control flow visualization, but free version limited to ARMv7
- **objdump/readelf**: Useful for initial reconnaissance and disassembly verification

**Analysis Aids:**
- Decompiler output helps identify patterns but may struggle with heavy obfuscation
- Disassembly view often clearer for VM and flattened code
- Control flow graphs (CFG) essential for understanding flattened variants
- Taking notes on state variable values helps reconstruct logic

**Sources:** [tasks/fibonacci_obfuscation/task.md:7]()

## Learning Objectives

By completing this task, students will:

1. **Recognize** common obfuscation patterns in real binaries
2. **Understand** how each technique transforms code structure
3. **Apply** de-obfuscation strategies systematically
4. **Develop** pattern recognition for obfuscated code
5. **Practice** iterative analysis of multi-layer protections
6. **Build** mental models of code transformation techniques

This task prepares students for analyzing real-world protected software, malware with anti-analysis features, and commercial software protection schemes.

**Sources:** [tasks/fibonacci_obfuscation/task.md:1-4]()

---

