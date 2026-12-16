<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dex.py](dex.py)
- [helpers.py](helpers.py)
- [instructions.py](instructions.py)
- [mocks.py](mocks.py)
- [vm.py](vm.py)

</details>



## Purpose and Scope
This page defines the core terminology, data structures, and architectural abstractions used across the Katalina Dalvik bytecode emulator codebase. It links high-level concepts (such as execution states, binary file formats, and emulation helpers) directly to their implementing classes, functions, and files in the repository.

---

## 1. DEX (Dalvik Executable)
The binary container format optimized for the Dalvik Virtual Machine (`.dex`), housing Android application classes, methods, fields, and bytecode. In Katalina, the DEX file structure is parsed using Kaitai Struct definitions [dex.py:1-30]().

- **Key Class**: `Dex` [dex.py:18-](), `Dex.HeaderItem` [dex.py:52-]().
- **Role**: Serves as the immutable metadata and bytecode container read during VM initialization [vm.py:22-23]().

```mermaid
graph TD
    A["FileBytes"] --> B["Dex.__init__"]
    B --> C["Dex.HeaderItem"]
    C --> D["Dex.MapList"]
    C --> E["Dex.ClassDefs"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping for DEX parsing structures.*

Sources: `dex.py:1-30`, `dex.py:52-93`, `vm.py:22-23`

---

## 2. FQCN & FQFN
- **FQCN (Fully Qualified Class Name)**: The absolute path and name of a Java/Android class, expressed in Dalvik descriptor format (e.g., `Ljava/lang/String;`).
- **FQFN (Fully Qualified Function Name)**: A fully qualified method identifier combining the class name, method name, and prototype descriptor [vm.py:70-71]().

- **Key Function**: `VM.get_fqfn(m_id)` [vm.py:70-71]() which formats `self.dex.method_ids[m_id]` into readable signatures.
- **Usage**: Employed extensively by the logging handler and mock dispatch engine to track execution traces.

Sources: `vm.py:70-71`, `mocks.py:16`

---

## 3. Registers (`v`) and Wide Registers
- **Registers (`v`)**: Virtual CPU registers allocated per method frame, represented as a Python list `method.v` inside the execution context.
- **Wide Registers**: 64-bit values (such as `long` and `double`) that span two adjacent register indices (`vA` and `vA + 1`). 
- **Implementation**: Handled explicitly during move, return, and math operations to prevent truncation [instructions.py:135-143](), [instructions.py:166-174](), [instructions.py:201-205]().

```mermaid
graph TD
    A["InstructionExecution"] --> B["Move.execute"]
    A --> C["Return.execute"]
    B --> D["WideRegisterSplit vA and vA+1"]
    C --> E["WideReturnTuple (vA, vA+1)"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Figure 2: Register width handling across execution flows.*

Sources: `instructions.py:135-143`, `instructions.py:166-174`, `instructions.py:201-205`

---

## 4. Nibble
A 4-bit quantity packed two to a byte within Dalvik instruction streams.
- **Key Functions**: `nibble_at()` [helpers.py:13-14](), `lsb()` [helpers.py:5-6](), and `msb()` [helpers.py:9-10]().
- **Role**: Used by `Instruction.decode_args_by_format()` to unpack operand specifiers and register indexes from compact bytecode representations [instructions.py:35-80]().

Sources: `helpers.py:1-15`, `instructions.py:35-80`

---

## 5. Clinit (`<clinit>`)
The static class initializer method in Java bytecode (`<clinit>`).
- **Key Location**: `VM.call_method_by_id()` [vm.py:151-154]().
- **Role**: Automatically invoked by the VM the first time a class is referenced or instantiated, ensuring static fields and blocks are initialized before execution proceeds [vm.py:151-154]().

Sources: `vm.py:148-154`

---

## 6. Denylist (`deny_list`)
A security/performance filter mechanism that prevents the emulator from stepping into specific heavy or recursive methods.
- **Key Variable**: `deny_list` in `VM.__init__` [vm.py:21](), stored as `self.method_denylist` [vm.py:37]().
- **Role**: Checked prior to invoking external or internal method calls [vm.py:118-122](); matching methods return `None` immediately.

Sources: `vm.py:21`, `vm.py:37`, `vm.py:118-122`

---

## 7. Mock (`try_to_mock_method`)
A native Python substitution for standard Java/Android library methods that cannot or should not be emulated instruction-by-instruction.
- **Key Function**: `try_to_mock_method` [mocks.py:19-](), invoked from `VM.call_method_at_offset()` [vm.py:113]().
- **Role**: Intercepts unresolvable or native API calls (e.g., `String.valueOf`, `Base64.decode`), executes equivalent Python logic, and writes return values to `memory.last_return` [mocks.py:19-188]().

Sources: `mocks.py:1-188`, `vm.py:113`

---

## 8. ALU (Arithmetic Logic Unit)
The central helper module executing mathematical, logical, and bitwise shift operations for Dalvik instructions.
- **Key Function**: `alu_op(op, operand, b, c)` [helpers.py:38-111]().
- **Role**: Handles addition, subtraction, multiplication, division, modulo, bitwise AND/OR/XOR, and logical/arithmetic shifts with explicit 32-bit and 64-bit boundaries [helpers.py:50-96]().

Sources: `helpers.py:38-111`

---

## 9. VLQ (Variable Length Quantity) / LEB128
A compression format used in DEX files to store integers of varying magnitudes using variable numbers of bytes.
- **Key Dependency**: `vlq_base128_le.py` imported by `dex.py:15`().
- **Role**: Decodes delta-encoded indices (such as method index diffs in class definitions) within binary table structures.

Sources: `dex.py:15`, `vlq_base128_le.py`

---

## 10. Map List (`MapList`)
A structural table of contents contained within a DEX file header.
- **Key Class**: `Dex.MapList` [dex.py:94-106]().
- **Role**: Specifies the exact offsets, sizes, and types of all major sections (string IDs, type IDs, method IDs, class definitions) inside the binary file.

Sources: `dex.py:94-106`