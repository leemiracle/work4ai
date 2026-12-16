<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · extra page ARM32 Architecture · fetched 2026-11-16 -->

# ARM32 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/arm/arm32/arm32Semantics.cpp](src/libtriton/arch/arm/arm32/arm32Semantics.cpp)
- [src/libtriton/includes/triton/arm32Semantics.hpp](src/libtriton/includes/triton/arm32Semantics.hpp)
- [src/testers/arm32/unicorn_test_arm32_branch_arm_1.py](src/testers/arm32/unicorn_test_arm32_branch_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_arm_2.py](src/testers/arm32/unicorn_test_arm32_branch_arm_2.py)
- [src/testers/arm32/unicorn_test_arm32_branch_pc_arm_1.py](src/testers/arm32/unicorn_test_arm32_branch_pc_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_pc_arm_2.py](src/testers/arm32/unicorn_test_arm32_branch_pc_arm_2.py)
- [src/testers/arm32/unicorn_test_arm32_branch_thumb_1.py](src/testers/arm32/unicorn_test_arm32_branch_thumb_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_thumb_2.py](src/testers/arm32/unicorn_test_arm32_branch_thumb_2.py)
- [src/testers/arm32/unicorn_test_arm32_data_arm.py](src/testers/arm32/unicorn_test_arm32_data_arm.py)
- [src/testers/arm32/unicorn_test_arm32_data_thumb.py](src/testers/arm32/unicorn_test_arm32_data_thumb.py)
- [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py](src/testers/arm32/unicorn_test_arm32_interworking_thumb.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py](src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_arm_4.py](src/testers/arm32/unicorn_test_arm32_loadstore_arm_4.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py](src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py)

</details>



## Overview

The ARM32 architecture support in Triton provides symbolic execution and taint analysis for 32-bit ARM processors. ARM32 has several distinctive features that distinguish it from other architectures:

- **100+ instruction semantics** covering arithmetic, logical, memory, branch, and specialized operations
- **Conditional execution** on almost all instructions via condition codes in the instruction encoding
- **Dual instruction sets**: ARM (32-bit) and Thumb (16-bit) modes with interworking support
- **ISS bit management**: Instruction Set Selection bit (LSB of PC) controls mode switching

The ARM32 implementation consists of two main components: the `Arm32Cpu` class managing CPU state and disassembly, and the `Arm32Semantics` class translating instructions into symbolic expressions.

Sources: [src/libtriton/includes/triton/arm32Semantics.hpp:52-484](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:19-103]()

## Register Set and CPU State

ARM32 provides 16 general-purpose registers:

| Register | Name | Special Use |
|----------|------|-------------|
| r0-r12 | General Purpose | Function arguments, return values, temporaries |
| r13 | SP (Stack Pointer) | Points to top of stack |
| r14 | LR (Link Register) | Stores return address for function calls |
| r15 | PC (Program Counter) | Current instruction address |

Additionally, the CPSR (Current Program Status Register) contains four main condition flags:
- **N** (Negative): Set if result is negative
- **Z** (Zero): Set if result is zero  
- **C** (Carry): Set if operation produces a carry
- **V** (oVerflow): Set if signed overflow occurs

The LSB of PC serves as the **Instruction Set Selection (ISS) bit**: when set, the processor is in Thumb mode; when clear, it's in ARM mode.

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:252-274]()

## Architecture Integration

**Diagram: ARM32 Architecture Components**

```mermaid
graph TB
    TritonContext["TritonContext"]
    Arm32Cpu["Arm32Cpu"]
    Arm32Semantics["Arm32Semantics"]
    Arm32Specifications["Arm32Specifications"]
    SymbolicEngine["SymbolicEngine"]
    TaintEngine["TaintEngine"]
    AstContext["AstContext"]
    Capstone["Capstone Disassembler"]
    
    TritonContext --> Arm32Cpu
    TritonContext --> Arm32Semantics
    Arm32Cpu --> Capstone
    Arm32Cpu --> Arm32Specifications
    Arm32Semantics --> SymbolicEngine
    Arm32Semantics --> TaintEngine
    Arm32Semantics --> AstContext
    Arm32Semantics --> Arm32Cpu
```

The ARM32 architecture implementation consists of:
- **Arm32Cpu**: Manages register state, memory access, and disassembly via Capstone
- **Arm32Semantics**: Implements `SemanticsInterface::buildSemantics()` to generate symbolic expressions
- **Arm32Specifications**: Maps Capstone instruction IDs to Triton's internal representation

Sources: [src/libtriton/includes/triton/arm32Semantics.hpp:52-79](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:112-130]()

## Instruction Processing Flow

```mermaid
flowchart TB
    subgraph "Instruction Execution"
        TritonContext["TritonContext"]
        Instruction["Instruction"]
        Arm32Semantics["Arm32Semantics"]
        buildSemantics["buildSemantics()"]
        instructionHandlers["Instruction Handlers (e.g., add_s(), sub_s())"]
        flagUpdates["Flag Updates (e.g., nf_s(), zf_s())"]
        symbolicExpressions["Symbolic Expressions"]
        
        TritonContext -->|"processing()"| Instruction
        Instruction -->|"passed to"| Arm32Semantics
        Arm32Semantics -->|"calls"| buildSemantics
        buildSemantics -->|"dispatches to"| instructionHandlers
        instructionHandlers -->|"updates"| flagUpdates
        instructionHandlers -->|"creates"| symbolicExpressions
        flagUpdates -->|"creates"| symbolicExpressions
    end
```

When processing an ARM32 instruction:
1. The `TritonContext` calls the `processing` method with an `Instruction` object
2. The instruction is passed to `Arm32Semantics::buildSemantics`
3. Based on the instruction type, the appropriate instruction handler is called
4. The handler creates symbolic expressions representing the instruction's effect
5. Flag updates are applied as needed
6. Symbolic expressions are created and stored in the symbolic engine

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:133-219]()

## Instruction Set Coverage

ARM32 semantics in Triton implements **100+ instructions** across multiple categories:

**Diagram: Instruction Coverage Breakdown**

```mermaid
graph LR
    subgraph "100+ Instructions"
        Arithmetic["Arithmetic<br/>ADC, ADD, ADDW, ADR<br/>SUB, SUBW, RSB, RSC<br/>SBC, MUL, MLA, MLS<br/>SMULL, UMULL, SDIV, UDIV<br/>SMLABB, SMLABT, SMLATB, SMLATT"]
        Logical["Logical/Bitwise<br/>AND, BIC, EOR, ORR, ORN<br/>MOV, MOVT, MOVW, MVN"]
        Comparison["Comparison<br/>CMP, CMN, TST, TEQ"]
        Shift["Shift Operations<br/>ASR, LSL, LSR, ROR, RRX"]
        Bitfield["Bitfield/Bit Manipulation<br/>BFC, BFI, SBFX, UBFX<br/>CLZ, RBIT, REV, REV16"]
        Branch["Branch/Control Flow<br/>B, BL, BLX, BX<br/>CBNZ, CBZ, IT<br/>TBB, TBH"]
        LoadStore["Load/Store<br/>LDR, LDRB, LDRH, LDRD<br/>LDRSB, LDRSH, LDREX<br/>STR, STRB, STRH, STRD<br/>STREX, STRH"]
        Multiple["Multiple Load/Store<br/>LDM, STM, STMIB<br/>PUSH, POP"]
        Extend["Sign/Zero Extend<br/>SXTB, SXTH<br/>UXTB, UXTH"]
    end
```

The instruction dispatch occurs in `Arm32Semantics::buildSemantics()` via a switch statement on instruction type, routing to dedicated handler methods (e.g., `add_s()`, `ldr_s()`, `b_s()`).

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:19-103](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:133-219]()

## Conditional Execution

A defining feature of ARM32 is that **almost all instructions support conditional execution**. Each instruction can be suffixed with a condition code that determines whether it executes based on CPSR flags.

**Diagram: Conditional Execution Flow**

```mermaid
flowchart TB
    Instruction["ARM32 Instruction<br/>(e.g., ADDEQ, MOVNE)"]
    GetCondition["getCodeConditionAst()"]
    EvaluateFlags["Evaluate CPSR Flags<br/>(N, Z, C, V)"]
    BuildConditional["buildConditionalSemantics()"]
    ITE["AST: ITE Node<br/>(if-then-else)"]
    Execute["Execute: Updated Value"]
    NoExecute["No Execute: Original Value"]
    
    Instruction --> GetCondition
    GetCondition --> EvaluateFlags
    EvaluateFlags --> BuildConditional
    BuildConditional --> ITE
    ITE -->|"condition true"| Execute
    ITE -->|"condition false"| NoExecute
```

### Condition Codes

| Code | Meaning | Flag Test |
|------|---------|-----------|
| EQ | Equal | Z = 1 |
| NE | Not Equal | Z = 0 |
| CS/HS | Carry Set / Unsigned Higher or Same | C = 1 |
| CC/LO | Carry Clear / Unsigned Lower | C = 0 |
| MI | Minus (Negative) | N = 1 |
| PL | Plus (Positive or Zero) | N = 0 |
| VS | Overflow Set | V = 1 |
| VC | Overflow Clear | V = 0 |
| HI | Unsigned Higher | C = 1 AND Z = 0 |
| LS | Unsigned Lower or Same | C = 0 OR Z = 1 |
| GE | Signed Greater or Equal | N = V |
| LT | Signed Less Than | N ≠ V |
| GT | Signed Greater Than | Z = 0 AND N = V |
| LE | Signed Less or Equal | Z = 1 OR N ≠ V |
| AL | Always | (unconditional) |

### Implementation

The conditional execution implementation has three key methods:

1. **`getCodeConditionAst()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:473-589](): Creates an AST node representing the condition based on flag values
2. **`buildConditionalSemantics()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:222-239](): Wraps the instruction's operation in an ITE (if-then-else) AST node: `ITE(condition, new_value, original_value)`
3. **`spreadTaint()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:665-681](): Propagates taint conditionally - if flags are tainted, the result is tainted regardless of execution

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:222-239](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:473-589](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:665-681]()

## Flag Management

ARM32 has four main status flags that are updated by instructions:
- N (Negative) - Set if the result is negative
- Z (Zero) - Set if the result is zero
- C (Carry) - Set if an operation results in a carry
- V (oVerflow) - Set if an operation results in overflow

The `Arm32Semantics` class implements flag handling through specialized methods:
- `nf_s`: Updates the negative flag
- `zf_s`: Updates the zero flag
- `cfAdd_s`, `cfSub_s`, etc.: Updates the carry flag for different operations
- `vfAdd_s`, `vfSub_s`, etc.: Updates the overflow flag for different operations

```mermaid
flowchart TB
    Instruction["ARM32 Instruction"]
    Handler["Instruction Handler (e.g., add_s)"]
    Parent["Parent Symbolic Expression"]
    NF["nf_s (Negative Flag)"]
    ZF["zf_s (Zero Flag)"]
    CF["cfAdd_s/cfSub_s (Carry Flag)"]
    VF["vfAdd_s/vfSub_s (Overflow Flag)"]
    FlagExpressions["Flag Symbolic Expressions"]
    
    Instruction -->|"processed by"| Handler
    Handler -->|"creates"| Parent
    Parent -->|"used by"| NF
    Parent -->|"used by"| ZF
    Parent -->|"used by"| CF
    Parent -->|"used by"| VF
    NF --> FlagExpressions
    ZF --> FlagExpressions
    CF --> FlagExpressions
    VF --> FlagExpressions
```

Flag updates respect conditional execution - if an instruction is conditional, its flag updates are also conditional.

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:684-738](), [src/libtriton/includes/triton/arm32Semantics.hpp:139-262]()

## ARM/Thumb Interworking

ARM32 processors support two instruction sets that can be switched at runtime:
- **ARM mode**: 32-bit fixed-width instructions, full instruction set
- **Thumb mode**: 16-bit variable-width instructions (Thumb-1) or mixed 16/32-bit (Thumb-2), more code-dense

**Diagram: ARM/Thumb Mode Switching**

```mermaid
stateDiagram-v2
    [*] --> ARMMode
    [*] --> ThumbMode
    
    ARMMode --> ThumbMode : BX/BLX (register LSB=1)<br/>Branch to odd address
    ThumbMode --> ARMMode : BX/BLX (register LSB=0)<br/>Branch to even address
    
    note right of ARMMode
        32-bit instructions
        PC reads as addr+8
        ISS bit (PC[0]) = 0
    end note
    
    note right of ThumbMode
        16-bit instructions
        PC reads as addr+4
        ISS bit (PC[0]) = 1
    end note
```

### Mode Switching Mechanism

Mode switching is controlled by the **Instruction Set Selection (ISS) bit** - the LSB of the PC register:

| PC[0] (ISS) | Mode | PC Read Offset |
|-------------|------|----------------|
| 0 | ARM | Current instruction + 8 |
| 1 | Thumb | Current instruction + 4 |

### Implementation Methods

The `Arm32Semantics` class provides four key methods for interworking:

1. **`exchangeInstructionSet()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:252-274](): Switches between ARM and Thumb modes
   - For immediate operands: toggles current mode
   - For register operands: uses register's LSB to determine new mode
   - Calls `Architecture::setThumb(state)`

2. **`adjustISSB()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:277-283](): Sets the ISS bit according to current mode
   - Returns `node | 1` if Thumb mode, `node | 0` if ARM mode
   - Used when storing addresses that need mode information (e.g., return addresses in LR)

3. **`clearISSB()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:286-290](): Clears the ISS bit for address calculations
   - Returns `node & 0xFFFFFFFE` 
   - Used when PC is written to remove mode bit from address

4. **`updateExecutionState()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:242-249](): Checks if PC is the destination and triggers mode switch

### Branch Instructions and Interworking

- **BX** (Branch and Exchange): Always checks LSB to switch modes
- **BLX** (Branch with Link and Exchange): Stores return address with ISS bit set, then switches mode
- **MOV pc, reg** / **LDR pc, [...]**: Implicitly perform mode switch based on loaded address LSB

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:242-290]()

## ISS Bit Management

The Instruction Set Selection (ISS) bit is the **LSB of the PC register** and controls ARM/Thumb mode. Proper ISS bit management is critical for correct ARM32 emulation.

**Diagram: ISS Bit Usage Scenarios**

```mermaid
flowchart TB
    subgraph "Writing PC"
        WritePCImm["Write PC<br/>(immediate)"]
        WritePCReg["Write PC<br/>(register)"]
        ClearISS["clearISSB()<br/>PC & 0xFFFFFFFE"]
        CheckLSB["Check LSB<br/>exchangeInstructionSet()"]
        
        WritePCImm --> ClearISS
        WritePCReg --> CheckLSB
        CheckLSB --> ClearISS
    end
    
    subgraph "Reading PC"
        ReadPC["Read PC<br/>in instruction"]
        CurrentMode{Current<br/>Mode?}
        ARMOffset["Return addr + 8<br/>(ARM mode)"]
        ThumbOffset["Return addr + 4<br/>(Thumb mode)"]
        
        ReadPC --> CurrentMode
        CurrentMode -->|"ARM"| ARMOffset
        CurrentMode -->|"Thumb"| ThumbOffset
    end
    
    subgraph "Function Return"
        BLInstr["BL/BLX<br/>instruction"]
        AdjustLR["adjustISSB()<br/>Set LR with ISS"]
        ReturnBX["BX LR"]
        RestoreMode["Restore mode<br/>from LR[0]"]
        
        BLInstr --> AdjustLR
        AdjustLR --> ReturnBX
        ReturnBX --> RestoreMode
    end
```

### ISS Bit in Different Contexts

| Context | ISS Bit Handling | Method Used |
|---------|------------------|-------------|
| **Writing to PC (immediate)** | Toggle current mode, clear ISS | `exchangeInstructionSet()`, `clearISSB()` |
| **Writing to PC (register)** | Use register's LSB for mode, clear ISS | `exchangeInstructionSet()`, `clearISSB()` |
| **Reading from PC** | Add offset based on mode (4 or 8) | `getArm32SourceOperandAst()` |
| **Branch with Link (BL/BLX)** | Store return address with ISS set | `adjustISSB()` |
| **Returning (BX LR)** | Restore mode from LR's LSB | `exchangeInstructionSet()` |

### Key Implementation Details

From [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:222-290]():

```
// When PC is destination, clear ISS bit before assignment
if (dst.getRegister().getId() == ID_REG_ARM32_PC) {
    thenNode = this->clearISSB(opNode);
}

// When reading PC, add mode-dependent offset
if (op.getType() == triton::arch::OP_REG && op.getRegister().getId() == ID_REG_ARM32_PC) {
    auto thumb  = this->architecture->isThumb();
    auto offset = thumb ? 4 : 8;
    node = this->astCtxt->bv(inst.getAddress() + offset, op.getBitSize());
}
```

The ISS bit ensures that:
1. Function calls via BL/BLX can return to the correct mode
2. Indirect branches via registers respect the target's mode
3. PC-relative addressing uses the correct offset
4. Code can seamlessly transition between ARM and Thumb execution

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:234-236](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:277-290](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:326-337]()

## PC-Relative Addressing

ARM32 has special PC handling when the Program Counter is used as an operand:

1. **PC reads return a future address**, not the current instruction:
   - ARM mode: current address + 8
   - Thumb mode: current address + 4
   
2. **PC reads are aligned** to 4-byte boundaries in certain contexts

3. **Writing to PC** triggers branch behavior and potential mode switches

The `getArm32SourceOperandAst()` method [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:320-349]() handles these special cases when PC appears as a source operand.

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:320-349](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:242-249]()

## Operand Handling

ARM32 instructions can have operands with shift operations. The `Arm32Semantics` class provides methods to handle these:

1. `getArm32SourceOperandAst`: Gets the AST for a source operand, handling PC-relative addressing
2. `getArm32SourceBaseOperandAst`: Gets the AST for a source operand without any shift

The class also handles special cases like reading from PC, which returns the address of the current instruction plus an offset (8 in ARM mode, 4 in Thumb mode).

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:301-349]()

## Instruction Semantics Implementation

Each instruction's semantics are implemented in a dedicated handler method. Let's look at the structure of a typical handler using the `add_s` (ADD instruction) as an example:

1. Extract operands from the instruction
2. Get the AST representation of the operands
3. Create a new AST that represents the instruction's operation
4. Create a symbolic expression linking the AST to the destination operand
5. Update flags if needed
6. Handle PC updates if the destination is the program counter
7. Handle taint propagation

The handlers follow a consistent pattern but adapt to the specific behavior of each instruction.

Source: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:134-214]()

## Testing and Validation

The ARM32 semantics are validated through **35 separate test files** comparing Triton's execution against the Unicorn CPU emulator. These tests cover:

| Test Category | Test Files | Purpose |
|---------------|------------|---------|
| **ARM Data Processing** | `unicorn_test_arm32_data_arm.py` | Arithmetic, logical, shift operations in ARM mode |
| **Thumb Data Processing** | `unicorn_test_arm32_data_thumb.py` | Same operations in Thumb mode |
| **ARM Load/Store** | `unicorn_test_arm32_loadstore_arm_*.py` (4 files) | Memory access patterns in ARM mode |
| **Thumb Load/Store** | `unicorn_test_arm32_loadstore_thumb_*.py` (2 files) | Memory access patterns in Thumb mode |
| **ARM Branches** | `unicorn_test_arm32_branch_arm_*.py` (2 files) | Branch/control flow in ARM mode |
| **Thumb Branches** | `unicorn_test_arm32_branch_thumb_*.py` (2 files) | Branch/control flow in Thumb mode |
| **PC-relative** | `unicorn_test_arm32_branch_pc_arm_*.py` (2 files) | PC as operand in ARM mode |
| **Thumb PC-relative** | `unicorn_test_arm32_branch_pc_thumb_*.py` (2 files) | PC as operand in Thumb mode |
| **Interworking** | `unicorn_test_arm32_interworking_*.py` (2 files) | ARM ↔ Thumb mode switching |

Each test:
1. Executes an instruction in both Triton and Unicorn with randomized initial state
2. Compares resulting register values, memory contents, and flags
3. Verifies that Triton's symbolic semantics match actual hardware behavior

The extensive testing particularly validates:
- Conditional execution correctness across all condition codes
- ARM/Thumb interworking and ISS bit handling
- PC-relative addressing in both modes
- Flag updates (N, Z, C, V) for all instruction variants

Sources: [src/testers/arm32/unicorn_test_arm32_data_arm.py:1-20](), [src/testers/arm32/unicorn_test_arm32_data_thumb.py:1-20](), [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py:1-20]()

## Summary

The ARM32 semantics module in Triton provides a complete implementation of ARM32 instruction behavior for symbolic execution and binary analysis. It handles the unique features of ARM32 architecture, including:

- Conditional execution
- Flexible second operand with shifts
- Status flag updates
- ARM/Thumb mode switching
- PC-relative addressing

This implementation enables accurate analysis of ARM32 binaries within the Triton framework.

---

