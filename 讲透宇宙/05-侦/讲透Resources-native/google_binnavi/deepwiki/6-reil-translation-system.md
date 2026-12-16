<!-- source: DeepWiki mcp.deepwiki.com · repo google/binnavi · page 6 REIL Translation System · fetched 2026-11-16 -->

# REIL Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/google/security/zynamics/reil/interpreter/ReilInterpreter.java](src/main/java/com/google/security/zynamics/reil/interpreter/ReilInterpreter.java)
- [src/main/java/com/google/security/zynamics/reil/translators/x86/BsfBsrTranslatorCommon.java](src/main/java/com/google/security/zynamics/reil/translators/x86/BsfBsrTranslatorCommon.java)
- [src/main/java/com/google/security/zynamics/reil/translators/x86/Helpers.java](src/main/java/com/google/security/zynamics/reil/translators/x86/Helpers.java)
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java](src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java)
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java](src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java)
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RolTranslatorTest.java](src/test/java/com/google/security/zynamics/reil/translators/x86/RolTranslatorTest.java)
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RorTranslatorTest.java](src/test/java/com/google/security/zynamics/reil/translators/x86/RorTranslatorTest.java)

</details>



## Purpose and Scope

The REIL (Reverse Engineering Intermediate Language) Translation System is a core component of BinNavi that converts architecture-specific binary instructions into a simplified, architecture-independent intermediate representation. This document covers the design, implementation, and usage of the REIL translation system, including its translators, interpreter, and helper functions. For information about specific architecture translations, see the child pages for [x86 Translation](#6.1), [ARM Translation](#6.2), [MIPS Translation](#6.3), and [PowerPC Translation](#6.4).

Sources: 
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java:32-35]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java:31-33]()

## REIL Overview

REIL is designed to simplify the complexity of native instruction sets by breaking down each instruction into a series of simpler, atomic operations. This intermediate representation makes it easier to perform analysis across different CPU architectures by providing a common language for representing program behavior.

### REIL Instruction Set

REIL instructions follow a three-operand format and include basic operations such as:

| Mnemonic | Description | Example |
|----------|-------------|---------|
| ADD | Addition | `add r1, r2, r3` |
| SUB | Subtraction | `sub r1, r2, r3` |
| MUL | Multiplication | `mul r1, r2, r3` |
| DIV | Division | `div r1, r2, r3` |
| MOD | Modulo | `mod r1, r2, r3` |
| AND | Bitwise AND | `and r1, r2, r3` |
| OR | Bitwise OR | `or r1, r2, r3` |
| XOR | Bitwise XOR | `xor r1, r2, r3` |
| BSH | Bit shift | `bsh r1, r2, r3` |
| STR | Store register | `str r1, , r2` |
| LDM | Load memory | `ldm r1, , r2` |
| STM | Store memory | `stm r1, , r2` |
| BISZ | Bit is zero | `bisz r1, , r2` |
| JCC | Conditional jump | `jcc r1, , address` |
| UNDEF | Undefined value | `undef , , r1` |

Sources:
- [src/main/java/com/google/security/zynamics/reil/interpreter/ReilInterpreter.java:226-276]()

## Architecture of the REIL Translation System

The REIL Translation System follows a modular design with translators for different instruction types and architectures.

```mermaid
graph TD
    subgraph "REIL Translation System"
        direction TB
        NativeInstr["Native Instruction"] --> Translators
        Translators --> REILInstr["REIL Instructions"]
        REILInstr --> Interpreter["REIL Interpreter"]
        Interpreter --> Analysis["Analysis Results"]
        
        subgraph "Components"
            Translators --> TranslationEnv["Translation Environment"]
            TranslationEnv --> TranslationHelpers["Translation Helpers"]
            Translators --> ArchTranslators["Architecture-Specific Translators"]
        end
        
        subgraph "Architecture Translators"
            ArchTranslators --> X86["x86 Translators"]
            ArchTranslators --> ARM["ARM Translators"]
            ArchTranslators --> MIPS["MIPS Translators"]
            ArchTranslators --> PPC["PowerPC Translators"]
        end
    end
```

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java:32-173]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java:31-165]()
- [src/main/java/com/google/security/zynamics/reil/interpreter/ReilInterpreter.java:31-34]()

## Translation Process

The translation process converts native instructions to REIL code through the following steps:

```mermaid
sequenceDiagram
    participant NI as "Native Instruction"
    participant TE as "Translation Environment"
    participant IT as "Instruction Translator"
    participant RE as "REIL Instructions"
    
    NI->>TE: Provide instruction
    TE->>IT: Select appropriate translator
    IT->>IT: Parse operands
    IT->>IT: Apply translation rules
    IT->>RE: Generate REIL instructions
    RE->>TE: Return REIL representation
```

Each native instruction typically expands into multiple REIL instructions that capture the same behavior in a more explicit, granular way.

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java:47-172]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java:47-164]()

### Translator Interface

All instruction translators implement the `IInstructionTranslator` interface, which requires a `translate` method to convert a native instruction into a list of REIL instructions.

```mermaid
classDiagram
    class IInstructionTranslator {
        +translate(environment, instruction, instructions)
    }
    class RorTranslator {
        +translate(environment, instruction, instructions)
    }
    class RolTranslator {
        +translate(environment, instruction, instructions)
    }
    class BsfBsrTranslatorCommon {
        +translateBsfOrBsr(environment, instruction, instructions, translateBsf)
    }
    
    IInstructionTranslator <|-- RorTranslator
    IInstructionTranslator <|-- RolTranslator
```

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java:33-47]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java:33-48]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/BsfBsrTranslatorCommon.java:34-36]()

## Operand Translation

Operand translation is a critical part of the translation process, handled by the `Helpers` class which extracts, translates, and processes different types of operands.

### Operand Types and Handling

```mermaid
graph TD
    subgraph "Operand Translation"
        OperandTree["Operand Tree"] --> RegisterOp["Register Operand"]
        OperandTree --> ImmediateOp["Immediate Operand"]
        OperandTree --> MemoryOp["Memory Operand"]
        
        RegisterOp --> RegExtract["Extract Register Value"]
        ImmediateOp --> ImmLoad["Load Immediate Value"]
        MemoryOp --> AddrCalc["Calculate Memory Address"]
        AddrCalc --> MemLoad["Load from Memory"]
        
        RegExtract --> REILOperand["REIL Operand"]
        ImmLoad --> REILOperand
        MemLoad --> REILOperand
    end
```

The translation helpers handle complex cases like:
- Register extraction (sub-registers like AL, AH)
- Memory access with segment overrides
- Arithmetic within operands (e.g., `[ebx+ecx*2+2]`)

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/Helpers.java:554-734]()

## Example Translation: Rotate Instructions

Here's an examination of the RorTranslator and RolTranslator as examples of instruction translation.

### ROL (Rotate Left) Translation

The ROL instruction rotates the bits in a register to the left. The translation process:

1. Loads the source (count) and target operands
2. Calculates a rotate mask (count % register size)
3. Performs the rotation using bit shifts
4. Updates flags (CF, OF) based on the rotation results
5. Writes back the result to the target operand

```mermaid
flowchart TD
    Start["Start ROL Translation"] --> LoadOps["Load Source & Target Operands"]
    LoadOps --> CalculateMask["Calculate Rotate Mask"]
    CalculateMask --> PerformRotate["Perform Rotation via Shifts"]
    PerformRotate --> UpdateFlags["Update Status Flags"]
    UpdateFlags --> WriteBack["Write Result Back"]
```

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java:47-164]()
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RolTranslatorTest.java:57-115]()

### ROR (Rotate Right) Translation

Similar to ROL, but rotates bits to the right:

1. Loads the source (count) and target operands
2. Calculates a rotate mask (count % register size)
3. Performs the right rotation using bit shifts
4. Updates flags (CF, OF) based on the rotation results
5. Writes back the result to the target operand

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java:47-172]()
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RorTranslatorTest.java:57-174]()

## REIL Interpreter

The REIL Interpreter executes REIL instructions, simulating their effects on registers and memory. This allows for dynamic analysis of code behavior without executing the actual native instructions.

```mermaid
graph TD
    subgraph "REIL Interpreter"
        direction TB
        REILInstr["REIL Instructions"] --> Interpreter["ReilInterpreter"]
        Interpreter --> ExecEngine["Execution Engine"]
        
        subgraph "Interpreter Components"
            ExecEngine --> RegState["Register State"]
            ExecEngine --> MemState["Memory State"]
            ExecEngine --> CPUPolicy["CPU Policy"]
            ExecEngine --> InterpreterPolicy["Interpreter Policy"]
        end
        
        RegState --> Results["Execution Results"]
        MemState --> Results
    end
```

### Interpreter Workflow

1. Initialize interpreter with appropriate endianness and policies
2. Set initial register values
3. Interpret instructions one by one
4. Track register and memory state changes
5. Handle control flow through JCC instructions

Sources:
- [src/main/java/com/google/security/zynamics/reil/interpreter/ReilInterpreter.java:33-716]()
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RorTranslatorTest.java:47-54]()

### Instruction Handlers

The interpreter contains specific handlers for each REIL instruction type:

```mermaid
flowchart LR
    subgraph "Instruction Handlers"
        instruction["REIL Instruction"] --> mnemonic{"Mnemonic Code"}
        mnemonic -->|ADD| interpretAdd["interpretAdd()"]
        mnemonic -->|SUB| interpretSub["interpretSub()"]
        mnemonic -->|AND| interpretAnd["interpretAnd()"]
        mnemonic -->|OR| interpretOr["interpretOr()"]
        mnemonic -->|XOR| interpretXor["interpretXor()"]
        mnemonic -->|JCC| interpretJcc["interpretJcc()"]
        mnemonic -->|...| interpretOthers["..."]
    end
```

Sources:
- [src/main/java/com/google/security/zynamics/reil/interpreter/ReilInterpreter.java:222-279]()

## Architecture-Specific Translators

The REIL Translation System includes translators for various architectures. Each architecture has its own set of translators for different instruction types.

### x86 Translators

The x86 translators convert x86/x64 instructions to REIL. Examples include:

- `RorTranslator`: Converts ROR (rotate right) instructions
- `RolTranslator`: Converts ROL (rotate left) instructions
- `BsfBsrTranslatorCommon`: Common code for BSF/BSR (bit scan) instructions

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RorTranslator.java:32-173]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/RolTranslator.java:31-165]()
- [src/main/java/com/google/security/zynamics/reil/translators/x86/BsfBsrTranslatorCommon.java:30-128]()

## Integration with BinNavi

The REIL Translation System is a key component of BinNavi's analysis capabilities. It enables architecture-independent code analysis by providing a unified intermediate representation.

```mermaid
graph TD
    subgraph "BinNavi System"
        DisassemblyData["Disassembled Code"] --> REILTrans["REIL Translation System"]
        REILTrans --> REILCode["REIL Code"]
        REILCode --> Analysis["Code Analysis"]
        Analysis --> GUI["Graph Visualization"]
    end
```

By converting architecture-specific instructions to REIL, BinNavi can apply the same analysis techniques to code from different architectures.

Sources:
- [src/main/java/com/google/security/zynamics/reil/translators/x86/Helpers.java:38-41]()

## Testing Framework

The REIL Translation System includes a comprehensive testing framework to ensure correct translation of native instructions.

```mermaid
flowchart LR
    subgraph "Testing Framework"
        MockInstruction["Mock Instruction"] --> Translator["Instruction Translator"]
        Translator --> REILInstructions["REIL Instructions"]
        REILInstructions --> REILInterpreter["REIL Interpreter"]
        REILInterpreter --> RegisterState["Register State"]
        RegisterState --> Assertions["Assertions"]
    end
```

Test cases typically:
1. Set up initial register state
2. Create a mock instruction
3. Translate the instruction to REIL
4. Interpret the REIL instructions
5. Verify final register state matches expected values

Sources:
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RorTranslatorTest.java:47-174]()
- [src/test/java/com/google/security/zynamics/reil/translators/x86/RolTranslatorTest.java:47-115]()

## Conclusion

The REIL Translation System is a powerful component of BinNavi that enables architecture-independent analysis of binary code. By translating native instructions to a simplified intermediate representation, it provides a common foundation for analyzing and understanding code across different CPU architectures.

For more detailed information on specific architecture translations, refer to the child pages:
- [x86 Translation](#6.1)
- [ARM Translation](#6.2) 
- [MIPS Translation](#6.3)
- [PowerPC Translation](#6.4)
- [REIL Interpreter](#6.5)

---

