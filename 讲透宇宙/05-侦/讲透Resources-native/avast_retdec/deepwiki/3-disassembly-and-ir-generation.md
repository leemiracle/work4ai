<!-- source: DeepWiki mcp.deepwiki.com · repo avast/retdec · page 3 Disassembly and IR Generation · fetched 2026-11-16 -->

# Disassembly and IR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/retdec/bin2llvmir/analyses/symbolic_tree.h](include/retdec/bin2llvmir/analyses/symbolic_tree.h)
- [include/retdec/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.h](include/retdec/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.h)
- [include/retdec/bin2llvmir/optimizations/decoder/decoder.h](include/retdec/bin2llvmir/optimizations/decoder/decoder.h)
- [src/bin2llvmir/analyses/symbolic_tree.cpp](src/bin2llvmir/analyses/symbolic_tree.cpp)
- [src/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.cpp](src/bin2llvmir/optimizations/cond_branch_opt/cond_branch_opt.cpp)
- [src/bin2llvmir/optimizations/decoder/decoder.cpp](src/bin2llvmir/optimizations/decoder/decoder.cpp)
- [src/bin2llvmir/optimizations/decoder/ir_modifications.cpp](src/bin2llvmir/optimizations/decoder/ir_modifications.cpp)
- [src/bin2llvmir/optimizations/decoder/mips.cpp](src/bin2llvmir/optimizations/decoder/mips.cpp)
- [src/bin2llvmir/optimizations/dump_module/dump_module.cpp](src/bin2llvmir/optimizations/dump_module/dump_module.cpp)

</details>



This page documents the RetDec subsystems responsible for translating binary machine code into LLVM Intermediate Representation (IR). This is a central stage in the decompilation pipeline, bridging the gap between raw binary instructions and the structured IR used for further analysis and high-level code generation.

For information about subsequent optimization passes, see [LLVM IR Optimization](#4). For high-level code generation, see [High-Level Code Generation](#5).

---

## System Overview

The disassembly and IR generation system is responsible for:

- Decoding binary machine code instructions using Capstone
- Translating instructions into LLVM IR using architecture-specific translators
- Recovering control flow structures (functions, basic blocks, branches)
- Mapping machine registers to LLVM variables

### System-to-Code Mapping Diagram

**Diagram: Disassembly and IR Generation System and Code Entities**

```mermaid
flowchart TD
    subgraph "DisassemblyAndIRGeneration"
        FileFormatInfo["FileFormat, FileImage, Config"]:::code
        Decoder["Decoder (retdec::bin2llvmir::Decoder)"]:::code
        Capstone2LlvmIr["Capstone2LlvmIrTranslator"]:::code
        SymbolicTree["SymbolicTree"]:::code
        JumpTargets["JumpTargets"]:::code
        IRBuilder["llvm::IRBuilder"]:::code
        OutputIR["LLVM IR (llvm::Module)"]:::code
    end
    FileFormatInfo --> Decoder
    Decoder --> Capstone2LlvmIr
    Decoder --> JumpTargets
    Decoder --> SymbolicTree
    Capstone2LlvmIr --> IRBuilder
    Decoder --> OutputIR
    SymbolicTree --> Decoder
    JumpTargets --> Decoder
    OutputIR -->|input to| IROptimization["IR Optimization Passes"]:::code

    classDef code fontStyle:italic
```

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h](),  
[src/bin2llvmir/analyses/symbolic_tree.cpp](),  
[include/retdec/bin2llvmir/analyses/symbolic_tree.h]()


## Decoding Process

The decoding process is managed by the `Decoder` class (`retdec::bin2llvmir::Decoder`), which is implemented as an LLVM `ModulePass`. The process consists of the following main phases:

1. Initialization of the translation environment, Capstone translator, and architecture-specific settings
2. Identification and queuing of entry points and jump targets
3. Iterative decoding of instructions, starting from queued targets
4. Construction of functions and basic blocks based on control flow
5. Resolution of pseudo-calls and pattern recognition

**Diagram: Decoder Main Control Flow**

```mermaid
flowchart TD
    subgraph "Decoder::run()"
        Init["initTranslator(), initEnvironment(), initRanges(), initJumpTargets()"]:::code
        Decode["decode()"]:::code
        Resolve["resolvePseudoCalls()"]:::code
        Pattern["patternsRecognize()"]:::code
        Finalize["finalizePseudoCalls()"]:::code
        Init --> Decode --> Resolve --> Pattern --> Finalize
    end

    subgraph "Decoder::decode()"
        GetTarget["getJumpTarget()"]:::code
        DecodeTarget["decodeJumpTarget()"]:::code
        GetTarget --> DecodeTarget
        DecodeTarget --> GetTarget
    end
```

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:98-142](),  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:144-159](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h]()


### Jump Target Analysis

Jump targets are addresses in the binary that must be decoded. These include:

- Entry points (from binary headers)
- Function addresses (from symbols, debug info)
- Branch and call targets discovered during decoding
- Import/export addresses

The `JumpTargets` class manages a prioritized queue of these targets, and the `JumpTarget` struct encapsulates the address, type, mode, and origin.

**Diagram: Jump Target Management Entities**

```mermaid
classDiagram
    class "JumpTarget" {
        +Address address
        +Type type
        +cs_mode mode
        +Address fromAddress
        +optional<uint64_t> size
        +JumpTarget(Address, Type, cs_mode, Address)
        +bool hasSize()
    }

    class "JumpTargets" {
        -std::priority_queue<JumpTarget> queue
        +void push(Address, Type, cs_mode, Address)
        +bool empty()
        +JumpTarget top()
        +void pop()
    }

    "JumpTargets" --> "JumpTarget" : contains
```

**Sources:**  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h](),  
[include/retdec/bin2llvmir/optimizations/decoder/jump_targets.h]()


## Instruction Translation

The translation from machine code to LLVM IR is performed by the `Capstone2LlvmIrTranslator` class and its architecture-specific subclasses. This translation layer interfaces with Capstone to disassemble instructions and then emits semantically equivalent LLVM IR.

### Capstone Integration and Translator Classes

RetDec uses Capstone as the disassembly backend. The `Capstone2LlvmIrTranslator` interface provides methods for instruction translation, register management, and mode switching. Each supported architecture (x86, ARM, MIPS, PowerPC, PIC32) has a dedicated implementation.

**Diagram: Capstone2LlvmIrTranslator Class Hierarchy**

```mermaid
classDiagram
    class "Capstone2LlvmIrTranslator" {
        +translateOne(const uint8_t*, size_t, Address&, llvm::IRBuilder<>&)
        +createRegister(uint32_t)
        +getRegister(uint32_t)
        +isRegister(llvm::Value*)
        +getBasicMode()
        +modifyBasicMode(cs_mode)
    }

    class "Capstone2LlvmIrTranslatorX86" {
        +isX87DataStoreFunction(llvm::Function*)
        +isX87DataStoreFunctionCall(llvm::CallInst*)
        +getX87DataStoreFunction()
        +getParentRegister(uint32_t)
    }

    class "Capstone2LlvmIrTranslatorArm" {
        +generateEnvironmentArchSpecific()
        +translateInstruction(cs_insn*, llvm::IRBuilder<>&)
    }

    "Capstone2LlvmIrTranslator" <|-- "Capstone2LlvmIrTranslatorX86"
    "Capstone2LlvmIrTranslator" <|-- "Capstone2LlvmIrTranslatorArm"
    %% ... other architectures omitted for brevity
```

**Sources:**  
[src/capstone2llvmir/x86/x86.cpp](),  
[include/retdec/capstone2llvmir/x86/x86.h](),  
[src/capstone2llvmir/x86/x86_impl.h](),  
[src/capstone2llvmir/arm/arm_init.cpp]()


### Translation Process

For each instruction, the translation process involves:

1. Disassembling the instruction using Capstone
2. Translating the instruction to LLVM IR using the appropriate architecture-specific translator
3. Handling architecture-specific details (registers, flags, mode switching)
4. Linking instructions into basic blocks and functions

The main translation method in the `Decoder` class is `translate()`, which delegates to the Capstone2LlvmIrTranslator and handles architecture-specific fallback logic (e.g., MIPS 32/64-bit mode switching).

**Key Method Reference:**

- `Decoder::translate(ByteData& bytes, common::Address& addr, llvm::IRBuilder<>& irb)`  
  [src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366]()

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:344-366](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h]()


## Control Flow Recovery

Recovering the control flow structure (functions, basic blocks, branches, calls) is a core responsibility of the decoder. This involves identifying code boundaries, reconstructing function entry points, and mapping out the program's execution paths.

### Function and Basic Block Identification

The decoder identifies functions and basic blocks using:

- Symbols and debug information (if available)
- Entry points and import/export addresses
- Call and branch instructions discovered during decoding
- Relationships between discovered targets and existing code

**Diagram: Control Flow Recovery Logic**

```mermaid
flowchart TD
    subgraph "ControlFlowRecovery"
        Discover["Discover targets from instructions"]:::code --> IsFunc{"Is function?"}:::code
        IsFunc -- "Yes" --> CreateFunc["getOrCreateCallTarget()"]:::code
        IsFunc -- "No" --> IsBB{"Is basic block?"}:::code
        IsBB -- "Yes" --> CreateBB["getOrCreateBranchTarget()"]:::code
        IsBB -- "No" --> SplitFunc["splitFunctionOn()"]:::code
        CreateFunc --> ConnectFlow["Connect control flow"]
        CreateBB --> ConnectFlow
        SplitFunc --> ConnectFlow
    end
```

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:186-342](),  
[src/bin2llvmir/optimizations/decoder/ir_modifications.cpp](),  
[include/retdec/bin2llvmir/optimizations/decoder/decoder.h]()


### Handling Branch and Call Instructions

When the decoder encounters a branch or call instruction, it:

- Identifies the target address
- Creates a basic block or function at the target if needed
- Transforms the pseudo-instruction into a proper LLVM branch or call
- Adds the target to the jump target queue for further decoding

For conditional branches, both true and false targets are handled. For calls, the decoder ensures the callee function is created and linked.

**Relevant Methods:**
- `Decoder::getOrCreateCallTarget()` and `Decoder::getOrCreateBranchTarget()` ([src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:186-312]())
- `Decoder::getJumpTargetsFromInstruction()` ([src/bin2llvmir/optimizations/decoder/decoder.cpp:477-821]())

**Sources:**  
[src/bin2llvmir/optimizations/decoder/decoder.cpp:477-821](),  
[src/bin2llvmir/optimizations/decoder/ir_modifications.cpp:14-54]()


## Symbolic Analysis

Symbolic analysis is used to interpret and simplify complex expressions, especially for resolving indirect branch targets and reconstructing higher-level control structures.

The `SymbolicTree` class builds a tree representation of LLVM IR expressions, which can be traversed, simplified, and pattern-matched to extract semantic meaning.

**Diagram: SymbolicTree and Related Entities**

```mermaid
classDiagram
    class "SymbolicTree" {
        +llvm::Value* value
        +llvm::Value* user
        +std::vector<SymbolicTree> ops
        +static SymbolicTree PrecomputedRda(ReachingDefinitionsAnalysis&, llvm::Value*, unsigned)
        +static SymbolicTree OnDemandRda(llvm::Value*, unsigned)
        +static SymbolicTree Linear(llvm::Value*, unsigned)
        +void simplifyNode()
        +void solveMemoryLoads(FileImage*)
        +std::vector<SymbolicTree*> getPostOrder()
        +std::vector<SymbolicTree*> getPreOrder()
    }

    class "ReachingDefinitionsAnalysis" {
        +runOnModule(llvm::Module&, Abi*, bool)
        +std::set<RdDefinition*> defsFromUse(llvm::Value*)
        +static std::set<llvm::StoreInst*> defsFromUse_onDemand(llvm::LoadInst*)
    }

    "SymbolicTree" --> "ReachingDefinitionsAnalysis" : uses
```

**Sources:**  
[include/retdec/bin2llvmir/analyses/symbolic_tree.h](),  
[src/bin2llvmir/analyses/symbolic_tree.cpp]()


## Architecture-Specific Handling

RetDec supports multiple architectures, each with dedicated translation logic to handle their instruction sets and register models.

### X86 Implementation

The X86 implementation manages:

- General-purpose registers (8/16/32/64-bit)
- FPU stack and operations
- SIMD registers (MMX, XMM, YMM, ZMM)
- Flag registers and condition codes
- Mode switching (16/32/64-bit)

**Diagram: X86 Register Hierarchy and Translator Implementation**

```mermaid
flowchart TD
    RAX["RAX (64-bit)"]:::reg --> EAX["EAX (32-bit)"]:::reg
    EAX --> AX["AX (16-bit)"]:::reg
    AX --> AL["AL (8-bit)"]:::reg
    AX --> AH["AH (8-bit)"]:::reg

    classDef reg fontStyle:italic

    subgraph "Capstone2LlvmIrTranslatorX86_impl"
        RegMap["_reg2parentMap"]
        X87Store["_x87DataStoreFunction"]
        X87Load["_x87DataLoadFunction"]
        RegMap --> RAX
        RegMap --> EAX
        RegMap --> AX
        RegMap --> AL
        RegMap --> AH
    end
```

**Sources:**  
[src/capstone2llvmir/x86/x86.cpp](),  
[src/capstone2llvmir/x86/x86_init.cpp](),  
[src/capstone2llvmir/x86/x86_impl.h]()


### ARM, MIPS, PowerPC, and PIC32

Each supported architecture has a dedicated implementation, handling:

- **ARM/Thumb**: Mode switching between ARM and Thumb, register mapping, and instruction translation ([src/capstone2llvmir/arm/arm_init.cpp]())
- **MIPS**: 32/64-bit mode handling, delay slots, and import stubs ([src/bin2llvmir/optimizations/decoder/mips.cpp]())
- **PowerPC**: Register conventions and branch instruction handling ([src/capstone2llvmir/powerpc/powerpc_impl.h]())
- **PIC32**: Uses MIPS translation logic with PIC32-specific adjustments

**Sources:**  
[src/capstone2llvmir/arm/arm_init.cpp](),  
[src/bin2llvmir/optimizations/decoder/mips.cpp](),  
[src/capstone2llvmir/powerpc/powerpc_impl.h]()


## Register Handling

Register modeling is a critical aspect of the translation process. RetDec creates LLVM global variables for each architecture register, including sub-registers and flag bits.

- For architectures like x86, parent-child relationships between registers (e.g., AL ⊂ AX ⊂ EAX ⊂ RAX) are maintained using mapping structures such as `_reg2parentMap`.
- Architectural flags (e.g., x86 EFLAGS) are represented as individual LLVM global variables for each flag bit, enabling precise tracking.

**Sources:**  
[src/capstone2llvmir/x86/x86.cpp:317-341](),  
[include/retdec/capstone2llvmir/x86/x86_defs.h](),  
[src/capstone2llvmir/x86/x86_init.cpp:379-427]()


## Conclusion

The Disassembly and IR Generation system is a crucial component in RetDec's decompilation pipeline. It bridges the gap between raw binary code and structured LLVM IR by:

1. Disassembling machine code instructions
2. Translating them to semantically equivalent LLVM IR
3. Recovering control flow structures
4. Establishing a foundation for subsequent optimization and analysis passes

The architecture-neutral design with architecture-specific implementations allows RetDec to support multiple instruction sets while maintaining a consistent internal representation for the rest of the decompilation process.

---

