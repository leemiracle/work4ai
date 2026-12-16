<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 5 Instruction Relocation · fetched 2026-11-16 -->

# Instruction Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc](source/InstructionRelocation/arm64/InstructionRelocationARM64.cc)
- [source/InstructionRelocation/x86/InstructionRelocationX86.cc](source/InstructionRelocation/x86/InstructionRelocationX86.cc)
- [source/InterceptRouting/InterceptRouting.h](source/InterceptRouting/InterceptRouting.h)
- [tests/test_insn_relo_arm64.cpp](tests/test_insn_relo_arm64.cpp)

</details>



## Purpose and Scope

The Instruction Relocation system in Dobby is responsible for analyzing and modifying instructions when they are moved from one memory location to another while preserving their original behavior. This is a critical component of the function hooking process, as it ensures that instructions from the original function can be executed correctly after being copied to a different location.

This system specifically handles position-dependent instructions (such as branches and PC-relative addressing) that would break if simply copied verbatim. For related components, see [InterceptRouting System](#2.1) which uses the instruction relocation mechanism during hook setup.

Sources: [source/InterceptRouting/InterceptRouting.h:86-109](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Position in Dobby Architecture

```mermaid
graph TD
    A["InterceptRouting"] -->|"uses"| B["Instruction Relocation"]
    C["DobbyHook API"] -->|"calls"| A
    
    subgraph "Instruction Relocation"
        B -->|"architecture-specific"| D["ARM/ARM64 Relocation"]
        B -->|"architecture-specific"| E["x86/x64 Relocation"]
        
        D -->|"handles"| F["Branch Instructions"]
        D -->|"handles"| G["PC-relative Loads"]
        D -->|"handles"| H["Address Generation"]
        
        E -->|"handles"| I["IP-relative References"]
    end
    
    B -->|"produces"| J["Relocated Code Block"]
    A -->|"uses"| J
```

Sources: [source/InterceptRouting/InterceptRouting.h:4-6](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Relocation Process

```mermaid
sequenceDiagram
    participant IR as "InterceptRouting"
    participant Relo as "InstructionRelocation"
    participant Arch as "Architecture-specific Handler"
    
    IR->>Relo: GenRelocateCodeAndBranch(buffer, origin, relocated)
    Relo->>Arch: Create relocation context
    
    loop For each instruction
        Arch->>Arch: Analyze instruction type
        
        alt Position-independent instruction
            Arch->>Arch: Copy instruction
        else Branch instruction
            Arch->>Arch: Replace with absolute jump
        else PC-relative load
            Arch->>Arch: Replace with absolute address load
        else PC-relative address
            Arch->>Arch: Replace with absolute address
        end
    end
    
    alt Branch parameter true
        Arch->>Arch: Add branch to original code
    end
    
    Arch->>Relo: Return relocated code block
    Relo->>IR: Return relocated code block
```

Sources: [source/InterceptRouting/InterceptRouting.h:84-109](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:164-334]()

## Core Components

The Instruction Relocation system consists of several key components:

1. **Relocation Context (`relo_ctx_t`)**: Maintains state during the relocation process, tracking:
   - Original code block address and size
   - Relocated code buffer
   - Current instruction positions
   
2. **Relocation Functions**:
   - `GenRelocateCode`: Relocates code without adding a final branch
   - `GenRelocateCodeAndBranch`: Relocates code and adds a branch back to the original code

3. **Architecture-specific Analyzers**: Identify position-dependent instructions and determine how to handle them

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:110-162](), [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:336-344]()

## Architecture-Specific Implementation

Dobby's Instruction Relocation system has specialized implementations for different CPU architectures, with the most complex being ARM64 due to its extensive use of PC-relative addressing.

### ARM64 Implementation

The ARM64 implementation must handle several types of position-dependent instructions:

| Instruction Type | Description | Handling Method |
|------------------|-------------|----------------|
| B/BL | Branch/Branch with Link | Replace with load of absolute address + indirect branch |
| LDR literal | Load from literal pool | Replace with load of absolute address + memory load |
| ADR/ADRP | Address generation | Replace with move of absolute address |
| B.cond | Conditional branch | Invert condition, branch around absolute jump code |
| CBZ/CBNZ | Compare and branch | Invert condition, branch around absolute jump code |
| TBZ/TBNZ | Test bit and branch | Invert condition, branch around absolute jump code |

For example, a branch instruction like:
```
B label  ; branch to PC + offset
```

Is replaced with something like:
```
LDR x16, =absolute_address  ; Load absolute address
BR x16                      ; Branch to absolute address
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:167-334](), [tests/test_insn_relo_arm64.cpp:43-97]()

### x86 Implementation

The x86 implementation handles a different set of position-dependent instructions:

- Near jumps and calls (relative to instruction pointer)
- RIP-relative addressing (x86-64 only)

The implementation uses a decoder to identify these instructions and replace them with absolute versions when needed.

Sources: [source/InstructionRelocation/x86/InstructionRelocationX86.cc:16-80]()

## Relocation Workflow Example

```mermaid
graph TD
    subgraph "Original Code"
        A["B label"] -->|"PC+offset"| B["label:"]
    end
    
    subgraph "Relocation Process"
        C["Analyze 'B label'"] -->|"identify as branch"| D["Replace with absolute jump"]
    end
    
    subgraph "Relocated Code"
        E["LDR x16, =absolute_addr"] --> F["BR x16"]
    end
    
    A -->|"relocated"| C
    D -->|"produces"| E
    B -->|"address captured"| D
```

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:178-191]()

## Integration with Function Hooking

When Dobby hooks a function, the following sequence occurs involving Instruction Relocation:

1. A fixed number of bytes are taken from the target function's prologue
2. These bytes are analyzed and relocated to a trampoline area
3. The original bytes are replaced with a jump to the hook function
4. The hook function can call the original function by jumping to the relocated code

This is achieved by the `InterceptRouting::GenerateRelocatedCode` method, which:

1. Calls `GenRelocateCodeAndBranch` to relocate the code
2. Stores the relocated code block for later use
3. Sets up the execution flow between the hook, original, and relocated code

Sources: [source/InterceptRouting/InterceptRouting.h:84-109]()

## Instruction Detection Utilities

ARM64 instruction analysis relies on several helper functions to identify instruction types:

```
inst_is_b_bl          - Identifies branch instructions
inst_is_ldr_literal   - Identifies literal loads
inst_is_adr          - Identifies address generation instructions
inst_is_adrp         - Identifies page address generation instructions
inst_is_b_cond       - Identifies conditional branches
inst_is_compare_b    - Identifies compare and branch instructions
inst_is_test_b       - Identifies test and branch instructions
```

These functions examine the instruction's bit patterns to determine its type and thus how it should be handled during relocation.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:82-108]()

## Challenges and Considerations

1. **Architecture-specific intricacies**: Each architecture has unique instruction formats and addressing modes that require specialized handling.

2. **Code size expansion**: Relocated code is often larger than the original, as position-dependent instructions may need to be replaced with multiple instructions.

3. **Register usage**: The relocation process needs temporary registers to perform operations, which must be chosen carefully to avoid conflicts.

4. **Memory management**: Relocated code blocks need to be allocated in executable memory regions, which has security implications.

Sources: [source/InstructionRelocation/arm64/InstructionRelocationARM64.cc:164-334](), [source/InstructionRelocation/x86/InstructionRelocationX86.cc:16-70]()

## Conclusion

The Instruction Relocation system is a critical foundation for Dobby's function hooking capabilities. By correctly handling position-dependent instructions, it ensures that original code can be safely moved and executed from different memory locations, which is essential for non-intrusive hooking and instrumentation.

---

