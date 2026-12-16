<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Keygenning 1 Task · fetched 2026-11-16 -->

# Keygenning 1 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/hello_world/samples/hello_world.armv7](tasks/hello_world/samples/hello_world.armv7)
- [tasks/keygenning_1/samples/keygenning.armv7](tasks/keygenning_1/samples/keygenning.armv7)
- [tasks/keygenning_1/task.md](tasks/keygenning_1/task.md)

</details>



## Purpose and Scope

This page documents the Keygenning 1 task, which introduces students to serial key generation through reverse engineering. Students learn to analyze runtime license validation algorithms, understand their mathematical or logical properties, and implement equivalent key generators (keygens). This task focuses on basic serial validation schemes that verify username/serial pairs without relying on hardcoded values.

For simpler license validation based on hardcoded serials, see [License Check Task](#4.2.1). For more complex keygen development involving salts and encoding, see [Keygenning 2 Task](#4.3.2).

**Sources:** [tasks/keygenning_1/task.md:1-14]()

## Task Overview

The Keygenning 1 task provides a binary executable that validates username/serial pairs using a runtime algorithm. Unlike hardcoded serial checks, this validation computes whether a given serial is mathematically or logically valid for a specific username. Students must reverse engineer this validation function and write a keygen that can generate valid serials for any username.

The task follows a progression from behavioral analysis (testing the binary with sample inputs) to static analysis (understanding the validation algorithm through disassembly/decompilation) to synthesis (implementing a keygen that replicates the algorithm's logic).

**Sources:** [tasks/keygenning_1/task.md:1-14]()

## Task Structure

```mermaid
graph TD
    TaskDir["tasks/keygenning_1/"]
    TaskMd["task.md<br/>Task Instructions"]
    SamplesDir["samples/"]
    Binary["keygenning_1<br/>AArch64 Binary"]
    BinaryArmv7["keygenning_1.armv7<br/>ARMv7 Binary"]
    
    TaskDir --> TaskMd
    TaskDir --> SamplesDir
    SamplesDir --> Binary
    SamplesDir --> BinaryArmv7
    
    TaskMd -.->|"Describes"| Binary
    TaskMd -.->|"Binary Ninja Free Compatible"| BinaryArmv7
```

**Task Directory Components:**

| Component | Purpose |
|-----------|---------|
| `task.md` | Task instructions and objectives |
| `samples/keygenning_1` | Main AArch64 executable for analysis |
| `samples/keygenning_1.armv7` | ARMv7 version for Binary Ninja Free users |

**Sources:** [tasks/keygenning_1/task.md:1-14]()

## Task Objectives

```mermaid
graph LR
    Obj1["1. Behavioral<br/>Analysis"]
    Obj2["2. Reverse<br/>Engineering"]
    Obj3["3. Target<br/>Serial"]
    Obj4["4. Keygen<br/>Implementation"]
    Obj5["5. Verification"]
    
    Obj1 --> Obj2
    Obj2 --> Obj3
    Obj3 --> Obj4
    Obj4 --> Obj5
```

**Objective Breakdown:**

1. **Behavioral Analysis**: Execute the binary with various username/serial combinations to observe validation behavior and output messages
2. **Reverse Engineering**: Use Ghidra or Binary Ninja to disassemble and decompile the binary, identifying the validation function and algorithm
3. **Target Serial**: Find a valid serial specifically for the username "procracker" by analyzing the validation logic
4. **Keygen Implementation**: Write a standalone program (recommended: Python) that implements the validation algorithm to generate valid serials
5. **Verification**: Test the keygen-generated serials with the original binary to confirm "License accepted!" output

**Sources:** [tasks/keygenning_1/task.md:6-14]()

## Analysis Workflow

```mermaid
flowchart TD
    Start["Start Task"]
    Run["Run Binary<br/>./keygenning_1 &lt;username&gt; &lt;serial&gt;"]
    Observe["Observe Output<br/>'License accepted!' or rejection"]
    LoadTool["Load Binary in<br/>Ghidra/Binary Ninja"]
    FindMain["Locate main() function"]
    FindValidation["Identify validation function"]
    AnalyzeAlgo["Analyze algorithm:<br/>- Input processing<br/>- Computations<br/>- Comparison logic"]
    ExtractLogic["Extract validation logic"]
    TestSerial["Test serial for 'procracker'"]
    WriteKeygen["Implement keygen"]
    Verify["Verify with binary"]
    Complete["Task Complete"]
    
    Start --> Run
    Run --> Observe
    Observe --> LoadTool
    LoadTool --> FindMain
    FindMain --> FindValidation
    FindValidation --> AnalyzeAlgo
    AnalyzeAlgo --> ExtractLogic
    ExtractLogic --> TestSerial
    TestSerial --> WriteKeygen
    WriteKeygen --> Verify
    Verify --> Complete
```

**Sources:** [tasks/keygenning_1/task.md:6-14]()

## Binary Execution and Behavioral Analysis

### Execution Format

The binary accepts command-line arguments in the following format:

```
./keygenning_1 <username> <serial>
```

Students should test multiple username/serial combinations to understand the validation behavior:
- Different usernames with the same serial
- Same username with different serials
- Various input lengths and character types

### Expected Output Patterns

| Condition | Output |
|-----------|--------|
| Valid serial for username | `License accepted!` |
| Invalid serial | Error message or rejection notice |
| Invalid arguments | Usage message |

**Sources:** [tasks/keygenning_1/task.md:6]()

## Reverse Engineering Process

```mermaid
graph TB
    Binary["keygenning_1 Binary"]
    Tool["Ghidra or Binary Ninja"]
    MainFunc["main() function"]
    ArgParsing["Argument parsing"]
    ValidationFunc["Validation function"]
    Algorithm["Serial validation algorithm"]
    
    Binary -->|"Load into"| Tool
    Tool -->|"Analyze"| MainFunc
    MainFunc -->|"Calls"| ArgParsing
    ArgParsing -->|"Passes to"| ValidationFunc
    ValidationFunc -->|"Implements"| Algorithm
    
    Algorithm -->|"Inputs"| Username["Username string"]
    Algorithm -->|"Inputs"| Serial["Serial string"]
    Algorithm -->|"Outputs"| Result["Boolean result"]
```

### Analysis Steps

**1. Load Binary in Analysis Tool**

For Ghidra users:
- Import the AArch64 binary
- Allow auto-analysis to complete
- Navigate to the symbol tree to find `main`

For Binary Ninja Free users:
- Use the `.armv7` variant (AArch64 not supported in free version)
- Load the binary and let analysis complete
- Locate the `main` function in the symbol list

**2. Locate Validation Logic**

The validation function typically exhibits these characteristics:
- Called from `main()` after argument parsing
- Takes two string parameters (username and serial)
- Returns an integer/boolean result
- Contains comparison operations or mathematical computations

**3. Analyze Algorithm Components**

Key elements to identify:
- String processing operations (length checks, character iteration)
- Mathematical operations (addition, multiplication, modulo)
- Comparison logic (equality checks, threshold comparisons)
- Return values indicating success/failure

**Sources:** [tasks/keygenning_1/task.md:8]()

## Target Serial Discovery

Once the validation algorithm is understood, students must manually compute a valid serial for the username "procracker":

1. Trace through the decompiled validation function
2. Apply the algorithm's logic to the input "procracker"
3. Calculate the expected serial value
4. Test the computed serial with the binary

This step verifies understanding of the algorithm before implementing the keygen.

**Sources:** [tasks/keygenning_1/task.md:10]()

## Keygen Implementation

```mermaid
flowchart LR
    ValidAlgo["Reverse-engineered<br/>Validation Algorithm"]
    KeygenAlgo["Keygen Algorithm<br/>(Inverse or Equivalent)"]
    Input["Username Input"]
    Output["Generated Serial"]
    
    ValidAlgo -.->|"Understand and replicate"| KeygenAlgo
    Input --> KeygenAlgo
    KeygenAlgo --> Output
    Output -.->|"Validate with"| ValidAlgo
```

### Keygen Structure

A typical keygen implementation follows this pattern:

**Input Processing:**
- Accept username as command-line argument or interactive input
- Validate input format if necessary

**Algorithm Implementation:**
- Replicate the validation logic identified during reverse engineering
- Implement any required mathematical operations or string manipulations
- Generate serial that satisfies validation conditions

**Output:**
- Print the generated serial
- Format output for easy copy/paste into binary test

### Recommended Implementation Language

Python is recommended for keygen development due to:
- Simple string manipulation
- Built-in mathematical operations
- Easy command-line argument handling
- Rapid prototyping and testing

**Sources:** [tasks/keygenning_1/task.md:12]()

## Verification Process

```mermaid
sequenceDiagram
    participant Student
    participant Keygen as Keygen Program
    participant Binary as keygenning_1 Binary
    
    Student->>Keygen: Execute with username
    Keygen->>Keygen: Apply algorithm
    Keygen->>Student: Output serial
    Student->>Binary: ./keygenning_1 username serial
    Binary->>Binary: Validate serial
    Binary->>Student: "License accepted!" or error
    
    alt Success
        Student->>Student: Task complete
    else Failure
        Student->>Keygen: Debug algorithm
        Keygen->>Keygen: Fix implementation
    end
```

### Verification Steps

1. **Generate Serial**: Run keygen with test username
2. **Test with Binary**: Execute original binary with generated username/serial pair
3. **Confirm Output**: Verify "License accepted!" message appears
4. **Test Multiple Users**: Generate serials for different usernames to ensure correctness
5. **Verify "procracker"**: Specifically test the required target username

### Success Criteria

The task is complete when:
- Keygen produces valid serials for arbitrary usernames
- Generated serial for "procracker" passes validation
- Binary outputs "License accepted!" consistently
- Keygen algorithm demonstrably replicates validation logic

**Sources:** [tasks/keygenning_1/task.md:14]()

## Common Validation Algorithm Patterns

While the specific algorithm varies by binary, common patterns in basic keygenning tasks include:

| Pattern | Description | Example |
|---------|-------------|---------|
| Checksum | Sum of character values modulo constant | `sum(ord(c) for c in username) % 1000` |
| XOR chain | XOR operations across username bytes | `reduce(lambda a,b: a^b, username.encode())` |
| Simple hash | Basic hashing function | `hash(username) & 0xFFFF` |
| Length-based | Serial derived from username length | `len(username) * magic_constant` |
| Character mapping | Position-based character transformations | `sum(ord(c) * i for i,c in enumerate(username))` |

**Note:** The actual algorithm in this task must be determined through reverse engineering.

**Sources:** [tasks/keygenning_1/task.md:3]()

## Tool Compatibility

```mermaid
graph TB
    subgraph "Binary Variants"
        AArch64["keygenning_1<br/>(AArch64)"]
        ARMv7["keygenning_1.armv7<br/>(ARMv7)"]
    end
    
    subgraph "Analysis Tools"
        Ghidra["Ghidra<br/>(Free)"]
        BNFull["Binary Ninja<br/>(Licensed)"]
        BNFree["Binary Ninja Free"]
    end
    
    subgraph "Execution Environment"
        Docker["Docker Container<br/>(ARM64 emulation)"]
    end
    
    AArch64 -.->|"Supported"| Ghidra
    AArch64 -.->|"Supported"| BNFull
    AArch64 -.->|"Not supported"| BNFree
    
    ARMv7 -.->|"Supported"| Ghidra
    ARMv7 -.->|"Supported"| BNFull
    ARMv7 -.->|"Supported"| BNFree
    
    AArch64 -->|"Execute in"| Docker
    ARMv7 -->|"Execute in"| Docker
```

### Tool Selection Guide

**For Ghidra users:**
- Use the AArch64 binary (better architecture support)
- Full decompilation capabilities available

**For Binary Ninja Licensed users:**
- Use the AArch64 binary
- Access to all features and architectures

**For Binary Ninja Free users:**
- **Must use the `.armv7` binary** (AArch64 not supported in free version)
- Limited to ARMv7 architecture analysis
- Basic decompilation available

**Sources:** [tasks/keygenning_1/task.md:8]()

## Learning Outcomes

Upon completing this task, students will have demonstrated:

1. **Dynamic Analysis Skills**: Ability to test binary behavior through systematic input variation
2. **Static Analysis Skills**: Proficiency in using disassemblers/decompilers to understand binary logic
3. **Algorithm Reconstruction**: Capability to extract and document validation algorithms from compiled code
4. **Code Synthesis**: Ability to implement equivalent algorithms in high-level languages
5. **Verification Methodology**: Understanding of how to validate reverse-engineered logic against original binary

This task serves as a foundation for more complex keygenning challenges that involve cryptographic operations, anti-debugging measures, and obfuscated validation logic.

**Sources:** [tasks/keygenning_1/task.md:1-14]()

---

