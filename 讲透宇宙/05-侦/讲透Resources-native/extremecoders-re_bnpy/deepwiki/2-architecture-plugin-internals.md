<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/bnpy · page 2 Architecture Plugin Internals · fetched 2026-11-16 -->

# Architecture Plugin Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)

</details>



The core implementation of the Python 2.7 architecture plugin is centralized in `__init__.py` [__init__.py:1-89]. The module defines the `Python` class which inherits from Binary Ninja's base `Architecture` class [__init__.py:7]. This page provides a high-level overview of the `Python` architecture class, its callback structure, and how it interfaces with Binary Ninja to support Python bytecode analysis.

```mermaid
title "Python Architecture Plugin Class Hierarchy"
graph TD
    Parent["binaryninja.Architecture"] --> PythonClass["Python"]
    PythonClass --> MethodInfo["Python.perform_get_instruction_info"]
    PythonClass --> MethodText["Python.perform_get_instruction_text"]
    PythonClass --> MethodIL["Python.perform_get_instruction_low_level_il"]
    PythonClass --> MethodReg["Python.register"]
```
Sources: `__init__.py:7-89`

---

## 2.1. Instruction Decoding and Control Flow

The `perform_get_instruction_info` method [__init__.py:16-52] is responsible for parsing raw bytecode streams, determining instruction lengths (1 or 3 bytes), and identifying control flow transfers. It unpacks the first byte as an opcode and checks it against Python standard library disassembly definitions (`dis.opmap`) [__init__.py:17-22]. Instructions requiring arguments utilize `dis.HAVE_ARGUMENT` as a threshold to parse a 2-byte signed integer operand [__init__.py:27-36]. Control flow destinations and branch types—such as conditional jumps, unconditional loops, and function returns—are registered via `InstructionInfo.add_branch` [__init__.py:30-51].

For detailed information on opcode unpacking, argument thresholds, and branch mappings, see [Instruction Decoding and Control Flow](#2.1).

Sources: `__init__.py:16-52`

---

## 2.2. Disassembly Text Rendering

Textual representation and disassembly formatting are handled by the `perform_get_instruction_text` method [__init__.py:55-81]. This callback parses the instruction stream, instantiates `InstructionTextToken` elements [__init__.py:66], and applies appropriate token types (`InstructionToken`, `OperandSeparatorToken`, `PossibleAddressToken`, and `IntegerToken`) [__init__.py:66-78]. It differentiates between absolute jumps (`dis.hasjabs`) and relative jumps (`dis.hasjrel`) [__init__.py:72-76] to compute accurate target addresses for rendering.

For detailed information on token types, operand padding, and address resolution, see [Disassembly Text Rendering](#2.2).

Sources: `__init__.py:55-81`

---

## 2.3. Registration and Limitations / Roadmap

The plugin registers the architecture with Binary Ninja using `Python.register()` at module initialization [__init__.py:89]. Low-level intermediate language (LLIL) lifting is currently stubbed out via `perform_get_instruction_low_level_il`, which returns `None` [__init__.py:84-86], meaning advanced analysis features relying on LLIL are not yet supported.

```mermaid
title "Binary Ninja Core Integration Flow"
graph TD
    Init["__init__.py"] --> Reg["Python.register"]
    Reg --> BN["BinaryNinja Architecture Registry"]
    BN --> Info["perform_get_instruction_info"]
    BN --> Text["perform_get_instruction_text"]
    BN --> IL["perform_get_instruction_low_level_il (Unimplemented)"]
```
Sources: `__init__.py:84-89`

For detailed information on architecture registration, unimplemented LLIL lifting, and future roadmap items, see [Registration and Limitations / Roadmap](#2.3).

Sources: `__init__.py:84-89`

---

