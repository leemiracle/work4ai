<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 4 Instruction Representation · fetched 2026-11-16 -->

# Instruction Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common/h/dyn_regs.h](common/h/dyn_regs.h)
- [common/h/entryIDs.h](common/h/entryIDs.h)
- [common/h/mnemonics/ppc_entryIDs.h](common/h/mnemonics/ppc_entryIDs.h)
- [common/h/mnemonics/x86_entryIDs.h](common/h/mnemonics/x86_entryIDs.h)
- [common/src/arch-power.h](common/src/arch-power.h)
- [common/src/arch-x86.C](common/src/arch-x86.C)
- [common/src/arch-x86.h](common/src/arch-x86.h)
- [common/src/dyn_regs.C](common/src/dyn_regs.C)
- [dataflowAPI/src/RoseInsnFactory.C](dataflowAPI/src/RoseInsnFactory.C)
- [dataflowAPI/src/convertOpcodes.C](dataflowAPI/src/convertOpcodes.C)
- [dyninstAPI/src/BPatch_memoryAccessAdapter.C](dyninstAPI/src/BPatch_memoryAccessAdapter.C)
- [dyninstAPI/src/codegen-x86.C](dyninstAPI/src/codegen-x86.C)
- [instructionAPI/capstone/import_mnemonics.py](instructionAPI/capstone/import_mnemonics.py)
- [instructionAPI/capstone/ppc/mnemonics.py](instructionAPI/capstone/ppc/mnemonics.py)
- [instructionAPI/h/Instruction.h](instructionAPI/h/Instruction.h)
- [instructionAPI/h/InstructionDecoder.h](instructionAPI/h/InstructionDecoder.h)
- [instructionAPI/h/Operand.h](instructionAPI/h/Operand.h)
- [instructionAPI/h/Operation_impl.h](instructionAPI/h/Operation_impl.h)
- [instructionAPI/ppc_manual_parser.pl](instructionAPI/ppc_manual_parser.pl)
- [instructionAPI/src/Instruction.C](instructionAPI/src/Instruction.C)
- [instructionAPI/src/InstructionDecoder-aarch64.C](instructionAPI/src/InstructionDecoder-aarch64.C)
- [instructionAPI/src/InstructionDecoder-aarch64.h](instructionAPI/src/InstructionDecoder-aarch64.h)
- [instructionAPI/src/InstructionDecoder-power.C](instructionAPI/src/InstructionDecoder-power.C)
- [instructionAPI/src/InstructionDecoder-power.h](instructionAPI/src/InstructionDecoder-power.h)
- [instructionAPI/src/InstructionDecoder-x86.C](instructionAPI/src/InstructionDecoder-x86.C)
- [instructionAPI/src/InstructionDecoder.C](instructionAPI/src/InstructionDecoder.C)
- [instructionAPI/src/InstructionDecoderImpl.C](instructionAPI/src/InstructionDecoderImpl.C)
- [instructionAPI/src/InstructionDecoderImpl.h](instructionAPI/src/InstructionDecoderImpl.h)
- [instructionAPI/src/Operation.C](instructionAPI/src/Operation.C)
- [instructionAPI/src/aarch64_opcode_tables.C](instructionAPI/src/aarch64_opcode_tables.C)
- [instructionAPI/src/power_opcode_tables.C](instructionAPI/src/power_opcode_tables.C)
- [instructionAPI/src/test/aarch64.output](instructionAPI/src/test/aarch64.output)
- [instructionAPI/src/test/geninput.sh](instructionAPI/src/test/geninput.sh)
- [instructionAPI/src/test/input](instructionAPI/src/test/input)
- [instructionAPI/src/test/test_aarch64_decoder.C](instructionAPI/src/test/test_aarch64_decoder.C)
- [instructionAPI/src/test/test_aarch64_decoder_table.h](instructionAPI/src/test/test_aarch64_decoder_table.h)

</details>



## Purpose and Scope

The Instruction Representation system in Dyninst provides a comprehensive framework for representing, decoding, and analyzing machine instructions across multiple architectures. This component serves as the foundation for binary analysis, instrumentation, and modification capabilities in the Dyninst toolkit.

This page documents the core abstractions used to represent machine instructions, the architecture-specific decoders, and how these components work together to provide a unified interface for instruction manipulation. For specific architecture handling details, see [x86 Instruction Handling](#4.1) and [AArch64 Instruction Handling](#4.2).

## Core Abstraction Model

The Instruction Representation system is built around several key abstractions that together model machine instructions in a consistent way across different architectures.

```mermaid
classDiagram
    class Instruction {
        -Operation m_InsnOp
        -list~Operand~ m_Operands
        -raw_insn_T m_RawInsn
        -size_t m_size
        -bool m_Valid
        +getOperation() : Operation
        +getAllOperands() : vector~Operand~
        +getReadSet() : set~RegisterAST::Ptr~
        +getWriteSet() : set~RegisterAST::Ptr~
        +readsMemory() : bool
        +writesMemory() : bool
        +getControlFlowTarget() : Expression::Ptr
    }
    
    class Operation {
        -entryID operationID
        -prefixEntryID prefixID
        -Architecture archDecodedFrom
        +getID() : entryID
        +implicitReads() : registerSet
        +implicitWrites() : registerSet
        +format() : string
    }
    
    class Operand {
        -Expression::Ptr m_value
        -bool m_isRead
        -bool m_isWritten
        -bool m_isImplicit
        +getValue() : Expression::Ptr
        +isRead() : bool
        +isWritten() : bool
        +isImplicit() : bool
        +getReadSet() : set~RegisterAST::Ptr~
        +getWriteSet() : set~RegisterAST::Ptr~
    }
    
    class Expression {
        <<abstract>>
        +size() : size_t
        +eval() Result
        +bind() : Expression::Ptr
    }
    
    class InstructionDecoder {
        -InstructionDecoderImpl* m_impl
        +decode() : Instruction
        +getDecoder() : InstructionDecoderImpl*
    }
    
    class InstructionDecoderImpl {
        <<abstract>>
        -Architecture m_Arch
        +decodeOpcode() : void
        +decode() : Instruction
        +doDelayedDecode() : void
    }
    
    Instruction *-- Operation : contains
    Instruction *-- Operand : contains list of
    Operand *-- "1" Expression : contains
    InstructionDecoder *-- InstructionDecoderImpl : delegates to
    Expression <|-- RegisterAST
    Expression <|-- Immediate
    Expression <|-- BinaryFunction
    Expression <|-- Dereference
    InstructionDecoderImpl <|-- InstructionDecoder_x86
    InstructionDecoderImpl <|-- InstructionDecoder_power
    InstructionDecoderImpl <|-- InstructionDecoder_aarch64
```

Sources: [instructionAPI/h/Instruction.h](), [instructionAPI/src/Instruction.C](), [instructionAPI/h/Operation_impl.h](), [instructionAPI/src/Operation.C](), [instructionAPI/h/Operand.h](), [instructionAPI/h/InstructionDecoder.h](), [instructionAPI/src/InstructionDecoderImpl.h]()

### Key Components

1. **Instruction**: Represents a complete machine instruction with its operation, operands, and raw bytes.
   - Contains an `Operation` object representing the instruction's opcode
   - Contains a list of `Operand` objects for each instruction operand
   - Provides methods to query effects (register reads/writes, memory accesses)
   - Stores the raw instruction bytes

2. **Operation**: Represents an instruction's opcode and semantics.
   - Identified by an `entryID` that corresponds to a specific instruction mnemonic
   - Tracks architecture-specific information like instruction prefixes
   - Provides access to implicit register reads and writes

3. **Operand**: Represents a single operand of an instruction.
   - Contains an `Expression` that models the operand's value or effective address
   - Tracks whether the operand is read from, written to, or both
   - Identifies if the operand is explicit or implicit

4. **Expression**: Abstract base class for representing operand values and addressing modes.
   - Concrete subclasses include `RegisterAST`, `Immediate`, `BinaryFunction`, and `Dereference`
   - Provides a recursive structure to model complex expressions like memory addressing

5. **InstructionDecoder**: Factory for creating `Instruction` objects from raw bytes.
   - Architecture-specific implementations handle the decoding logic
   - Uses a factory pattern to create the appropriate decoder for a given architecture

Sources: [instructionAPI/h/Instruction.h](), [instructionAPI/src/Instruction.C](), [instructionAPI/src/InstructionDecoder.C](), [instructionAPI/h/InstructionDecoder.h]()

## Instruction Decoding Process

The instruction decoding process translates raw bytes from a binary into the structured representation provided by the `Instruction` class. This process is architecture-specific but follows a common overall pattern.

```mermaid
sequenceDiagram
    participant Client
    participant Decoder as InstructionDecoder
    participant ArchDecoder as Architecture-Specific Decoder
    participant Insn as Instruction
    
    Client->>Decoder: create(buffer, size, arch)
    Decoder->>ArchDecoder: create for architecture
    Client->>Decoder: decode()
    Decoder->>ArchDecoder: decode(buffer)
    
    ArchDecoder->>ArchDecoder: decode opcode
    ArchDecoder->>Insn: create instruction with operation
    ArchDecoder->>ArchDecoder: decode operands
    ArchDecoder->>Insn: add operands
    ArchDecoder-->>Decoder: return instruction
    Decoder-->>Client: return instruction
    
    Note over Client,Insn: Lazy operand decoding may occur later
    Client->>Insn: getAllOperands()
    Insn->>Decoder: decodeOperands()
    Decoder->>ArchDecoder: doDelayedDecode()
    ArchDecoder->>Insn: add operands
```

Sources: [instructionAPI/src/InstructionDecoder.C](), [instructionAPI/src/Instruction.C](), [instructionAPI/src/InstructionDecoderImpl.C]()

### Lazy Operand Decoding

Dyninst uses lazy decoding for instruction operands, meaning operands are not fully decoded until they are requested. This optimization improves performance when analyzing large binaries where not all instruction details are needed.

The decoding process includes:

1. **Initial Decoding**: Decodes only the opcode and instruction size
2. **Lazy Operand Decoding**: Decodes operands only when requested through methods like `getAllOperands()`
3. **Full Analysis**: Detailed information like register and memory access patterns is computed only when needed

Sources: [instructionAPI/src/Instruction.C:133-138](), [instructionAPI/src/InstructionDecoderImpl.C]()

## Architecture-Specific Decoders

The Instruction Representation system includes specialized decoders for different architectures, each implementing the complex logic required to decode that architecture's instruction set.

### x86/x86-64 Instruction Decoding

The x86 instruction decoder handles the complex variable-length instruction format of the x86 architecture family. The decoding process involves:

1. Prefix decoding (REX, VEX, segment overrides, etc.)
2. Opcode decoding through lookup tables
3. ModR/M and SIB byte parsing
4. Operand construction based on addressing modes

```mermaid
flowchart TD
    A["Start x86 Decoding"] --> B["Decode Prefixes"]
    B --> C["Decode Primary Opcode"]
    C --> D{"Has ModR/M?"}
    D -->|"Yes"| E["Decode ModR/M Byte"]
    E --> F{"Has SIB?"}
    F -->|"Yes"| G["Decode SIB Byte"]
    F -->|"No"| H["Create Operands"]
    G --> H
    D -->|"No"| H
    H --> I["Process Immediate Values"]
    I --> J["Apply Prefix Effects"]
    J --> K["Finalize Instruction"]
```

The x86 decoder contains specialized logic for:
- Handling variable-length instructions (1-15 bytes)
- Processing complex addressing modes
- Managing instruction prefixes that modify behavior
- Supporting both 32-bit and 64-bit modes

Sources: [instructionAPI/src/InstructionDecoder-x86.C](), [common/src/arch-x86.C:39-128](), [common/src/arch-x86.h]()

### AArch64 Instruction Decoding

The AArch64 decoder handles the fixed-length (4-byte) instruction format of the ARMv8 architecture. Key aspects include:

1. Field extraction from the 32-bit instruction word
2. Instruction classification based on field patterns
3. Operation identification through decode trees
4. Specialized handling for SIMD/vector instructions

The decoder uses bit field masks to identify instruction types and navigate decoding tables:

```mermaid
flowchart TD
    A["Start AArch64 Decoding"] --> B["Extract Fields from 32-bit Word"]
    B --> C["Identify Instruction Class"]
    C -->|"Branch"| D1["Decode Branch Operands"]
    C -->|"Data Processing"| D2["Decode Data Processing"]
    C -->|"Load/Store"| D3["Decode Memory Operands"]
    C -->|"SIMD/FP"| D4["Decode SIMD Operations"]
    D1 --> E["Create Instruction Object"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["Process Operands"]
    F --> G["Finalize Instruction"]
```

Sources: [instructionAPI/src/InstructionDecoder-aarch64.C](), [instructionAPI/src/InstructionDecoder-aarch64.h](), [instructionAPI/src/aarch64_opcode_tables.C]()

### PowerPC Instruction Decoding

The PowerPC decoder handles the fixed-length (4-byte) instruction format of the PowerPC architecture. It includes specialized handling for:

1. Primary and extended opcodes
2. Register field extraction
3. SIMD/vector instruction variants
4. Condition register bit fields

Sources: [instructionAPI/src/InstructionDecoder-power.C](), [instructionAPI/src/InstructionDecoder-power.h](), [instructionAPI/src/power_opcode_tables.C](), [common/src/arch-power.h]()

## Expression Representation

Expressions are a key component of the instruction representation model, providing a way to represent complex operand values and addressing modes.

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +size() : size_t
        +eval() Result
        +bind() : Expression::Ptr
    }
    
    class RegisterAST {
        -MachRegister reg
        -unsigned int low
        -unsigned int high
        +getID() : MachRegister
        +format() : string
    }
    
    class Immediate {
        -Result value
        +getValue() : Result
        +format() : string
    }
    
    class BinaryFunction {
        -BinaryFunc_t func
        -Expression::Ptr lhs
        -Expression::Ptr rhs
        -Result_Type type
        +getLeftExpr() : Expression::Ptr
        +getRightExpr() : Expression::Ptr
        +format() : string
    }
    
    class Dereference {
        -Expression::Ptr addr
        -Result_Type type
        +getAddress() : Expression::Ptr
        +format() : string
    }
    
    Expression <|-- RegisterAST
    Expression <|-- Immediate
    Expression <|-- BinaryFunction
    Expression <|-- Dereference
```

The Expression hierarchy enables representation of:

1. **Registers**: Direct register references (e.g., RAX, XMM0)
2. **Immediate Values**: Constant values (e.g., 0x42)
3. **Memory References**: Dereferences of address expressions
4. **Complex Address Calculations**: Like base + index*scale + displacement

Examples of expressions include:
- `RAX` (RegisterAST)
- `0x1234` (Immediate)
- `[RBX + RCX*4 + 0x8]` (Dereference → BinaryFunction)
- `RAX + 8` (BinaryFunction)

Sources: [instructionAPI/src/Instruction.C](), [instructionAPI/src/InstructionDecoder-x86.C:147-183]()

## Instruction Categories and Properties

Dyninst classifies instructions into categories and provides methods to query their properties. These categories help in analysis by identifying instructions with specific behaviors.

### Key Instruction Properties

The `Instruction` class provides methods to query:

1. **Register Access**: Which registers are read and written
   - `getReadSet()` returns registers read by the instruction
   - `getWriteSet()` returns registers written by the instruction

2. **Memory Access**: Whether and how memory is accessed
   - `readsMemory()` checks if the instruction reads memory
   - `writesMemory()` checks if the instruction writes memory
   - `getMemoryReadOperands()` gets expressions for memory reads
   - `getMemoryWriteOperands()` gets expressions for memory writes

3. **Control Flow**: Information about instruction branching
   - `getControlFlowTarget()` returns the branch target if applicable
   - Categories identify different types of control flow instructions

4. **Instruction Categories**: Classification of instruction types
   - Control flow (jumps, calls, returns)
   - System calls
   - FPU operations
   - SIMD operations

Sources: [instructionAPI/src/Instruction.C:272-402](), [instructionAPI/h/InstructionCategories.h]()

## Integration with Dyninst Components

The Instruction Representation system serves as a foundation for other Dyninst components. It provides the detailed instruction information needed for binary analysis, instrumentation, and modification.

```mermaid
flowchart TD
    subgraph "Instruction Representation"
        IR["InstructionAPI"]
        Decoders["Architecture-Specific Decoders"]
    end
    
    subgraph "Binary Analysis"
        CFG["Control Flow Analysis"]
        DFA["Data Flow Analysis"]
        SA["Static Analysis"]
    end
    
    subgraph "Instrumentation"
        DP["DyninstAPI"]
        PA["PatchAPI"]
    end
    
    IR --- Decoders
    IR --> CFG
    IR --> DFA
    IR --> SA
    CFG --> DP
    DFA --> DP
    SA --> DP
    IR --> DP
    IR --> PA
```

Key integration points include:

1. **Control Flow Analysis**: Uses instruction decoding to identify branch targets and build control flow graphs
2. **Data Flow Analysis**: Uses register and memory access information to track data flows
3. **Instrumentation**: Uses instruction information to safely insert code and modify binaries
4. **Disassembly**: Provides disassembly information for user interfaces and debug output

Sources: [dyninstAPI/src/codegen-x86.C](), [dyninstAPI/src/BPatch_memoryAccessAdapter.C](), [dataflowAPI/src/RoseInsnFactory.C](), [dataflowAPI/src/convertOpcodes.C]()

## Usage Example

Below is a simplified example of how to use the Instruction Representation API to decode and analyze instructions:

```cpp
// Create a decoder for x86-64 architecture
InstructionDecoder decoder(rawBytes, size, Arch_x86_64);

// Decode an instruction
Instruction insn = decoder.decode();

// Check if it's valid
if (insn.isValid()) {
    // Get the operation
    Operation op = insn.getOperation();
    std::cout << "Instruction: " << op.format() << std::endl;
    
    // Get operands
    std::vector<Operand> operands = insn.getAllOperands();
    for (const Operand& operand : operands) {
        std::cout << "  Operand: " << operand.format() << std::endl;
        std::cout << "  Read: " << operand.isRead() << std::endl;
        std::cout << "  Written: " << operand.isWritten() << std::endl;
    }
    
    // Check memory access
    if (insn.readsMemory()) {
        std::set<Expression::Ptr> memReads;
        insn.getMemoryReadOperands(memReads);
        // Process memory reads
    }
    
    // Check register access
    std::set<RegisterAST::Ptr> regsRead, regsWritten;
    insn.getReadSet(regsRead);
    insn.getWriteSet(regsWritten);
    // Process register accesses
}
```

This example demonstrates the core workflow of:
1. Creating a decoder for a specific architecture
2. Decoding an instruction
3. Analyzing the instruction's operations and operands
4. Determining its effects on registers and memory

---

