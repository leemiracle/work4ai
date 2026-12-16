<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/dncil · page 5 Glossary · fetched 2026-11-16 -->

# 5. Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dncil/cil/enums.py](dncil/cil/enums.py)
- [dncil/cil/opcode.py](dncil/cil/opcode.py)
- [dncil/clr/token.py](dncil/clr/token.py)
- [setup.py](setup.py)

</details>



This page provides definitions and technical context for Common Intermediate Language (CIL), Common Language Runtime (CLR), and `dncil`-specific terminology, alongside direct code pointers to their implementations within the codebase.

---

## 5.1 Overview and Architecture Domain

To bridge high-level .NET architecture concepts with the `dncil` Python codebase, the following diagram maps conceptual domain terms to concrete code entities and classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PE["Portable Executable"]
        DNFile["dnfile Library"]
        CLR["Common Language Runtime"]
        CIL["Common Intermediate Language"]
    end

    subgraph "Code Entity Space"
        SetupPy["setup.py"]
        TokenClass["dncil/clr/token.py:Token"]
        OpCodeClass["dncil/cil/opcode.py:OpCode"]
        InstructionClass["dncil/cil/instruction.py:Instruction"]
        BodyClass["dncil/cil/body/__init__.py:CilMethodBody"]
    end

    PE -->|Parsed by| DNFile
    DNFile -->|Provides offsets for| BodyClass
    CIL -->|Disassembled into| InstructionClass
    InstructionClass -->|Contains| OpCodeClass
    InstructionClass -->|References| TokenClass
```
*Sources: [`README.md:9-35`](), [`setup.py:40-52`](), [`dncil/clr/token.py:12-46`](), [`dncil/cil/opcode.py:17-37`]()*

---

## 5.2 Term Definitions and Code Pointers

### Argument
* **Definition**: A value object representing a parameter passed to a managed method (e.g., `arg.0`, `arg.1`). Instructions reference arguments by index or short-form offsets.
* **Code Pointer**: [`dncil/clr/token.py`](()) (Managed parameters are decoded during operand resolution).

### CIL (Common Intermediate Language)
* **Definition**: The CPU-agnostic instruction set defined by the CLI specification. Managed source code compiles into CIL instructions, which are executed by the CLR.
* **Code Pointer**: [`README.md:9-10`](), [`dncil/cil/opcode.py:50-2125`]().

### CLR (Common Language Runtime)
* **Definition**: The execution engine for .NET applications that provides services such as memory management, exception handling, and JIT compilation of CIL to native machine code.
* **Code Pointer**: [`README.md:35-35`]().

### Exception Handler Clause
* **Definition**: A structured exception handling block (Try, Catch, Filter, Fault, Finally) associated with a method body, detailing offsets and lengths for protected blocks and handlers.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Flow Control
* **Definition**: An enumeration classifying how an instruction affects control flow execution (e.g., `Branch`, `Cond_Branch`, `Call`, `Next`, `Return`, `Throw`).
* **Code Pointer**: [`dncil/cil/enums.py:248-262`]().

### InitLocals
* **Definition**: A method header flag instructing the CLR whether to zero-initialize local variables upon method entry.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Local
* **Definition**: A value object representing a local variable allocated within the stack frame of a managed method.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Local Var Sig Token
* **Definition**: A metadata token pointing to the local variable signature blob in the metadata blob heap, describing the types of all local variables in a method.
* **Code Pointer**: [`dncil/clr/token.py:12-46`]().

### Macro Opcode
* **Definition**: High-level pseudo-opcodes (`OpCodeType.Macro`) that are expanded or shorthand representations of primitive opcodes (e.g., `ldloc.0`, `ldarg.s`).
* **Code Pointer**: [`dncil/cil/enums.py:264-276`](), [`dncil/cil/opcode.py:71-239`]().

### Metadata Token
* **Definition**: A 32-bit integer identifier consisting of a table index (upper 8 bits) and a row index (lower 24 bits) referencing a row in a .NET metadata table.
* **Code Pointer**: [`dncil/clr/token.py:12-46`]().

### Method Body
* **Definition**: The container structure for a managed method's header, CIL instruction stream, and optional exception handling sections.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### MethodBodyFormatError
* **Definition**: An exception raised when parsing malformed or truncated method headers, instructions, or exception handler tables.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Mnemonic
* **Definition**: The human-readable string representation of a CIL instruction operation (e.g., `nop`, `ldstr`, `call`).
* **Code Pointer**: [`dncil/cil/opcode.py:17-49`]().

### MoreSects
* **Definition**: A method header flag indicating the presence of additional trailing sections (such as exception handler tables) following the main instruction stream.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### Opcode
* **Definition**: The binary operation code (1 or 2 bytes) defining a CIL instruction's behavior, stack operations, and operand type.
* **Code Pointer**: [`dncil/cil/opcode.py:17-49`]().

### Operand Type
* **Definition**: An enumeration specifying the format and size of an instruction's operand (e.g., `InlineNone`, `InlineBrTarget`, `InlineMethod`, `ShortInlineVar`).
* **Code Pointer**: [`dncil/cil/enums.py`](()).

### PE (Portable Executable)
* **Definition**: The file format for executables, object code, and DLLs used in Windows and .NET environments, containing headers, sections, and .NET metadata directories.
* **Code Pointer**: [`README.md:35-35`]().

### Prefix Opcode
* **Definition**: An opcode (`OpCodeType.Prefix`) that modifies the behavior of the immediately following instruction (e.g., `volatile.`, `unaligned.`).
* **Code Pointer**: [`dncil/cil/enums.py:264-276`]().

### RID (Row Identifier)
* **Definition**: The lower 24 bits of a metadata token that specifies the 1-based row index within a specific metadata table.
* **Code Pointer**: [`dncil/clr/token.py:15-25`]().

### RVA (Relative Virtual Address)
* **Definition**: The offset of a section or structure from the base address where the image is loaded into memory.

### Stack Behaviour
* **Definition**: An enumeration defining how an instruction pushes values onto or pops values off the evaluation stack (`StackBehaviour.Push0`, `StackBehaviour.Pop1`, etc.).
* **Code Pointer**: [`dncil/cil/opcode.py:27-36`]().

### Table Index
* **Definition**: The upper 8 bits of a metadata token indicating which metadata table (e.g., `TypeDef`, `MethodDef`, `MemberRef`) is being referenced.
* **Code Pointer**: [`dncil/clr/token.py:17-30`]().

### Tiny/Fat Format
* **Definition**: The two primary header formats for method bodies. Tiny format uses a 1-byte header for short methods without locals or extra sections; fat format uses a 12-byte header supporting larger code sizes, local variables, and exception handlers.
* **Code Pointer**: [`dncil/cil/body/__init__.py`](()).

### User String Heap (#US)
* **Definition**: The metadata heap storing literal user strings referenced by `ldstr` instructions via string tokens.
* **Code Pointer**: [`dncil/clr/token.py:58-66`]().

---

## 5.3 Token and Instruction Parsing Relationships

```mermaid
graph TD
    subgraph "Token Domain"
        Token["Token (0x70000001)"]
        RID["rid property: lower 24 bits"]
        Table["table property: upper 8 bits"]
        StringTok["StringToken (#US Heap)"]
    end

    subgraph "Instruction Domain"
        Insn["Instruction"]
        Op["OpCode"]
        Operand["Operand Value"]
    end

    Token --> RID
    Token --> Table
    Token <|-- StringTok
    Insn --> Op
    Insn --> Operand
    Operand -->|Encodes| Token
```
*Sources: [`dncil/clr/token.py:12-66`](), [`dncil/cil/opcode.py:17-49`]()*