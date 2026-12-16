<!-- source: DeepWiki mcp.deepwiki.com · repo iosre/iOSAppReverseEngineering · extra page ARM Assembly Analysis · fetched 2026-11-16 -->

# ARM Assembly Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iOSAppReverseEngineering.pdf](iOSAppReverseEngineering.pdf)

</details>



## Purpose and Scope

This document covers the theoretical aspects of analyzing ARM assembly code during iOS application reverse engineering. Understanding ARM assembly is crucial for extracting insights from iOS binaries when source code is unavailable. This page focuses on ARM64 (AArch64) assembly, the architecture used in modern iOS devices. For information about Objective-C runtime analysis, see [Objective-C Runtime Analysis](#2.3.1).

## ARM Architecture in iOS Context

iOS devices have evolved through several generations of ARM processors, with modern devices using ARM64 architecture exclusively. Understanding this architecture is fundamental to effective reverse engineering.

```mermaid
flowchart LR
    subgraph "ARM Architecture Evolution in iOS"
        ARMv6["ARMv6: iPhone, iPhone 3G"] --> ARMv7["ARMv7: iPhone 3GS - 5"]
        ARMv7 --> ARMv7s["ARMv7s: iPhone 5, iPad 4"]
        ARMv7s --> ARM64["ARM64: iPhone 5s and newer"]
    end
    
    subgraph "Architecture Characteristics"
        B32["32-bit"] --- ARMv6
        B32 --- ARMv7
        B32 --- ARMv7s
        B64["64-bit"] --- ARM64
    end
```

### Register Sets and Calling Conventions

ARM64 defines a specific set of registers with established conventions that reverse engineers must understand to trace data flow.

| Register(s) | Purpose | Preserved Across Calls? |
|-------------|---------|-------------------------|
| X0-X7 | Parameters and return values | No (caller-saved) |
| X8 | Indirect result location | No (caller-saved) |
| X9-X15 | Temporary registers | No (caller-saved) |
| X16-X17 | Intra-procedure-call scratch registers | No |
| X18 | Platform register (reserved) | - |
| X19-X28 | Callee-saved registers | Yes (callee-saved) |
| X29 (FP) | Frame pointer | Yes (callee-saved) |
| X30 (LR) | Link register (return address) | No |
| SP | Stack pointer | Yes |
| PC | Program counter | - |

Each 64-bit register (Xn) has a corresponding 32-bit register (Wn) that references the lower 32 bits.

## ARM64 Instruction Categories

Understanding common ARM64 instructions is essential for reverse engineering iOS applications.

```mermaid
flowchart TD
    subgraph "Key ARM64 Instruction Categories"
        MEM["Memory Access"] --- LD["Load (LDR, LDP)"]
        MEM --- ST["Store (STR, STP)"]
        
        BRANCH["Branching"] --- BL["Branch with Link (BL, BLR)"]
        BRANCH --- B["Branch (B, B.cond)"]
        BRANCH --- CBR["Conditional Branch (CBZ, CBNZ, TBZ, TBNZ)"]
        
        COMP["Computation"] --- ARITH["Arithmetic (ADD, SUB, MUL)"]
        COMP --- LOGIC["Logical (AND, ORR, EOR)"]
        COMP --- SHIFT["Shifts (LSL, LSR, ASR)"]
        
        COMP --- CMP["Comparison (CMP)"]
        COMP --- MOV["Data Movement (MOV)"]
    end
```

## Function Structure Analysis

### Function Prologue and Epilogue

Functions in ARM64 assembly typically follow recognizable patterns that help identify function boundaries.

```mermaid
flowchart TD
    subgraph "Typical ARM64 Function Structure"
        PROLOGUE["Prologue"] --> BODY["Function Body"]
        BODY --> EPILOGUE["Epilogue"]
        
        subgraph "Prologue Pattern"
            STP1["STP X29, X30, [SP, #-16]!"] --> MOV["MOV X29, SP"]
            MOV --> STP2["STP X19, X20, [SP, #-16]!"]
        end
        
        subgraph "Epilogue Pattern"
            LDP2["LDP X19, X20, [SP], #16"] --> LDP1["LDP X29, X30, [SP], #16"]
            LDP1 --> RET["RET"]
        end
    end
```

The prologue pattern saves the frame pointer (X29) and link register (X30), establishes a new frame pointer, and preserves callee-saved registers. The epilogue restores these registers and returns control to the caller.

## Recognizing Common Patterns

### Objective-C Method Calls

Objective-C method calls follow distinctive patterns in ARM assembly, centered around the `objc_msgSend` function.

```mermaid
flowchart LR
    subgraph "Objective-C Method Call Translation"
        OBJ_CODE["[object method:arg]"] --> ASM["ARM64 Assembly"]
    end
    
    subgraph "ARM64 Pattern"
        LOAD_OBJ["Load object pointer to X0"] --> LOAD_SEL["Load selector to X1"]
        LOAD_SEL --> LOAD_ARGS["Load arguments to X2-X7"]
        LOAD_ARGS --> CALL["BL _objc_msgSend"]
    end
    
    ASM --- LOAD_OBJ
```

### Swift Method Dispatch

Swift uses different calling patterns depending on whether the method is dynamic, static, or protocol-based.

```mermaid
flowchart TD
    subgraph "Swift Method Dispatch Mechanisms"
        DIRECT["Direct Dispatch"] --- STATIC["Static/Final Methods"]
        TABLE["Table Dispatch"] --- CLASS["Class Methods"]
        TABLE --- PROTOCOL["Protocol Methods"]
        MESSAGE["Message Dispatch"] --- OBJC["@objc Methods"]
        MESSAGE --- DYNAMIC["dynamic Methods"]
    end
    
    subgraph "Assembly Patterns"
        DIRECT_ASM["Direct call (BL symbol)"] --- DIRECT
        VTABLE["vtable lookup + call"] --- TABLE
        MSG_SEND["objc_msgSend call"] --- MESSAGE
    end
```

### Control Flow Structures

#### Conditional Statements (if/else)

```mermaid
flowchart TD
    subgraph "if-else Structure"
        CMP["CMP X0, #0"] --> COND["B.condition else_label"]
        COND --> THEN["// Then block instructions"]
        THEN --> JMP["B end_if"]
        COND --> ELSE["else_label: // Else block"]
        ELSE --> END["end_if: // Continue"]
        JMP --> END
    end
```

#### Loops

```mermaid
flowchart TD
    subgraph "Loop Structure"
        INIT["// Initialize counter"] --> START["loop_start:"]
        START --> CMP["// Compare counter with limit"]
        CMP --> COND["B.condition loop_end"]
        COND --> BODY["// Loop body"]
        BODY --> INCR["// Increment counter"]
        INCR --> JMP["B loop_start"]
        COND --> END["loop_end:"]
        JMP --> START
    end
```

## Advanced Analysis Techniques

### Memory Access Patterns

```mermaid
flowchart TD
    subgraph "Memory Access Patterns"
        GLOBAL["Global Variables"] --- ADRP["ADRP + ADD pattern"]
        STACK["Stack Variables"] --- SP_OFF["[SP, #offset]"]
        HEAP["Heap Objects"] --- REG_OFF["[Xn, #offset]"]
        STRUCT["Struct Fields"] --- MEM_OFF["Load/store with offset"]
    end
```

For example, accessing instance variables in objects typically uses register-plus-offset addressing:

```
LDR X1, [X0, #0x10]  // Load ivar at offset 0x10 from object in X0
```

### String References

String literals appear as specific patterns in ARM assembly:

```mermaid
flowchart LR
    subgraph "String Reference Pattern"
        ADRP["ADRP Xn, page_ref"] --> ADD["ADD Xn, Xn, #offset"]
        ADD --> LDR["Optional: LDR Xn, [Xn]"]
    end
```

This pattern loads the address of a string constant into a register, often followed by using it as an argument to functions like `NSLog` or for `NSString` initialization.

## Tools for ARM Assembly Analysis

Several tools assist in ARM assembly analysis during iOS reverse engineering:

| Tool | Primary Use | Key Features for ARM Analysis |
|------|------------|-------------------------------|
| IDA Pro | Static analysis | ARM64 disassembly, pseudocode generation |
| Hopper | Static analysis | Visual control flow graphs, cross-references |
| Ghidra | Static analysis | Decompiler, extensible scripting |
| LLDB | Dynamic analysis | Register state inspection, memory viewing |
| Frida | Dynamic analysis | Runtime function hooking, JavaScript API |

## Methodical Approach to ARM Assembly Analysis

A structured approach to ARM assembly analysis in iOS reverse engineering includes:

```mermaid
flowchart TD
    START["Identify Entry Points"] --> STRINGS["Locate Key String References"]
    STRINGS --> FUNCS["Map Function Boundaries"]
    FUNCS --> CALLS["Identify Method/Function Calls"]
    CALLS --> CFG["Generate Control Flow Graphs"]
    CFG --> DATA["Analyze Data Flow"]
    DATA --> OBJC["Connect to Objective-C Classes"]
    OBJC --> DOC["Document Findings"]
```

1. **Identify entry points**: Find `main`, `UIApplicationMain`, or app delegate methods
2. **Locate key string references**: Search for diagnostic messages, class names, or UI text
3. **Map function boundaries**: Use prologue/epilogue patterns to identify function scope
4. **Identify method/function calls**: Recognize Objective-C message sends or Swift method calls
5. **Analyze control flow**: Track conditional branches and loops
6. **Analyze data flow**: Follow register values and memory operations
7. **Connect assembly to high-level constructs**: Link assembly patterns to Objective-C classes and methods

## Common Challenges

### ARM64 ABI Subtleties

The ARM64 Architecture Procedure Call Standard (AAPCS64) includes several subtleties:

- Variadic arguments require preparation on stack
- Structures may be passed in registers or on stack depending on size
- Floating point values use separate registers (V0-V31)
- Return values larger than 128 bits require caller-allocated memory

### Obfuscation Techniques

iOS applications may employ various obfuscation techniques that complicate ARM assembly analysis:

- Control flow flattening
- Instruction substitution
- String encryption
- Dynamic code loading
- Anti-debugging measures

Recognizing these patterns is crucial for effective reverse engineering.

## From ARM Assembly to Application Logic

The ultimate goal of ARM assembly analysis is to reconstruct application logic, security mechanisms, and data flows.

```mermaid
flowchart LR
    subgraph "Analysis Levels"
        INSTR["Instruction Level"] --> FUNC["Function Level"]
        FUNC --> MODULE["Module Level"]
        MODULE --> APP["Application Level"]
    end
    
    subgraph "Practical Outcomes"
        SEC["Security Mechanisms"] --> AUTH["Authentication Logic"]
        SEC --> CRYPTO["Cryptographic Implementations"]
        SEC --> CHECKS["Integrity Checks"]
        PROTO["Communication Protocols"] --> API["API Interactions"]
        PROTO --> DATA["Data Formats"]
    end
```

By systematically analyzing ARM assembly, reverse engineers can gain deep insights into iOS application behavior, security implementations, and potential vulnerabilities.

Sources: This document was created based on general knowledge of ARM64 assembly in iOS reverse engineering, as no specific source files were provided.

---

