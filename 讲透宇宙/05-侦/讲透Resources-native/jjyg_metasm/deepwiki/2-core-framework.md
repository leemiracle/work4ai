<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 2 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/cpu/ia32/render.rb](metasm/cpu/ia32/render.rb)
- [metasm/decode.rb](metasm/decode.rb)
- [metasm/encode.rb](metasm/encode.rb)
- [metasm/exe_format/main.rb](metasm/exe_format/main.rb)
- [metasm/exe_format/shellcode.rb](metasm/exe_format/shellcode.rb)
- [metasm/main.rb](metasm/main.rb)
- [metasm/parse.rb](metasm/parse.rb)
- [metasm/render.rb](metasm/render.rb)

</details>



The core framework of Metasm provides the foundational primitives and shared infrastructure upon which all subsystems—assemblers, disassemblers, compilers, debuggers, and binary format parsers—are built. It establishes standard abstractions for symbolic expressions, binary buffers, CPU instruction definitions, assembly parsing pipelines, and executable file wrappers.

Sources: `metasm/main.rb:20-95`, `metasm/exe_format/main.rb:15-38`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Sym["SymbolicExpression"]
        BinBuf["BinaryDataBuffer"]
        Proc["ProcessorContext"]
        Exe["ExecutableContainer"]
    end

    subgraph "CodeEntitySpace"
        Expr["Metasm::Expression"]
        ED["Metasm::EncodedData"]
        CPUClass["Metasm::CPU"]
        EF["Metasm::ExeFormat"]
    end

    Sym --> Expr
    BinBuf --> ED
    Proc --> CPUClass
    Exe --> EF
```
Sources: `metasm/main.rb:20-38`, `metasm/decode.rb:14-123`, `metasm/exe_format/main.rb:15-23`

---

## 2.1. Expression, EncodedData and Relocations

Metasm relies heavily on symbolic computation to handle unresolved addresses, offsets, and relocations during assembly and disassembly. The `Expression` class implements a symbolic expression tree supporting arithmetic operations and constant reduction, while `Indirection` (`Metasm::Indirection`) models symbolic pointer dereferences with explicit memory access sizes (`byte`, `word`, `dword`, `qword`) [metasm/decode.rb:14-66]().

Binary manipulation is handled by `EncodedData`, which acts as a buffer combining raw byte strings, virtual sizes, alignment markers, export tables, and relocation records [metasm/decode.rb:125-182](). Relocations allow symbol references within `EncodedData` to be patched once final addresses are resolved during the encoding phase.

For details, see [Expression, EncodedData and Relocations](#2.1).

Sources: `metasm/decode.rb:14-94`, `metasm/decode.rb:125-182`

---

## 2.2. Assembly Parsing and Encoding

The assembly pipeline bridges textual source code and binary machine code. The `AsmPreprocessor` (`Metasm::AsmPreprocessor`) tokenizes source files, handles macros, local labels, and conditional blocks [metasm/parse.rb:102-187](). The `CPU` class provides architecture-specific instruction parsers via `CPU#parse_instruction`, mapping instruction mnemonics and operands to `Instruction` data structures [metasm/parse.rb:20-56]().

Encoding sequences of parsed elements (`Instruction`, `Data`, `Align`, `Label`) is orchestrated by `ExeFormat#assemble_sequence` and `ExeFormat#assemble_resolve` [metasm/encode.rb:14-51](). These methods handle size-optimal instruction selection, offset calculations, and relocation bindings before emitting a finalized `EncodedData` object.

For details, see [Assembly Parsing and Encoding](#2.2).

Sources: `metasm/parse.rb:20-100`, `metasm/encode.rb:14-44`

---

## 2.3. C Preprocessor

Metasm includes a robust C preprocessor framework integrated into its C parsing and compilation pipeline. Built on top of base preprocessing facilities, it provides full support for tokenization, macro definition and expansion, file inclusion (`#include`), conditional compilation (`#if`, `#ifdef`), and standard pragma handling.

This subsystem enables metasm to process raw C header files and inline C code snippets directly, automatically defining target-specific macros and type models corresponding to the active `CPU` architecture.

For details, see [C Preprocessor](#2.3).

Sources: `metasm/parse.rb:102-187`, `metasm/main.rb:45-68`

---

## 2.4. ExeFormat Base and SerialStruct

The `ExeFormat` class (`Metasm::ExeFormat`) serves as the abstract base for all executable and object file containers (such as PE, ELF, Mach-O, and raw shellcodes) [metasm/exe_format/main.rb:15-21](). It defines common APIs for decoding headers, managing sections, mapping file offsets to virtual addresses, assembling source sequences, and compiling embedded C source code [metasm/exe_format/main.rb:34-114]().

Complementing `ExeFormat`, `SerialStruct` provides a declarative binary structure DSL that simplifies parsing and serializing complex binary headers and file format structures without manual bit-shifting or packing boilerplate.

For details, see [ExeFormat Base and SerialStruct](#2.4).

Sources: `metasm/exe_format/main.rb:15-115`, `metasm/exe_format/shellcode.rb:11-21`

---

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Source["AssemblySource"]
        Parsed["InstructionObject"]
        Binary["EncodedBuffer"]
        Executable["FinalBinaryFile"]
    end

    subgraph "CodeEntitySpace"
        PP["Metasm::AsmPreprocessor"]
        CPUParse["Metasm::CPU#parse_instruction"]
        Seq["ExeFormat#assemble_sequence"]
        Enc["ExeFormat#encode_file"]
    end

    Source -->|tokenizes| PP
    PP -->|tokens| CPUParse
    CPUParse -->|produces| Parsed
    Parsed -->|processed by| Seq
    Seq -->|emits| Binary
    Binary -->|written via| Enc
```
Sources: `metasm/parse.rb:20-21`, `metasm/parse.rb:53-55`, `metasm/encode.rb:14-44`, `metasm/exe_format/main.rb:203-206`

---

