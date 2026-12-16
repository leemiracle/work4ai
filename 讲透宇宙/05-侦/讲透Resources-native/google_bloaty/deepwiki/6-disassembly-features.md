<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 6 Disassembly Features · fetched 2026-11-16 -->

# Disassembly Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.cc](src/bloaty.cc)
- [src/disassemble.cc](src/disassemble.cc)

</details>



This document describes the disassembly capabilities in Bloaty McBloatface, which allow users to view the machine code instructions of specific functions in a binary file. These features help users analyze the assembly code that contributes to binary size and understand the low-level implementation details of their programs.

## Overview

Bloaty's disassembly feature provides the ability to:

1. Disassemble a specific function by name using the `--disassemble` flag
2. Display assembly instructions with their addresses and byte representations
3. Generate readable assembly output with local labels for branch targets
4. Map cross-references to other functions when possible

The disassembly functionality is built on top of the [Capstone](https://www.capstone-engine.org/) disassembly framework, which supports multiple architectures including x86, ARM, MIPS, and more.

Sources: [src/disassemble.cc:135-226]()

## Architecture and Components

Bloaty's disassembly system consists of the following main components:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["CLI Parser"]
        DisassembleFlag["--disassemble=FUNCTION Option"]
    end

    subgraph "Core Components"
        BloatyObj["Bloaty Object"]
        DisassembleFunction["DisassembleFunction"]
        DisassemblyInfo["DisassemblyInfo Struct"]
    end

    subgraph "Disassembly Engine"
        Capstone["Capstone Engine"]
        DisassembleFn["DisassembleFunction()"]
        FindRefs["DisassembleFindReferences()"]
        JumpTargets["TryGetJumpTarget()"]
    end

    subgraph "Output"
        RollupOutput["RollupOutput"]
        disassembly["disassembly_ string"]
    end

    CLI --> DisassembleFlag
    DisassembleFlag --> BloatyObj
    BloatyObj --> DisassembleFunction
    DisassembleFunction --> DisassembleFn
    DisassemblyInfo --> DisassembleFn
    DisassembleFn --> Capstone
    DisassembleFn --> JumpTargets
    FindRefs --> Capstone
    DisassembleFn --> disassembly
    disassembly --> RollupOutput
```

Sources: [src/bloaty.cc:1951-1964](), [src/disassemble.cc:135-226]()

### Key Components

1. **DisassemblyInfo Structure**: Contains the information needed for disassembly:
   - Function text (machine code bytes)
   - Architecture (e.g., x86, ARM)
   - Mode (e.g., 32-bit, 64-bit)
   - Start address of the function
   - Symbol map for cross-reference resolution

2. **Core Disassembly Functions**:
   - `DisassembleFunction`: Main function that performs disassembly of a function
   - `DisassembleFindReferences`: Finds cross-references in the disassembled code
   - `TryGetJumpTarget`: Identifies jump targets in assembly instructions

3. **Integration with Bloaty**:
   - `Bloaty::DisassembleFunction`: Method that locates and disassembles a requested function

Sources: [src/disassemble.cc:43-94](), [src/disassemble.cc:96-133](), [src/bloaty.cc:1951-1964]()

## Disassembly Process

The disassembly process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant Bloaty as "Bloaty Object"
    participant ObjFile as "Object File"
    participant Disasm as "DisassembleFunction"
    participant Capstone as "Capstone Engine"

    User->>CLI: --disassemble=<function>
    CLI->>Bloaty: DisassembleFunction(function, options)
    loop For each input file
        Bloaty->>ObjFile: GetDisassemblyInfo(function)
        ObjFile-->>Bloaty: DisassemblyInfo
        alt Found function
            Bloaty->>Disasm: DisassembleFunction(info)
            Disasm->>Capstone: Initialize(arch, mode)
            Disasm->>Capstone: Disassemble(text, address)
            Capstone-->>Disasm: Instruction List
            Disasm->>Disasm: Process Jump Targets
            Disasm->>Disasm: Format Output
            Disasm-->>Bloaty: Disassembly Text
            Bloaty->>Bloaty: output.SetDisassembly(text)
            Bloaty-->>CLI: Success
        end
    end
    CLI-->>User: Display Disassembly
```

Sources: [src/bloaty.cc:1951-1964](), [src/disassemble.cc:135-226]()

### Detailed Steps

1. **Function Lookup**:
   - User specifies a function name with `--disassemble=FUNCTION`
   - Bloaty searches for this function in all input files
   - If found, it extracts the function's bytes, address, and architecture information

2. **Disassembly Generation**:
   - Initializes the Capstone disassembly engine with the appropriate architecture and mode
   - Disassembles the function's machine code bytes
   - Identifies local jump targets within the function
   - Assigns numerical labels to these jump targets

3. **Output Formatting**:
   - Cleans up the assembly output for better readability (removing unnecessary prefixes)
   - Formats instructions with labels, mnemonics, and operands
   - Replaces memory addresses with symbol names when possible

4. **Result Presentation**:
   - The disassembled function is added to the `RollupOutput` object
   - The command-line interface displays the disassembly

Sources: [src/disassemble.cc:135-226](), [src/bloaty.cc:707-709]()

## Assembly Output Format

The disassembly output is formatted as follows:

```
 Label Mnemonic Operands
     0: mov      rax,rsp
        sub      rsp,0x10
        mov      QWORD[rsp],rbx
        lea      rbx,[rip+0x374f5]
     >1: call     _ZN6google8protobuf2io24ZeroCopyOutputStreamImpl5FlushEv
        mov      rbx,QWORD[rsp]
        add      rsp,0x10
        ret
```

Key features of the output format:

- Local labels for jump targets (e.g., `0:`, `>1:`)
- Cleaned up mnemonics and operands for better readability
- Jump targets are displayed as either local labels or function names
- Arrow indicators (`>` or `<`) show forward/backward jumps to local labels

Sources: [src/disassemble.cc:174-221]()

## Command-Line Usage

To use the disassembly feature, specify the function to disassemble with the `--disassemble` flag:

```
bloaty --disassemble=function_name binary_file
```

For example:
```
bloaty --disassemble=main my_program
```

This command will search for the function named "main" in the binary file "my_program" and display its disassembly.

Sources: [src/bloaty.cc:1987-1988](), [src/bloaty.cc:2174-2176]()

## Architecture Support

Bloaty's disassembly supports multiple architectures through the Capstone engine. While the code is designed to work with various architectures, some features are architecture-specific:

| Architecture | Support Level | Notes |
|--------------|--------------|-------|
| x86/x86-64   | Full         | Special handling for LEA and NOP instructions |
| ARM          | Basic        | Supported through Capstone |
| MIPS         | Basic        | Supported through Capstone |
| Others       | Basic        | Basic disassembly supported |

Additionally, the `DisassembleFindReferences` function that analyzes code for cross-references is currently limited to x86 architectures only.

Sources: [src/disassemble.cc:44-46](), [src/disassemble.cc:183-196]()

## Implementation Details

### Jump Target Detection

The `TryGetJumpTarget` function detects jump instructions and extracts their target addresses:

```mermaid
flowchart TD
    start["TryGetJumpTarget()"]
    checkArch["Check Architecture"]
    checkX86["Handle x86 Instructions"]
    checkJump["Is Jump/Call?"]
    checkOp["Is Immediate Operand?"]
    getTarget["Extract Target Address"]
    returnTrue["Return true"]
    returnFalse["Return false"]

    start --> checkArch
    checkArch --> checkX86
    checkX86 --> checkJump
    checkJump -->|"Yes"| checkOp
    checkJump -->|"No"| returnFalse
    checkOp -->|"Yes"| getTarget
    checkOp -->|"No"| returnFalse
    getTarget --> returnTrue
```

The function handles specific instruction types for each architecture:
- For x86: JAE, JA, JBE, JB, JCXZ, JECXZ, JE, JGE, JG, JLE, JL, JMP, JNE, JNO, JNP, JNS, JO, JP, JS, CALL

Sources: [src/disassemble.cc:96-133]()

### Assembly Formatting

The disassembly formatting process improves the readability of assembly code by:

1. Removing unnecessary prefixes (e.g., "word ptr")
2. Converting size prefixes to uppercase (e.g., "qword ptr" → "QWORD")
3. Removing spaces from operands
4. Creating local labels for jump targets
5. Resolving function references when possible

Sources: [src/disassemble.cc:183-196](), [src/disassemble.cc:198-218]()

## Limitations

1. **Experimental Status**: The disassembly feature is marked as experimental in the Bloaty command-line help
2. **Limited Architecture-Specific Features**: While basic disassembly works on all architectures supported by Capstone, some optimizations (like reference finding) only work on x86
3. **No Control Flow Visualization**: The disassembly shows instructions linearly without visual representation of control flow
4. **Function Identification**: Relies on symbol tables to locate functions, which may not be available in stripped binaries
5. **Cross-Reference Finding**: The `DisassembleFindReferences` function is currently limited to x86 and primarily detects RIP-relative addressing

Sources: [src/disassemble.cc:44-46](), [src/bloaty.cc:1987-1988]()

## Integration with Size Analysis

The disassembly feature complements Bloaty's size analysis capabilities by allowing users to:

1. Identify specific functions that contribute significantly to binary size
2. Analyze the implementation details of these functions 
3. Understand how compiler optimizations affect code size
4. Find potential size optimization opportunities at the assembly level

When used with Bloaty's size analysis features, disassembly provides a deeper understanding of what's contributing to binary size.

Sources: [src/bloaty.cc:1951-1964](), [src/bloaty.cc:2323-2326]()

---

