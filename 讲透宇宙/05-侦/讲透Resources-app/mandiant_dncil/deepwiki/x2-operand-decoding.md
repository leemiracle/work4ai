<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · extra page Operand Decoding · fetched 2026-11-16 -->

# Operand Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/cil/body/reader.py](dncil/cil/body/reader.py)
- [dncil/cil/enums.py](dncil/cil/enums.py)

</details>



## Purpose and Scope

This page details the operand decoding mechanisms implemented in the `dncil` package. Specifically, it covers the `CilMethodBodyReaderBase` class and its concrete methods responsible for parsing variable-length instruction operands following CIL opcode prefixes, computing branch targets, unpacking inline switch tables, resolving local variables and method arguments, and instantiating CLR metadata token wrappers.

Sources: `[dncil/cil/body/reader.py:30-185]()`, `[dncil/cil/enums.py:12-277]()`

---

## 1. The OperandType Dispatch Mechanism

Instruction operands in Common Intermediate Language (CIL) vary in size and format depending on the instruction's `OperandType`. The `CilMethodBodyReaderBase` class provides a suite of specialized reader functions mapped to these operand types, abstracting stream manipulation and primitive unpacking.

```mermaid
graph TD
    A["CilMethodBodyReaderBase"] --> B["read_inline_none"]
    A --> C["read_inline_i / read_inline_i8"]
    A --> D["read_inline_br_target"]
    A --> E["read_inline_switch"]
    A --> F["read_inline_field / read_inline_method"]
    A --> G["read_inline_string"]
    
    B --> H["Returns (None, b'')"]
    C --> I["Returns (int/float, raw_bytes)"]
    D --> J["Computes Absolute Target Offset"]
    E --> K["Parses Count and Branch Array"]
    F --> L["Returns Token"]
    G --> M["Returns StringToken"]
```
*Figure 1: Operand Reader Dispatch Architecture in Code Entity Space.*

Sources: `[dncil/cil/body/reader.py:30-185]`, `[dncil/cil/enums.py:12-277]`

---

## 2. Branch Target Computation

Conditional and unconditional branch instructions in CIL include inline branch offsets (either 8-bit short forms or 32-bit full forms). The reader calculates absolute instruction offsets for targets using the current instruction's offset, its total size, and the unpacked signed offset value.

Method `read_inline_br_target` reads a 32-bit signed integer (`read_int32`) and resolves the target offset relative to the end of the current instruction:

$$\text{Target Offset} = \text{insn.offset} + \text{insn.size} + \text{branch\_offset}$$

```mermaid
graph LR
    subcode["Stream Pointer"] -->|"Read int32"| Unpack["CilMethodBodyReaderBase._unpack"]
    Unpack -->|"branch_offset"| Calc["CilMethodBodyReaderBase.read_inline_br_target"]
    Calc -->|"insn.offset + insn.size + branch_offset"| Target["Absolute Target Offset"]
```
*Figure 2: Branch Target Resolution Data Flow.*

Sources: `[dncil/cil/body/reader.py:113-120]()`

---

## 3. Inline Switch Decoding

The `switch` CIL instruction takes a variable-length operand table consisting of a 32-bit integer count followed by an array of 32-bit signed branch offsets. 

The `read_inline_switch` method performs the following steps:
1. Reads the count of branch targets using `read_uint32`.
2. Calculates the absolute boundary offset after the instruction and its table.
3. Iterates to parse each individual branch offset from the stream.

Sources: `[dncil/cil/body/reader.py:173-185]()`

---

## 4. Variable and Argument Resolution

Method bodies frequently load or store local variables and method arguments (`arg` and `loc` families of instructions). The reader exposes `is_arg_operand_instruction` to classify instructions that operate on method parameters, distinguishing them from local variable accesses.

Instructions checked by `is_arg_operand_instruction` include:
* `Ldarg`, `Ldarg_S`, `Ldarga`, `Ldarga_S`, `Starg`, `Starg_S`

Sources: `[dncil/cil/body/reader.py:62-72]()`, `[dncil/cil/enums.py:107-114]`, `[dncil/cil/enums.py:207-208]`

---

## 5. Token Operands

CIL instructions referencing metadata tables (such as fields, methods, signatures, and strings) embed 32-bit metadata tokens. `CilMethodBodyReaderBase` provides dedicated helper methods to wrap these raw integers into domain-specific token objects:

* `read_inline_field`: Unpacks a 32-bit uint and wraps it in a `Token` instance representing a field metadata entry.
* `read_inline_method`: Unpacks a 32-bit uint and wraps it in a `Token` instance representing a method metadata entry.
* `read_inline_sig`: Unpacks a 32-bit uint and wraps it in a `Token` instance representing a standalone signature.
* `read_inline_string`: Unpacks a 32-bit uint and wraps it in a `StringToken` instance pointing to the User String (`#US`) heap.

Sources: `[dncil/cil/body/reader.py:121-172]()`, `[dncil/clr/token.py]`

---

