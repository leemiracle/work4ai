<!-- source: DeepWiki mcp.deepwiki.com · repo Big5-sec/pcode2code · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pcode2code/pcode2code.py](pcode2code/pcode2code.py)

</details>



## Purpose and Scope
This page provides precise technical definitions for domain concepts, architectural constructs, exception types, and specific opcode identifiers used throughout the `pcode2code` codebase and its associated analysis pipeline. Each term includes code pointers and references to its role in transforming VBA bytecode back into high-level source code.

Sources: [pcode2code/pcode2code.py:1-4038](), [README.md:1-187]()

---

## Domain and External Terms

### OLE2 and vbaProject.bin
* **Definition**: OLE2 (Object Linking and Embedding, version 2) is the Microsoft Compound File Binary Format used by legacy and macro-enabled Microsoft Office documents (`.docm`, `.xlsm`). Inside this container structure, VBA source code and compiled p-code are stored within a specific binary storage stream named `vbaProject.bin`.
* **Code Pointers**: Handled externally by `pcodedmp` and ingested into `pcode2code/pcode2code.py` via `parseInput`.

Sources: [README.md:5-102]()

### VBA Stomping and EvilClippy
* **Definition**: VBA stomping is a technique where the human-readable source code stream inside an Office document's `vbaProject.bin` is deleted or corrupted while leaving the compiled p-code (bytecode) intact. [EvilClippy](https://github.com/outflanknl/EvilClippy) is a cross-platform utility used by attackers and testers to perform VBA stomping. When opened by an Office application, the engine executes the valid p-code directly without checking the missing source code.
* **Code Pointers**: Discussed in the context of input processing requirements [README.md:1-105]().

Sources: [README.md:1-118]()

### pcodedmp
* **Definition**: A specialized disassembler created by Dr. Vesselin Bontchev (`@VessOnSecurity`) that parses `vbaProject.bin` streams and outputs a human-readable text representation of VBA p-code opcodes. `pcode2code` acts as a downstream processing interface for `pcodedmp` output.
* **Code Pointers**: Ingestion and parsing logic handling `pcodedmp` outputs are initialized via `process()` and `parseInput`.

Sources: [pcode2code/pcode2code.py:7](), [README.md:5-115]()

---

## Architectural and Codebase Terms

### stream
* **Definition**: Represents a distinct VBA module section within an Office document (such as `VBA/ThisDocument` or a custom module container) processed during parsing.
* **Code Pointers**: Header strings matched during stream parsing `[pcode2code/pcode2code.py]()`.

Sources: [README.md:74]()

### line block
* **Definition**: A logical unit of instruction or declaration grouping in the `pcodedmp` intermediate representation, corresponding to individual lines or multi-line constructs parsed by `parseInput`.
* **Code Pointers**: Processed within the parsing and orchestration layer `[pcode2code/pcode2code.py]()`.

Sources: [pcode2code/pcode2code.py:1-200]()

### opstack
* **Definition**: The instance of the `Stack` class managed within the `Operations` class to model operand evaluation, argument passing, and expression reconstruction during opcode translation.
* **Code Pointers**: Initialized in `Operations.__init__` `[pcode2code/pcode2code.py:72-73]()`.

Sources: [pcode2code/pcode2code.py:39-73]()

### Pcode2codeException
* **Definition**: A custom exception class used to distinguish expected parsing or decompilation errors handled by the tool from generic Python runtime exceptions.
* **Code Pointers**: Defined at `[pcode2code/pcode2code.py:33-37]()`.

Sources: [pcode2code/pcode2code.py:33-37]()

### indentincrease_future
* **Definition**: An internal boolean control flag within the `Operations` class that dictates whether the current indentation level should be incremented immediately after processing the current command (e.g., entering a block structure).
* **Code Pointers**: Defined in `Operations.__init__` at `[pcode2code/pcode2code.py:75]()`.

Sources: [pcode2code/pcode2code.py:75]()

---

## Opcode and Syntax Terms

### LitDI2
* **Definition**: A literal bytecode instruction representing a short integer (2-byte) constant pushed onto the evaluation stack.
* **Code Pointers**: Handled in opcode translation mapping `[pcode2code/pcode2code.py:36-60]()`.

Sources: [README.md:36]()

### ArgsCall
* **Definition**: An opcode representing a subroutine call with arguments, translating stack-based parameters into standard VBA call syntax.
* **Code Pointers**: Mapped in `Operations.ops` dictionary to `self.argscall` at `[pcode2code/pcode2code.py:144]()`.

Sources: [pcode2code/pcode2code.py:144]()

### VarDefn
* **Definition**: An opcode and parsing token representing variable declarations with specific types (e.g., `Dim exec As String`).
* **Code Pointers**: Processed during variable declaration and scope parsing in `[pcode2code/pcode2code.py]()`.

Sources: [README.md:31]()

---

## System-to-Code Mapping Diagrams

### Domain Ingestion to Code Execution Architecture
The following diagram bridges high-level domain concepts (Natural Language Space) to specific Python classes and methods in the codebase (Code Entity Space).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        OLE2["OLE2 Document / vbaProject.bin"]
        Stomped["VBA Stomping (EvilClippy)"]
        Disassembly["pcodedmp Bytecode Output"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Parser["Parser Class / parseInput"]
        StackEngine["Stack Class (opstack)"]
        OpEngine["Operations Class (ops mapping)"]
        Output["Decompiled VBA Output"]
    end

    OLE2 --> Parser
    Stomped --> Parser
    Disassembly --> Parser
    Parser --> StackEngine
    StackEngine --> OpEngine
    OpEngine --> Output

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [README.md:1-118](), [pcode2code/pcode2code.py:33-166]()

### Operand Evaluation and Stack Mechanics
This diagram maps abstract bytecode operations to the underlying stack structure and transformation methods in `pcode2code`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Literal["Literal Values (LitDI2, LitStr)"]
        Arguments["Function Arguments (ArgsCall, ArgsLd)"]
        Expression["Reconstructed VBA Expression"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PushOp["Stack.push()"]
        PopOp["Stack.pop()"]
        OpMethods["Operations.argscall() / Operations.ld()"]
        Format["Formatted VBA String"]
    end

    Literal --> PushOp
    Arguments --> PushOp
    PushOp --> PopOp
    PopOp --> OpMethods
    OpMethods --> Format
    Format --> Expression

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [pcode2code/pcode2code.py:39-69](), [pcode2code/pcode2code.py:70-166]()