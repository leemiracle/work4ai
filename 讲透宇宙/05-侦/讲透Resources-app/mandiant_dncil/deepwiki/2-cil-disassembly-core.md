<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · page 2 CIL Disassembly Core · fetched 2026-11-16 -->

# CIL Disassembly Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dncil/cil/__init__.py](dncil/cil/__init__.py)

</details>



The `dncil/cil` package serves as the core parsing and disassembly engine of `dncil`, translating raw byte streams or .NET metadata structures into structured Common Intermediate Language (`CIL`) method bodies, instructions, and exception handlers. 

This parent page provides a high-level architectural overview of the core disassembly components, including method bodies, readers, instructions, opcode tables, and error handling. For deep technical implementation details, refer to the respective child pages linked below.

```mermaid
graph TD
    subgraph "CIL Disassembly Core Architecture"
        A["CilMethodBody"] --> B["CilMethodBodyReaderBase"]
        B --> C["Instruction"]
        C --> D["OpCode"]
    end
```
Sources: [README.md:50-93]()

---

## 2.1. Method Body Parsing (`CilMethodBody`)

Managed methods in .NET are structured using either tiny or fat method headers, determined by flags embedded in the initial byte of the method body. The `CilMethodBody` class manages the parsing of these headers, code size calculations, and the iteration loop that decodes raw bytes into individual instructions.

For details, see [Method Body Parsing (CilMethodBody)](#2.1).

Sources: [README.md:50-70]()

---

## 2.2. Method Body Readers

Method body readers provide an abstract interface (`CilMethodBodyReaderBase`) and concrete implementations (such as `CilMethodBodyReaderBytes`) to handle the sequential extraction of primitive types, metadata tokens, branch targets, and operands from method byte streams. 

For details, see [Method Body Readers](#2.2).

Sources: [README.md:19-35]()

---

## 2.3. Instructions

Each individual `CIL` instruction is represented by the `Instruction` class. It encapsulates the instruction's byte offset, opcode, variable-length operand, total size, mnemonic string, and helper predicates (such as `is_ldstr()`) to simplify analysis patterns.

For details, see [Instructions](#2.3).

Sources: [README.md:71-93]()

---

## 2.4. Opcode Tables and Enums

The package maintains a centralized registry of opcodes (`OpCode` and `OpCodes`) supporting both single-byte and multi-byte instruction prefixes. Associated enums such as `OperandType`, `FlowControl`, `StackBehaviour`, and `CorILMethod` define how opcodes behave and how their operands are parsed.

For details, see [Opcode Tables and Enums](#2.4).

Sources: [README.md:71-93]()

---

## 2.5. Error Handling

Malformed method headers, unexpected end-of-stream conditions, or invalid instruction encodings are managed through `MethodBodyFormatError`. This ensures that corruption during header, instruction, or section parsing is cleanly caught and reported.

For details, see [Error Handling](#2.5).

Sources: [README.md:9-15]()

---

```mermaid
graph TD
    subgraph "Parsing Flow Space"
        RawBytes["RawMethodBytes"] --> Reader["CilMethodBodyReaderBytes"]
        Reader --> Body["CilMethodBody"]
        Body --> Insn["Instruction"]
    end
```
Sources: [README.md:50-93]()

---

