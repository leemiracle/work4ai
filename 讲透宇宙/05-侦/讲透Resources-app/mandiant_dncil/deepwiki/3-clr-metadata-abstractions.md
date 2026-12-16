<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · page 3 CLR Metadata Abstractions · fetched 2026-11-16 -->

# CLR Metadata Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dncil/clr/__init__.py](dncil/clr/__init__.py)

</details>



The `dncil/clr` package provides the foundational metadata abstractions required to interpret CIL instruction operands [dncil/clr/__init__.py:1-1](). In Common Intermediate Language (CIL) execution, instructions frequently reference external metadata tokens (such as types, methods, fields, and user strings) or frame-local constructs (such as method arguments and local variables). This module bridges raw binary operands and structured Python representations.

For detailed information, refer to the child pages:
- [Metadata Tokens](#3.1) — Token bit layout, table identifiers, and specialized token wrappers.
- [Arguments and Locals](#3.2) — Value objects representing method parameters and stack locals, including equality and hashing semantics.

---

## Overview of CLR Operands

When parsing instruction streams, the disassembly core encounters operands that point outside the immediate instruction stream into the .NET PE metadata tables or the method's local variable signature. The `dncil/clr` abstractions categorize these operands to ensure type safety and straightforward manipulation during analysis.

```mermaid
graph TD
    sub:Instruction["Instruction Operand"] --> tok["Metadata Token"]
    sub:Instruction --> arg["Argument"]
    sub:Instruction --> loc["Local Variable"]

    tok --> |"References"| md["Metadata Tables / #US Heap"]
    arg --> |"References"| param["Method Parameters"]
    loc --> |"References"| lvars["Local Variable Signature"]

    style sub:Instruction fill:none,stroke:#000,stroke-width:2px
    style tok fill:none,stroke:#000,stroke-width:2px
    style arg fill:none,stroke:#000,stroke-width:2px
    style loc fill:none,stroke:#000,stroke-width:2px
    style md fill:none,stroke:#000,stroke-width:2px
    style param fill:none,stroke:#000,stroke-width:2px
    style lvars fill:none,stroke:#000,stroke-width:2px
```
*Sources: [dncil/clr/__init__.py:1-1]()*

---

## Metadata Tokens

Metadata tokens in .NET are 4-byte integers where the upper byte designates the metadata table (e.g., `TypeDef`, `MethodDef`, `MemberRef`) and the lower three bytes represent the Row Index (RID). The `dncil` library models these tokens to enable clean identification and manipulation without requiring full metadata parsing engines out of the box, while remaining compatible with external resolvers like `dnfile`.

For details, see [Metadata Tokens](#3.1).

*Sources: [dncil/clr/__init__.py:1-1]()*

---

## Arguments and Locals

Instructions like `ldarg`, `stloc`, and their optimized variants reference method arguments and local variables by index. The `dncil/clr` package defines dedicated value objects to encapsulate these entities, providing robust equality, hashing semantics, and clear differentiation between stack-allocated local variables and method parameters.

For details, see [Arguments and Locals](#3.2).

*Sources: [dncil/clr/__init__.py:1-1]()*

---

## Code Entity Mapping

The following diagram maps the high-level concepts of CLR metadata and stack storage to their corresponding conceptual design spaces within the `dncil/clr` package.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Token["Metadata Token"]
        NL_String["User String"]
        NL_Arg["Method Argument"]
        NL_Local["Local Variable"]
    end

    subgraph "CodeEntitySpace"
        CE_Init["dncil/clr/__init__.py"]
        CE_Invalid["InvalidToken"]
        CE_String["StringToken"]
        CE_ArgObj["Argument"]
        CE_LocalObj["Local"]
    end

    NL_Token --> CE_Init
    NL_String --> CE_String
    NL_Arg --> CE_ArgObj
    NL_Local --> CE_LocalObj

    style NL_Token fill:none,stroke:#000,stroke-width:2px
    style NL_String fill:none,stroke:#000,stroke-width:2px
    style NL_Arg fill:none,stroke:#000,stroke-width:2px
    style NL_Local fill:none,stroke:#000,stroke-width:2px
    style CE_Init fill:none,stroke:#000,stroke-width:2px
    style CE_Invalid fill:none,stroke:#000,stroke-width:2px
    style CE_String fill:none,stroke:#000,stroke-width:2px
    style CE_ArgObj fill:none,stroke:#000,stroke-width:2px
    style CE_LocalObj fill:none,stroke:#000,stroke-width:2px
```
*Sources: [dncil/clr/__init__.py:1-1]()*

---

